# MindClone - RAG Backend

A FastAPI-based Retrieval Augmented Generation (RAG) backend that combines vector embeddings, semantic search, and generative AI to answer questions based on ingested documents.

## Features

✅ **Document Ingestion** - Upload and chunk text documents  
✅ **Vector Embeddings** - Generate 768-dimensional embeddings via Google Gemini  
✅ **Vector Storage** - Persistent storage using ChromaDB  
✅ **Semantic Search** - Find relevant context using cosine similarity  
✅ **RAG Generation** - Answer questions using Gemini with retrieved context  
✅ **REST API** - Full HTTP endpoints with Swagger docs  
✅ **Production Ready** - Error handling, logging, async support  
✅ **🔒 PERMANENT DATA STORAGE** - All training data saved forever with automatic backups  
✅ **Automatic Training** - Collects every Q&A and auto-trains your model  

---

## Quick Start

### Prerequisites
- Python 3.10+
- `GENAI_API_KEY` environment variable set (Google Gemini API key)

### Setup

1. **Clone and navigate:**
   ```bash
   cd C:\mindclone
   ```

2. **Activate virtual environment:**
   ```powershell
   & C:/mindclone/.venv/Scripts/Activate.ps1
   ```

3. **Install dependencies (if needed):**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set API key (if not already set):**
   ```powershell
   $env:GENAI_API_KEY = "your-api-key-here"
   ```

### Run Server

**Terminal 1:**
```powershell
& C:/mindclone/.venv/Scripts/uvicorn.exe backendnew.app.main:app --host 127.0.0.1 --port 8001
```

**Terminal 2 (Test):**
```powershell
& PowerShell -ExecutionPolicy Bypass -File C:\mindclone\scripts\smoke_test.ps1
```

Server runs on: `http://127.0.0.1:8001`  
API Docs: `http://127.0.0.1:8001/docs`

---

## API Endpoints

### Health
```
GET /health
```
Returns: `{ "status": "ok", "service": "mindclone-backend", "timestamp": <unix_timestamp> }`

### Embeddings
```
POST /embeddings/
Body: { "text": "string" }
```
Returns: `{ "embedding": [float, ...] }` (768-dimensional vector)

### Ingest
```
POST /ingest/
Body: { "text": "string", "source": "optional_string" }
```
Returns: `{ "added": number_of_chunks }`
- Chunks text (500 chars + 50 char overlap)
- Generates embeddings
- Stores in vector database

### Upload
```
POST /upload/
Body: multipart file upload
```
Returns: `{ "status": "ok", "chunks": N, "message": "..." }`
- Accepts `.txt` and other text files
- Processes like `/ingest/`

### Query (RAG)
```
POST /query/
Body: { "question": "string" }
```
Returns:
```json
{
  "status": "ok",
  "question": "...",
  "answer": "...",
  "retrieved_context": [
    "chunk1",
    "chunk2",
    ...
  ]
}
```
- Embeds question
- Searches vector store (top 5 results, distance < 0.8)
- Builds prompt with context
- Generates answer via Gemini

---

## Architecture

```
Client
  ↓
FastAPI Server (port 8001)
  ├─ /embeddings → Gemini Embed (text-embedding-004)
  ├─ /ingest    → Chunker → Embeddings → Vector Store
  ├─ /query     → Embeddings → Search → Gemini Generate
  └─ /upload    → File Read → Ingest Pipeline
  ↓
Services Layer
  ├─ embeddings.py  → Google Gemini API
  ├─ vector_store.py → ChromaDB (persistent)
  └─ rag_engine.py   → Orchestration & generation
  ↓
Data Layer
  └─ vector_db/ (ChromaDB collections)
```

### Flow: Ingest → Query

1. **Ingest:**
   - Text → Chunks (500 chars, 50 overlap)
   - Each chunk → Embedding (768-dim)
   - Store in Chroma with metadata (source, index)

2. **Query:**
   - Question → Embedding
   - Vector search (cosine similarity, top 5)
   - Filter by distance < 0.8
   - Build prompt: "Use ONLY context to answer: {question}"
   - Call Gemini 2.5 Flash
   - Return answer + retrieved chunks

---

## Configuration

Edit `backendnew/app/settings.py`:

```python
GENAI_API_KEY: str           # Required, set via env var
CHROMA_DB_PATH: str          # Default: vector_db/
RAG_MODEL_NAME: str          # Default: "models/gemini-2.5-flash"
EMBEDDING_MODEL_GENAI: str   # Default: "models/text-embedding-001"
```

---

## Project Structure

