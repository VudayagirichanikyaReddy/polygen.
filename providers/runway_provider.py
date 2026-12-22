import os
import time
from runwayml import RunwayML
from providers.base import BaseProvider, PolyGenResponse


class RunwayProvider(BaseProvider):
    name = "Runway ML"

    def is_configured(self) -> bool:
        return bool(os.getenv("RUNWAYML_API_SECRET"))

    def generate_video(self, prompt: str, image_url: str, model: str = "gen4_turbo") -> PolyGenResponse:
        start = time.perf_counter()
        client = RunwayML()

        task = client.image_to_video.create(
            model=model,
            prompt_image=image_url,
            prompt_text=prompt,
            ratio="1280:720",
            duration=5,
        )

        while True:
            status = client.tasks.retrieve(task.id)
            if status.status == "SUCCEEDED":
                latency_ms = int((time.perf_counter() - start) * 1000)
                return PolyGenResponse(
                    provider=self.name,
                    model=model,
                    text=status.output[0],
                    latency_ms=latency_ms,
                )
            if status.status == "FAILED":
                raise RuntimeError(f"Runway task failed: {status.failure}")
            time.sleep(3)
