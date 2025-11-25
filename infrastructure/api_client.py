import logging
import httpx
from typing import Optional
from datetime import datetime, timezone
import json

from config.settings import settings
from domain.api_models import (
    CostCalculationRequest,
    CostCalculationResponse,
    CreateOrderRequest,
    CreateOrderResponse,
    OrderProduct
)
from core.exceptions import APIClientError

logger = logging.getLogger(__name__)

class TurboxAPIClient:
    """Cliente para la API de Turbox"""

    def __init__(self):
        self.base_url = settings.API_BASE_URL.rstrip("/")
        self.timeout = 30.0
        
    async def calculate_costs(
            self,
            amount: float,
    ) -> CostCalculationResponse:
        
        try:
            request_data = CostCalculationRequest(
                amount=str(amount),
            )

            url = f"{self.base_url}/get_bill_breakdown"

            logger.info(f"Calculando costos en Turbox API")
            logger.info(f"Payload: {request_data.json()}")

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    url, 
                    json = request_data.model_dump()
                )

                response.raise_for_status()
                response_data = response.json()
                logger.debug(f"ACTUAL_AMOUNT: {response_data.get('data', {}).get('ACTUAL_AMOUNT')}")
                logger.debug(f"DELIVERY_CHARGE: {response_data.get('data', {}).get('DELIVERY_CHARGE')}")
                logger.debug(f"NET_PAYABLE_AMOUNT: {response_data.get('data', {}).get('NET_PAYABLE_AMOUNT')}")
                
                return CostCalculationResponse(**response_data)
            
        except httpx.HTTPStatusError as e:
            logger.error(f"Error HTTP en calculate_costs: {e.response.status_code}")
            raise APIClientError(f"Error calculando costos: {e.response.text}")
        except Exception as e:
            logger.error(f"Error inesperado en calculate_costs: {e}")
            raise APIClientError(f"Error inesperado calculando costos: {str(e)}")
    
    async def create_order(
        self,
        amount: float,
        delivery_charge: float,
        product_id: int,
        unit_price: float,
        quantity: int = 1
    ) -> CreateOrderResponse:
    
        try:
            order_product = OrderProduct(
                product_id=product_id,
                unit_price=int(unit_price),
                quantity=quantity,
                total_price=int(unit_price * quantity),
            )

            products_json = json.dumps([order_product.model_dump()])

            # Formato de fecha en hora local de Bolivia (UTC-4)
            # La API espera formato "2025-11-24T21:11:00.554Z" en hora local
            from datetime import timedelta
            bolivia_time = datetime.now(timezone.utc) - timedelta(hours=4)
            current_datetime = bolivia_time.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"

            request_data = CreateOrderRequest(
                amount=int(amount),
                delivery_charge=int(delivery_charge),
                products=products_json,
                job_pickup_datetime=current_datetime,
                vendor_id=settings.TURBOX_VENDOR_ID,
                access_token=settings.TURBOX_ACCESS_TOKEN,
                user_id=settings.TURBOX_USER_ID
            )

            url = f"{self.base_url}/create_task_via_vendor_v2"
            
            logger.info(f"Llamando a API de crear orden: {url}")
            logger.info(f"Products JSON: {products_json}")
            logger.info(f"Request payload completo: {request_data.model_dump()}")

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    url,
                    json= request_data.model_dump()
                )

                logger.info(f"Status Code: {response.status_code}")
                logger.info(f"Response completo: {response.text}")
                
                response.raise_for_status()
                response_data = response.json()

                logger.info(f"Response data: {response_data}")
                logger.info(f"Message: {response_data.get('message')}")
                logger.info(f"Status: {response_data.get('status')}")
                logger.info(f"Data: {response_data.get('data')}")

                return CreateOrderResponse(**response_data)
            
        except httpx.HTTPStatusError as e:
            logger.error(f"Error HTTP en create_order: {e.response.status_code}")
            raise APIClientError(f"Error creando orden: {e.response.text}")
        except Exception as e:
            logger.error(f"Error inesperado en create_order: {e}")
            raise APIClientError(f"Error inesperado creando orden: {str(e)}")
