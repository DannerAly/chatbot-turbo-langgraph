# -*- coding: utf-8 -*-
"""
Modelos Pydantic para validación de datos del dominio
"""
from pydantic import BaseModel, Field
from typing import Literal, Optional, List, Dict
from enum import Enum


class IntentionType(str, Enum):
    """Tipos de intenciones que puede tener el usuario"""
    SEARCH_PRODUCT = "SEARCH_PRODUCT"
    SELECT_PRODUCT = "SELECT_PRODUCT"
    CONFIRM_ORDER = "CONFIRM_ORDER"
    CANCEL = "CANCEL"
    ASK_INFO = "ASK_INFO"
    ADD_TO_CART = "ADD_TO_CART"
    MODIFY_CART = "MODIFY_CART"


class ConfidenceLevel(str, Enum):
    """Niveles de confianza en la clasificacion"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class StepType(str, Enum):
    """Pasos del proceso de compra"""
    IDLE = "idle"
    SEARCHING = "searching"
    SELECTING = "selecting"
    CONFIRMING = "confirming"  # Confirmar y crear pedido
    COMPLETED = "completed"


class IntentionClassification(BaseModel):
    """Resultado de la clasificacion de intencion del usuario"""
    intention: IntentionType = Field(
        description="Tipo de intencion detectada"
    )
    extractedData: str = Field(
        description="Informacion relevante extraida del mensaje"
    )
    confidence: ConfidenceLevel = Field(
        description="Nivel de confianza en la clasificacion"
    )
    reasoning: Optional[str] = Field(
        default=None,
        description="Razonamiento del por que se clasifico asi"
    )


class ProductInfo(BaseModel):
    """Informacion de un producto"""
    id: str = Field(description="ID unico del producto en mongo db")
    productId: int = Field(description="ID unico del producto en el SAAS")
    name: str = Field(description="Nombre del producto")
    description: Optional[str] = Field(default=None, description="Descripcion del producto")
    imageUrl: Optional[str] = Field(default=None, description="URL de la imagen")
    price: float = Field(description="Precio del producto")
    

class CartItem(BaseModel):
    """Item en el carrito de compra"""
    productId: str = Field(description="ID del producto")
    productName: str = Field(description="Nombre del producto")
    quantity: int = Field(default=1, ge=1, description="Cantidad minimo 1")
    price: float = Field(description="Precio unitario")
    commerceId: str = Field(description="ID del comercio")
    
    @property
    def total(self) -> float:
        """Calcula el total del item"""
        return self.price * self.quantity


class CommerceInfo(BaseModel):
    """Informacion de un comercio"""
    id: str = Field(description="ID del comercio")
    name: str = Field(description="Nombre del comercio")
    location: Optional[Dict[str, float]] = Field(
        default=None,
        description="Ubicacion latitude longitude"
    )
    distance: Optional[float] = Field(
        default=None,
        description="Distancia en kilometros desde el usuario"
    )
    rating: Optional[float] = Field(default=None, description="Calificacion del comercio")
    deliveryTime: Optional[str] = Field(default=None, description="Tiempo estimado de entrega")


class SelectionInfo(BaseModel):
    """Informacion cuando el usuario selecciona un producto"""
    selectionType: Literal["index", "name", "position"] = Field(
        description="Como selecciono: por indice, nombre o posicion"
    )
    value: str = Field(
        description="El valor de la seleccion"
    )
    quantity: int = Field(
        default=1,
        ge=1,
        description="Cantidad que quiere del producto"
    )



