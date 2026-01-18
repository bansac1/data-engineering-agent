"""Pydantic schemas for API requests and responses."""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, HttpUrl


class JobStatus(str, Enum):
    """Job status enumeration."""
    QUEUED = "queued"
    RUNNING = "running"
    NEEDS_USER_INPUT = "needs_user_input"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class ColumnSchema(BaseModel):
    """Column schema definition."""
    name: str
    type: str  # string, int, float, datetime, boolean
    nullable: bool = True
    description: Optional[str] = None


class DatasetSchema(BaseModel):
    """Dataset schema definition."""
    columns: List[ColumnSchema]
    primary_key: Optional[List[str]] = None


class IngestRequest(BaseModel):
    """Request to ingest a dataset."""
    source_url: HttpUrl
    user_prompt: str
    dataset_name: Optional[str] = None
    expected_schema: Optional[DatasetSchema] = None
    licence_hint: Optional[str] = None


class IngestResponse(BaseModel):
    """Response from ingest request."""
    job_id: str


class JobStep(BaseModel):
    """Job execution step."""
    tool: str
    args: Dict[str, Any] = Field(default_factory=dict)
    status: str = "planned"  # planned, running, completed, failed
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error: Optional[str] = None
    result: Optional[Dict[str, Any]] = None


class JobResponse(BaseModel):
    """Job status response."""
    id: str
    status: JobStatus
    source_url: str
    user_prompt: str
    dataset_name: Optional[str] = None
    progress_percent: float
    current_step: Optional[str] = None
    steps: List[JobStep] = Field(default_factory=list)
    dataset_id: Optional[str] = None
    recipe_id: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class DatasetPreview(BaseModel):
    """Dataset preview with sample rows."""
    rows: List[Dict[str, Any]]
    schema: DatasetSchema
    total_rows: int
    issues: List[str] = Field(default_factory=list)


class DatasetResponse(BaseModel):
    """Dataset metadata response."""
    id: str
    name: str
    version: int
    format: str
    row_count: int
    column_count: int
    file_size_bytes: int
    schema_json: Dict[str, Any]
    created_at: datetime
    source_url: Optional[str] = None
    licence: Optional[str] = None
    description: Optional[str] = None


class RecipeResponse(BaseModel):
    """Recipe response."""
    id: str
    dataset_id: str
    version: int
    yaml_text: str
    hash: str
    created_at: datetime


class QualityReportResponse(BaseModel):
    """Quality report response."""
    id: str
    job_id: str
    dataset_id: Optional[str] = None
    rules_applied: List[str]
    pass_rate: float
    total_rows: int
    passed_rows: int
    failed_rows: int
    issues: List[Dict[str, Any]]
    created_at: datetime


class ChatMessage(BaseModel):
    """Chat message for iteration."""
    role: str  # user, assistant, system
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)


class ChatRequest(BaseModel):
    """Chat request for dataset iteration."""
    message: str
    job_id: Optional[str] = None
    dataset_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Chat response with suggested actions."""
    message: str
    suggested_actions: List[Dict[str, Any]] = Field(default_factory=list)
    updated_recipe: Optional[str] = None