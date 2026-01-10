# backendnew/app/services/vector_store.py

import logging
import uuid
from typing import Any

import chromadb
from chromadb.config import Settings

from ..settings import settings

logger = logging.getLogger(__name__)

_client = chromadb.PersistentClient(
    path=settings.CHROMA_DB_PATH,
    settings=Settings(anonymized_telemetry=False)
)

collection = _client.get_or_create_collection(
    name="mindclone_embeddings",
    metadata={"hnsw:space": "cosine"}
)


def add_to_store(
    chunks: list[str],
    embeddings: list[list[float]],
    source: str = "unknown",
    metadata: dict = None
) -> dict[str, Any]:
    """
    Add chunks to vector store with optional metadata
    
    Args:
        chunks: List of text chunks
        embeddings: Corresponding embeddings
        source: Source identifier
        metadata: Additional metadata to attach to each chunk (e.g., tags, dates, file info)
    """
    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings length mismatch")

    ids = [str(uuid.uuid4()) for _ in chunks]

    # Merge base metadata with custom metadata
    base_metadata = {"source": source}
    if metadata:
        base_metadata.update(metadata)
    
    metadatas = [
        {**base_metadata, "chunk_index": i}
        for i in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    logger.info("Added %d chunks to vector store (source=%s)", len(chunks), source)
    return {"added": len(chunks), "source": source}


def search(
    query_embedding: list[float],
    n_results: int = 5,
    where: dict = None,
    where_document: dict = None
) -> dict[str, Any]:
    """
    Search vector store with optional metadata filtering
    
    Args:
        query_embedding: Query vector
        n_results: Number of results to return
        where: Metadata filter (e.g., {"source": "finance"})
        where_document: Document content filter
    """
    if not isinstance(query_embedding, (list, tuple)):
        raise ValueError("query_embedding must be a list of floats")

    query_kwargs = {
        "query_embeddings": [query_embedding],
        "n_results": n_results,
        "include": ["documents", "metadatas", "distances"]
    }
    
    # Add filters if provided
    if where:
        query_kwargs["where"] = where
        logger.debug(f"Applying metadata filter: {where}")
    
    if where_document:
        query_kwargs["where_document"] = where_document
        logger.debug(f"Applying document filter: {where_document}")
    
    results = collection.query(**query_kwargs)

    # normalize output for RAG
    hits = []
    for i in range(len(results["documents"][0])):
        hits.append({
            "document": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "distance": results["distances"][0][i],
        })

    return {"matches": hits}
