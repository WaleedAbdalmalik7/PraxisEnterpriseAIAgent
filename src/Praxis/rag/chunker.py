from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from praxis.core.config import get_settings


@dataclass
class Chunk:
    text : set
    source : str
    chunk_index : int
    metadata : dict


class TextChunker:
    SEPARATORS: list[str] = [
        "\n\n\n",  
        "\n\n",    
        "\n",      
        ". ",      
        "؟ ",     
        "! ",      
        " ",       
    ]
    
    def __init__(
        self,
        chunk_size: int | None = None,
        chunk_overlap: int | None = None,
    ) -> None:
        settings = get_settings()
        self._chunk_size = chunk_size or settings.rag_chunk_size
        self._overlap = chunk_overlap or settings.rag_chunk_overlap
        
    def split(
        self,
        text: str,
        source: str,
        metadata: dict | None = None
    ) -> list[Chunk]:
        
        meta = metadata or {}
        raw_chunks=self._recursive_split(text, self.SEPARATORS)
        merged = self._merge_with_overlap(raw_chunks)
        
        return [
            Chunk(
                text=piece.strip(),
                source=source,
                chunk_index=i,
                metadata={**meta, "char_count": len(piece)},
            )
            for i, piece in enumerate(merged)
            if piece.strip()
        ]

    def _recursive_split(self, text: str, separators: list[str]) -> list[str]:
        if len(text) <= self._chunk_size:
            return [text]
        for i, sep in enumerate(separators):
            if sep not in text:
                continue
            parts = text.split(sep)
            if len(parts) == 1:
                continue
            result = []
            for part in parts:
                if len(part) <= self._chunk_size:
                    result.append(part)
                else:
                    result.extend(self._recursive_split(part, separators[i + 1:]))
            return result
        return [
            text[i:i + self._chunk_size]
            for i in range(0, len(text), self._chunk_size)
        ]


    def _merge_with_overlap(self, pieces: list[str]) -> list[str]:
        
        if not pieces:
            return []

        chunks = []
        current = ""
        overlap_buffer = ""

        for piece in pieces:
            candidate = current + piece if current else piece

            if len(candidate) <= self._chunk_size:
                current = candidate
            else:
                # Current chunk is full — save it
                if current:
                    chunks.append(current)
                # Start new chunk with overlap from previous
                if self._overlap > 0 and len(current) > 0:
                    overlap_buffer = current[-self._overlap:]
                    current = overlap_buffer + piece
                else:
                    current = piece

                # If even a single piece is too long, hard-split it
                while len(current) > self._chunk_size:
                    chunks.append(current[:self._chunk_size])
                    start = self._chunk_size - self._overlap if self._overlap > 0 else self._chunk_size
                    current = current[start:]

        if current:
            chunks.append(current)

        return chunks