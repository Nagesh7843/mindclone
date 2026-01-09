# 👥 SEPARATE USER DATA - COMPLETE GUIDE

**Status**: ✅ FULLY IMPLEMENTED

Your system now supports **separate user data storage**. Each user's conversations are kept in their own directory with independent tracking and management.

---

## 📁 Storage Structure

```
training_data/collected/
├── user_1/                    ← User 1's data
│   ├── batch_20251224.jsonl
│   └── batch_20251223.jsonl
│
├── user_2/                    ← User 2's data
│   ├── batch_20251224.jsonl
│   └── batch_20251223.jsonl
│
├── user_3/                    ← User 3's data
│   └── batch_20251224.jsonl
│
└── default/                   ← Default (no user_id specified)
    └── batch_20251224.jsonl
```

**Each user has their own folder with daily batches!**

---

## 🚀 How to Use

### Option 1: API Request with User ID
```bash
curl -X POST http://localhost:8001/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is AI?", "user_id": "user_12345"}'
```

### Option 2: Without User ID (Uses "default")
```bash
curl -X POST http://localhost:8001/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is AI?"}'
```

### Option 3: Python Client
```python
import requests

response = requests.post(
    "http://localhost:8001/query",
    json={
        "question": "What is AI?",
        "user_id": "john_doe"  # User identifier
    }
)
```

---

## 📊 User Management API

### 1. List All Users
```bash
GET /training/users/list
```

Response:
```json
{
  "total_users": 3,
  "users": [
    {
      "user_id": "user_1",
      "total_interactions": 150,
      "batch_files": 2,
      "ready_for_training": true
    },
    {
      "user_id": "user_2",
      "total_interactions": 75,
      "batch_files": 1,
      "ready_for_training": false
    },
    {
      "user_id": "user_3",
      "total_interactions": 200,
      "batch_files": 3,
      "ready_for_training": true
    }
  ]
}
```

### 2. Get User Stats
```bash
GET /training/users/{user_id}/stats
```

Example:
```bash
GET /training/users/john_doe/stats
```

Response:
```json
{
  "status": "ok",
  "user_id": "john_doe",
  "total_interactions": 150,
  "batch_files": 2,
  "ready_for_training": true
}
```

### 3. Get User Data
```bash
GET /training/users/{user_id}/data
```

Returns all interactions for that user:
```json
{
  "status": "ok",
  "user_id": "john_doe",
  "total_interactions": 150,
  "interactions": [
    {
      "timestamp": "2025-12-24T10:15:30",
      "question": "What is AI?",
      "answer": "AI is...",
      "context_used": [...],
      "metadata": {"user_id": "john_doe"}
    },
    ...
  ]
}
```

### 4. Export User Training Data
```bash
POST /training/users/{user_id}/export
```

Example:
```bash
POST /training/users/jane_smith/export
```

Response:
```json
{
  "status": "exported",
  "user_id": "jane_smith",
  "training_file": "training_data/mindclone_training_jane_smith_20251224_103000.jsonl",
  "message": "User jane_smith training data exported successfully"
}
```

### 5. Delete User Data (GDPR)
```bash
DELETE /training/users/{user_id}
```

Example:
```bash
DELETE /training/users/old_user_123
```

Response:
```json
{
  "status": "deleted",
  "user_id": "old_user_123",
  "message": "All data for user old_user_123 has been permanently deleted"
}
```

### 6. Auto-Train for Specific User
```bash
POST /training/users/{user_id}/auto-train
```

Example:
```bash
POST /training/users/alice_johnson/auto-train
```

Response:
```json
{
  "status": "ready_for_training",
  "user_id": "alice_johnson",
  "training_file": "training_data/mindclone_training_alice_johnson_20251224.jsonl",
  "examples": 150,
  "next_steps": [
    "1. Go to https://aistudio.google.com/",
    "2. Create new tuned model",
    "3. Upload: training_data/mindclone_training_alice_johnson_20251224.jsonl",
    "4. Select base model: gemini-1.5-flash-001-tuning",
    "5. Start tuning (1-4 hours)",
    "6. Copy model ID from completion email",
    "7. Update .env with model ID"
  ]
}
```

---

## 🔑 User ID Strategies

### Option 1: Email Address
```bash
user_id = "user@example.com"
```
✅ Unique  
✅ Identifiable  
✅ GDPR-friendly

### Option 2: UUID
```bash
user_id = "550e8400-e29b-41d4-a716-446655440000"
```
✅ Guaranteed unique  
✅ Privacy-preserving  
✅ No personal info

### Option 3: Username
```bash
user_id = "john_doe_123"
```
✅ Human-readable  
✅ Easy to manage  
⚠️ Need to handle changes

### Option 4: Session ID
```bash
user_id = "session_abc123def456"
```
✅ Tracks sessions  
✅ Allows anonymous users  
✅ Can group sessions by user later

---

## 💾 Data Storage Breakdown

### Per User Storage
```
1 user, 100 interactions     → 50 KB
1 user, 1000 interactions    → 500 KB
1 user, 10000 interactions   → 5 MB

10 users, 1000 each          → 5 MB
100 users, 1000 each         → 50 MB
1000 users, 1000 each        → 500 MB
```

**Very efficient!**

---

## 🔐 Privacy & Compliance

### GDPR Compliance
Users can request data deletion:
```bash
DELETE /training/users/{user_id}
```

**Permanently removes:**
- ✅ All interactions
- ✅ All backups
- ✅ All metadata
- ✅ Training files

