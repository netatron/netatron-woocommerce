"""Custom exception classes for the application."""


class NetatronError(Exception):
    """Base exception for all Netatron errors."""
    pass


class StoreDiscoveryError(NetatronError):
    """Error during store discovery."""
    pass


class ValidationError(NetatronError):
    """Validation error."""
    pass


class CapabilityError(NetatronError):
    """Action not supported by store capabilities."""
    pass


class WooCommerceAPIError(NetatronError):
    """Error from WooCommerce API."""
    def __init__(self, message: str, error_data: dict = None):
        super().__init__(message)
        self.error_data = error_data


class LLMError(NetatronError):
    """Error from LLM API or parsing."""
    pass


class NormalizationError(NetatronError):
    """Error during product normalization."""
    pass
