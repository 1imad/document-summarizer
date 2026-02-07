import requests
from fastapi import HTTPException

from utils.summarizer.config import OllamaConfig


def generate(prompt: str, config: OllamaConfig) -> str:
    payload = {
        "model": config.model,
        "prompt": prompt,
        "stream": False,
    }

    response = requests.post(config.url, json=payload, timeout=300)
    if response.status_code != 200:
        raise HTTPException(
            status_code=500,
            detail="Failed to generate summary from Ollama",
        )

    return response.json()["response"].strip()
