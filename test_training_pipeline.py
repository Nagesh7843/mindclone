# test_training_pipeline.py
"""
Test script for automated training pipeline

This script:
1. Ingests sample documents
2. Asks 100+ questions
3. Checks training data collection
4. Triggers training export
"""

import requests
import time
import json
from datetime import datetime

BASE_URL = "http://localhost:8001"

# Sample questions to ask (will generate 100+ interactions)
SAMPLE_QUESTIONS = [
    "What is artificial intelligence?",
    "Explain machine learning",
    "What is deep learning?",
    "How do neural networks work?",
    "What is natural language processing?",
    "Explain computer vision",
    "What is reinforcement learning?",
    "How does supervised learning work?",
    "What is unsupervised learning?",
    "Explain transfer learning",
    "What are transformers in AI?",
    "How does BERT work?",
    "What is GPT?",
    "Explain attention mechanism",
    "What is fine-tuning?",
    "How does RAG work?",
    "What is vector embedding?",
    "Explain semantic search",
    "What is ChromaDB?",
    "How do vector databases work?",
    # Add more questions to reach 100+
]

# Generate variations to reach 100 questions
def generate_questions():
    """Generate 100+ unique questions"""
    questions = SAMPLE_QUESTIONS.copy()
    
    # Add variations
    variations = [
        "Can you explain {}?",
        "Tell me about {}",
        "What do you know about {}?",
        "How would you describe {}?",
        "Give me an overview of {}"
    ]
    
    topics = [
        "neural networks", "machine learning", "AI ethics",
        "data science", "big data", "cloud computing",
        "blockchain", "quantum computing", "edge computing",
        "IoT", "cybersecurity", "DevOps", "microservices",
        "containers", "kubernetes", "docker", "CI/CD",
        "agile", "scrum", "APIs", "REST", "GraphQL"
    ]
    
    for topic in topics:
        for variation in variations:
            questions.append(variation.format(topic))
            if len(questions) >= 110:  # Ensure we have 100+ after dedup
                return questions
    
    return questions


