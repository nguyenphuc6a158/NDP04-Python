import asyncio
import shutil
import subprocess

from ollama import AsyncClient

from app.core.config import settings


class OllamaManager:

    def __init__(self):
        self.client = AsyncClient(host=settings.OLLAMA_HOST)
        self.process = None

    async def start_server(self):

        # Kiểm tra Ollama Server đã chạy chưa
        try:
            await self.client.list()
            print("Ollama Server đã hoạt động")
            return

        except Exception:
            pass

        if not settings.OLLAMA_AUTO_START:
            raise RuntimeError("Ollama Server chưa được khởi động")

        # Tìm Ollama executable
        ollama_path = shutil.which("ollama")

        if not ollama_path:
            raise RuntimeError(
                "Không tìm thấy Ollama. "
                "Hãy cài đặt Ollama và thêm vào PATH."
            )

        print("Đang khởi động Ollama Server...")

        self.process = subprocess.Popen(
            [ollama_path, "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

        # Chờ Server sẵn sàng
        for _ in range(30):
            try:
                await self.client.list()
                print("Ollama Server đã sẵn sàng")
                return

            except Exception:
                await asyncio.sleep(1)

        raise RuntimeError("Không thể khởi động Ollama Server")

    async def load_model(self):

        print(f"Đang nạp model: {settings.OLLAMA_MODEL}")

        # Gọi model để nạp vào bộ nhớ
        await self.client.generate(
            model=settings.OLLAMA_MODEL,
            prompt="",
            keep_alive=settings.OLLAMA_KEEP_ALIVE
        )

        print("Model AI đã sẵn sàng")

    async def initialize(self):
        await self.start_server()
        await self.load_model()

    async def shutdown(self):
        try:
            await self.client.generate(
                model=settings.OLLAMA_MODEL,
                prompt="",
                keep_alive=0,
            )
            print(f"Đã dỡ model: {settings.OLLAMA_MODEL}")
        except Exception as error:
            print(f"Không thể dỡ model Ollama: {error}")
        finally:
            await self.client.close()
