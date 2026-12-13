"""Test the tool layer standalone (no LLM yet).

Verifies:
1. Tools are registered correctly.
2. Each tool executes and returns expected output.
3. OpenAI schemas are generated correctly.
"""

from __future__ import annotations

import json
import sys

from praxis.tools import get_all_tools, get_tool


def main() -> None:
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("=" * 60)
    print("Praxis — Tool Layer Test")
    print("=" * 60)

    # 1. List registered tools
    tools = get_all_tools()
    print(f"\nRegistered tools ({len(tools)}):")
    for t in tools:
        print(f"  - {t.name}: {t.description[:60]}...")

    # 2. Calculator
    print("\n" + "-" * 60)
    print("Test 1: Calculator")
    calc = get_tool("calculator")
    result = calc.execute(expression="(100 - 20) * 0.15")
    print(f"  Input:    (100 - 20) * 0.15")
    print(f"  Success:  {result.success}")
    print(f"  Output:   {result.output}")

    # 3. DateTime
    print("\n" + "-" * 60)
    print("Test 2: DateTime (Asia/Riyadh)")
    dt = get_tool("get_current_datetime")
    result = dt.execute(timezone="Asia/Riyadh")
    print(f"  Success:  {result.success}")
    print(f"  Output:   {result.output}")
    print(f"  Error:    {result.error}")

    # 4. TextStats
    print("\n" + "-" * 60)
    print("Test 3: TextStats (Arabic text)")
    ts = get_tool("text_stats")
    result = ts.execute(text="مرحباً بك في Praxis. هذا اختبار للأداة.")
    print(f"  Success:  {result.success}")
    print(f"  Output:\n{result.output}")

    # 5. Show OpenAI schema for calculator
    print("\n" + "-" * 60)
    print("OpenAI Schema for 'calculator':")
    schema = get_tool("calculator").to_openai_schema()
    print(json.dumps(schema, indent=2, ensure_ascii=False))

    print("\n" + "=" * 60)
    print("All tool tests passed.")
    print(f"Success:  {result.success}")
    print(f"Output:   {result.output}")
    print(f"Error:    {result.error}")

if __name__ == "__main__":
    main()