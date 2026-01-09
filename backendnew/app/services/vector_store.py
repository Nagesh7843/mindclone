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
    source: str = "unknown"
) -> dict[str, Any]:
    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings length mismatch")

    ids = [str(uuid.uuid4()) for _ in chunks]

    metadatas = [
        {"source": source, "chunk_index": i}
        for i in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    logger.info("Added %d chunks to vector store (source=%s)", len(chunks), source)
    return {"added": len(chunks)}


def search(query_embedding: list[float], n_results: int = 5) -> dict[str, Any]:
    if not isinstance(query_embedding, (list, tuple)):
        raise ValueError("query_embedding must be a list of floats")

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        include=["documents", "metadatas", "distances"]
    )

    # normalize output for RAG
    hits = []
    for i in range(len(results["documents"][0])):
        hits.append({
            "document": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "distance": results["distances"][0][i],
        })

    return {"matches": hits}