```
mindclone/
├── backendnew/
│   ├── app/
│   │   ├── main.py              # FastAPI app definition
│   │   ├── settings.py          # Config via pydantic-settings
│   │   ├── logging_config.py    # Logging setup
│   │   ├── routes/
│   │   │   ├── upload.py        # File upload endpoint
│   │   │   ├── query.py         # RAG query endpoint
│   │   │   ├── embeddings.py    # Direct embedding endpoint
│   │   │   └── ingest.py        # Text ingest endpoint
│   │   └── services/
│   │       ├── embeddings.py    # Gemini embedding logic
│   │       ├── vector_store.py  # ChromaDB operations
│   │       └── rag_engine.py    # Query + generation logic
│   ├── __init__.py
│   └── __pycache__/
├── vector_db/                   # ChromaDB persistent storage
│   └── chroma.sqlite3
├── scripts/
│   ├── smoke_test.ps1          # Test all endpoints
│   └── test_services.py        # Direct service tests
├── .env                        # (Create: set GENAI_API_KEY)
├── requirements.txt            # Dependencies
├── sample.txt                  # Sample file for testing
└── README.md                   # This file
```

---

## Testing

### Smoke Test (All Endpoints)
```powershell
& PowerShell -ExecutionPolicy Bypass -File C:\mindclone\scripts\smoke_test.ps1
```

Expected output:
- ✅ Health returns timestamp
- ✅ Embeddings returns 768-dim vector
- ✅ Ingest returns {"added": 1}
- ✅ Query returns answer + context

### Manual Tests

**Health:**
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8001/health" -Method GET | ConvertTo-Json
```

**Embeddings:**
```powershell
$body = @{ text = "hello world" } | ConvertTo-Json
Invoke-RestMethod -Uri "http://127.0.0.1:8001/embeddings/" -Method POST -Body $body -ContentType "application/json"
```

**Ingest:**
```powershell
$body = @{ text = "Machine learning is awesome"; source = "manual" } | ConvertTo-Json
Invoke-RestMethod -Uri "http://127.0.0.1:8001/ingest/" -Method POST -Body $body -ContentType "application/json"
```

**Query:**
```powershell
$body = @{ question = "What is machine learning?" } | ConvertTo-Json
Invoke-RestMethod -Uri "http://127.0.0.1:8001/query/" -Method POST -Body $body -ContentType "application/json" | ConvertTo-Json -Depth 5
```

---

## Dependencies

- **fastapi** - Web framework
- **uvicorn** - ASGI server
- **pydantic-settings** - Configuration management
- **chromadb** - Vector database
- **google-genai** - Gemini API client
- **python-dotenv** - Environment variable loading

See `requirements.txt` for full list with versions.

---

## Environment Variables

Create `.env` or set in PowerShell:

```
GENAI_API_KEY=<your-google-gemini-api-key>
CHROMA_DB_PATH=./vector_db
RAG_MODEL_NAME=models/gemini-2.5-flash
ENV=development
```

---

## Troubleshooting

**Port 8001 already in use:**
```powershell
Get-NetTCPConnection -LocalPort 8001 | Select-Object OwningProcess
Stop-Process -Id <PID>
```

**ModuleNotFoundError:**
- Ensure you're running from `C:\mindclone`
- Use: `& C:/mindclone/.venv/Scripts/python.exe` (not system python)

**API key errors:**
- Check `$env:GENAI_API_KEY` is set
- Verify key is valid at https://aistudio.google.com/apikey

**Chroma connection issues:**
- Delete `vector_db/chroma.sqlite3` to reset
- Ensure `vector_db/` folder exists

---

## Next Steps

- **Add auth** - API key validation
- **Improve RAG** - Fine-tune prompts, adjust similarity threshold
- **Deploy** - Docker, cloud (GCP, AWS, Azure)
- **Frontend** - Web UI or CLI wrapper
- **Monitoring** - Logs, metrics, error tracking
- **Testing** - Unit tests, integration tests

---

## 🔒 Data Permanence & Safety

Your training data is **saved forever** with multiple layers of protection:

### Automatic Data Safety Features:
- 📁 **Primary Storage** - Daily JSONL batches in `training_data/collected/`
- 🔄 **Automatic Backups** - Created every 10 interactions
- 📦 **Archives** - Old data (30+ days) compressed to ZIP files
- ✅ **Integrity Checks** - SHA256 hashing for corruption detection
- 🌩️ **Cloud Export** - Export all data anytime for external backup

### Your Data is Protected By:
1. **Redundant copies** - Primary + backups + archives
2. **Integrity verification** - Detect any corruption
3. **Timestamps & hashes** - Verify authenticity
4. **Easy recovery** - Multiple recovery paths

See [DATA_PERMANENCE.md](DATA_PERMANENCE.md) for complete details on data safety.

### API Endpoints for Data Management:
```bash
# Check storage stats
curl http://localhost:8001/training/data/storage-stats

# Verify data integrity
curl -X POST http://localhost:8001/training/data/verify-integrity

# Export all data for backup
curl -X POST http://localhost:8001/training/data/export-all

# Create manual backup
curl -X POST http://localhost:8001/training/data/create-backup

# Get complete data info
curl http://localhost:8001/training/data/info
```

---

## License

Internal project - MindClone 2025

---

## Support

API Documentation: `http://127.0.0.1:8001/docs`  
Alternative Docs: `http://127.0.0.1:8001/redoc`  
Data Safety Guide: [DATA_PERMANENCE.md](DATA_PERMANENCE.md)  
Automated Training: [AUTOMATED_TRAINING.md](AUTOMATED_TRAINING.md)

