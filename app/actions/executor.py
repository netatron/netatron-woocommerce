"""Action executor."""
import time
from typing import Dict, Any, Optional
from app.actions.validators import ActionValidator
from app.discovery.models import WooCommerceClient
from app.normalizer.mappings import ProductNormalizer
from app.models.action import ActionRequest, ActionResponse
from app.models.store import StoreCapabilities, StoreProfile
from app.models.product import NormalizedProduct
from app.utils.errors import WooCommerceAPIError
from app.utils.logging import get_logger
from datetime import datetime

logger = get_logger(__name__)


class ActionExecutor:
    """Executes actions on WooCommerce stores."""
    
    def __init__(self):
        self.normalizer = ProductNormalizer()
    
    def execute(
        self,
        request: ActionRequest,
        store_profile: StoreProfile,
        capabilities: StoreCapabilities,
        consumer_key: str,
        consumer_secret: str
    ) -> ActionResponse:
        """Execute an action."""
        start_time = time.time()
        
        # Validate action
        ActionValidator.validate(request, capabilities)
        
        # Create WooCommerce client
        client = WooCommerceClient(
            store_profile.base_url,
            consumer_key,
            consumer_secret
        )
        
        try:
            api_version = store_profile.api_version or "v3"
            
            if request.action == "list_products":
                response = self._execute_list_products(client, request, api_version)
            elif request.action == "create_product":
                response = self._execute_create_product(client, request, capabilities, api_version)
            elif request.action == "delete_product":
                response = self._execute_delete_product(client, request, api_version)
            else:
                raise ValueError(f"Unknown action: {request.action}")
            
            execution_time_ms = int((time.time() - start_time) * 1000)
            response.execution_time_ms = execution_time_ms
            response.executed_at = datetime.utcnow().isoformat()
            
            return response
            
        finally:
            client.close()
    
    def _execute_list_products(
        self,
        client: WooCommerceClient,
        request: ActionRequest,
        api_version: str
    ) -> ActionResponse:
        """Execute list_products action."""
        url = f"{client.base_url}/wp-json/wc/{api_version}/products"
        
        params: Dict[str, Any] = {}
        if request.filters:
            if request.filters.search:
                params["search"] = request.filters.search
            if request.filters.category:
                params["category"] = request.filters.category
            if request.filters.status:
                params["status"] = request.filters.status
            if request.filters.per_page:
                params["per_page"] = request.filters.per_page
            if request.filters.page:
                params["page"] = request.filters.page
        
        try:
            response = client.client.get(url, auth=client._get_auth(), params=params)
            
            if response.status_code != 200:
                error_data = response.json() if response.status_code < 500 else None
                raise WooCommerceAPIError(
                    f"Failed to list products: {response.status_code}",
                    error_data
                )
            
            woo_products = response.json()
            
            # Normalize products
            normalized_products = []
            for woo_product in woo_products:
                try:
                    normalized = self.normalizer.to_normalized(woo_product)
                    normalized_products.append(normalized)
                except Exception as e:
                    logger.warning(f"Failed to normalize product {woo_product.get('id')}: {e}")
                    continue
            
            # Extract pagination from headers
            pagination = None
            total = response.headers.get("X-WP-Total")
            total_pages = response.headers.get("X-WP-TotalPages")
            if total and total_pages:
                pagination = {
                    "total": int(total),
                    "per_page": params.get("per_page", 10),
                    "page": params.get("page", 1),
                    "total_pages": int(total_pages)
                }
            
            return ActionResponse(
                success=True,
                action=request.action,
                request_id=request.request_id,
                products=normalized_products,
                pagination=pagination
            )
            
        except Exception as e:
            logger.error(f"Error executing list_products: {e}")
            return ActionResponse(
                success=False,
                action=request.action,
                request_id=request.request_id,
                error={
                    "code": "EXECUTION_ERROR",
                    "message": str(e)
                }
            )
    
    def _execute_create_product(
        self,
        client: WooCommerceClient,
        request: ActionRequest,
        capabilities: StoreCapabilities,
        api_version: str
    ) -> ActionResponse:
        """Execute create_product action."""
        if not request.product:
            return ActionResponse(
                success=False,
                action=request.action,
                request_id=request.request_id,
                error={
                    "code": "VALIDATION_ERROR",
                    "message": "Product data is required"
                }
            )
        
        url = f"{client.base_url}/wp-json/wc/{api_version}/products"
        
        # Convert to WooCommerce format
        woo_product = self.normalizer.to_woocommerce(request.product, capabilities)
        
        try:
            response = client.client.post(url, auth=client._get_auth(), json=woo_product)
            
            if response.status_code != 201:
                error_data = response.json() if response.status_code < 500 else None
                raise WooCommerceAPIError(
                    f"Failed to create product: {response.status_code}",
                    error_data
                )
            
            woo_created = response.json()
            
            # Normalize back
            normalized = self.normalizer.to_normalized(woo_created)
            
            return ActionResponse(
                success=True,
                action=request.action,
                request_id=request.request_id,
                product=normalized,
                product_id=normalized.id
            )
            
        except Exception as e:
            logger.error(f"Error executing create_product: {e}")
            return ActionResponse(
                success=False,
                action=request.action,
                request_id=request.request_id,
                error={
                    "code": "EXECUTION_ERROR",
                    "message": str(e)
                }
            )
    
    def _execute_delete_product(
        self,
        client: WooCommerceClient,
        request: ActionRequest,
        api_version: str
    ) -> ActionResponse:
        """Execute delete_product action."""
        if not request.product_id:
            return ActionResponse(
                success=False,
                action=request.action,
                request_id=request.request_id,
                error={
                    "code": "VALIDATION_ERROR",
                    "message": "product_id is required"
                }
            )
        
        url = f"{client.base_url}/wp-json/wc/{api_version}/products/{request.product_id}"
        params = {"force": "true"} if request.force else {}
        
        try:
            response = client.client.delete(url, auth=client._get_auth(), params=params)
            
            if response.status_code not in [200, 202]:
                error_data = response.json() if response.status_code < 500 else None
                raise WooCommerceAPIError(
                    f"Failed to delete product: {response.status_code}",
                    error_data
                )
            
            return ActionResponse(
                success=True,
                action=request.action,
                request_id=request.request_id,
                product_id=request.product_id,
                deleted=True
            )
            
        except Exception as e:
            logger.error(f"Error executing delete_product: {e}")
            return ActionResponse(
                success=False,
                action=request.action,
                request_id=request.request_id,
                error={
                    "code": "EXECUTION_ERROR",
                    "message": str(e)
                }
            )
