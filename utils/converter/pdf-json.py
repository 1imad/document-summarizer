import fitz  # PyMuPDF
import json
import sys
import re


# ---------- TEXT CLEANING ----------
def clean_text(text: str) -> str:
    text = text.replace("\u200b", "")  # zero-width space
    text = re.sub(r"\s+", " ", text)
    return text.strip()


# ---------- HEADING HEURISTIC ----------
def is_heading(spans, text: str) -> bool:
    if not text:
        return False

    # Never treat bullets as headings
    if text.startswith(("●", "-", "•")):
        return False

    avg_size = sum(span["size"] for span in spans) / len(spans)
    is_bold = any("Bold" in span["font"] for span in spans)

    # Resume-friendly heuristics
    is_short = len(text) <= 60
    looks_like_title = text.isupper() or text.istitle()

    return (avg_size >= 16 or is_bold) and is_short and looks_like_title


# ---------- MAIN PARSER ----------
def pdf_to_json(pdf_path):
    doc = fitz.open(pdf_path)

    result = {
        "metadata": doc.metadata,
        "pages": []
    }

    for page_num, page in enumerate(doc):
        blocks = page.get_text("dict")["blocks"]

        page_data = {
            "page_number": page_num + 1,
            "sections": [],
            "images": [],
            "tables": []
        }

        current_paragraph = []

        for block in blocks:
            # ---------- TEXT ----------
            if block["type"] == 0:
                for line in block["lines"]:
                    spans = line["spans"]
                    text = clean_text("".join(span["text"] for span in spans))

                    if not text:
                        continue

                    if is_heading(spans, text):
                        # Flush paragraph buffer
                        if current_paragraph:
                            page_data["sections"].append({
                                "type": "paragraph",
                                "text": " ".join(current_paragraph)
                            })
                            current_paragraph = []

                        page_data["sections"].append({
                            "type": "heading",
                            "text": text
                        })
                    else:
                        current_paragraph.append(text)

            # ---------- IMAGES ----------
            elif block["type"] == 1:
                page_data["images"].append({
                    "bbox": block["bbox"],
                    "image_data": None  # extract separately if needed
                })

        # Flush remaining paragraph at page end
        if current_paragraph:
            page_data["sections"].append({
                "type": "paragraph",
                "text": " ".join(current_paragraph)
            })

        result["pages"].append(page_data)

    return result


# ---------- CLI ----------
if __name__ == "__main__":
    pdf_path = sys.argv[1] if len(sys.argv) > 1 else "test2.pdf"
    output_path = sys.argv[2] if len(sys.argv) > 2 else "output.json"

    json_output = pdf_to_json(pdf_path)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(json_output, f, indent=2, ensure_ascii=False)

    print(f"Done ✅ JSON written to {output_path}")
