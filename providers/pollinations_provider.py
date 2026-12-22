import time
import urllib.parse
from providers.base import BaseProvider, PolyGenResponse


class PollinationsProvider(BaseProvider):
    name = "Pollinations (Free)"
    capabilities = {"Image": ["Image generation"]}
    supported_modalities = ["Image"]
    supported_tasks = {"Image": ["Image generation"]}

    def is_configured(self) -> bool:
        return True

    def list_models(self, modality: str = "Image", task: str = "Image generation") -> list[str]:
        return ["flux"]

    def run(self, *args, **kwargs) -> PolyGenResponse:
        start = time.perf_counter()
        prompt = kwargs.get("prompt", "")
        if not prompt:
            for a in args:
                if isinstance(a, str) and a.strip() and a.strip() not in ("Image", "Image generation", "flux"):
                    prompt = a.strip()
                    break
        if not prompt:
            return PolyGenResponse(provider=self.name, model="flux", error="Please enter an image prompt.")

        encoded = urllib.parse.quote(prompt)
        url = f"https://image.pollinations.ai/prompt/{encoded}?model=flux&width=1024&height=1024&nologo=true"
        latency_ms = int((time.perf_counter() - start) * 1000)
        return PolyGenResponse(
            provider=self.name,
            model="flux",
            text=url,
            latency_ms=latency_ms,
            tokens_or_units=1,
            estimated_cost_usd=0.0,
        )
