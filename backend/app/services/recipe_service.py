"""Recipe management service."""

import hashlib
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import Recipe


class RecipeService:
    """Service for managing recipes."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_recipe(self, recipe_id: str) -> Optional[Recipe]:
        """Get recipe by ID."""
        result = await self.db.execute(select(Recipe).where(Recipe.id == recipe_id))
        return result.scalar_one_or_none()
    
    async def create_recipe(
        self,
        dataset_id: str,
        yaml_text: str,
        version: int = 1,
    ) -> Recipe:
        """Create a new recipe."""
        recipe_hash = hashlib.sha256(yaml_text.encode()).hexdigest()
        
        recipe = Recipe(
            dataset_id=dataset_id,
            version=version,
            yaml_text=yaml_text,
            hash=recipe_hash,
        )
        
        self.db.add(recipe)
        await self.db.commit()
        await self.db.refresh(recipe)
        
        return recipe
    
    async def update_recipe(
        self,
        recipe_id: str,
        yaml_text: str,
    ) -> Optional[Recipe]:
        """Update recipe with new YAML content."""
        recipe = await self.get_recipe(recipe_id)
        if not recipe:
            return None
        
        recipe_hash = hashlib.sha256(yaml_text.encode()).hexdigest()
        
        # Create new version if content changed
        if recipe_hash != recipe.hash:
            new_recipe = Recipe(
                dataset_id=recipe.dataset_id,
                version=recipe.version + 1,
                yaml_text=yaml_text,
                hash=recipe_hash,
            )
            
            self.db.add(new_recipe)
            await self.db.commit()
            await self.db.refresh(new_recipe)
            
            return new_recipe
        
        return recipe
    
    async def rerun_recipe(self, recipe_id: str) -> None:
        """Re-run recipe to regenerate dataset."""
        # TODO: Implement recipe re-execution
        # This would parse the YAML recipe and re-run the pipeline
        pass