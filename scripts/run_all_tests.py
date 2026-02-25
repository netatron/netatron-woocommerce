"""Run all tests in sequence."""
import subprocess
import sys
from pathlib import Path

scripts_dir = Path(__file__).parent

scripts = [
    "01_setup_db.py",
    "02_discover_store.py",
    "03_test_create_product_nl.py",
    "04_test_list_products_nl.py"
]

print("=" * 60)
print("Running All Tests")
print("=" * 60)
print()

for i, script in enumerate(scripts, 1):
    script_path = scripts_dir / script
    if not script_path.exists():
        print(f"[WARN] Script not found: {script}")
        continue
    
    print(f"\n[{i}/{len(scripts)}] Running {script}...")
    print("-" * 60)
    
    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=scripts_dir,
            check=False
        )
        
        if result.returncode != 0:
            print(f"\n[ERROR] {script} failed with exit code {result.returncode}")
            print("Stopping test sequence.")
            sys.exit(1)
        else:
            print(f"\n[OK] {script} completed successfully")
    
    except Exception as e:
        print(f"\n[ERROR] Error running {script}: {e}")
        sys.exit(1)

print("\n" + "=" * 60)
print("[OK] All tests completed!")
print("=" * 60)
