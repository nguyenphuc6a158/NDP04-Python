from fastapi import Request

def get_ollama_service(request: Request):
    return request.app.state.ollama_service

def get_tts_service(request: Request):
    return request.app.state.tts_service