# backendnew/app/services/rag_engine.py

import logging
from google import genai

from ..settings import settings
from .embeddings import get_embeddings
from .vector_store import search, add_to_store
from ..metrics import metrics
from ..prom_exporter import inc_ingest, inc_query

logger = logging.getLogger(__name__)

# Gemini client (NEW SDK)
client = genai.Client(api_key=settings.GENAI_API_KEY)

# --------------------------------------------------
# INGEST
# --------------------------------------------------
def ingest_text(text: str, source: str = "manual", metadata: dict = None) -> dict:
    """
    Ingest text with optional metadata
    
    Args:
        text: Text to ingest
        source: Source identifier
        metadata: Additional metadata (tags, dates, etc.)
    """
    if not text or not text.strip():
        raise ValueError("Text cannot be empty")

    chunk_size = 500
    overlap = 50
    chunks: list[str] = []

    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start = end - overlap

    embeddings = [get_embeddings(c) for c in chunks]

    result = add_to_store(
        chunks=chunks,
        embeddings=embeddings,
        source=source,
        metadata=metadata
    )
    # Ensure a consistent key so batch ingest can report chunk counts
    if isinstance(result, dict) and "chunks_added" not in result:
        result["chunks_added"] = len(chunks)
    try:
        metrics.log_ingest(chunks_count=len(chunks), source=source)
        inc_ingest()
    except Exception:
        pass
    return result

# --------------------------------------------------
# RAG ENGINE
# --------------------------------------------------
class RAGEngine:
    def __init__(self, model_name: str | None = None):
        self.model_name = model_name or settings.RAG_MODEL_NAME

    def _build_prompt(self, question: str, context: str) -> str:
        return (
            "Answer the QUESTION using ONLY the CONTEXT below.\n"
            "If the answer is not present, reply exactly:\n"
            "\"Not found in the uploaded data.\"\n\n"
            f"CONTEXT:\n{context}\n\n"
            f"QUESTION:\n{question}\n"
        )

    def query(self, question: str, metadata_filter: dict = None) -> dict:
        """
        Query with optional metadata filtering and confidence scoring
        
        Args:
            question: Question to answer
            metadata_filter: Optional metadata filter (e.g., {"source": "finance"})
        """
        if not question or not question.strip():
            return {"error": "Question cannot be empty"}

        # 1. Embed question
        q_emb = get_embeddings(question)

        # 2. Vector search with optional filtering
        result = search(q_emb, n_results=5, where=metadata_filter)
        matches = result.get("matches", [])

        if not matches:
            return {
                "status": "ok",
                "question": question,
                "answer": "Not found in the uploaded data.",
                "retrieved_context": [],
                "confidence_score": 0.0,
                "citations": []
            }

        # 3. Filter by similarity and calculate confidence
        context_chunks = []
        citations = []
        distances = []
        
        for m in matches:
            if m["distance"] < 0.8:
                context_chunks.append(m["document"])
                distances.append(m["distance"])
                # Create citation with source info
                citation = {
                    "text": m["document"][:200] + "..." if len(m["document"]) > 200 else m["document"],
                    "source": m["metadata"].get("source", "unknown"),
                    "distance": round(m["distance"], 4),
                    "metadata": m["metadata"]
                }
                citations.append(citation)

        if not context_chunks:
            return {
                "status": "ok",
                "question": question,
                "answer": "Not found in the uploaded data.",
                "retrieved_context": [],
                "confidence_score": 0.0,
                "citations": []
            }

        # Calculate confidence score (lower distance = higher confidence)
        # Convert distances to similarity scores (1 - distance)
        similarities = [1 - d for d in distances]
        avg_confidence = sum(similarities) / len(similarities) if similarities else 0.0
        confidence_score = round(avg_confidence, 3)
            }

        context = "\n\n".join(context_chunks[:5])
        prompt = self._build_prompt(question, context)

        # 4. Gemini generation (SAFE)
        model_name = settings.RAG_MODEL_NAME
        if not model_name.startswith("models/"):
            model_name = f"models/{model_name}"
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
        )

        # ✅ SAFE extraction
        answer = getattr(response, "text", None) or ""

        if not answer:
            answer = "Not found in the uploaded data."

        result = {
            "status": "ok",
            "question": question,
            "answer": answer.strip(),
            "retrieved_context": context_chunks[:5],
            "confidence_score": confidence_score,
            "citations": citations,
            "metadata_filter_applied": metadata_filter is not None
        }
        try:
            metrics.log_query(question=question, answer_length=len(answer), context_chunks=len(context_chunks[:5]))
            inc_query()
        except Exception:
            pass
        return result
 