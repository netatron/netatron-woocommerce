"""Models for store discovery."""
from typing import Optional, Dict, Any
import httpx
from app.utils.logging import get_logger

logger = get_logger(__name__)


class WooCommerceClient:
    """Client for WooCommerce REST API."""
    
    def __init__(self, base_url: str, consumer_key: str, consumer_secret: str):
        self.base_url = base_url.rstrip("/")
        self.consumer_key = consumer_key
        self.consumer_secret = consumer_secret
        self.client = httpx.Client(timeout=30.0, verify=False)  # Disable SSL verification for testing
    
    def _get_auth(self) -> httpx.Auth:
        """Get authentication for requests."""
        return httpx.BasicAuth(self.consumer_key, self.consumer_secret)
    
    def check_wp_json(self) -> tuple[bool, Optional[Dict[str, Any]]]:
        """Check if /wp-json is available."""
        try:
            # WordPress JSON API doesn't require auth
            response = self.client.get(f"{self.base_url}/wp-json", timeout=10.0)
            if response.status_code == 200:
                return True, response.json()
            logger.warning(f"WordPress JSON API returned status {response.status_code}")
            return False, None
        except Exception as e:
            logger.error(f"Error checking WordPress JSON API: {e}")
            return False, None
    
    def check_wc_api(self, version: str = "v3") -> tuple[bool, Optional[Dict[str, Any]]]:
        """Check if WooCommerce API is available."""
        try:
            url = f"{self.base_url}/wp-json/wc/{version}"
            response = self.client.get(url, auth=self._get_auth())
            if response.status_code == 200:
                return True, response.json()
            logger.warning(f"WooCommerce API {version} returned status {response.status_code}")
            if response.status_code == 404:
                logger.warning(f"WooCommerce API endpoint not found. Plugin may not be installed.")
            return False, None
        except Exception as e:
            logger.error(f"Error checking WooCommerce API {version}: {e}")
            return False, None
    
    def test_list_products(self, version: str = "v3") -> tuple[bool, Optional[Dict[str, Any]]]:
        """Test if we can list products."""
        try:
            url = f"{self.base_url}/wp-json/wc/{version}/products"
            response = self.client.get(url, auth=self._get_auth(), params={"per_page": 1})
            if response.status_code == 200:
                return True, response.json()
            return False, None
        except Exception:
            return False, None
    
    def test_get_product(self, product_id: int, version: str = "v3") -> tuple[bool, Optional[Dict[str, Any]]]:
        """Test if we can get a product."""
        try:
            url = f"{self.base_url}/wp-json/wc/{version}/products/{product_id}"
            response = self.client.get(url, auth=self._get_auth())
            if response.status_code == 200:
                return True, response.json()
            return False, None
        except Exception:
            return False, None
    
    def test_create_product(self, version: str = "v3") -> tuple[bool, Optional[Dict[str, Any]], Optional[int]]:
        """Test if we can create a product. Returns (success, response, product_id)."""
        try:
            url = f"{self.base_url}/wp-json/wc/{version}/products"
            test_product = {
                "name": "Test Product Discovery",
                "type": "simple",
                "regular_price": "0.01",
                "status": "draft"
            }
            response = self.client.post(url, auth=self._get_auth(), json=test_product)
            if response.status_code == 201:
                data = response.json()
                product_id = data.get("id")
                return True, data, product_id
            return False, response.json() if response.status_code < 500 else None, None
        except Exception:
            return False, None, None
    
    def test_delete_product(self, product_id: int, version: str = "v3", force: bool = True) -> bool:
        """Test if we can delete a product."""
        try:
            url = f"{self.base_url}/wp-json/wc/{version}/products/{product_id}"
            params = {"force": "true"} if force else {}
            response = self.client.delete(url, auth=self._get_auth(), params=params)
            return response.status_code in [200, 202]
        except Exception:
            return False
    
    def get_product(self, product_id: int, version: str = "v3") -> Optional[Dict[str, Any]]:
        """Get a product by ID."""
        try:
            url = f"{self.base_url}/wp-json/wc/{version}/products/{product_id}"
            response = self.client.get(url, auth=self._get_auth())
            if response.status_code == 200:
                return response.json()
            return None
        except Exception:
            return None
    
    def close(self):
        """Close the HTTP client."""
        self.client.close()
