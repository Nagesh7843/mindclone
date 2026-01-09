# backendnew/app/services/fine_tuning.py

import logging
import json
from pathlib import Path
from typing import List, Dict, Any
from google import genai

from ..settings import settings

logger = logging.getLogger(__name__)


class FineTuningService:
    """Prepare and manage fine-tuning datasets for Gemini"""
    
    def __init__(self):
        self.client = genai.Client(api_key=settings.GENAI_API_KEY)
        self.dataset_path = Path("training_data")
        self.dataset_path.mkdir(exist_ok=True)
    
    def prepare_training_data(self, qa_pairs: List[Dict[str, str]]) -> str:
        """Convert QA pairs to fine-tuning format"""
        
        # Gemini fine-tuning format (JSONL)
        output_file = self.dataset_path / "training_dataset.jsonl"
        
        with open(output_file, "w", encoding="utf-8") as f:
            for pair in qa_pairs:
                entry = {
                    "messages": [
                        {"role": "user", "content": pair["question"]},
                        {"role": "model", "content": pair["answer"]}
                    ]
                }
                f.write(json.dumps(entry) + "\n")
        
        logger.info(f"Prepared {len(qa_pairs)} training examples at {output_file}")
        return str(output_file)
    
    def create_tuning_job(self, training_file: str, base_model: str = "models/gemini-1.5-flash-001-tuning") -> Dict[str, Any]:
        """Start a fine-tuning job on Google AI"""
        
        try:
            # Upload training data
            with open(training_file, "rb") as f:
                training_data = f.read()
            
            # Note: Actual Gemini fine-tuning API may differ
            # This is the conceptual flow
            logger.info(f"Starting fine-tuning job with {training_file}")
            
            # Placeholder for actual API call
            job_info = {
                "status": "pending",
                "job_id": "ft-job-placeholder",
                "base_model": base_model,
                "training_file": training_file,
                "message": "Fine-tuning jobs require Google AI Studio or Vertex AI setup",
                "instructions": [
                    "1. Go to https://aistudio.google.com/",
                    "2. Upload your training_dataset.jsonl",
                    "3. Select base model and start tuning",
                    "4. Once complete, update FINE_TUNED_MODEL_NAME in settings"
                ]
            }
            
            return job_info
            
        except Exception as e:
            logger.error(f"Fine-tuning job failed: {e}")
            raise
    
    def export_conversations_for_training(self, conversations: List[Dict[str, Any]]) -> str:
        """Export user conversations as training data"""
        
        qa_pairs = []
        for conv in conversations:
            if "question" in conv and "answer" in conv:
                qa_pairs.append({
                    "question": conv["question"],
                    "answer": conv["answer"]
                })
        
        return self.prepare_training_data(qa_pairs)


fine_tuning_service = FineTuningService()
