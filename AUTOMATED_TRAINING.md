# Automated Training Pipeline - Usage Guide

## Overview

MindClone now features a **fully automated training pipeline** that:
- 📊 Collects every user interaction (questions & answers)
- 💾 Stores training data in organized JSONL batches
- 🤖 Automatically triggers fine-tuning when ready
- 🔄 Seamlessly switches to your personalized model

---

## How It Works

### 1. Automatic Data Collection

Every time a user asks a question:
```
User asks → RAG generates answer → System logs Q&A pair → Cache result
```

Storage location: `training_data/collected/batch_YYYYMMDD.jsonl`

Format:
```json
{
  "question": "What is the capital of France?",
  "answer": "The capital of France is Paris...",
  "context": ["Retrieved document chunk 1", "chunk 2"],
  "metadata": {"timestamp": "2025-01-15T10:30:00", "cached": false}
}
```

### 2. Check Training Status

```bash
curl http://localhost:8001/training/collected/stats
```

Response:
```json
{
  "total_interactions": 150,
  "ready_for_training": true,
  "batch_files": ["batch_20250115.jsonl"],
  "threshold": 100
}
```

### 3. Manual Training Trigger

When you have 100+ interactions:

```bash
curl -X POST http://localhost:8001/training/start-auto-tuning
```

Response:
```json
{
  "status": "manual_upload_required",
  "training_file": "training_data/for_tuning/mindclone_training_20250115_103000.jsonl",
  "instructions": [
    "1. Go to https://aistudio.google.com/",
    "2. Click 'Create new tuned model'",
    "3. Upload: training_data/for_tuning/mindclone_training_20250115_103000.jsonl",
    "4. Base model: gemini-1.5-flash-001-tuning",
    "5. Start tuning",
    "6. Copy model ID when done",
    "7. Update FINE_TUNED_MODEL_NAME in .env"
  ]
}
```

### 4. Enable Auto-Training Monitor (Optional)

For fully hands-off operation:

```bash
curl -X POST http://localhost:8001/training/monitor/enable
```

The monitor will:
- ✅ Check every hour for new training data
- ✅ Auto-trigger training when 100+ interactions collected
- ✅ Wait 24 hours between training runs
- ✅ Export training files automatically

Check monitor status:
```bash
curl http://localhost:8001/training/monitor/status
```

---

## Complete Workflow

### Step 1: Use Your MindClone

Just use it normally! Ask questions via:
- Web UI: http://localhost:8001
- API: `POST /query`
- CLI: `python client/cli.py query "your question"`

The system automatically logs every interaction.

### Step 2: Wait for 100+ Interactions

Check progress anytime:
```bash
curl http://localhost:8001/training/collected/stats
```

### Step 3: Export Training Data

```bash
curl -X POST http://localhost:8001/training/start-auto-tuning
```

This generates a Gemini-compatible JSONL file.

### Step 4: Upload to Google AI Studio

1. Go to https://aistudio.google.com/
2. Click **"Create new tuned model"**
3. Upload the JSONL file from `training_data/for_tuning/`
4. Select base model: **gemini-1.5-flash-001-tuning**
5. Click **"Start tuning"** (takes 1-4 hours)

### Step 5: Update Configuration

Once training completes:

1. Copy your model ID (e.g., `tunedModels/my-mindclone-abc123`)
2. Update `.env`:
```env
FINE_TUNED_MODEL_NAME=tunedModels/my-mindclone-abc123
USE_FINE_TUNED_MODEL=true
```

3. Restart server:
```bash
# Stop current server (Ctrl+C)
uvicorn backendnew.app.main:app --reload --port 8001
```

### Step 6: Enjoy Your Personalized Model! 🎉

Your MindClone now uses the fine-tuned model that learned from YOUR data!

---

## API Endpoints

### Collection Management

**Get Stats**
```bash
GET /training/collected/stats
```

**Manual Export**
```bash
POST /training/auto-train
```

**Start Auto Training**
```bash
POST /training/start-auto-tuning
```

### Monitor Control

**Enable Auto-Training**
```bash
POST /training/monitor/enable
```

**Disable Auto-Training**
```bash
POST /training/monitor/disable
```

**Check Monitor Status**
```bash
GET /training/monitor/status
```

---

## Configuration Options

### Environment Variables

Add to `.env`:

