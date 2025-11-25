"""
Pydantic schemas para la API
Define los modelos de request/response
"""
from pydantic import BaseModel, Field
from typing import Optional, Literal


# ========================================
# WEBSOCKET MESSAGES
# ========================================

class WSAudioMessage(BaseModel):
    """Mensaje de audio desde el cliente"""
    type: Literal["audio"] = "audio"
    data: str = Field(description="Audio en base64")
    format: str = Field(default="WEBM_OPUS", description="Formato del audio")


class WSEndMessage(BaseModel):
    """Mensaje para finalizar grabación"""
    type: Literal["end"] = "end"


class WSClearMessage(BaseModel):
    """Mensaje para limpiar buffer"""
    type: Literal["clear"] = "clear"


class WSPingMessage(BaseModel):
    """Mensaje de ping/keep-alive"""
    type: Literal["ping"] = "ping"


class WSStreamingMessage(BaseModel):
    """Mensaje para transcripción streaming"""
    type: Literal["transcribe_streaming"] = "transcribe_streaming"


# ========================================
# WEBSOCKET RESPONSES
# ========================================

class WSConnectedResponse(BaseModel):
    """Respuesta de conexión establecida"""
    type: Literal["connected"] = "connected"
    session_id: str
    message: str


class WSChunkReceivedResponse(BaseModel):
    """Confirmación de chunk recibido"""
    type: Literal["chunk_received"] = "chunk_received"
    bytes_received: int
    total_bytes: int


class WSProcessingResponse(BaseModel):
    """Estado de procesamiento"""
    type: Literal["processing"] = "processing"
    step: str = Field(description="transcription, agent, tts")
    message: str


class WSTranscriptionResponse(BaseModel):
    """Respuesta con transcripción"""
    type: Literal["transcription"] = "transcription"
    text: str


class WSAgentResponse(BaseModel):
    """Respuesta final del agente"""
    type: Literal["response"] = "response"
    text: str
    audio: Optional[str] = Field(default=None, description="Audio en base64")
    audio_format: str = Field(default="mp3")
    session_id: str
    warning: Optional[str] = None


class WSErrorResponse(BaseModel):
    """Respuesta de error"""
    type: Literal["error"] = "error"
    message: str


class WSPongResponse(BaseModel):
    """Respuesta a ping"""
    type: Literal["pong"] = "pong"


class WSClearedResponse(BaseModel):
    """Confirmación de buffer limpiado"""
    type: Literal["cleared"] = "cleared"
    message: str


# ========================================
# REST API (para futuro)
# ========================================

class ChatRequest(BaseModel):
    """Request para endpoint REST de chat"""
    message: str = Field(description="Mensaje del usuario")
    session_id: str = Field(description="ID de sesión")
    user_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Response del endpoint REST de chat"""
    response: str
    session_id: str
    timestamp: str
