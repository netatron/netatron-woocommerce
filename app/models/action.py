from typing import Optional, Literal
from pydantic import BaseModel, Field
from .product import NormalizedProduct


class ActionFilters(BaseModel):
    """Filters for list_products action."""
    search: Optional[str] = Field(None, description="Text search")
    category: Optional[str] = Field(None, description="Filter by category")
    status: Optional[str] = Field(None, description="Filter by status")
    per_page: Optional[int] = Field(10, description="Items per page", ge=1, le=100)
    page: Optional[int] = Field(1, description="Page number", ge=1)


class ActionRequest(BaseModel):
    """Structured action request - result of NL interpretation or direct JSON."""
    action: Literal["list_products", "create_product", "delete_product"] = Field(..., description="Action type")
    store_id: str = Field(..., description="Store ID (UUID)")
    
    # Action-specific parameters
    filters: Optional[ActionFilters] = Field(None, description="Filters for list_products")
    product: Optional[NormalizedProduct] = Field(None, description="Product data for create_product")
    product_id: Optional[str] = Field(None, description="Product ID for delete_product")
    force: Optional[bool] = Field(False, description="Force delete (permanent)")
    
    # Metadata
    request_id: Optional[str] = Field(None, description="Request ID for tracking")
    source: Optional[Literal["nl", "json", "api"]] = Field(None, description="Request source")


class ActionResponse(BaseModel):
    """Response after action execution."""
    success: bool = Field(..., description="Whether action succeeded")
    action: str = Field(..., description="Executed action type")
    request_id: Optional[str] = Field(None, description="Request ID from ActionRequest")
    
    # Response data
    products: Optional[list[NormalizedProduct]] = Field(None, description="Products list for list_products")
    pagination: Optional[dict] = Field(None, description="Pagination info")
    product: Optional[NormalizedProduct] = Field(None, description="Created product for create_product")
    product_id: Optional[str] = Field(None, description="Product ID for create/delete")
    deleted: Optional[bool] = Field(None, description="Whether product was deleted")
    
    # Errors
    error: Optional[dict] = Field(None, description="Error information")
    
    # Metadata
    executed_at: Optional[str] = Field(None, description="Execution timestamp")
    execution_time_ms: Optional[int] = Field(None, description="Execution time in milliseconds")
