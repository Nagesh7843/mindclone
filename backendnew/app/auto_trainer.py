# backendnew/app/auto_trainer.py

import logging
import time
from pathlib import Path
from google import genai

from .settings import settings
from .training_collector import training_collector

logger = logging.getLogger(__name__)


class AutoTrainer:
    """Automated training pipeline for MindClone"""
    
    def __init__(self):
        self.client = genai.Client(api_key=settings.GENAI_API_KEY)
        self.training_threshold = 100  # Minimum interactions needed
        self.check_interval = 3600  # Check every hour
    
    def should_trigger_training(self) -> bool:
        """Check if we have enough data to train"""
        stats = training_collector.get_stats()
        return stats["ready_for_training"]
    
    def prepare_and_upload(self) -> str:
        """Prepare training file and return path"""
        logger.info("Preparing training data...")
        training_file = training_collector.export_for_training()
        
        logger.info(f"Training data ready: {training_file}")
        return training_file
    
    def trigger_training(self, training_file: str, base_model: str = "gemini-1.5-flash-001-tuning"):
        """
        Trigger fine-tuning job via Google AI API
        
        Note: This requires Vertex AI or AI Studio setup.
        For now, returns instructions for manual upload.
        """
        
        logger.info(f"Training triggered with {training_file}")
        
        # In production, this would use Vertex AI API:
        # from google.cloud import aiplatform
        # aiplatform.init(project=PROJECT_ID, location=LOCATION)
        # training_job = aiplatform.CustomTrainingJob(...)
        # training_job.run(...)
        
        return {
            "status": "manual_upload_required",
            "training_file": training_file,
            "instructions": [
                "1. Go to https://aistudio.google.com/",
                "2. Click 'Create new tuned model'",
                f"3. Upload: {training_file}",
                "4. Base model: gemini-1.5-flash-001-tuning",
                "5. Start tuning",
                "6. Copy model ID when done",
                "7. Update FINE_TUNED_MODEL_NAME in .env"
            ]
        }


auto_trainer = AutoTrainer()
