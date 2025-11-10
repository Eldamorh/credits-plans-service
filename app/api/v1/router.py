from fastapi import APIRouter

from app.api.v1.endpoints import credits, plans

api_router = APIRouter()
api_router.include_router(credits.router, prefix="/credits", tags=["credits"])
api_router.include_router(plans.router, prefix="/plans", tags=["plans"])
