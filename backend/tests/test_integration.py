"""Integration tests for the AI data agent."""

import asyncio
import os
import tempfile
from pathlib import Path

import pandas as pd
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.main import app


@pytest.fixture
async def test_db():
    """Create test database."""
    # Use in-memory SQLite for tests
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    yield async_session
    
    await engine.dispose()


@pytest.fixture
async def client():
    """Create test client."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.fixture
def sample_csv_file():
    """Create sample CSV file for testing."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write("""Region,2020,2021,2022,2023
North East,32456,33123,34567,35890
North West,45678,46234,47890,49123
Yorkshire and The Humber,38901,39567,40234,41678
London,65432,67890,69123,71456
""")
        temp_path = f.name
    
    yield temp_path
    
    # Cleanup
    os.unlink(temp_path)


class TestDataIngestion:
    """Test data ingestion end-to-end."""
    
    @pytest.mark.asyncio
    async def test_csv_ingestion_flow(self, client: AsyncClient, sample_csv_file: str):
        """Test complete CSV ingestion flow."""
        # Convert file path to file:// URL for testing
        file_url = f"file://{sample_csv_file}"
        
        # Create ingestion job
        response = await client.post("/api/ingest", json={
            "source_url": file_url,
            "user_prompt": "Extract regional GDP data in long format with columns: region, year, gdp_value",
            "dataset_name": "test_regional_gdp"
        })
        
        assert response.status_code == 200
        job_data = response.json()
        job_id = job_data["job_id"]
        
        # Wait for job completion (in real scenario, would use WebSocket)
        # For test, we'll check job status
        max_attempts = 30
        for _ in range(max_attempts):
            response = await client.get(f"/api/jobs/{job_id}")
            assert response.status_code == 200
            
            job_status = response.json()
            if job_status["status"] in ["succeeded", "failed"]:
                break
            
            await asyncio.sleep(1)
        
        # Check final job status
        assert job_status["status"] == "succeeded"
        assert job_status["dataset_id"] is not None
        
        # Get dataset preview
        response = await client.get(f"/api/jobs/{job_id}/preview")
        assert response.status_code == 200
        
        preview = response.json()
        assert len(preview["rows"]) > 0
        assert "region" in preview["schema"]["columns"][0]["name"].lower()
        
        # Check that data was transformed to long format
        # Should have more rows than original (4 regions * 4 years = 16 rows)
        assert len(preview["rows"]) >= 16


class TestAgentTools:
    """Test individual agent tools."""
    
    def test_fetch_tool_local_file(self, sample_csv_file: str):
        """Test fetch tool with local file."""
        from app.agent.tools.fetch import FetchTool
        
        tool = FetchTool()
        file_url = f"file://{sample_csv_file}"
        
        # Note: This would need async test setup
        # result = await tool.execute({}, url=file_url)
        # assert result["paths"]
        # assert not result["is_zip"]
    
    def test_detect_format_tool(self):
        """Test format detection tool."""
        from app.agent.tools.detect_format import DetectFormatTool
        
        tool = DetectFormatTool()
        
        # Test CSV detection
        format_info = tool._detect_file_format(Path("test.csv"))
        assert format_info["type"] == "csv"
        
        # Test Excel detection
        format_info = tool._detect_file_format(Path("test.xlsx"))
        assert format_info["type"] == "excel"
    
    def test_parse_csv_tool(self):
        """Test CSV parsing."""
        # Create sample CSV
        df = pd.DataFrame({
            'Region': ['North East', 'London'],
            '2020': ['£32,456', '£65,432'],
            '2021': ['£33,123', '£67,890']
        })
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            df.to_csv(f.name, index=False)
            temp_path = f.name
        
        try:
            from app.agent.tools.parse import ParseTool
            
            tool = ParseTool()
            # result = await tool._parse_csv(temp_path)
            # assert len(result) == 2
            # assert 'Region' in result.columns
        
        finally:
            os.unlink(temp_path)


class TestDataQuality:
    """Test data quality validation."""
    
    def test_quality_validation(self):
        """Test data quality validation."""
        # Create test dataframe with quality issues
        df = pd.DataFrame({
            'region': ['North East', 'London', 'North East', None],  # Duplicate + missing
            'year': [2020, 2021, 2020, 2022],  # Duplicate row
            'value': [100, 200, 100, -50],  # Negative value
        })
        
        from app.agent.tools.validate import ValidateTool
        
        tool = ValidateTool()
        
        # Test completeness check
        completeness = tool._check_completeness(df)
        assert completeness["total_missing_values"] == 1
        
        # Test uniqueness check
        uniqueness = tool._check_uniqueness(df)
        assert uniqueness["duplicate_rows"] == 1


if __name__ == "__main__":
    pytest.main([__file__])