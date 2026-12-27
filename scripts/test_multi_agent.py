"""
اختبار نظام الوكلاء المتعددين (Multi-Agent System).

يختبر 3 حالات:
1. سؤال عن المستندات (يجب أن يوجه إلى rag_agent)
2. سؤال عن قاعدة البيانات (يجب أن يوجه إلى sql_agent)
3. سؤال بسيط (يجب أن ينتهي بـ END)

الهدف: التأكد من أن Supervisor يوجه الأسئلة بشكل صحيح،
وأن كل وكيل ينفذ مهمته بنجاح.
"""

from __future__ import annotations

from langchain_core.messages import HumanMessage

from praxis.agents.multi.graph import get_graph


def test_case(case_num: int, question: str, expected_agent: str):
    """
    يختبر حالة واحدة ويعرض النتائج.
    
    المدخلات:
    - case_num: رقم الحالة (1, 2, 3)
    - question: السؤال المرسل
    - expected_agent: الوكيل المتوقع (rag_agent, sql_agent, أو END)
    """
    print(f"\n{'='*70}")
    print(f"الحالة {case_num}: {question}")
    print(f"الوكيل المتوقع: {expected_agent}")
    print(f"{'='*70}\n")
    
    # 1. بناء State ابتدائي
    initial_state = {
        "messages": [HumanMessage(content=question)],
        "next_agent": None,
        "final_answer": None,
    }
    
    # 2. استدعاء الـ Graph
    graph = get_graph()
    final_state = graph.invoke(initial_state)
    
    # 3. عرض النتائج
    print("📊 النتائج:")
    print(f"   الوكيل المنفذ: {final_state.get('next_agent')}")
    print(f"\n💬 سجل المحادثة:")
    
    for i, msg in enumerate(final_state["messages"], 1):
        msg_type = type(msg).__name__
        content = msg.content[:200] + "..." if len(msg.content) > 200 else msg.content
        print(f"   {i}. [{msg_type}] {content}")
    
    # 4. التحقق من النجاح
    actual_agent = final_state.get("next_agent")
    if actual_agent == expected_agent:
        print(f"\n✅ نجح! الوكيل المنفذ يطابق المتوقع.")
    else:
        print(f"\n⚠️  تحذير: الوكيل المنفذ ({actual_agent}) لا يطابق المتوقع ({expected_agent})")
    
    print(f"\n{'='*70}\n")


def main():
    """الدالة الرئيسية: تشغل 3 حالات اختبار."""
    print("\n" + "="*70)
    print("🧪 اختبار نظام الوكلاء المتعددين (Multi-Agent System)")
    print("="*70)
    
    # الحالة 1: سؤال عن المستندات
    test_case(
        case_num=1,
        question="ما سياسة الإجازات السنوية في الشركة؟",
        expected_agent="rag_agent"
    )
    
    # الحالة 2: سؤال عن قاعدة البيانات
    test_case(
        case_num=2,
        question="كم عدد المنتجات الموجودة في قاعدة البيانات؟",
        expected_agent="sql_agent"
    )
    
    # الحالة 3: سؤال بسيط (تحية)
    test_case(
        case_num=3,
        question="مرحباً، كيف حالك؟",
        expected_agent="END"
    )
    
    print("\n" + "="*70)
    print("✅ اكتمل اختبار جميع الحالات!")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()