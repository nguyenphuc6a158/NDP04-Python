from pathlib import Path
from piper import PiperVoice

class TTSService:
    def __init__(self, model_path: str):
        BASE_DIR = Path(__file__).resolve().parents[3]

        model_path = BASE_DIR / model_path

        if not model_path.exists():
            raise FileNotFoundError(
                f"Không tìm thấy Piper model: {model_path}"
            )

        config_path = Path(str(model_path) + ".json")

        if not config_path.exists():
            raise FileNotFoundError(
                f"Không tìm thấy Piper config: {config_path}"
            )

        self.voice = PiperVoice.load(str(model_path))

    def synthesize(self, text: str) -> bytes:
        audio = b""

        for chunk in self.voice.synthesize(text):
            audio += chunk.audio_int16_bytes

        return audio