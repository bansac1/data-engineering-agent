#!/usr/bin/env python3
"""
Test script to verify local setup works without Docker.
"""

import asyncio
import os
import sqlite3
import sys
from pathlib import Path


def test_environment():
    """Test environment configuration."""
    print("🔍 Testing environment setup...")
    
    # Check .env file
    if not Path('.env').exists():
        print("❌ .env file not found")
        return False
    
    # Check data directory
    data_dir = Path('data')
    if not data_dir.exists():
        print("📁 Creating data directory...")
        data_dir.mkdir(exist_ok=True)
    
    print("✅ Environment setup OK")
    return True


def test_python_dependencies():
    """Test Python dependencies."""
    print("🐍 Testing Python dependencies...")
    
    try:
        import fastapi
        import uvicorn
        import sqlalchemy
        import pandas
        import openai
        print("✅ Core Python dependencies OK")
        return True
    except ImportError as e:
        print(f"❌ Missing Python dependency: {e}")
        return False


def test_database_setup():
    """Test SQLite database setup."""
    print("🗄️  Testing database setup...")
    
    try:
        # Test SQLite connection
        db_path = Path('data/aidata.db')
        
        # Create a test connection
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # Test basic operations
        cursor.execute("CREATE TABLE IF NOT EXISTS test (id INTEGER PRIMARY KEY)")
        cursor.execute("INSERT INTO test (id) VALUES (1)")
        cursor.execute("SELECT * FROM test")
        result = cursor.fetchone()
        
        # Cleanup
        cursor.execute("DROP TABLE test")
        conn.commit()
        conn.close()
        
        print("✅ SQLite database OK")
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False


def test_node_dependencies():
    """Test Node.js dependencies."""
    print("📦 Testing Node.js dependencies...")
    
    frontend_dir = Path('frontend')
    if not frontend_dir.exists():
        print("❌ Frontend directory not found")
        return False
    
    node_modules = frontend_dir / 'node_modules'
    if not node_modules.exists():
        print("❌ Node modules not installed. Run: cd frontend && npm install --legacy-peer-deps")
        return False
    
    print("✅ Node.js dependencies OK")
    return True


async def test_backend_import():
    """Test backend can be imported."""
    print("🔧 Testing backend imports...")
    
    try:
        # Add backend to path
        backend_path = Path('backend').absolute()
        if str(backend_path) not in sys.path:
            sys.path.insert(0, str(backend_path))
        
        # Test core imports
        from app.main import app
        from app.core.config import get_settings
        from app.core.database import Base
        
        # Test settings
        settings = get_settings()
        assert settings.database_url.startswith('sqlite:///')
        
        print("✅ Backend imports OK")
        return True
        
    except Exception as e:
        print(f"❌ Backend import failed: {e}")
        return False


def main():
    """Run all tests."""
    print("🧪 Testing AI Data Agent Local Setup\n")
    
    tests = [
        test_environment,
        test_python_dependencies,
        test_database_setup,
        test_node_dependencies,
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
            results.append(False)
        print()
    
    # Test async backend import
    try:
        result = asyncio.run(test_backend_import())
        results.append(result)
    except Exception as e:
        print(f"❌ Async test failed: {e}")
        results.append(False)
    
    print("\n📊 Test Results:")
    print(f"   Passed: {sum(results)}/{len(results)}")
    
    if all(results):
        print("\n🎉 All tests passed! Your local setup is ready.")
        print("\n🚀 Next steps:")
        print("   1. Make sure your OpenAI API key is set in .env")
        print("   2. Run: ./start.sh")
        print("   3. Open: http://localhost:3000")
        return True
    else:
        print("\n💥 Some tests failed. Please fix the issues above.")
        print("\n🔧 Common fixes:")
        print("   • Run: ./dev-setup.sh")
        print("   • Check Python 3.11+ is installed")
        print("   • Check Node.js 18+ is installed")
        print("   • Install backend: cd backend && pip install -e '.[dev]'")
        print("   • Install frontend: cd frontend && npm install --legacy-peer-deps")
        return False


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)