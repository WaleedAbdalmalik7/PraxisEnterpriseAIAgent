from __future__ import annotations

from typing import Any

from langchain_core.messages import AIMessage

from praxis.agents.multi.state import AgentState
from praxis.agents.rag_agent import RAGAgent
from praxis.agents.sql_agent import SQLAgent


_rag_agent = RAGAgent(verbose=False)
_sql_agent = SQLAgent(verbose=False)

def _get_last_user_message(messages: list) -> str:
    from langchain_core.messages import HumanMessage

    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            return msg.content
    if messages:
        last_msg = messages[-1]
        return last_msg.content if hasattr(last_msg, 'content') else str(last_msg)
    
    return ""

def rag_agent_node(state: AgentState) -> dict[str, Any]:
    messages = state["messages"]

    if not messages:
        return {
            "messages": [AIMessage(content="لا توجد رسالة لمعالجتها.")]
        }
    user_input = _get_last_user_message(messages)
    if not user_input:
        return {
            "messages": [AIMessage(content="لم أجد سؤالاً من المستخدم.")]
        }
    response_text = _rag_agent.run(user_input=user_input)

    return {
        "messages": [AIMessage(content=f"[RAG Agent]:\n{response_text}")]
    }

def sql_agent_node(state: AgentState) -> dict[str, Any]:
    messages = state["messages"]
    
    if not messages:
        return {
            "messages": [AIMessage(content="لا توجد رسالة لمعالجتها.")]
        }
    
    user_input = _get_last_user_message(messages)
    
    if not user_input:
        return {
            "messages": [AIMessage(content="لم أجد سؤالاً من المستخدم.")]
        }
        
    response_text = _sql_agent.run(user_input=user_input)
    
    # إرجاع التحديث
    return {
        "messages": [AIMessage(content=f"[SQL Agent]:\n{response_text}")]
    }  
