from fastapi import HTTPException, UploadFile

from utils.summarizer.chunking import chunk_text
from utils.summarizer.config import OllamaConfig
from utils.summarizer.ollama import generate
from utils.summarizer.prompts import build_chunk_prompt, build_final_prompt
from utils.summarizer.text import extract_text


def summarize_upload(
    file: UploadFile,
    chunk_size: int,
    overlap: int,
    config: OllamaConfig,
) -> str:
    text = extract_text(file)

    if not text.strip():
        raise HTTPException(status_code=400, detail="Document contains no text")
    try:
        chunks = chunk_text(text, chunk_size, overlap)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    chunk_summaries = []
    for chunk in chunks:
        summary = generate(build_chunk_prompt(chunk), config)
        chunk_summaries.append(summary)

    final_prompt = build_final_prompt(chunk_summaries)
    return generate(final_prompt, config)
