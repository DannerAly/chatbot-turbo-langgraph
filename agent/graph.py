"""
Construcción del grafo LangGraph
Define el flujo del agente conversacional
Flujo: Clasificar → Buscar → Seleccionar → Confirmar
"""
from langgraph.graph import StateGraph, END
from agent.state import AgentState
from agent.nodes import (
    classify_intention_node,
    search_products_node,
    select_product_node,
    confirm_order_node
)
from core.logger import setup_logger

logger = setup_logger(__name__)


def decide_next_step(state: AgentState) -> str:

    current_step = state.get("currentStep", "idle")
    
    logger.debug(f"Routing - currentStep: {current_step}")
    
    #MAPEO DE FLUJO
    if current_step == "searching":
        return "search_products"
    
    elif current_step == "selecting":
        return "select_product"
    
    elif current_step == "confirming":
        return "confirm_order"
    
    elif current_step == "completed":
        return END
    
    elif current_step == "idle":
        return END
    
    # Por defecto, terminar
    return END

def create_agent_graph():

    logger.info("Creando grafo del agente...")
    
    # Crear el grafo con el estado tipado
    workflow = StateGraph(AgentState)
    
    # Agregar nodos
    workflow.add_node("classify_intention", classify_intention_node)
    workflow.add_node("search_products", search_products_node)
    workflow.add_node("select_product", select_product_node)
    workflow.add_node("confirm_order", confirm_order_node)
    
    # Definir punto de entrada
    workflow.set_entry_point("classify_intention")
    
    # Routing condicional desde classify_intention
    workflow.add_conditional_edges(
        "classify_intention",
        decide_next_step,
        {
            "search_products": "search_products",
            "select_product": "select_product",
            "confirm_order": "confirm_order",
            END: END
        }
    )
    
    # Después de cada nodo, TERMINAR y esperar nuevo mensaje del usuario
    workflow.add_edge("search_products", END)
    workflow.add_edge("select_product", END)
    workflow.add_edge("confirm_order", END)

    # Compilar el grafo
    graph = workflow.compile()
    
    logger.info("Grafo del agente creado exitosamente")
    
    return graph


# Exportar el grafo para LangGraph
graph = create_agent_graph()