from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.websocket.connection_manager import ConnectionManager
from app.services.Ollama.ollama_service import OllamaService

router = APIRouter(tags=["WebSocket"])

manager = ConnectionManager()


@router.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):

    await manager.connect(websocket)

    ollama: OllamaService = websocket.app.state.ollama_service

    try:
        while True:

            # Nhận câu hỏi từ Client
            data = await websocket.receive_json()

            question = data.get("question", "")

            if not question.strip():
                await websocket.send_json({
                    "type": "error",
                    "message": "Câu hỏi không được để trống"
                })
                continue

            # Streaming kết quả từ Ollama
            async for content in ollama.chat_stream(question):

                await websocket.send_json({
                    "type": "token",
                    "content": content
                })

            # Thông báo hoàn thành
            await websocket.send_json({
                "type": "done"
            })

    except WebSocketDisconnect:
        manager.disconnect(websocket)