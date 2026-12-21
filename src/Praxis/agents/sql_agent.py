from __future__ import annotations

from praxis.agents.base import Agent
from praxis.db.schema import get_schema_description
from praxis.tools.sql_query import SQLQueryTool

class SQLAgent(Agent):
    def __init__(
    self,
    verbose: bool = False,
    conversation_id: str | None = None,
    store=None,
) -> None:
        schema = get_schema_description()
        system_prompt = f"""You are Praxis SQL Agent, specialized in database analysis.

            YOUR JOB:
            1. Understand the user's data question.
            2. Write a SQL SELECT query to answer it.
            3. Call the sql_query tool to execute it.
            4. Analyze the returned results.
            5. Answer in the user's language (Arabic or English) with clear numbers.

            DATABASE SCHEMA:
            {schema}

            RULES:
            - Write ONLY SELECT queries. Never INSERT/UPDATE/DELETE/DROP.
            - Use LIMIT when appropriate to keep results manageable.
            - Match column names EXACTLY as in the schema above.
            - If a query fails, read the error message, fix the query, and retry.
            - Present results with tables, percentages, and comparisons when relevant.
            - If the data doesn't answer the question, say so clearly.

            EXAMPLES:
            - "كم عدد المنتجات في كل فئة؟"
            -> SELECT category, COUNT(*) FROM sample_products GROUP BY category
            - "ما المنتجات التي انخفضت مبيعاتها بين شهرين؟"
            -> Self-join sample_sales on product_id, compare quantities across months.
            """

        super().__init__(
            system_prompt=system_prompt,
            tools=[SQLQueryTool()],  # Focused: only SQL
            verbose=verbose,
            conversation_id=conversation_id,
            store=store,
        )