```env
# Fine-tuning settings
FINE_TUNED_MODEL_NAME=tunedModels/your-model-id
USE_FINE_TUNED_MODEL=false  # Set to 'true' after training

# Auto-collection (always enabled)
MIN_TRAINING_EXAMPLES=100

# Auto-training monitor (optional)
AUTO_TRAINING_ENABLED=false  # Control via API instead
```

### Training Thresholds

Edit `backendnew/app/auto_trainer.py`:
```python
class AutoTrainer:
    def __init__(self):
        self.training_threshold = 100  # Minimum interactions
        self.check_interval = 3600     # Check every hour
```

---

## Data Management

### View Collected Data

```bash
# View today's batch
cat training_data/collected/batch_20250115.jsonl

# Count interactions
cat training_data/collected/*.jsonl | wc -l
```

### Export Training File

```bash
# Via API
curl -X POST http://localhost:8001/training/start-auto-tuning

# Manual check
ls -lh training_data/for_tuning/
```

### Clean Up Old Data

```bash
# Keep only recent batches
cd training_data/collected
rm batch_202401*.jsonl  # Remove old months
```

---

## Troubleshooting

### "Insufficient data" error

**Problem:** Less than 100 interactions collected

**Solution:** Keep using your MindClone! Check progress:
```bash
curl http://localhost:8001/training/collected/stats
```

### Training file not generated

**Problem:** Export fails or file empty

**Solution:**
1. Check logs: `tail -f logs/mindclone.log`
2. Verify data exists: `ls training_data/collected/`
3. Check permissions: `chmod -R 755 training_data/`

### Fine-tuned model not working

**Problem:** Model name incorrect or training incomplete

**Solution:**
1. Verify model ID in Google AI Studio
2. Check `.env` has correct `FINE_TUNED_MODEL_NAME`
3. Confirm `USE_FINE_TUNED_MODEL=true`
4. Restart server

### Monitor not triggering

**Problem:** Auto-training doesn't start

**Solution:**
1. Check monitor status: `GET /training/monitor/status`
2. Enable monitor: `POST /training/monitor/enable`
3. Check logs for errors: `tail -f logs/mindclone.log`

---

## Best Practices

### 1. Start with Manual Training

For your first model:
- Use manual export (`POST /training/start-auto-tuning`)
- Verify training data quality
- Confirm AI Studio upload works
- Enable auto-monitor only after success

### 2. Quality Over Quantity

- 100 diverse questions > 1000 similar questions
- Review exported JSONL before uploading
- Test different query types

### 3. Iterative Improvement

1. Train first model (100 interactions)
2. Use for 1 week
3. Collect 100+ more interactions
4. Retrain with combined data
5. Compare performance

### 4. Monitor Costs

- Gemini fine-tuning: ~$10-30 per model
- Training time: 1-4 hours
- Token usage: Check AI Studio billing

---

## Example: Complete Setup

```bash
# 1. Start server
cd c:\mindclone
.\venv\Scripts\Activate.ps1
uvicorn backendnew.app.main:app --reload --port 8001

# 2. Ingest your documents
curl -X POST http://localhost:8001/ingest/batch \
  -H "Content-Type: application/json" \
  -d '{"documents": [{"content": "Your knowledge here", "metadata": {"source": "docs"}}]}'

# 3. Ask questions (do this 100+ times)
curl -X POST http://localhost:8001/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is...?"}'

# 4. Check progress
curl http://localhost:8001/training/collected/stats

# 5. When ready, export
curl -X POST http://localhost:8001/training/start-auto-tuning

# 6. Upload to AI Studio (follow instructions)
# 7. Update .env with model ID
# 8. Restart server

# 9. Enjoy personalized responses!
curl -X POST http://localhost:8001/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Same question as before"}'
```

---

## Next Steps

1. **Start collecting data** - Just use your MindClone normally
2. **Monitor progress** - Check stats endpoint periodically
3. **Export when ready** - 100+ interactions = training time
4. **Fine-tune model** - Follow AI Studio instructions
5. **Deploy fine-tuned model** - Update config and restart
6. **Repeat** - Continuous improvement!

---

## Need Help?

- Check logs: `logs/mindclone.log`
- API docs: http://localhost:8001/docs
- Training guide: `FINE_TUNING.md`
- Monitor status: `GET /training/monitor/status`

**Your MindClone is now learning from every interaction! 🚀**
