"""Create sample tables and populate with test data.

Tables (prefixed with 'sample_' to separate from production):
- sample_products: product catalog
- sample_sales: monthly sales per product

Some products intentionally have sales drops >20% for testing.

Run: uv run python scripts/seed_sample_data.py
"""

from __future__ import annotations

import sys
from datetime import date

from sqlalchemy import text

from praxis.db import get_session


def main() -> None:
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("=" * 60)
    print("Praxis — Seed Sample Data")
    print("=" * 60)

    with get_session() as session:
        # Clean slate
        print("\nDropping existing sample tables...")
        session.execute(text("DROP TABLE IF EXISTS sample_sales CASCADE"))
        session.execute(text("DROP TABLE IF EXISTS sample_products CASCADE"))
        session.commit()

        # Create tables
        print("Creating sample_products table...")
        session.execute(text("""
            CREATE TABLE sample_products (
                id SERIAL PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                category VARCHAR(100) NOT NULL,
                unit_price NUMERIC(10, 2) NOT NULL
            )
        """))

        print("Creating sample_sales table...")
        session.execute(text("""
            CREATE TABLE sample_sales (
                id SERIAL PRIMARY KEY,
                product_id INTEGER REFERENCES sample_products(id) ON DELETE CASCADE,
                month DATE NOT NULL,
                quantity INTEGER NOT NULL,
                revenue NUMERIC(12, 2) NOT NULL
            )
        """))
        session.commit()

        # Insert products
        print("\nInserting products...")
        products = [
            ("Laptop Pro", "Electronics", 1200.00),
            ("Wireless Mouse", "Electronics", 35.00),
            ("Office Chair", "Furniture", 250.00),
            ("Standing Desk", "Furniture", 450.00),
            ("Notebook", "Stationery", 5.00),
            ("Pen Pack", "Stationery", 12.00),
        ]
        for name, category, price in products:
            session.execute(
                text("INSERT INTO sample_products (name, category, unit_price) VALUES (:n, :c, :p)"),
                {"n": name, "c": category, "p": price},
            )
        session.commit()

        # Get product IDs
        result = session.execute(text("SELECT id, name FROM sample_products ORDER BY id"))
        product_map = {row[1]: row[0] for row in result}

        # Insert sales: October + November 2025
        print("Inserting sales data (Oct + Nov 2025)...")
        sales_data = [
            # October 2025
            ("Laptop Pro", date(2025, 10, 1), 100, 120000.00),
            ("Wireless Mouse", date(2025, 10, 1), 200, 7000.00),
            ("Office Chair", date(2025, 10, 1), 50, 12500.00),
            ("Standing Desk", date(2025, 10, 1), 30, 13500.00),
            ("Notebook", date(2025, 10, 1), 500, 2500.00),
            ("Pen Pack", date(2025, 10, 1), 300, 3600.00),
            # November 2025 — some drops >20% for testing
            ("Laptop Pro", date(2025, 11, 1), 95, 114000.00),     # -5%
            ("Wireless Mouse", date(2025, 11, 1), 150, 5250.00),  # -25% <--
            ("Office Chair", date(2025, 11, 1), 45, 11250.00),    # -10%
            ("Standing Desk", date(2025, 11, 1), 20, 9000.00),    # -33% <--
            ("Notebook", date(2025, 11, 1), 600, 3000.00),        # +20%
            ("Pen Pack", date(2025, 11, 1), 280, 3360.00),        # -6.7%
        ]
        for product_name, month, qty, revenue in sales_data:
            pid = product_map[product_name]
            session.execute(
                text("INSERT INTO sample_sales (product_id, month, quantity, revenue) VALUES (:pid, :m, :q, :r)"),
                {"pid": pid, "m": month, "q": qty, "r": revenue},
            )
        session.commit()

    # Verify
    with get_session() as session:
        result = session.execute(text("SELECT COUNT(*) FROM sample_products"))
        prod_count = result.scalar()
        result = session.execute(text("SELECT COUNT(*) FROM sample_sales"))
        sales_count = result.scalar()

    print(f"\n{'=' * 60}")
    print(f"Sample data ready!")
    print(f"  Products:      {prod_count}")
    print(f"  Sales records: {sales_count}")
    print(f"{'=' * 60}")
    print(f"\nProducts with >20% sales drop (Oct -> Nov):")
    print(f"  - Wireless Mouse: 200 -> 150 (-25%)")
    print(f"  - Standing Desk:  30 -> 20 (-33%)")


if __name__ == "__main__":
    main()