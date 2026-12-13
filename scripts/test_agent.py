"""Integration test: full agent loop with real LLM and real tools.

Run with:
    uv run python scripts/test_agent.py

This request requires THREE tool calls:
1. Calculator: 15% of 850
2. DateTime: current time in Asia/Riyadh
3. TextStats: word count in a sentence
"""

from __future__ import annotations

import sys

from praxis.agents import Agent


def main() -> None:
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("=" * 60)
    print("Praxis — Agent Loop Integration Test")
    print("=" * 60)

    agent = Agent(
        system_prompt=(
            "You are Praxis, an enterprise AI assistant. "
            "You help users with calculations, date/time queries, and text analysis. "
            "Always use the available tools when needed — never guess numerical "
            "or time values. Respond in the user's language. Be concise."
        ),
        verbose=True,
    )

    request = (
        "احسب 15% من 850، وأخبرني ما هو الوقت الآن بتوقيت الرياض، "
        "وكم عدد الكلمات في الجملة: 'الذكاء الاصطناعي يحول المستقبل'."
    )

    print(f"\nUser request:\n{request}\n")
    print("-" * 60)

    response = agent.run(request)

    print("-" * 60)
    print("\nFinal agent response:")
    print("=" * 60)
    print(response)
    print("=" * 60)

    # Show conversation summary
    print(f"\nConversation turns: {len(agent.conversation)}")
    print("Message roles in order:")
    for msg in agent.conversation:
        extra = ""
        if msg.tool_calls:
            extra = f" (tool_calls: {[tc.name for tc in msg.tool_calls]})"
        elif msg.tool_call_id:
            extra = " (tool result)"
        content_preview = (msg.content[:40] + "...") if msg.content and len(msg.content) > 40 else (msg.content or "(none)")
        print(f"  [{msg.role}] {content_preview}{extra}")


if __name__ == "__main__":
    main()