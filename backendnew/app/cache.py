# backendnew/app/cache.py

import hashlib
import time
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class QueryCache:
    """Simple in-memory cache for RAG queries with TTL"""
    
    def __init__(self, ttl_seconds: int = 3600, max_size: int = 1000):
        self.ttl = ttl_seconds
        self.max_size = max_size
        self._cache: Dict[str, tuple[Any, float]] = {}
        self._hits = 0
        self._misses = 0
    
    def _hash_query(self, question: str) -> str:
        """Create cache key from question"""
        return hashlib.sha256(question.lower().strip().encode()).hexdigest()
    
    def get(self, question: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached result if valid"""
        key = self._hash_query(question)
        
        if key in self._cache:
            result, timestamp = self._cache[key]
            if time.time() - timestamp < self.ttl:
                self._hits += 1
                logger.debug(f"Cache HIT for question: {question[:50]}")
                return result
            else:
                # Expired
                del self._cache[key]
        
        self._misses += 1
        logger.debug(f"Cache MISS for question: {question[:50]}")
        return None
    
    def set(self, question: str, result: Dict[str, Any]) -> None:
        """Store result in cache"""
        key = self._hash_query(question)
        
        # Evict oldest if at capacity
        if len(self._cache) >= self.max_size:
            oldest_key = min(self._cache.keys(), key=lambda k: self._cache[k][1])
            del self._cache[oldest_key]
            logger.debug("Cache evicted oldest entry")
        
        self._cache[key] = (result, time.time())
        logger.debug(f"Cache SET for question: {question[:50]}")
    
    def clear(self) -> None:
        """Clear all cached entries"""
        self._cache.clear()
        logger.info("Cache cleared")
    
    def stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total = self._hits + self._misses
        hit_rate = (self._hits / total * 100) if total > 0 else 0
        
        return {
            "hits": self._hits,
            "misses": self._misses,
            "total_requests": total,
            "hit_rate_percent": round(hit_rate, 2),
            "cache_size": len(self._cache),
            "max_size": self.max_size,
            "ttl_seconds": self.ttl,
        }


# Global cache instance
query_cache = QueryCache(ttl_seconds=3600, max_size=1000)


__all__ = ["query_cache"]
