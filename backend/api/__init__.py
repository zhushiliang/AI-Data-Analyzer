from fastapi import APIRouter
from .analyze import router as analyze_router
from .data import router as data_router

router = APIRouter()
router.include_router(analyze_router, prefix="/analyze", tags=["analyze"])
router.include_router(data_router, prefix="/data", tags=["data"])
