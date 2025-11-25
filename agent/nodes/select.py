"""
Nodo de selección de producto
"""
from typing import Dict, Any
from langchain_core.messages import AIMessage
from agent.state import AgentState
from core.logger import setup_logger
import re

logger = setup_logger(__name__)

def select_product_node(state: AgentState) -> Dict[str, Any]:

    logger.info("=== INICIANDO SELECCIÓN DE PRODUCTO ===")

    # Obtener el último mensaje del usuario (filtrar solo HumanMessage)
    human_messages = [msg for msg in state["messages"] if hasattr(msg, 'type') and msg.type == "human"]
    
    if not human_messages:
        logger.warning("No hay mensajes del usuario para seleccionar")
        return {
            "messages": [AIMessage(content="Por favor dime qué producto quieres seleccionar.")],
            "currentStep": "idle",
            "needsUserInput": True
        }
    
    last_message = human_messages[-1]
    
    # Extraer texto del mensaje (puede ser string o lista de objetos)
    if isinstance(last_message.content, list):
        # Formato: [{'type': 'text', 'text': 'contenido'}]
        user_input = ""
        for item in last_message.content:
            if isinstance(item, dict) and item.get('type') == 'text':
                user_input += item.get('text', '')
        user_input = user_input.lower()
    elif isinstance(last_message.content, str):
        user_input = last_message.content.lower()
    else:
        user_input = str(last_message.content).lower()
    
    logger.debug(f"Mensaje del usuario: '{user_input}'")

    found_products = state.get("foundProducts", [])

    if not found_products:
        logger.warning("No hay productos para seleccionar")
        return {
            "messages": [AIMessage(content="No hay productos disponibles para seleccionar. ¿Qué te gustaría buscar?")],
            "currentStep": "idle",
            "needsUserInput": True
        }
    
    selected_index = None

    # Patrón 1: "el primero", "la primera", "el segundo", etc.
    position_words = {
        'primer': 0, 'primera': 0, 'primero': 0,
        'segund': 1, 'segunda': 1, 'segundo': 1,
        'tercer': 2, 'tercera': 2, 'tercero': 2,
        'cuart': 3, 'cuarta': 3, 'cuarto': 3,
        'quint': 4, 'quinta': 4, 'quinto': 4
    }

    for word, index in position_words.items():
        if word in user_input:
            selected_index = index
            logger.debug(f"Selección por posición: '{word}' → índice {index}")
            break

     # Patrón 2: "número 2", "el 3", etc.
    if selected_index is None:
        number_match = re.search(r'\b(\d+)\b', user_input)
        if number_match:
            number = int(number_match.group(1))
            if 1 <= number <= len(found_products):
                selected_index = number - 1
                logger.debug(f"Selección por número: {number} → índice {selected_index}")

    # Validar selección
    if selected_index is None or selected_index >= len(found_products):
        logger.warning(f"No se pudo identificar la selección en: '{user_input}'")
        
        # Generar lista de productos de nuevo
        products_list = "\n".join([
            f"{i+1}. {p['name']} - Bs. {p['price']}"
            for i, p in enumerate(found_products)
        ])
        
        return {
            "messages": [AIMessage(content=f"No entendí cuál producto quieres. Por favor elige uno:\n\n{products_list}\n\nDime el número o la posición (ej: 'el primero', 'número 2')")],
            "needsUserInput": True
        }
    
    selected_product = found_products[selected_index]
    logger.info(f"Producto seleccionado: {selected_product['name']} (ID: {selected_product['productId']})")

    # Actualizar el estado
    return {
        "selectedProductId": selected_product['productId'],
        "selectedProductPrice": selected_product['price'],
        "quantity": 1,  # Por ahora siempre 1
        "subtotal": selected_product['price'],
        "messages": [AIMessage(content=f"Perfecto! Has elegido:\n\n🍕 {selected_product['name']}\n💰 Precio: Bs. {selected_product['price']}\n\n¿Confirmas tu pedido?")],
        "currentStep": "idle",  # Volver a idle, esperar confirmación del usuario
        "needsUserInput": True
    }