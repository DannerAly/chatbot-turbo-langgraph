"""
WebSocket routers para la API
"""
from api.websockets.audio_chat import router as audio_chat_router

__all__ = ["audio_chat_router"]
