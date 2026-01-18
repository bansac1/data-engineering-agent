"""Recipe management endpoints."""

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.schemas import RecipeResponse
from app.services.recipe_service import RecipeService

router = APIRouter()


@router.get("/{recipe_id}", response_model=RecipeResponse)
async def get_recipe(
    recipe_id: str,
    db: AsyncSession = Depends(get_db),
) -> RecipeResponse:
    """Get recipe by ID."""
    recipe_service = RecipeService(db)
    recipe = await recipe_service.get_recipe(recipe_id)
    
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    
    return RecipeResponse(
        id=recipe.id,
        dataset_id=recipe.dataset_id,
        version=recipe.version,
        yaml_text=recipe.yaml_text,
        hash=recipe.hash,
        created_at=recipe.created_at,
    )


@router.put("/{recipe_id}", response_model=RecipeResponse)
async def update_recipe(
    recipe_id: str,
    yaml_text: str,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
) -> RecipeResponse:
    """Update recipe and re-run ingestion."""
    recipe_service = RecipeService(db)
    
    # Update recipe
    recipe = await recipe_service.update_recipe(recipe_id, yaml_text)
    
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    
    # Re-run ingestion in background
    background_tasks.add_task(recipe_service.rerun_recipe, recipe_id)
    
    return RecipeResponse(
        id=recipe.id,
        dataset_id=recipe.dataset_id,
        version=recipe.version,
        yaml_text=recipe.yaml_text,
        hash=recipe.hash,
        created_at=recipe.created_at,
    )