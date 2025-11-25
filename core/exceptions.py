"""
Excepciones personalizadas del proyecto
"""


class AgentException(Exception):
    """Excepción base para errores del agente"""
    pass


class IntentionClassificationError(AgentException):
    """Error al clasificar la intención del usuario"""
    pass


class ProductNotFoundError(AgentException):
    """Producto no encontrado en la base de datos"""
    pass


class InvalidSelectionError(AgentException):
    """Selección de producto inválida por parte del usuario"""
    pass


class EmptyCartError(AgentException):
    """El carrito está vacío"""
    pass


class DatabaseConnectionError(AgentException):
    """Error de conexión a MongoDB"""
    pass


class APIClientError(AgentException):
    """Error al comunicarse con APIs externas"""
    pass


class OrderCreationError(AgentException):
    """Error al crear la orden"""
    pass


class PaymentProcessingError(AgentException):
    """Error al procesar el pago"""
    pass


class InvalidStateError(AgentException):
    """Estado inválido del agente"""
    pass


class ConfigurationError(AgentException):
    """Error en la configuración del proyecto"""
    pass
