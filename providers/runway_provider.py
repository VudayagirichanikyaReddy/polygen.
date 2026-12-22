import os
import time
from runwayml import RunwayML, TaskFailedError
from providers.base import BaseProvider, PolyGenResponse


VALID_RATIOS = {
    "1280:720", "720:1280", "1920:1080", "1080:1920",
    "960:960", "854:480", "480:854", "640:640",
}


class RunwayProvider(BaseProvider):
    name = "Runway ML"
    capabilities = {"Video": ["Video generation"]}
    supported_modalities = ["Video"]
    supported_tasks = {"Video": ["Video generation"]}

    def is_configured(self) -> bool:
        return bool(os.getenv("RUNWAYML_API_SECRET"))

    def list_models(self, modality: str = "Video", task: str = "Video generation") -> list[str]:
        return ["seedance2_5"]

    def run(self, prompt: str, model: str = "seedance2_5", *args, **kwargs) -> PolyGenResponse:
        start = time.perf_counter()
        client = RunwayML()

        # Safely coerce duration to int (default 5s)
        raw_dur = kwargs.get("duration", 5)
        try:
            duration = int(raw_dur)
        except (TypeError, ValueError):
            duration = 5

        # Safely enforce a valid Runway ratio
        raw_ratio = kwargs.get("ratio", "1280:720")
        ratio = raw_ratio if raw_ratio in VALID_RATIOS else "1280:720"

        try:
            task = client.text_to_video.create(
                model=model if model and model != "N/A" else "seedance2_5",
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
