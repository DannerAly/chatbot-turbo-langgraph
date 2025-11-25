"""
WebSocket para chat de voz con el agente LangGraph
Integra Speech-to-Text, LangGraph Agent y Text-to-Speech
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict
import logging
import json
import base64

from infrastructure.google_cloud import GoogleSpeechClient, GoogleTTSClient
from agent.graph import create_agent_graph
from langchain_core.messages import HumanMessage
from core.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter()

# Almacenar conexiones activas
active_connections: Dict[str, WebSocket] = {}


@router.websocket("/ws/audio-chat/{session_id}")
async def websocket_audio_chat(websocket: WebSocket, session_id: str):

    await websocket.accept()

    active_connections[session_id] = websocket
    
    logger.info(f"🔌 WebSocket conectado: {session_id}")
    
    # Inicializar clientes y agente
    try:
        google_speech_client = GoogleSpeechClient()
        google_tts_client = GoogleTTSClient()
        
        # Crear grafo del agente LangGraph
        agent_graph = create_agent_graph()
        
        logger.info(f"✅ Servicios inicializados para sesión {session_id}")
        
    except Exception as e:
        logger.error(f"❌ Error inicializando servicios: {e}")
        await websocket.send_json({
            "type": "error",
            "message": f"Error al inicializar servicios: {str(e)}"
        })
        return
    
    # Enviar confirmación de conexión
    await websocket.send_json({
        "type": "connected",
        "session_id": session_id,
        "message": "Conexión establecida. Listo para recibir audio."
    })
    
    # Buffer para acumular audio
    audio_buffer = bytearray()
    audio_format = "WEBM_OPUS"
    
    # Estado del agente (persistente durante la sesión)
    agent_state = {
        "messages": [],
        "searchQuery": None,
        "foundProducts": [],
        "selectedCommerce": None,
        "cart": [],
        "userLocation": None,
        "currentStep": "idle",
        "orderId": None,
        "paymentMethodId": None,
        "jwtToken": None,
        "needsUserInput": False,
        "lastAction": None
    }
    
    try:
        while True:
            # Recibir mensaje
            data = await websocket.receive_text()
            message = json.loads(data)
            
            message_type = message.get("type")
            
            # ==========================================
            # TIPO: audio - Recibir chunk de audio
            # ==========================================
            if message_type == "audio":
                try:
                    # Decodificar audio de base64
                    audio_chunk = base64.b64decode(message.get("data", ""))
                    audio_buffer.extend(audio_chunk)
                    
                    # Actualizar formato si se especifica
                    if "format" in message:
                        audio_format = message["format"]

                    # Confirmar recepción
                    await websocket.send_json({
                        "type": "chunk_received",
                        "bytes_received": len(audio_chunk),
                        "total_bytes": len(audio_buffer)
                    })
                    
                except Exception as e:
                    logger.error(f"Error procesando chunk de audio: {e}")
                    await websocket.send_json({
                        "type": "error",
                        "message": f"Error procesando audio: {str(e)}"
                    })
            

            # ==========================================
            # TIPO: end - Procesar audio completo
            # ==========================================
            elif message_type == "end":
                if len(audio_buffer) == 0:
                    await websocket.send_json({
                        "type": "error",
                        "message": "No hay audio para transcribir"
                    })
                    continue
                
                # PASO 1: Transcribir audio
                await websocket.send_json({
                    "type": "processing",
                    "step": "transcription",
                    "message": "Transcribiendo audio..."
                })
                
                try:
                    transcription = await google_speech_client.transcribe_audio(
                        audio_data=bytes(audio_buffer),
                        language_code="es-BO",
                        encoding=audio_format
                    )
                    
                    if not transcription:
                        raise Exception("No se pudo transcribir el audio")
                    
                    # Enviar transcripción al cliente
                    await websocket.send_json({
                        "type": "transcription",
                        "text": transcription
                    })
                    
                except Exception as e:
                    logger.error(f"❌ Error en transcripción: {e}")
                    await websocket.send_json({
                        "type": "error",
                        "message": f"Error al transcribir: {str(e)}"
                    })
                    audio_buffer.clear()
                    continue
                
                # PASO 2: Procesar con el agente LangGraph
                await websocket.send_json({
                    "type": "processing",
                    "step": "agent",
                    "message": "Procesando con el agente..."
                })
                
                try:
                    # Agregar mensaje del usuario al estado
                    agent_state["messages"].append(HumanMessage(content=transcription))
                    
                    # Ejecutar el grafo
                    result = await agent_graph.ainvoke(agent_state)
                    
                    # Actualizar estado con el resultado
                    agent_state = result
                    
                    # Extraer respuesta del agente (último mensaje)
                    if result.get("messages"):
                        last_message = result["messages"][-1]
                        response_text = last_message.content if hasattr(last_message, 'content') else str(last_message)
                    else:
                        response_text = "Lo siento, no pude procesar tu mensaje."
                    
                except Exception as e:
                    logger.error(f"Error procesando con agente: {e}", exc_info=True)
                    await websocket.send_json({
                        "type": "error",
                        "message": f"Error procesando con el agente: {str(e)}"
                    })
                    audio_buffer.clear()
                    continue
                
                # PASO 3: Convertir respuesta a audio (TTS)
                await websocket.send_json({
                    "type": "processing",
                    "step": "tts",
                    "message": "Generando audio de respuesta..."
                })
                
                try:
                    audio_base64 = await google_tts_client.text_to_speech_base64(
                        text=response_text,
                        language_code="es-BO",
                        speaking_rate=1.0,
                        audio_encoding="MP3"
                    )
                    
                    if not audio_base64:
                        raise Exception("Error generando audio")
                    
                except Exception as e:
                    logger.error(f"❌ Error generando audio: {e}")
                    # Enviar solo texto si falla TTS
                    await websocket.send_json({
                        "type": "response",
                        "text": response_text,
                        "audio": None,
                        "audio_format": "mp3",
                        "session_id": session_id,
                        "warning": "Audio no disponible"
                    })
                    audio_buffer.clear()
                    continue
                
                # PASO 4: Enviar respuesta completa
                await websocket.send_json({
                    "type": "response",
                    "text": response_text,
                    "audio": audio_base64,
                    "audio_format": "mp3",
                    "session_id": session_id
                })
                
                logger.info(f"✅ Respuesta enviada para sesión {session_id}")
                
                # Limpiar buffer
                audio_buffer.clear()

            
            # ==========================================
            # TIPO: transcribe_streaming
            # ==========================================
            elif message_type == "transcribe_streaming":
                if len(audio_buffer) == 0:
                    await websocket.send_json({
                        "type": "error",
                        "message": "No hay audio para transcribir"
                    })
                    continue
                
                await websocket.send_json({
                    "type": "processing",
                    "step": "transcription",
                    "message": "Transcribiendo en modo streaming..."
                })
                
                try:
                    # Dividir buffer en chunks
                    chunk_size = 10000
                    audio_chunks = [
                        audio_buffer[i:i+chunk_size]
                        for i in range(0, len(audio_buffer), chunk_size)
                    ]
                    
                    transcription = await google_speech_client.transcribe_audio_streaming(
                        audio_chunks=audio_chunks,
                        language_code="es-BO",
                        encoding=audio_format
                    )
                    
                    if transcription:
                        await websocket.send_json({
                            "type": "transcription",
                            "text": transcription
                        })
                    else:
                        raise Exception("Error en streaming")
                        
                except Exception as e:
                    logger.error(f"Error en streaming: {e}")
                    await websocket.send_json({
                        "type": "error",
                        "message": f"Error en transcripción streaming: {str(e)}"
                    })
                
                audio_buffer.clear()
            
            # ==========================================
            # TIPO: clear
            # ==========================================
            elif message_type == "clear":
                audio_buffer.clear()
                await websocket.send_json({
                    "type": "cleared",
                    "message": "Buffer de audio limpiado"
                })
            
            # ==========================================
            # TIPO: ping
            # ==========================================
            elif message_type == "ping":
                await websocket.send_json({"type": "pong"})
            
            else:
                logger.warning(f"Tipo de mensaje desconocido: {message_type}")
                await websocket.send_json({
                    "type": "error",
                    "message": f"Tipo de mensaje desconocido: {message_type}"
                })
    
    except WebSocketDisconnect:
        logger.info(f"🔌 WebSocket desconectado: {session_id}")
        if session_id in active_connections:
            del active_connections[session_id]
    
    except Exception as e:
        logger.error(f"Error en WebSocket {session_id}: {e}", exc_info=True)
        try:
            await websocket.send_json({
                "type": "error",
                "message": f"Error del servidor: {str(e)}"
            })
        except:
            pass
        finally:
            if session_id in active_connections:
                del active_connections[session_id]
