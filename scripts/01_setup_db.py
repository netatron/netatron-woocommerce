"""Setup database - create database and run migrations."""
import os
import sys
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    print("ERROR: DATABASE_URL not set in .env")
    sys.exit(1)

# Parse DATABASE_URL
# Format: postgresql://user:password@host:port/dbname
from urllib.parse import urlparse
parsed = urlparse(DATABASE_URL)

db_user = parsed.username or "postgres"
db_password = parsed.password or "postgres"
db_host = parsed.hostname or "localhost"
db_port = parsed.port or 5432
db_name = parsed.path[1:] if parsed.path else "netatron"

print(f"Connecting to PostgreSQL at {db_host}:{db_port}...")

try:
    # Connect to postgres database to create target database
    conn = psycopg2.connect(
        host=db_host,
        port=db_port,
        user=db_user,
        password=db_password,
        database="postgres"
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()
    
    # Check if database exists
    cursor.execute(f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'")
    exists = cursor.fetchone()
    
    if not exists:
        print(f"Creating database '{db_name}'...")
        cursor.execute(f'CREATE DATABASE {db_name}')
        print(f"Database '{db_name}' created successfully!")
    else:
        print(f"Database '{db_name}' already exists.")
    
    cursor.close()
    conn.close()
    
    # Now connect to the target database and run migrations
    print(f"Connecting to database '{db_name}'...")
    conn = psycopg2.connect(
        host=db_host,
        port=db_port,
        user=db_user,
        password=db_password,
        database=db_name
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()
    
    # Read and execute schema.sql
    schema_path = Path(__file__).parent.parent / "app" / "db" / "schema.sql"
    print(f"Running migrations from {schema_path}...")
    
    with open(schema_path, 'r', encoding='utf-8') as f:
        schema_sql = f.read()
    
    cursor.execute(schema_sql)
    print("Migrations completed successfully!")
    
    cursor.close()
    conn.close()
    
    print("\n[OK] Database setup completed!")
    
except psycopg2.OperationalError as e:
    print(f"ERROR: Could not connect to PostgreSQL: {e}")
    print("\nMake sure PostgreSQL is running and credentials are correct.")
    sys.exit(1)
except Exception as e:
    print(f"ERROR: {e}")
    sys.exit(1)
