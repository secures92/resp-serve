import requests
import json
from pprint import pprint

BASE_URL = "http://127.0.0.1:5000"

def test_health():
    print("Testing /health...")
    try:
        r = requests.get(f"{BASE_URL}/health")
        print(f"Status: {r.status_code}")
        print(r.json())
    except Exception as e:
        print(f"Health check failed: {e}")

def test_search():
    print("\nTesting /search (Arxiv)...")
    payload = {
        "query": "large language models",
        "source": "arxiv",
        "limit": 1
    }
    try:
        r = requests.post(f"{BASE_URL}/search", json=payload)
        print(f"Status: {r.status_code}")
        if r.status_code == 200:
            data = r.json()
            print(f"Papers found: {data.get('count')}")
            if data.get('results', {}).get('arxiv'):
                 pprint(data['results']['arxiv'][0])
        else:
            print(r.text)
    except Exception as e:
        print(f"Search failed: {e}")

if __name__ == "__main__":
    test_health()
    test_search()
