import requests
import time

time.sleep(3)  # Wait for server

try:
    response = requests.post(
        "http://127.0.0.1:8001/query",
        json={"question": "What is SIP?", "use_cache": False, "user_id": "test"},
        timeout=30
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Answer: {result.get('answer', '')}")
        print(f"Contexts found: {len(result.get('contexts', []))}")
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Exception: {e}")
