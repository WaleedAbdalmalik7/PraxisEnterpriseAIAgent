"""Test: send a real message to the LLM and print the response.

Run with:
    uv run python scripts/test_llm.py
"""

from __future__ import annotations

import sys

from praxis.core.config import get_settings
from praxis.llm import Message, get_llm_provider


def main() -> None:
    # Windows console may default to cp1252 — force UTF-8 for Arabic output.
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    # 1. Load settings (mask the API key in output)
    settings = get_settings()
    print("=" * 60)
    print("Praxis Enterprise AI Agent — LLM Connection Test")
    print("=" * 60)
    print(f"Provider:    {settings.llm_provider}")
    print(f"Base URL:    {settings.llm_base_url}")
    print(f"Model:       {settings.llm_model}")
    print(f"Temperature: {settings.llm_temperature}")
    print(f"API Key:     {settings.llm_api_key.get_secret_value()[:6]}...")
    print("=" * 60)

    # 2. Build a simple conversation
    messages = [
        Message(
            role="system",
            content=(
                "You are Praxis, an enterprise AI assistant. "
                "Respond concisely in the user's language."
            ),
        ),
        Message(
            role="user",
            content=(
                "اختبار سريع: اكتب جملة واحدة تشرح فيها الفرق بين "
                "AI Chatbot و AI Agent."
            ),
        ),
    ]

    # 3. Send the request
    print("\nSending request...")
    provider = get_llm_provider()
    try:
        response = provider.chat(messages)
    except Exception as e:
        print(f"\n[ERROR] LLM call failed: {type(e).__name__}: {e}")
        sys.exit(1)

    # 4. Print the response
    print("\n" + "=" * 60)
    print("LLM Response:")
    print("=" * 60)
    print(response.content)
    print("=" * 60)
    print(f"\nModel used: {response.model}")
    print(
        f"Tokens:    prompt={response.usage.get('prompt_tokens')}, "
        f"completion={response.usage.get('completion_tokens')}, "
        f"total={response.usage.get('total_tokens')}"
    )


if __name__ == "__main__":
    main()