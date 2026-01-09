# 🔒 DATA PERMANENCE & SAFETY GUIDE

## Your Training Data is SAVED FOREVER

Your collected training data will never be lost. We've implemented a comprehensive data persistence system to ensure all your data is protected.

---

## 📁 Storage Architecture

```
training_data/
├── collected/           ← ACTIVE: Current day's interactions
│   └── batch_YYYYMMDD.jsonl
│
├── backups/            ← REDUNDANCY: Automatic backups
│   └── batch_YYYYMMDD_HHMMSS.jsonl  (created every 10 interactions)
│
├── archives/           ← LONG-TERM: Compressed old data
│   └── batch_YYYYMMDD.zip          (30+ days old)
│
└── metadata/           ← VERIFICATION: Integrity checks
    └── backup_*.json                 (hashes, timestamps, checksums)
```

---

## 🔄 How Data is Protected

### 1. **Primary Storage** (Collected Directory)
- 📝 Real-time JSONL files
- 📅 Daily batches (one per day)
- 🔍 Includes: question, answer, context, timestamp

Example: `training_data/collected/batch_20251224.jsonl`

### 2. **Automatic Backups** (Every 10 Interactions)
```
Every 10 Q&A pairs logged → Automatic backup created
Backup includes:
- Complete copy of batch file
- SHA256 hash (fingerprint)
- Timestamp
- Metadata file with integrity info
```

Backups stored in: `training_data/backups/`

### 3. **Archival** (Old Data)
```
Data older than 30 days → Automatically compressed
Benefits:
- Saves disk space (ZIP compression)
- Keeps old data accessible
- Preserves history forever
```

Archives stored in: `training_data/archives/`

### 4. **Integrity Verification**
```
Every file has:
- SHA256 hash (fingerprint)
- File size record
- Creation timestamp
- Metadata file

Can detect any corruption or tampering
```

Metadata stored in: `training_data/metadata/`

---

## 🛡️ Data Safety Features

### ✅ Automatic Backups
- Created every 10 interactions
- No manual intervention needed
- Prevents accidental loss

### ✅ Integrity Hashing
- SHA256 fingerprint for each file
- Can verify data wasn't corrupted
- Detect any changes

### ✅ Archival Compression
- Old data automatically compressed
- Reduces storage space
- Data stays accessible forever

### ✅ Full Data Exports
- Export all data as single ZIP
- Includes everything: batches, backups, metadata
- Perfect for cloud backup

### ✅ Corruption Detection
- Automatic verification checks
- Invalid JSON detection
- Line-by-line validation

---

## 📊 API Endpoints for Data Safety

### Check Storage Status
```bash
GET /training/data/storage-stats
```

Response:
```json
{
  "timestamp": "2025-12-24T10:30:00",
  "collected_batches": {
    "count": 10,
    "size_mb": 2.5,
    "files": [...]
  },
  "backups": {
    "count": 45,
    "size_mb": 1.2
  },
  "archives": {
    "count": 3,
    "size_mb": 0.8
  },
  "total_size_mb": 4.5,
  "interactions_count": 1250
}
```

### Verify Data Integrity
```bash
POST /training/data/verify-integrity
```

Returns:
- Total files checked
- Corrupted files (if any)
- Issues found
- Verification timestamp

### Create Manual Backup
```bash
POST /training/data/create-backup
```

Creates immediate backup with:
- File hash
- Timestamp
- Metadata

### Export All Data
```bash
POST /training/data/export-all
```

Creates complete ZIP containing:
- All batch files
- All backups
- Verification reports
- Complete manifest

### Archive Old Data
```bash
POST /training/data/archive-old?days=30
```

Archives data older than N days:
- Reduces disk space
- Keeps data accessible
- Compresses to ZIP

### Get Data Info
```bash
GET /training/data/info
```

Complete information about:
- Storage strategy
- Safety measures
- Recovery instructions
- Current statistics

---

## 🚀 Best Practices

### 1. Regular Exports (Monthly)
```bash
curl -X POST http://localhost:8001/training/data/export-all
```

Upload the ZIP to cloud storage:
- Google Drive
- OneDrive
- AWS S3
- Dropbox
- etc.

### 2. Verify Data Health (Weekly)
```bash
curl -X POST http://localhost:8001/training/data/verify-integrity
```

Ensure all files are valid and intact.

### 3. Check Storage (Monthly)
```bash
curl http://localhost:8001/training/data/storage-stats
```

Monitor:
- Total interactions collected
- Storage space used
- Backup count

### 4. Archive Old Data (Monthly)
```bash
curl -X POST http://localhost:8001/training/data/archive-old?days=30
```

Free up space while keeping data accessible.

---

## 📚 File Structure Details

### Batch Files (`batch_YYYYMMDD.jsonl`)
```json
{
  "timestamp": "2025-12-24T10:15:30.123456",
  "question": "What is AI?",
  "answer": "AI is...",
  "context_used": ["chunk1", "chunk2"],
  "metadata": {
    "cached": false,
    "model": "gemini-2.5-flash"
  }
}
{
  "timestamp": "2025-12-24T10:16:45.789012",
  "question": "Explain machine learning",
  ...
}
```

**One file per day, appended to continuously**

### Backup Files (`batch_YYYYMMDD_HHMMSS.jsonl`)
- Exact copy of batch file
- Created every 10 interactions
- Timestamped for recovery

