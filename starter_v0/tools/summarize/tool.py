from __future__ import annotations

from typing import Any

from tools._shared import err


def summarize(text: str = "", style: str = "brief") -> dict[str, Any]:
    try:
        if not text.strip():
            raise ValueError("text is required and cannot be empty")

        if style == "brief":
            summary = text[:300]
        elif style == "bullets":
            summary = "- " + text[:300]
        else:
            summary = text

        return {"tool": "summarize", "style": style, "summary": summary}
    except Exception as exc:
        return err("summarize", exc)
