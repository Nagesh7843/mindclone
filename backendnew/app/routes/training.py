# backendnew/app/routes/training.py

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Dict, Any

from backendnew.app.services.fine_tuning import fine_tuning_service
from backendnew.app.training_collector import training_collector
from backendnew.app.auto_trainer import auto_trainer
from backendnew.app.training_monitor import training_monitor
from backendnew.app.data_persistence import data_persistence

router = APIRouter()


class QAPair(BaseModel):
    question: str
    answer: str


class TrainingPayload(BaseModel):
    qa_pairs: List[QAPair] = Field(..., min_items=1)


@router.post("/prepare", tags=["Training"])
def prepare_training_data(payload: TrainingPayload):
    """Prepare training dataset from QA pairs"""
    try:
        qa_list = [{"question": p.question, "answer": p.answer} for p in payload.qa_pairs]
        file_path = fine_tuning_service.prepare_training_data(qa_list)
        
        return {
            "status": "ok",
            "training_file": file_path,
            "examples": len(qa_list),
            "next_steps": [
                "1. Visit https://aistudio.google.com/",
                "2. Upload the training file",
                "3. Start fine-tuning job",
                "4. Set FINE_TUNED_MODEL_NAME in .env once complete"
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/start", tags=["Training"])
def start_fine_tuning(base_model: str = "models/gemini-1.5-flash-001-tuning"):
    """Start fine-tuning job (requires training data prepared)"""
    try:
        training_file = "training_data/training_dataset.jsonl"
        result = fine_tuning_service.create_tuning_job(training_file, base_model)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status", tags=["Training"])
def get_training_status():
    """Get current training configuration"""
    from ..settings import settings
    
    collector_stats = training_collector.get_stats()
    
    return {
        "use_fine_tuned_model": settings.USE_FINE_TUNED_MODEL,
        "fine_tuned_model_name": settings.FINE_TUNED_MODEL_NAME,
        "base_model": settings.RAG_MODEL_NAME,
        "storage": "cloud" if settings.USE_CLOUD_STORAGE else "local",
        "collected_interactions": collector_stats["total_interactions"],
        "ready_for_training": collector_stats["ready_for_training"]
    }


@router.get("/collected/stats", tags=["Training"])
def get_collection_stats():
    """Get statistics about collected training data"""
    return training_collector.get_stats()


@router.post("/auto-train", tags=["Training"])
def auto_train_from_collected(background_tasks: BackgroundTasks):
    """Automatically export collected data and prepare for training"""
    try:
        stats = training_collector.get_stats()
        
        if not stats["ready_for_training"]:
            raise HTTPException(
                status_code=400,
                detail=f"Need at least 100 interactions, have {stats['total_interactions']}"
            )
        
        # Export training data
        training_file = training_collector.export_for_training()
        
        return {
            "status": "exported",
            "training_file": training_file,
            "examples": stats["total_interactions"],
            "next_steps": [
                f"1. Review training file: {training_file}",
                "2. Upload to https://aistudio.google.com/app/prompts/new_freeform",
                "3. Select 'Create new tuned model'",
                "4. Upload the JSONL file",
                "5. Choose base model: gemini-1.5-flash-001-tuning",
                "6. Start tuning (takes 1-4 hours)",
                "7. Copy model name (e.g., tunedModels/my-model-abc123)",
                "8. Update .env: FINE_TUNED_MODEL_NAME=tunedModels/...",
                "9. Restart server with USE_FINE_TUNED_MODEL=true"
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/training/start-auto-tuning")
async def start_auto_tuning():
    """
    Automatically prepare and initiate fine-tuning
    
    This endpoint:
    1. Checks if enough training data is collected (100+)
    2. Exports training data in Gemini format
    3. Returns upload instructions for AI Studio
    
    Future: Will automatically submit training job via Vertex AI
    """
    try:
        # Check if we have enough data
        if not auto_trainer.should_trigger_training():
            stats = training_collector.get_stats()
            return {
                "status": "insufficient_data",
                "current_examples": stats["total_interactions"],
                "required_examples": auto_trainer.training_threshold,
                "message": f"Need {auto_trainer.training_threshold - stats['total_interactions']} more interactions"
            }
        
        # Prepare training file
        training_file = auto_trainer.prepare_and_upload()
        
        # Trigger training (manual for now)
        result = auto_trainer.trigger_training(training_file)
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/training/monitor/enable")
async def enable_training_monitor():
    """
    Enable automatic training monitoring
    
    When enabled, the system will:
    - Check training data collection every hour
    - Automatically trigger training when 100+ interactions collected
    - Wait at least 24 hours between training runs
    """
    training_monitor.auto_train_enabled = True
    return {
        "status": "enabled",
        "message": "Automatic training monitor enabled",
        "monitor_status": training_monitor.get_status()
    }


@router.post("/training/monitor/disable")
async def disable_training_monitor():
    """Disable automatic training monitoring"""
    training_monitor.auto_train_enabled = False
    return {
        "status": "disabled",
        "message": "Automatic training monitor disabled",
        "monitor_status": training_monitor.get_status()
    }


@router.get("/training/monitor/status")
async def get_monitor_status():
    """Get current status of training monitor"""
    return training_monitor.get_status()


# ===================================================================
# DATA PERSISTENCE ENDPOINTS - PERMANENT STORAGE
# ===================================================================

@router.get("/training/data/storage-stats")
async def get_storage_stats():
    """
    Get storage statistics for all training data
    
    Shows:
    - Total interactions collected
    - File sizes (batches, backups, archives)
    - Storage breakdown
    - Total persistent storage used
    """
    return data_persistence.get_storage_stats()


@router.post("/training/data/verify-integrity")
async def verify_data_integrity():
    """
    Verify integrity of all training data files
    
    Checks:
    - Valid JSON format
    - No corrupted lines
    - File consistency
    
    Returns detailed report of any issues
    """
    results = data_persistence.verify_data_integrity()
    
    if results["corrupted_files"]:
        return {
            "status": "issues_found",
            "warning": f"{len(results['corrupted_files'])} corrupted files detected",
            "details": results
        }
    
    return {
        "status": "healthy",
        "message": f"All {results['valid_files']} files verified successfully",
        "details": results
    }


@router.post("/training/data/create-backup")
async def create_backup():
    """
    Manually create backup of current training data batch
    
    Includes:
    - File hash for integrity verification
    - Metadata about backup
    - Timestamp
    """
    try:
        from backendnew.app.training_collector import training_collector
        current_batch = training_collector.current_batch_file
        
        result = data_persistence.create_backup(current_batch, "Manual backup request")
        
        return {
            "status": "success",
            "message": "Backup created successfully",
            "backup_info": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/training/data/export-all")
async def export_all_data():
    """
    Export ALL training data as compressed archive
    
    Creates complete backup including:
    - All collected batches
    - Archives of old data
    - Verification reports
    - Manifest
    
    Perfect for cloud storage backup or data transfer
    """
    try:
        export_file = data_persistence.export_all_data()
        
        return {
            "status": "exported",
            "message": "All training data exported successfully",
            "export_file": export_file,
            "next_steps": [
                f"1. Download or backup: {export_file}",
                "2. Store in cloud (Google Drive, S3, OneDrive, etc.)",
                "3. This zip contains:",
                "   - All collected training data",
                "   - Archives of old data",
                "   - Complete metadata",
                "   - Verification report"
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/training/data/archive-old")
async def archive_old_data(days: int = 30):
    """
    Archive training data batches older than N days
    
    Archives are compressed to save space while keeping
    old data accessible if needed.
    
    Default: Archive batches older than 30 days
    """
    try:
        archived = data_persistence.archive_old_batches(days_old=days)
        
        if not archived:
            return {
                "status": "no_old_data",
                "message": f"No data older than {days} days found"
            }
        
        return {
            "status": "archived",
            "count": len(archived),
            "message": f"Archived {len(archived)} batch file(s)",
            "archived_files": archived
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/training/data/info")
async def get_data_info():
    """
    Get comprehensive information about training data persistence
    
    Shows:
    - Storage strategy
    - Backup locations
    - Data safety measures
    - How to recover data
    """
    stats = data_persistence.get_storage_stats()
    
    return {
        "status": "data_safe",
        "storage_strategy": {
            "primary": "training_data/collected/ - Daily JSONL batches",
            "backups": "training_data/backups/ - Automatic backups every 10 interactions",
            "archives": "training_data/archives/ - Compressed old data (30+ days)",
            "metadata": "training_data/metadata/ - File hashes and integrity info"
        },
        "data_safety": {
            "automatic_backups": "Every 10 interactions",
            "integrity_checks": "SHA256 hashing for verification",
            "archival": "Old data compressed and archived",
            "export": "Full backup exports available anytime"
        },
        "current_stats": stats,
        "recovery_instructions": [
            "1. All data is stored in training_data/ directory",
            "2. Use GET /training/data/storage-stats to see breakdown",
            "3. Use POST /training/data/export-all to backup everything",
            "4. Use POST /training/data/verify-integrity to check health",
            "5. Backups are stored for recovery purposes"
        ]
    }


# ===================================================================
# USER-SPECIFIC DATA ENDPOINTS
# ===================================================================

@router.get("/users/list")
async def list_all_users():
    """Get list of all users with collected data"""
    users = training_collector.get_all_users()
    
    user_stats = []
    for user_id in users:
        stats = training_collector.get_stats(user_id)
        user_stats.append({
            "user_id": user_id,
            "total_interactions": stats["total_interactions"],
            "batch_files": stats["batch_files"],
            "ready_for_training": stats["ready_for_training"]
        })
    
    return {
        "total_users": len(users),
        "users": user_stats
    }


@router.get("/users/{user_id}/stats")
async def get_user_stats(user_id: str):
    """Get statistics for a specific user"""
    stats = training_collector.get_stats(user_id)
    
    if stats["total_interactions"] == 0:
        return {
            "status": "no_data",
            "message": f"No data found for user {user_id}",
            "user_id": user_id
        }
    
    return {
        "status": "ok",
        "user_id": user_id,
        "total_interactions": stats["total_interactions"],
        "batch_files": stats["batch_files"],
        "ready_for_training": stats["ready_for_training"]
    }


@router.get("/users/{user_id}/data")
async def get_user_data(user_id: str):
    """Get all interactions for a specific user"""
    data = training_collector.get_user_data(user_id)
    
    if not data:
        return {
            "status": "no_data",
            "message": f"No interactions found for user {user_id}",
            "user_id": user_id
        }
    
    return {
        "status": "ok",
        "user_id": user_id,
        "total_interactions": len(data),
        "interactions": data
    }


@router.post("/users/{user_id}/export")
async def export_user_training(user_id: str):
    """Export training data for specific user"""
    try:
        training_file = training_collector.export_for_training(user_id=user_id)
        
        return {
            "status": "exported",
            "user_id": user_id,
            "training_file": training_file,
            "message": f"User {user_id} training data exported successfully"
        }
    except ValueError as e:
        return {
            "status": "insufficient_data",
            "user_id": user_id,
            "message": str(e)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/users/{user_id}")
async def delete_user_data(user_id: str):
    """
    Delete all data for a specific user (GDPR compliance)
    
    This action is permanent and cannot be undone.
    """
    try:
        success = training_collector.delete_user_data(user_id)
        
        if not success:
            raise HTTPException(status_code=404, detail=f"User {user_id} not found")
        
        return {
            "status": "deleted",
            "user_id": user_id,
            "message": f"All data for user {user_id} has been permanently deleted"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/users/{user_id}/auto-train")
async def trigger_user_training(user_id: str):
    """Export and prepare training data for specific user"""
    try:
        stats = training_collector.get_stats(user_id)
        
        if stats["total_interactions"] < 100:
            return {
                "status": "insufficient_data",
                "user_id": user_id,
                "current": stats["total_interactions"],
                "required": 100,
                "message": f"Need {100 - stats['total_interactions']} more interactions"
            }
        
        training_file = training_collector.export_for_training(user_id=user_id)
        
        return {
            "status": "ready_for_training",
            "user_id": user_id,
            "training_file": training_file,
            "examples": stats["total_interactions"],
            "next_steps": [
                "1. Go to https://aistudio.google.com/",
                "2. Create new tuned model",
                f"3. Upload: {training_file}",
                "4. Select base model: gemini-1.5-flash-001-tuning",
                "5. Start tuning (1-4 hours)",
                "6. Copy model ID from completion email",
                "7. Update .env with model ID"
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
