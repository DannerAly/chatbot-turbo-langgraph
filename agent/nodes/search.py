from typing import Dict, Any, List
from langchain_core.messages import AIMessage

from agent.state import AgentState
from infrastructure.mongodb import MongoDBClient
from domain.models import ProductInfo
from core.logger import setup_logger
from core.exceptions import DatabaseConnectionError

logger = setup_logger(__name__)

def search_products_node(state: AgentState) -> Dict[str, Any]:

    logger.info("=== INICIANDO BÚSQUEDA DE PRODUCTOS EN MONGODB ===")

    search_query = state.get("searchQuery", "")

    if not search_query:
        logger.warning("No hay query de búsqueda en el estado")
        return {
            "messages": [AIMessage(content="Lo siento, no entendí qué producto buscas.")],
            "currentStep": "idle",
            "needsUserInput": True,
            "lastAction": "search_failed_no_query"
        }
    
    logger.info(f"Query de búsqueda: '{search_query}'")

    try:
        mongo_client = MongoDBClient()
        products = mongo_client.search_products(query=search_query, limit=5)
        
        mongo_client.client.close()

        if not products:
            logger.warning(f"No se encontraron productos para: '{search_query}'")
            
            response_message = (
                f"Lo siento, no encontré productos de '{search_query}'. "
                f"¿Quieres buscar otra cosa?"
            )

            return {
                "messages": [AIMessage(content=response_message)],
                "foundProducts": [],
                "currentStep": "idle",
                "needsUserInput": True,
                "lastAction": "search_no_results"
            }
        
         # Se encontraron productos
        logger.info(f"✅ Encontrados {len(products)} productos")
        
        # Serializar productos a diccionarios para el estado
        products_dicts = [product.model_dump() for product in products]
        
        # Generar mensaje con los productos encontrados
        response_message = f"Encontré {len(products)} opciones de {search_query}:\n\n"
        
        for i, product in enumerate(products, 1):
            response_message += (
                f"{i}. {product.name} - ${product.price:.2f}\n"
                f"   {product.description[:80]}...\n\n"
            )
        
        response_message += "¿Cuál te interesa? Puedes decir el número o el nombre."
        
        return {
            "messages": [AIMessage(content=response_message)],
            "foundProducts": products_dicts,
            "currentStep": "idle",  # Volver a idle, esperar que usuario seleccione
            "needsUserInput": True,
            "lastAction": "search_success"
        }

    except DatabaseConnectionError as e:
        logger.error(f"Error de conexión a MongoDB: {e}")
        
        return {
            "messages": [AIMessage(content="Tengo problemas conectando a la base de datos. Intenta de nuevo en un momento.")],
            "currentStep": "idle",
            "needsUserInput": True,
            "lastAction": "search_db_error"
        }
        
    except Exception as e:
        logger.error(f"Error inesperado en búsqueda: {e}", exc_info=True)
        
        return {
            "messages": [AIMessage(content="Ocurrió un error al buscar productos. ¿Puedes intentar de nuevo?")],
            "currentStep": "idle",
            "needsUserInput": True,
            "lastAction": "search_error"
        }
    
    finally:
        logger.info("=== BÚSQUEDA DE PRODUCTOS COMPLETADA ===\n")