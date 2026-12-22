"""Atlas 2 — الملفات المتبقية التي لم نرَ نصوصها بعد (يكمّل atlas.py).

Tier A  (حرج لمرحلة 10 — تعدد الوكلاء):
    llm/openai_compatible.py  تنفيذ chat_with_tools وبناء ToolCall
    llm/__init__.py           get_llm_provider
    tools/rag_search.py       الأداة الموحدة — النص الحالي على القرص
    tools/sql_query.py        أداة وكيل تحليل البيانات + حارس SELECT
    db/schema.py              get_schema_description (أساس برومبت SQLAgent)
    agents/__init__.py        ما يُصدَّر من حزمة الوكلاء

Tier B  (ذاكرة + ربط قاعدة البيانات + دعم RAG):
    memory/file_store.py, memory/postgres_store.py, memory/__init__.py
    db/engine.py, db/__init__.py
    rag/chunker.py (كان في خطة الأطلس الأول ولم يصل في الناتج!)
    rag/embeddings.py, rag/document_loader.py

Tier C  (صغيرة — عقدُها محدد كاملاً من Tool/ToolResult):
    tools/calculator.py, tools/datetime_tool.py, tools/text_stats.py
    src/praxis/__init__.py, src/praxis/core/__init__.py

التشغيل:
    python scripts/atlas2.py                  # Tier A + Tier B (الافتراضي)
    python scripts/atlas2.py --tier a        # Tier A فقط
    python scripts/atlas2.py --tier b        # Tier B فقط
    python scripts/atlas2.py --tier c        # Tier C فقط
    python scripts/atlas2.py --tier all      # الكل
    python scripts/atlas2.py --list          # قائمة بأعداد الأسطر دون محتوى
    python scripts/atlas2.py --only chunker  # أي ملف .py يحتوي "chunker" في مساره

أمان:
    - لا يقرأ .env أبداً (أسرار). يمسح src/ وscripts/ فقط، ويستثني نفسه.
    - إن لم يكن آخر سطر في الناتج هو [ATLAS 2 COMPLETE] فالناتج قُصّ —
      شغّل --tier a ثم --tier b منفصلين وأرسلهما رسالتين.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

TIER_A = [
    "src/praxis/llm/openai_compatible.py",
    "src/praxis/llm/__init__.py",
    "src/praxis/tools/rag_search.py",
    "src/praxis/tools/sql_query.py",
    "src/praxis/db/schema.py",
    "src/praxis/agents/__init__.py",
]

TIER_B = [
    "src/praxis/memory/file_store.py",
    "src/praxis/memory/postgres_store.py",
    "src/praxis/memory/__init__.py",
    "src/praxis/db/engine.py",
    "src/praxis/db/__init__.py",
    "src/praxis/rag/chunker.py",
    "src/praxis/rag/embeddings.py",
    "src/praxis/rag/document_loader.py",
]

TIER_C = [
    "src/praxis/tools/calculator.py",
    "src/praxis/tools/datetime_tool.py",
    "src/praxis/tools/text_stats.py",
    "src/praxis/__init__.py",
    "src/praxis/core/__init__.py",
]

BANNER = "=" * 60
SELF = Path(__file__).resolve()


def find_project_root() -> Path:
    """اصعد من موقع السكربت حتى pyproject.toml — لا افتراضات عن مسار المشروع."""
    for parent in SELF.parents:
        if (parent / "pyproject.toml").is_file():
            return parent
    sys.exit(
        "[ERROR] pyproject.toml غير موجود فوق هذا السكربت — "
        "ضع atlas2.py داخل scripts/ في جذر المشروع."
    )


def discover_project_py(root: Path) -> list[str]:
    """كل ملفات .py تحت src/ وscripts/ (آمن من venv)، باستثناء السكربت نفسه."""
    found: list[Path] = []
    src = root / "src"
    if src.is_dir():
        found.extend(src.rglob("*.py"))
    scripts = root / "scripts"
    if scripts.is_dir():
        found.extend(scripts.glob("*.py"))
    return sorted(
        p.relative_to(root).as_posix() for p in found if p.resolve() != SELF
    )


def read_safe(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8", errors="replace")


def print_file(root: Path, rel: str) -> tuple[bool, int]:
    path = root / rel
    print()
    print(BANNER)
    print(f"الملف: {rel}")
    print(BANNER)
    if not path.is_file():
        print(f"[MISSING] {rel} — غير موجود على القرص")
        return False, 0
    lines = read_safe(path).splitlines()
    for i, line in enumerate(lines, 1):
        print(f"{i:4} | {line}")
    return True, len(lines)


def list_tiers(root: Path) -> None:
    print()
    print(BANNER)
    print("قائمة فقط — أعداد الأسطر (بدون محتوى):")
    print(BANNER)
    for label, group in (("A", TIER_A), ("B", TIER_B), ("C", TIER_C)):
        print(f"\n[Tier {label}]")
        for rel in group:
            path = root / rel
            if path.is_file():
                count = len(read_safe(path).splitlines())
                print(f"  {count:5} أسطر  {rel}")
            else:
                print(f"      —  {rel}  [غير موجود]")


def main() -> None:
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Praxis Atlas 2")
    parser.add_argument("--tier", choices=["a", "b", "c", "all"], default=None)
    parser.add_argument("--list", action="store_true",
                        help="قائمة بأعداد الأسطر فقط")
    parser.add_argument("--only", metavar="SUBSTR", default=None,
                        help="اطبع أي ملف .py في المشروع يحتوي SUBSTR في مساره")
    args = parser.parse_args()

    root = find_project_root()

    print(BANNER)
    print("PRAXIS ATLAS 2 — الملفات المتبقية")
    print(f"Project root: {root}")
    print(BANNER)

    all_files = discover_project_py(root)
    print("\nجرد كل ملفات بايثون في المشروع (src/ + scripts/):")
    for rel in all_files:
        print(f"  {rel}")

    if args.list:
        list_tiers(root)
        return

    if args.only:
        targets = [r for r in all_files if args.only.lower() in r.lower()]
        if not targets:
            sys.exit(f"\n[ERROR] لا يوجد ملف يحتوي '{args.only}' في مساره")
        if len(targets) > 12:
            print(f"\n[WARN] طابقت {len(targets)} ملفاً — سنطبع أول 12 فقط")
            targets = targets[:12]
    elif args.tier == "all":
        targets = TIER_A + TIER_B + TIER_C
    elif args.tier == "a":
        targets = TIER_A
    elif args.tier == "b":
        targets = TIER_B
    elif args.tier == "c":
        targets = TIER_C
    else:
        targets = TIER_A + TIER_B  # الافتراضي: A + B

    printed = 0
    total_lines = 0
    missing: list[str] = []

    for rel in targets:
        ok, n = print_file(root, rel)
        if ok:
            printed += 1
            total_lines += n
        else:
            missing.append(rel)

    print()
    print(BANNER)
    print(f"[ATLAS 2 COMPLETE] files={printed} missing={len(missing)} "
          f"total_lines={total_lines}")
    if missing:
        print("ملفات غير موجودة:")
        for rel in missing:
            print(f"  - {rel}")
    print(BANNER)


if __name__ == "__main__":
    main()