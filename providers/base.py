from dataclasses import dataclass
from typing import List, Optional, Dict, Any
import os

@dataclass
class PolyGenResponse:
    text: Optional[str] = None
    media_bytes: Optional[bytes] = None
    latency_ms: int = 0
    tokens_or_units: int = 0
    estimated_cost_usd: float = 0.0
    provider: str = ""
    model: str = ""
    fallback_used: bool = False
    error: Optional[str] = None

class BaseProvider:
    name: str = ""
    env_key: str = ""
    supported_tasks: Dict[str, List[str]] = {}

    def is_configured(self) -> bool:
        return bool(os.getenv(self.env_key, "").strip())

    def list_models(self, task: str) -> List[str]:
        return []

    def run(self, task: str, model: str, prompt: str, file_data: Any = None, **kwargs) -> PolyGenResponse:
        return PolyGenResponse(provider=self.name, model=model, error="Not configured")
