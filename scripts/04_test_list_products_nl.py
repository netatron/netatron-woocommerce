"""Test listing products via natural language commands."""
import os
import sys
import requests
import json
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")

# Load store_id from previous script
store_id_file = Path(__file__).parent / ".store_id"
if not store_id_file.exists():
    print("ERROR: Store ID not found. Run 02_discover_store.py first.")
    sys.exit(1)

with open(store_id_file, 'r') as f:
    store_id = f.read().strip()

print("=" * 60)
print("Test: List Products via Natural Language")
print("=" * 60)
print(f"Store ID: {store_id}")
print(f"API Base: {API_BASE}")
print()

# Test commands
test_commands = [
    {
        "name": "List all products",
        "command": "Show me all products"
    },
    {
        "name": "List published products",
        "command": "List all published products"
    },
    {
        "name": "Search products",
        "command": "Find products with 'Table' in the name"
    }
]

results = []

for i, test in enumerate(test_commands, 1):
    print(f"\n[{i}/{len(test_commands)}] Testing: {test['name']}")
    print(f"Command: {test['command']}")
    
    try:
        response = requests.post(
            f"{API_BASE}/actions/execute",
            json={
                "store_id": store_id,
                "command": test["command"]
            },
            timeout=30
        )
        
        if response.status_code != 200:
            print(f"[ERROR] Failed: {response.status_code}")
            print(response.text)
            results.append({"name": test["name"], "success": False, "error": response.text})
            continue
        
        result = response.json()
        
        if result.get("success"):
            products = result.get("products", [])
            pagination = result.get("pagination", {})
            print(f"[OK] Success! Found {len(products)} products")
            if pagination:
                print(f"   Total: {pagination.get('total', 'N/A')}")
                print(f"   Page: {pagination.get('page', 'N/A')}/{pagination.get('total_pages', 'N/A')}")
            
            if products:
                print(f"\n   Products:")
                for idx, product in enumerate(products[:5], 1):  # Show first 5
                    print(f"   {idx}. {product.get('name', 'N/A')} (ID: {product.get('id', 'N/A')}) - {product.get('price', 'N/A')} PLN")
                if len(products) > 5:
                    print(f"   ... and {len(products) - 5} more")
            
            results.append({
                "name": test["name"],
                "success": True,
                "product_count": len(products),
                "pagination": pagination
            })
        else:
            error = result.get("error", {})
            print(f"[ERROR] Failed: {error.get('message', 'Unknown error')}")
            results.append({
                "name": test["name"],
                "success": False,
                "error": error
            })
    
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Request failed: {e}")
        results.append({"name": test["name"], "success": False, "error": str(e)})
    except Exception as e:
        print(f"[ERROR] Error: {e}")
        results.append({"name": test["name"], "success": False, "error": str(e)})

# Summary
print("\n" + "=" * 60)
print("Test Summary")
print("=" * 60)
success_count = sum(1 for r in results if r.get("success"))
print(f"Success: {success_count}/{len(results)}")
print()

for result in results:
    status = "[OK]" if result.get("success") else "[ERROR]"
    print(f"{status} {result['name']}")
    if result.get("success"):
        print(f"   Products found: {result.get('product_count', 0)}")
    else:
        print(f"   Error: {result.get('error', 'Unknown')}")

print("=" * 60)
