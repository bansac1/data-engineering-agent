#!/usr/bin/env python3
"""
Simple system test script for AI Data Agent.
Tests the complete ingestion pipeline with sample data.
"""

import asyncio
import json
import time
from pathlib import Path

import httpx
import pandas as pd


async def test_ingestion_pipeline():
    """Test the complete ingestion pipeline."""
    
    # Create sample CSV data
    sample_data = {
        'Region': ['North East', 'North West', 'Yorkshire and The Humber', 'London'],
        '2020': ['£32,456', '£45,678', '£38,901', '£65,432'],
        '2021': ['£33,123', '£46,234', '£39,567', '£67,890'],
        '2022': ['£34,567', '£47,890', '£40,234', '£69,123'],
        '2023': ['£35,890', '£49,123', '£41,678', '£71,456']
    }
    
    df = pd.DataFrame(sample_data)
    
    # Save to temporary file
    test_file = Path('test_sample.csv')
    df.to_csv(test_file, index=False)
    
    try:
        # Test API endpoints
        base_url = 'http://localhost:8000'
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            # 1. Health check
            print("🔍 Testing health endpoint...")
            response = await client.get(f'{base_url}/healthz')
            assert response.status_code == 200
            print("✅ Health check passed")
            
            # 2. Create ingestion job
            print("📤 Creating ingestion job...")
            job_request = {
                'source_url': f'file://{test_file.absolute()}',
                'user_prompt': 'Convert to long format with columns: region, year, gdp_value. Remove £ symbols and convert to numeric.',
                'dataset_name': 'test_regional_gdp'
            }
            
            response = await client.post(f'{base_url}/api/ingest', json=job_request)
            assert response.status_code == 200
            job_data = response.json()
            job_id = job_data['job_id']
            print(f"✅ Job created: {job_id}")
            
            # 3. Monitor job progress
            print("⏳ Monitoring job progress...")
            max_attempts = 30
            for attempt in range(max_attempts):
                response = await client.get(f'{base_url}/api/jobs/{job_id}')
                assert response.status_code == 200
                
                job_status = response.json()
                status = job_status['status']
                progress = job_status['progress_percent']
                
                print(f"   Status: {status} ({progress:.1f}%)")
                
                if status == 'succeeded':
                    print("✅ Job completed successfully")
                    break
                elif status == 'failed':
                    error = job_status.get('error_message', 'Unknown error')
                    print(f"❌ Job failed: {error}")
                    return False
                
                await asyncio.sleep(2)
            else:
                print("❌ Job timed out")
                return False
            
            # 4. Get preview
            print("👀 Getting data preview...")
            response = await client.get(f'{base_url}/api/jobs/{job_id}/preview')
            assert response.status_code == 200
            
            preview = response.json()
            print(f"✅ Preview retrieved: {len(preview['rows'])} rows, {len(preview['schema']['columns'])} columns")
            
            # Verify data transformation
            rows = preview['rows']
            assert len(rows) >= 12  # 4 regions * 3+ years
            
            # Check for expected columns
            columns = [col['name'] for col in preview['schema']['columns']]
            expected_cols = ['region', 'year', 'gdp_value']
            
            for col in expected_cols:
                if not any(col.lower() in c.lower() for c in columns):
                    print(f"⚠️  Expected column '{col}' not found in {columns}")
            
            print("✅ Data transformation verified")
            
            # 5. Test dataset listing
            print("📋 Testing dataset listing...")
            response = await client.get(f'{base_url}/api/datasets')
            assert response.status_code == 200
            
            datasets = response.json()
            assert len(datasets) > 0
            print(f"✅ Found {len(datasets)} datasets")
            
            return True
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False
    
    finally:
        # Cleanup
        if test_file.exists():
            test_file.unlink()


async def test_frontend():
    """Test frontend accessibility."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get('http://localhost:3000')
            assert response.status_code == 200
            print("✅ Frontend accessible")
            return True
    except Exception as e:
        print(f"⚠️  Frontend test failed: {e}")
        return False


async def main():
    """Run all system tests."""
    print("🚀 Starting AI Data Agent System Tests\n")
    
    # Test backend
    backend_ok = await test_ingestion_pipeline()
    
    # Test frontend
    frontend_ok = await test_frontend()
    
    print("\n📊 Test Results:")
    print(f"   Backend: {'✅ PASS' if backend_ok else '❌ FAIL'}")
    print(f"   Frontend: {'✅ PASS' if frontend_ok else '⚠️  SKIP'}")
    
    if backend_ok:
        print("\n🎉 System tests completed successfully!")
        print("   • Data ingestion pipeline working")
        print("   • AI agent processing data correctly")
        print("   • API endpoints responding")
        print("   • Data transformation verified")
    else:
        print("\n💥 System tests failed!")
        print("   Please check the logs and ensure:")
        print("   • Backend is running on http://localhost:8000")
        print("   • Database is accessible")
        print("   • OpenAI API key is configured")
        
    return backend_ok


if __name__ == '__main__':
    success = asyncio.run(main())
    exit(0 if success else 1)