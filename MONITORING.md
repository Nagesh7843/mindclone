# Monitoring & Observability Guide

## Overview

MindClone backend includes comprehensive monitoring and observability features for production deployment:

- **Metrics Endpoint**: Real-time system statistics
- **Structured Logging**: JSON-formatted logs with correlation IDs
- **Health Checks**: Service health and readiness probes
- **Correlation Tracking**: Request tracing across services

---

## Endpoints

### Health Check
```bash
GET /health
```

Returns service status and timestamp:
```json
{
  "status": "ok",
  "service": "mindclone-backend",
  "timestamp": 1704067200.0
}
```

**Use Case**: Kubernetes readiness probes, load balancer health checks

---

### Metrics Endpoint
```bash
GET /metrics
```

Returns comprehensive system metrics:
```json
{
  "uptime_seconds": 3600.5,
  "requests_total": 150,
  "requests_success": 148,
  "requests_failed": 2,
  "embeddings_generated": 45,
  "documents_ingested": 12,
  "queries_processed": 85,
  "total_chunks_stored": 450,
  "timestamp": "2024-01-01T12:00:00.123456"
}
```

**Metrics Tracked**:
- `uptime_seconds`: Service uptime
- `requests_total`: Total HTTP requests
- `requests_success`: Successful (2xx) responses
- `requests_failed`: Failed (non-2xx) responses
- `embeddings_generated`: Total embeddings created
- `documents_ingested`: Documents processed
- `queries_processed`: RAG queries executed
- `total_chunks_stored`: Text chunks in vector DB

---

## Structured Logging

### Log Format

Logs are output as JSON with the following structure:

```json
{
  "timestamp": "2024-01-01T12:00:00.123456",
  "level": "INFO",
  "logger": "mindclone.services.rag_engine",
  "correlation_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Query processed | Question length: 42 | Answer length: 256 | Context chunks: 3",
  "module": "rag_engine",
  "function": "query",
  "line": 85
}
```

### Log Levels

- **DEBUG**: Detailed debugging information
- **INFO**: General informational messages
- **WARNING**: Warning conditions
- **ERROR**: Error conditions with full stack trace
- **CRITICAL**: Critical failures requiring attention

### Important Log Messages

**Startup**:
```
"MindClone backend started successfully"
```

**Ingestion**:
```
"Ingested 5 chunks from 'document_name.txt'"
```

**Query Processing**:
```
"Query processed | Question length: 50 | Answer length: 300 | Context chunks: 4"
```

**HTTP Requests**:
```
"HTTP POST /query | Status: 200 | Duration: 1.234s"
```

**Errors**:
```json
{
  "level": "ERROR",
  "message": "Failed to generate embeddings",
  "exception": "APIError: Rate limit exceeded"
}
```

---

## Correlation IDs

Every request gets a unique correlation ID for distributed tracing:

### Request Header
```
X-Correlation-ID: 550e8400-e29b-41d4-a716-446655440000
```

### Response Header
```
X-Correlation-ID: 550e8400-e29b-41d4-a716-446655440000
```

### Usage Example
```bash
# Make request with custom correlation ID
curl -H "X-Correlation-ID: my-request-id-123" \
  http://localhost:8001/query \
  -d '{"question": "What is AI?"}'

# All logs for this request will include:
# "correlation_id": "my-request-id-123"
```

### Benefits
- **Request Tracing**: Track a single request through all services
- **Debugging**: Filter logs by correlation ID to see full request flow
- **Analytics**: Group metrics by correlation ID for analysis

---

## Monitoring with External Tools

### Prometheus Integration

Export metrics to Prometheus:

```python
# backendnew/app/prometheus_exporter.py (future)
from prometheus_client import Counter, Histogram

requests_total = Counter(
    'mindclone_requests_total', 
    'Total requests',
    ['method', 'endpoint', 'status']
)

request_duration = Histogram(
    'mindclone_request_duration_seconds',
    'Request duration',
    ['method', 'endpoint']
)
```

### Docker Compose with Prometheus

```yaml
prometheus:
  image: prom/prometheus:latest
  volumes:
    - ./prometheus.yml:/etc/prometheus/prometheus.yml
  ports:
    - "9090:9090"
```

### Full Stack via Docker Compose

We provide `prometheus` and `grafana` services in [docker-compose.yml](docker-compose.yml). Prometheus scrapes the backend at `/metrics/prom`; Grafana runs on port 3000.

Steps:

1. Ensure MindClone is reachable on port 8000 (compose maps 8000:8000):
  - The backend must expose `/metrics/prom`.
2. Start services:

```powershell
# From project root
$env:GENAI_API_KEY = "<your-key>"
docker compose up -d mindclone prometheus grafana
```

3. Access dashboards:
  - Prometheus: http://localhost:9090
  - Grafana: http://localhost:3000 (admin/admin)

4. Add Prometheus in Grafana:
  - Data Sources → Add → Prometheus
  - URL: http://prometheus:9090
  - Save & Test

5. Example Grafana panels:
  - `rate(mindclone_http_requests_total[5m])`
  - `sum by (endpoint)(rate(mindclone_http_request_duration_seconds_sum[5m])) / sum by (endpoint)(rate(mindclone_http_request_duration_seconds_count[5m]))`
  - `rate(mindclone_embeddings_generated_total[5m])`
  - `rate(mindclone_documents_ingested_total[5m])`
  - `rate(mindclone_queries_processed_total[5m])`

