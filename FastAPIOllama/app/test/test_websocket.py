import asyncio
import argparse
import json

from websockets.asyncio.client import connect
from websockets.exceptions import WebSocketException


async def main() -> None:
    parser = argparse.ArgumentParser(description="Kiểm thử WebSocket chat")
    parser.add_argument(
        "--url",
        default="ws://127.0.0.1:8000/ws/chat",
        help="WebSocket URL của API",
    )
    uri = parser.parse_args().url
    question = input("Nhập câu hỏi: ").strip()

    if not question:
        print("Câu hỏi không được để trống.")
        return

    try:
        async with connect(uri) as websocket:
            await websocket.send(json.dumps({"question": question}, ensure_ascii=False))
            print("Trợ lý: ", end="", flush=True)

            while True:
                message = json.loads(await websocket.recv())

                if message.get("type") == "token":
                    print(message.get("content", ""), end="", flush=True)
                elif message.get("type") == "done":
                    print()
                    break
                elif message.get("type") == "error":
                    print(f"\nLỗi từ server: {message.get('message', 'Không rõ lỗi')}")
                    break
    except (OSError, WebSocketException) as error:
        print(f"Không kết nối được tới {uri}. Hãy chạy API trước. Chi tiết: {error}")


if __name__ == "__main__":
    asyncio.run(main())
