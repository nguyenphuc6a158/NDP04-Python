from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.api.http.chat import router as http_chat_router
from app.api.websocket.chat import router as websocket_chat_router
from app.core.config import settings
from app.services.Ollama.ollama_manager import OllamaManager
from app.services.Ollama.ollama_service import OllamaService
from app.services.TTS.tts_service import TTSService


@asynccontextmanager
async def lifespan(app: FastAPI):
    ollama_manager = OllamaManager()
    try:
        await ollama_manager.initialize()

        app.state.ollama_service = OllamaService(
            client=ollama_manager.client,
            model=settings.OLLAMA_MODEL
        )

        app.state.ollama_manager = ollama_manager
        app.state.tts_service = TTSService(
            model_path=settings.PIPER_MODEL
        )

        yield
    finally:
        await ollama_manager.shutdown()


app = FastAPI(
    title=settings.APP_NAME,
    lifespan=lifespan
)

app.include_router(http_chat_router)
app.include_router(websocket_chat_router)
