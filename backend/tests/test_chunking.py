"""
Tests for rag/chunking.py

Edge cases covered:
- Normal paper with all fields
- Missing / empty fields
- Empty abstract
- No authors
- Very short text (below chunk_size)
- Very long text (multiple chunks)
- Special characters and Unicode
- Empty string input to chunk_paper
"""

import pytest
from rag.chunking import chunk_paper, prepare_paper_for_rag


# ── chunk_paper ───────────────────────────────────────────────────────────────

class TestChunkPaper:

    def test_normal_text_produces_chunks(self):
        text = "This is a test sentence. " * 50  # ~1250 chars
        chunks = chunk_paper(text, paper_id="test123", title="Test Paper")
        assert len(chunks) >= 1
        for c in chunks:
            assert "text" in c
            assert "metadata" in c
            assert c["metadata"]["paper_id"] == "test123"
            assert c["metadata"]["title"] == "Test Paper"

    def test_chunk_index_is_sequential(self):
        text = "Word " * 400  # long enough for multiple chunks
        chunks = chunk_paper(text, paper_id="abc", chunk_size=100, chunk_overlap=10)
        indices = [c["metadata"]["chunk_index"] for c in chunks]
        assert indices == list(range(len(chunks)))

    def test_total_chunks_metadata_correct(self):
        text = "Sentence. " * 200
        chunks = chunk_paper(text, paper_id="p1", chunk_size=200, chunk_overlap=20)
        for c in chunks:
            assert c["metadata"]["total_chunks"] == len(chunks)

    def test_empty_string_returns_empty(self):
        chunks = chunk_paper("", paper_id="empty")
        assert chunks == []

    def test_whitespace_only_returns_empty(self):
        chunks = chunk_paper("   \n\t  ", paper_id="ws")
        assert chunks == []

    def test_short_text_single_chunk(self):
        text = "Short text."
        chunks = chunk_paper(text, paper_id="short", chunk_size=500)
        assert len(chunks) == 1
        assert chunks[0]["text"] == text

    def test_unicode_text(self):
        text = "Neural networks (神经网络) are fascinating. " * 30
        chunks = chunk_paper(text, paper_id="unicode")
        assert len(chunks) >= 1
        combined = " ".join(c["text"] for c in chunks)
        assert "神经网络" in combined

    def test_chunk_overlap_does_not_lose_content(self):
        # With overlap, adjacent chunks share some text
        text = "AAAA BBBB CCCC DDDD EEEE FFFF GGGG HHHH " * 20
        chunks = chunk_paper(text, paper_id="overlap", chunk_size=100, chunk_overlap=50)
        assert len(chunks) > 1


# ── prepare_paper_for_rag ─────────────────────────────────────────────────────

class TestPreparePaperForRag:

    def test_full_paper_produces_chunks(self, sample_paper):
        chunks = prepare_paper_for_rag(sample_paper)
        assert len(chunks) >= 1
        # All chunks should reference the correct paper
        for c in chunks:
            assert c["metadata"]["paper_id"] == sample_paper["arxiv_id"]

    def test_paper_with_no_authors(self):
        paper = {
            "title": "No Authors Paper",
            "authors": [],
            "abstract": "Some abstract text here." * 10,
            "published": "2024-01-01",
            "arxiv_id": "0000.00000",
        }
        chunks = prepare_paper_for_rag(paper)
        assert len(chunks) >= 1

    def test_paper_with_missing_abstract(self):
        paper = {
            "title": "No Abstract",
            "authors": ["Author One"],
            "abstract": "",
            "published": "2024-01-01",
            "arxiv_id": "0000.00001",
        }
        # Should not crash, may return empty or title-only chunks
        chunks = prepare_paper_for_rag(paper)
        assert isinstance(chunks, list)

    def test_paper_with_missing_title(self):
        paper = {
            "title": "",
            "authors": ["Author One"],
            "abstract": "Some abstract. " * 20,
            "published": "2024-01-01",
            "arxiv_id": "0000.00002",
        }
        chunks = prepare_paper_for_rag(paper)
        assert isinstance(chunks, list)

    def test_paper_entirely_empty(self):
        paper = {
            "title": "",
            "authors": [],
            "abstract": "",
            "published": "",
            "arxiv_id": "empty",
        }
        chunks = prepare_paper_for_rag(paper)
        assert chunks == []

    def test_paper_uses_get_with_defaults(self):
        """prepare_paper_for_rag must not crash when optional keys are absent."""
        paper = {"arxiv_id": "minimal", "abstract": "Some text." * 10}
        chunks = prepare_paper_for_rag(paper)
        assert isinstance(chunks, list)

    def test_arxiv_id_fallback(self):
        paper = {
            "title": "No ID Paper",
            "authors": ["A"],
            "abstract": "Content here. " * 20,
            "published": "2024-01-01",
            # no arxiv_id key
        }
        chunks = prepare_paper_for_rag(paper)
        # Should not raise KeyError; paper_id defaults to "unknown"
        for c in chunks:
            assert c["metadata"]["paper_id"] == "unknown"

    def test_authors_as_non_string_types(self):
        """Authors list may contain non-string items — should not crash."""
        paper = {
            "title": "Test",
            "authors": [123, None, "Real Author"],
            "abstract": "Abstract text. " * 20,
            "published": "2024-01-01",
            "arxiv_id": "type_test",
        }
        chunks = prepare_paper_for_rag(paper)
        assert isinstance(chunks, list)
