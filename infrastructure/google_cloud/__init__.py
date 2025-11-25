"""
Clientes de Google Cloud Platform
"""
from infrastructure.google_cloud.speech_client import GoogleSpeechClient
from infrastructure.google_cloud.tts_client import GoogleTTSClient

__all__ = ["GoogleSpeechClient", "GoogleTTSClient"]
