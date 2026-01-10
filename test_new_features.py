# test_new_features.py
"""
Test script for MindClone v2.0 new features
"""

import requests
import json
import time

BASE_URL = "http://127.0.0.1:8001"

def test_health():
    """Test basic health check"""
    print("\n🔍 Testing Health Check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
    return response.status_code == 200

def test_conversation_creation():
    """Test conversation session creation"""
    print("\n🔍 Testing Conversation Creation...")
    response = requests.post(
        f"{BASE_URL}/query/conversations/create",
        params={"user_id": "test_user"}
    )
    print(f"   Status: {response.status_code}")
    data = response.json()
    print(f"   Session ID: {data.get('session_id')}")
    return data.get('session_id')

def test_conversation_query(session_id):
    """Test query with conversation context"""
    print("\n🔍 Testing Conversation Query...")
    
    # First question
    response1 = requests.post(
        f"{BASE_URL}/query/",
        json={
            "question": "What is Python?",
            "session_id": session_id,
            "include_conversation_context": True,
            "user_id": "test_user"
        }
    )
    print(f"   Question 1 Status: {response1.status_code}")
    if response1.status_code == 200:
        data1 = response1.json()
        print(f"   Answer Preview: {data1.get('answer', '')[:100]}...")
        print(f"   Confidence: {data1.get('confidence_score', 'N/A')}")
        print(f"   Citations: {len(data1.get('citations', []))}")
    
    # Follow-up question (should use context)
    time.sleep(1)
    response2 = requests.post(
        f"{BASE_URL}/query/",
        json={
            "question": "Tell me more about its features",
            "session_id": session_id,
            "include_conversation_context": True,
            "user_id": "test_user"
        }
    )
    print(f"   Question 2 Status: {response2.status_code}")
    if response2.status_code == 200:
        data2 = response2.json()
        print(f"   Answer Preview: {data2.get('answer', '')[:100]}...")

def test_conversation_stats():
    """Test conversation statistics"""
    print("\n🔍 Testing Conversation Stats...")
    response = requests.get(f"{BASE_URL}/query/conversations/stats")
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        stats = response.json()
        print(f"   Active Sessions: {stats.get('active_sessions')}")
        print(f"   Total Messages: {stats.get('total_messages')}")
        print(f"   Unique Users: {stats.get('unique_users')}")

def test_analytics():
    """Test analytics endpoints"""
    print("\n🔍 Testing Analytics...")
    
    # Overview
    response = requests.get(f"{BASE_URL}/analytics/")
    print(f"   Analytics Overview Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        overview = data.get('overview', {})
        print(f"   Total Queries: {overview.get('total_queries')}")
        print(f"   Active Conversations: {overview.get('active_conversations')}")
    
    # Sources
    response = requests.get(f"{BASE_URL}/analytics/sources")
    print(f"   Sources Analytics Status: {response.status_code}")
    
    # Users
    response = requests.get(f"{BASE_URL}/analytics/users")
    print(f"   User Analytics Status: {response.status_code}")

def test_ingest_with_metadata():
    """Test ingesting content with metadata"""
    print("\n🔍 Testing Ingest with Metadata...")
    response = requests.post(
        f"{BASE_URL}/ingest/",
        json={
            "text": "Python is a high-level programming language known for its simplicity and readability.",
            "source": "test-programming",
            "metadata": {
                "category": "programming",
                "difficulty": "beginner",
                "tags": ["python", "programming"],
                "created_date": "2026-01-10"
            }
        }
    )
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"   Chunks Added: {data.get('chunks_added', 0)}")

def test_confidence_scores():
    """Test confidence scoring in responses"""
    print("\n🔍 Testing Confidence Scores...")
    response = requests.post(
        f"{BASE_URL}/query/",
        json={
            "question": "What is Python?",
            "user_id": "test_user"
        }
    )
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"   Confidence Score: {data.get('confidence_score', 'N/A')}")
        citations = data.get('citations', [])
        print(f"   Number of Citations: {len(citations)}")
        if citations:
            print(f"   First Citation Source: {citations[0].get('source')}")
            print(f"   First Citation Distance: {citations[0].get('distance')}")

def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("🚀 MindClone v2.0 - Feature Test Suite")
    print("=" * 60)
    
    try:
        # Basic health check
        if not test_health():
            print("\n❌ Server not running! Start with:")
            print("   python -m uvicorn backendnew.app.main:app --host 127.0.0.1 --port 8001")
            return
        
        # Test ingestion with metadata
        test_ingest_with_metadata()
        
        # Test confidence scores and citations
        test_confidence_scores()
        
        # Test conversations
        session_id = test_conversation_creation()
        if session_id:
            test_conversation_query(session_id)
            test_conversation_stats()
        
        # Test analytics
        test_analytics()
        
        print("\n" + "=" * 60)
        print("✅ All Tests Completed!")
        print("=" * 60)
        print("\n📚 Check the API docs at: http://127.0.0.1:8001/docs")
        print("📊 View analytics at: http://127.0.0.1:8001/analytics/")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Connection Error: Server not running!")
        print("   Start server with:")
        print("   python -m uvicorn backendnew.app.main:app --host 127.0.0.1 --port 8001")
    except Exception as e:
        print(f"\n❌ Test Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_all_tests()
