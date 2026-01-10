# backendnew/app/routes/ingest.py

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional

from backendnew.app.services.rag_engine import ingest_text

router = APIRouter()


class IngestPayload(BaseModel):
    text: str = Field(..., min_length=1, max_length=50000)
    source: Optional[str] = None


@router.post("/", tags=["Ingest"])
def ingest(payload: IngestPayload):
    try:
        return ingest_text(payload.text, source=payload.source or "api")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class BatchItem(BaseModel):
    text: str = Field(..., min_length=1, max_length=50000)
    source: Optional[str] = None


class BatchPayload(BaseModel):
    items: List[BatchItem] = Field(..., min_items=1, max_items=1000)


@router.post("/batch", tags=["Ingest"])
def ingest_batch(payload: BatchPayload):
    results = []
    errors = []
    total_chunks = 0

    for idx, item in enumerate(payload.items):
        try:
            res = ingest_text(item.text, source=item.source or "api-batch")
            chunks_added = res.get("chunks_added") if isinstance(res, dict) else None
            if chunks_added is None:
                # backward compat: add_to_store returns {"added": N}
                chunks_added = res.get("added", 0) if isinstance(res, dict) else 0
            results.append({"index": idx, "status": "ok", "chunks": chunks_added})
            total_chunks += chunks_added
        except ValueError as e:
            errors.append({"index": idx, "error": str(e)})
        except Exception as e:
            # Surface the actual error to help debugging (e.g., embedding failures)
            errors.append({"index": idx, "error": str(e)})

    return {
        "status": "ok" if not errors else "partial",
        "total_docs": len(payload.items),
        "total_chunks": total_chunks,
        "results": results,
        "errors": errors,
    }
