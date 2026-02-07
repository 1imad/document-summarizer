from fastapi import FastAPI, UploadFile, File, Form

from utils.summarizer.config import load_config
from utils.summarizer.service import summarize_upload
from utils.summarizer.text import cleanup_upload


config = load_config()

app = FastAPI(
    title="Document Summarization API",
    version="1.0.0",
)


@app.post("/summarize")
def summarize_document(
    file: UploadFile = File(...),
    chunk_size: int = Form(1500),
    overlap: int = Form(150),
):
    try:
        final_summary = summarize_upload(file, chunk_size, overlap, config)
    finally:
        cleanup_upload(file)

    return {
        "filename": file.filename,
        "model": config.model,
        "summary": final_summary,
    }
