"""AI Agent planner for creating execution plans."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel

from app.services.llm_client import LLMClient


class PlanStep(BaseModel):
    """Individual step in execution plan."""
    tool: str
    args: Dict[str, Any] = {}
    description: str = ""


class ExecutionPlan(BaseModel):
    """Complete execution plan."""
    steps: List[PlanStep]
    target_schema: Optional[Dict[str, Any]] = None
    notes: str = ""
    assumptions: List[str] = []
    risks: List[str] = []


class AgentPlanner:
    """AI-powered execution planner."""
    
    def __init__(self):
        self.llm_client = LLMClient()
    
    async def create_plan(
        self,
        source_url: str,
        user_prompt: str,
        expected_schema: Optional[Dict[str, Any]] = None,
    ) -> ExecutionPlan:
        """Create execution plan for data ingestion."""
        
        system_prompt = """You are an expert UK public-sector data ingestion engineer. 
        Handle ONS/OECD quirks (multi-row headers, footnotes, special missing codes). 
        Prefer reproducibility, auditability, and safe defaults. 
        If ambiguous, propose options and note assumptions.
        
        Create a structured execution plan with these available tools:
        - fetch: Download file from URL
        - detect_format: Identify file format (CSV/Excel/JSON/PDF/etc)
        - parse: Parse file based on format
        - profile: Analyze data types, patterns, quality
        - propose_schema: Map to canonical column names and types
        - normalise: Transform data (wide->long, units, regions)
        - validate: Check data quality rules
        - load: Save to storage with metadata
        - preview: Generate sample for user review
        """
        
        user_message = f"""
        Source URL: {source_url}
        User Request: {user_prompt}
        Expected Schema: {expected_schema or "Not specified"}
        
        Create an execution plan as JSON with:
        - steps: List of {{"tool": "name", "args": {{}}, "description": "what this does"}}
        - target_schema: Expected output schema if inferrable
        - notes: Key assumptions about the data source
        - assumptions: List of assumptions made
        - risks: Potential issues to watch for
        """
        
        response = await self.llm_client.structured_completion(
            system_prompt=system_prompt,
            user_prompt=user_message,
            response_model=ExecutionPlan,
        )
        
        return response