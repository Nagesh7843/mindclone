"""
Ingest clean finance dataset into vector database.
"""

import json
import requests
from pathlib import Path
import time

BACKEND_URL = "http://127.0.0.1:8001"
DATASET_PATH = Path(__file__).parent / "datasets" / "finance_real.json"

def wait_for_server(max_attempts=10):
    """Wait for server to be ready."""
    print("⏳ Waiting for server...")
    for i in range(max_attempts):
        try:
            response = requests.get(f"{BACKEND_URL}/health", timeout=2)
            if response.status_code == 200:
                print("✅ Server is ready\n")
                return True
        except:
            pass
        time.sleep(1)
    return False

def ingest_dataset():
    """Ingest the finance dataset."""
    print("📥 INGESTING CLEAN FINANCE DATASET")
    print("="*60)
    
    # Load dataset
    with open(DATASET_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"📊 Loaded {len(data)} Q&A pairs")
    
    # Wait for server
    if not wait_for_server():
        print("❌ Server not responding. Please start the server first.")
        return
    
    # Convert Q&A format to batch format
    # Each Q&A becomes: "Q: ... A: ..." as single text
    batch_items = []
    for qa in data:
        text = f"Q: {qa['question']}\nA: {qa['answer']}"
        source = qa.get('source', 'finance-real')
        batch_items.append({"text": text, "source": source})
    
    print(f"📝 Converted to {len(batch_items)} text items\n")
    
    # Ingest in batches of 50 to avoid timeouts
    batch_size = 50
    total_ingested = 0
    total_chunks = 0
    
    for i in range(0, len(batch_items), batch_size):
        batch = batch_items[i:i+batch_size]
        batch_num = (i // batch_size) + 1
        
        print(f"📦 Batch {batch_num}: Ingesting {len(batch)} items...")
        
        try:
            payload = {"items": batch}
            response = requests.post(
                f"{BACKEND_URL}/ingest/batch",
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            result = response.json()
            
            docs = result.get("total_docs", 0)
            chunks = result.get("total_chunks", 0)
            
            total_ingested += docs
            total_chunks += chunks
            
            print(f"   ✅ Success: {docs} docs, {chunks} chunks")
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
            continue
    
    print(f"\n{'='*60}")
    print(f"✨ INGESTION COMPLETE")
    print(f"{'='*60}")
    print(f"Total documents: {total_ingested}")
    print(f"Total chunks:    {total_chunks}")
    print()

if __name__ == "__main__":
    ingest_dataset()