def ingest_documents():
    """Ingest sample documents"""
    print("\n📥 Step 1: Ingesting sample documents...")
    
    documents = [
        {
            "content": "Artificial Intelligence (AI) is the simulation of human intelligence by machines. It includes machine learning, deep learning, natural language processing, and computer vision.",
            "metadata": {"source": "ai_basics", "topic": "ai"}
        },
        {
            "content": "Machine Learning is a subset of AI that enables systems to learn from data without explicit programming. It includes supervised, unsupervised, and reinforcement learning.",
            "metadata": {"source": "ml_basics", "topic": "ml"}
        },
        {
            "content": "Vector databases store data as embeddings and enable semantic search. ChromaDB and Pinecone are popular vector databases.",
            "metadata": {"source": "vector_db", "topic": "databases"}
        },
        {
            "content": "RAG (Retrieval Augmented Generation) combines vector search with language models to provide accurate, context-aware responses.",
            "metadata": {"source": "rag_basics", "topic": "rag"}
        },
    ]
    
    response = requests.post(
        f"{BASE_URL}/ingest/batch",
        json={"documents": documents}
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Ingested {result.get('ingested_count', len(documents))} documents")
    else:
        print(f"❌ Ingest failed: {response.text}")
        return False
    
    return True


def ask_questions():
    """Ask 100+ questions to generate training data"""
    print("\n❓ Step 2: Asking 100+ questions...")
    
    questions = generate_questions()
    print(f"   Generating {len(questions)} interactions...")
    
    successful = 0
    failed = 0
    
    for i, question in enumerate(questions, 1):
        try:
            response = requests.post(
                f"{BASE_URL}/query",
                json={"question": question}
            )
            
            if response.status_code == 200:
                successful += 1
                if i % 10 == 0:
                    print(f"   Progress: {i}/{len(questions)} ({successful} successful)")
            else:
                failed += 1
            
            # Small delay to avoid overwhelming the server
            time.sleep(0.1)
            
        except Exception as e:
            print(f"   Error on question {i}: {e}")
            failed += 1
    
    print(f"\n✅ Completed: {successful} successful, {failed} failed")
    return successful >= 100


def check_stats():
    """Check training data collection stats"""
    print("\n📊 Step 3: Checking training stats...")
    
    response = requests.get(f"{BASE_URL}/training/collected/stats")
    
    if response.status_code == 200:
        stats = response.json()
        print(f"✅ Collection stats:")
        print(f"   Total interactions: {stats['total_interactions']}")
        print(f"   Ready for training: {stats['ready_for_training']}")
        print(f"   Batch files: {stats.get('batch_files', [])}")
        print(f"   Threshold: {stats['threshold']}")
        return stats
    else:
        print(f"❌ Stats check failed: {response.text}")
        return None


def trigger_training():
    """Trigger training export"""
    print("\n🚀 Step 4: Triggering training export...")
    
    response = requests.post(f"{BASE_URL}/training/start-auto-tuning")
    
    if response.status_code == 200:
        result = response.json()
        
        if result.get("status") == "insufficient_data":
            print(f"⚠️  Insufficient data:")
            print(f"   Current: {result['current_examples']}")
            print(f"   Required: {result['required_examples']}")
            print(f"   Need {result['required_examples'] - result['current_examples']} more")
            return False
        
        print(f"✅ Training export successful!")
        print(f"   Training file: {result['training_file']}")
        print(f"\n📋 Next steps:")
        for instruction in result.get('instructions', []):
            print(f"   {instruction}")
        
        return True
    else:
        print(f"❌ Training trigger failed: {response.text}")
        return False


def enable_monitor():
    """Enable auto-training monitor"""
    print("\n🤖 Step 5: Enabling auto-training monitor...")
    
    response = requests.post(f"{BASE_URL}/training/monitor/enable")
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Monitor enabled!")
        print(f"   Status: {result['monitor_status']}")
    else:
        print(f"❌ Monitor enable failed: {response.text}")


def main():
    """Run complete training pipeline test"""
    print("=" * 60)
    print("🧪 AUTOMATED TRAINING PIPELINE TEST")
    print("=" * 60)
    print(f"Started at: {datetime.now()}")
    print(f"Target: {BASE_URL}")
    
    try:
        # Step 1: Ingest documents
        if not ingest_documents():
            print("\n❌ Test failed at document ingestion")
            return
        
        time.sleep(1)
        
        # Step 2: Ask questions
        if not ask_questions():
            print("\n⚠️  Warning: Less than 100 successful queries")
        
        time.sleep(1)
        
        # Step 3: Check stats
        stats = check_stats()
        if not stats:
            print("\n❌ Test failed at stats check")
            return
        
        time.sleep(1)
        
        # Step 4: Trigger training
        if not trigger_training():
            print("\n⚠️  Training not ready or failed")
        
        time.sleep(1)
        
        # Step 5: Enable monitor (optional)
        enable_monitor()
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETE!")
        print("=" * 60)
        print("\n📝 Summary:")
        print(f"   - Documents ingested: ✅")
        print(f"   - Questions asked: ✅ ({stats['total_interactions']})")
        print(f"   - Training ready: {'✅' if stats['ready_for_training'] else '⚠️'}")
        print(f"   - Monitor enabled: ✅")
        print(f"\n⏰ Completed at: {datetime.now()}")
        
        if stats['ready_for_training']:
            print("\n🎉 Your MindClone is ready for fine-tuning!")
            print("   Follow the instructions above to upload to Google AI Studio")
        else:
            print(f"\n⏳ Need {stats['threshold'] - stats['total_interactions']} more interactions")
            print("   Keep asking questions or run this script again!")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # Check server is running
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            print(f"❌ Server not responding at {BASE_URL}")
            print("   Start server with: uvicorn backendnew.app.main:app --reload --port 8001")
            exit(1)
    except:
        print(f"❌ Cannot connect to server at {BASE_URL}")
        print("   Start server with: uvicorn backendnew.app.main:app --reload --port 8001")
        exit(1)
    
    main()