### Data Privacy
Each user's data:
- ✅ Separate directory
- ✅ Separate batch files
- ✅ User ID in metadata
- ✅ Easy to audit
- ✅ Simple to isolate

### Data Portability
Export user data:
```bash
POST /training/users/{user_id}/export
```

Returns complete JSONL file with all interactions.

---

## 📋 Use Cases

### 1. Multi-User SaaS Platform
```
Request: POST /query
  - user_id: "customer_123"
  - question: "What is...?"

Result: Data saved to training_data/collected/customer_123/
Each customer's data completely separate
```

### 2. Multiple AI Assistants
```
Request: POST /query
  - user_id: "assistant_support"
  - question: "How to reset password?"

Request: POST /query
  - user_id: "assistant_sales"
  - question: "What are pricing plans?"

Data saved separately for each assistant
```

### 3. Analytics & Insights
```
GET /training/users/list
  → See all users
  → Count interactions per user
  → Find power users
  → Identify bottlenecks
```

### 4. Per-User Fine-Tuning
```
POST /training/users/customer_456/auto-train
  → Export customer's specific data
  → Fine-tune model on their interactions
  → Deploy personalized model for that customer
```

---

## 🔄 Complete Workflow Example

### Step 1: Multiple Users Ask Questions
```bash
# User 1
curl -X POST http://localhost:8001/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is ML?", "user_id": "alice"}'

# User 2
curl -X POST http://localhost:8001/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Explain NLP", "user_id": "bob"}'

# User 3
curl -X POST http://localhost:8001/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is NLP?", "user_id": "charlie"}'
```

### Step 2: Check User Stats
```bash
curl http://localhost:8001/training/users/list
```

Output shows:
- alice: 25 interactions
- bob: 15 interactions
- charlie: 30 interactions

### Step 3: Export User Data
```bash
# Export alice's data (100+ interactions ready)
curl -X POST http://localhost:8001/training/users/alice/auto-train
```

### Step 4: Fine-Tune User Model
```bash
# Upload exported file to Google AI Studio
# Train model specifically on alice's interactions
# Deploy alice's personalized model
```

### Step 5: Delete User Data (on request)
```bash
# User charlie wants to leave
curl -X DELETE http://localhost:8001/training/users/charlie
# All charlie's data permanently deleted
```

---

## 📊 Admin Dashboard Queries

### Get Total Platform Usage
```bash
curl http://localhost:8001/training/users/list | jq '.users | map(.total_interactions) | add'
```

### Find Heavy Users
```bash
curl http://localhost:8001/training/users/list | jq '.users | sort_by(.total_interactions) | reverse | .[0:10]'
```

### Check Ready for Training
```bash
curl http://localhost:8001/training/users/list | jq '.users | map(select(.ready_for_training == true))'
```

### Count Active Users
```bash
curl http://localhost:8001/training/users/list | jq '.total_users'
```

---

## 🔧 Configuration for Deployment

### Set User ID in Web UI
```javascript
// In web/index.html
const userId = localStorage.getItem('user_id') || generateUUID();

const response = await fetch('/query', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    question: userInput,
    user_id: userId  // Include user ID
  })
});
```

### Django Integration
```python
# In Django view
user_id = request.user.id  # or request.user.email

response = requests.post(
    'http://localhost:8001/query',
    json={
        'question': question,
        'user_id': str(user_id)
    }
)
```

### FastAPI Integration
```python
@app.post("/ask")
async def ask(question: str, user: User = Depends(get_current_user)):
    response = requests.post(
        'http://localhost:8001/query',
        json={
            'question': question,
            'user_id': user.id
        }
    )
    return response.json()
```

---

## 📈 Monitoring Per User

### Track User Progress
```bash
# Monday
curl http://localhost:8001/training/users/john/stats
→ 10 interactions

# Wednesday
curl http://localhost:8001/training/users/john/stats
→ 50 interactions

# Friday
curl http://localhost:8001/training/users/john/stats
→ 100 interactions → READY FOR TRAINING!
```

### Usage Metrics
```bash
curl http://localhost:8001/training/users/list | jq '.users | map({
  user_id,
  interactions: .total_interactions,
  percentage: (.total_interactions / 100 * 100)
})'
```

---

## 🛡️ Backup Strategy Per User

All users' data:
- ✅ Backed up automatically (every 10 interactions)
- ✅ Archived after 30 days
- ✅ Integrity verified
- ✅ Can be exported individually
- ✅ Can be recovered individually

### Export All Users
```bash
POST /training/data/export-all
→ Creates ZIP with all users' data
```

### Export Specific User
```bash
POST /training/users/{user_id}/export
→ Creates ZIP with only that user's data
```

---

## 🎯 Quick Reference

| Operation | Endpoint | Method |
|-----------|----------|--------|
| List users | `/training/users/list` | GET |
| User stats | `/training/users/{id}/stats` | GET |
| User data | `/training/users/{id}/data` | GET |
| Export user | `/training/users/{id}/export` | POST |
| Delete user | `/training/users/{id}` | DELETE |
| Auto-train user | `/training/users/{id}/auto-train` | POST |

---

## ✨ Summary

Your system now supports:

✅ **Separate user directories** - Each user's own folder  
✅ **User ID in metadata** - Track who said what  
✅ **User-specific exports** - Export one user's data  
✅ **User-specific training** - Train model per user  
✅ **GDPR compliance** - Delete user data on request  
✅ **Admin visibility** - List all users and their stats  
✅ **Individual backups** - Each user's data protected  
✅ **Per-user monitoring** - Track each user's progress  

**Multi-user support fully implemented! 👥**
