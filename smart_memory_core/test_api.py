import requests
import json
import time

API_URL = "http://localhost:8080"
API_KEY = "sk-test-super-secret-key"

def print_separator(title):
    print(f"\n{'='*50}")
    print(f" {title}")
    print(f"{'='*50}")

def test_unauthorized():
    print_separator("TEST 1: Unauthorized Access (No API Key)")
    payload = {"csv_data": "dummy,csv,data\n1,2,3"}
    try:
        response = requests.post(f"{API_URL}/api/ingest", json=payload)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the API. Is the Docker container running?")

def test_ingest():
    print_separator("TEST 2: Ingest Data (With Valid API Key)")
    headers = {"Authorization": f"Bearer {API_KEY}"}
    payload = {
        "csv_data": "id,name,role\n1,Alice,Admin\n2,Bob,User"
    }
    response = requests.post(f"{API_URL}/api/ingest", json=payload, headers=headers)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_search():
    print_separator("TEST 3: Search Data (With Valid API Key)")
    headers = {"Authorization": f"Bearer {API_KEY}"}
    payload = {
        "query": "Find Admins",
        "partition_id": "node_1234"
    }
    response = requests.post(f"{API_URL}/api/search", json=payload, headers=headers)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

if __name__ == "__main__":
    print("Waiting a few seconds to ensure the API server is fully booted...")
    time.sleep(2)
    
    test_unauthorized()
    test_ingest()
    test_search()
    
    print("\nTests Complete!")
