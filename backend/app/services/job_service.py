"""Job management service."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import Job
from app.models.schemas import DatasetPreview, JobStatus
class JobService:
    """Service for managing ingestion jobs."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_job(
        self,
        source_url: str,
        user_prompt: str,
        dataset_name: Optional[str] = None,
        expected_schema: Optional[Dict[str, Any]] = None,
        licence_hint: Optional[str] = None,
        created_by: Optional[str] = None,
    ) -> Job:
        """Create a new ingestion job."""
        job = Job(
            source_url=source_url,
            user_prompt=user_prompt,
            dataset_name=dataset_name,
            expected_schema=expected_schema,
            licence_hint=licence_hint,
            created_by=created_by,
            status=JobStatus.QUEUED,
        )
        
        self.db.add(job)
        await self.db.commit()
        await self.db.refresh(job)
        
        return job
    
    async def get_job(self, job_id: str) -> Optional[Job]:
        """Get job by ID."""
        result = await self.db.execute(select(Job).where(Job.id == job_id))
        return result.scalar_one_or_none()
    
    async def list_jobs(self, skip: int = 0, limit: int = 100) -> List[Job]:
        """List jobs with pagination."""
        result = await self.db.execute(
            select(Job).order_by(Job.created_at.desc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all())
    
    async def update_job_status(
        self,
        job_id: str,
        status: JobStatus,
        progress_percent: Optional[float] = None,
        current_step: Optional[str] = None,
        error_message: Optional[str] = None,
    ) -> Optional[Job]:
        """Update job status and progress."""
        job = await self.get_job(job_id)
        if not job:
            return None
        
        job.status = status
        if progress_percent is not None:
            job.progress_percent = progress_percent
        if current_step is not None:
            job.current_step = current_step
        if error_message is not None:
            job.error_message = error_message
        
        # Update timestamps
        if status == JobStatus.RUNNING and not job.started_at:
            job.started_at = datetime.now()
        elif status in [JobStatus.SUCCEEDED, JobStatus.FAILED]:
            job.completed_at = datetime.now()
        
        await self.db.commit()
        await self.db.refresh(job)
        
        return job
    
    async def execute_job(self, job_id: str) -> None:
        """Execute job using the agent service."""
        # Import here to avoid circular import
        from app.services.agent_service import AgentService
        agent_service = AgentService(self.db)
        await agent_service.execute_job(job_id)
    
    async def get_job_preview(
        self, job_id: str, limit: int = 100
    ) -> Optional[DatasetPreview]:
        """Get preview of job results."""
        job = await self.get_job(job_id)
        if not job or not job.dataset_id:
            return None
        
        # Get preview from dataset service
        from app.services.dataset_service import DatasetService
        dataset_service = DatasetService(self.db)
        return await dataset_service.get_dataset_sample(job.dataset_id, limit)