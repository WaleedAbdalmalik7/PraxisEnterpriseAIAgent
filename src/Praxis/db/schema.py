from __future__ import annotations

from sqlalchemy import inspect

from praxis.db.engine import _get_engine

def get_schema_description()-> str:
    inspector=inspect(_get_engine())
    lines=[]
    for table_name in sorted(inspector.get_table_names()):
        columns = inspector.get_columns(table_name)
        lines.append(f"TABLE: {table_name}")
        for col in columns:
            nullable = "NULL" if col.get("nullable", True) else "NOT NULL"
            lines.append(f"  - {col['name']} {col['type']} {nullable}")
            
        fks= inspector.get_foreign_keys(table_name)
        for fk in fks:
            referred = fk.get("referred_table")
            cols = fk.get("constrained_columns", [])
            ref_cols = fk.get("referred_columns", [])
            lines.append(f"  FK: {cols} -> {referred}.{ref_cols}")
        lines.append("")
    return "\n".join(lines)