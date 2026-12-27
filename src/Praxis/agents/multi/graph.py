from __future__ import annotations

from typing import Literal

from langgraph.graph import END , StateGraph
from praxis.agents.multi.nodes import rag_agent_node, sql_agent_node
from praxis.agents.multi.state import AgentState
from praxis.agents.multi.supervisor import supervisor_node


def route_to_agent(state: AgentState) -> Literal["rag_agent", "sql_agent", "__end__"]:
    next_agent = state.get("next_agent")
    
    if next_agent == "rag_agent":
        return "rag_agent"
    elif next_agent == "sql_agent":
        return "sql_agent"
    else:
        return "__end__"
    
def build_graph()->StateGraph:
    
    workflow = StateGraph(AgentState)

    
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("rag_agent", rag_agent_node)
    workflow.add_node("sql_agent", sql_agent_node)
    
    workflow.set_entry_point("supervisor")
    
    workflow.add_conditional_edges(
        "supervisor",
        route_to_agent,
        {
            "rag_agent": "rag_agent",
            "sql_agent": "sql_agent",
            "__end__": END,
        },
    )
    
    
    workflow.add_edge("rag_agent", END)
    workflow.add_edge("sql_agent", END)
    
    app = workflow.compile()
    
    
    return app

_graph = None

def get_graph():
    global _graph
    
    if _graph is None:
        _graph = build_graph()
    return _graph