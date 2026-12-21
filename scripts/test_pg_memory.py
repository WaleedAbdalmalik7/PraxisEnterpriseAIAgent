"""Test PostgresConversationStore — conversation persistence via PostgreSQL.

Verifies:
1. Conversations are saved to PostgreSQL (not files).
2. New agent instance loads and continues the same conversation.
3. Multi-Tenancy scoping works (tenant + user filtering).
4. The Agent works unchanged with the new store (abstraction win).
"""

from __future__ import annotations

import sys
import uuid

from praxis.agents import Agent
from praxis.db import Tenant, User, get_session, init_db
from praxis.memory import PostgresConversationStore


def main() -> None:
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("=" * 60)
    print("Praxis — PostgresConversationStore Test")
    print("=" * 60)

    # Ensure tables exist
    init_db()

    # Setup: create test tenant + user
    print("\n--- Setup: Create test tenant + user ---")
    tenant = Tenant(name="Test Corp PG", slug=f"testpg-{uuid.uuid4().hex[:8]}")
    user = User(
        email=f"test-{uuid.uuid4().hex[:8]}@test.com",
        full_name="Sara Ahmed",
        role="manager",
    )
    user.tenant = tenant  # Relationship sets the FK automatically

    with get_session() as session:
        session.add(tenant)  # Cascades to user via relationship
        session.commit()
        session.refresh(tenant)
        session.refresh(user)
    print(f"  Tenant: {tenant.name} (id={tenant.id})")
    print(f"  User:   {user.full_name} (email={user.email})")

    # Create store scoped to this tenant + user
    store = PostgresConversationStore(tenant_id=tenant.id, user_id=user.id)

    system_prompt = (
        "You are Praxis, an enterprise AI assistant. "
        "Remember details the user shares about themselves. "
        "Respond in the user's language. Be concise."
    )

    test_conv_id = f"test-pg-{uuid.uuid4().hex[:8]}"

    # --- Session 1: New conversation ---
    print("\n--- Session 1: New conversation via PostgreSQL ---")
    agent1 = Agent(
        system_prompt=system_prompt,
        store=store,
        conversation_id=test_conv_id,
        verbose=True,
    )
    response1 = agent1.run(
        "مرحباً، اسمي سارة وأعمل في قسم الموارد البشرية في Test Corp."
    )
    print(f"\nAgent 1 response:\n{response1}")

    # List conversations in PostgreSQL
    print(f"\nConversations in PostgreSQL for this user:")
    convs = store.list_conversations()
    print(f"  Count: {len(convs)}")
    for conv in convs:
        print(f"  - {conv.id}: '{conv.title}' ({conv.message_count} messages)")

    # --- Session 2: NEW agent instance, SAME conversation_id ---
    print("\n--- Session 2: Load conversation in new agent instance ---")
    agent2 = Agent(
        system_prompt=system_prompt,
        store=store,
        conversation_id=test_conv_id,  # Same ID
        verbose=True,
    )
    response2 = agent2.run(
        "ما اسمي وأين أعمل؟ استخدم ما تعرفه عني من المحادثة السابقة."
    )
    print(f"\nAgent 2 response:\n{response2}")

    # Verification
    print("\n" + "=" * 60)
    print("Verification:")
    print("=" * 60)
    print(f"Session 1 told agent: 'اسمي سارة وأعمل في قسم الموارد البشرية...'")
    print(f"Session 2 asked:      'ما اسمي وأين أعمل؟'")
    print(f"Agent 2 responded:    {response2}")

    if "سارة" in response2:
        print("\n[PASS] Agent remembered context via PostgreSQL!")
    else:
        print("\n[CHECK] Review the response.")

    # --- Security test: cross-tenant access should fail ---
    print("\n--- Security: Cross-tenant access test ---")
    other_tenant = Tenant(name="Other Corp", slug=f"other-{uuid.uuid4().hex[:8]}")
    other_user = User(
        email=f"other-{uuid.uuid4().hex[:8]}@other.com",
        full_name="Other User",
    )
    other_user.tenant = other_tenant
    with get_session() as session:
        session.add(other_tenant)
        session.commit()
        session.refresh(other_tenant)
        session.refresh(other_user)

    # Store from OTHER tenant tries to access our conversation
    other_store = PostgresConversationStore(
        tenant_id=other_tenant.id, user_id=other_user.id
    )
    try:
        other_store.load(test_conv_id)
        print("  [FAIL] Cross-tenant access was allowed!")
    except PermissionError as e:
        print(f"  [PASS] Cross-tenant access blocked: PermissionError raised")

    # Cleanup: cascade delete removes everything
    print("\n--- Cleanup ---")
    with get_session() as session:
        t1 = session.get(Tenant, tenant.id)
        if t1:
            session.delete(t1)  # Cascade: user + conversations + messages
        t2 = session.get(Tenant, other_tenant.id)
        if t2:
            session.delete(t2)
        session.commit()
        print("  Deleted test tenants (cascade cleaned users + conversations)")


if __name__ == "__main__":
    main()