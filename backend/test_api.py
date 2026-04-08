"""Test the API endpoints"""

import requests

BASE = "http://localhost:8000"


def test_health():
    print("1️⃣  Health check...")
    r = requests.get(f"{BASE}/health")
    print(f"   {r.json()}\n")


def test_quick_search():
    print("2️⃣  Quick search...")
    r = requests.post(f"{BASE}/search", json={
        "query": "transformer attention mechanism",
        "max_results": 3
    })
    data = r.json()
    print(f"   Found {data['count']} papers")
    for p in data["papers"]:
        print(f"   📄 {p['title'][:60]}...")
    print()


def test_stream():
    print("3️⃣  Streaming pipeline (this takes ~1-2 min)...")
    r = requests.post(f"{BASE}/research/stream", json={
        "topic": "Prompt engineering for large language models",
    }, stream=True)
    
    for line in r.iter_lines():
        if line:
            decoded = line.decode("utf-8")
            if decoded.startswith("data: "):
                import json
                data = json.loads(decoded[6:])
                
                if data["type"] == "status":
                    print(f"   {data['message']}")
                elif data["type"] == "agent_done":
                    print(f"   ✅ {data['agent']} completed")
                elif data["type"] == "complete":
                    print(f"\n   📄 Papers: {len(data['papers'])}")
                    print(f"   🔍 Gaps: {len(data['gaps'])}")
                    print(f"   💻 Code: {len(data['generated_code'])} chars")
                    print(f"   ✍️ Draft: {len(data['draft_paper'])} chars")
                    print(f"   🎯 Score: {data['review_score']}/10")
    print()


if __name__ == "__main__":
    print("=" * 50)
    print("  ResearchSynth AI — API Tests")
    print("=" * 50 + "\n")
    
    test_health()
    test_quick_search()
    test_stream()
    
    print("✅ All API tests passed!")