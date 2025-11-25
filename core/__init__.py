"""
Módulo core con utilidades compartidas
"""
from core.logger import setup_logger, agent_logger
from core.exceptions import (
    AgentException,
    IntentionClassificationError,
    ProductNotFoundError,
    InvalidSelectionError,
    EmptyCartError,
    DatabaseConnectionError,
    APIClientError,
    OrderCreationError,
    PaymentProcessingError,
    InvalidStateError,
    ConfigurationError,
)

__all__ = [
    # Logger
    "setup_logger",
    "agent_logger",
    # Exceptions
    "AgentException",
    "IntentionClassificationError",
    "ProductNotFoundError",
    "InvalidSelectionError",
    "EmptyCartError",
    "DatabaseConnectionError",
    "APIClientError",
    "OrderCreationError",
    "PaymentProcessingError",
    "InvalidStateError",
    "ConfigurationError",
]
