from typing import Dict, Any
from langchain_core.messages import AIMessage
from agent.state import AgentState
from infrastructure.api_client import TurboxAPIClient
from core.logger import setup_logger
from core.exceptions import APIClientError

logger = setup_logger(__name__)

async def confirm_order_node(state: AgentState) -> Dict[str, Any]:

    logger.info("=== INICIANDO CONFIRMACIÓN DE PEDIDO ===")

    # Validar que tengamos producto seleccionado
    product_id = state.get("selectedProductId")
    product_price = state.get("selectedProductPrice")
    quantity = state.get("quantity", 1)

    if not product_id or not product_price:
        logger.error("No hay producto seleccionado")
        return {
            "messages": [AIMessage(content="Error: No hay producto seleccionado. Por favor busca y selecciona un producto primero.")],
            "currentStep": "idle",
            "needsUserInput": True
        }
    
    logger.info(f"Producto a ordenar: ID={product_id}, Precio={product_price}, Cantidad={quantity}")
 
    try:
        api_client = TurboxAPIClient()

        cost_response = await api_client.calculate_costs(
            amount=product_price * quantity
        )

        if cost_response.status != 200:
            logger.error(f"Error en cálculo de costos: {cost_response.message}")
            return {
                "messages": [AIMessage(content=f"Error al calcular costos: {cost_response.message}")],
                "currentStep": "selecting",
                "needsUserInput": True
            }
        
             # Extraer valores calculados
        actual_amount = cost_response.actual_amount
        delivery_charge = cost_response.delivery_charge
        net_payable = cost_response.net_payable_amount

        logger.info(f"Costos calculados - Subtotal: {actual_amount}, Envío: {delivery_charge}, Total: {net_payable}")

        order_response = await api_client.create_order(
            amount=net_payable,
            delivery_charge=delivery_charge,
            product_id=product_id,
            unit_price=product_price,
            quantity=quantity
        )

        if not order_response.is_success:
            logger.error(f"Error creando orden: {order_response.message}")
            return {
                "messages": [AIMessage(content=f"Error al crear el pedido: {order_response.message}")],
                "currentStep": "confirming",
                "needsUserInput": True
            }

        job_id = order_response.job_id

        logger.info(f"Orden creada exitosamente con Job ID: {job_id}")
        
        success_message = f"""
✅ ¡Pedido confirmado exitosamente!

📦 Número de pedido: #{job_id}
💰 Subtotal: Bs. {actual_amount:.2f}

🏠 Tu pedido llegará pronto. Pagarás contra entrega.

¡Gracias por tu compra! 🎉
"""
        return {
            "subtotal": actual_amount,
            "deliveryCost": delivery_charge,
            "totalAmount": net_payable,
            "orderId": job_id,
            "messages": [AIMessage(content=success_message)],
            "currentStep": "completed",
            "needsUserInput": False
        }
    
    except APIClientError as e:
        logger.error(f"Error de API: {e}")
        return {
            "messages": [AIMessage(content=f"Error al procesar el pedido: {str(e)}\n\nPor favor intenta de nuevo más tarde.")],
            "currentStep": "confirming",
            "needsUserInput": True
        }
    except Exception as e:
        logger.error(f"Error inesperado: {e}", exc_info=True)
        return {
            "messages": [AIMessage(content=f"Error inesperado: {str(e)}\n\nPor favor contacta con soporte.")],
            "currentStep": "confirming",
            "needsUserInput": True
        }