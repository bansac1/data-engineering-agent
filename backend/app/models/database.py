"""SQLAlchemy database models."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import uuid4

from sqlalchemy import JSON, DateTime, Float, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Job(Base):
    """Job execution model."""
    
    __tablename__ = "jobs"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4())
    )
    status: Mapped[str] = mapped_column(String(50), default="queued")
    source_url: Mapped[str] = mapped_column(Text)
    user_prompt: Mapped[str] = mapped_column(Text)
    dataset_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    expected_schema: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    licence_hint: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # Progress tracking
    progress_percent: Mapped[float] = mapped_column(Float, default=0.0)
    current_step: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    steps: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list)
    
    # Results
    dataset_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    recipe_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # Metadata
    created_by: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)


class Dataset(Base):
    """Dataset model."""
    
    __tablename__ = "datasets"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4())
    )
    name: Mapped[str] = mapped_column(String(255))
    version: Mapped[int] = mapped_column(Integer, default=1)
    format: Mapped[str] = mapped_column(String(50), default="parquet")
    
    # Storage
    storage_uri: Mapped[str] = mapped_column(Text)
    
    # Schema and stats
    schema_json: Mapped[Dict[str, Any]] = mapped_column(JSON)
    row_count: Mapped[int] = mapped_column(Integer)
    column_count: Mapped[int] = mapped_column(Integer)
    file_size_bytes: Mapped[int] = mapped_column(Integer)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    
    # Metadata
    source_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    licence: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class Recipe(Base):
    """Recipe model for reproducible pipelines."""
    
    __tablename__ = "recipes"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4())
    )
    dataset_id: Mapped[str] = mapped_column(String(255))
    version: Mapped[int] = mapped_column(Integer, default=1)
    
    # Recipe content
    yaml_text: Mapped[str] = mapped_column(Text)
    hash: Mapped[str] = mapped_column(String(64))  # SHA-256 hash
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())


class LineageEvent(Base):
    """Lineage tracking for audit trails."""
    
    __tablename__ = "lineage_events"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4())
    )
    job_id: Mapped[str] = mapped_column(String(255))
    step: Mapped[str] = mapped_column(String(100))
    
    # Input/Output tracking
    input_uri: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    output_uri: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    columns_map: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    
    # Event metadata (renamed to avoid SQLAlchemy conflict)
    event_metadata: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=func.now())


class QualityReport(Base):
    """Data quality assessment results."""
    
    __tablename__ = "quality_reports"
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4())
    )
    job_id: Mapped[str] = mapped_column(String(255))
    dataset_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    # Quality metrics
    rules_applied: Mapped[List[str]] = mapped_column(JSON, default=list)
    pass_rate: Mapped[float] = mapped_column(Float)
    total_rows: Mapped[int] = mapped_column(Integer)
    passed_rows: Mapped[int] = mapped_column(Integer)
    failed_rows: Mapped[int] = mapped_column(Integer)
    
    # Issues
    issues: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())