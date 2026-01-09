# backendnew/app/prom_exporter.py

from prometheus_client import Counter, Histogram, Gauge, CollectorRegistry, generate_latest, CONTENT_TYPE_LATEST

# Dedicated registry to avoid default collectors unless desired
registry = CollectorRegistry()

http_requests_total = Counter(
    'mindclone_http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status'],
    registry=registry,
)

http_request_duration_seconds = Histogram(
    'mindclone_http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint'],
    registry=registry,
)

embeddings_generated_total = Counter(
    'mindclone_embeddings_generated_total',
    'Total embeddings generated',
    registry=registry,
)

documents_ingested_total = Counter(
    'mindclone_documents_ingested_total',
    'Total documents ingested',
    registry=registry,
)

queries_processed_total = Counter(
    'mindclone_queries_processed_total',
    'Total RAG queries processed',
    registry=registry,
)


def observe_request(method: str, endpoint: str, status: int, duration: float):
    http_requests_total.labels(method=method, endpoint=endpoint, status=str(status)).inc()
    http_request_duration_seconds.labels(method=method, endpoint=endpoint).observe(duration)


def inc_embedding():
    embeddings_generated_total.inc()


def inc_ingest():
    documents_ingested_total.inc()


def inc_query():
    queries_processed_total.inc()


def render_latest():
    return generate_latest(registry), CONTENT_TYPE_LATEST
