# -*- coding: utf-8 -*-
"""
Modelos Pydantic para interacciones con APIs externas
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class CostCalculationRequest(BaseModel):

    user_id: str = Field(
        default="1563416",
        description="ID de la tienda")
    vendor_id: int = Field(
        default=8400617,
        description="ID de TURBO")
    access_token: str = Field(
        default="7679e0683a80d8b0f462501351a2c2754f7058653cab0dfd100e05959507a7b94e9ea41dc8e14e16cafa93f3e946f03353b93a2bf0aef67c629b21946a140950",
        description="Token de acceso")
    amount: str = Field(description="Monto total en string")
    latitude: float = Field(
        default=-17.7459852,
        description="Latitud del usuario")
    longitude: float = Field(
        default=-63.195595,
        description="Longitud del usuario")
    domain_name: str = Field(
        default="web.turbox.com.bo",
        description="Dominio de Turbox"
    )
    language: str = Field(
        default="es-mx",
        description="Idioma"
    )

class CostCalculationResponse(BaseModel):
    """Response del endpoint de cálculo de costos - Turbox API"""
    message: str = Field(description="Mensaje de la respuesta")
    status: int = Field(description="Status HTTP")
    data: Dict[str, Any] = Field(description="Data completa de la respuesta")
    
    # Campos extraídos que nos interesan
    @property
    def actual_amount(self) -> float:
        """Monto actual de los productos"""
        return float(self.data.get("ACTUAL_AMOUNT", 0))
    
    @property
    def delivery_charge(self) -> float:
        """Costo de envío"""
        return float(self.data.get("DELIVERY_CHARGE", 0))
    
    @property
    def net_payable_amount(self) -> float:
        """Monto total a pagar"""
        return float(self.data.get("NET_PAYABLE_AMOUNT", 0))
    

class OrderProduct(BaseModel):
    """Estructura de un producto para la orden"""
    product_id: int = Field(description="ID del producto")
    unit_price: int = Field(description="Precio unitario")
    quantity: int = Field(description="Cantidad")
    total_price: int = Field(description="Precio total")
    customizations: List = Field(default_factory=list, description="Customizaciones")
    return_enabled: int = Field(default=0, description="Si se puede devolver")
    is_bolt: int = Field(default=0, description="Si es bolt")
    is_bundle: int = Field(default=0, description="Si es bundle")


class CreateOrderRequest(BaseModel):
    """Request para crear una orden - Turbox API"""
    # Datos dinámicos (los que calculamos)
    amount: int = Field(description="Monto total (NET_PAYABLE_AMOUNT)")
    delivery_charge: int = Field(description="Costo de envío (DELIVERY_CHARGE)")
    products: str = Field(description="JSON string de productos")
    
    # Datos hardcodeados (por ahora)
    payment_method: str = Field(default="8", description="Método de pago")
    job_pickup_address: str = Field(
        default="Swissotel Santa Cruz de la Sierra, Canal Isuto, Santa Cruz de la Sierra, Bolivia",
        description="Dirección de pickup"
    )
    job_pickup_email: str = Field(
        default="juanagustin7887@gmail.com",
        description="Email del usuario"
    )
    job_pickup_phone: str = Field(
        default="+59163074349",
        description="Teléfono del usuario"
    )
    job_pickup_datetime: str = Field(
        description="Fecha y hora del pickup ISO format"
    )
    job_pickup_latitude: float = Field(
        default=-17.7459852,
        description="Latitud de pickup"
    )
    job_pickup_longitude: float = Field(
        default=-63.195595,
        description="Longitud de pickup"
    )
    job_pickup_name: str = Field(
        default="Juan Agustin Apaza",
        description="Nombre del usuario"
    )
    has_delivery: str = Field(default="0", description="Tiene delivery")
    vendor_id: int = Field(description="ID del vendor")
    access_token: str = Field(description="Token de acceso")
    currency_id: int = Field(default=78, description="ID de moneda")
    customer_username: str = Field(
        default="Juan Agustin Apaza",
        description="Username del cliente"
    )
    customer_email: str = Field(
        default="juanagustin7887@gmail.com",
        description="Email del cliente"
    )
    customer_phone: str = Field(
        default="+59163074349",
        description="Teléfono del cliente"
    )
    user_id: int = Field(description="ID del usuario")
    checkout_template: str = Field(
        default='[{"display_name":"CI/NIT","data_type":"Number","label":"nit1","value":""},{"display_name":"Nombre/Razón Social","data_type":"Text","label":"razón_social2","value":""}]',
        description="Template de checkout"
    )
    latitude: float = Field(default=-17.7459852, description="Latitud del usuario")
    longitude: float = Field(default=-63.195595, description="Longitud del usuario")
    app_type: str = Field(default="WEB", description="Tipo de aplicación")
    domain_name: str = Field(default="web.turbox.com.bo", description="Dominio")
    language: str = Field(default="es-mx", description="Idioma")


class CreateOrderResponse(BaseModel):
    message: str = Field(description="Mensaje de la respuesta")
    status: int = Field(description="Status HTTP")
    data: Dict[str, Any] = Field(description="Data completa de la respuesta")

    # Propiedades útiles
    @property
    def job_id(self) -> int:
        """ID de la orden/job creado"""
        return int(self.data.get("job_id", 0))
    
    @property
    def total_amount(self) -> float:
        """Monto total de la orden"""
        return float(self.data.get("total_amount", 0))
    
    @property
    def authentication_required(self) -> int:
        """Si requiere autenticación adicional"""
        return int(self.data.get("authentication_required", 0))
    
    @property
    def is_success(self) -> bool:
        """Si la orden se creó exitosamente"""
        return self.status == 200 and self.job_id > 0