Notes:
- For Windows Docker Desktop, `host.docker.internal:8000` is used in [prometheus.yml](prometheus.yml) to scrape the host-bound backend port.
- If you run the backend only inside compose, Prometheus can target `mindclone:8000` instead; update `prometheus.yml` accordingly.

---

## Monitoring Dashboard Examples

### Key Metrics to Track

1. **Service Health**
   - Uptime percentage
   - Request success rate
   - Error rate (requests_failed / requests_total)

2. **Performance**
   - Average request duration
   - P95/P99 latency
   - Requests per second

3. **Usage**
   - Documents ingested per day
   - Queries processed per day
   - Embeddings generated per day
   - Average chunks per document

4. **Vector DB Health**
   - Total chunks stored
   - Storage usage
   - Query response time

### Dashboard Queries (for Prometheus/Grafana)

```promql
# Request success rate
rate(mindclone_requests_success[5m]) / rate(mindclone_requests_total[5m])

# Average request latency
rate(mindclone_request_duration_seconds_sum[5m]) / rate(mindclone_request_duration_seconds_count[5m])

# Embeddings per minute
rate(mindclone_embeddings_generated[1m])

# Query processing rate
rate(mindclone_queries_processed[1m])
```

---

## Alerting Rules

### Critical Alerts

1. **Service Down**
   ```
   health check fails 2 times in 1 minute
   ```

2. **High Error Rate**
   ```
   error_rate > 5% for 5 minutes
   ```

3. **Rate Limit Exceeded**
   ```
   Log contains "rate limit exceeded"
   ```

4. **Vector DB Issues**
   ```
   Query latency > 5 seconds for 5 minutes
   ```

### Warning Alerts

1. **High Latency**
   ```
   Request duration > 2 seconds for 10 minutes
   ```

2. **Low Success Rate**
   ```
   success_rate < 95% for 10 minutes
   ```

---

## Log Aggregation

### Docker Compose with ELK Stack

```yaml
elasticsearch:
  image: docker.elastic.co/elasticsearch/elasticsearch:7.17.0
  environment:
    - discovery.type=single-node
  ports:
    - "9200:9200"

logstash:
  image: docker.elastic.co/logstash/logstash:7.17.0
  volumes:
    - ./logstash.conf:/usr/share/logstash/pipeline/logstash.conf

kibana:
  image: docker.elastic.co/kibana/kibana:7.17.0
  ports:
    - "5601:5601"
```

### Logstash Filter for JSON Logs

```
input {
  tcp {
    port => 5000
    codec => json
  }
}

filter {
  mutate {
    add_field => { "[@metadata][index_name]" => "mindclone-%{+YYYY.MM.dd}" }
  }
}

output {
  elasticsearch {
    hosts => ["elasticsearch:9200"]
    index => "%{[@metadata][index_name]}"
  }
}
```

### Kibana Queries

```
# High error rate alerts
level: ERROR

# Specific endpoint monitoring
message: "HTTP POST /query"

# Performance tracking
function: query AND level: INFO

# Correlation ID filtering
correlation_id: "550e8400-e29b-41d4-a716-446655440000"
```

---

## Performance Tuning via Metrics

### Identify Bottlenecks

```bash
# Get current metrics
curl http://localhost:8001/metrics | jq .

# Analyze:
# - Average response time = (requests_total - requests_success) / total_duration
# - Document ingestion rate = documents_ingested / uptime_seconds
# - Query processing latency = uptime_seconds / queries_processed
```

### Optimization Checklist

1. **High Request Latency**
   - Check vector DB response times
   - Reduce `TOP_K_RESULTS` in settings
   - Increase `SIMILARITY_THRESHOLD` to reduce comparisons

2. **High Error Rate**
   - Check logs for specific error patterns
   - Verify API key validity
   - Check rate limits with API provider

3. **Slow Ingestion**
   - Increase `CHUNK_SIZE` to reduce total chunks
   - Use batch ingest endpoint
   - Monitor vector DB insert times

---

## Testing Monitoring Setup

### Test All Monitoring Endpoints

```bash
# Health check
curl http://localhost:8001/health | jq .

# Metrics
curl http://localhost:8001/metrics | jq .

# With correlation ID
curl -H "X-Correlation-ID: test-123" \
  http://localhost:8001/embeddings \
  -d '{"text": "Hello world"}' | jq .
```

### Verify Structured Logging

Check logs contain JSON format:
```bash
# Logs should be valid JSON
docker logs mindclone | jq -r .correlation_id | head -5
```

---

## Troubleshooting

### Metrics Endpoint Returns Empty or Outdated

**Cause**: Service just started or no requests processed

**Solution**: Send some test requests first
```bash
curl http://localhost:8001/embeddings \
  -d '{"text": "test"}' \
  -H "Content-Type: application/json"
```

### Correlation ID Not in Logs

**Cause**: Request made without header, or logging config issue

**Solution**: Explicitly pass correlation ID
```bash
curl -H "X-Correlation-ID: my-id" \
  http://localhost:8001/health
```

### High Memory Usage with Extensive Logging

**Cause**: Too many requests generating large logs

**Solution**: 
- Reduce log level to WARNING
- Use log rotation in production
- Consider external log aggregation

---

## Production Deployment Checklist

- [ ] Set up health check monitoring (liveness probe)
- [ ] Configure readiness check (check /metrics for activity)
- [ ] Export metrics to Prometheus
- [ ] Set up log aggregation (ELK/Splunk)
- [ ] Configure alerting rules
- [ ] Create monitoring dashboard
- [ ] Document runbooks for common alerts
- [ ] Test failover and recovery scenarios
- [ ] Monitor vector DB storage growth
- [ ] Track API usage and costs
