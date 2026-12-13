from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from praxis.llm.base import Message, ToolCall
from praxis.memory.base import ConversationMetadata, ConversationStore

def _message_to_dict(m: Message) -> dict[str, Any]:
    """Serialize Message to a JSON-safe dict."""
    return {
        "role": m.role,
        "content": m.content,
        "tool_calls": (
            [
                {
                    "id": tc.id,
                    "name": tc.name,
                    "arguments": tc.arguments,
                    "raw_arguments": tc.raw_arguments,
                }
                for tc in m.tool_calls
            ]
            if m.tool_calls
            else None
        ),
        "tool_call_id": m.tool_call_id,
    }

def _dict_to_message(d: dict[str, Any]) -> Message:
    """Deserialize dict back to Message."""
    tool_calls = None
    if d.get("tool_calls"):
        tool_calls = [
            ToolCall(
                id=tc["id"],
                name=tc["name"],
                arguments=tc["arguments"],
                raw_arguments=tc["raw_arguments"],
            )
            for tc in d["tool_calls"]
        ]
    return Message(
        role=d["role"],
        content=d.get("content"),
        tool_calls=tool_calls,
        tool_call_id=d.get("tool_call_id"),
    )

class FileConversationStore(ConversationStore):

    def __init__(self,storage_dir:str | Path)->None:
        self._dir = Path(storage_dir)
        self._dir.mkdir(parents=True,exist_ok=True)

    def _file_path(self,conversation_id:str)->Path:
        return self._dir / f"{conversation_id}.json"
    def save(
            self,
            conversation_id:str,
            messages:list[Message],
            title : str | None = None)->None:
        now = datetime.now(timezone.utc)
        existing = None

        if self.exists(conversation_id):
            with open (self._file_path(conversation_id),"r",encoding="utf-8") as f:
                existing =json.load(f)
        if title is None:
            if existing:
                title = existing.get("title", "Untitled")
            else:
                first_user = next(
                    (m for m in messages if m.role == "user" and m.content),
                    None,
                )

                if first_user and first_user.content:
                    title = (
                        first_user.content[:50] + "..."
                        if len(first_user.content) > 50
                        else first_user.content
                    )
                else:
                    title = "Untitled"
        data = {
            "id": conversation_id,
            "title": title,
            "created_at": existing.get("created_at") if existing else now.isoformat(),
            "updated_at": now.isoformat(),
            "messages": [_message_to_dict(m) for m in messages],
        }
        tmp_path = self._file_path(conversation_id).with_suffix(".tmp")
        with open(tmp_path,"w",encoding="utf-8") as f:
            json.dump(data,f,ensure_ascii=False,indent=2)
        tmp_path.replace(self._file_path(conversation_id))

    def load(self, conversation_id: str) -> list[Message] | None:
        path = self._file_path(conversation_id)

        if not path.exists():
            return None

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        return [_dict_to_message(d) for d in data.get("messages", [])]
        
    def list_conversations(self) -> list[ConversationMetadata]:
        result=[]
        for path in self._dir.glob("*.json"):
            with open(path,"r",encoding="utf-8") as f:
                data=json.load(f)
            result.append(
                ConversationMetadata(
                    id=data["id"],
                    title=data.get("title", "Untitled"),
                    created_at=datetime.fromisoformat(data["created_at"]),
                    updated_at=datetime.fromisoformat(data["updated_at"]),
                    message_count=len(data.get("messages", [])),
                ))
            result.sort(key= lambda x:x.updated_at,reverse=True)
            return result
    def delete(self, conversation_id: str) -> bool:
        path = self._file_path(conversation_id)
        if path.exists():
            path.unlink()
            return True
        return False
    def exists(self, conversation_id: str) -> bool:
        return self._file_path(conversation_id).exists()