"""Test script to add products via LLM."""
import os
import sys
import requests
import json
from dotenv import load_dotenv

load_dotenv()

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
WOO_BASE_URL = os.getenv("WOO_BASE_URL")
WOO_CONSUMER_KEY = os.getenv("WOO_CONSUMER_KEY")
WOO_CONSUMER_SECRET = os.getenv("WOO_CONSUMER_SECRET")

def discover_store():
    """Discover and onboard the store."""
    print("=" * 60)
    print("STEP 1: Discovering store...")
    print("=" * 60)
    
    if not all([WOO_BASE_URL, WOO_CONSUMER_KEY, WOO_CONSUMER_SECRET]):
        print("ERROR: WooCommerce credentials not set in .env")
        print("Required: WOO_BASE_URL, WOO_CONSUMER_KEY, WOO_CONSUMER_SECRET")
        sys.exit(1)
    
    payload = {
        "base_url": WOO_BASE_URL,
        "consumer_key": WOO_CONSUMER_KEY,
        "consumer_secret": WOO_CONSUMER_SECRET
    }
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/stores/discover",
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            store_id = data["store_id"]
            print(f"✓ Store discovered successfully!")
            print(f"  Store ID: {store_id}")
            print(f"  API Version: {data['store_profile']['api_version']}")
            print(f"  Capabilities:")
            print(f"    - List products: {data['capabilities']['can_list_products']}")
            print(f"    - Create product: {data['capabilities']['can_create_product']}")
            print(f"    - Delete product: {data['capabilities']['can_delete_product']}")
            return store_id
        else:
            print(f"✗ Failed to discover store: {response.status_code}")
            print(f"  Response: {response.text}")
            sys.exit(1)
            
    except requests.exceptions.ConnectionError:
        print("✗ ERROR: Cannot connect to API. Is the backend running?")
        print(f"  Try: python run.py")
        sys.exit(1)
    except Exception as e:
        print(f"✗ ERROR: {e}")
        sys.exit(1)

def add_product_via_nl(store_id: str, command: str):
    """Add product using natural language command."""
    print("\n" + "=" * 60)
    print(f"STEP 2: Adding product via NL: '{command}'")
    print("=" * 60)
    
    payload = {
        "store_id": store_id,
        "command": command
    }
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/actions/execute",
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get("success"):
                print(f"✓ Product created successfully!")
                product = data.get("product", {})
                print(f"  Product ID: {product.get('id')}")
                print(f"  Name: {product.get('name')}")
                print(f"  Price: {product.get('price')}")
                print(f"  Status: {product.get('status')}")
                return data
            else:
                print(f"✗ Failed to create product")
                error = data.get("error", {})
                print(f"  Error: {error.get('message', 'Unknown error')}")
                return None
        else:
            print(f"✗ API error: {response.status_code}")
            print(f"  Response: {response.text}")
            return None
            
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return None

def list_products(store_id: str):
    """List all products."""
    print("\n" + "=" * 60)
    print("STEP 3: Listing products...")
    print("=" * 60)
    
    payload = {
        "store_id": store_id,
        "command": "Show me all products"
    }
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/actions/execute",
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get("success"):
                products = data.get("products", [])
                print(f"✓ Found {len(products)} product(s):")
                for product in products:
                    print(f"  - [{product.get('id')}] {product.get('name')} - {product.get('price')} PLN")
                return products
            else:
                print(f"✗ Failed to list products")
                error = data.get("error", {})
                print(f"  Error: {error.get('message', 'Unknown error')}")
                return []
        else:
            print(f"✗ API error: {response.status_code}")
            print(f"  Response: {response.text}")
            return []
            
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return []

def main():
    """Main test function."""
    print("\n" + "=" * 60)
    print("NETATRON BOT - PRODUCT ADDITION TEST")
    print("=" * 60)
    
    # Step 1: Discover store
    store_id = discover_store()
    
    if not store_id:
        print("✗ Cannot continue without store_id")
        sys.exit(1)
    
    # Step 2: Add products via NL
    test_products = [
        "Add a product called Wooden Table for 499 PLN",
        "Create a product named Office Chair with price 299 PLN",
        "Add product: Laptop Stand, price 89 PLN, description: Ergonomic laptop stand for better posture"
    ]
    
    created_products = []
    
    for command in test_products:
        result = add_product_via_nl(store_id, command)
        if result and result.get("success"):
            created_products.append(result.get("product"))
        print()  # Empty line between products
    
    # Step 3: List all products
    all_products = list_products(store_id)
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Store ID: {store_id}")
    print(f"Products created: {len(created_products)}")
    print(f"Total products in store: {len(all_products)}")
    print("=" * 60)

if __name__ == "__main__":
    main()
