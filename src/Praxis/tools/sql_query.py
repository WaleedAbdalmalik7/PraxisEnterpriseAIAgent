from __future__ import annotations
import sqlparse
from praxis.db import get_session
from praxis.tools.base import Tool,ToolResult
from sqlalchemy import text
_FORBIDDEN_KEYWORDS = frozenset({
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE",
    "TRUNCATE", "GRANT", "REVOKE", "MERGE", "CALL", "EXEC", "EXECUTE",
    "INTO", 
})

class SQLQueryTool(Tool):
    name="sql_query"
    description = (
        "Execute a read-only SQL SELECT query against the database. "
        "Returns results as a formatted text table. "
        "Only SELECT and WITH (CTE) statements are allowed — "
        "INSERT/UPDATE/DELETE/DROP are rejected. "
        "Use LIMIT to keep results manageable."
    )

    MAX_ROWS = 50


    def parameters_schema(self)->dict:
        return{
            "type":"object",
            "properties":{
                "query":{
                    "type":"string",
                    "description": "The SQL SELECT query to execute.",
                }
            },
            "required": ["query"],
            "additionalProperties": False,
        }
    def execute(self,*,query:str)->ToolResult:
        if not self._is_safe_select(query):
            return ToolResult(
                success=False,
                output="",
                error=(
                    "Query rejected: only read-only SELECT/WITH statements "
                    "are allowed. DML (INSERT/UPDATE/DELETE) and DDL "
                    "(CREATE/DROP/ALTER) are forbidden."
                ),
            )
        try:
            with get_session() as session:
                result=session.execute(text(query))
                columns=list(result.keys())
                rows=result.fetchmany(self.MAX_ROWS)
                truncated=len(rows)==self.MAX_ROWS
            output = self._format_results(columns,rows,truncated)
            return ToolResult(
                success=True,
                output=output,
                raw_data={
                    "row_count": len(rows),
                    "truncated": truncated,
                    "columns": columns,
                },
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"{type(e).__name__}: {e}",
            )
    def _is_safe_select(self,query:str)->bool:
        q =query.strip().rstrip(";").strip()

        if not q:
            return False
        if ";" in q:
            return False

        q_upper=q.upper()

        if not (q_upper.startswith("SELECT") or q_upper.startswith("WITH")):
            return False
        parsed=sqlparse.parse(q)

        if len(parsed)!=1:
            return False
        for token in parsed[0].flatten():
            if token.ttype is sqlparse.tokens.Keyword:
                if token.value.upper() in _FORBIDDEN_KEYWORDS:
                    return False
        return True
    def _format_results(
            self,
            columns:list[str],
            rows:list,
            truncated:bool,
            )->str:
        if not rows:
            return "Query returned 0 rows."
        widths = [len(str(col)) for col in columns]
        for row in rows:
            for i,val in enumerate(row):
                val_str=str(val) if val is not None else "NULL"
                widths[i] = max(widths[i], len(val_str))
        lines=[]
        header=" | ".join(
            str(col).ljust(widths[i]) for i, col in enumerate(columns)
        )
        separator = "-+-".join("-" * w for w in widths)
        lines.append(header)
        lines.append(separator)
        for row in rows:
            line = " | ".join(
                (str(val) if val is not None else "NULL").ljust(widths[i])
                for i, val in enumerate(row)
            )
            lines.append(line)

        result = "\n".join(lines)
        if truncated:
            result += f"\n\n(Showing first {self.MAX_ROWS} rows — more may exist.)"
        return result