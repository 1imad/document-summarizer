import os
import re
from contextlib import suppress

from fastapi import HTTPException, UploadFile
from pypdf import PdfReader


def extract_text(file: UploadFile) -> str:
    """Return textual content from supported upload types."""
    file.file.seek(0)

    if file.content_type == "text/plain":
        return _normalize_whitespace(file.file.read().decode("utf-8"))

    if file.content_type == "application/pdf":
        reader = PdfReader(file.file)
        text = []
        for page in reader.pages:
            text.append(page.extract_text() or "")
        return _normalize_whitespace("".join(text))

    raise HTTPException(
        status_code=400,
        detail="Unsupported file type. Only TXT and PDF are supported.",
    )


def cleanup_upload(file: UploadFile) -> None:
    """Close and remove any temporary file created for the upload."""
    path = getattr(file.file, "name", None)

    with suppress(Exception):
        file.file.close()

    if path and os.path.exists(path):
        with suppress(Exception):
            os.remove(path)


def _normalize_whitespace(content: str) -> str:
    """Collapse noisy whitespace while preserving paragraph breaks."""
    if not content:
        return ""

    normalized = content.replace("\r\n", "\n").replace("\r", "\n")
    normalized = re.sub(r"[\t\f\v]+", " ", normalized)
    normalized = re.sub(r"\n{2,}", "<<PARA>>", normalized)
    normalized = normalized.replace("\n", " ")
    normalized = re.sub(r" {2,}", " ", normalized)
    normalized = normalized.replace("<<PARA>>", "\n\n")
    return normalized.strip()
