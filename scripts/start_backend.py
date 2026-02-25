"""Start backend server."""
import subprocess
import sys
import os

def start_backend():
    """Start the FastAPI backend."""
    print("Starting Netatron Bot Backend...")
    print("=" * 60)
    
    # Check if .env exists
    if not os.path.exists(".env"):
        print("ERROR: .env file not found!")
        print("Please create .env file with required configuration.")
        sys.exit(1)
    
    # Start uvicorn
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn",
            "app.main:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload"
        ])
    except KeyboardInterrupt:
        print("\n✓ Server stopped")
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)

if __name__ == "__main__":
    start_backend()
