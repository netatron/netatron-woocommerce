"""Test creating products via natural language commands."""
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
print("Test: Create Products via Natural Language")
print("=" * 60)
print(f"Store ID: {store_id}")
print(f"API Base: {API_BASE}")
print()

# Test commands
test_commands = [
    {
        "name": "Wooden Table",
        "command": "Add a product called Wooden Table for 499 PLN with description 'Beautiful handcrafted wooden table'"
    },
    {
        "name": "Office Chair",
        "command": "Create a product named Office Chair priced at 299.99 PLN, status publish, with category Furniture"
    },
    {
        "name": "Laptop Stand",
        "command": "Add product Laptop Stand for 89.50 PLN, featured product, with tag Electronics"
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
            product = result.get("product", {})
            product_id = result.get("product_id")
            print(f"[OK] Success! Product created:")
            print(f"   ID: {product_id}")
            print(f"   Name: {product.get('name', 'N/A')}")
            print(f"   Price: {product.get('price', 'N/A')}")
            print(f"   Status: {product.get('status', 'N/A')}")
            results.append({
                "name": test["name"],
                "success": True,
                "product_id": product_id,
                "product": product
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
        print(f"   Product ID: {result.get('product_id')}")
    else:
        print(f"   Error: {result.get('error', 'Unknown')}")

print("=" * 60)

# Save results
results_file = Path(__file__).parent / ".test_results.json"
with open(results_file, 'w') as f:
    json.dump(results, f, indent=2)
print(f"\nResults saved to {results_file}")
