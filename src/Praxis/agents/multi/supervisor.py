from __future__ import annotations

from typing import Any

from langchain_core.messages import AIMessage,HumanMessage,BaseMessage
from praxis.agents.multi.state import AgentState
from praxis.llm.base import LLMResponse, Message
from praxis.llm.providers.openai_compatible import OpenAICompatibleProvider

AGENTS = {
    "rag_agent": {
        "name": "rag_agent",
        "description": "وكيل متخصص في البحث في مستندات الشركة (سياسات، إجراءات، كتيبات، أدلة). استخدمه عندما يسأل المستخدم عن معلومات موثقة في المستندات.",
    },
    "sql_agent": {
        "name": "sql_agent",
        "description": "وكيل متخصص في تحليل قاعدة البيانات (مبيعات، عملاء، منتجات، مخزون). استخدمه عندما يسأل المستخدم عن بيانات رقمية أو تحليلات من قاعدة البيانات.",
    },
}


SUPERVISOR_SYSTEM_PROMPT = """أنت مشرف ذكي (Supervisor) في نظام وكلاء متعددين.

مهمتك: تحليل طلب المستخدم وتحديد أي وكيل يجب أن ينفذ المهمة.

الوكلاء المتاحون:
1. rag_agent: متخصص في البحث في مستندات الشركة (سياسات، إجراءات، كتيبات)
2. sql_agent: متخصص في تحليل قاعدة البيانات (مبيعات، عملاء، منتجات)

قواعد القرار:
- إذا كان السؤال عن سياسات أو إجراءات أو معلومات موثقة → rag_agent
- إذا كان السؤال عن بيانات رقمية أو تحليلات أو إحصائيات → sql_agent
- إذا كان السؤال يحتاج كلا الوكيلين → اختر الأكثر أهمية أولاً
- إذا كان السؤال بسيطاً (تحية، شكر، سؤال عام) → END

أمثلة:
- "ما سياسة الإجازات؟" → rag_agent
- "كم مبيعات شهر ديسمبر؟" → sql_agent
- "قارن بين سياسة الإجازات ومبيعات ديسمبر" → rag_agent (الأولوية للمستندات)
- "مرحباً" → END
- "شكراً" → END

الرد يجب أن يكون JSON فقط بالصيغة التالية:
{"next_agent": "rag_agent"} أو {"next_agent": "sql_agent"} أو {"next_agent": "END"}
"""



def _convert_to_praxis_messages(messages: list[BaseMessage]) -> list[Message]:
    praxis_messages = []
    for msg in messages:
        if isinstance(msg, HumanMessage):
            praxis_messages.append(
                Message(role="user", content=msg.content)
            )
        elif isinstance(msg,AIMessage):
            praxis_messages.append(
                Message(role="assistant",content=msg.content)
            )
    return praxis_messages

def supervisor_node(state: AgentState) -> dict[str, Any]:
    messages = state["messages"]
    if not messages:
        return {
            "next_agent": "END",
            "messages": [AIMessage(content="لا توجد رسالة للتحليل.")],
        }
    praxis_messages = _convert_to_praxis_messages(messages)
    system_message=Message(
        role="system",
        content=SUPERVISOR_SYSTEM_PROMPT
    )
    all_messages = [system_message] + praxis_messages
    
    
    provider = OpenAICompatibleProvider()
    
    try:
        response:LLMResponse=provider.chat(
            messages=all_messages,
            temperature=0.0
        )
        
        import json
        try:
            decision = json.loads(response.content)
            next_agent = decision.get("next_agent", "END")
        except (json.JSONDecodeError, AttributeError):
            next_agent = "END"
        
        if next_agent not in AGENTS and next_agent != "END":
            next_agent = "END"
        return {
            "next_agent": next_agent,
            "messages": [AIMessage(content=f"القرار: {next_agent}")],
        }
        
        
    except Exception as e:
        return {
            "next_agent": "END",
            "messages": [AIMessage(content=f"خطأ في Supervisor: {str(e)}")],
        }