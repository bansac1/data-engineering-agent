"""Dataset management service."""

import os
from typing import List, Optional, Tuple

import pandas as pd
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models.database import Dataset
from app.models.schemas import ColumnSchema, DatasetPreview, DatasetSchema

settings = get_settings()


class DatasetService:
    """Service for managing datasets."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_dataset(self, dataset_id: str) -> Optional[Dataset]:
        """Get dataset by ID."""
        result = await self.db.execute(select(Dataset).where(Dataset.id == dataset_id))
        return result.scalar_one_or_none()
    
    async def list_datasets(self, skip: int = 0, limit: int = 100) -> List[Dataset]:
        """List datasets with pagination."""
        result = await self.db.execute(
            select(Dataset).order_by(Dataset.created_at.desc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all())
    
    async def get_dataset_sample(
        self, dataset_id: str, limit: int = 100
    ) -> Optional[DatasetPreview]:
        """Get sample rows from dataset."""
        dataset = await self.get_dataset(dataset_id)
        if not dataset:
            return None
        
        try:
            # Read parquet file
            df = pd.read_parquet(dataset.storage_uri, engine='pyarrow')
            
            # Get sample rows
            sample_df = df.head(limit)
            rows = sample_df.to_dict('records')
            
            # Convert schema
            columns = []
            for col_name, dtype in df.dtypes.items():
                columns.append(ColumnSchema(
                    name=col_name,
                    type=self._pandas_to_schema_type(dtype),
                    nullable=True,  # TODO: Check actual nullability
                ))
            
            schema = DatasetSchema(columns=columns)
            
            return DatasetPreview(
                rows=rows,
                schema=schema,
                total_rows=len(df),
                issues=[],
            )
        
        except Exception as e:
            return None
    
    async def download_dataset(
        self, dataset_id: str, format: str
    ) -> Optional[Tuple[bytes, str, str]]:
        """Download dataset in specified format."""
        dataset = await self.get_dataset(dataset_id)
        if not dataset:
            return None
        
        try:
            df = pd.read_parquet(dataset.storage_uri, engine='pyarrow')
            
            if format == "csv":
                content = df.to_csv(index=False).encode('utf-8')
                filename = f"{dataset.name}_v{dataset.version}.csv"
                media_type = "text/csv"
            elif format == "parquet":
                with open(dataset.storage_uri, 'rb') as f:
                    content = f.read()
                filename = f"{dataset.name}_v{dataset.version}.parquet"
                media_type = "application/octet-stream"
            else:
                return None
            
            return content, filename, media_type
        
        except Exception as e:
            return None
    
    def _pandas_to_schema_type(self, dtype) -> str:
        """Convert pandas dtype to schema type."""
        dtype_str = str(dtype)
        
        if 'int' in dtype_str:
            return 'int'
        elif 'float' in dtype_str:
            return 'float'
        elif 'bool' in dtype_str:
            return 'boolean'
        elif 'datetime' in dtype_str:
            return 'datetime'
        else:
            return 'string'