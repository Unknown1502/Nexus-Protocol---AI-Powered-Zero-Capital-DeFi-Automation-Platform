#!/usr/bin/env python3
"""
Run the FastAPI server with arbitrage endpoints
"""

import subprocess
import sys
import os

def main():
    """Run the FastAPI server"""
    print("=" * 60)
    print("Starting Nexus Protocol API Server")
    print("=" * 60)
    
    # Change to backend directory
    backend_dir = os.path.join(os.path.dirname(__file__), 'backend')
    os.chdir(backend_dir)
    
    # Run the FastAPI server using uvicorn
    cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "src.arbitrage.arbitrage_api:app",  # Use the arbitrage API
        "--host", "0.0.0.0",
        "--port", "8000",
        "--reload"
    ]
    
    print(f"Running command: {' '.join(cmd)}")
    print("-" * 60)
    print("API will be available at: http://localhost:8000")
    print("API Documentation: http://localhost:8000/docs")
    print("-" * 60)
    
    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\nAPI server stopped")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
