"""API Routes"""
from app.api.upload import router as upload_router
from app.api.query import router as query_router

__all__ = ["upload_router", "query_router"]