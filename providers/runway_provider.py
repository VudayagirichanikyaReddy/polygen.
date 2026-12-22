import os
import time
from runwayml import RunwayML, TaskFailedError
from providers.base import BaseProvider, PolyGenResponse


class RunwayProvider(BaseProvider):
    name = "Runway ML"
    capabilities = {"Video": ["Video generation"]}
    supported_modalities = ["Video"]
    supported_tasks = {"Video": ["Video generation"]}

    def is_configured(self) -> bool:
        return bool(os.getenv("RUNWAYML_API_SECRET"))

    def list_models(self, modality: str = "Video", task: str = "Video generation") -> list[str]:
        return ["seedance2_5"]

    def run(
        self,
        prompt: str,
        model: str = "seedance2_5",
        duration: int = 5,
        ratio: str = "1280:720",
        **kwargs,
    ) -> PolyGenResponse:
        start = time.perf_counter()
        client = RunwayML()
        try:
            task = client.text_to_video.create(
                model=model,
                prompt_text=prompt,
                ratio=ratio,
                duration=duration,
            ).wait_for_task_output()

            latency_ms = int((time.perf_counter() - start) * 1000)
            return PolyGenResponse(
                provider=self.name,
                model=model,
                text=task.output[0],
                latency_ms=latency_ms,
                tokens_or_units=duration,
                estimated_cost_usd=0.0,
            )
        except TaskFailedError as e:
            return PolyGenResponse(
                provider=self.name,
                model=model,
                error=f"Runway task failed: {e.task_details}",
            )
        except Exception as e:
            return PolyGenResponse(
                provider=self.name,
                model=model,
                error=str(e),
            )
