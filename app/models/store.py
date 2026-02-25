from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class StoreProfile(BaseModel):
    """Profile of a WooCommerce store after discovery."""
    base_url: str = Field(..., description="Base URL of the store")
    api_version: Optional[str] = Field(None, description="Detected API version (v2, v3)")
    api_base_path: Optional[str] = Field(None, description="Base path for API (e.g., /wc/v3)")
    discovered_at: datetime = Field(default_factory=datetime.utcnow)
    
    is_wp_json_available: bool = Field(False, description="Whether /wp-json is available")
    is_wc_api_available: bool = Field(False, description="Whether WooCommerce API is available")
    api_endpoints: Optional[List[str]] = Field(None, description="List of detected endpoints")
    authentication_method: str = Field("oauth1", description="Auth method (oauth1, basic_auth)")
    
    rate_limit: Optional[int] = Field(None, description="Requests per second limit")
    max_items_per_page: Optional[int] = Field(None, description="Max items per page")
    supports_pagination: bool = Field(False, description="Whether API supports pagination")
    
    woocommerce_version: Optional[str] = Field(None, description="WooCommerce version")
    wordpress_version: Optional[str] = Field(None, description="WordPress version")
    detected_plugins: Optional[List[str]] = Field(None, description="Detected plugins affecting API")


class StoreCapabilities(BaseModel):
    """Formal description of store capabilities - what it can and cannot do."""
    # Product actions
    can_list_products: bool = Field(False, description="Can retrieve product list")
    can_get_product: bool = Field(False, description="Can retrieve single product")
    can_create_product: bool = Field(False, description="Can create product")
    can_update_product: bool = Field(False, description="Can update product (ETAP 1: always false)")
    can_delete_product: bool = Field(False, description="Can delete product")
    
    # Action constraints
    max_product_name_length: Optional[int] = Field(None, description="Max product name length")
    required_product_fields: List[str] = Field(default_factory=list, description="Required fields when creating")
    optional_product_fields: List[str] = Field(default_factory=list, description="Optional product fields")
    readonly_product_fields: List[str] = Field(default_factory=list, description="Read-only fields")
    
    # Product features
    supports_product_images: bool = Field(False, description="Supports product images")
    supports_product_categories: bool = Field(False, description="Supports categories")
    supports_product_tags: bool = Field(False, description="Supports tags")
    supports_product_variations: bool = Field(False, description="Supports variations (ETAP 1: not used)")
    supports_product_attributes: bool = Field(False, description="Supports attributes")
    
    # Technical constraints
    supports_bulk_operations: bool = Field(False, description="Supports bulk operations (ETAP 1: always false)")
    max_batch_size: Optional[int] = Field(None, description="Max batch size if bulk available")
