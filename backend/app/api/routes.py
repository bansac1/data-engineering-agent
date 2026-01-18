"""API route definitions."""

from fastapi import APIRouter

from app.api.endpoints import datasets, jobs, recipes, websocket

api_router = APIRouter()

# Include endpoint routers
api_router.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
api_router.include_router(datasets.router, prefix="/datasets", tags=["datasets"])
api_router.include_router(recipes.router, prefix="/recipes", tags=["recipes"])
api_router.include_router(websocket.router, prefix="/stream", tags=["websocket"])