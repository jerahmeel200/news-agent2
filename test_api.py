"""
Simple test script for the AI News Agent API
Run this after starting the server to test the endpoints
"""

import requests
import json

# Base URL - change this to your deployment URL for production
BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("Testing /health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}\n")
    return response.status_code == 200

def test_get_news():
    """Test getting news"""
    print("Testing /api/news endpoint...")
    payload = {
        "category": "technology",
        "page_size": 5
    }
    response = requests.post(f"{BASE_URL}/api/news", json=payload)
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Total articles: {data.get('total', 0)}")
    print(f"Articles returned: {len(data.get('articles', []))}")
    if data.get('articles'):
        print(f"First article: {data['articles'][0]['title']}")
    print()
    return response.status_code == 200

def test_get_summary():
    """Test getting news summary"""
    print("Testing /api/news/summary endpoint...")
    payload = {
        "category": "technology",
        "page_size": 5
    }
    response = requests.post(f"{BASE_URL}/api/news/summary", json=payload)
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Summary length: {len(data.get('summary', ''))} characters")
    print(f"Articles count: {data.get('articles_count', 0)}")
    print(f"Summary preview: {data.get('summary', '')[:200]}...")
    print()
    return response.status_code == 200

def test_telex_endpoint():
    """Test telex.im endpoint"""
    print("Testing /api/telex endpoint...")
    test_messages = [
        "get me latest tech news",
        "summarize technology news",
        "news about artificial intelligence"
    ]
    
    for message in test_messages:
        print(f"Testing message: '{message}'")
        payload = {
            "message": message,
            "user_id": "test_user",
            "chat_id": "test_chat"
        }
        response = requests.post(f"{BASE_URL}/api/telex", json=payload)
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Success: {data.get('success', False)}")
        if data.get('response'):
            print(f"Response preview: {data['response'][:150]}...")
        print()
    
    return response.status_code == 200

if __name__ == "__main__":
    print("=" * 50)
    print("AI News Agent API Test Script")
    print("=" * 50)
    print()
    
    try:
        # Test all endpoints
        tests = [
            ("Health Check", test_health),
            ("Get News", test_get_news),
            ("Get Summary", test_get_summary),
            ("Telex Endpoint", test_telex_endpoint),
        ]
        
        results = []
        for name, test_func in tests:
            try:
                result = test_func()
                results.append((name, result))
            except Exception as e:
                print(f"Error testing {name}: {e}\n")
                results.append((name, False))
        
        # Print summary
        print("=" * 50)
        print("Test Summary")
        print("=" * 50)
        for name, result in results:
            status = "✓ PASS" if result else "✗ FAIL"
            print(f"{name}: {status}")
        
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the API.")
        print("Make sure the server is running: uvicorn main:app --reload")
    except Exception as e:
        print(f"Error: {e}")


