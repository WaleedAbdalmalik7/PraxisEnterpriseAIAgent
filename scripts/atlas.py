# """
# أطلس المشروع — طباعة النصوص الكاملة للملفات الجوهرية.

# الهدف: معرفة نصية 100% بعقود المنصة قبل بناء المرحلة 10
# (LangGraph + Multi-Agent). الجرد أعطانا البنية، هذا الأطلس
# يعطينا النص.

# الناتج يُطبع هنا ويُكتب أيضاً في scripts/atlas_output.txt —
# إن قصّت الطرفية النسخ، انسخ من الملف مباشرة.
# """

# from pathlib import Path


# def find_project_root() -> Path:
#     """يصعد من موقع هذا الملف حتى يجد pyproject.toml."""
#     here = Path(__file__).resolve()
#     for parent in here.parents:
#         if (parent / "pyproject.toml").exists():
#             return parent
#     raise SystemExit("لم أجد pyproject.toml — تأكد أن السكربت داخل المشروع")


# ROOT = find_project_root()
# OUT = ROOT / "scripts" / "atlas_output.txt"

# # مرتبة حسب الأهمية — إن قسّمت اللصق على رسائل، ابدأ من الأعلى
# FILES = [
#     "src/praxis/agents/base.py",        # كلاس Agent — أساس كل شيء
#     "src/praxis/tools/base.py",         # Tool ABC + ToolResult + Registry
#     "src/praxis/tools/__init__.py",     # نمط التسجيل
#     "src/praxis/agents/sql_agent.py",   # نمط الوكيل المتخصص
#     "src/praxis/memory/base.py",        # عقد الذاكرة
#     "src/praxis/db/models.py",          # نماذج ORM
#     "src/praxis/rag/vector_store.py",   # VectorStore + SearchResult
#     "src/praxis/llm/base.py",           # عقد الـ LLM
#     "src/praxis/core/config.py",        # الإعدادات
#     "pyproject.toml",                   # الاعتماديات — هل langgraph مثبت؟
#     "src/praxis/rag/__init__.py",       # الواجهة العامة لحزمة rag
#     "scripts/test_rag_ingest.py",       # كيف تجري الفهرسة
#     "scripts/test_rag_agent.py",        # نمط استخدام الوكيل عملياً
# ]


# def banner(title: str, out) -> None:
#     line = "=" * 62
#     print(f"\n{line}\n{title}\n{line}")
#     out.write(f"\n{line}\n{title}\n{line}\n")


# def main() -> None:
#     # ---- ملخص أولاً: ماذا سنطبع وكم حجمه ----
#     print("=" * 62)
#     print("أطلس المشروع — قائمة الملفات وأحجامها")
#     print("=" * 62)
#     total = 0
#     for rel in FILES:
#         path = ROOT / rel
#         if not path.exists():
#             print(f"  {rel:42s} غير موجود")
#             continue
#         try:
#             n = len(path.read_text(encoding="utf-8").splitlines())
#         except UnicodeDecodeError:
#             print(f"  {rel:42s} تعذر فك الترميز")
#             continue
#         total += n
#         print(f"  {rel:42s} {n:5d} سطر")
#     print(f"  {'الإجمالي':42s} {total:5d} سطر")

#     # ---- النصوص الكاملة مع أرقام الأسطر ----
#     with OUT.open("w", encoding="utf-8") as out:
#         for rel in FILES:
#             path = ROOT / rel
#             banner(f"الملف: {rel}", out)
#             if not path.exists():
#                 print("(الملف غير موجود)")
#                 out.write("(الملف غير موجود)\n")
#                 continue
#             try:
#                 content = path.read_text(encoding="utf-8")
#             except UnicodeDecodeError:
#                 msg = "(تعذر فك الترميز — الصقه يدوياً)"
#                 print(msg)
#                 out.write(msg + "\n")
#                 continue
#             for i, line in enumerate(content.splitlines(), start=1):
#                 numbered = f"{i:4d} | {line}"
#                 print(numbered)
#                 out.write(numbered + "\n")

#     print()
#     print(f"تم. النسخة الكاملة محفوظة أيضاً في: {OUT}")
#     print("إن قصّت الطرفية النسخ — افتح الملف وانسق منه مباشرة.")


# if __name__ == "__main__":
#     main()
