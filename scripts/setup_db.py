"""Database setup script."""
import os
import sys
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    print("ERROR: DATABASE_URL not set in .env")
    sys.exit(1)

def setup_database():
    """Create database and run migrations."""
    print("Setting up database...")
    
    # Parse database URL to get connection details
    # Format: postgresql://user:password@host:port/dbname
    try:
        engine = create_engine(DATABASE_URL, isolation_level="AUTOCOMMIT")
        
        # Read and execute schema
        schema_path = os.path.join(os.path.dirname(__file__), "..", "app", "db", "schema.sql")
        
        if not os.path.exists(schema_path):
            print(f"ERROR: Schema file not found at {schema_path}")
            sys.exit(1)
        
        with open(schema_path, "r", encoding="utf-8") as f:
            schema_sql = f.read()
        
        # Execute schema
        with engine.connect() as conn:
            # Split by semicolon and execute each statement
            statements = [s.strip() for s in schema_sql.split(";") if s.strip()]
            for statement in statements:
                if statement:
                    try:
                        conn.execute(text(statement))
                        print(f"✓ Executed: {statement[:50]}...")
                    except Exception as e:
                        # Ignore "already exists" errors
                        if "already exists" not in str(e).lower():
                            print(f"⚠ Warning: {e}")
        
        print("\n✓ Database setup completed successfully!")
        return True
        
    except Exception as e:
        print(f"ERROR: Failed to setup database: {e}")
        sys.exit(1)

if __name__ == "__main__":
    setup_database()
