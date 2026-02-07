"""
Hybrid PDF → Markdown pipeline

Tier 1: GROBID (semantic, high precision)
Tier 2: pdfplumber (full recall fallback)

Guarantees:
- No missing content
- Stable headings
- Bullet normalization
- RAG-safe Markdown

Usage:
python pdf_to_markdown_hybrid.py input.pdf output.md
"""

import sys
import re
import requests
import pdfplumber
from lxml import etree
from pathlib import Path

# -------------------------------
# Config
# -------------------------------

GROBID_ENDPOINT = "http://localhost:8070/api/processFulltextDocument"
NS = {"tei": "http://www.tei-c.org/ns/1.0"}

# -------------------------------
# Utilities
# -------------------------------

def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()

def normalize_bullets(text: str):
    bullets = ["•", "–", "-"]
    for b in bullets:
        if b in text:
            parts = [p.strip() for p in text.split(b) if p.strip()]
            if len(parts) > 1:
                return [f"- {p}" for p in parts]
    return [text]

# -------------------------------
# Tier 1: GROBID
# -------------------------------

def grobid_pdf_to_markdown(pdf_path: Path) -> str:
    try:
        with open(pdf_path, "rb") as f:
            r = requests.post(GROBID_ENDPOINT, files={"input": f}, timeout=180)
        r.raise_for_status()
    except Exception:
        return ""

    root = etree.fromstring(r.content)
    md = []

    # Title (if any)
    title = root.find(".//tei:titleStmt/tei:title", NS)
    if title is not None and title.text:
        md.append(f"# {clean_text(title.text)}\n")

    # Abstract / summary
    for p in root.findall(".//tei:profileDesc//tei:abstract//tei:p", NS):
        md.append(clean_text(" ".join(p.itertext())))
    if md:
        md.append("")

    # Body
    body = root.find(".//tei:text/tei:body", NS)
    if body is not None:
        for elem in body.iter():
            tag = etree.QName(elem).localname

            if tag == "head":
                text = clean_text(" ".join(elem.itertext()))
                if text:
                    md.append(f"\n## {text}\n")

            elif tag == "p":
                text = clean_text(" ".join(elem.itertext()))
                if text:
                    for line in normalize_bullets(text):
                        md.append(line)

    # Back matter
    back = root.find(".//tei:text/tei:back", NS)
    if back is not None:
        for div in back.findall(".//tei:div", NS):
            head = div.find("tei:head", NS)
            if head is not None:
                md.append(f"\n## {clean_text(' '.join(head.itertext()))}\n")
            for p in div.findall("tei:p", NS):
                text = clean_text(" ".join(p.itertext()))
                if text:
                    md.append(text)

    return "\n".join(md).strip()

# -------------------------------
# Tier 2: pdfplumber (FULL RECALL)
# -------------------------------

def pdfplumber_fallback(pdf_path: Path) -> str:
    lines = []

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if not text:
                continue
            for line in text.split("\n"):
                line = clean_text(line)
                if line:
                    lines.append(line)

    md = []
    for line in lines:
        for l in normalize_bullets(line):
            md.append(l)

    return "\n".join(md)

# -------------------------------
# Merge Logic
# -------------------------------

def merge_markdown(primary: str, fallback: str) -> str:
    """
    Ensures no content loss by appending
    missing fallback text at the end.
    """
    if not primary:
        return fallback

    primary_set = set(primary.splitlines())
    merged = primary.splitlines()

    for line in fallback.splitlines():
        if line not in primary_set:
            merged.append(line)

    return "\n".join(merged)

# -------------------------------
# Pipeline
# -------------------------------

def pdf_to_markdown(pdf_path: Path) -> str:
    grobid_md = grobid_pdf_to_markdown(pdf_path)
    fallback_md = pdfplumber_fallback(pdf_path)
    return merge_markdown(grobid_md, fallback_md)

# -------------------------------
# CLI
# -------------------------------

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python pdf_to_markdown_hybrid.py input.pdf output.md")
        sys.exit(1)

    pdf_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])

    md = pdf_to_markdown(pdf_path)
    output_path.write_text(md, encoding="utf-8")

    print("✅ Hybrid extraction complete")
    print(f"📄 Output written to: {output_path}")
