#!/usr/bin/env python3
"""
Simple backend runner script that handles Python path correctly.
"""

import os
import sys
import subprocess
from pathlib import Path

def main():
    """Run the backend with proper virtual environment activation."""
    
    # Get paths
    project_root = Path(__file__).parent
    backend_dir = project_root / "backend"
    venv_python = backend_dir / "venv" / "bin" / "python"
    
    # Check if virtual environment exists
    if not venv_python.exists():
        print("❌ Virtual environment not found. Run ./dev-setup.sh first")
        sys.exit(1)
    
    # Set environment variables
    env = os.environ.copy()
    env["PYTHONPATH"] = str(backend_dir)
    
    # Run uvicorn with the virtual environment python
    cmd = [
        str(venv_python), "-m", "uvicorn",
        "app.main:app",
        "--host", "0.0.0.0",
        "--port", "8000",
        "--reload",
        "--reload-dir", str(backend_dir)
    ]
    
    print(f"🚀 Starting backend server...")
    print(f"   Command: {' '.join(cmd)}")
    
    # Change to backend directory
    os.chdir(backend_dir)
    
    # Run the command
    try:
        subprocess.run(cmd, env=env, check=True)
    except KeyboardInterrupt:
        print("\n🛑 Backend server stopped")
    except subprocess.CalledProcessError as e:
        print(f"❌ Backend failed to start: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()