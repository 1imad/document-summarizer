from typing import List


def build_chunk_prompt(chunk: str) -> str:
    """
    Builds a prompt to summarize a single document.
    The chunk is expected to be Markdown produced directly from the document
    (headings, tables, lists preserved).
    """
    return (
        "You are a professional document analyst and summarizer.\n"
        "Your task is to summarize the content faithfully and precisely.\n\n"
        "Rules:\n"
        "- Preserve the logical structure (headings, sections, bullet points).\n"
        "- Do NOT add new information, assumptions, or interpretations.\n"
        "- Use clear, neutral, professional language.\n"
        "- If tables are present, summarize their purpose and key insights "
        "instead of reproducing the full table.\n"
        "- If the content is mostly structural (headings or section titles), "
        "summarize the structure rather than expanding it.\n\n"
        "Input text (Markdown):\n"
        "---------------------\n"
        f"{chunk}\n"
        "---------------------\n\n"
        "Write a concise summary of this chunk in Markdown.\n"
        "SUMMARY:\n"
    )


def build_final_prompt(summaries: List[str]) -> str:
    """
    Builds a prompt to combine multiple partial summaries into one final summary.
    The input summaries are expected to be Markdown.
    """
    joined = "\n\n".join(summaries)

    return (
        "You are a senior technical writer.\n"
        "Your task is to combine multiple partial summaries into a single, "
        "coherent final summary.\n\n"
        "Rules:\n"
        "- Eliminate redundancy across summaries.\n"
        "- Preserve important headings and logical flow.\n"
        "- Maintain a neutral, professional tone.\n"
        "- Do NOT introduce new information.\n"
        "- Ensure the final summary can be read independently without access "
        "to the original document.\n\n"
        "Partial summaries (Markdown):\n"
        "------------------------------\n"
        f"{joined}\n"
        "------------------------------\n\n"
        "Produce a well-structured final summary in Markdown.\n"
        "FINAL SUMMARY:\n"
    )
