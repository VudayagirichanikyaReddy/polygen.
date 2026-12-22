import os
import time
import requests
from providers.base import BaseProvider, PolyGenResponse

API_BASE = "https://api.json2video.com/v2/movies"


class Json2VideoProvider(BaseProvider):
    name = "JSON2Video"
    capabilities = {"Video": ["Video generation"]}
    supported_modalities = ["Video"]
    supported_tasks = {"Video": ["Video generation"]}

    def is_configured(self) -> bool:
        return bool(os.getenv("JSON2VIDEO_API_KEY"))

    def list_models(self, modality: str = "Video", task: str = "Video generation") -> list[str]:
        return ["movie-v2 (text+voice)"]

    def run(self, prompt: str, model: str = "movie-v2 (text+voice)", *args, **kwargs) -> PolyGenResponse:
        start = time.perf_counter()
        api_key = os.getenv("JSON2VIDEO_API_KEY")
        if not api_key:
            return PolyGenResponse(
                provider=self.name,
                model=model,
                error="Missing JSON2VIDEO_API_KEY. Add it to .env or Streamlit Cloud Secrets.",
            )

        headers = {
            "x-api-key": api_key,
            "Content-Type": "application/json",
        }
        payload = {
            "resolution": "full-hd",
            "scenes": [
                {
                    "duration": 5,
                    "elements": [
                        {
                            "type": "text",
                            "text": prompt,
                            "style": "001",
                        }
                    ],
                }
            ],
        }

        try:
            create_res = requests.post(API_BASE, headers=headers, json=payload, timeout=30)
            create_res.raise_for_status()
            project_id = create_res.json().get("project")
            if not project_id:
                return PolyGenResponse(
                    provider=self.name,
                    model=model,
                    error=f"Unexpected response from JSON2Video: {create_res.text}",
                )

            # Poll GET /v2/movies?project=<id> until finished
            for _ in range(40):
                poll_res = requests.get(
                    API_BASE,
                    headers={"x-api-key": api_key},
                    params={"project": project_id},
                    timeout=30,
                )
                poll_res.raise_for_status()
                movie = poll_res.json().get("movie", {})
                status = movie.get("status")

                if status == "done":
                    latency_ms = int((time.perf_counter() - start) * 1000)
                    return PolyGenResponse(
                        provider=self.name,
                        model=model,
                        text=movie.get("url", ""),
                        latency_ms=latency_ms,
                        tokens_or_units=5,
                        estimated_cost_usd=0.0,
                    )
                if status == "error":
                    return PolyGenResponse(
                        provider=self.name,
                        model=model,
                        error=movie.get("message", "JSON2Video render failed."),
                    )
                time.sleep(3)

            return PolyGenResponse(
                provider=self.name,
                model=model,
                error="JSON2Video render timed out after 120 seconds.",
            )
        except Exception as e:
            return PolyGenResponse(
                provider=self.name,
                model=model,
                error=str(e),
            )
