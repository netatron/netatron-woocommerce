"""Field mappings between WooCommerce and NormalizedProduct."""
from typing import Dict, Any, Optional, List
from app.models.product import NormalizedProduct, Image
from app.utils.errors import NormalizationError
from app.utils.logging import get_logger

logger = get_logger(__name__)


class ProductNormalizer:
    """Normalizes products between WooCommerce and internal format."""
    
    def to_normalized(self, woo_product: Dict[str, Any]) -> NormalizedProduct:
        """Convert WooCommerce product to NormalizedProduct."""
        try:
            # Extract images
            images = []
            if "images" in woo_product and isinstance(woo_product["images"], list):
                for idx, img in enumerate(woo_product["images"]):
                    images.append(Image(
                        url=img.get("src", ""),
                        alt_text=img.get("alt", ""),
                        position=img.get("position", idx)
                    ))
            
            # Extract categories
            categories = []
            category_ids = []
            if "categories" in woo_product and isinstance(woo_product["categories"], list):
                for cat in woo_product["categories"]:
                    if isinstance(cat, dict):
                        if "name" in cat:
                            categories.append(cat["name"])
                        if "id" in cat:
                            category_ids.append(cat["id"])
                    elif isinstance(cat, str):
                        categories.append(cat)
            
            # Extract tags
            tags = []
            if "tags" in woo_product and isinstance(woo_product["tags"], list):
                for tag in woo_product["tags"]:
                    if isinstance(tag, dict) and "name" in tag:
                        tags.append(tag["name"])
                    elif isinstance(tag, str):
                        tags.append(tag)
            
            # Parse prices
            price = None
            sale_price = None
            if "regular_price" in woo_product and woo_product["regular_price"]:
                try:
                    price = float(woo_product["regular_price"])
                except (ValueError, TypeError):
                    pass
            
            if "sale_price" in woo_product and woo_product["sale_price"]:
                try:
                    sale_price = float(woo_product["sale_price"])
                except (ValueError, TypeError):
                    pass
            
            # Parse dates
            created_at = None
            updated_at = None
            if "date_created" in woo_product:
                try:
                    from datetime import datetime
                    created_at = datetime.fromisoformat(woo_product["date_created"].replace("Z", "+00:00"))
                except (ValueError, AttributeError):
                    pass
            
            if "date_modified" in woo_product:
                try:
                    from datetime import datetime
                    updated_at = datetime.fromisoformat(woo_product["date_modified"].replace("Z", "+00:00"))
                except (ValueError, AttributeError):
                    pass
            
            normalized = NormalizedProduct(
                id=str(woo_product.get("id", "")),
                sku=woo_product.get("sku"),
                name=woo_product.get("name", ""),
                slug=woo_product.get("slug"),
                description=woo_product.get("description"),
                short_description=woo_product.get("short_description"),
                price=price,
                sale_price=sale_price,
                stock_status=woo_product.get("stock_status"),
                stock_quantity=woo_product.get("stock_quantity"),
                manage_stock=woo_product.get("manage_stock"),
                categories=categories,
                category_ids=category_ids if category_ids else None,
                tags=tags,
                images=images,
                status=woo_product.get("status", "draft"),
                featured=woo_product.get("featured", False),
                created_at=created_at,
                updated_at=updated_at,
                raw_data=woo_product  # Keep original for debugging
            )
            
            return normalized
            
        except Exception as e:
            logger.error(f"Error normalizing product: {e}")
            raise NormalizationError(f"Failed to normalize product: {str(e)}")
    
    def to_woocommerce(
        self,
        normalized: NormalizedProduct,
        capabilities: Optional[Any] = None
    ) -> Dict[str, Any]:
        """Convert NormalizedProduct to WooCommerce format."""
        woo_product: Dict[str, Any] = {
            "name": normalized.name,
            "type": "simple",  # Always required by WooCommerce
            "status": normalized.status or "draft",
            "featured": normalized.featured or False
        }
        
        # Add optional fields if present
        if normalized.sku:
            woo_product["sku"] = normalized.sku
        
        if normalized.description:
            woo_product["description"] = normalized.description
        
        if normalized.short_description:
            woo_product["short_description"] = normalized.short_description
        
        if normalized.price is not None:
            woo_product["regular_price"] = str(normalized.price)
        
        if normalized.sale_price is not None:
            woo_product["sale_price"] = str(normalized.sale_price)
        
        if normalized.stock_status:
            woo_product["stock_status"] = normalized.stock_status
        
        if normalized.stock_quantity is not None:
            woo_product["stock_quantity"] = normalized.stock_quantity
            woo_product["manage_stock"] = normalized.manage_stock if normalized.manage_stock is not None else True
        
        # Categories
        if normalized.categories:
            if normalized.category_ids:
                woo_product["categories"] = [
                    {"id": cid} for cid in normalized.category_ids
                ]
            else:
                # Try to match by name (simplified - in production would need lookup)
                woo_product["categories"] = [
                    {"name": cat} for cat in normalized.categories
                ]
        
        # Tags
        if normalized.tags:
            woo_product["tags"] = [
                {"name": tag} for tag in normalized.tags
            ]
        
        # Images
        if normalized.images:
            woo_product["images"] = [
                {
                    "src": str(img.url),
                    "alt": img.alt_text or ""
                }
                for img in normalized.images
            ]
        
        # If updating existing product
        if normalized.id:
            woo_product["id"] = int(normalized.id)
        
        return woo_product
