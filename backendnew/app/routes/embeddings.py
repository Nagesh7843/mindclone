from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backendnew.app.services.embeddings import get_embeddings

router = APIRouter()


class EmbeddingRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)


class EmbeddingResponse(BaseModel):
    embedding: list[float]


@router.post("/", response_model=EmbeddingResponse)
def create_embedding(payload: EmbeddingRequest):
    try:
        return {"embedding": get_embeddings(payload.text)}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="Embedding generation failed")
