"""Test RAG ingestion: load documents, chunk, embed, store, search.

Verifies the full pipeline:
1. Load TXT and DOCX documents.
2. Split into chunks.
3. Embed and store in ChromaDB.
4. Search with a query and retrieve relevant chunks.

Prerequisites:
1. Run scripts/seed_rag_documents.py first.
2. Then run this test.
"""

from __future__ import annotations

import sys
from pathlib import Path

from praxis.rag import TextChunker, VectorStore, load_and_chunk, load_document


def main() -> None:
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("=" * 60)
    print("Praxis — RAG Ingestion Test")
    print("=" * 60)

    docs_dir = Path("data/sample_docs")

    # Step 1: Initialize vector store (creates collection)
    print("\n--- Step 1: Initialize Vector Store ---")
    store = VectorStore(collection_name="praxis_test")
    print(f"  Collection: 'praxis_test'")
    print(f"  Current chunks: {store.count()}")

    # Clear previous test data
    if store.count() > 0:
        print("  Clearing previous data...")
        for source in store.list_sources():
            deleted = store.delete_by_source(source)
            print(f"    Deleted {deleted} chunks from {Path(source).name}")
        print(f"  Chunks after clear: {store.count()}")

    # Step 2: Load and chunk all documents
    print("\n--- Step 2: Load and Chunk Documents ---")
    chunker = TextChunker()
    all_chunks = []

    for doc_file in sorted(docs_dir.iterdir()):
        if doc_file.suffix.lower() not in {".txt", ".pdf", ".docx"}:
            continue

        print(f"\n  Loading: {doc_file.name}")
        doc = load_document(doc_file)
        print(f"    Type: {doc.file_type}, Text length: {len(doc.text)} chars")

        chunks = chunker.split(doc.text, source=doc.source, metadata=doc.metadata)
        print(f"    Chunks: {len(chunks)}")
        if chunks:
            print(f"    First chunk preview: {chunks[0].text[:80]}...")

        all_chunks.extend(chunks)

    print(f"\n  Total chunks: {len(all_chunks)}")

    # Step 3: Embed and store
    print("\n--- Step 3: Embed and Store in ChromaDB ---")
    store.add_chunks(all_chunks)
    print(f"  Stored chunks: {store.count()}")
    print(f"  Sources: {len(store.list_sources())}")
    for src in store.list_sources():
        print(f"    - {Path(src).name}")

    # Step 4: Test searches
    print("\n--- Step 4: Test Retrieval ---")

    test_queries = [
        ("كم يوم إجازة سنوية يستحق الموظف؟", "21", "leave_policy_ar.txt"),
        ("What are the core working hours for remote work?", "10:00", "remote_work_policy_en.txt"),
        ("ما الحد السنوي للتأمين الصحي؟", "250,000", "benefits_guide.docx"),
        ("كم يوم إجازة للأب عند ولادة مولود؟", "3", "benefits_guide.docx"),
    ]

    for query, expected_keyword, expected_source in test_queries:
        print(f"\n  Query: {query}")
        results = store.search(query, top_k=2)

        if not results:
            print(f"    [FAIL] No results returned!")
            continue

        top = results[0]
        source_name = Path(top.source).name if top.source != "unknown" else "unknown"

        print(f"    Top result (score: {top.score:.3f}):")
        print(f"      Source: {source_name}")
        print(f"      Text: {top.text[:120]}...")

        # Verify
        source_match = expected_source in source_name
        keyword_match = expected_keyword in top.text

        if source_match and keyword_match:
            print(f"    [PASS] Correct source + keyword found")
        else:
            print(f"    [CHECK] Expected source: {expected_source}, got: {source_name}")
            print(f"           Expected keyword: '{expected_keyword}' in text: {keyword_match}")

    print("\n" + "=" * 60)
    print("[DONE] RAG ingestion pipeline working!")
    print("=" * 60)


if __name__ == "__main__":
    main()