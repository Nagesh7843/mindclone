# backendnew/app/routes/upload.py
from fastapi import APIRouter, UploadFile, File, HTTPException
from ..services.embeddings import get_embeddings
from ..services.vector_store import add_to_store
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

def chunk_text(text: str, chunk_size: int = 500) -> list[str]:
    chunks = []
    current = ""
    for line in text.splitlines():
        if len(current) + len(line) + 1 <= chunk_size:
            current += (line + " ")
        else:
            if current.strip():
                chunks.append(current.strip())
            current = line + " "
    if current.strip():
        chunks.append(current.strip())
    return chunks

@router.post("/", tags=["Upload"])
async def upload(file: UploadFile = File(...)):
    try:
        raw = await file.read()
        text = raw.decode("utf-8", errors="ignore")
        chunks = chunk_text(text)
        if not chunks:
            raise HTTPException(status_code=400, detail="No text extracted from file")
        embeddings = []
        for ch in chunks:
            emb = get_embeddings(ch)
            embeddings.append(emb)
        add_to_store(chunks, embeddings)
        return {"status": "ok", "chunks": len(chunks), "message": "File uploaded and processed successfully"}
    except Exception as e:
        logger.exception("Upload processing failed")
        raise HTTPException(status_code=500, detail=str(e))

