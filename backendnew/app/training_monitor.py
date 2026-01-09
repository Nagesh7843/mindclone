# backendnew/app/training_monitor.py

import logging
import asyncio
from datetime import datetime, timedelta
from pathlib import Path

from .training_collector import training_collector
from .auto_trainer import auto_trainer

logger = logging.getLogger(__name__)


class TrainingMonitor:
    """
    Background service that monitors training data collection
    and automatically triggers training when threshold is reached.
    """
    
    def __init__(self):
        self.enabled = False
        self.check_interval = 3600  # Check every hour
        self.last_check = None
        self.last_training = None
        self.auto_train_enabled = False  # Set via API or config
        self._running = False
    
    async def start(self):
        """Start the monitoring loop"""
        self._running = True
        logger.info("Training monitor started")
        
        while self._running:
            try:
                await self.check_and_train()
                await asyncio.sleep(self.check_interval)
            except Exception as e:
                logger.error(f"Training monitor error: {e}")
                await asyncio.sleep(60)  # Wait 1 min on error
    
    async def check_and_train(self):
        """Check if training should be triggered"""
        self.last_check = datetime.now()
        
        stats = training_collector.get_stats()
        logger.info(f"Training check: {stats['total_interactions']} interactions collected")
        
        # Check if we should train
        if not self.auto_train_enabled:
            logger.debug("Auto-training disabled, skipping")
            return
        
        if not stats["ready_for_training"]:
            logger.debug("Not enough data for training yet")
            return
        
        # Check if we recently trained
        if self.last_training:
            time_since_training = datetime.now() - self.last_training
            if time_since_training < timedelta(days=1):
                logger.info("Trained recently, skipping")
                return
        
        # Trigger training
        logger.info("Triggering automatic training...")
        try:
            training_file = auto_trainer.prepare_and_upload()
            result = auto_trainer.trigger_training(training_file)
            
            self.last_training = datetime.now()
            logger.info(f"Training triggered: {result}")
            
            # In production, you might want to send notifications here
            # await send_notification(f"Training started with {stats['total_interactions']} examples")
            
        except Exception as e:
            logger.error(f"Training trigger failed: {e}")
    
    def stop(self):
        """Stop the monitoring loop"""
        self._running = False
        logger.info("Training monitor stopped")
    
    def get_status(self):
        """Get current monitor status"""
        return {
            "enabled": self.auto_train_enabled,
            "running": self._running,
            "last_check": self.last_check.isoformat() if self.last_check else None,
            "last_training": self.last_training.isoformat() if self.last_training else None,
            "check_interval_seconds": self.check_interval
        }


training_monitor = TrainingMonitor()
