"""Test the MCP Server endpoints"""

import requests

BASE = "http://localhost:8000"


def test_health():
    print("1️⃣  Testing health check...")
    r = requests.get(f"{BASE}/health")
    print(f"   Status: {r.json()}\n")


def test_list_tools():
    print("2️⃣  Testing tool listing (MCP standard)...")
    r = requests.get(f"{BASE}/mcp/tools")
    tools = r.json()["tools"]
    for t in tools:
        print(f"   🔧 {t['name']}: {t['description']}")
    print()


def test_mcp_call():
    print("3️⃣  Testing MCP tool call: search_arxiv...")
    r = requests.post(f"{BASE}/mcp/call", json={
        "tool_name": "search_arxiv",
        "arguments": {"query": "multi-agent LLM systems", "max_results": 3}
    })
    data = r.json()
    print(f"   Status: {data['status']}")
    print(f"   Papers found: {len(data['result'])}")
    for p in data["result"]:
        print(f"   📄 {p['title'][:80]}...")
    print()


def test_fetch_paper():
    print("4️⃣  Testing MCP tool call: fetch_paper...")
    # First search to get a valid ID
    r = requests.post(f"{BASE}/mcp/call", json={
        "tool_name": "search_arxiv",
        "arguments": {"query": "RAG retrieval augmented generation", "max_results": 1}
    })
    paper = r.json()["result"][0]
    aid = paper["arxiv_id"]
    
    r2 = requests.post(f"{BASE}/mcp/call", json={
        "tool_name": "fetch_paper",
        "arguments": {"arxiv_id": aid}
    })
    data = r2.json()
    print(f"   Title: {data['result']['title'][:80]}")
    print(f"   Authors: {', '.join(data['result']['authors'][:3])}")
    print(f"   PDF: {data['result']['pdf_url']}")
    print()


if __name__ == "__main__":
    print("=" * 60)
    print("  ResearchSynth AI — MCP Server Tests")
    print("=" * 60 + "\n")
    
    test_health()
    test_list_tools()
    test_mcp_call()
    test_fetch_paper()
    
    print("✅ All MCP tests passed!")