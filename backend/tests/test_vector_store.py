"""
Tests for rag/vector_store.py

Uses a temporary ChromaDB collection so production data is untouched.
Edge cases covered:
- Add and search chunks
- Empty collection search returns []
- get_stats on empty and populated store
- add_paper_chunks with missing metadata keys
- clear() resets collection
- Duplicate upsert doesn't create duplicates
"""

import pytest
import uuid
from unittest.mock import patch, MagicMock
from rag.vector_store import ResearchVectorStore
from rag.chunking import prepare_paper_for_rag


@pytest.fixture
def temp_store(tmp_path):
    """Create a ResearchVectorStore with a unique temp collection per test."""
    collection_name = f"test_{uuid.uuid4().hex[:8]}"
    with patch("rag.vector_store.CHROMA_PERSIST_DIR", str(tmp_path)):
        store = ResearchVectorStore(collection_name=collection_name)
        yield store
        try:
            store.client.delete_collection(collection_name)
        except Exception:
            pass


@pytest.fixture
def sample_chunks():
    return [
        {
            "text": "The Transformer architecture relies entirely on attention mechanisms.",
            "metadata": {"paper_id": "1706.03762", "title": "Attention", "chunk_index": 0, "total_chunks": 2},
        },
        {
            "text": "Multi-head attention allows the model to attend to different positions.",
            "metadata": {"paper_id": "1706.03762", "title": "Attention", "chunk_index": 1, "total_chunks": 2},
        },
    ]


class TestResearchVectorStore:

    def test_empty_store_search_returns_empty(self, temp_store):
        results = temp_store.search("attention mechanism")
        assert results == []

    def test_empty_store_stats(self, temp_store):
        stats = temp_store.get_stats()
        assert stats["total_chunks"] == 0
        assert stats["unique_papers"] == 0
        assert stats["paper_ids"] == []

    def test_add_chunks_and_count(self, temp_store, sample_chunks):
        count = temp_store.add_paper_chunks(sample_chunks)
        assert count == 2
        assert temp_store.collection.count() == 2

    def test_search_returns_results(self, temp_store, sample_chunks):
        temp_store.add_paper_chunks(sample_chunks)
        results = temp_store.search("attention mechanism", n_results=2)
        assert len(results) > 0
        assert "text" in results[0]
        assert "metadata" in results[0]
        assert "distance" in results[0]

    def test_get_stats_after_add(self, temp_store, sample_chunks):
        temp_store.add_paper_chunks(sample_chunks)
        stats = temp_store.get_stats()
        assert stats["total_chunks"] == 2
        assert stats["unique_papers"] == 1
        assert "1706.03762" in stats["paper_ids"]

    def test_add_empty_list_returns_zero(self, temp_store):
        count = temp_store.add_paper_chunks([])
        assert count == 0

    def test_upsert_is_idempotent(self, temp_store, sample_chunks):
        """Adding the same chunks twice should not create duplicates."""
        temp_store.add_paper_chunks(sample_chunks)
        temp_store.add_paper_chunks(sample_chunks)
        assert temp_store.collection.count() == 2  # still 2, not 4

    def test_chunk_missing_metadata_keys(self, temp_store):
        """Chunks with missing metadata keys should not crash."""
        chunks = [{"text": "Some text about AI", "metadata": {}}]
        count = temp_store.add_paper_chunks(chunks)
        assert count == 1

    def test_clear_resets_collection(self, temp_store, sample_chunks):
        temp_store.add_paper_chunks(sample_chunks)
        assert temp_store.collection.count() == 2
        temp_store.clear()
        assert temp_store.collection.count() == 0

    def test_search_n_results_capped_by_collection_size(self, temp_store, sample_chunks):
        temp_store.add_paper_chunks(sample_chunks)
        # Ask for 10 but only 2 exist — should return ≤2 without error
        results = temp_store.search("attention", n_results=10)
        assert len(results) <= 2

    def test_multiple_papers_unique_ids(self, temp_store):
        paper1_chunks = [
            {"text": "Paper one text.", "metadata": {"paper_id": "p1", "chunk_index": 0, "title": "P1", "total_chunks": 1}},
        ]
        paper2_chunks = [
            {"text": "Paper two text.", "metadata": {"paper_id": "p2", "chunk_index": 0, "title": "P2", "total_chunks": 1}},
        ]
        temp_store.add_paper_chunks(paper1_chunks)
        temp_store.add_paper_chunks(paper2_chunks)
        stats = temp_store.get_stats()
        assert stats["unique_papers"] == 2

    def test_get_paper_ids_no_duplicates(self, temp_store):
        # Same paper, multiple chunks
        chunks = [
            {"text": f"Chunk {i}", "metadata": {"paper_id": "same_paper", "chunk_index": i, "title": "T", "total_chunks": 5}}
            for i in range(5)
        ]
        temp_store.add_paper_chunks(chunks)
        paper_ids = temp_store.get_paper_ids()
        assert len(paper_ids) == 1
        assert paper_ids[0] == "same_paper"
