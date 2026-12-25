from __future__ import annotations

import threading
from pathlib import Path
from typing import Any

from praxis.rag import VectorStore
from praxis.tools.base import Tool, ToolResult

from contextvars import ContextVar
_stores: dict[str, VectorStore] = {}
_store_lock = threading.Lock()


def _get_store(collection_name: str) -> VectorStore:
    if collection_name not in _stores:
        with _store_lock:
            if collection_name not in _stores:  # double-checked locking
                _stores[collection_name] = VectorStore(collection_name)
    return _stores[collection_name]



MAX_TOP_K = 8
DEFAULT_TOP_K = 4

_last_search_results:ContextVar[list[dict[str,Any]]]=ContextVar(
    'rag_last_search_results',
    default=[]
)

def get_last_search_results() -> list[dict[str, Any]]:
    return _last_search_results.get()

class RAGSearchTool(Tool):
    """يبحث في المستندات الداخلية المفهرسة ويعيد مقاطع مرقمة قابلة للاستشهاد."""

    name: str = "rag_search"
    description: str = (
        "ابحث في قاعدة معرفة الشركة (سياسات، إجراءات، مستندات HR وتقنية). "
        "تُرجع مقاطع مرقّمة [1], [2], ... مع اسم المستند المصدر لكل مقطع. "
        "استخدم هذه الأرقام للاستشهاد في إجابتك."
    )
    parameters: dict[str, Any] = {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "استعلام البحث بلغة طبيعية، بجميع الكلمات المفتاحية المهمة.",
            },
            "top_k": {
                "type": "integer",
                "description": "عدد النتائج المطلوبة. افتراضي 4، أقصى 8.",
            },
        },
        "required": ["query"],
    }

    def __init__(self, collection_name: str = "praxis_test") -> None:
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

    def execute(self, *, query: str, top_k: int | None = None, **_: Any) -> ToolResult:
        try:
            # --- 1) التحقق من المدخلات ---
            query = (query or "").strip()
            if not query:
                return ToolResult(
                    success=False,
                    output="",
                    error="query is required and must not be empty.",
                )
            try:
                k = DEFAULT_TOP_K if top_k is None else int(top_k)
            except (TypeError, ValueError):
                k = DEFAULT_TOP_K
            k = max(1, min(k, MAX_TOP_K))

            _last_search_results.set([])

            store = _get_store(self._collection_name)
            results = store.search(query, top_k=k)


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
            search_results_data: list[dict[str, Any]] = []

            for i, r in enumerate(results, 1):
                source_name = Path(r.source).name if r.source != "unknown" else "unknown"
                chunk_index = r.metadata.get("chunk_index") if hasattr(r, "metadata") and r.metadata else None

                
                search_results_data.append({
                    "index": i,
                    "source_name": source_name,
                    "chunk_index": chunk_index,
                    "score": r.score,  # ← score حقيقي من VectorStore!
                })

                chunk_label = f" (مقطع {chunk_index})" if chunk_index is not None else ""
                parts.append(
                    f"[{i}] المصدر: {source_name}{chunk_label}\n"
                    f"{r.text}"
                )

            # ← حفظ في ContextVar (معزول لكل طلب async)
            _last_search_results.set(search_results_data)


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