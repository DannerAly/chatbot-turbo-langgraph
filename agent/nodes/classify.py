"""
Nodo de clasificación de intenciones del usuario
"""
from typing import Dict, Any
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import JsonOutputParser

from agent.state import AgentState
from domain.models import (
    IntentionClassification, 
    IntentionType, 
    ConfidenceLevel,
    StepType
)
from core.logger import setup_logger
from config.settings import settings
from config.prompts import (
    CLASSIFY_INTENTION_SYSTEM_PROMPT,
    get_classify_intention_context
)
import json

# Logger para este módulo
logger = setup_logger(__name__)

# Inicializar el modelo LLM
llm = ChatGoogleGenerativeAI(
    model=settings.LLM_MODEL,
    google_api_key=settings.GOOGLE_API_KEY,
    temperature=settings.LLM_TEMPERATURE
)

# Parser para validar la respuesta del LLM
intention_parser = JsonOutputParser(pydantic_object=IntentionClassification)


def classify_intention_node(state: AgentState) -> Dict[str, Any]:
    
    """
    Nodo 1: Clasifica la intención del usuario con validación Pydantic
    """
    
    logger.info("=== INICIANDO CLASIFICACIÓN DE INTENCIÓN ===")
    
    # DEBUG: Ver todos los mensajes
    logger.debug(f"Total de mensajes en state: {len(state['messages'])}")
    for i, msg in enumerate(state["messages"]):
        msg_type = msg.type if hasattr(msg, 'type') else 'unknown'
        content_preview = str(msg.content)[:50] if hasattr(msg, 'content') else str(msg)[:50]
        logger.debug(f"  Mensaje {i}: tipo={msg_type}, content={content_preview}...")
    
    # Obtener el último mensaje del usuario (filtrar solo HumanMessage)
    human_messages = [msg for msg in state["messages"] if hasattr(msg, 'type') and msg.type == "human"]
    
    if not human_messages:
        logger.warning("⚠️ No hay mensajes del usuario para clasificar - DETENIENDO")
        return {
            "currentStep": "idle",
            "needsUserInput": True
        }
    
    last_message = human_messages[-1]
    user_input = last_message.content if hasattr(last_message, 'content') else str(last_message)
    
    logger.info(f"📝 Último mensaje HUMANO: '{user_input}'")
    
    # Información del contexto actual
    products_count = len(state.get("foundProducts", []))
    current_step = state.get("currentStep", "idle")
    
    logger.info(f"Contexto - Productos encontrados: {products_count} | Paso: {current_step}")
    
    # Usar prompts centralizados desde config/prompts.py
    user_context = get_classify_intention_context(
        user_input=user_input,
        cart_count=0,  # Ya no usamos cart
        products_count=products_count,
        current_step=current_step
    )
    
    try:
        logger.debug("Enviando prompt al LLM para clasificación")
        
        # Llamar al LLM (Gemini requiere al menos un HumanMessage)
        messages = [
            SystemMessage(content=CLASSIFY_INTENTION_SYSTEM_PROMPT),
            HumanMessage(content=user_context)
        ]
        response = llm.invoke(messages)
        
        logger.debug(f"Respuesta del LLM: {response.content[:200]}...")
        
        # Limpiar la respuesta (por si viene con markdown)
        response_text = response.content.strip()
        
        # Remover markdown si existe
        if response_text.startswith("```json"):
            response_text = response_text.replace("```json", "").replace("```", "").strip()
        elif response_text.startswith("```"):
            response_text = response_text.replace("```", "").strip()
        
        # Parsear y validar con Pydantic
        classification_dict = json.loads(response_text)
        classification = IntentionClassification(**classification_dict)
        
        logger.info(
            f"✅ Intención clasificada: {classification.intention.value} "
            f"(confianza: {classification.confidence.value})"
        )
        logger.info(f"📝 Datos extraídos: '{classification.extractedData}'")
        logger.info(f"💭 Razonamiento: {classification.reasoning}")
        
    except Exception as e:
        logger.error(f"Error en clasificación: {e}", exc_info=True)
        
        # Fallback seguro
        classification = IntentionClassification(
            intention=IntentionType.SEARCH_PRODUCT,
            extractedData=user_input,
            confidence=ConfidenceLevel.LOW,
            reasoning=f"Fallback debido a error"
        )
    
    # Actualizar el estado según la intención
    updates = {}
    
    if classification.intention == IntentionType.SEARCH_PRODUCT:
        updates["currentStep"] = "searching"
        updates["searchQuery"] = classification.extractedData
        updates["needsUserInput"] = False
        logger.info(f"→ Próximo paso: BÚSQUEDA de '{classification.extractedData}'")
        
    elif classification.intention == IntentionType.SELECT_PRODUCT:
        # Validar que haya productos
        if products_count == 0:
            logger.warning("Usuario intenta seleccionar pero no hay productos")
            updates["currentStep"] = "idle"
            updates["needsUserInput"] = True
            updates["messages"] = [AIMessage(content="Primero debes buscar productos. ¿Qué te gustaría pedir?")]
        else:
            updates["currentStep"] = "selecting"
            updates["needsUserInput"] = False
            logger.info(f"→ Próximo paso: SELECCIÓN de producto")
        
    elif classification.intention == IntentionType.CONFIRM_ORDER:
        # Validar que haya producto seleccionado
        if not state.get("selectedProductId"):
            logger.warning("Usuario intenta confirmar pero no hay producto seleccionado")
            updates["currentStep"] = "idle"
            updates["needsUserInput"] = True
            updates["messages"] = [AIMessage(content="Primero debes seleccionar un producto. ¿Qué deseas ordenar?")]
        else:
            updates["currentStep"] = "confirming"
            updates["needsUserInput"] = False
            logger.info(f"→ Próximo paso: CONFIRMACIÓN de pedido")
        
    elif classification.intention == IntentionType.CANCEL:
        updates["currentStep"] = "idle"
        updates["foundProducts"] = []
        updates["selectedProductId"] = None
        updates["needsUserInput"] = True
        updates["messages"] = [AIMessage(content="Operación cancelada. ¿En qué más puedo ayudarte?")]
        logger.warning("→ Operación CANCELADA")
    
    logger.info("=== CLASIFICACIÓN COMPLETADA ===\n")
    
    return updates