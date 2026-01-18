"""Tool for loading validated data to storage."""

import os
from pathlib import Path
from typing import Any, Dict
from uuid import uuid4

import pandas as pd
import yaml
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.tools.base import BaseTool
from app.core.config import get_settings
from app.models.database import Dataset, Recipe
from app.services.recipe_service import RecipeService

settings = get_settings()


class LoadTool(BaseTool):
    """Tool for loading data to storage with metadata."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.recipe_service = RecipeService(db)
    
    async def execute(self, context: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Load validated data to storage."""
        normalise_result = context.get("normalise_result")
        validate_result = context.get("validate_result")
        
        if not normalise_result:
            raise ValueError("Normalise result required")
        
        df = normalise_result["dataframe"]
        job_id = context.get("job_id")
        
        # Generate dataset metadata
        dataset_name = kwargs.get("dataset_name") or f"dataset_{job_id}"
        
        # Save to Parquet
        dataset_id = str(uuid4())
        storage_path = Path(settings.storage_path) / "datasets"
        storage_path.mkdir(parents=True, exist_ok=True)
        
        parquet_path = storage_path / f"{dataset_id}.parquet"
        df.to_parquet(parquet_path, engine='pyarrow', index=False)
        
        # Create dataset record
        dataset = Dataset(
            id=dataset_id,
            name=dataset_name,
            version=1,
            format="parquet",
            storage_uri=str(parquet_path),
            schema_json=self._generate_schema_json(df),
            row_count=len(df),
            column_count=len(df.columns),
            file_size_bytes=parquet_path.stat().st_size,
            source_url=context.get("source_url"),
            description=f"Generated from job {job_id}",
        )
        
        self.db.add(dataset)
        await self.db.commit()
        await self.db.refresh(dataset)
        
        # Create recipe
        recipe_yaml = self._generate_recipe_yaml(context)
        recipe = await self.recipe_service.create_recipe(
            dataset_id=dataset_id,
            yaml_text=recipe_yaml,
        )
        
        return {
            "dataset_id": dataset_id,
            "recipe_id": recipe.id,
            "storage_path": str(parquet_path),
            "row_count": len(df),
            "column_count": len(df.columns),
            "file_size_bytes": parquet_path.stat().st_size,
        }
    
    def _generate_schema_json(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Generate schema JSON from dataframe."""
        columns = []
        
        for col in df.columns:
            dtype = str(df[col].dtype)
            
            # Map pandas dtypes to schema types
            if 'int' in dtype:
                schema_type = 'int'
            elif 'float' in dtype:
                schema_type = 'float'
            elif 'bool' in dtype:
                schema_type = 'boolean'
            elif 'datetime' in dtype:
                schema_type = 'datetime'
            else:
                schema_type = 'string'
            
            columns.append({
                "name": col,
                "type": schema_type,
                "nullable": df[col].isnull().any(),
            })
        
        return {
            "columns": columns,
            "primary_key": None,  # TODO: Detect primary key
        }
    
    def _generate_recipe_yaml(self, context: Dict[str, Any]) -> str:
        """Generate YAML recipe from execution context."""
        # Extract information from context
        fetch_result = context.get("fetch_result", {})
        detect_result = context.get("detect_format_result", {})
        parse_result = context.get("parse_result", {})
        schema_result = context.get("propose_schema_result", {})
        normalise_result = context.get("normalise_result", {})
        
        # Build recipe structure
        recipe = {
            "version": 1,
            "source": {
                "url": context.get("source_url"),
                "format": detect_result.get("primary_file", {}).get("format", {}).get("type"),
            },
            "transforms": [],
            "schema": schema_result.get("proposed_schema", {}).get("data_types", {}),
        }
        
        # Add transformations based on what was applied
        applied_transforms = normalise_result.get("applied_transformations", [])
        
        for transform in applied_transforms:
            if transform == "column_mapping":
                mappings = schema_result.get("proposed_schema", {}).get("column_mappings", {})
                if mappings:
                    recipe["transforms"].append({
                        "type": "rename_columns",
                        "mappings": mappings,
                    })
            
            elif transform == "clean_headers":
                recipe["transforms"].append({
                    "type": "clean_headers",
                    "description": "Normalize column names to lowercase with underscores",
                })
            
            elif transform == "handle_missing_values":
                recipe["transforms"].append({
                    "type": "handle_missing",
                    "patterns": ['', 'NA', 'N/A', 'null', 'NULL', '..', '—', '-'],
                })
            
            elif transform == "wide_to_long_conversion":
                recipe["transforms"].append({
                    "type": "melt",
                    "description": "Convert wide format (years as columns) to long format",
                })
            
            elif transform == "normalize_monetary_values":
                units = schema_result.get("proposed_schema", {}).get("units", {})
                if units:
                    recipe["transforms"].append({
                        "type": "normalize_units",
                        "units": units,
                    })
            
            elif transform == "normalize_regions":
                recipe["transforms"].append({
                    "type": "normalize_regions",
                    "description": "Map region names to standard codes",
                })
        
        return yaml.dump(recipe, default_flow_style=False, sort_keys=False)