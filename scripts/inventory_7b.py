"""
جرد 7b — نسخة مصححة.

الإصلاح: النسخة السابقة افترضت أن السكربت في جذر المشروع، فلما حُفظ
داخل src/praxis بحث في مسار متداخل خاطئ. هذه النسخة تكتشف جذر المشروع
تلقائياً (أول مجلد فيه pyproject.toml) أياً كان مكان حفظ السكربت.
"""

from pathlib import Path


def find_project_root() -> Path:
    """يصعد من موقع هذا الملف مجلداً مجلداً حتى يجد pyproject.toml."""
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "pyproject.toml").exists():
            return parent
    raise SystemExit("لم أجد pyproject.toml — تأكد أن السكربت داخل المشروع")


def banner(title: str) -> None:
    print("\n" + "=" * 62)
    print(title)
    print("=" * 62)


ROOT = find_project_root()
SRC = ROOT / "src" / "praxis"
SCRIPTS = ROOT / "scripts"

print(f"جذر المشروع المكتشف : {ROOT}")
print(f"مجلد الحزمة         : {SRC}  "
      f"{'موجود' if SRC.exists() else 'غير موجود!'}")

# ---- [1] محتويات طبقتي agents و tools ----
for folder in ("agents", "tools"):
    banner(f"[1] ملفات src/praxis/{folder}/")
    target = SRC / folder
    if target.exists():
        for f in sorted(target.glob("*.py")):
            print(f"  {f.name}")
    else:
        print("  (المجلد غير موجود)")

# ---- [2] اختبارات RAG في أماكنها المعتادة ----
banner("[2] ملفات اختبار RAG (test_rag*)")
found = False
for folder in (SCRIPTS, ROOT / "tests", ROOT):
    if folder.exists():
        for f in sorted(folder.glob("test_rag*.py")):
            print(f"  {f.relative_to(ROOT)}")
            found = True
if not found:
    print("  (لا شيء)")

# ---- [3] كل استيراد أو إشارة إلى rag_search في src و scripts ----
banner("[3] كل مراجع rag_search في src/praxis و scripts")
for root_dir in (SRC, SCRIPTS):
    if not root_dir.exists():
        continue
    for f in sorted(root_dir.rglob("*.py")):
        if f.name == "inventory_7b.py":
            continue  # استبعاد هذا السكربت نفسه من النتائج
        try:
            lines = f.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        for i, line in enumerate(lines, start=1):
            if "rag_search" in line and ("import" in line or "RAGSearch" in line):
                print(f"  {f.relative_to(ROOT)}:{i}: {line.strip()}")

# ---- [4] محتوى النسخة القديمة من الأداة بالكامل ----
banner("[4] محتوى src/praxis/agents/rag_search.py (v1)")
old = SRC / "agents" / "rag_search.py"
if old.exists():
    try:
        print(old.read_text(encoding="utf-8"))
    except UnicodeDecodeError:
        print("(تعذر فك الترميز — الصق لي محتوى الملف يدوياً)")
else:
    print("(الملف غير موجود)")

print("\nانتهى الجرد — أرسل الناتج كاملاً.")