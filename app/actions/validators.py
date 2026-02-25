"""Action validators."""
from app.models.action import ActionRequest
from app.models.store import StoreCapabilities
from app.utils.errors import ValidationError, CapabilityError
from app.utils.logging import get_logger

logger = get_logger(__name__)


class ActionValidator:
    """Validates action requests."""
    
    @staticmethod
    def validate(
        request: ActionRequest,
        capabilities: StoreCapabilities
    ) -> None:
        """Validate action request against capabilities and schema."""
        # Check if action is supported
        if request.action == "list_products" and not capabilities.can_list_products:
            raise CapabilityError("list_products is not supported by this store")
        
        if request.action == "create_product" and not capabilities.can_create_product:
            raise CapabilityError("create_product is not supported by this store")
        
        if request.action == "delete_product" and not capabilities.can_delete_product:
            raise CapabilityError("delete_product is not supported by this store")
        
        # Validate action-specific requirements
        if request.action == "create_product":
            if not request.product:
                raise ValidationError("create_product requires 'product' field")
            
            # Validate required fields
            if not request.product.name:
                raise ValidationError("Product name is required")
            
            # Check against capabilities
            # Note: 'type' is a WooCommerce field, not NormalizedProduct field
            # It will be added automatically in normalizer
            for required_field in capabilities.required_product_fields:
                if required_field == "type":
                    continue  # Skip 'type' - it's added automatically
                if not hasattr(request.product, required_field):
                    raise ValidationError(f"Required field '{required_field}' is missing")
                field_value = getattr(request.product, required_field)
                if field_value is None or (isinstance(field_value, str) and not field_value.strip()):
                    raise ValidationError(f"Required field '{required_field}' is missing or empty")
        
        if request.action == "delete_product":
            if not request.product_id:
                raise ValidationError("delete_product requires 'product_id' field")
        
        # Validate filters for list_products
        if request.action == "list_products" and request.filters:
            if request.filters.per_page and (request.filters.per_page < 1 or request.filters.per_page > 100):
                raise ValidationError("per_page must be between 1 and 100")
            
            if request.filters.page and request.filters.page < 1:
                raise ValidationError("page must be >= 1")
