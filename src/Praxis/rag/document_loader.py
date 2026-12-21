from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from praxis.rag.chunker import Chunk


@dataclass
class LoadedDocument:

    source: str        
    text: str         
    file_type: str     
    metadata: dict = field(default_factory=dict)


def load_document(file_path: str | Path) -> LoadedDocument:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    suffix = path.suffix.lower()
    if suffix == ".txt":
        return _load_txt(path)
    if suffix == ".pdf":
        return _load_pdf(path)
    if suffix == ".docx":
        return _load_docx(path)
    raise ValueError(f"Unsupported file type: {suffix}")


def _load_txt(path: Path) -> LoadedDocument:
    text = path.read_text(encoding="utf-8")
    return LoadedDocument(
        source=str(path),
        text=text,
        file_type="txt",
        metadata={"filename": path.name},
    )


def _load_pdf(path: Path) -> LoadedDocument:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    pages = []
    for i, page in enumerate(reader.pages):
        page_text = page.extract_text() or ""
        pages.append(page_text)

    full_text = "\n\f\n".join(pages)  

    return LoadedDocument(
        source=str(path),
        text=full_text,
        file_type="pdf",
        metadata={
            "filename": path.name,
            "page_count": len(reader.pages),
        },
    )


def _load_docx(path: Path) -> LoadedDocument:

    from docx import Document

    doc = Document(str(path))
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    full_text = "\n\n".join(paragraphs)

    return LoadedDocument(
        source=str(path),
        text=full_text,
        file_type="docx",
        metadata={
            "filename": path.name,
            "paragraph_count": len(paragraphs),
        },
    )


def load_and_chunk(
    file_path: str | Path,
    chunker=None,
) -> list[Chunk]:

    if chunker is None:
        from praxis.rag.chunker import TextChunker
        chunker = TextChunker()

    doc = load_document(file_path)
    return chunker.split(doc.text, source=doc.source, metadata=doc.metadata)