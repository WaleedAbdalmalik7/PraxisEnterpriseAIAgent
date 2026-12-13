"""Test conversation persistence across agent instances.

Verifies:
1. Conversation is saved to disk after run().
2. New agent instance (same conversation_id) loads and continues.
3. The agent remembers context from previous turns.

Scenario:
- Session 1: Tell the agent your name and workplace.
- Session 2: NEW agent instance, SAME conversation_id.
            Ask "What is my name?" — agent should remember.
"""

from __future__ import annotations

import sys
from pathlib import Path

from praxis.agents import Agent
from praxis.memory import FileConversationStore


def main() -> None:
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("=" * 60)
    print("Praxis — Memory & Persistence Test")
    print("=" * 60)

    # Setup: file-based store
    storage_dir = Path("data/conversations")
    store = FileConversationStore(storage_dir)

    system_prompt = (
        "You are Praxis, an enterprise AI assistant. "
        "Remember details the user shares about themselves. "
        "Respond in the user's language. Be concise."
    )

    # Clean slate: delete if a previous test left it
    test_conv_id = "test-memory-001"
    if store.exists(test_conv_id):
        store.delete(test_conv_id)

    # --- Session 1: New conversation ---
    print("\n--- Session 1: Creating new conversation ---")
    agent1 = Agent(
        system_prompt=system_prompt,
        store=store,
        conversation_id=test_conv_id,
        verbose=True,
    )

    response1 = agent1.run(
        "مرحباً، اسمي أحمد وأعمل في شركة ACME كمدير مبيعات."
    )
    print(f"\nAgent 1 response:\n{response1}")
    print(f"\nConversation ID: {agent1.conversation_id}")

    # Verify file was saved
    saved_file = storage_dir / f"{test_conv_id}.json"
    print(f"\nSaved file exists: {saved_file.exists()}")
    print(f"Saved file path:   {saved_file}")

    # List conversations
    print(f"\nConversations in store: {len(store.list_conversations())}")
    for conv in store.list_conversations():
        print(f"  - ID: {conv.id}")
        print(f"    Title: '{conv.title}'")
        print(f"    Messages: {conv.message_count}")
        print(f"    Updated: {conv.updated_at}")

    # --- Session 2: NEW agent instance, SAME conversation_id ---
    print("\n--- Session 2: Loading existing conversation in new instance ---")
    agent2 = Agent(
        system_prompt=system_prompt,
        store=store,
        conversation_id=test_conv_id,  # Same ID!
        verbose=True,
    )

    response2 = agent2.run(
        "ما اسمي وأين أعمل؟ لا تخمن — استخدم ما تعرفه عني من المحادثة السابقة."
    )
    print(f"\nAgent 2 response:\n{response2}")

    # Verification
    print("\n" + "=" * 60)
    print("Verification:")
    print("=" * 60)
    print(f"Session 1 told agent: 'اسمي أحمد وأعمل في شركة ACME كمدير مبيعات'")
    print(f"Session 2 asked:      'ما اسمي وأين أعمل؟'")
    print(f"Agent 2 responded:    {response2}")

    if "أحمد" in response2 and "ACME" in response2:
        print("\n[PASS] Agent remembered context across instances!")
    else:
        print("\n[CHECK] Review the response — agent may not have remembered.")


if __name__ == "__main__":
    main()