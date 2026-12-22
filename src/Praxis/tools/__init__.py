from __future__ import annotations
# from multiprocessing.reduction import _register

from praxis.tools.base import Tool, ToolResult
from praxis.tools.calculator import CalculatorTool
from praxis.tools.datetime_tool import DateTimeTool
from praxis.tools.text_stats import TextStatsTool
from praxis.tools.rag_search import RAGSearchTool


_REGISTRY : dict[str, Tool] = {}

def _register(tool:Tool)->None:
    if tool.name in _REGISTRY:
        raise ValueError(f"Tool already registered: {tool.name}")
    _REGISTRY[tool.name] = tool


def get_all_tools()->list[Tool]:
    return list(_REGISTRY.values())


def get_tool(name: str) -> Tool | None:
    return _REGISTRY.get(name)

def get_tools_schema()->list[dict]:
    return [
        tool.to_openai_schema() for tool in _REGISTRY.values()
    ]


_register(CalculatorTool())
_register(DateTimeTool())
_register(TextStatsTool())
_register(RAGSearchTool())
__all__ = [
    "Tool", "ToolResult",
    "get_all_tools", "get_tool", "get_tools_schema",
]
