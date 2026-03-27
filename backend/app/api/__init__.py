from fastapi import APIRouter

from app.api.lenders import router as lenders_router
from app.api.applications import router as applications_router
from app.api.matches import router as matches_router

api_router = APIRouter(prefix="/api")
api_router.include_router(lenders_router)
api_router.include_router(applications_router)
api_router.include_router(matches_router)
