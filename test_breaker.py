import requests
import time
from concurrent.futures import ThreadPoolExecutor

BASE_URL = "http://localhost:8000"

def test_header():
    "Verify X-Student-ID header is present"
    resp = requests.get(f"{BASE_URL}/")
    header = resp.headers.get("X-Student-ID")
    print(f" Header found: X-Student-ID = {header}")
    return header is not None

def make_request(i):
    "Single request to LLM endpoint"
    try:
        resp = requests.post(
            f"{BASE_URL}/ask-llm",
            params={"prompt": f"Test {i}"},
            timeout=10
        )
        return resp.json()
    except Exception as e:
        return {"error": str(e)}

def simulate_crash():
  
    print("\n=== Sending 10 rapid requests ===")
    
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(make_request, i) for i in range(10)]
        for i, future in enumerate(futures):
            result = future.result()
            status = result.get('status', result.get('error', 'unknown'))
            print(f"Request {i+1}: {status}")
            time.sleep(0.1)  # Small delay
    
    # Check circuit state
    health = requests.get(f"{BASE_URL}/health").json()
    print(f"\n Circuit state: {health.get('circuit_state')}")

def show_fallback_working():
    print("\n=== Testing after circuit opens ===")
    for i in range(3):
        start = time.time()
        result = make_request(i)
        elapsed = time.time() - start
        status = result.get('status', 'error')
        print(f"Request {i+1}: {status} (took {elapsed:.2f}s)")
        if status == 'fallback':
            print(f"Fallback data: {result.get('data', {}).get('answer')[:50]}")

if __name__ == "__main__":
    print("Testing StudySync Circuit Breaker")
    test_header()
    
    input("\nPress Enter to simulate LLM crashing...")
    simulate_crash()
    
    input("\nPress Enter to see fallback in action...")
    show_fallback_working()