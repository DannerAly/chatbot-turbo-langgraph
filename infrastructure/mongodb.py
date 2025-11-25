import logging
from typing import List, Optional, Dict
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, OperationFailure
from config.settings import settings
from core.exceptions import DatabaseConnectionError
from domain.models import ProductInfo

logger = logging.getLogger(__name__)

class MongoDBClient:

    def __init__(self):
        try:
            self.uri = settings.mongodb_uri
            self.client = MongoClient(self.uri)
            self.client.admin.command('ping')
            self.db = self.client[settings.MONGODB_DATABASE]
            self.products_collection = self.db['products']

            logger.info(f"✅ MongoDB conectado exitosamente")
            
        except ConnectionFailure as e:
            logger.error(f"Error conectando a MongoDB: {e}")
            raise DatabaseConnectionError(f"No se pudo conectar a MongoDB: {e}")
        except Exception as e:
            logger.error(f"Error inesperado en MongoDB: {e}")
            raise DatabaseConnectionError(f"Error inicializando MongoDB: {e}")
        

    def search_products(
        self,
        query: str,
        limit: int = 5
    ) -> List[ProductInfo]:
    
        try:
            logger.info(f"Buscando productos en MongoDB: '{query}'")

            search_filter = {
                "$or": [
                    {"nombre": {"$regex": query, "$options": "i"}},
                    {"descripcion": {"$regex": query, "$options": "i"}}
                ]
            }

            cursor = self.products_collection.find(search_filter).limit(limit)   

            products = []

            for doc in cursor:
                try:
                    product = ProductInfo(
                        id=str(doc.get("_id")),
                        productId=doc.get("product_id"),  # Campo correcto con guion bajo
                        name=doc.get("nombre"),
                        description=doc.get("descripcion"),
                        imageUrl=doc.get("imagen"),
                        price=float(doc.get("precio", 0))  # Convertir a float
                    )
                    products.append(product)
                    logger.info(f"✅ Producto parseado: {product.name} (ID: {product.productId})")
                except Exception as e:
                    logger.warning(f"⚠️ Error parseando producto {doc.get('_id')}: {e}")
                    continue
                    
            return products
        except OperationFailure as e:
            logger.error(f"Error en operación de búsqueda: {e}")
            return []
        except Exception as e:
            logger.error(f"Error inesperado buscando productos: {e}")
            return []
        

    def get_product_by_id(self, product_id: str) -> Optional[ProductInfo]:
        try:
            from bson.objectid import ObjectId
            
            logger.info(f"Buscando producto por ID: {product_id}")
            
            # Intentar buscar por product_id primero, luego por _id
            doc = self.products_collection.find_one({"product_id": product_id})
            
            if not doc:
                # Intentar como ObjectId si es válido
                try:
                    doc = self.products_collection.find_one({"_id": ObjectId(product_id)})
                except:
                    pass
            
            if not doc:
                logger.warning(f"Producto no encontrado: {product_id}")
                return None
            
            # Convertir a ProductInfo
            product = ProductInfo(
                id=doc.get("product_id", str(doc["_id"])),
                name=doc.get("nombre", ""),
                price=float(doc.get("precio", 0)),
                commerce="Comercio",
                commerceId=doc.get("commerce_id", "unknown"),
                description=doc.get("descripcion", ""),
                category=doc.get("category", ""),
                imageUrl=doc.get("imagen", "")
            )
            
            logger.info(f"Producto encontrado: {product.name}")
            return product
            
        except Exception as e:
            logger.error(f"Error obteniendo producto: {e}")
            return None