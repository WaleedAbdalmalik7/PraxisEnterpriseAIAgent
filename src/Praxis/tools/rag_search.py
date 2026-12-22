# from __future__ import annotations

# import threading
# from typing import Any

# from praxis.rag.vector_store import VectorStore
# from praxis.tools.base import Tool, ToolResult

# MAX_TOP_K = 8            
# DEFAULT_TOP_K = 4       
# MAX_CHUNK_CHARS = 1200 

# class RAGSearchTool(Tool):
#     """يبحث في المستندات الداخلية المفهرسة ويعيد مقاطع مرقّمة قابلة للاستشهاد."""
#     name: str = "rag_search"
#     description: str = (
#         "ابحث في قاعدة معرفة الشركة (سياسات، إجراءات، مستندات HR وتقنية). "
#         "تُرجع مقاطع مرقّمة [1], [2], ... مع اسم المستند المصدر لكل مقطع. "
#         "استخدم هذه الأرقام للاستشهاد في إجابتك."
#     )
#     def parameters_schema(self) -> dict[str, Any]:
#         return {
#             "type": "object",
#             "properties": {
#                 "query": {
#                     "type": "string",
#                     "description": "استعلام البحث بلغة طبيعية، بجميع الكلمات المفتاحية المهمة.",
#                 },
#                 "top_k": {
#                     "type": "integer",
#                     "description": "عدد النتائج المطلوبة. افتراضي 4، أقصى 8.",
#                 },
#             },
#             "required": ["query"],
#             "additionalProperties": False,
#         }

#     _store: VectorStore | None = None
#     _init_lock = threading.Lock()



#     def _get_store(self) -> VectorStore:
#         if RAGSearchTool._store is None:
#             with RAGSearchTool._init_lock:
#                 if RAGSearchTool._store is None:
#                     RAGSearchTool._store = VectorStore(collection_name="praxis_test")
#         return RAGSearchTool._store

#     @staticmethod
#     def _normalize_hits(results: list[Any]) -> list[dict[str, Any]]:
#         hits: list[dict[str, Any]] = []
#         for item in results:
#             if isinstance(item, dict):
#                 text = item.get("text") or item.get("content") or item.get("document") or ""
#                 metadata = item.get("metadata") or {}
#             else:
#                 text = (
#                     getattr(item, "text", None)
#                     or getattr(item, "content", None)
#                     or getattr(item, "document", None)
#                     or ""
#                 )
#                 metadata = getattr(item, "metadata", None) or {}
#             hits.append({"text": str(text), "metadata": dict(metadata or {})})
#         return hits

#     @staticmethod
#     def _source_label(metadata: dict[str, Any]) -> str:
#         """استخراج اسم المصدر بأي مفتاح خزّنه الـ chunker في 7a."""
#         source = (
#             metadata.get("source")
#             or metadata.get("filename")
#             or metadata.get("file_path")
#             or metadata.get("document")
#             or "غير معروف"
#         )
#         chunk_index = metadata.get("chunk_index")
#         if chunk_index is not None:
#             return f"{source} (مقطع {chunk_index})"
#         return str(source)

#     async def execute(self, query: str = "", top_k: int | None = None, **_: Any) -> ToolResult:
#         query = (query or "").strip()
#         if not query:
#             return ToolResult(
#                 success=False,
#                 output="",
#                 error="البارامتر query مطلوب وغير فارغ.",
#             )

#         try:
#             k = DEFAULT_TOP_K if top_k is None else int(top_k)
#         except (TypeError, ValueError):
#             k = DEFAULT_TOP_K          
#         k = max(1, min(k, MAX_TOP_K))  

        
#         try:
#             raw_results = self._get_store().search(query=query, top_k=k)
#         except Exception as exc:  
#             return ToolResult(
#                 success=False,
#                 output="",
#                 error=f"فشل البحث في قاعدة المعرفة: {exc}",
#             )

        
#         hits = self._normalize_hits(raw_results)
#         if not hits or not any(h["text"].strip() for h in hits):
#             return ToolResult(
#                 success=True,
#                 output=(
#                     "لا توجد مقاطع ذات صلة بهذا الاستعلام في قاعدة المعرفة. "
#                     "لا تخترع إجابة — أخبر المستخدم أنه لا توجد معلومات موثقة."
#                 ),
#             )

#         blocks: list[str] = []
#         for i, hit in enumerate(hits, start=1):
#             content = hit["text"].strip()
#             if len(content) > MAX_CHUNK_CHARS:
#                 content = content[:MAX_CHUNK_CHARS].rstrip() + " …[مقتطع]"
#             blocks.append(
#                 f"[{i}] المصدر: {RAGSearchTool._source_label(hit['metadata'])}\n"
#                 f"المحتوى: {content}"
#             )

#         return ToolResult(success=True, output="\n\n".join(blocks))


"""
rag_search — RAG retrieval tool over the company knowledge base (7b).

Searches the ingested documents (7a: ChromaDB + local embeddings) and
returns the most relevant passages with their source file names.

Consolidated in 7b: this is the single canonical rag_search tool,
living in the tools layer. VectorStore construction is lazy and cached
per collection, so importing the tools package never triggers an
embedding-model load.
"""

from __future__ import annotations

import threading
from pathlib import Path
from typing import Any

from praxis.rag import VectorStore
from praxis.tools.base import Tool, ToolResult

# بناء VectorStore يحمّل موديل الـ embedding (ثوانٍ) — لذا نبنيه مرة
# واحدة لكل collection ونشاركه بين كل الأدوات والوكلاء
_stores: dict[str, VectorStore] = {}
_store_lock = threading.Lock()


def _get_store(collection_name: str) -> VectorStore:
    if collection_name not in _stores:
        with _store_lock:
            if collection_name not in _stores:  # double-checked locking
                _stores[collection_name] = VectorStore(collection_name)
    return _stores[collection_name]


class RAGSearchTool(Tool):

    name = "rag_search"
    description = (
        "Search company documents (policies, guides, manuals) for relevant "
        "information. Use this when the user asks about company policies, "
        "procedures, benefits, or any information that might be in internal "
        "documents. Returns the most relevant text passages with their "
        "source file names."
    )

    def __init__(self, collection_name: str = "praxis_test") -> None:
        # كسول: لا نبني المتجر هنا — فقط عند أول execute
        self._collection_name = collection_name

    def parameters_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": (
                        "The search query — a question or topic to find "
                        "in the documents. Use the user's language."
                    ),
                }
            },
            "required": ["query"],
            "additionalProperties": False,
        }

    def execute(self, *, query: str) -> ToolResult:
        try:
            query = (query or "").strip()
            if not query:
                return ToolResult(
                    success=False,
                    output="",
                    error="query is required and must not be empty.",
                )

            results = _get_store(self._collection_name).search(query, top_k=4)

            if not results:
                return ToolResult(
                    success=True,
                    output=(
                        "No relevant documents found for this query. "
                        "The information may not exist in the ingested documents."
                    ),
                    raw_data={"query": query, "result_count": 0},
                )

            parts = []
            for i, r in enumerate(results, 1):
                source_name = Path(r.source).name if r.source != "unknown" else "unknown"
                parts.append(
                    f"[Source {i}: {source_name}]\n"
                    f"{r.text}"
                )

            return ToolResult(
                success=True,
                output="\n\n---\n\n".join(parts),
                raw_data={
                    "query": query,
                    "result_count": len(results),
                    "sources": [r.source for r in results],
                    "scores": [r.score for r in results],
                },
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"{type(e).__name__}: {e}",
            )