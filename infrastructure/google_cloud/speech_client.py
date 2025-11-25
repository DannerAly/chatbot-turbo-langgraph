"""
Cliente para Google Cloud Speech-to-Text API
Adaptado a la nueva arquitectura
"""
import logging
from typing import Optional
from google.cloud import speech
from google.oauth2 import service_account
from config.settings import settings
from core.exceptions import APIClientError
import os

logger = logging.getLogger(__name__)


class GoogleSpeechClient:
    """Cliente para Google Cloud Speech-to-Text API"""

    def __init__(self):
        """
        Inicializar cliente de Google Speech-to-Text
        """
        try:
            # Configurar credenciales
            credentials_path = settings.GOOGLE_CLOUD_CREDENTIALS_PATH
            
            if not credentials_path:
                raise APIClientError("GOOGLE_CLOUD_CREDENTIALS_PATH no configurado")
            
            # Verificar que el archivo existe
            if not os.path.exists(credentials_path):
                raise FileNotFoundError(
                    f"Archivo de credenciales no encontrado: {credentials_path}"
                )
            
            # Crear credenciales desde el archivo JSON
            credentials = service_account.Credentials.from_service_account_file(
                credentials_path
            )
            
            # Inicializar cliente
            self.client = speech.SpeechClient(credentials=credentials)
            
            logger.info(f"✅ Google Speech-to-Text inicializado correctamente")
            logger.info(f"📁 Credenciales: {credentials_path}")
            logger.info(f"🌍 Proyecto: {settings.GOOGLE_CLOUD_PROJECT_ID}")
            
        except Exception as e:
            logger.error(f"❌ Error inicializando Google Speech-to-Text: {e}")
            raise APIClientError(f"Error inicializando Speech-to-Text: {e}")

    async def transcribe_audio(
        self,
        audio_data: bytes,
        language_code: Optional[str] = None,
        sample_rate: Optional[int] = None,
        encoding: Optional[str] = None
    ) -> Optional[str]:
        """
        Transcribe audio a texto usando Google Speech-to-Text
        
        Args:
            audio_data: Bytes del archivo de audio
            language_code: Código del idioma (default: desde settings)
            sample_rate: Sample rate en Hz (default: desde settings)
            encoding: Encoding del audio (default: desde settings)
            
        Returns:
            Texto transcrito o None si hay error
        """
        try:
            # Valores por defecto desde configuración
            language_code = language_code or settings.SPEECH_LANGUAGE_CODE
            sample_rate = sample_rate or settings.SPEECH_SAMPLE_RATE
            encoding_str = encoding or settings.SPEECH_ENCODING
            
            # Mapear encoding string a enum de Google
            encoding_map = {
                "WEBM_OPUS": speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,
                "LINEAR16": speech.RecognitionConfig.AudioEncoding.LINEAR16,
                "FLAC": speech.RecognitionConfig.AudioEncoding.FLAC,
                "MP3": speech.RecognitionConfig.AudioEncoding.MP3,
                "OGG_OPUS": speech.RecognitionConfig.AudioEncoding.OGG_OPUS,
            }
            
            audio_encoding = encoding_map.get(
                encoding_str,
                speech.RecognitionConfig.AudioEncoding.WEBM_OPUS
            )
            
            logger.info(f"🎤 Transcribiendo audio:")
            logger.info(f"   📊 Tamaño: {len(audio_data)} bytes")
            logger.info(f"   🌍 Idioma: {language_code}")
            logger.info(f"   🎵 Sample rate: {sample_rate} Hz")
            logger.info(f"   📦 Encoding: {encoding_str}")
            
            # Crear objeto de audio
            audio = speech.RecognitionAudio(content=audio_data)
            
            # Configurar reconocimiento
            config = speech.RecognitionConfig(
                encoding=audio_encoding,
                sample_rate_hertz=sample_rate,
                language_code=language_code,
                enable_automatic_punctuation=True,
                enable_word_time_offsets=False,
                model="default",
            )
            
            # Realizar transcripción
            response = self.client.recognize(config=config, audio=audio)
            
            # Procesar respuesta
            if not response.results:
                logger.warning("⚠️ No se obtuvieron resultados de transcripción")
                return None
            
            # Obtener la mejor transcripción
            transcription = ""
            for result in response.results:
                alternative = result.alternatives[0]
                transcription += alternative.transcript + " "
                logger.info(f"   ✓ Confianza: {alternative.confidence:.2%}")
            
            transcription = transcription.strip()
            
            logger.info(f"✅ Transcripción exitosa: '{transcription[:100]}...'")
            return transcription
            
        except Exception as e:
            logger.error(f"❌ Error transcribiendo audio: {e}")
            logger.exception(e)
            raise APIClientError(f"Error en transcripción: {e}")

    async def transcribe_audio_streaming(
        self,
        audio_chunks: list,
        language_code: Optional[str] = None,
        sample_rate: Optional[int] = None,
        encoding: Optional[str] = None
    ) -> Optional[str]:
        """
        Transcribe audio usando streaming (para audio largo)
        
        Args:
            audio_chunks: Lista de chunks de audio (bytes)
            language_code: Código del idioma
            sample_rate: Sample rate en Hz
            encoding: Encoding del audio
            
        Returns:
            Texto transcrito o None si hay error
        """
        try:
            language_code = language_code or settings.SPEECH_LANGUAGE_CODE
            sample_rate = sample_rate or settings.SPEECH_SAMPLE_RATE
            encoding_str = encoding or settings.SPEECH_ENCODING
            
            encoding_map = {
                "WEBM_OPUS": speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,
                "LINEAR16": speech.RecognitionConfig.AudioEncoding.LINEAR16,
                "FLAC": speech.RecognitionConfig.AudioEncoding.FLAC,
                "MP3": speech.RecognitionConfig.AudioEncoding.MP3,
                "OGG_OPUS": speech.RecognitionConfig.AudioEncoding.OGG_OPUS,
            }
            
            audio_encoding = encoding_map.get(
                encoding_str,
                speech.RecognitionConfig.AudioEncoding.WEBM_OPUS
            )
            
            logger.info(f"🎤 Transcripción streaming:")
            logger.info(f"   📊 Chunks: {len(audio_chunks)}")
            logger.info(f"   🌍 Idioma: {language_code}")
            
            # Configurar streaming
            config = speech.RecognitionConfig(
                encoding=audio_encoding,
                sample_rate_hertz=sample_rate,
                language_code=language_code,
                enable_automatic_punctuation=True,
            )
            
            streaming_config = speech.StreamingRecognitionConfig(
                config=config,
                interim_results=False
            )
            
            # Crear generador de requests
            def request_generator():
                yield speech.StreamingRecognizeRequest(
                    streaming_config=streaming_config
                )
                for chunk in audio_chunks:
                    yield speech.StreamingRecognizeRequest(audio_content=chunk)
            
            # Realizar streaming
            responses = self.client.streaming_recognize(request_generator())
            
            # Procesar respuestas
            transcription = ""
            for response in responses:
                for result in response.results:
                    if result.is_final:
                        alternative = result.alternatives[0]
                        transcription += alternative.transcript + " "
            
            transcription = transcription.strip()
            
            logger.info(f"✅ Transcripción streaming exitosa: '{transcription[:100]}...'")
            return transcription
            
        except Exception as e:
            logger.error(f"❌ Error en transcripción streaming: {e}")
            logger.exception(e)
            raise APIClientError(f"Error en streaming: {e}")

    def get_supported_languages(self) -> list:
        """Retorna lista de idiomas soportados"""
        return [
            "es-BO", "es-ES", "es-MX", "es-AR", 
            "es-CO", "en-US", "pt-BR"
        ]

    def get_supported_encodings(self) -> list:
        """Retorna lista de encodings soportados"""
        return ["WEBM_OPUS", "LINEAR16", "FLAC", "MP3", "OGG_OPUS"]
