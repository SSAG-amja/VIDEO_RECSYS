from fastapi import APIRouter

from app.api.v1.endpoints import cold_start, interactions, recommendations


api_router = APIRouter()
api_router.include_router(recommendations.router, tags=["recommendations"])
api_router.include_router(interactions.router, tags=["interactions"])
api_router.include_router(cold_start.router, tags=["cold-start"])
