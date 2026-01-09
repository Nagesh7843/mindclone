# Grafana Dashboard Setup

## Auto-provisioned Dashboard

The MindClone Grafana dashboard is automatically loaded when you start the compose stack.

### Quick Start

```powershell
$env:GENAI_API_KEY = "your-key"
docker compose up -d
```

Visit http://localhost:3000 (admin/admin) → the dashboard loads automatically.

## Dashboard Panels

### Overview Row
- **Request Rate**: All HTTP requests per second, color-coded by status
- **Success Rate**: Percentage of 2xx responses (green > 95%, yellow > 90%)
- **Error Rate**: Percentage of 4xx/5xx errors (green < 5%, red > 10%)
- **Request Latency P95**: 95th percentile response times by endpoint

### Usage Row
- **Embeddings Generated**: Rate of embedding generation calls
- **Documents Ingested**: Rate of document ingestion
- **Queries Processed**: Rate of RAG query requests

### Analysis Row
- **Request Breakdown**: Pie chart showing traffic distribution by endpoint
- **Total Counters**: Table of cumulative metrics since startup

## Manual Import (Alternative)

If auto-provisioning doesn't work:
1. Open Grafana → Dashboards → Import
2. Upload `grafana/dashboards/mindclone.json`
3. Select Prometheus data source
4. Click Import

## PromQL Queries Reference

### Request rate by endpoint
```promql
rate(mindclone_http_requests_total[5m])
```

### Success rate percentage
```promql
sum(rate(mindclone_http_requests_total{status=~"2.."}[5m])) 
/ sum(rate(mindclone_http_requests_total[5m])) * 100
```

### P95 latency
```promql
histogram_quantile(0.95, 
  rate(mindclone_http_request_duration_seconds_bucket[5m]))
```

### Embeddings rate
```promql
rate(mindclone_embeddings_generated_total[5m])
```

### Total documents ingested
```promql
mindclone_documents_ingested_total
```

## Alerting Rules (Optional)

Add to `prometheus.yml`:
```yaml
rule_files:
  - /etc/prometheus/alerts.yml

alerting:
  alertmanagers:
    - static_configs:
        - targets: ['alertmanager:9093']
```

Create `alerts.yml`:
```yaml
groups:
  - name: mindclone
    interval: 30s
    rules:
      - alert: HighErrorRate
        expr: sum(rate(mindclone_http_requests_total{status=~"[45].."}[5m])) / sum(rate(mindclone_http_requests_total[5m])) > 0.05
        for: 5m
        annotations:
          summary: "High error rate detected"
          
      - alert: HighLatency
        expr: histogram_quantile(0.95, rate(mindclone_http_request_duration_seconds_bucket[5m])) > 2
        for: 5m
        annotations:
          summary: "P95 latency exceeded 2 seconds"
```

## Customization

Edit `grafana/dashboards/mindclone.json` to:
- Add custom panels
- Change refresh intervals
- Adjust thresholds
- Add annotations

Changes auto-reload in Grafana within 10 seconds.
