"""Test PostgreSQL connection and basic operations.

Verifies:
1. Engine connects to the database.
2. Session factory works.
3. Can execute raw SQL (CREATE, INSERT, SELECT, DROP).
"""

from __future__ import annotations

import sys
from datetime import datetime, timezone

from sqlalchemy import text

from praxis.core.config import get_settings
from praxis.db import get_session


def main() -> None:
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("=" * 60)
    print("Praxis — PostgreSQL Connection Test")
    print("=" * 60)

    settings = get_settings()
    # Mask password in output
    safe_url = settings.database_url.replace(
        "praxis_dev_password", "***"
    ) if "praxis_dev_password" in settings.database_url else settings.database_url
    print(f"\nDatabase URL: {safe_url}")

    # Test 1: Connection + version
    print("\n--- Test 1: Connection ---")
    with get_session() as session:
        result = session.execute(text("SELECT version();"))
        version = result.scalar()
        print(f"PostgreSQL version: {version}")

    # Test 2: Create a temporary table
    print("\n--- Test 2: Create test table ---")
    with get_session() as session:
        session.execute(text(
            """
            CREATE TABLE IF NOT EXISTS connection_test (
                id SERIAL PRIMARY KEY,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT NOW()
            )
            """
        ))
        session.commit()
        print("Table 'connection_test' created")

    # Test 3: Insert and select
    print("\n--- Test 3: Insert and select ---")
    test_message = f"Praxis test at {datetime.now(timezone.utc).isoformat()}"
    with get_session() as session:
        session.execute(
            text("INSERT INTO connection_test (message) VALUES (:msg)"),
            {"msg": test_message},
        )
        session.commit()

        result = session.execute(
            text("SELECT id, message, created_at FROM connection_test ORDER BY id DESC LIMIT 1")
        )
        row = result.fetchone()
        print(f"Inserted row: id={row[0]}")
        print(f"  message:    {row[1]}")
        print(f"  created_at: {row[2]}")

    # Test 4: Cleanup
    print("\n--- Test 4: Cleanup ---")
    with get_session() as session:
        session.execute(text("DROP TABLE IF EXISTS connection_test"))
        session.commit()
        print("Test table dropped")

    print("\n" + "=" * 60)
    print("[PASS] PostgreSQL connection fully working!")


if __name__ == "__main__":
    main()