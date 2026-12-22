"""
جرد 7b — رسم الخريطة الفعلية لملفات RAG على القرص.

السبب: انتهى سياق جلستنا السابقة، والملخص المنتقل إليّ لم يكن
محدّثاً. قبل أي تعديل نحتاج صورة دقيقة لما هو موجود فعلاً.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent          # C:\dev\praxis
SRC = ROOT / "src" / "praxis"


def banner(title: str) -> None:
    print("\n" + "=" * 62)
    print(title)
    print("=" * 62)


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
for folder in (ROOT, ROOT / "scripts", ROOT / "tests"):
    if folder.exists():
        for f in sorted(folder.glob("test_rag*.py")):
            print(f"  {f.relative_to(ROOT)}")
            found = True
if not found:
    print("  (لا شيء)")

# ---- [3] كل استيراد أو إشارة إلى rag_search في src ----
banner("[3] كل مراجع rag_search في src/praxis")
for f in sorted(SRC.rglob("*.py")):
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