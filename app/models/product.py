from datetime import datetime
from typing import Optional, List, Union
from pydantic import BaseModel, Field, HttpUrl, field_validator


class Image(BaseModel):
    """Product image representation."""
    url: HttpUrl = Field(..., description="Image URL")
    alt_text: Optional[str] = Field(None, description="Alt text")
    position: Optional[int] = Field(None, description="Position in gallery")


class NormalizedProduct(BaseModel):
    """Internal normalized product format independent of WooCommerce version."""
    # Identification
    id: Optional[str] = Field(None, description="Product ID from WooCommerce or null for new")
    sku: Optional[str] = Field(None, description="Product SKU")
    name: str = Field(..., description="Product name")
    slug: Optional[str] = Field(None, description="URL slug")
    
    # Description
    description: Optional[str] = Field(None, description="Full product description (HTML)")
    short_description: Optional[str] = Field(None, description="Short description (text)")
    
    # Price and availability
    price: Optional[Union[float, str]] = Field(None, description="Regular price")
    sale_price: Optional[Union[float, str]] = Field(None, description="Sale price")
    stock_status: Optional[str] = Field(None, description="Stock status: in_stock, out_of_stock, on_backorder")
    
    @field_validator('price', 'sale_price', mode='before')
    @classmethod
    def parse_price(cls, v):
        """Parse price from string or number."""
        if v is None:
            return None
        if isinstance(v, str):
            try:
                return float(v)
            except ValueError:
                return None
        return float(v) if v is not None else None
    stock_quantity: Optional[int] = Field(None, description="Stock quantity")
    manage_stock: Optional[bool] = Field(None, description="Whether to manage stock")
    
    # Categories and tags
    categories: List[str] = Field(default_factory=list, description="List of category names")
    category_ids: Optional[List[int]] = Field(None, description="List of category IDs if available")
    tags: List[str] = Field(default_factory=list, description="List of tags")
    
    # Images
    images: List[Image] = Field(default_factory=list, description="List of product images")
    
    # Status
    status: str = Field("draft", description="Product status: draft, publish, pending, private")
    featured: bool = Field(False, description="Whether product is featured")
    
    # Metadata
    created_at: Optional[datetime] = Field(None, description="Creation date")
    updated_at: Optional[datetime] = Field(None, description="Update date")
    raw_data: Optional[dict] = Field(None, description="Original WooCommerce data for debugging")
