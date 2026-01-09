# backendnew/app/services/cloud_vector_store.py

import logging
from typing import List, Dict, Any, Optional
from pinecone import Pinecone, ServerlessSpec

from ..settings import settings

logger = logging.getLogger(__name__)


class CloudVectorStore:
    """Pinecone cloud vector store for scalable storage"""
    
    def __init__(self):
        if not settings.PINECONE_API_KEY:
            logger.warning("Pinecone API key not configured, using local ChromaDB")
            self.client = None
            return
        
        self.client = Pinecone(api_key=settings.PINECONE_API_KEY)
        self.index_name = settings.PINECONE_INDEX_NAME
        
        # Create index if it doesn't exist
        if self.index_name not in self.client.list_indexes().names():
            self.client.create_index(
                name=self.index_name,
                dimension=768,
                metric='cosine',
                spec=ServerlessSpec(cloud='aws', region='us-east-1')
            )
            logger.info(f"Created Pinecone index: {self.index_name}")
        
        self.index = self.client.Index(self.index_name)
    
    def add_vectors(self, vectors: List[List[float]], texts: List[str], metadata: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Store vectors in Pinecone"""
        if not self.client:
            raise RuntimeError("Pinecone not configured")
        
        # Prepare upsert data
        items = []
        for i, (vec, text, meta) in enumerate(zip(vectors, texts, metadata)):
            items.append({
                "id": f"{meta.get('source', 'unknown')}_{i}",
                "values": vec,
                "metadata": {**meta, "text": text}
            })
        
        self.index.upsert(vectors=items)
        logger.info(f"Stored {len(items)} vectors in Pinecone")
        
        return {
            "status": "ok",
            "chunks_added": len(items),
            "storage": "pinecone"
        }
    
    def search(self, query_vector: List[float], top_k: int = 5) -> Dict[str, Any]:
        """Search for similar vectors"""
        if not self.client:
            raise RuntimeError("Pinecone not configured")
        
        results = self.index.query(
            vector=query_vector,
            top_k=top_k,
            include_metadata=True
        )
        
        matches = []
        for match in results.matches:
            matches.append({
                "id": match.id,
                "score": match.score,
                "text": match.metadata.get("text", ""),
                "source": match.metadata.get("source", "unknown")
            })
        
        return {
            "matches": matches,
            "total": len(matches)
        }


cloud_store = CloudVectorStore()
