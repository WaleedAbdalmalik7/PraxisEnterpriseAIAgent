from __future__ import annotations
import uuid
from typing import Any
from sqlalchemy import select,delete
from praxis.db import get_session
from praxis.db.models import MessageRecord,Conversation
from praxis.llm.base import Message, ToolCall
from praxis.memory.file_store import ConversationMetadata,ConversationStore


def _tool_call_to_dict(tc:ToolCall)->dict[str,Any]:
    return {
        "id": tc.id,
        "name": tc.name,
        "arguments": tc.arguments,
        "raw_arguments": tc.raw_arguments,
    }


def _dict_to_tool_call(d:dict[str,Any])->ToolCall:
    return ToolCall(
        id=d["id"],
        name=d["name"],
        arguments=d["arguments"],
        raw_arguments=d["raw_arguments"],
    )

def _message_to_record(msg:Message,conversation_id: str)->MessageRecord:
    return MessageRecord(
        conversation_id=conversation_id,
        role=msg.role,
        content=msg.content,
        tool_calls_json=(
            [_tool_call_to_dict(tc) for tc in msg.tool_calls]
            if msg.tool_calls
            else None
        ),
        tool_call_id=msg.tool_call_id
    )

def _record_to_message(record: MessageRecord) -> Message:
    tool_calls =None
    if record.tool_calls_json:
        tool_calls=[_dict_to_tool_call(d) for d in record.tool_calls_json]
    return Message(
        role=record.role,
        content=record.content,
        tool_calls=tool_calls,
        tool_call_id=record.tool_call_id,
    )


class PostgresConversationStore(ConversationStore):
    def __init__(self,tenant_id:uuid.UUID,user_id:uuid.UUID)->None:
        self._tenant_id = tenant_id
        self._user_id = user_id
    def save(
        self,
        conversation_id: str,
        messages: list[Message],
        title: str | None = None,
        )->None:
        with get_session() as session:
            conv = session.get(Conversation,conversation_id)
            if conv is None:
                if title is None:
                    first_user=next((m for m in messages if m.role=="user" and m.content),None)
                    if first_user and first_user.content:
                        title=(
                            first_user.content[:50]+"..."
                            if len(first_user.content) > 50
                            else first_user.content
                        )
                    else:
                        title="Untitled"
                conv=Conversation(
                    id=conversation_id,
                    tenant_id=self._tenant_id,
                    user_id=self._user_id,
                    title=title,
                )
                session.add(conv)
            else:
                self._check_ownership(conv,conversation_id)
                if title is not None:
                    conv.title = title
            session.execute(
                delete(MessageRecord).where(
                    MessageRecord.conversation_id == conversation_id
                )
            )
            for msg in messages:
                session.add(_message_to_record(msg,conversation_id))
            session.commit()
  
  
    def load(self, conversation_id:str)->list[Message] | None:
        with get_session()as session:
            conv =session.get(Conversation,conversation_id)
            if conv is None:
                return None
            self._check_ownership(conv, conversation_id)
            stmt=(
                select(MessageRecord).where(MessageRecord.conversation_id==conversation_id).order_by(MessageRecord.id)
            )
            result=session.execute(stmt)
            records=result.scalars().all()
        return [_record_to_message(r) for r in records]

    
    def list_conversations(self) -> list[ConversationMetadata]:
        with get_session() as session:
            stmt = (
                select(Conversation)
                .where(
                    Conversation.tenant_id == self._tenant_id,
                    Conversation.user_id == self._user_id,
                )
                .order_by(Conversation.updated_at.desc())
            )
            result=session.execute(stmt)
            convs=result.scalars().all()
            return [
                ConversationMetadata(
                    id=str(conv.id),
                    title=conv.title,
                    created_at=conv.created_at,
                    updated_at=conv.updated_at,
                    message_count=len(conv.messages),
                )
                for conv in convs
            ]

        
    def delete(self, conversation_id: str) -> bool:
        """Delete a conversation (cascade deletes its messages)."""
        with get_session() as session:
            conv = session.get(Conversation, conversation_id)
            if conv is None:
                return False

            self._check_ownership(conv, conversation_id)
            session.delete(conv)  # Cascade handles messages
            session.commit()
            return True

    def exists(self, conversation_id: str) -> bool:
        with get_session() as session:
            conv = session.get(Conversation, conversation_id)
            if conv is None:
                return False
            return (
                conv.tenant_id == self._tenant_id
                and conv.user_id == self._user_id
            )

    def _check_ownership(self, conv: Conversation, conversation_id: str) -> None:
        if conv.tenant_id != self._tenant_id or conv.user_id != self._user_id:
            raise PermissionError(
                f"Conversation '{conversation_id}' does not belong to "
                f"this tenant/user. Access denied."
            )