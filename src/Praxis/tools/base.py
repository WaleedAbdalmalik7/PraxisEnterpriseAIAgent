from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

@dataclass
class ToolResult:
    success: bool
    output: str
    error: str | None = None
    raw_data: dict[str, Any] | None = None
class Tool(ABC):
    name: str
    description: str
    @abstractmethod
    def parameters_schema(self) -> dict[str, Any]:
        ...
    @abstractmethod
    def execute(self,**kwarg:Any)->ToolResult:
        ...
    def to_openai_schema(self)->dict[str,Any]:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters_schema(),
            },
        }