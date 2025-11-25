"""
Definición del estado del agente LangGraph
"""
from typing import TypedDict, List, Optional, Dict, Annotated
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """
    Estado del agente de ventas con tipado fuerte.
    TypedDict permite que LangGraph maneje correctamente las actualizaciones de estado.
    """
    
    # Conversación (add_messages maneja el historial automáticamente)
    messages: Annotated[List[BaseMessage], add_messages]
    
    # Búsqueda y selección de productos
    searchQuery: Optional[str]  # "hamburguesa", "pizza", etc
    foundProducts: List[Dict]  # Lista de ProductInfo serializados
    
    # Selección de producto
    selectedProductId: Optional[int]  # product_id del producto elegido
    selectedProductPrice: Optional[float]  # Precio del producto elegido
    quantity: int  # Cantidad seleccionada (default: 1)

    # Costos calculados
    subtotal: Optional[float]  # ACTUAL_AMOUNT
    deliveryCost: Optional[float]  # DELIVERY_CHARGE
    totalAmount: Optional[float]  # NET_PAYABLE_AMOUNT

    # Orden creada
    orderId: Optional[int]  # job_id de Turbox

    # Control de flujo
    currentStep: str  # idle | searching | selecting | confirming | completed
    needsUserInput: bool  # Si está esperando respuesta del usuario