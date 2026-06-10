from fastapi import APIRouter

from app.api.v1.health import router as health_router
from app.api.v1.webhooks.twilio_voice import router as twilio_voice_router

api_router = APIRouter()

api_router.include_router(health_router, tags=["health"])
api_router.include_router(twilio_voice_router, prefix="/voice", tags=["telephony"])
