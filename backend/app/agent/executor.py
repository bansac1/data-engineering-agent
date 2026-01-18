"""Agent executor for running execution plans."""

import os
from typing import Any, Dict, Optional

from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.planner import ExecutionPlan, PlanStep
from app.agent.tools.fetch import FetchTool
from app.agent.tools.detect_format import DetectFormatTool
from app.agent.tools.parse import ParseTool
from app.agent.tools.profile import ProfileTool
from app.agent.tools.propose_schema import ProposeSchemaTools
from app.agent.tools.normalise import NormaliseTool
from app.agent.tools.validate import ValidateTool
from app.agent.tools.load import LoadTool
from app.core.config import get_settings

settings = get_settings()


class ExecutionResult(BaseModel):
    """Result of plan execution."""
    success: bool
    dataset_id: Optional[str] = None
    recipe_id: Optional[str] = None
    error_message: Optional[str] = None
    artifacts: Dict[str, Any] = {}


class AgentExecutor:
    """Execute agent plans using available tools."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.tools = {
            "fetch": FetchTool(),
            "detect_format": DetectFormatTool(),
            "parse": ParseTool(),
            "profile": ProfileTool(),
            "propose_schema": ProposeSchemaTools(),
            "normalise": NormaliseTool(),
            "validate": ValidateTool(),
            "load": LoadTool(db),
        }
        self.context = {}  # Shared context between tools
    
    async def execute_plan(self, job_id: str, plan: ExecutionPlan) -> ExecutionResult:
        """Execute the complete plan."""
        try:
            self.context = {"job_id": job_id}
            
            for i, step in enumerate(plan.steps):
                print(f"Executing step {i+1}/{len(plan.steps)}: {step.tool}")
                
                # Execute step
                result = await self.execute_step(step)
                
                # Update context with result
                self.context[f"{step.tool}_result"] = result
                
                # Broadcast progress update
                progress = ((i + 1) / len(plan.steps)) * 100
                await self._broadcast_progress(job_id, step.tool, progress)
            
            # Extract final results
            load_result = self.context.get("load_result", {})
            
            return ExecutionResult(
                success=True,
                dataset_id=load_result.get("dataset_id"),
                recipe_id=load_result.get("recipe_id"),
                artifacts=self.context,
            )
        
        except Exception as e:
            return ExecutionResult(
                success=False,
                error_message=str(e),
                artifacts=self.context,
            )
    
    async def execute_step(self, step: PlanStep) -> Dict[str, Any]:
        """Execute a single step."""
        tool = self.tools.get(step.tool)
        if not tool:
            raise ValueError(f"Unknown tool: {step.tool}")
        
        # Pass context and step args to tool
        return await tool.execute(self.context, **step.args)
    
    async def _broadcast_progress(self, job_id: str, step: str, progress: float):
        """Broadcast progress update via WebSocket."""
        from app.api.endpoints.websocket import broadcast_job_update
        
        await broadcast_job_update(job_id, {
            "type": "progress",
            "step": step,
            "progress": progress,
        })