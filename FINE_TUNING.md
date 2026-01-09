# Fine-Tuning & Cloud Storage Guide

## Overview

Your MindClone system now supports:
1. **Cloud Vector Storage** (Pinecone) - Scale beyond local ChromaDB
2. **Model Fine-Tuning** - Train Gemini on your specific data

## Cloud Storage Setup (Pinecone)

### 1. Get Pinecone API Key
- Sign up at https://www.pinecone.io/
- Create a free account (100k vectors free)
- Get your API key from dashboard

### 2. Configure Environment
Add to `.env`:
```env
PINECONE_API_KEY=your-pinecone-key
PINECONE_INDEX_NAME=mindclone-vectors
USE_CLOUD_STORAGE=true
```

### 3. Benefits
- Unlimited scalability (millions of vectors)
- Multi-region deployment
- Automatic backups
- Low latency global search

## Model Fine-Tuning

### What is Fine-Tuning?
Instead of just retrieving documents (RAG), you **actually train** Gemini on your data so it learns your domain.

### Fine-Tuning vs RAG

| Feature | RAG (Current) | Fine-Tuning |
|---------|---------------|-------------|
| Speed | Fast (no training) | Slow (hours to train) |
| Data needs | Works with any amount | Needs 100+ examples |
| Cost | Pay per API call | Training cost + inference |
| Customization | Limited | Deep domain knowledge |
| Updates | Add docs anytime | Retrain needed |

### When to Fine-Tune?
- You have 100+ high-quality Q&A pairs
- Need consistent style/tone
- Domain-specific terminology
- Reduce prompt tokens (no context needed)

### How to Fine-Tune

#### Step 1: Prepare Training Data
```powershell
# Collect your Q&A pairs
$qa = @(
    @{question="What is MindClone?"; answer="MindClone is a RAG system..."},
    @{question="How do I ingest data?"; answer="Use POST /ingest/ endpoint..."}
    # ... 100+ more examples
) | ConvertTo-Json

Invoke-RestMethod -Uri http://127.0.0.1:8001/training/prepare `
  -Method POST -Body $qa -ContentType "application/json"
```

#### Step 2: Upload to Google AI Studio
1. Visit https://aistudio.google.com/
2. Go to "Tuned Models"
3. Click "New tuned model"
4. Upload `training_data/training_dataset.jsonl`
5. Select base model: `gemini-1.5-flash-001-tuning`
6. Start training (takes 1-4 hours)

#### Step 3: Use Fine-Tuned Model
Once training completes, update `.env`:
```env
FINE_TUNED_MODEL_NAME=tunedModels/your-model-id-12345
USE_FINE_TUNED_MODEL=true
```

Restart server → queries now use your fine-tuned model!

## Hybrid Approach (Best)

Use both RAG + Fine-Tuned Model:
1. **Fine-tune** on your core knowledge (100+ examples)
2. **RAG** for dynamic, frequently changing docs
3. Fine-tuned model understands your domain
4. RAG provides fresh context for specific queries

## API Endpoints

### Prepare Training Data
```bash
POST /training/prepare
{
  "qa_pairs": [
    {"question": "...", "answer": "..."},
    {"question": "...", "answer": "..."}
  ]
}
```

### Check Status
```bash
GET /training/status
```

### Start Fine-Tuning
```bash
POST /training/start?base_model=models/gemini-1.5-flash-001-tuning
```

## Cost Comparison

### RAG Only (Current)
- Embedding: $0.00001/1K chars
- Generation: $0.00075/1K output tokens
- Storage: Free (local) or $0.70/GB/month (Pinecone)

### Fine-Tuning + Inference
- Training: $3-10 per job (one-time)
- Inference: $0.001/1K tokens (50% cheaper)
- No embedding costs needed
- Update cost: Retrain from scratch

## Recommendations

### Small Dataset (<1000 docs)
→ Use RAG only (current setup)

### Medium Dataset (1K-10K docs)
→ Use Cloud Storage (Pinecone) + RAG

### Large Dataset + Consistent Domain
→ Fine-tune model + Cloud Storage

### Enterprise
→ Fine-tuned model + RAG + Redis cache + Multi-region

## Example: Customer Support Bot

```python
# 1. Collect 500 support conversations
qa_pairs = [
    {"question": "How do I reset password?", "answer": "Go to Settings..."},
    # ... 500 more
]

# 2. Prepare training data
response = client.post("/training/prepare", json={"qa_pairs": qa_pairs})

# 3. Upload to AI Studio and train (manual step)

# 4. Update .env with fine-tuned model

# 5. Now your bot understands your support style!
```

## Monitoring Fine-Tuned Models

Add to Grafana:
```promql
# Compare RAG vs fine-tuned latency
rate(mindclone_http_request_duration_seconds_sum{endpoint="/query/"}[5m])

# Track which mode is used
mindclone_queries_processed_total
```

## Migration Path

1. **Week 1**: Use RAG (current)
2. **Week 2**: Collect user queries + good answers
3. **Week 3**: Prepare 100+ training examples
4. **Week 4**: Fine-tune first model
5. **Week 5**: A/B test RAG vs fine-tuned
6. **Week 6**: Enable fine-tuned for production

## Resources

- Google AI Studio: https://aistudio.google.com/
- Pinecone Docs: https://docs.pinecone.io/
- Gemini Fine-Tuning: https://ai.google.dev/gemini-api/docs/model-tuning
- Training Data Guidelines: https://ai.google.dev/gemini-api/docs/model-tuning/guidelines
