# backendnew/app/metrics.py

import logging
import time
from functools import wraps
from datetime import datetime
from typing import Callable, Any

logger = logging.getLogger("mindclone.metrics")


class MetricsCollector:
    """Collects and logs API metrics"""
    
    def __init__(self):
        self.requests_total = 0
        self.requests_success = 0
        self.requests_failed = 0
        self.embeddings_generated = 0
        self.documents_ingested = 0
        self.queries_processed = 0
        self.total_chunks_stored = 0
        self.start_time = datetime.now()
    
    def log_request(self, endpoint: str, method: str, status_code: int, duration: float):
        """Log HTTP request"""
        self.requests_total += 1
        if 200 <= status_code < 300:
            self.requests_success += 1
        else:
            self.requests_failed += 1
        
        logger.info(
            f"HTTP {method} {endpoint} | Status: {status_code} | Duration: {duration:.3f}s"
        )
    
    def log_embedding(self, text_length: int):
        """Log embedding generation"""
        self.embeddings_generated += 1
        logger.debug(f"Embedding generated for {text_length} chars")
    
    def log_ingest(self, chunks_count: int, source: str):
        """Log document ingestion"""
        self.documents_ingested += 1
        self.total_chunks_stored += chunks_count
        logger.info(f"Ingested {chunks_count} chunks from '{source}'")
    
    def log_query(self, question: str, answer_length: int, context_chunks: int):
        """Log RAG query"""
        self.queries_processed += 1
        logger.info(
            f"Query processed | Question length: {len(question)} | "
            f"Answer length: {answer_length} | Context chunks: {context_chunks}"
        )
    
    def get_stats(self) -> dict:
        """Return current metrics"""
        uptime_seconds = (datetime.now() - self.start_time).total_seconds()
        return {
            "uptime_seconds": uptime_seconds,
            "requests_total": self.requests_total,
            "requests_success": self.requests_success,
            "requests_failed": self.requests_failed,
            "embeddings_generated": self.embeddings_generated,
            "documents_ingested": self.documents_ingested,
            "queries_processed": self.queries_processed,
            "total_chunks_stored": self.total_chunks_stored,
            "timestamp": datetime.now().isoformat(),
        }


# Global metrics instance
metrics = MetricsCollector()


def track_endpoint(func: Callable) -> Callable:
    """Decorator to track endpoint metrics"""
    @wraps(func)
    async def async_wrapper(*args, **kwargs) -> Any:
        start_time = time.time()
        try:
            result = await func(*args, **kwargs)
            duration = time.time() - start_time
            metrics.log_request(
                endpoint=func.__name__,
                method="POST" if "ingest" in func.__name__ or "query" in func.__name__ else "GET",
                status_code=200,
                duration=duration
            )
            return result
        except Exception as e:
            duration = time.time() - start_time
            metrics.log_request(
                endpoint=func.__name__,
                method="POST",
                status_code=500,
                duration=duration
            )
            raise
    
    @wraps(func)
    def sync_wrapper(*args, **kwargs) -> Any:
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            duration = time.time() - start_time
            metrics.log_request(
                endpoint=func.__name__,
                method="GET",
                status_code=200,
                duration=duration
            )
            return result
        except Exception as e:
            duration = time.time() - start_time
            metrics.log_request(
                endpoint=func.__name__,
                method="GET",
                status_code=500,
                duration=duration
            )
            raise
    
    # Return async wrapper if function is async, else sync
    return async_wrapper if hasattr(func, '__await__') else sync_wrapper
