"""
Citation Formatter — ResearchSynth AI
======================================
Converts arXiv paper metadata into properly formatted citations.

Supported styles:
  - APA 7th edition
  - IEEE
  - MLA 9th edition

Usage:
    from utils.citations import format_citations

    papers = [{"title": "...", "authors": ["A. Smith"], "year": "2023", "arxiv_id": "2301.00001"}]
    apa_refs = format_citations(papers, style="apa")
"""


def _truncate_authors(authors: list[str], style: str, max_authors: int = 6) -> str:
    """Handle author truncation per citation style rules."""
    if not authors:
        return "Unknown Author"

    if style == "apa":
        if len(authors) > max_authors:
            listed = authors[:max_authors]
            formatted = [_apa_author(a) for a in listed]
            return ", ".join(formatted) + ", ... " + _apa_author(authors[-1])
        return ", ".join(_apa_author(a) for a in authors)

    elif style == "ieee":
        if len(authors) > 3:
            return _ieee_author(authors[0]) + " et al."
        return ", ".join(_ieee_author(a) for a in authors)

    elif style == "mla":
        if len(authors) == 1:
            return _mla_author(authors[0])
        elif len(authors) == 2:
            return _mla_author(authors[0]) + ", and " + authors[1]
        else:
            return _mla_author(authors[0]) + ", et al."

    return ", ".join(authors)


def _apa_author(name: str) -> str:
    """Convert 'First Last' to 'Last, F.' (APA format)."""
    parts = name.strip().split()
    if len(parts) >= 2:
        last = parts[-1]
        initials = " ".join(p[0] + "." for p in parts[:-1])
        return f"{last}, {initials}"
    return name


def _ieee_author(name: str) -> str:
    """Convert 'First Last' to 'F. Last' (IEEE format)."""
    parts = name.strip().split()
    if len(parts) >= 2:
        initials = ". ".join(p[0] for p in parts[:-1]) + "."
        return f"{initials} {parts[-1]}"
    return name


def _mla_author(name: str) -> str:
    """Convert 'First Last' to 'Last, First' (MLA format)."""
    parts = name.strip().split()
    if len(parts) >= 2:
        return f"{parts[-1]}, {' '.join(parts[:-1])}"
    return name


def _extract_year(paper: dict) -> str:
    published = paper.get("published", "") or paper.get("year", "")
    if published and len(published) >= 4:
        return published[:4]
    return "n.d."


def format_apa(paper: dict, index: int = None) -> str:
    """
    APA 7th edition format:
    Authors (Year). Title. arXiv preprint arXiv:XXXX.XXXXX. URL
    """
    authors = _truncate_authors(paper.get("authors", []), "apa")
    year = _extract_year(paper)
    title = paper.get("title", "Untitled").strip()
    arxiv_id = paper.get("arxiv_id", "")
    url = paper.get("pdf_url", f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else "")

    citation = f"{authors} ({year}). {title}."
    if arxiv_id:
        citation += f" *arXiv preprint* arXiv:{arxiv_id}."
    if url:
        citation += f" {url}"
    return citation


def format_ieee(paper: dict, index: int = 1) -> str:
    """
    IEEE format:
    [N] Authors, "Title," arXiv:XXXX.XXXXX, Year.
    """
    authors = _truncate_authors(paper.get("authors", []), "ieee")
    year = _extract_year(paper)
    title = paper.get("title", "Untitled").strip()
    arxiv_id = paper.get("arxiv_id", "")

    citation = f'[{index}] {authors}, "{title},"'
    if arxiv_id:
        citation += f" arXiv:{arxiv_id},"
    citation += f" {year}."
    return citation


def format_mla(paper: dict, index: int = None) -> str:
    """
    MLA 9th edition format:
    Authors. "Title." arXiv, Year, arXiv:XXXX.XXXXX.
    """
    authors = _truncate_authors(paper.get("authors", []), "mla")
    year = _extract_year(paper)
    title = paper.get("title", "Untitled").strip()
    arxiv_id = paper.get("arxiv_id", "")

    citation = f'{authors}. "{title}." arXiv, {year}'
    if arxiv_id:
        citation += f", arXiv:{arxiv_id}"
    citation += "."
    return citation


FORMATTERS = {
    "apa":  format_apa,
    "ieee": format_ieee,
    "mla":  format_mla,
}


def format_citations(papers: list[dict], style: str = "apa") -> list[str]:
    """
    Format a list of paper dicts as citations.

    Args:
        papers: List of paper metadata dicts (from arXiv search)
        style:  "apa" | "ieee" | "mla"

    Returns:
        List of formatted citation strings
    """
    style = style.lower()
    if style not in FORMATTERS:
        raise ValueError(f"Unknown citation style '{style}'. Choose from: {list(FORMATTERS)}")

    formatter = FORMATTERS[style]
    return [formatter(paper, i + 1) for i, paper in enumerate(papers)]


def build_references_section(papers: list[dict], style: str = "apa") -> str:
    """Return a full 'References' section string."""
    citations = format_citations(papers, style)
    header = "References" if style in ("apa", "mla") else "References"
    lines = [header, "=" * len(header), ""]
    lines.extend(citations)
    return "\n".join(lines)
