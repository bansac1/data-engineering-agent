#!/usr/bin/env python3
"""
Test script to verify API endpoints are working.
"""

import json
import subprocess
import sys

def test_endpoint(method, url, data=None):
    """Test an API endpoint."""
    cmd = ['curl', '-s']
    
    if method == 'POST':
        cmd.extend(['-X', 'POST'])
        cmd.extend(['-H', 'Content-Type: application/json'])
        if data:
            cmd.extend(['-d', json.dumps(data)])
    
    cmd.append(url)
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "Timeout"

def main():
    """Test API endpoints."""
    print("🧪 Testing API endpoints...\n")
    
    base_url = "http://localhost:8000/api"
    
    tests = [
        ("GET", f"{base_url}/jobs/", None, "List jobs"),
        ("GET", f"{base_url}/datasets/", None, "List datasets"),
        ("POST", f"{base_url}/jobs/ingest", {
            "source_url": "https://example.com/test.csv",
            "user_prompt": "Test API endpoint"
        }, "Create job"),
    ]
    
    results = []
    
    for method, url, data, description in tests:
        print(f"Testing {description}...")
        success, stdout, stderr = test_endpoint(method, url, data)
        
        if success:
            try:
                # Try to parse as JSON
                json.loads(stdout)
                print(f"✅ {description} - OK")
                results.append(True)
            except json.JSONDecodeError:
                if stdout.strip():
                    print(f"✅ {description} - OK (non-JSON response)")
                    results.append(True)
                else:
                    print(f"❌ {description} - Empty response")
                    results.append(False)
        else:
            print(f"❌ {description} - Failed")
            if stderr:
                print(f"   Error: {stderr}")
            results.append(False)
    
    print()
    if all(results):
        print("🎉 All API endpoints are working!")
        return True
    else:
        print("💥 Some API endpoints failed.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)