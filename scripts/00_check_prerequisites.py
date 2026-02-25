"""Check prerequisites before running tests."""
import os
import sys
import subprocess
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

print("=" * 60)
print("Checking Prerequisites")
print("=" * 60)
print()

errors = []
warnings = []

# Check PostgreSQL
print("1. Checking PostgreSQL...")
try:
    import psycopg2
    DATABASE_URL = os.getenv("DATABASE_URL")
    if DATABASE_URL:
        from urllib.parse import urlparse
        parsed = urlparse(DATABASE_URL)
        db_host = parsed.hostname or "localhost"
        db_port = parsed.port or 5432
        
        conn = psycopg2.connect(
            host=db_host,
            port=db_port,
            user=parsed.username or "postgres",
            password=parsed.password or "postgres",
            database="postgres",
            connect_timeout=3
        )
        conn.close()
        print("   [OK] PostgreSQL is running")
    else:
        errors.append("DATABASE_URL not set in .env")
        print("   [ERROR] DATABASE_URL not set")
except ImportError:
    errors.append("psycopg2-binary not installed")
    print("   [ERROR] psycopg2-binary not installed (run: pip install psycopg2-binary)")
except Exception as e:
    errors.append(f"PostgreSQL connection failed: {e}")
    print(f"   [ERROR] PostgreSQL connection failed: {e}")
    print("   [TIP] Make sure PostgreSQL is running")

# Check environment variables
print("\n2. Checking environment variables...")
required_vars = [
    "OPENAI_API_KEY",
    "WOO_BASE_URL",
    "WOO_CONSUMER_KEY",
    "WOO_CONSUMER_SECRET",
    "DATABASE_URL"
]

for var in required_vars:
    value = os.getenv(var)
    if value:
        # Mask sensitive values
        if "KEY" in var or "SECRET" in var:
            masked = value[:10] + "..." if len(value) > 10 else "***"
            print(f"   [OK] {var}: {masked}")
        else:
            print(f"   [OK] {var}: {value}")
    else:
        errors.append(f"{var} not set")
        print(f"   [ERROR] {var} not set")

# Check API
print("\n3. Checking API server...")
API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")
try:
    response = requests.get(f"{API_BASE}/health", timeout=5)
    if response.status_code == 200:
        print(f"   [OK] API is running at {API_BASE}")
    else:
        warnings.append(f"API returned status {response.status_code}")
        print(f"   [WARN] API returned status {response.status_code}")
except requests.exceptions.RequestException:
    warnings.append("API is not running")
    print(f"   [WARN] API is not running at {API_BASE}")
    print("   [TIP] Start the backend with: python run.py")

# Check Python packages
print("\n4. Checking Python packages...")
required_packages = [
    "fastapi",
    "uvicorn",
    "pydantic",
    "httpx",
    "psycopg2",
    "sqlalchemy",
    "openai",
    "cryptography",
    "requests"
]

for package in required_packages:
    try:
        if package == "psycopg2":
            __import__("psycopg2")
        else:
            __import__(package.replace("-", "_"))
        print(f"   [OK] {package}")
    except ImportError:
        errors.append(f"{package} not installed")
        print(f"   [ERROR] {package} not installed")

# Summary
print("\n" + "=" * 60)
if errors:
    print("[ERROR] ERRORS FOUND:")
    for error in errors:
        print(f"   - {error}")
    print("\nPlease fix the errors before running tests.")
    sys.exit(1)
elif warnings:
    print("[WARN] WARNINGS:")
    for warning in warnings:
        print(f"   - {warning}")
    print("\n[WARN] Tests may fail due to warnings.")
else:
    print("[OK] All prerequisites met!")
    print("You can now run the tests.")
print("=" * 60)
