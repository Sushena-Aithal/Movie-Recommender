import urllib.request
import urllib.error
import json
import time

base_url = "http://127.0.0.1:8000"

print("Waiting 12 seconds for uvicorn to load ML models into RAM...")
time.sleep(12)

endpoints = [
    {"name": "Health Check", "url": f"{base_url}/health"},
    {"name": "Movie Search", "url": f"{base_url}/movies/search?q=Toy+Story"},
    {"name": "Get Movie ID=1", "url": f"{base_url}/movies/1"},
    {"name": "Content Recs (Movie 1)", "url": f"{base_url}/recommend/content/1"},
    {"name": "CF Recs (User 1)", "url": f"{base_url}/recommend/user/1"},
    {"name": "Hybrid Recs (User 1, Context Movie 1)", "url": f"{base_url}/recommend/user/1?movie_id=1"}
]

for ep in endpoints:
    print(f"\n--- Testing {ep['name']} ---")
    url = ep['url'].replace(" ", "%20")
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            print(f"Status Code: {response.getcode()}")
            print("Snippet:")
            print(json.dumps(data, indent=2)[:300] + "...")
    except urllib.error.HTTPError as e:
        print(f"HTTP Error {e.code}: {e.read().decode()}")
    except Exception as e:
        print(f"Error: {e}")
