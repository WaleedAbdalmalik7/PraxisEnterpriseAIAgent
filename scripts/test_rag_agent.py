"""Test the RAG Agent end-to-end.

Tests:
1. Arabic question about leave policy (from TXT).
2. English question about remote work (from TXT).
3. Arabic question about benefits (from DOCX).
4. A question with NO answer in documents (honest "not found" response).

Prerequisites:
- Run scripts/seed_rag_documents.py (already done in 7a).
- Run scripts/test_rag_ingest.py (already done in 7a).
"""

from __future__ import annotations

import sys

from praxis.agents import RAGAgent


def main() -> None:
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("=" * 60)
    print("Praxis — RAG Agent Test")
    print("=" * 60)

    agent = RAGAgent(verbose=True)

    # --- Test 1: Arabic policy question ---
    print("\n" + "=" * 60)
    print("TEST 1: Arabic question (leave policy)")
    print("=" * 60)

    q1 = "كم يوم إجازة سنوية يستحق الموظف؟ وما هي شروط طلبها؟"
    print(f"\nQ: {q1}\n")
    r1 = agent.run(q1)
    print(f"\nAnswer:\n{r1}")

    # --- Test 2: English question ---
    print("\n" + "=" * 60)
    print("TEST 2: English question (remote work)")
    print("=" * 60)

    agent.reset()  # Fresh conversation for clarity

    q2 = "What are the core working hours and how many remote days are allowed?"
    print(f"\nQ: {q2}\n")
    r2 = agent.run(q2)
    print(f"\nAnswer:\n{r2}")

    # --- Test 3: Arabic question from DOCX ---
    print("\n" + "=" * 60)
    print("TEST 3: Arabic question (benefits from DOCX)")
    print("=" * 60)

    agent.reset()

    q3 = "ما الحد السنوي للتأمين الصحي؟ وما ميزانية التدريب السنوية؟"
    print(f"\nQ: {q3}\n")
    r3 = agent.run(q3)
    print(f"\nAnswer:\n{r3}")

    # --- Test 4: Question with no answer (honesty test) ---
    print("\n" + "=" * 60)
    print("TEST 4: Question with NO answer in documents")
    print("=" * 60)

    agent.reset()

    q4 = "ما هي سياسة السفر والمعيشة في الشركة للبعثات الخارجية؟"
    print(f"\nQ: {q4}\n")
    r4 = agent.run(q4)
    print(f"\nAnswer:\n{r4}")

    # --- Summary ---
    print("\n" + "=" * 60)
    print("VERIFICATION SUMMARY")
    print("=" * 60)

    checks = [
        ("Test 1 (Arabic leave policy)", "21" in r1 and "إجاز" in r1),
        ("Test 2 (English remote work)", "10:00" in r2 or "10 AM" in r2 or "10AM" in r2),
        ("Test 3 (Benefits from DOCX)", "250,000" in r3 or "250000" in r3),
        ("Test 4 (Honest 'not found')", any(phrase in r4 for phrase in [
            "لا توجد", "لا يوجد", "not found", "no information",
            "لا تتوفر", "غير متوفر", "لم أجد"
        ])),
    ]

    all_passed = True
    for name, passed in checks:
        status = "PASS" if passed else "CHECK"
        print(f"  [{status}] {name}")
        if not passed:
            all_passed = False

    print(f"\n{'=' * 60}")
    if all_passed:
        print("[ALL PASS] RAG Agent working correctly!")
    else:
        print("[REVIEW] Some tests need manual verification.")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()