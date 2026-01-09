"""
MindClone Python client

Simple, typed wrapper around the backend API.

Usage:
    from backendnew.client import MindCloneClient
    client = MindCloneClient(base_url="http://127.0.0.1:8001")
    print(client.health())
    client.ingest("Machine learning is a subset of AI", source="lesson")
    print(client.query("What is machine learning?"))
"""

from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional

import httpx


class MindCloneClient:
    def __init__(self, base_url: str = "http://127.0.0.1:8001", correlation_id: Optional[str] = None, timeout: float = 30.0):
        self.base_url = base_url.rstrip("/")
        self.correlation_id = correlation_id or str(uuid.uuid4())
        self.timeout = timeout
        self._client = httpx.Client(timeout=self.timeout, headers=self._headers())

    def _headers(self) -> Dict[str, str]:
        return {
            "Content-Type": "application/json",
            "X-Correlation-ID": self.correlation_id,
        }

    # ----- basic -----
    def health(self) -> Dict[str, Any]:
        r = self._client.get(f"{self.base_url}/health")
        r.raise_for_status()
        return r.json()

    def metrics(self) -> Dict[str, Any]:
        r = self._client.get(f"{self.base_url}/metrics")
        r.raise_for_status()
        return r.json()

    def metrics_prom(self) -> str:
        r = self._client.get(f"{self.base_url}/metrics/prom")
        r.raise_for_status()
        return r.text

    # ----- embeddings -----
    def embeddings(self, text: str) -> Dict[str, Any]:
        payload = {"text": text}
        r = self._client.post(f"{self.base_url}/embeddings/", json=payload)
        r.raise_for_status()
        return r.json()

    # ----- ingest -----
    def ingest(self, text: str, source: Optional[str] = None) -> Dict[str, Any]:
        payload = {"text": text, "source": source}
        r = self._client.post(f"{self.base_url}/ingest/", json=payload)
        r.raise_for_status()
        return r.json()

    def ingest_batch(self, items: List[Dict[str, str]]) -> Dict[str, Any]:
        payload = {"items": items}
        r = self._client.post(f"{self.base_url}/ingest/batch", json=payload)
        r.raise_for_status()
        return r.json()

    # ----- query -----
    def query(self, question: str) -> Dict[str, Any]:
        payload = {"question": question}
        r = self._client.post(f"{self.base_url}/query/", json=payload)
        r.raise_for_status()
        return r.json()

    def close(self) -> None:
        self._client.close()


__all__ = ["MindCloneClient"]
