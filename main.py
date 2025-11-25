"""
FastAPI Application - Punto de entrada principal
Agente LangGraph para sistema de delivery con soporte de WebSocket
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from config.settings import settings
from api.websockets import audio_chat_router
from core.logger import setup_logger

logger = setup_logger(__name__)

# Crear aplicación FastAPI
app = FastAPI(
    title="LangGraph Delivery Agent",
    description="Agente conversacional inteligente para delivery de comida con soporte de voz",
    version="1.0.0",
    debug=settings.APP_DEBUG
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ========================================
# EVENTOS DE STARTUP / SHUTDOWN
# ========================================

@app.on_event("startup")
async def startup_event():
    """Ejecutar al iniciar la aplicación"""
    logger.info("🚀 Iniciando LangGraph Delivery Agent...")
    logger.info(f"📍 Entorno: {'DEBUG' if settings.APP_DEBUG else 'PRODUCTION'}")
    logger.info(f"🤖 Modelo LLM: {settings.LLM_MODEL}")
    logger.info(f"🌐 CORS Origins: {settings.cors_origins_list}")


@app.on_event("shutdown")
async def shutdown_event():
    """Ejecutar al cerrar la aplicación"""
    logger.info("🛑 Cerrando LangGraph Delivery Agent...")


# ========================================
# ROUTES
# ========================================

@app.get("/")
async def root():
    """Endpoint raíz - Health check"""
    return {
        "status": "online",
        "service": "LangGraph Delivery Agent",
        "version": "1.0.0",
        "endpoints": {
            "websocket": "/ws/audio-chat/{session_id}",
            "health": "/health",
            "docs": "/docs"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "llm_model": settings.LLM_MODEL,
        "speech_language": settings.SPEECH_LANGUAGE_CODE,
        "tts_language": settings.TTS_LANGUAGE_CODE
    }


# ========================================
# WEBSOCKET ROUTES
# ========================================

# Incluir router de WebSocket
app.include_router(audio_chat_router)


# ========================================
# MAIN
# ========================================

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_RELOAD,
        log_level=settings.LOG_LEVEL.lower()
    )
