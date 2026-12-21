"""Test the SQL Agent end-to-end.

Prerequisites:
1. Run scripts/seed_sample_data.py first.
2. Then run this test.

The test asks a complex question requiring:
- Schema understanding (products + sales relationship).
- SQL with self-join (compare two months).
- Percentage calculation.
- Arabic response with specific product names.
"""

from __future__ import annotations

import sys

from praxis.agents import SQLAgent


def main() -> None:
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("=" * 60)
    print("Praxis — SQL Agent Test")
    print("=" * 60)

    agent = SQLAgent(verbose=True)

    question = (
        "قارن مبيعات شهر أكتوبر ونوفمبر 2025، "
        "وحدّد المنتجات التي انخفضت مبيعاتها بأكثر من 20%. "
        "اذكر اسم المنتج ونسبة الانخفاض بدقة."
    )

    print(f"\nQuestion:\n{question}\n")
    print("-" * 60)

    response = agent.run(question)

    print("-" * 60)
    print("\nSQL Agent response:")
    print("=" * 60)
    print(response)
    print("=" * 60)

    print("\nExpected answer (for verification):")
    print("  - Wireless Mouse: 200 -> 150 = -25%")
    print("  - Standing Desk:  30 -> 20 = -33%")


if __name__ == "__main__":
    main()