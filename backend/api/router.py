# backend/api/router.py
from fastapi import APIRouter
from backend.api.v1 import scans, ws, metrics

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(scans.router)
api_router.include_router(ws.router)
api_router.include_router(metrics.router)