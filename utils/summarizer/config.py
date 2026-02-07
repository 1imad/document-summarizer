from dataclasses import dataclass
import os

from dotenv import load_dotenv


@dataclass(frozen=True)
class OllamaConfig:
    url: str
    model: str


def load_config() -> OllamaConfig:
    """Load Ollama connection details from the environment."""
    load_dotenv()

    url = os.getenv("OLLAMA_URL")
    model = os.getenv("MODEL_NAME")

    if not url or not model:
        raise RuntimeError(
            "Missing environment variables. Please set OLLAMA_URL and MODEL_NAME."
        )

    return OllamaConfig(url=url, model=model)
