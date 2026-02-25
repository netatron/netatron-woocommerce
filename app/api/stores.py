"""Store API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, HttpUrl
from sqlalchemy.orm import Session
from app.db.session import get_db_session
from app.db.repositories import StoreRepository
from app.discovery.service import StoreDiscoveryService
from app.models.store import StoreProfile, StoreCapabilities
from app.utils.errors import StoreDiscoveryError
from app.utils.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/stores", tags=["stores"])


class DiscoverStoreRequest(BaseModel):
    """Request for store discovery."""
    base_url: HttpUrl
    consumer_key: str
    consumer_secret: str


class DiscoverStoreResponse(BaseModel):
    """Response for store discovery."""
    store_id: str
    store_profile: StoreProfile
    capabilities: StoreCapabilities
    discovered_at: str


@router.post("/discover", response_model=DiscoverStoreResponse)
async def discover_store(
    request: DiscoverStoreRequest,
    db: Session = Depends(get_db_session)
):
    """Discover and onboard a WooCommerce store."""
    try:
        # Perform discovery
        discovery_service = StoreDiscoveryService()
        store_profile, capabilities = discovery_service.discover_store(
            str(request.base_url),
            request.consumer_key,
            request.consumer_secret
        )
        
        # Save to database
        store_repo = StoreRepository()
        store_id = store_repo.create_store(
            db,
            str(request.base_url),
            request.consumer_key,
            request.consumer_secret,
            store_profile,
            capabilities
        )
        
        # Explicit commit
        db.commit()
        
        logger.info(f"Store discovered: {store_id}")
        
        return DiscoverStoreResponse(
            store_id=store_id,
            store_profile=store_profile,
            capabilities=capabilities,
            discovered_at=store_profile.discovered_at.isoformat()
        )
        
    except StoreDiscoveryError as e:
        logger.error(f"Store discovery error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error during discovery: {e}", exc_info=True)
        import traceback
        error_trace = traceback.format_exc()
        logger.error(f"Traceback: {error_trace}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error during store discovery: {str(e)}"
        )


@router.get("/{store_id}/capabilities")
async def get_store_capabilities(
    store_id: str,
    db: Session = Depends(get_db_session)
):
    """Get store capabilities."""
    store_repo = StoreRepository()
    store = store_repo.get_store(db, store_id)
    
    if not store:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Store not found"
        )
    
    return {
        "store_id": store_id,
        "capabilities": store["capabilities"]
    }
