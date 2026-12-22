from providers.pollinations_provider import PollinationsProvider
from providers.xai_provider import XAIProvider
from providers.whisper_provider import GroqWhisperProvider
from providers.json2video_provider import Json2VideoProvider
import os, time
from typing import List, Dict, Any
from groq import Groq
from google import genai
from google.genai import types
from .base import BaseProvider, PolyGenResponse

class GroqProvider(BaseProvider):
    name = "Groq"
    env_key = "GROQ_API_KEY"
    supported_tasks = {
        "Text": ["Chat", "QA", "Translation", "Code help"],
        "Audio": ["Speech to text"],
    }

    def list_models(self, task: str) -> List[str]:
        if task == "Speech to text":
            return ["whisper-large-v3-turbo", "whisper-large-v3"]
        if not self.is_configured():
            return ["openai/gpt-oss-120b"]
        try:
            client = Groq(api_key=os.getenv(self.env_key))
            skip = ("whisper", "orpheus", "prompt-guard", "safeguard", "allam")
            models = [m.id for m in client.models.list().data if not any(k in m.id.lower() for k in skip)]
            preferred = ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"]
            return [m for m in preferred if m in models] + sorted([m for m in models if m not in preferred]) or preferred
        except Exception:
            return ["openai/gpt-oss-120b", "llama-3.1-8b-instant"]

    def run(self, task: str, model: str, prompt: str, file_data: Any = None, **kwargs) -> PolyGenResponse:
        if not self.is_configured():
            return PolyGenResponse(provider=self.name, model=model, error="Not configured")
        t0 = time.time()
        try:
            client = Groq(api_key=os.getenv(self.env_key))
            if task == "Speech to text" and file_data:
                tr = client.audio.transcriptions.create(
                    file=(file_data.name, file_data.getvalue()),
                    model=model,
                )
                return PolyGenResponse(
                    text=tr.text, latency_ms=int((time.time() - t0) * 1000),
                    tokens_or_units=len(tr.text.split()), estimated_cost_usd=0.0,
                    provider=self.name, model=model
                )
            res = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
            )
            usage = res.usage.total_tokens if res.usage else 0
            return PolyGenResponse(
                text=res.choices[0].message.content,
                latency_ms=int((time.time() - t0) * 1000),
                tokens_or_units=usage,
                estimated_cost_usd=round(usage * 0.0000006, 6),
                provider=self.name, model=model
            )
        except Exception as e:
            return PolyGenResponse(provider=self.name, model=model, latency_ms=int((time.time() - t0) * 1000), error=str(e))

class GeminiProvider(BaseProvider):
    name = "Google Gemini"
    env_key = "GEMINI_API_KEY"
    supported_tasks = {
        "Text": ["Chat", "QA", "Translation", "Code help"],
        "Image": ["Image understanding"],
        "Video": ["Video summarising"],
    }

    def list_models(self, task: str) -> List[str]:
        return ["gemini-2.5-flash", "gemini-2.5-pro"]

    def run(self, task: str, model: str, prompt: str, file_data: Any = None, **kwargs) -> PolyGenResponse:
        if not self.is_configured():
            return PolyGenResponse(provider=self.name, model=model, error="Not configured")
        t0 = time.time()
        try:
            client = genai.Client(api_key=os.getenv(self.env_key))
            contents: Any = prompt
            if task in ("Image understanding", "Video summarising") and file_data is not None:
                contents = [types.Part.from_bytes(data=file_data.getvalue(), mime_type=file_data.type), prompt]
            res = client.models.generate_content(model=model, contents=contents)
            tokens = getattr(getattr(res, "usage_metadata", None), "total_token_count", 0) or 0
            return PolyGenResponse(
                text=res.text,
                latency_ms=int((time.time() - t0) * 1000),
                tokens_or_units=tokens,
                estimated_cost_usd=round(tokens * 0.0000003, 6),
                provider=self.name, model=model
            )
        except Exception as e:
            return PolyGenResponse(provider=self.name, model=model, latency_ms=int((time.time() - t0) * 1000), error=str(e))

class StubProvider(BaseProvider):
    def __init__(self, name: str, env_key: str, supported_tasks: Dict[str, List[str]]):
        self.name = name
        self.env_key = env_key
        self.supported_tasks = supported_tasks

def get_providers() -> Dict[str, BaseProvider]:
    providers: List[BaseProvider] = [
        GroqProvider(),
        GeminiProvider(),
        StubProvider("OpenAI", "OPENAI_API_KEY", {"Text": ["Chat", "QA", "Translation", "Code help"], "Audio": ["Speech to text", "Text to speech"], "Image": ["Image understanding", "Image generation"]}),
        StubProvider("Anthropic", "ANTHROPIC_API_KEY", {"Text": ["Chat", "QA", "Translation", "Code help"], "Image": ["Image understanding"]}),
        StubProvider("Mistral", "MISTRAL_API_KEY", {"Text": ["Chat", "QA", "Translation", "Code help"]}),
        StubProvider("Cohere", "COHERE_API_KEY", {"Text": ["Chat", "QA", "Translation", "Code help"]}),
        StubProvider("DeepSeek", "DEEPSEEK_API_KEY", {"Text": ["Chat", "QA", "Translation", "Code help"]}),
        StubProvider("OpenRouter", "OPENROUTER_API_KEY", {"Text": ["Chat", "QA", "Translation", "Code help"]}),
        StubProvider("Hugging Face", "HUGGINGFACE_API_KEY", {"Text": ["Chat", "QA"], "Image": ["Image generation"], "Video": ["Video generation"]}),
        StubProvider("ElevenLabs", "ELEVENLABS_API_KEY", {"Audio": ["Text to speech", "Speech to text"]}),
    ]
    return {
        p.name: p for p in providers + [LiteLLMProvider(), Json2VideoProvider()] if p.name != "Runway"}


class LiteLLMProvider(BaseProvider):
    name = "LiteLLM (Unified)"
    supported_tasks = {"Text": ["Chat", "QA", "Translation", "Code help"]}

    def is_configured(self) -> bool:
        try:
            import litellm  # noqa: F401
            return any(os.getenv(k, "").strip() for k in ("GROQ_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY", "ANTHROPIC_API_KEY"))
        except ImportError:
            return False

    def list_models(self, task: str):
        models = []
        if os.getenv("GROQ_API_KEY", "").strip():
            models += ["groq/openai/gpt-oss-120b", "groq/openai/gpt-oss-20b"]
        if os.getenv("OPENAI_API_KEY", "").strip():
            models += ["openai/gpt-4o-mini"]
        if os.getenv("GEMINI_API_KEY", "").strip():
            models += ["gemini/gemini-2.5-flash"]
        if os.getenv("ANTHROPIC_API_KEY", "").strip():
            models += ["anthropic/claude-sonnet-4-20250514"]
        return models or ["groq/openai/gpt-oss-120b"]

    def run(self, task: str, model: str, prompt: str, file_data=None):
        import time
        t0 = time.time()
        try:
            from litellm import completion, completion_cost
            resp = completion(model=model, messages=[{"role": "user", "content": prompt}])
            text = resp.choices[0].message.content or ""
            tokens = getattr(resp.usage, "total_tokens", 0) if resp.usage else 0
            try:
                cost = float(completion_cost(completion_response=resp))
            except Exception:
                cost = 0.0
            return PolyGenResponse(
                provider=self.name,
                model=model,
                text=text,
                latency_ms=int((time.time() - t0) * 1000),
                tokens_or_units=tokens,
                estimated_cost_usd=cost,
            )
        except Exception as e:
            return PolyGenResponse(provider=self.name, model=model, error=str(e))
