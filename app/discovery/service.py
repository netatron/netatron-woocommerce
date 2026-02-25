"""Store discovery service."""
from typing import Dict, Any, List
from app.discovery.models import WooCommerceClient
from app.models.store import StoreProfile, StoreCapabilities
from app.utils.errors import StoreDiscoveryError
from app.utils.logging import get_logger

logger = get_logger(__name__)


class StoreDiscoveryService:
    """Service for discovering WooCommerce store capabilities."""
    
    def discover_store(
        self,
        base_url: str,
        consumer_key: str,
        consumer_secret: str
    ) -> tuple[StoreProfile, StoreCapabilities]:
        """Discover store capabilities and create profile."""
        client = WooCommerceClient(base_url, consumer_key, consumer_secret)
        
        try:
            # Step 1: Check WordPress JSON API
            wp_json_available, wp_json_data = client.check_wp_json()
            logger.info(f"WordPress JSON API available: {wp_json_available}")
            
            # Step 2: Check WooCommerce API (try v3 first, then v2)
            api_version = None
            api_base_path = None
            wc_api_available = False
            wc_api_data = None
            
            for version in ["v3", "v2"]:
                available, data = client.check_wc_api(version)
                if available:
                    api_version = version
                    api_base_path = f"/wc/{version}"
                    wc_api_available = True
                    wc_api_data = data
                    logger.info(f"WooCommerce API {version} available")
                    break
            
            if not wc_api_available:
                error_msg = "WooCommerce API not available"
                logger.error(f"{error_msg}. Checked versions: v3, v2")
                logger.error(f"WordPress JSON available: {wp_json_available}")
                raise StoreDiscoveryError(f"{error_msg}. Make sure WooCommerce plugin is installed and activated.")
            
            # Step 3: Extract endpoints from wp_json_data
            api_endpoints = []
            if wp_json_data and "routes" in wp_json_data:
                for route in wp_json_data["routes"].keys():
                    if route.startswith("/wc/"):
                        api_endpoints.append(route)
            
            # Step 4: Test capabilities
            capabilities = self._test_capabilities(client, api_version)
            
            # Step 5: Extract versions
            woocommerce_version = None
            wordpress_version = None
            if wp_json_data:
                namespaces = wp_json_data.get("namespaces", [])
                if f"wc/{api_version}" in namespaces:
                    woocommerce_version = api_version
                # Try to get WordPress version from headers or data
                wordpress_version = wp_json_data.get("version")
            
            # Step 6: Build StoreProfile
            profile = StoreProfile(
                base_url=base_url,
                api_version=api_version,
                api_base_path=api_base_path,
                is_wp_json_available=wp_json_available,
                is_wc_api_available=wc_api_available,
                api_endpoints=api_endpoints if api_endpoints else None,
                authentication_method="oauth1",
                supports_pagination=True,  # WooCommerce API typically supports pagination
                woocommerce_version=woocommerce_version,
                wordpress_version=wordpress_version,
                detected_plugins=None  # Could be extended
            )
            
            return profile, capabilities
            
        finally:
            client.close()
    
    def _test_capabilities(
        self,
        client: WooCommerceClient,
        api_version: str
    ) -> StoreCapabilities:
        """Test store capabilities."""
        capabilities = StoreCapabilities()
        
        # Test list_products
        can_list, list_data = client.test_list_products(api_version)
        capabilities.can_list_products = can_list
        
        # Test get_product (if we can list)
        if can_list and list_data and isinstance(list_data, list) and len(list_data) > 0:
            product_id = list_data[0].get("id")
            if product_id:
                can_get, _ = client.test_get_product(product_id, api_version)
                capabilities.can_get_product = can_get
                
                # Get full product for analysis
                full_product = client.get_product(product_id, api_version)
                if full_product:
                    self._analyze_product_structure(full_product, capabilities)
        
        # Test create_product
        can_create, create_response, test_product_id = client.test_create_product(api_version)
        capabilities.can_create_product = can_create
        
        if can_create and create_response:
            # Analyze required fields from response or error
            self._analyze_required_fields(create_response, capabilities)
        
        # Test delete_product (if we created one)
        if test_product_id:
            can_delete = client.test_delete_product(test_product_id, api_version, force=True)
            capabilities.can_delete_product = can_delete
        
        # Analyze product features from test product or existing product
        if can_create and create_response:
            self._analyze_product_features(create_response, capabilities)
        elif can_list and list_data and isinstance(list_data, list) and len(list_data) > 0:
            self._analyze_product_features(list_data[0], capabilities)
        
        return capabilities
    
    def _analyze_product_structure(
        self,
        product: Dict[str, Any],
        capabilities: StoreCapabilities
    ) -> None:
        """Analyze product structure to determine optional fields."""
        optional_fields = []
        readonly_fields = []
        
        # Common optional fields
        optional_field_names = [
            "sku", "description", "short_description", "price", "sale_price",
            "stock_status", "stock_quantity", "manage_stock", "categories",
            "tags", "images", "featured", "status"
        ]
        
        for field in optional_field_names:
            if field in product:
                optional_fields.append(field)
        
        # Common readonly fields
        readonly_field_names = ["id", "date_created", "date_modified", "permalink"]
        for field in readonly_field_names:
            if field in product:
                readonly_fields.append(field)
        
        capabilities.optional_product_fields = optional_fields
        capabilities.readonly_product_fields = readonly_fields
    
    def _analyze_required_fields(
        self,
        response: Dict[str, Any],
        capabilities: StoreCapabilities
    ) -> None:
        """Analyze required fields from create response or errors."""
        # WooCommerce typically requires: name, type
        required = ["name", "type"]
        
        # Check if response indicates missing fields
        if "data" in response and "params" in response.get("data", {}):
            # Error response might indicate required fields
            pass
        
        capabilities.required_product_fields = required
    
    def _analyze_product_features(
        self,
        product: Dict[str, Any],
        capabilities: StoreCapabilities
    ) -> None:
        """Analyze product features."""
        # Check for images
        if "images" in product and isinstance(product["images"], list):
            capabilities.supports_product_images = True
        
        # Check for categories
        if "categories" in product and isinstance(product["categories"], list):
            capabilities.supports_product_categories = True
        
        # Check for tags
        if "tags" in product and isinstance(product["tags"], list):
            capabilities.supports_product_tags = True
        
        # Check for variations
        if "variations" in product:
            capabilities.supports_product_variations = True
        
        # Check for attributes
        if "attributes" in product and isinstance(product["attributes"], list):
            capabilities.supports_product_attributes = True
