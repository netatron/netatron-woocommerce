"""Actions API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Optional, Literal
from app.db.session import get_db_session
from app.db.repositories import StoreRepository, AuditLogRepository
from app.actions.executor import ActionExecutor
from app.llm.client import LLMClient
from app.llm.parser import LLMParser
from app.models.action import ActionRequest, ActionResponse
from app.models.product import NormalizedProduct
from app.utils.errors import ValidationError, CapabilityError, LLMError, WooCommerceAPIError
from app.utils.logging import get_logger
import time

logger = get_logger(__name__)

router = APIRouter(prefix="/actions", tags=["actions"])


class ExecuteActionRequest(BaseModel):
    """Request for action execution."""
    store_id: str
    command: Optional[str] = None  # Natural language command
    action: Optional[Literal["list_products", "create_product", "delete_product"]] = None  # Direct action
    filters: Optional[dict] = None  # For list_products
    product: Optional[dict] = None  # For create_product
    product_id: Optional[str] = None  # For delete_product
    force: Optional[bool] = False  # For delete_product


@router.post("/execute", response_model=ActionResponse)
async def execute_action(
    request: ExecuteActionRequest,
    db: Session = Depends(get_db_session)
):
    """Execute an action (from NL or JSON)."""
    start_time = time.time()
    
    try:
        # Get store
        store_repo = StoreRepository()
        store = store_repo.get_store(db, request.store_id)
        
        if not store:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Store not found"
            )
        
        # Parse action request
        action_request: ActionRequest
        
        if request.command:
            # Natural language → ActionRequest via LLM
            try:
                llm_client = LLMClient()
                llm_response = llm_client.interpret_nl_to_action(
                    request.command,
                    request.store_id,
                    store["capabilities"].model_dump()
                )
                
                parser = LLMParser()
                action_request = parser.parse_action_request(llm_response, request.store_id)
                
            except LLMError as e:
                logger.error(f"LLM error: {e}")
                response = ActionResponse(
                    success=False,
                    action="unknown",
                    error={
                        "code": "LLM_ERROR",
                        "message": str(e)
                    }
                )
                _log_audit(db, request.store_id, "unknown", request.model_dump(), response, False, str(e), int((time.time() - start_time) * 1000))
                return response
            
            except ValidationError as e:
                logger.error(f"Validation error from LLM: {e}")
                response = ActionResponse(
                    success=False,
                    action="unknown",
                    error={
                        "code": "VALIDATION_ERROR",
                        "message": f"LLM returned invalid action: {str(e)}"
                    }
                )
                _log_audit(db, request.store_id, "unknown", request.model_dump(), response, False, str(e), int((time.time() - start_time) * 1000))
                return response
        
        else:
            # Direct JSON → ActionRequest
            action_dict = {
                "action": request.action,
                "store_id": request.store_id,
                "source": "json"
            }
            
            if request.filters:
                action_dict["filters"] = request.filters
            if request.product:
                action_dict["product"] = NormalizedProduct.model_validate(request.product)
            if request.product_id:
                action_dict["product_id"] = request.product_id
            if request.force is not None:
                action_dict["force"] = request.force
            
            try:
                action_request = ActionRequest.model_validate(action_dict)
            except Exception as e:
                logger.error(f"Invalid ActionRequest: {e}")
                response = ActionResponse(
                    success=False,
                    action=request.action or "unknown",
                    error={
                        "code": "VALIDATION_ERROR",
                        "message": f"Invalid action request: {str(e)}"
                    }
                )
                _log_audit(db, request.store_id, request.action or "unknown", request.model_dump(), response, False, str(e), int((time.time() - start_time) * 1000))
                return response
        
        # Execute action
        try:
            executor = ActionExecutor()
            credentials = store_repo.get_store_credentials(db, request.store_id)
            if not credentials:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to retrieve store credentials"
                )
            
            consumer_key, consumer_secret = credentials
            
            response = executor.execute(
                action_request,
                store["store_profile"],
                store["capabilities"],
                consumer_key,
                consumer_secret
            )
            
            # Log audit
            execution_time_ms = int((time.time() - start_time) * 1000)
            _log_audit(
                db,
                request.store_id,
                action_request.action,
                action_request.model_dump(),
                response.model_dump(),
                response.success,
                response.error.get("message") if response.error else None,
                execution_time_ms
            )
            
            return response
            
        except CapabilityError as e:
            logger.error(f"Capability error: {e}")
            response = ActionResponse(
                success=False,
                action=action_request.action,
                request_id=action_request.request_id,
                error={
                    "code": "CAPABILITY_ERROR",
                    "message": str(e)
                }
            )
            _log_audit(db, request.store_id, action_request.action, action_request.model_dump(), response.model_dump(), False, str(e), int((time.time() - start_time) * 1000))
            return response
        
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            response = ActionResponse(
                success=False,
                action=action_request.action,
                request_id=action_request.request_id,
                error={
                    "code": "VALIDATION_ERROR",
                    "message": str(e)
                }
            )
            _log_audit(db, request.store_id, action_request.action, action_request.model_dump(), response.model_dump(), False, str(e), int((time.time() - start_time) * 1000))
            return response
        
        except WooCommerceAPIError as e:
            logger.error(f"WooCommerce API error: {e}")
            response = ActionResponse(
                success=False,
                action=action_request.action,
                request_id=action_request.request_id,
                error={
                    "code": "WOOCOMMERCE_API_ERROR",
                    "message": str(e)
                }
            )
            _log_audit(db, request.store_id, action_request.action, action_request.model_dump(), response.model_dump(), False, str(e), int((time.time() - start_time) * 1000))
            return response
        
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            response = ActionResponse(
                success=False,
                action=action_request.action if 'action_request' in locals() else "unknown",
                request_id=action_request.request_id if 'action_request' in locals() else None,
                error={
                    "code": "INTERNAL_ERROR",
                    "message": "Internal server error"
                }
            )
            _log_audit(db, request.store_id, action_request.action if 'action_request' in locals() else "unknown", action_request.model_dump() if 'action_request' in locals() else {}, response.model_dump(), False, str(e), int((time.time() - start_time) * 1000))
            return response
    
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        logger.error(f"Unexpected error in execute_action: {e}")
        logger.error(f"Traceback: {error_trace}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


def _log_audit(
    db: Session,
    store_id: str,
    action_type: str,
    action_request: dict,
    action_response: dict,
    success: bool,
    error_message: Optional[str],
    execution_time_ms: int
):
    """Log action to audit log."""
    try:
        audit_repo = AuditLogRepository()
        audit_repo.create_log(
            db,
            store_id,
            action_type,
            action_request,
            action_response,
            "success" if success else "error",
            error_message,
            execution_time_ms
        )
    except Exception as e:
        logger.error(f"Failed to log audit: {e}")
