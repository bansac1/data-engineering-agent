"""Job management endpoints."""

from typing import List

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.schemas import (
    DatasetPreview,
    IngestRequest,
    IngestResponse,
    JobResponse,
)
from app.services.job_service import JobService

router = APIRouter()


@router.post("/ingest", response_model=IngestResponse)
async def create_ingest_job(
    request: IngestRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
) -> IngestResponse:
    """Create a new data ingestion job."""
    job_service = JobService(db)
    job = await job_service.create_job(
        source_url=str(request.source_url),
        user_prompt=request.user_prompt,
        dataset_name=request.dataset_name,
        expected_schema=request.expected_schema.model_dump() if request.expected_schema else None,
        licence_hint=request.licence_hint,
    )
    
    # Start job execution in background
    background_tasks.add_task(job_service.execute_job, job.id)
    
    return IngestResponse(job_id=job.id)


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: str,
    db: AsyncSession = Depends(get_db),
) -> JobResponse:
    """Get job status and details."""
    job_service = JobService(db)
    job = await job_service.get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return JobResponse(
        id=job.id,
        status=job.status,
        source_url=job.source_url,
        user_prompt=job.user_prompt,
        dataset_name=job.dataset_name,
        progress_percent=job.progress_percent,
        current_step=job.current_step,
        steps=job.steps,
        dataset_id=job.dataset_id,
        recipe_id=job.recipe_id,
        error_message=job.error_message,
        created_at=job.created_at,
        started_at=job.started_at,
        completed_at=job.completed_at,
    )


@router.get("/{job_id}/preview", response_model=DatasetPreview)
async def get_job_preview(
    job_id: str,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
) -> DatasetPreview:
    """Get preview of job results."""
    job_service = JobService(db)
    preview = await job_service.get_job_preview(job_id, limit)
    
    if not preview:
        raise HTTPException(status_code=404, detail="Preview not available")
    
    return preview


@router.get("/", response_model=List[JobResponse])
async def list_jobs(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
) -> List[JobResponse]:
    """List all jobs."""
    job_service = JobService(db)
    jobs = await job_service.list_jobs(skip=skip, limit=limit)
    
    return [
        JobResponse(
            id=job.id,
            status=job.status,
            source_url=job.source_url,
            user_prompt=job.user_prompt,
            dataset_name=job.dataset_name,
            progress_percent=job.progress_percent,
            current_step=job.current_step,
            steps=job.steps,
            dataset_id=job.dataset_id,
            recipe_id=job.recipe_id,
            error_message=job.error_message,
            created_at=job.created_at,
            started_at=job.started_at,
            completed_at=job.completed_at,
        )
        for job in jobs
    ]