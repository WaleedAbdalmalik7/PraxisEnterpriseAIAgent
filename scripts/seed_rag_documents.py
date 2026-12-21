"""Create sample documents (TXT, DOCX) for RAG testing.

Documents contain company policies in Arabic and English.
Tests will ask questions and verify the RAG system finds the right source.

Run: uv run python scripts/seed_rag_documents.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from docx import Document


def main() -> None:
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    docs_dir = Path("data/sample_docs")
    docs_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("Praxis — Create Sample RAG Documents")
    print("=" * 60)

    # --- Document 1: Leave Policy (Arabic TXT) ---
    leave_policy = """سياسة الإجازات - شركة ACME

1. الإجازات السنوية
يستحق الموظف 21 يوماً من الإجازة السنوية بعد إكمال سنة كاملة من العمل.
يجب تقديم طلب الإجازة قبل 7 أيام على الأقل من تاريخها.
يجب أن يوافق المدير المباشر على الطلب قبل تنفيذه.

2. الإجازات المرضية
يستحق الموظف 30 يوماً من الإجازة المرضية مدفوعة الأجر سنوياً.
يجب تقديم تقرير طبي معتمد من مستشفى حكومي أو خاص معتمد.
الإجازة المرضية لأكثر من 3 أيام تتطلب تقريراً طبياً مفصلاً.

3. إجازة الأمومة
تستحق الموظفة 70 يوماً من إجازة الأمومة مدفوعة الأجر.
يمكن البدء بالإجازة قبل 30 يوماً من تاريخ الولادة المتوقع.
لا يجوز قطع إجازة الأمومة أو تأجيلها.

4. الإجازات الاستثنائية
يستحق الموظف 3 أيام إجازة في حالات: الزواج، وفاة أحد الأقارب من الدرجة الأولى، ولادة مولود.
تُمنح إجازة 5 أيام للحج مرة واحدة طوال فترة الخدمة.

5. تعويض الإجازات غير المستخدمة
يجب استخدام 14 يوماً على الأقل من الإجازة السنوية خلال السنة.
يمكن ترحيل 7 أيام كحد أقصى للسنة التالية.
تُعوّض الإجازات غير المستخدمة عند نهاية الخدمة وفقاً لقانون العمل.
"""

    txt_path = docs_dir / "leave_policy_ar.txt"
    txt_path.write_text(leave_policy, encoding="utf-8")
    print(f"\n[Created] {txt_path}")
    print(f"  Size: {len(leave_policy)} chars")

    # --- Document 2: Remote Work Policy (English TXT) ---
    remote_policy = """Remote Work Policy - ACME Corporation

1. Eligibility
Employees who have completed 6 months of service are eligible for remote work.
Remote work is available for up to 3 days per week.
Approval from direct manager is required.

2. Equipment
The company provides a laptop and necessary software licenses.
Internet allowance of $50 per month is provided.
Employees must maintain a backup internet connection.

3. Working Hours
Core hours are 10:00 AM to 3:00 PM (Riyadh time).
Total working hours remain 40 per week.
Flexible hours outside core time are allowed.

4. Communication
Employees must be available on the company chat during core hours.
Daily check-in meeting at 10:00 AM (15 minutes).
Response time for messages: 2 hours during working hours.

5. Security
Company VPN must be used for all work activities.
Documents must not be stored on personal devices.
Two-factor authentication is mandatory for all company accounts.
"""

    remote_path = docs_dir / "remote_work_policy_en.txt"
    remote_path.write_text(remote_policy, encoding="utf-8")
    print(f"\n[Created] {remote_path}")
    print(f"  Size: {len(remote_policy)} chars")

    # --- Document 3: Benefits (DOCX) ---
    docx_path = docs_dir / "benefits_guide.docx"
    doc = Document()
    doc.add_heading("دليل المزايا - شركة ACME", level=1)

    doc.add_heading("1. التأمين الصحي", level=2)
    doc.add_paragraph(
        "يوفر الشركة تأميناً صحياً شاملاً للموظف وأسرته (زوجة وأطفال حتى 25 سنة). "
        "يشمل التأمين: العيادات الخارجية، التنويم في المستشفى، العمليات الجراحية، "
        "والمستلزمات الطبية. الحد السنوي للتأمين: 250,000 ريال للفرد."
    )

    doc.add_heading("2. بدل المواصلات", level=2)
    doc.add_paragraph(
        "يصرف بدل مواصلات شهري بقيمة 800 ريال للموظفين الذين يستخدمون سياراتهم الخاصة "
        "للتنقل لأغراض العمل. يجب تقديم طلب الموافقة من المدير المباشر."
    )

    doc.add_heading("3. المكافآت السنوية", level=2)
    doc.add_paragraph(
        "تُمنح المكافأة السنوية بنهاية السنة المالية. قيمة المكافأة تعادل راتب شهرين "
        "للموظفين الذين تقييمهم 'ممتاز'، وراتب شهر واحد لتقييم 'جيد'. "
        "لا تُمنح المكافأة لتقييم 'ضعيف'."
    )

    doc.add_heading("4. التدريب والتطوير", level=2)
    doc.add_paragraph(
        "تدعم الشركة تطوير الموظفين عبر: ميزانية تدريب سنوية 5000 ريال، "
        "الوصول لمنصات التعلم الإلكتروني، حضور المؤتمرات مرة سنوياً، "
        "والحصول على شهادات مهنية معتمدة."
    )

    doc.add_heading("5. إجازة الوالدية للأب", level=2)
    doc.add_paragraph(
        "يستحق الأب 3 أيام إجازة مدفوعة الأجر عند ولادة مولود جديد. "
        "يجب استخدامها خلال أسبوعين من تاريخ الولادة."
    )

    doc.save(str(docx_path))
    print(f"\n[Created] {docx_path}")

    # Summary
    print(f"\n{'=' * 60}")
    print("Sample documents ready for RAG testing!")
    print(f"{'=' * 60}")
    print(f"\nDocuments in {docs_dir}:")
    for f in docs_dir.iterdir():
        print(f"  - {f.name} ({f.stat().st_size} bytes)")

    print(f"\nTest questions you can ask later:")
    print(f"  - كم يوم إجازة سنوية يستحق الموظف؟ (Answer: 21)")
    print(f"  - ما هي ساعات العمل الأساسية للعمل عن بعد؟ (Answer: 10AM-3PM Riyadh)")
    print(f"  - ما الحد السنوي للتأمين الصحي؟ (Answer: 250,000 ريال)")
    print(f"  - كم يوم إجازة للأب عند ولادة مولود؟ (Answer: 3)")


if __name__ == "__main__":
    main()