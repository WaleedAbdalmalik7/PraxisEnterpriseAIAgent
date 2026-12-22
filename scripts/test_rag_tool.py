# """
# اختبار 7b-1: أداة rag_search مباشرةً بدون وكيل.
# يشغّل استعلاماً واحداً ويعرض المقاطع المرقّمة مع المصادر.
# """

# import asyncio

# from praxis.tools.rag_search import RAGSearchTool

# # استخدم استعلاماً يوافق المستند الذي فهرسته في 7a
# # (نفس نوع الاستعلام الذي نجح معك في test_rag_ingest)
# QUERY = "سياسة الإجازات السنوية"


# async def main() -> None:
#     tool = RAGSearchTool()
#     print(f"[1] الأداة: {tool.name}")

#     print("[2] أول استدعاء (يشمل تحميل موديل الـ embedding — قد يستغرق ثوانٍ)...")
#     result = await tool.execute(query=QUERY, top_k=3)

#     print(f"[3] success = {result.success}")
#     if not result.success:
#         print(f"[4] خطأ: {result.error}")
#         raise SystemExit(1)

#     print("[4] النتائج:")
#     print("=" * 70)
#     print(result.output)
#     print("=" * 70)

#     # تحقّقان: مخرجات غير فارغة + وجود تصنيف مصدر (أساس الاستشهاد في 7b-2)
#     assert result.output.strip(), "المخرجات فارغة!"
#     assert "المصدر:" in result.output, "لا يوجد تصنيف للمصدر!"

#     print("OK — الأداة تعيد مقاطع مرقّمة مع المصدر. 7b-1 ناجحة")


# if __name__ == "__main__":
#     asyncio.run(main())

"""
اختبار 7b-1 (نسخة مصححة): أداة rag_search مباشرةً بدون وكيل.

النسخة السابقة كانت async — بُنيت على توقيع خاطئ. الأداة الحقيقية
sync (كما في عقد Tool الفعلي)، وهذا الاختبار مطابق للعقد.
"""

from praxis.tools.rag_search import RAGSearchTool

# عدّله ليوافق ما فهرسته في 7a (نوع الاستعلام الذي نجح في test_rag_ingest)
QUERY = "سياسة الإجازات السنوية"


def main() -> None:
    tool = RAGSearchTool()
    print(f"[1] الأداة: {tool.name}")

    print("[2] الاستدعاء الأول (يشمل تحميل موديل الـ embedding — ثوانٍ)...")
    result = tool.execute(query=QUERY)

    print(f"[3] success = {result.success}")
    if not result.success:
        print(f"[4] خطأ: {result.error}")
        raise SystemExit(1)

    print("[4] النتائج:")
    print("=" * 70)
    print(result.output)
    print("=" * 70)
    print(f"[5] raw_data: {result.raw_data}")

    # تحقّقان: مخرجات غير فارغة + صيغة المصدر الفعلية للعقد
    assert result.output.strip(), "المخرجات فارغة!"
    assert "[Source" in result.output, "لا يوجد تصنيف للمصدر!"

    print("OK — الأداة تعيد مقاطع مع المصدر. 7b-1 ناجحة فعلياً.")


if __name__ == "__main__":
    main()