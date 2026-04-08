"""
Tests for mcp_server/tools/arxiv_search.py

Uses unittest.mock to avoid real network calls.
Edge cases covered:
- Normal search returns papers
- Empty query returns []
- Whitespace-only query returns []
- max_results clamped to 1–10
- Network / StopIteration error → returns partial results
- fetch_paper_content found / not found
"""

import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime, timezone

from mcp_server.tools.arxiv_search import search_arxiv, fetch_paper_content


def _make_arxiv_result(title="Test Paper", arxiv_id="1234.56789"):
    """Create a minimal mock arxiv.Result object."""
    result = MagicMock()
    result.title = title
    result.authors = [MagicMock(name="Author One")]
    result.authors[0].name = "Author One"
    result.summary = "Abstract text."
    result.published = datetime(2024, 1, 15, tzinfo=timezone.utc)
    result.entry_id = f"https://arxiv.org/abs/{arxiv_id}"
    result.pdf_url = f"https://arxiv.org/pdf/{arxiv_id}"
    result.categories = ["cs.CL"]
    result.primary_category = "cs.CL"
    result.updated = datetime(2024, 2, 1, tzinfo=timezone.utc)
    result.comment = None
    result.journal_ref = None
    result.doi = None
    return result


# ── search_arxiv ──────────────────────────────────────────────────────────────

class TestSearchArxiv:

    @patch("mcp_server.tools.arxiv_search.arxiv.Client")
    def test_normal_search_returns_papers(self, MockClient):
        mock_client = MockClient.return_value
        mock_client.results.return_value = [
            _make_arxiv_result("Paper One", "1111.11111"),
            _make_arxiv_result("Paper Two", "2222.22222"),
        ]
        papers = search_arxiv("attention mechanism", max_results=2)
        assert len(papers) == 2
        assert papers[0]["title"] == "Paper One"
        assert papers[0]["arxiv_id"] == "1111.11111"
        assert papers[0]["published"] == "2024-01-15"

    @patch("mcp_server.tools.arxiv_search.arxiv.Client")
    def test_empty_query_returns_empty(self, MockClient):
        papers = search_arxiv("")
        assert papers == []
        MockClient.assert_not_called()

    @patch("mcp_server.tools.arxiv_search.arxiv.Client")
    def test_whitespace_query_returns_empty(self, MockClient):
        papers = search_arxiv("   \t  ")
        assert papers == []

    @patch("mcp_server.tools.arxiv_search.arxiv.Client")
    def test_max_results_clamped_to_10(self, MockClient):
        mock_client = MockClient.return_value
        mock_client.results.return_value = []
        search_arxiv("test", max_results=50)
        # Client is called with clamped value
        MockClient.assert_called_once()
        call_kwargs = MockClient.call_args[1]
        assert call_kwargs["page_size"] <= 10

    @patch("mcp_server.tools.arxiv_search.arxiv.Client")
    def test_max_results_clamped_to_1_minimum(self, MockClient):
        mock_client = MockClient.return_value
        mock_client.results.return_value = []
        search_arxiv("test", max_results=0)
        call_kwargs = MockClient.call_args[1]
        assert call_kwargs["page_size"] >= 1

    @patch("mcp_server.tools.arxiv_search.arxiv.Client")
    def test_network_error_returns_partial(self, MockClient):
        """If an error occurs mid-iteration, return whatever was collected."""
        mock_client = MockClient.return_value
        good = _make_arxiv_result("Good Paper", "9999.99999")

        def side_effect(search):
            yield good
            raise ConnectionError("network down")

        mock_client.results.side_effect = side_effect
        papers = search_arxiv("test")
        # Should return the one good paper collected before error
        assert len(papers) == 1
        assert papers[0]["title"] == "Good Paper"

    @patch("mcp_server.tools.arxiv_search.arxiv.Client")
    def test_returns_correct_structure(self, MockClient):
        mock_client = MockClient.return_value
        mock_client.results.return_value = [_make_arxiv_result()]
        papers = search_arxiv("test")
        required_keys = {"title", "authors", "abstract", "published",
                         "arxiv_id", "pdf_url", "categories", "primary_category"}
        assert required_keys.issubset(papers[0].keys())

    @patch("mcp_server.tools.arxiv_search.arxiv.Client")
    def test_no_results_returns_empty_list(self, MockClient):
        mock_client = MockClient.return_value
        mock_client.results.return_value = []
        papers = search_arxiv("very obscure topic that returns nothing")
        assert papers == []


# ── fetch_paper_content ───────────────────────────────────────────────────────

class TestFetchPaperContent:

    @patch("mcp_server.tools.arxiv_search.arxiv.Client")
    def test_found_paper_returns_dict(self, MockClient):
        mock_client = MockClient.return_value
        mock_client.results.return_value = iter([_make_arxiv_result("Found", "1706.03762")])
        result = fetch_paper_content("1706.03762")
        assert result is not None
        assert result["title"] == "Found"
        assert result["arxiv_id"] == "1706.03762"

    @patch("mcp_server.tools.arxiv_search.arxiv.Client")
    def test_not_found_returns_none(self, MockClient):
        mock_client = MockClient.return_value
        mock_client.results.return_value = iter([])  # StopIteration
        result = fetch_paper_content("0000.00000")
        assert result is None
