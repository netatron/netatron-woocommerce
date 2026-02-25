"""Discover and onboard the WooCommerce store."""
import os
import sys
import requests
import json
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")
WOO_BASE_URL = os.getenv("WOO_BASE_URL")
WOO_CONSUMER_KEY = os.getenv("WOO_CONSUMER_KEY")
WOO_CONSUMER_SECRET = os.getenv("WOO_CONSUMER_SECRET")

if not all([WOO_BASE_URL, WOO_CONSUMER_KEY, WOO_CONSUMER_SECRET]):
    print("ERROR: WooCommerce credentials not set in .env")
    sys.exit(1)

print("=" * 60)
print("Store Discovery Test")
print("=" * 60)
print(f"Store URL: {WOO_BASE_URL}")
print(f"API Base: {API_BASE}")
print()

# Check if API is running
try:
    response = requests.get(f"{API_BASE}/health", timeout=5)
    if response.status_code != 200:
        print(f"ERROR: API health check failed: {response.status_code}")
        sys.exit(1)
    print("[OK] API is running")
except requests.exceptions.RequestException as e:
    print(f"ERROR: Could not connect to API at {API_BASE}")
    print(f"Make sure the backend is running: python run.py")
    sys.exit(1)

# Discover store
print("\nDiscovering store...")
try:
    response = requests.post(
        f"{API_BASE}/stores/discover",
        json={
            "base_url": WOO_BASE_URL,
            "consumer_key": WOO_CONSUMER_KEY,
            "consumer_secret": WOO_CONSUMER_SECRET
        },
        timeout=60
    )
    
    if response.status_code != 200:
        print(f"ERROR: Store discovery failed: {response.status_code}")
        try:
            error_detail = response.json()
            print(f"Error details: {json.dumps(error_detail, indent=2)}")
        except:
            print(f"Error response: {response.text}")
        sys.exit(1)
    
    result = response.json()
    store_id = result["store_id"]
    
    print(f"[OK] Store discovered successfully!")
    print(f"Store ID: {store_id}")
    print(f"\nCapabilities:")
    caps = result["capabilities"]
    print(f"  - can_list_products: {caps.get('can_list_products', False)}")
    print(f"  - can_create_product: {caps.get('can_create_product', False)}")
    print(f"  - can_delete_product: {caps.get('can_delete_product', False)}")
    
    # Save store_id for other scripts
    store_id_file = Path(__file__).parent / ".store_id"
    with open(store_id_file, 'w') as f:
        f.write(store_id)
    
    print(f"\n[OK] Store ID saved to {store_id_file}")
    print("=" * 60)
    
except requests.exceptions.RequestException as e:
    print(f"ERROR: Request failed: {e}")
    sys.exit(1)
except Exception as e:
    print(f"ERROR: {e}")
    sys.exit(1)
