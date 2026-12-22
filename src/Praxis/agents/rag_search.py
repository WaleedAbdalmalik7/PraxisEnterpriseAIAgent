# from __future__ import annotations

# from pathlib import Path
# from typing import Any

# from praxis.rag import VectorStore
# from praxis.tools.base import Tool, ToolResult


# class RAGSearchTool(Tool):

#     name = "rag_search"
#     description = (
#         "Search company documents (policies, guides, manuals) for relevant "
#         "information. Use this when the user asks about company policies, "
#         "procedures, benefits, or any information that might be in internal "
#         "documents. Returns the most relevant text passages with their "
#         "source file names."
#     )

#     def __init__(self, collection_name: str = "praxis_test") -> None:
#         self._store = VectorStore(collection_name)


#     def parameters_schema(self) -> dict[str, Any]:
#         return {
#             "type": "object",
#             "properties": {
#                 "query": {
#                     "type": "string",
#                     "description": (
#                         "The search query — a question or topic to find "
#                         "in the documents. Use the user's language."
#                     ),
#                 }
#             },
#             "required": ["query"],
#             "additionalProperties": False,
#         }


#     def execute(self, *, query: str) -> ToolResult:
#         try:
#             results = self._store.search(query, top_k=4)

#             if not results:
#                 return ToolResult(
#                     success=True,
#                     output=(
#                         "No relevant documents found for this query. "
#                         "The information may not exist in the ingested documents."
#                     ),
#                     raw_data={"query": query, "result_count": 0},
#                 )

#             parts = []
#             for i, r in enumerate(results, 1):
#                 source_name = Path(r.source).name if r.source != "unknown" else "unknown"
#                 parts.append(
#                     f"[Source {i}: {source_name}]\n"
#                     f"{r.text}"
#                 )

#             return ToolResult(
#                 success=True,
#                 output="\n\n---\n\n".join(parts),
#                 raw_data={
#                     "query": query,
#                     "result_count": len(results),
#                     "sources": [r.source for r in results],
#                     "scores": [r.score for r in results],
#                 },
#             )
#         except Exception as e:
#             return ToolResult(
#                 success=False,
#                 output="",
#                 error=f"{type(e).__name__}: {e}",
#             )