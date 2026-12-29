from ollama import AsyncClient

class OllamaService:

    def __init__(self, client: AsyncClient, model: str):
        self.client = client
        self.model = model

    async def chat_stream(self, question: str):
        stream = await self.client.chat(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Trả lời bằng tiếng Việt, tối đa 3 câu ngắn, "
                        "không dùng ký hiệu, emoji hay gạch đầu dòng."
                    )
                },
                {
                    "role": "user",
                    "content": question
                }
            ],
            think=False,
            keep_alive=-1,
            stream=True
        )

        async for part in stream:
            content = part.message.content

            if content:
                yield content