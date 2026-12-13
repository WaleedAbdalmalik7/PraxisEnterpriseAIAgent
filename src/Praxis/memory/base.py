from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

from praxis.llm.base import Message

@dataclass
class ConversationMetadata:
    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int

class ConversationStore(ABC):

    @abstractmethod
    def save(
        self,
        conversation_id: str,
        messages: list[Message],
        title: str | None = None,
    )->None:
        """Save or update a conversation."""
        ...
    @abstractmethod
    def load(self, conversation_id: str) -> list[Message] | None:
        """Load a conversation by ID. Returns None if not found."""
        ...
    @abstractmethod
    def list_conversations(self) -> list[ConversationMetadata]:
        """List all stored conversations (most recent first)."""
        ...
    @abstractmethod
    def delete(self, conversation_id: str) -> bool:
        """Delete a conversation. Returns True if it existed."""
        ...
    @abstractmethod
    def exists(self, conversation_id: str) -> bool:
        """Check if a conversation exists."""
        ...