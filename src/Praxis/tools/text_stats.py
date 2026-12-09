from __future__ import annotations
import re
from typing import Any
from praxis.tools.base import Tool, ToolResult

class TextStatsTool(Tool):
    name = "text_stats"
    description = (
        "Analyze text and return statistics: word count, character count, "
        "sentence count, and script detection (Arabic/Latin). "
        "Useful for document analysis."
    )
    def parameters_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "text": {
                    "type": "string",
                    "description": "The text to analyze.",
                }
            },
            "required": ["text"],
            "additionalProperties": False,
        }
    def execute(self, *, text: str) -> ToolResult:
        try:
            words=len(text.split())
            chars = len(re.sub(r"\s", "", text))
            sentences = len(re.findall(r"[.!?؟]+", text))
            sentences = max(sentences, 1) if text.strip() else 0
            arabic_chars=len(re.findall(r"[\u0600-\u06FF]", text))
            latin_chars = len(re.findall(r"[a-zA-Z]", text))
            if arabic_chars > latin_chars:
                script = "arabic"
            elif latin_chars > 0:
                script = "latin"
            else:
                script = "unknown"
            output=(
                    f"Words: {words}\n"
                    f"Characters (no spaces): {chars}\n"
                    f"Sentences: {sentences}\n"
                    f"Script: {script}"
            )
            return ToolResult(
                success=True,
                output=output,
                raw_data={
                        "words": words,
                        "characters": chars,
                        "sentences": sentences,
                        "script": script,
                }
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"{type(e).__name__}: {e}",
            )
