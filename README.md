# LangGraph Delivery Agent

Backend en FastAPI para un agente conversacional orientado a delivery, con soporte de voz (STT/TTS) usando Google Cloud y un flujo de LangGraph.

## Requerimientos previos
- Python 3.10+ recomendado
- Credenciales de Google Cloud (Speech-to-Text y Text-to-Speech) en `gcp-credentials.json`
- Claves de API: `GOOGLE_API_KEY`, `LANGSMITH_API_KEY`
- MongoDB Atlas o instancia local (segun tu .env)

## Instalacion
1) Clona el repo y entra en la carpeta del proyecto.
2) Crea y activa un entorno virtual:
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate   # Windows
   source .venv/bin/activate  # Linux/Mac
   ```
3) Instala dependencias:
   ```bash
   pip install -r requirements.txt
   ```
4) Copia el ejemplo de variables y ajusta tus valores:
   ```bash
   cp .env.example .env   # o copia manual en Windows
   ```
   - Coloca tu archivo de credenciales de Google en la raiz como `gcp-credentials.json` (ya esta ignorado en git).
   - Asegura que `GOOGLE_CLOUD_CREDENTIALS_PATH=gcp-credentials.json`.
   - Completa las claves de MongoDB (Atlas o local) y los datos de Turbox si los usas.

## Ejecucion
Inicia el servidor de desarrollo:
```bash
uvicorn main:app --reload 
```

## Endpoints principales
- `GET /` health basico con metadata del servicio
- `GET /health` health detallado (modelo, idiomas)
- `GET /docs` Swagger UI
- `WS /ws/audio-chat/{session_id}` WebSocket para chat de voz (envia audio en base64, recibe texto y audio)

## Variables de entorno clave (.env)
- Google: `GOOGLE_API_KEY`, `GOOGLE_CLOUD_PROJECT_ID`, `GOOGLE_CLOUD_CREDENTIALS_PATH`
- LangSmith/observabilidad: `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`, `LANGSMITH_ENDPOINT`
- LLM: `LLM_MODEL`, `LLM_TEMPERATURE`, `LLM_MAX_TOKENS`
- MongoDB: `MONGODB_USERNAME`, `MONGODB_PASSWORD`, `MONGODB_CLUSTER`, `MONGODB_DATABASE` (o `MONGODB_HOST`, `MONGODB_PORT`)
- API Turbox: `API_BASE_URL`, `TURBOX_USER_ID`, `TURBOX_VENDOR_ID`, `TURBOX_ACCESS_TOKEN`
- Audio: `SPEECH_LANGUAGE_CODE`, `SPEECH_SAMPLE_RATE`, `TTS_LANGUAGE_CODE`, `TTS_VOICE_NAME`
- CORS y app: `CORS_ORIGINS`, `APP_DEBUG`, `LOG_LEVEL`, `API_HOST`, `API_PORT`

## Estructura rapida
- `main.py` punto de entrada FastAPI
- `config/settings.py` carga y valida configuraciones (.env)
- `api/websockets/audio_chat.py` WebSocket de chat de voz con LangGraph
- `agent/` definicion del grafo y herramientas
- `infrastructure/` clientes externos (Google, etc.)
- `storage/` y `logs/` directorios creados automaticamente si no existen

## Comandos utiles
- Ejecutar tests (si estan configurados): `pytest`
- Formateo (si lo deseas): `black .`

## Notas
- `.env` y `gcp-credentials.json` estan ignorados en git por seguridad.
- Ajusta los modelos/idiomas de voz en el .env segun tu caso de uso.
