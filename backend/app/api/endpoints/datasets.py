"""Dataset management endpoints."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.schemas import DatasetPreview, DatasetResponse
from app.services.dataset_service import DatasetService

router = APIRouter()


@router.get("/", response_model=List[DatasetResponse])
async def list_datasets(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
) -> List[DatasetResponse]:
    """List all datasets."""
    dataset_service = DatasetService(db)
    datasets = await dataset_service.list_datasets(skip=skip, limit=limit)
    
    return [
        DatasetResponse(
            id=dataset.id,
            name=dataset.name,
            version=dataset.version,
            format=dataset.format,
            row_count=dataset.row_count,
            column_count=dataset.column_count,
            file_size_bytes=dataset.file_size_bytes,
            schema_json=dataset.schema_json,
            created_at=dataset.created_at,
            source_url=dataset.source_url,
            licence=dataset.licence,
            description=dataset.description,
        )
        for dataset in datasets
    ]


@router.get("/{dataset_id}", response_model=DatasetResponse)
async def get_dataset(
    dataset_id: str,
    db: AsyncSession = Depends(get_db),
) -> DatasetResponse:
    """Get dataset metadata."""
    dataset_service = DatasetService(db)
    dataset = await dataset_service.get_dataset(dataset_id)
    
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    return DatasetResponse(
        id=dataset.id,
        name=dataset.name,
        version=dataset.version,
        format=dataset.format,
        row_count=dataset.row_count,
        column_count=dataset.column_count,
        file_size_bytes=dataset.file_size_bytes,
        schema_json=dataset.schema_json,
        created_at=dataset.created_at,
        source_url=dataset.source_url,
        licence=dataset.licence,
        description=dataset.description,
    )


@router.get("/{dataset_id}/sample", response_model=DatasetPreview)
async def get_dataset_sample(
    dataset_id: str,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
) -> DatasetPreview:
    """Get dataset sample rows."""
    dataset_service = DatasetService(db)
    preview = await dataset_service.get_dataset_sample(dataset_id, limit)
    
    if not preview:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    return preview


@router.get("/{dataset_id}/download")
async def download_dataset(
    dataset_id: str,
    fmt: str = "csv",
    db: AsyncSession = Depends(get_db),
) -> Response:
    """Download dataset in specified format."""
    dataset_service = DatasetService(db)
    
    if fmt not in ["csv", "parquet"]:
        raise HTTPException(status_code=400, detail="Format must be csv or parquet")
    
    file_content, filename, media_type = await dataset_service.download_dataset(
        dataset_id, fmt
    )
    
    if not file_content:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    return Response(
        content=file_content,
        media_type=media_type,
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )