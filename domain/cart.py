"""
Lógica del carrito de compra (Domain Logic)
"""
from typing import List, Dict, Optional
from domain.models import CartItem, ProductInfo
from core.exceptions import EmptyCartError, InvalidSelectionError


class Cart:
    """
    Clase que encapsula la lógica de negocio del carrito de compra
    """
    
    def __init__(self, items: Optional[List[Dict]] = None):
        """
        Inicializa el carrito
        
        Args:
            items: Lista de items del carrito (dicts serializados)
        """
        self._items: List[CartItem] = []
        if items:
            self._items = [CartItem(**item) for item in items]
    
    def add_product(
        self, 
        product: ProductInfo, 
        quantity: int = 1,
        commerce_id: Optional[str] = None
    ) -> CartItem:
        """
        Agrega un producto al carrito o incrementa su cantidad
        
        Args:
            product: Información del producto
            quantity: Cantidad a agregar
            commerce_id: ID del comercio (usa product.commerceId si no se provee)
        
        Returns:
            El item agregado o actualizado
        
        Raises:
            InvalidSelectionError: Si la cantidad es inválida
        """
        if quantity < 1:
            raise InvalidSelectionError(f"Cantidad inválida: {quantity}")
        
        # Usar commerce_id del producto si no se provee
        final_commerce_id = commerce_id or product.commerceId
        
        if not final_commerce_id:
            raise InvalidSelectionError("El producto no tiene commerceId asociado")
        
        # Buscar si ya existe el producto
        existing_item = self.find_item(product.id)
        
        if existing_item:
            # Incrementar cantidad
            existing_item.quantity += quantity
            return existing_item
        else:
            # Crear nuevo item
            new_item = CartItem(
                productId=product.id,
                productName=product.name,
                quantity=quantity,
                price=product.price,
                commerceId=final_commerce_id
            )
            self._items.append(new_item)
            return new_item
    
    def remove_product(self, product_id: str) -> bool:
        """
        Elimina un producto del carrito
        
        Args:
            product_id: ID del producto a eliminar
        
        Returns:
            True si se eliminó, False si no existía
        """
        initial_length = len(self._items)
        self._items = [item for item in self._items if item.productId != product_id]
        return len(self._items) < initial_length
    
    def update_quantity(self, product_id: str, quantity: int) -> Optional[CartItem]:
        """
        Actualiza la cantidad de un producto
        
        Args:
            product_id: ID del producto
            quantity: Nueva cantidad (si es 0, elimina el producto)
        
        Returns:
            El item actualizado o None si se eliminó
        
        Raises:
            InvalidSelectionError: Si la cantidad es negativa
        """
        if quantity < 0:
            raise InvalidSelectionError(f"Cantidad inválida: {quantity}")
        
        if quantity == 0:
            self.remove_product(product_id)
            return None
        
        item = self.find_item(product_id)
        if item:
            item.quantity = quantity
            return item
        
        return None
    
    def find_item(self, product_id: str) -> Optional[CartItem]:
        """
        Busca un item por ID de producto
        
        Args:
            product_id: ID del producto
        
        Returns:
            El CartItem o None si no existe
        """
        for item in self._items:
            if item.productId == product_id:
                return item
        return None
    
    def clear(self):
        """Vacía el carrito"""
        self._items = []
    
    def get_total(self) -> float:
        """
        Calcula el total del carrito
        
        Returns:
            Suma total de todos los items
        """
        return sum(item.total for item in self._items)
    
    def get_item_count(self) -> int:
        """
        Retorna la cantidad total de items (suma de cantidades)
        
        Returns:
            Total de items en el carrito
        """
        return sum(item.quantity for item in self._items)
    
    def is_empty(self) -> bool:
        """
        Verifica si el carrito está vacío
        
        Returns:
            True si está vacío
        """
        return len(self._items) == 0
    
    def get_product_ids(self) -> List[str]:
        """
        Obtiene la lista de IDs de productos
        
        Returns:
            Lista de product IDs
        """
        return [item.productId for item in self._items]
    
    def get_commerce_ids(self) -> List[str]:
        """
        Obtiene la lista única de IDs de comercios
        
        Returns:
            Lista de commerce IDs únicos
        """
        return list(set(item.commerceId for item in self._items))
    
    def validate_single_commerce(self) -> bool:
        """
        Valida que todos los productos sean del mismo comercio
        (Regla de negocio: un pedido solo puede tener productos de un comercio)
        
        Returns:
            True si todos son del mismo comercio
        """
        commerce_ids = self.get_commerce_ids()
        return len(commerce_ids) <= 1
    
    def to_dict_list(self) -> List[Dict]:
        """
        Serializa el carrito a lista de dicts (para el estado de LangGraph)
        
        Returns:
            Lista de dicts con los items del carrito
        """
        return [item.model_dump() for item in self._items]
    
    def get_items(self) -> List[CartItem]:
        """
        Retorna los items del carrito
        
        Returns:
            Lista de CartItem
        """
        return self._items.copy()
    
    def __len__(self) -> int:
        """Retorna la cantidad de items diferentes"""
        return len(self._items)
    
    def __repr__(self) -> str:
        return f"Cart(items={len(self._items)}, total=${self.get_total():.2f})"
