# FastAPIOllama

API trợ lý tiếng Việt dùng FastAPI, Ollama và Piper TTS. Hướng dẫn này dành cho lần cài đặt đầu tiên trên Windows PowerShell.

## Yêu cầu

- Windows 10/11 và PowerShell
- Python 3.11 trở lên
- [Ollama](https://ollama.com/download) đã cài và có lệnh `ollama` trong `PATH`
- [uv](https://docs.astral.sh/uv/getting-started/installation/) để cài các thư viện Python
- Đủ dung lượng ổ đĩa và bộ nhớ cho model Ollama `qwen3.5:9b`; Ollama sẽ tải model này ở bước bên dưới

## Cài đặt lần đầu

Mở PowerShell tại thư mục dự án `FastAPIOllama`:

```powershell
cd D:\Phuc\NDP-Server\FastAPIOllama
```

Tạo file cấu hình `.env` từ mẫu:

```powershell
Copy-Item .env.example .env
```

Các giá trị mặc định đã khớp với dự án chạy trên máy hiện tại:

```dotenv
OLLAMA_HOST=http://127.0.0.1:11434
OLLAMA_MODEL=troly
OLLAMA_KEEP_ALIVE=-1s
OLLAMA_AUTO_START=True
PIPER_MODEL=models/vi_VN-vais1000-medium.onnx
```

Nếu Ollama chạy ở máy hoặc cổng khác, sửa `OLLAMA_HOST` trong `.env`. Model Piper và file cấu hình tương ứng đã nằm trong thư mục `models`.

Cài dependency Python:

```powershell
uv sync
```

Tải model nền được khai báo trong `Modelfile` rồi tạo model tên `troly`. Chạy các lệnh này từ thư mục dự án:

```powershell
ollama pull qwen3.5:9b
ollama create troly -f ..\Modelfile
```

Lệnh `ollama create` cần file `D:\Phuc\NDP-Server\Modelfile` có sẵn trong repository cha. Nếu bạn chỉ nhận được riêng thư mục `FastAPIOllama`, hãy đặt file Modelfile được cung cấp cạnh thư mục đó trước khi chạy lệnh.

## Chạy API

Từ thư mục `FastAPIOllama`, chạy:

```powershell
uv run python -X utf8 -m uvicorn app.main:app --reload
```

Khi khởi động thành công, mở:

- API: <http://127.0.0.1:8000/>
- Tài liệu Swagger: <http://127.0.0.1:8000/docs>

Ứng dụng kiểm tra Ollama, nạp model `troly` và khởi tạo Piper khi khởi động. Nếu thấy lỗi không tìm thấy model, kiểm tra kết quả `ollama list` và bảo đảm có model tên `troly`. Nếu báo không tìm thấy Ollama, cài Ollama hoặc thêm thư mục cài đặt của nó vào `PATH`.

## Gọi thử API

Trong một cửa sổ PowerShell khác, thử endpoint chat dạng stream:

```powershell
$body = @{ question = 'Xin chào, bạn có thể giúp gì?' } | ConvertTo-Json
Invoke-WebRequest `
  -Uri http://127.0.0.1:8000/chat/stream `
  -Method Post `
  -ContentType 'application/json' `
  -Body $body
```

Thử endpoint chuyển câu trả lời thành audio:

```powershell
Invoke-WebRequest `
  -Uri http://127.0.0.1:8000/chat/audio `
  -Method Post `
  -ContentType 'application/json' `
  -Body $body `
  -OutFile .\response-audio.pcm
```

Endpoint audio trả về dữ liệu PCM thô (`application/octet-stream`), không phải file WAV.

### WebSocket

Địa chỉ WebSocket là `ws://127.0.0.1:8000/ws/chat`. Gửi JSON có trường `question`:

```json
{"question":"Xin chào"}
```

Server gửi các message JSON dạng `token` trong lúc sinh câu trả lời, sau đó gửi `done`. Nếu câu hỏi trống, server gửi message `error`.

## Dừng server

Nhấn `Ctrl+C` trong cửa sổ đang chạy Uvicorn. Khi ứng dụng tắt, nó gửi yêu cầu dỡ model `troly` khỏi bộ nhớ Ollama rồi đóng kết nối client. Ollama server vẫn tiếp tục chạy.

## Cấu trúc chính

- `app/main.py`: tạo FastAPI app, khởi tạo dịch vụ và đăng ký router
- `app/api/http/chat.py`: endpoint chat văn bản và audio
- `app/api/websocket/chat.py`: endpoint WebSocket chat
- `app/services/Ollama/`: kết nối Ollama và stream câu trả lời
- `app/services/TTS/`: tổng hợp giọng nói bằng Piper
- `models/`: model Piper tiếng Việt và file cấu hình
- `pyproject.toml`, `uv.lock`: dependency và phiên bản đã khóa
