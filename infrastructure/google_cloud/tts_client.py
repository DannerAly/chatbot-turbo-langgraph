"""
Cliente para Google Cloud Text-to-Speech API
Adaptado a la nueva arquitectura
"""
from google.cloud import texttospeech
from google.oauth2 import service_account
import logging
from typing import Optional
import base64
from config.settings import settings
from core.exceptions import APIClientError

logger = logging.getLogger(__name__)


class GoogleTTSClient:
    """Cliente para Google Cloud Text-to-Speech API"""
    
    def __init__(self):
        """Inicializar cliente de Google TTS"""
        try:
            credentials_path = settings.GOOGLE_CLOUD_CREDENTIALS_PATH
            
            if not credentials_path:
                raise APIClientError("GOOGLE_CLOUD_CREDENTIALS_PATH no configurado")
            
            credentials = service_account.Credentials.from_service_account_file(
                credentials_path
            )

            self.client = texttospeech.TextToSpeechClient(credentials=credentials)
            
            logger.info("✅ Google Text-to-Speech inicializado correctamente")

        except Exception as e:
            logger.error(f"❌ Error inicializando Google Text-to-Speech: {e}")
            raise APIClientError(f"Error inicializando TTS: {e}")

    async def text_to_speech(
        self,
        text: str,
        language_code: Optional[str] = None,
        voice_name: Optional[str] = None,
        speaking_rate: Optional[float] = None,
        pitch: float = 0.0,
        audio_encoding: str = "MP3"
    ) -> Optional[bytes]:
        """
        Convierte texto a audio usando Google TTS
        
        Args:
            text: Texto a convertir
            language_code: Código del idioma (default: desde settings)
            voice_name: Nombre de la voz (default: desde settings)
            speaking_rate: Velocidad del habla (default: desde settings)
            pitch: Tono de la voz
            audio_encoding: Formato del audio
            
        Returns:
            Bytes del audio o None si hay error
        """
        try:
            # Valores por defecto desde configuración
            language_code = language_code or settings.TTS_LANGUAGE_CODE
            voice_name = voice_name or settings.TTS_VOICE_NAME
            speaking_rate = speaking_rate or settings.TTS_SPEAKING_RATE
            
            # Configurar entrada de texto
            synthesis_input = texttospeech.SynthesisInput(text=text)
            
            # Configurar voz
            voice_params = {}
            
            if voice_name:
                # Usar voz especificada
                voice_params["name"] = voice_name
                # Extraer language_code del voice_name (primeros 5 chars, ej: es-US)
                voice_params["language_code"] = voice_name[:5] if len(voice_name) >= 5 else language_code
            else:
                # Mapear códigos de idioma a las mejores voces
                if language_code in ["es-BO", "es-AR", "es-CL", "es-CO", "es-PE", "es-VE"]:
                    voice_params["name"] = "es-US-Neural2-A"
                    voice_params["language_code"] = "es-US"
                elif language_code == "es-US":
                    voice_params["name"] = "es-US-Neural2-B"
                    voice_params["language_code"] = "es-US"
                elif language_code == "es-MX":
                    voice_params["name"] = "es-US-Studio-B"
                    voice_params["language_code"] = "es-US"
                elif language_code == "es-ES":
                    voice_params["name"] = "es-ES-Neural2-B"
                    voice_params["language_code"] = "es-ES"
                else:
                    voice_params["language_code"] = language_code
                    voice_params["ssml_gender"] = texttospeech.SsmlVoiceGender.NEUTRAL
            
            voice = texttospeech.VoiceSelectionParams(**voice_params)
            
            # Mapear encoding string a enum
            encoding_map = {
                "MP3": texttospeech.AudioEncoding.MP3,
                "LINEAR16": texttospeech.AudioEncoding.LINEAR16,
                "OGG_OPUS": texttospeech.AudioEncoding.OGG_OPUS,
            }
            
            # Configurar audio
            audio_config = texttospeech.AudioConfig(
                audio_encoding=encoding_map.get(
                    audio_encoding, 
                    texttospeech.AudioEncoding.MP3
                ),
                speaking_rate=speaking_rate,
                pitch=pitch
            )
            
            logger.info(f"🔊 Generando TTS: '{text[:50]}...'")
            logger.info(f"   🎤 Voz: {voice_params.get('name', 'default')}")
            
            # Generar audio
            response = self.client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config
            )
            
            logger.info(f"✅ Audio generado exitosamente ({len(response.audio_content)} bytes)")
            
            return response.audio_content
            
        except Exception as e:
            logger.error(f"❌ Error generando audio: {e}")
            raise APIClientError(f"Error en TTS: {e}")
    
    async def text_to_speech_base64(
        self,
        text: str,
        language_code: Optional[str] = None,
        voice_name: Optional[str] = None,
        speaking_rate: Optional[float] = None,
        pitch: float = 0.0,
        audio_encoding: str = "MP3"
    ) -> Optional[str]:
        """
        Convierte texto a audio y retorna en base64
        
        Args:
            text: Texto a convertir
            language_code: Código del idioma
            voice_name: Nombre de la voz
            speaking_rate: Velocidad del habla
            pitch: Tono de la voz
            audio_encoding: Formato del audio
            
        Returns:
            Audio en base64 o None si hay error
        """
        try:
            audio_bytes = await self.text_to_speech(
                text=text,
                language_code=language_code,
                voice_name=voice_name,
                speaking_rate=speaking_rate,
                pitch=pitch,
                audio_encoding=audio_encoding
            )
            
            if audio_bytes:
                audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
                return audio_base64
            
            return None
            
        except Exception as e:
            logger.error(f"❌ Error generando audio base64: {e}")
            raise APIClientError(f"Error en TTS base64: {e}")
    
    def get_available_voices(self, language_code: Optional[str] = None) -> list:
        """
        Obtiene lista de voces disponibles
        
        Args:
            language_code: Filtrar por idioma (opcional)
            
        Returns:
            Lista de voces disponibles
        """
        try:
            response = self.client.list_voices(language_code=language_code)
            
            voices = []
            for voice in response.voices:
                voices.append({
                    "name": voice.name,
                    "language_codes": voice.language_codes,
                    "gender": texttospeech.SsmlVoiceGender(voice.ssml_gender).name
                })
            
            return voices
            
        except Exception as e:
            logger.error(f"Error obteniendo voces: {e}")
            return []
