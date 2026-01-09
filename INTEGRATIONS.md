# Integration Examples

This guide shows how to use the MindClone backend from a Python client and the provided CLI.

## Python Client

File: `backendnew/client.py`

```python
from backendnew.client import MindCloneClient

client = MindCloneClient(base_url="http://127.0.0.1:8001")
print(client.health())
client.ingest("Machine learning is a subset of AI", source="lesson")
print(client.query("What is machine learning?"))
client.close()
```

## CLI

File: `scripts/mindclone_cli.py`

### Activate venv
```powershell
& C:/mindclone/.venv/Scripts/Activate.ps1
```

### Health
```powershell
python scripts/mindclone_cli.py --base-url http://127.0.0.1:8001 health
```

### Metrics
```powershell
python scripts/mindclone_cli.py metrics
python scripts/mindclone_cli.py metrics-prom
```

### Embeddings
```powershell
python scripts/mindclone_cli.py embed "machine learning"
```

### Ingest a single document
```powershell
python scripts/mindclone_cli.py ingest "Machine learning is a subset of AI" --source lesson
```

### Batch ingest with JSONL
Create a `docs.jsonl` file:
```text
{"text": "AI studies intelligent agents.", "source": "doc1"}
{"text": "Machine learning is a subset of AI.", "source": "doc2"}
```
Run batch ingest:
```powershell
python scripts/mindclone_cli.py batch docs.jsonl
```

### Query
```powershell
python scripts/mindclone_cli.py query "What is machine learning?"
```

## Correlation IDs
Pass a custom correlation ID to trace requests in logs:
```powershell
python scripts/mindclone_cli.py --cid my-run-123 health
```

## Notes
- Ensure the server is running on port 8001.
- See `MONITORING.md` for metrics, logging, and Prometheus setup.
