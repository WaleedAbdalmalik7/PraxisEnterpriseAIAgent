from __future__ import annotations
from dataclasses import dataclass, field
from typing import Literal
from abc import ABC, abstractmethod


@dataclass
class Message:
    role: Literal["system", "user", "assistant","tool"]
    content: str
@dataclass
class LLMResponse:
    content: str
    model: str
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