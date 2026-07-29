from typing import Any

def summarize(text: str, style: str = "brief") -> dict[str, Any]:
    if not text.strip():
        return {
            "tool": "summarize",
            "error": "empty text"
        }

    if style == "brief":
        summary = text[:300]
    elif style == "bullets":
        summary = "- " + text[:300]
    else:
        summary = text

    return {
        "tool": "summarize",
        "summary": summary
    }