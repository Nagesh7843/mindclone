"""
Clean the vector database by removing all existing data.
This prepares for ingesting only high-quality, structured datasets.
"""

import chromadb
from pathlib import Path
import shutil

# Path to vector DB
VECTOR_DB_PATH = Path(__file__).parent / "vector_db"

def clean_vector_db():
    """Delete and recreate the vector database."""
    print("🗑️  CLEANING VECTOR DATABASE...")
    print(f"   Path: {VECTOR_DB_PATH}")
    
    if VECTOR_DB_PATH.exists():
        # Delete entire directory
        shutil.rmtree(VECTOR_DB_PATH)
        print("   ✅ Deleted old database")
    
    # Recreate empty directory
    VECTOR_DB_PATH.mkdir(exist_ok=True)
    print("   ✅ Created fresh database directory")
    
    # Initialize new Chroma client to create fresh collection
    client = chromadb.PersistentClient(path=str(VECTOR_DB_PATH))
    
    # Create new collection with same settings as before
    collection = client.get_or_create_collection(
        name="knowledge_base",
        metadata={"hnsw:space": "cosine"}
    )
    
    print(f"   ✅ Initialized new collection: {collection.name}")
    print(f"   📊 Document count: {collection.count()}")
    print("\n✨ Database cleaned successfully!\n")

if __name__ == "__main__":
    confirm = input("⚠️  This will DELETE ALL data in vector_db. Continue? (yes/no): ")
    if confirm.lower() == "yes":
        clean_vector_db()
    else:
        print("❌ Cancelled")
