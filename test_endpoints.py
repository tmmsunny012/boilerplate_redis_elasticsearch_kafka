import urllib.request
import urllib.error
import json
import time
import datetime

BASE_URL = "http://localhost:8000"

def print_result(name, passed, details=""):
    color = "\033[92m" if passed else "\033[91m"
    reset = "\033[0m"
    symbol = "✅" if passed else "❌"
    print(f"{symbol} {color}{name:<20}{reset} {details}")

def make_request(endpoint, method="GET", data=None):
    url = f"{BASE_URL}{endpoint}"
    headers = {"Content-Type": "application/json"}
    
    try:
        if data:
            json_data = json.dumps(data).encode("utf-8")
            req = urllib.request.Request(url, data=json_data, headers=headers, method=method)
        else:
            req = urllib.request.Request(url, headers=headers, method=method)
        
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode("utf-8"))
            return True, result
    except urllib.error.HTTPError as e:
        return False, f"HTTP {e.code}: {e.reason}"
    except urllib.error.URLError as e:
        return False, f"Connection Failed: {e.reason}"
    except Exception as e:
        return False, str(e)

def test_health():
    print(f"\n--- Testing Health ---")
    success, result = make_request("/health")
    
    if success:
        services = ["api", "redis", "elasticsearch", "kafka"]
        all_healthy = True
        for svc in services:
            status = result.get(svc, "missing")
            is_healthy = status == "healthy"
            if not is_healthy: all_healthy = False
            print_result(f"Service: {svc}", is_healthy, f"Status: {status}")
        return all_healthy
    else:
        print_result("Health Check", False, result)
        return False

def test_redis():
    print(f"\n--- Testing Redis ---")
    key = "test_key"
    value = f"test_value_{int(time.time())}"
    
    # Set
    success, res_set = make_request("/redis/set", "POST", {"key": key, "value": value})
    print_result("Redis Set", success, str(res_set) if success else res_set)
    
    # Get
    success, res_get = make_request(f"/redis/get/{key}", "GET")
    passed = success and res_get.get("value") == value
    print_result("Redis Get", passed, f"Got: {res_get.get('value')} Expected: {value}" if success else res_get)

def test_elasticsearch():
    print(f"\n--- Testing Elasticsearch ---")
    # Use v2 index to ensure fresh mapping for timestamp
    index = "test-products-v2"
    doc = {
        "name": "Test Item", 
        "price": 100, 
        "timestamp": datetime.datetime.now().isoformat()
    }
    
    # Index
    success, res_index = make_request(f"/elasticsearch/index/{index}", "POST", doc)
    print_result("ES Index", success, str(res_index) if success else res_index)
    
    # Search (allow brief delay for indexing)
    time.sleep(1)
    success, res_search = make_request(f"/elasticsearch/search/{index}?q=Test", "GET")
    hits = res_search.get("hits", []) if success else []
    found = any(h["_source"]["name"] == "Test Item" for h in hits)
    print_result("ES Search", found, f"Found {len(hits)} hits" if success else res_search)

def test_kafka():
    print(f"\n--- Testing Kafka ---")
    message = {"event": "test_event", "id": int(time.time())}
    
    # Produce
    success, res_produce = make_request("/kafka/produce", "POST", {"message": message})
    print_result("Kafka Produce", success, str(res_produce) if success else res_produce)
    
    # Consume
    # Note: Using short timeout to return quickly
    success, res_consume = make_request("/kafka/consume?timeout=2", "GET")
    
    # We might consume messages from previous tests, so just check if we got *anything* or if the request worked
    messages = res_consume.get("messages", []) if success else []
    
    # Check if our message is in there
    found = False
    if success:
        for msg in messages:
            if msg.get("event") == "test_event" and msg.get("id") == message["id"]:
                found = True
                break
    
    print_result("Kafka Consume", found, f"Found our message: {found}. Total msgs: {len(messages)}" if success else res_consume)

if __name__ == "__main__":
    print("🚀 Starting System Verification...")
    
    try:
        if test_health():
            test_redis()
            test_elasticsearch()
            test_kafka()
        else:
            print("\n⛔ Skipping other tests because Health Check failed.")
    except KeyboardInterrupt:
        print("\n⚠️ Test interrupted.")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
