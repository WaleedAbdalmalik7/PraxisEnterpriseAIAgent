from __future__ import annotations
from dataclasses import dataclass, field
from typing import Literal
from abc import ABC, abstractmethod

from typing import Any

@dataclass
class Message:
    """A single message in a chat conversation.

    Fields `tool_calls` and `tool_call_id` are only set for specific roles:
    - assistant messages that include tool calls → tool_calls set
    - tool messages (results) → tool_call_id set
    - system/user messages → only role + content
    """
    role: Literal["system", "user", "assistant","tool"]
    content: str | None
    tool_calls:list[ToolCall] | None = None
    tool_call_id: str | None =None
    

@dataclass
class ToolCall:
    id:str
    name:str
    arguments:dict[str,Any]
    raw_arguments:str
@dataclass
class LLMResponse:
    content: str | None
    model: str
    tool_calls:list[ToolCall]=field(default_factory=list)
    usage: dict[str, int] =field(default_factory=dict)
    raw_response: dict | None = None


class LLMProvider(ABC):
    @abstractmethod
    def chat(
        self,
        messages:list[Message],
        temperature: float | None = None,
        model:str | None = None,
    )-> LLMResponse:
        ...
    @abstractmethod
    def chat_with_tools(
        self,
        messages:list[Message],
        tools:list[Any],
        temperature: float | None = None,
        model:str | None = None,

    )-> LLMResponse:
        ...