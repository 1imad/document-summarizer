"""
Robust resume PDF → Markdown converter (RAG-ready)

Fixes:
- Inline section titles
- Over-merged paragraphs
- Missing headings
- Resume-specific structure issues

Dependency:
pip install pdfplumber
"""

import pdfplumber
import re
import sys
from typing import List

# -------------------------------------------------
# Config
# -------------------------------------------------

SECTION_TITLES = [
    "Work History",
    "Experience",
    "Skills",
    "Technical Skills",
    "Education",
    "Languages",
    "Interests",
    "Tools & Practices",
    "Contact",
    "Core Strength"
]

SECTION_REGEX = re.compile(
    r"(" + "|".join(re.escape(s) for s in SECTION_TITLES) + r")",
    flags=re.IGNORECASE
)

# -------------------------------------------------
# Normalization
# -------------------------------------------------

def normalize_text(text: str) -> str:
    text = text.replace("●", "- ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()

# -------------------------------------------------
# WORD → LINE
# -------------------------------------------------

def group_words_into_lines(words, y_tolerance=3):
    lines = []
    current = []
    current_top = None

    words = sorted(words, key=lambda w: (w.get("top", 0), w.get("x0", 0)))

    for w in words:
        text = w.get("text", "").strip()
        if not text:
            continue

        top = w.get("top", 0)
        if current_top is None or abs(top - current_top) <= y_tolerance:
            current.append(text)
            current_top = top
        else:
            lines.append(" ".join(current))
            current = [text]
            current_top = top

    if current:
        lines.append(" ".join(current))

    return lines

# -------------------------------------------------
# LINE → PARAGRAPH (semantic)
# -------------------------------------------------

def split_inline_sections(text: str) -> List[str]:
    """
    Splits paragraphs when section titles appear inline.
    """
    parts = SECTION_REGEX.split(text)
    results = []

    i = 0
    while i < len(parts):
        part = parts[i].strip()
        if not part:
            i += 1
            continue

        if part.lower() in [s.lower() for s in SECTION_TITLES]:
            results.append(part)
            i += 1
        else:
            results.append(part)
            i += 1

    return results

def lines_to_paragraphs(lines: List[str]) -> List[str]:
    paras = []
    buffer = []

    for line in lines:
        if line.startswith("- "):
            if buffer:
                paras.append(" ".join(buffer))
                buffer = []
            paras.append(line)
            continue

        buffer.append(line)

    if buffer:
        paras.append(" ".join(buffer))

    final_paras = []
    for p in paras:
        final_paras.extend(split_inline_sections(p))

    return [p.strip() for p in final_paras if p.strip()]

# -------------------------------------------------
# PDF extraction
# -------------------------------------------------

def extract_paragraphs(pdf_path: str) -> List[str]:
    lines = []

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            words = page.extract_words(use_text_flow=True)
            page_lines = group_words_into_lines(words)
            page_lines = [normalize_text(l) for l in page_lines if l.strip()]
            lines.extend(page_lines)

    return lines_to_paragraphs(lines)

# -------------------------------------------------
# Markdown construction
# -------------------------------------------------

def is_name(text: str) -> bool:
    return len(text.split()) <= 4 and text.istitle()

def is_section_heading(text: str) -> bool:
    return text.lower() in [s.lower() for s in SECTION_TITLES]

def is_date_range(text: str) -> bool:
    return bool(re.match(r"\d{4}-\d{2}", text))

def build_markdown(paragraphs: List[str]) -> str:
    md = []
    seen_name = False

    for p in paragraphs:
        # Name
        if not seen_name and is_name(p):
            md.append(f"# {p}\n")
            seen_name = True
            continue

        # Section headings
        if is_section_heading(p):
            md.append(f"\n## {p}\n")
            continue

        # Date ranges
        if is_date_range(p):
            md.append(f"\n### {p}")
            continue

        # Bullets
        if p.startswith("- "):
            md.append(p)
            continue

        md.append(p)

    return "\n".join(md)

# -------------------------------------------------
# Pipeline
# -------------------------------------------------

def pdf_to_markdown(pdf_path: str):
    paragraphs = extract_paragraphs(pdf_path)
    markdown = build_markdown(paragraphs)
    return markdown

# -------------------------------------------------
# CLI
# -------------------------------------------------

if __name__ == "__main__":
    pdf_path = sys.argv[1] if len(sys.argv) > 1 else "test.pdf"
    output_path = sys.argv[2] if len(sys.argv) > 2 else "output.md"

    markdown = pdf_to_markdown(pdf_path)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(markdown)

    print(f"✅ PDF processed: {pdf_path}")
    print(f"📄 Markdown written to: {output_path}")
