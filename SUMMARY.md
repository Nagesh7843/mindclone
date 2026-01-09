# MindClone RAG System - Complete

## What You Built

A production-ready RAG (Retrieval-Augmented Generation) system with:

### Core Features
- **FastAPI backend** with async support and lifespan management
- **Google Gemini integration** for embeddings (text-embedding-004) and generation (gemini-2.5-flash)
- **ChromaDB vector store** with persistent storage and cosine similarity
- **Text chunking** (500 chars, 50 overlap) for semantic search
- **4 REST endpoints**: health, embeddings, ingest, query

### Production Ready
- **Docker containerization** with multi-stage builds and health checks
- **Docker Compose** with Prometheus and Grafana
- **Metrics & monitoring**:
  - JSON metrics at `/metrics`
  - Prometheus exposition at `/metrics/prom`
  - Structured JSON logging with correlation IDs
- **CORS enabled** for browser integrations
- **Configurable tuning** (chunk size, similarity threshold, temperature, etc.)

### Integrations
- **Python client** (`backendnew/client.py`) with typed methods
- **CLI tool** (`scripts/mindclone_cli.py`) with subcommands
- **Web UI** at `/ui` with:
  - Health and metrics dashboard
  - Single and batch ingest
  - Query with retrieved context display
  - Embeddings generation
  - Copy buttons and enhanced formatting

### Batch Processing
- **Batch ingest endpoint** (`/ingest/batch`) supporting up to 1000 documents
- **JSONL support** for bulk uploads

## Quick Start

### Start the API
```powershell
& C:/mindclone/.venv/Scripts/Activate.ps1
C:/mindclone/.venv/Scripts/python.exe -m uvicorn backendnew.app.main:app --host 127.0.0.1 --port 8001 --reload
```

### Access the UI
- Web UI: http://127.0.0.1:8001/ui
- API docs: http://127.0.0.1:8001/docs
- Metrics: http://127.0.0.1:8001/metrics
- Prometheus: http://127.0.0.1:8001/metrics/prom

### CLI Examples
```powershell
# Health check
python scripts/mindclone_cli.py health

# Ingest text
python scripts/mindclone_cli.py ingest "Machine learning is a subset of AI" --source lesson

# Query
python scripts/mindclone_cli.py query "What is machine learning?"

# Batch ingest
python scripts/mindclone_cli.py batch docs.jsonl
```

### Python Client
```python
from backendnew.client import MindCloneClient

client = MindCloneClient(base_url="http://127.0.0.1:8001")
print(client.health())
client.ingest("Machine learning is a subset of AI", source="lesson")
result = client.query("What is machine learning?")
print(result['answer'])
print(result['retrieved_context'])
client.close()
```

## Docker Deployment

### Build and run
```powershell
$env:GENAI_API_KEY = "your-key-here"
docker compose up -d
```

### Access services
- API: http://localhost:8000
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (admin/admin)

## Project Structure

```
mindclone/
├── backendnew/
│   ├── app/
│   │   ├── main.py              # FastAPI app with CORS and middleware
│   │   ├── settings.py          # Config with tuning parameters
│   │   ├── metrics.py           # JSON metrics collector
│   │   ├── prom_exporter.py     # Prometheus counters/histograms
│   │   ├── logging_config.py    # Structured logging with correlation IDs
│   │   ├── routes/
│   │   │   ├── embeddings.py    # Embedding generation
│   │   │   ├── ingest.py        # Single & batch ingest
│   │   │   ├── query.py         # RAG queries
│   │   │   └── upload.py        # File upload
│   │   └── services/
│   │       ├── embeddings.py    # Gemini embeddings
│   │       ├── rag_engine.py    # Ingest + query orchestration
│   │       └── vector_store.py  # ChromaDB operations
│   └── client.py                # Python client library
├── scripts/
│   ├── mindclone_cli.py         # CLI tool
│   └── smoke_test.ps1           # Automated endpoint tests
├── web/
│   └── index.html               # Web UI with context display
├── Dockerfile                    # Container image
├── docker-compose.yml           # Multi-service orchestration
├── prometheus.yml               # Prometheus scrape config
├── README.md                    # Full documentation
├── MONITORING.md                # Observability guide
└── INTEGRATIONS.md              # Integration examples
```

## Metrics Tracked

- `requests_total` / `requests_success` / `requests_failed`
- `embeddings_generated`
- `documents_ingested`
- `queries_processed`
- `total_chunks_stored`
- `uptime_seconds`
- Request duration histograms (Prometheus)

## Configuration

Environment variables in `.env`:
```
GENAI_API_KEY=your-key
CHUNK_SIZE=500
CHUNK_OVERLAP=50
SIMILARITY_THRESHOLD=0.8
TOP_K_RESULTS=5
GENERATION_TEMPERATURE=0.7
GENERATION_MAX_TOKENS=1024
```

## Next Steps

### Optimization
- Tune chunking parameters for your domain
- Adjust similarity threshold based on recall/precision
- Experiment with different embedding models

### Scaling
- Add Redis for distributed caching
- Implement async batch processing with Celery
- Use pgvector for production-scale vector storage

### Features
- Add user authentication (OAuth2/JWT)
- Implement document versioning
- Add semantic caching for repeated queries
- Support PDF/DOCX parsing in upload endpoint

### Monitoring
- Create Grafana dashboards (templates in MONITORING.md)
- Set up alerts for high error rates
- Add distributed tracing with OpenTelemetry

## Troubleshooting

### Port conflicts
- Change port in uvicorn command: `--port 8002`
- Update Base URL in web UI accordingly

### CORS errors
- Verify `allow_origins` in main.py matches your frontend origin
- For production, restrict to specific domains

### Vector DB issues
- Clear database: `rm -r vector_db/`
- Check disk space for persistent storage

### Rate limits
- Monitor API usage in metrics
- Implement exponential backoff in client

## Resources

- [README.md](README.md) - Full project documentation
- [MONITORING.md](MONITORING.md) - Observability and alerting
- [INTEGRATIONS.md](INTEGRATIONS.md) - Client examples
- [FastAPI docs](https://fastapi.tiangolo.com/)
- [ChromaDB docs](https://docs.trychroma.com/)
- [Google Gemini API](https://ai.google.dev/docs)

---

**Status**: Production ready ✓  
**Last updated**: December 22, 2025
