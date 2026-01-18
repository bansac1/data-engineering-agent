"""Agent orchestration service."""

import asyncio
from typing import Any, Dict, List

from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.executor import AgentExecutor
from app.agent.planner import AgentPlanner
from app.models.schemas import JobStatus
from app.services.job_service import JobService


class AgentService:
    """Service for orchestrating the AI agent."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.planner = AgentPlanner()
        self.executor = AgentExecutor(db)
    
    async def execute_job(self, job_id: str) -> None:
        """Execute a job using the AI agent."""
        job_service = JobService(self.db)
        
        try:
            # Update job status to running
            await job_service.update_job_status(
                job_id, JobStatus.RUNNING, progress_percent=0.0, current_step="planning"
            )
            
            # Get job details
            job = await job_service.get_job(job_id)
            if not job:
                raise Exception("Job not found")
            
            # Create execution plan
            plan = await self.planner.create_plan(
                source_url=job.source_url,
                user_prompt=job.user_prompt,
                expected_schema=job.expected_schema,
            )
            
            # Update job with plan
            job.steps = [step.model_dump() for step in plan.steps]
            await self.db.commit()
            
            # Execute plan
            result = await self.executor.execute_plan(job_id, plan)
            
            if result.success:
                await job_service.update_job_status(
                    job_id,
                    JobStatus.SUCCEEDED,
                    progress_percent=100.0,
                    current_step="completed",
                )
                
                # Update job with results
                job.dataset_id = result.dataset_id
                job.recipe_id = result.recipe_id
                await self.db.commit()
            else:
                await job_service.update_job_status(
                    job_id,
                    JobStatus.FAILED,
                    error_message=result.error_message,
                )
        
        except Exception as e:
            await job_service.update_job_status(
                job_id,
                JobStatus.FAILED,
                error_message=str(e),
            )