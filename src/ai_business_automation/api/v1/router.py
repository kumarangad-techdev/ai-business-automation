from fastapi import APIRouter

from .endpoints import health, requests

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(requests.router, tags=["requests"])
