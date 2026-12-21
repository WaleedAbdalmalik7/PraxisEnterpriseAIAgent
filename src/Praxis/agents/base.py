from __future__ import annotations
from typing import Any
from praxis.llm import Message, get_llm_provider
from praxis.llm.base import ToolCall
from praxis.tools import get_tool, get_tools_schema
import uuid
from praxis.memory import ConversationStore
class Agent:
    MAX_ITERATIONS = 10


    def __init__(
        self,
        system_prompt: str,
        tools: list[Any] | None = None,
        temperature: float | None = None,
        verbose: bool = False,
        conversation_id: str | None = None,
        store: ConversationStore | None = None,
    ) -> None:
        self._provider = get_llm_provider()
        self._temperature = temperature
        self._verbose = verbose
        self._store = store
        self._conversation_id = conversation_id or str(uuid.uuid4())

        
        # Keep actual tool instances for execution
        self._tool_instances = (
            {tool.name: tool for tool in tools}
            if tools is not None
            else None
        )

        # Build tool schemas for the LLM
        if tools is None:
            self._tools_schema = get_tools_schema()
        else:
            self._tools_schema = [
                tool.to_openai_schema() for tool in tools
            ]
        
        if store and store.exists(self._conversation_id):
            loaded = store.load(self._conversation_id)
            if loaded:
                self._conversation = loaded
                self._log(f"Loaded conversation {self._conversation_id} ({len(loaded)} messages)")
            else:
                self._conversation = [Message(role="system", content=system_prompt)]
        else:
            self._conversation = [Message(role="system", content=system_prompt)]

       
        if self._conversation and self._conversation[0].role == "system":
            self._conversation[0] = Message(role="system", content=system_prompt)
        else:
            self._conversation.insert(0, Message(role="system", content=system_prompt))  
    
    def run(self, user_input: str) -> str:
        self._conversation.append(Message(role="user", content=user_input))
        self._log(f"User: {user_input}")

        final_text = ""

        for iteration in range(self.MAX_ITERATIONS):
            self._log(f"\n--- Iteration {iteration + 1} ---")

            response = self._provider.chat_with_tools(
                messages=self._conversation,
                tools=self._tools_schema,
                temperature=self._temperature,
            )

            if not response.tool_calls:
                final_text = response.content or ""
                self._conversation.append(
                    Message(role="assistant", content=final_text)
                )
                self._log(f"LLM final answer (tokens: {response.usage.get('total_tokens')})")
                break

            self._log(f"LLM requested {len(response.tool_calls)} tool call(s):")
            self._conversation.append(Message(
                role="assistant",
                content=response.content,
                tool_calls=response.tool_calls,
            ))

            for tc in response.tool_calls:
                self._log(f"  → {tc.name}({tc.arguments})")
                result_text = self._execute_tool(tc)
                self._log(f"    Result: {result_text[:120]}")
                self._conversation.append(Message(
                    role="tool",
                    content=result_text,
                    tool_call_id=tc.id,
                ))
        else:

            final_text = (
                "I reached the maximum number of reasoning steps "
                "without a final answer. Please rephrase your request."
            )

        if self._store:
            self._store.save(self._conversation_id, self._conversation)
            self._log(f"Saved conversation {self._conversation_id}")

        return final_text
    def _execute_tool(self , call:ToolCall)->str:
        if self._tool_instances is not None:
            tool = self._tool_instances.get(call.name)
        else:
            tool = get_tool(call.name)
        if tool is None:
            return f"Error: Tool '{call.name}' is not available."
        try:
            result=tool.execute(**call.arguments)
            if result.success:
                return result.output
            return f"Tool error: {result.error}"
        except Exception as e:
            return f"Execution error: {type(e).__name__}: {e}"
    def reset(self) -> None:
        self._conversation = [self._conversation[0]]
        
    @property
    def conversation(self) -> list[Message]:
        """Read-only view of conversation history."""
        return list(self._conversation)
    @property
    def conversation_id(self) -> str:
        """The unique ID of this conversation."""
        return self._conversation_id
    
    def _log(self, msg: str) -> None:
        if self._verbose:
            print(msg)
        