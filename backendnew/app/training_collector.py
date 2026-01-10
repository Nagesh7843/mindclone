# backendnew/app/training_collector.py

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

# Import persistence manager (circular import prevention)
persistence_manager = None

def get_persistence_manager():
    """Lazy load persistence manager to avoid circular imports"""
    global persistence_manager
    if persistence_manager is None:
        from backendnew.app.data_persistence import data_persistence
        persistence_manager = data_persistence
    return persistence_manager


class TrainingDataCollector:
    """Automatically collect Q&A pairs for model fine-tuning"""
    
    def __init__(self, storage_path: str = "training_data/collected"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.conversation_history: List[Dict[str, Any]] = []
    
    def _get_user_batch_file(self, user_id: str = "default") -> Path:
        """Get batch file path for a specific user"""
        user_path = self.storage_path / user_id
        user_path.mkdir(parents=True, exist_ok=True)
        return user_path / f"batch_{datetime.now().strftime('%Y%m%d')}.jsonl"
    
    def log_interaction(self, question: str, answer: str, context: List[str], metadata: Dict[str, Any] = None, user_id: str = "default"):
        """Log a user interaction for training"""
        
        # Get user's batch file
        batch_file = self._get_user_batch_file(user_id)
        
        # Add user_id to metadata
        if metadata is None:
            metadata = {}
        metadata["user_id"] = user_id
        
        interaction = {
            "timestamp": datetime.now().isoformat(),
            "question": question,
            "answer": answer,
            "context_used": context,
            "metadata": metadata
        }
        
        # Append to user's daily batch file (persistent storage)
        with open(batch_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(interaction) + "\n")
        
        # PERMANENTLY save: Create backup after every 10 interactions
        user_stats = self.get_stats(user_id)
        if user_stats["total_interactions"] % 10 == 0:
            try:
                pm = get_persistence_manager()
                pm.create_backup(batch_file, f"Auto-backup for user {user_id} after 10 interactions")
            except Exception as e:
                logger.warning(f"Failed to create backup for user {user_id}: {e}")
        
        self.conversation_history.append(interaction)
        logger.info(f"Logged training interaction for user {user_id}: {question[:50]}...")
    
    def get_training_ready_data(self, min_interactions: int = 100, user_id: str = None) -> Dict[str, Any]:
        """Get data ready for fine-tuning (for specific user or all users)"""
        
        # Collect all batch files
        all_interactions = []
        
        if user_id:
            # Get only specific user's data
            user_path = self.storage_path / user_id
            if user_path.exists():
                for batch_file in user_path.glob("batch_*.jsonl"):
                    with open(batch_file, "r", encoding="utf-8") as f:
                        for line in f:
                            if line.strip():
                                all_interactions.append(json.loads(line))
        else:
            # Get all users' data (from all subdirectories)
            for batch_file in self.storage_path.glob("*/batch_*.jsonl"):
                with open(batch_file, "r", encoding="utf-8") as f:
                    for line in f:
                        if line.strip():
                            all_interactions.append(json.loads(line))
        
        if len(all_interactions) < min_interactions:
            return {
                "ready": False,
                "collected": len(all_interactions),
                "needed": min_interactions,
                "message": f"Need {min_interactions - len(all_interactions)} more interactions"
            }
        
        # Prepare for Gemini fine-tuning format
        training_examples = []
        for interaction in all_interactions:
            # Format: user question -> model answer
            example = {
                "messages": [
                    {"role": "user", "content": interaction["question"]},
                    {"role": "model", "content": interaction["answer"]}
                ]
            }
            training_examples.append(example)
        
        return {
            "ready": True,
            "collected": len(all_interactions),
            "examples": training_examples,
            "message": "Ready for fine-tuning"
        }
    
    def export_for_training(self, output_file: str = None, user_id: str = None) -> str:
        """Export collected data as training JSONL (for specific user or all users)"""
        
        if not output_file:
            user_suffix = f"_{user_id}" if user_id else "_all_users"
            output_file = f"training_data/mindclone_training{user_suffix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"
        
        data = self.get_training_ready_data(min_interactions=1, user_id=user_id)
        
        if not data["ready"]:
            raise ValueError(f"Not enough data: {data['message']}")
        
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, "w", encoding="utf-8") as f:
            for example in data["examples"]:
                f.write(json.dumps(example) + "\n")
        
        logger.info(f"Exported {len(data['examples'])} training examples to {output_path}")
        return str(output_path)
    
    def get_stats(self, user_id: str = None) -> Dict[str, Any]:
        """Get collection statistics (for specific user or all users)"""
        
        total = 0
        files = []
        
        if user_id:
            # Get only specific user's stats
            user_path = self.storage_path / user_id
            if user_path.exists():
                files = list(user_path.glob("batch_*.jsonl"))
        else:
            # Get all users' stats
            files = list(self.storage_path.glob("*/batch_*.jsonl"))
        
        for batch_file in files:
            with open(batch_file, "r", encoding="utf-8") as f:
                total += sum(1 for line in f if line.strip())
        
        return {
            "total_interactions": total,
            "batch_files": len(files),
            "user_id": user_id or "all_users",
            "ready_for_training": total >= 100
        }
    
    def get_all_users(self) -> List[str]:
        """Get list of all users who have interactions logged"""
        users = []
        for user_dir in self.storage_path.iterdir():
            if user_dir.is_dir() and not user_dir.name.startswith('.'):
                users.append(user_dir.name)
        return sorted(users)
    
    def stats(self) -> Dict[str, Any]:
        """Get overall statistics (alias for backward compatibility)"""
        users = self.get_all_users()
        total_interactions = 0
        
        for user_id in users:
            user_stats = self.get_stats(user_id)
            total_interactions += user_stats.get("total_interactions", 0)
        
        return {
            "total_interactions": total_interactions,
            "total_users": len(users),
            "users": users,
            "ready_for_training": total_interactions >= 100
        }
    
    def stats_for_user(self, user_id: str) -> Dict[str, Any]:
        """Get statistics for a specific user"""
        user_data = self.get_user_data(user_id)
        
        if not user_data:
            return {
                "total_interactions": 0,
                "sample_interactions": [],
                "last_interaction_time": None
            }
        
        # Get last interaction timestamp
        last_interaction = max(user_data, key=lambda x: x.get("timestamp", ""))
        
        return {
            "total_interactions": len(user_data),
            "sample_interactions": user_data[-5:] if len(user_data) > 5 else user_data,
            "last_interaction_time": last_interaction.get("timestamp")
        }

    
    def delete_user_data(self, user_id: str) -> bool:
        """Delete all data for a specific user (GDPR compliance)"""
        import shutil
        
        user_path = self.storage_path / user_id
        if not user_path.exists():
            logger.warning(f"User {user_id} not found")
            return False
        
        try:
            shutil.rmtree(user_path)
            logger.info(f"Deleted all data for user {user_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete user data for {user_id}: {e}")
            return False
    
    def get_user_data(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all interactions for a specific user"""
        interactions = []
        user_path = self.storage_path / user_id
        
        if not user_path.exists():
            return interactions
        
        for batch_file in user_path.glob("batch_*.jsonl"):
            with open(batch_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        interactions.append(json.loads(line))
        
        return interactions


# Global collector
training_collector = TrainingDataCollector()
