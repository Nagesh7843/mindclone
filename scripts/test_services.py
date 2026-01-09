import asyncio
import json
import httpx
from backendnew.app.services.embeddings import get_embeddings
from backendnew.app.services.rag_engine import ingest_text, RAGEngine

print("\n=== MindClone Direct Service Tests ===\n")

# Test 1: Embeddings
print("[1/3] Testing embeddings service...")
try:
    emb = get_embeddings("hello world")
    print(f"✓ Embedding length: {len(emb)}")
except Exception as e:
    print(f"✗ Error: {e}")

# Test 2: Ingest
print("\n[2/3] Testing ingest service...")
try:
    result = ingest_text("This is sample text about Python and FastAPI.", source="test")
    print(f"✓ Ingested: {result['added']} chunks")
except Exception as e:
    print(f"✗ Error: {e}")

# Test 3: Query/RAG
print("\n[3/3] Testing RAG engine...")
try:
    engine = RAGEngine()
    result = engine.query("What did we ingest?")
    print(f"✓ Status: {result['status']}")
    print(f"✓ Question: {result['question']}")
    print(f"✓ Answer: {result['answer'][:100]}..." if len(result['answer']) > 100 else f"✓ Answer: {result['answer']}")
    print(f"✓ Retrieved {len(result['retrieved_context'])} context chunks")
except Exception as e:
    print(f"✗ Error: {e}")

print("\n=== Tests Complete ===\n")
