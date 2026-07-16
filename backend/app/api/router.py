from fastapi import APIRouter

from app.api.routes import admin, auth, handbooks, library

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(handbooks.router)
api_router.include_router(library.router)
api_router.include_router(admin.router)
