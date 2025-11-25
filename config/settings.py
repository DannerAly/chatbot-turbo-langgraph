"""
Configuración centralizada del proyecto
Carga variables de entorno y define constantes
"""
import os
from pathlib import Path
from typing import Optional
from pydantic import BaseModel
from dotenv import load_dotenv

# Cargar .env desde la raíz del proyecto
ROOT_DIR = Path(__file__).parent.parent
ENV_FILE = ROOT_DIR / ".env"

if ENV_FILE.exists():
    load_dotenv(ENV_FILE)


class Settings(BaseModel):
    """
    Configuración del proyecto usando Pydantic
    Valida tipos y proporciona valores por defecto
    """
    
    # ========================================
    # GOOGLE AI / GEMINI
    # ========================================
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
    GOOGLE_CLOUD_PROJECT_ID: Optional[str] = os.getenv("GOOGLE_CLOUD_PROJECT_ID")
    GOOGLE_CLOUD_CREDENTIALS_PATH: Optional[str] = os.getenv("GOOGLE_CLOUD_CREDENTIALS_PATH")
    
    # Speech-to-Text
    SPEECH_LANGUAGE_CODE: str = os.getenv("SPEECH_LANGUAGE_CODE", "es-BO")
    SPEECH_SAMPLE_RATE: int = int(os.getenv("SPEECH_SAMPLE_RATE", "48000"))
    SPEECH_ENCODING: str = os.getenv("SPEECH_ENCODING", "WEBM_OPUS")

    # Text-to-Speech
    TTS_LANGUAGE_CODE: str = os.getenv("TTS_LANGUAGE_CODE", "es-BO")
    TTS_VOICE_NAME: Optional[str] = os.getenv("TTS_VOICE_NAME", "es-US-Neural2-A")
    TTS_SPEAKING_RATE: float = float(os.getenv("TTS_SPEAKING_RATE", "1.0"))

    # ========================================
    # LLM CONFIGURATION
    # ========================================
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gemini-2.0-flash")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.3"))
    LLM_MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "2048"))
    
    # ========================================
    # MONGODB CONFIGURATION
    # ========================================
    MONGODB_USERNAME: str = os.getenv("MONGODB_USERNAME", "")
    MONGODB_PASSWORD: str = os.getenv("MONGODB_PASSWORD", "")
    MONGODB_CLUSTER: str = os.getenv("MONGODB_CLUSTER", "")
    MONGODB_DATABASE: str = os.getenv("MONGODB_DATABASE", "chatbot_db")
    
    # MongoDB Local (alternativa)
    MONGODB_HOST: str = os.getenv("MONGODB_HOST", "localhost")
    MONGODB_PORT: int = int(os.getenv("MONGODB_PORT", "27017"))
    
    # ========================================
    # API CONFIGURATION
    # ========================================
    API_BASE_URL: str = os.getenv("API_BASE_URL", "https://web.turbox.com.bo/api/")
    
    # Credenciales Turbox (temporal - hardcoded)
    TURBOX_USER_ID: int = int(os.getenv("TURBOX_USER_ID", "1563416"))
    TURBOX_VENDOR_ID: int = int(os.getenv("TURBOX_VENDOR_ID", "8400617"))
    TURBOX_ACCESS_TOKEN: str = os.getenv("TURBOX_ACCESS_TOKEN", "7679e0683a80d8b0f462501351a2c2754f7058653cab0dfd100e05959507a7b94e9ea41dc8e14e16cafa93f3e946f03353b93a2bf0aef67c629b21946a140950")
    TURBOX_DOMAIN: str = os.getenv("TURBOX_DOMAIN", "web.turbox.com.bo")
    TURBOX_LANGUAGE: str = os.getenv("TURBOX_LANGUAGE", "es-mx")
    
    # Ubicación por defecto (Santa Cruz, Bolivia - temporal)
    DEFAULT_USER_LATITUDE: float = float(os.getenv("DEFAULT_USER_LATITUDE", "-17.7459852"))
    DEFAULT_USER_LONGITUDE: float = float(os.getenv("DEFAULT_USER_LONGITUDE", "-63.195595"))

    # ========================================
    # JWT AUTHENTICATION
    # ========================================
    JWT_SECRET: Optional[str] = os.getenv("JWT_SECRET")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    JWT_EXPIRATION_HOURS: int = int(os.getenv("JWT_EXPIRATION_HOURS", "24"))
    
    # ========================================
    # APPLICATION SETTINGS
    # ========================================
    APP_DEBUG: bool = os.getenv("APP_DEBUG", "False").lower() == "true"
    SESSION_TIMEOUT_MINUTES: int = int(os.getenv("SESSION_TIMEOUT_MINUTES", "30"))
    MAX_CONVERSATION_HISTORY: int = int(os.getenv("MAX_CONVERSATION_HISTORY", "50"))
    
    # ========================================
    # RATE LIMITING
    # ========================================
    RATE_LIMIT_REQUESTS: int = int(os.getenv("RATE_LIMIT_REQUESTS", "100"))
    RATE_LIMIT_PERIOD: int = int(os.getenv("RATE_LIMIT_PERIOD", "60"))
    
    # ========================================
    # CHECKPOINTING / STORAGE
    # ========================================
    CHECKPOINT_TYPE: str = os.getenv("CHECKPOINT_TYPE", "sqlite")
    CHECKPOINT_DB_PATH: str = os.getenv("CHECKPOINT_DB_PATH", "./storage/checkpoints.db")
    REDIS_URL: Optional[str] = os.getenv("REDIS_URL")
    
    # ========================================
    # CORS
    # ========================================
    CORS_ORIGINS: str = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173")
    CORS_ALLOW_CREDENTIALS: bool = os.getenv("CORS_ALLOW_CREDENTIALS", "True").lower() == "true"
    
    # ========================================
    # COMPUTED PROPERTIES
    # ========================================
    
    @property
    def mongodb_uri(self) -> str:
        """Construye la URI de MongoDB Atlas"""
        return (
            f"mongodb+srv://{self.MONGODB_USERNAME}:{self.MONGODB_PASSWORD}"
            f"@{self.MONGODB_CLUSTER}/{self.MONGODB_DATABASE}"
            f"?retryWrites=true&w=majority"
        )
    
    @property
    def mongodb_local_uri(self) -> str:
        """Construye la URI de MongoDB local"""
        return f"mongodb://{self.MONGODB_HOST}:{self.MONGODB_PORT}"
    
    @property
    def cors_origins_list(self) -> list[str]:
        """Convierte CORS_ORIGINS a lista"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]


# Instancia global de configuración
settings = Settings()


# ========================================
# PATHS DEL PROYECTO
# ========================================
PROJECT_ROOT = ROOT_DIR
LOGS_DIR = PROJECT_ROOT / "logs"
STORAGE_DIR = PROJECT_ROOT / "storage"

# Crear directorios si no existen
LOGS_DIR.mkdir(exist_ok=True)
STORAGE_DIR.mkdir(exist_ok=True)


# ========================================
# VALIDACIONES AL IMPORTAR
# ========================================
def validate_configuration():
    """Valida que la configuración crítica esté presente"""
    errors = []
    
    if not settings.GOOGLE_API_KEY:
        errors.append("GOOGLE_API_KEY no está configurada")
    
    if not settings.MONGODB_USERNAME or not settings.MONGODB_PASSWORD:
        errors.append("Credenciales de MongoDB no configuradas")
    
    if errors:
        error_msg = "\n".join(f"  - {err}" for err in errors)
        raise ValueError(
            f"Errores de configuración:\n{error_msg}\n\n"
            f"Revisa tu archivo .env en: {ENV_FILE}"
        )


# Ejecutar validación al importar
validate_configuration()
