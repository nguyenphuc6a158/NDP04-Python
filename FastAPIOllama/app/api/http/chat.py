import asyncio
import re

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.schemas.chat import Question
from app.services.Ollama.ollama_service import OllamaService
from app.services.TTS.tts_service import TTSService
from app.api.dependencies import (
    get_ollama_service,
    get_tts_service
)

router = APIRouter(prefix="/chat", tags=["Chat"])


# HTTP Streaming văn bản
@router.post("/stream")
async def chat_stream(
    q: Question,
    ollama: OllamaService = Depends(get_ollama_service)
):
    async def generate():
        async for content in ollama.chat_stream(q.question):
            yield content

    return StreamingResponse(
        generate(),
        media_type="text/plain; charset=utf-8"
    )


# HTTP Streaming âm thanh
@router.post("/audio")
async def chat_audio(
    q: Question,
    ollama: OllamaService = Depends(get_ollama_service),
    tts: TTSService = Depends(get_tts_service)
):
    async def generate():
        buffer = ""

        async for content in ollama.chat_stream(q.question):
            buffer += content

            *done, buffer = re.split(
                r"(?<=[.!?\n])\s+",
                buffer
            )

            for sentence in done:
                if sentence.strip():
                    audio = await asyncio.to_thread(
                        tts.synthesize,
                        sentence
                    )
                    yield audio

        if buffer.strip():
            audio = await asyncio.to_thread(
                tts.synthesize,
                buffer
            )
            yield audio

    return StreamingResponse(
        generate(),
        media_type="application/octet-stream"
    )