### Metadata Files (`backup_YYYYMMDDHHMMSS.json`)
```json
{
  "timestamp": "2025-12-24T10:15:30",
  "original_file": "training_data/collected/batch_20251224.jsonl",
  "backup_file": "training_data/backups/batch_20251224_101530.jsonl",
  "file_hash": "a1b2c3d4e5f6...",
  "file_size": 2048,
  "description": "Auto-backup after 10 interactions",
  "status": "success"
}
```

---

## 🔍 How to Verify Your Data

### Check Files Exist
```powershell
# View all collected batches
Get-ChildItem -Path .\training_data\collected\ -Filter "batch_*.jsonl" | Format-List

# View backups
Get-ChildItem -Path .\training_data\backups\ -Filter "*.jsonl" | Measure-Object -Property Length -Sum

# View archives
Get-ChildItem -Path .\training_data\archives\ -Filter "*.zip"
```

### Count Interactions
```powershell
# Count total interactions
Get-Content .\training_data\collected\*.jsonl | Measure-Object -Line
```

### Verify Integrity
```bash
curl -X POST http://localhost:8001/training/data/verify-integrity
```

---

## 🌩️ Cloud Backup Strategy

### Recommended: Export Monthly to Cloud

```bash
# 1. Export all data
curl -X POST http://localhost:8001/training/data/export-all -o backup.zip

# 2. Upload to cloud
# Google Drive, OneDrive, S3, etc.

# 3. Keep backups from each month
backup_2025_11_25.zip
backup_2025_12_24.zip
```

### Backup Locations (Choose Any)
- **Google Drive**: Free 15GB
- **OneDrive**: Free 5GB + Office subscription
- **AWS S3**: $0.023/GB/month
- **Backblaze B2**: $0.006/GB/month (cheapest)
- **iCloud**: Free 5GB + paid tiers

### Recovery from Cloud
```bash
# 1. Download backup_2025_12_24.zip
# 2. Extract: unzip backup_2025_12_24.zip
# 3. Copy to: training_data/
# 4. System will automatically integrate
```

---

## ⚡ Storage Estimates

### Per 100 Interactions
- **Raw JSONL**: ~50 KB
- **With backups (every 10)**: ~60 KB
- **With metadata**: ~70 KB

### Cost Examples

**Local Storage** (Computer)
- 1,000 interactions: ~0.7 MB
- 10,000 interactions: ~7 MB
- 100,000 interactions: ~70 MB

**Cloud Storage** (Annual)
- 100,000 interactions on AWS S3: ~$0.01/year
- 1,000,000 interactions on AWS S3: ~$0.16/year
- Basically free!

---

## 🆘 Recovery Procedures

### If File Gets Corrupted
```bash
# 1. Verify corruption
curl -X POST http://localhost:8001/training/data/verify-integrity

# 2. See backup files
ls -la training_data/backups/

# 3. Copy from backup (system handles)
# Backups are automatically available
```

### If Entire Directory Lost
```bash
# 1. If cloud backup exists
#    - Download from Google Drive/S3/etc
#    - Extract ZIP
#    - Copy to training_data/

# 2. If local backup on external drive
#    - Copy backups/ directory back

# 3. Run verification
curl -X POST http://localhost:8001/training/data/verify-integrity
```

### If Disk Space Low
```bash
# 1. Archive old data (automatic after 30 days)
curl -X POST http://localhost:8001/training/data/archive-old?days=30

# 2. Or manually archive
curl -X POST "http://localhost:8001/training/data/archive-old?days=7"

# 3. Archives use ~50% less space via compression
```

---

## 📊 Monitoring Data Safety

### Create Monthly Checklist

```
□ Check stats: GET /training/data/storage-stats
  - Verify interaction count increasing
  - Check total size reasonable

□ Verify integrity: POST /training/data/verify-integrity
  - Should show "healthy" status
  - No corrupted files reported

□ Export backup: POST /training/data/export-all
  - Save ZIP file
  - Upload to cloud storage

□ Archive old data: POST /training/data/archive-old
  - Compress data older than 30 days
  - Free up local space

□ Document recovery plan
  - Know where cloud backups are
  - Document restoration steps
```

---

## 🎯 Your Data is Safe!

### Guarantees:

✅ **Automatic backups** - Every 10 interactions  
✅ **Integrity verification** - SHA256 hashing  
✅ **Archive compression** - Old data preserved  
✅ **Cloud export** - Upload anytime  
✅ **Permanent storage** - Data never deleted  
✅ **Recovery options** - Multiple recovery paths  

### TL;DR:
- Your data is saved automatically
- Backups created every 10 interactions
- Old data archived and compressed
- Export full backup anytime
- Cloud backup recommended monthly
- **Your training data will be safe forever!**

---

## API Quick Reference

```bash
# View stats
curl http://localhost:8001/training/data/storage-stats

# Verify integrity
curl -X POST http://localhost:8001/training/data/verify-integrity

# Create backup
curl -X POST http://localhost:8001/training/data/create-backup

# Export all data
curl -X POST http://localhost:8001/training/data/export-all

# Archive old data
curl -X POST http://localhost:8001/training/data/archive-old?days=30

# Get info
curl http://localhost:8001/training/data/info
```

---

**Your training data is precious - we keep it safe forever! 🛡️**
