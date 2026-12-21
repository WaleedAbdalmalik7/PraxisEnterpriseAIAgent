from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

from praxis.core.config import get_settings
from praxis.rag.embeddings import get_embeddings


@dataclass
class SearchResult:
    text: str
    source: str
    score: float         
    metadata: dict


@lru_cache
def _get_chroma_client():
    
    import chromadb

    settings = get_settings()
    db_path = Path(settings.rag_vector_db_dir)
    db_path.mkdir(parents=True, exist_ok=True)

    return chromadb.PersistentClient(path=str(db_path))


class VectorStore:
    def __init__(self, collection_name: str = "praxis_documents") -> None:
        
        self._client = _get_chroma_client()
        self._embeddings = get_embeddings()

        self._collection = self._client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},  
        )

    def add_chunks(
        self,
        chunks: list, 
        ids: list[str] | None = None,
    ) -> None:

        if not chunks:
            return

        texts = [c.text for c in chunks]
        sources = [c.source for c in chunks]
        metadatas = [
            {
                "source": c.source,
                "chunk_index": c.chunk_index,
                **c.metadata,
            }
            for c in chunks
        ]

        if ids is None:
            import hashlib
            ids = []
            for c in chunks:
                source_hash = hashlib.md5(c.source.encode()).hexdigest()[:8]
                ids.append(f"{source_hash}_{c.chunk_index}")

        vectors = self._embeddings.embed_texts(texts)

        self._collection.add(
            ids=ids,
            embeddings=vectors,
            documents=texts,
            metadatas=metadatas,
        )

    def search(self, query: str, top_k: int | None = None) -> list[SearchResult]:

        settings = get_settings()
        k = top_k or settings.rag_top_k

        
        query_vector = self._embeddings.embed_query(query)

        
        results = self._collection.query(
            query_embeddings=[query_vector],
            n_results=k,
            include=["documents", "metadatas", "distances"],
        )

       
        search_results = []
        if not results["documents"] or not results["documents"][0]:
            return search_results

        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        for doc, meta, dist in zip(documents, metadatas, distances):
            score = 1.0 - dist if dist <= 1.0 else 0.0

            search_results.append(SearchResult(
                text=doc,
                source=meta.get("source", "unknown"),
                score=score,
                metadata=meta,
            ))

        return search_results

    def delete_by_source(self, source: str) -> int:

        existing = self._collection.get(where={"source": source})
        count = len(existing.get("ids", []))

        if count > 0:
            self._collection.delete(ids=existing["ids"])

        return count

    def count(self) -> int:

        return self._collection.count()

    def list_sources(self) -> list[str]:

        all_data = self._collection.get(include=["metadatas"])
        sources = set()
        for meta in all_data.get("metadatas", []):
            if "source" in meta:
                sources.add(meta["source"])
        return sorted(sources)