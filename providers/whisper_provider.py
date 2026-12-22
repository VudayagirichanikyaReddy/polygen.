import os
import time
from groq import Groq
from providers.base import BaseProvider, PolyGenResponse


class GroqWhisperProvider(BaseProvider):
    name = "Groq Whisper"
    capabilities = {"Audio": ["Speech to text"]}
    supported_modalities = ["Audio"]
    supported_tasks = {"Audio": ["Speech to text"]}

    def is_configured(self) -> bool:
        return bool(os.getenv("GROQ_API_KEY"))

    def list_models(self, modality: str = "Audio", task: str = "Speech to text") -> list[str]:
        return ["whisper-large-v3-turbo", "whisper-large-v3"]

    def run(self, *args, **kwargs) -> PolyGenResponse:
        start = time.perf_counter()
        model = kwargs.get("model") or "whisper-large-v3-turbo"
        if model not in self.list_models():
            model = "whisper-large-v3-turbo"

        audio_file = kwargs.get("file") or kwargs.get("audio_file")
        if audio_file is None:
            for a in args:
                if hasattr(a, "read") or hasattr(a, "getvalue"):
                    audio_file = a
                    break

        if audio_file is None:
            return PolyGenResponse(
                provider=self.name,
                model=model,
                error="Please upload an audio file (.mp3, .wav, .m4a) under 25 MB.",
            )

        try:
            client = Groq(api_key=os.getenv("GROQ_API_KEY"))
            fname = getattr(audio_file, "name", "audio.mp3")
            fbytes = audio_file.getvalue() if hasattr(audio_file, "getvalue") else audio_file.read()

            resp = client.audio.transcriptions.create(
                file=(fname, fbytes),
                model=model,
                response_format="json",
            )
            latency_ms = int((time.perf_counter() - start) * 1000)
            return PolyGenResponse(
                provider=self.name,
                model=model,
                text=resp.text,
                latency_ms=latency_ms,
                tokens_or_units=len(resp.text.split()),
                estimated_cost_usd=0.0,
            )
        except Exception as e:
            return PolyGenResponse(provider=self.name, model=model, error=str(e))
