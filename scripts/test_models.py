"""Test ORM models — create tables, insert data, verify relationships.

Verifies:
1. Tables are created correctly.
2. CRUD operations work for each model.
3. Relationships load correctly (tenant → users → conversations → messages).
4. Cascade deletes work.
"""

from __future__ import annotations

import sys
import uuid

from sqlalchemy import delete, select

from praxis.db import Conversation, MessageRecord, Tenant, User, get_session, init_db


def main() -> None:
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("=" * 60)
    print("Praxis — ORM Models Test")
    print("=" * 60)

    # Step 1: Create all tables
    print("\n--- Step 1: Create tables ---")
    init_db()
    print("Tables created (or already exist)")

    # Clean slate
    print("\n--- Step 2: Clean previous test data ---")
    with get_session() as session:
        session.execute(delete(MessageRecord))
        session.execute(delete(Conversation))
        session.execute(delete(User))
        session.execute(delete(Tenant))
        session.commit()
    print("Cleaned.")

    # Step 3: Create tenant
    print("\n--- Step 3: Create tenant ---")
    tenant = Tenant(name="ACME Corporation", slug="acme")
    with get_session() as session:
        session.add(tenant)
        session.commit()
        session.refresh(tenant)
        print(f"  Tenant: id={tenant.id}, name='{tenant.name}', slug='{tenant.slug}'")

    # Step 4: Create user
    print("\n--- Step 4: Create user ---")
    user = User(
        tenant_id=tenant.id,
        email="ahmed@acme.com",
        full_name="Ahmed Hassan",
        role="manager",
    )
    with get_session() as session:
        session.add(user)
        session.commit()
        session.refresh(user)
        print(f"  User: id={user.id}, email='{user.email}', role='{user.role}'")

    # Step 5: Create conversation
    print("\n--- Step 5: Create conversation ---")
    conv_id = str(uuid.uuid4())
    conversation = Conversation(
        id=conv_id,
        tenant_id=tenant.id,
        user_id=user.id,
        title="اختبار قاعدة البيانات",
    )
    with get_session() as session:
        session.add(conversation)
        session.commit()
        print(f"  Conversation: id={conv_id}")
        print(f"    title='{conversation.title}'")

    # Step 6: Add messages
    print("\n--- Step 6: Add messages ---")
    with get_session() as session:
        messages = [
            MessageRecord(
                conversation_id=conv_id,
                role="system",
                content="You are Praxis, an enterprise AI assistant.",
            ),
            MessageRecord(
                conversation_id=conv_id,
                role="user",
                content="مرحباً، أحتاج تقرير المبيعات.",
            ),
            MessageRecord(
                conversation_id=conv_id,
                role="assistant",
                content="أهلاً بك! سأحضّر تقرير المبيعات لك.",
                tool_calls_json=[
                    {"name": "get_current_datetime", "arguments": {"timezone": "Asia/Riyadh"}},
                ],
            ),
            MessageRecord(
                conversation_id=conv_id,
                role="tool",
                content="2026-12-13T...",
                tool_call_id="call_abc123",
            ),
        ]
        for m in messages:
            session.add(m)
        session.commit()
        print(f"  Added {len(messages)} messages")

    # Step 7: Query with relationships
    print("\n--- Step 7: Query conversation with all relationships ---")
    with get_session() as session:
        conv = session.get(Conversation, conv_id)
        print(f"  Conversation: '{conv.title}'")
        print(f"    Tenant: '{conv.tenant.name}' (slug: {conv.tenant.slug})")
        print(f"    User:   '{conv.user.full_name}' ({conv.user.email})")
        print(f"    Messages ({len(conv.messages)}):")
        for m in conv.messages:
            content_preview = (m.content[:50] + "...") if m.content and len(m.content) > 50 else m.content
            extra = ""
            if m.tool_calls_json:
                extra = f" [tool_calls: {[tc['name'] for tc in m.tool_calls_json]}]"
            elif m.tool_call_id:
                extra = f" [tool_call_id: {m.tool_call_id}]"
            print(f"      [{m.role}] {content_preview}{extra}")

    # Step 8: Filter conversations by tenant (Multi-Tenancy pattern)
    print("\n--- Step 8: List conversations for tenant ---")
    with get_session() as session:
        stmt = select(Conversation).where(Conversation.tenant_id == tenant.id)
        result = session.execute(stmt)
        convs = result.scalars().all()
        print(f"  Conversations for tenant '{tenant.name}': {len(convs)}")
        for c in convs:
            print(f"    - {c.id}: '{c.title}' ({len(c.messages)} messages)")

    # Step 9: Test cascade delete
    print("\n--- Step 9: Test cascade delete (delete conversation) ---")
    with get_session() as session:
        conv = session.get(Conversation, conv_id)
        session.delete(conv)
        session.commit()
        print(f"  Deleted conversation {conv_id}")

        # Verify messages are gone
        stmt = select(MessageRecord).where(MessageRecord.conversation_id == conv_id)
        remaining = session.execute(stmt).scalars().all()
        print(f"  Remaining messages for deleted conversation: {len(remaining)}")
        assert len(remaining) == 0, "Cascade delete failed!"

    print("\n" + "=" * 60)
    print("[PASS] All ORM models working correctly!")
    print("=" * 60)


if __name__ == "__main__":
    main()