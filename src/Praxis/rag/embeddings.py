from __future__ import annotations

from functools import lru_cache
from typing import Any

from praxis.core.config import get_settings

@lru_cache
def _load_model():
    from sentence_transformers import SentenceTransformer
    settings = get_settings()
    return SentenceTransformer(settings.rag_embedding_model)


class EmbeddingsProvider:
    def __init__(self) -> None:
        self._model = _load_model()

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
       
        if not texts:
            return []
        vectors = self._model.encode(
            texts,
            convert_to_numpy=True,
            show_progress_bar=False,
            normalize_embeddings=True,  
        )
        return vectors.tolist()
    def embed_query(self, text: str) -> list[float]:
        return self.embed_texts([text])[0]
    def get_dimension(self) -> int:
        return self._model.get_sentence_embedding_dimension()


_embeddings_instance : EmbeddingsProvider | None =None

def get_embeddings() -> EmbeddingsProvider:

    global _embeddings_instance
    if _embeddings_instance is None:
        _embeddings_instance = EmbeddingsProvider()
    return _embeddings_instance