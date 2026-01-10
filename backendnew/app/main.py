# backendnew/app/main.py

import time
import logging
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from backendnew.app.logging_config import setup_logging, set_correlation_id, get_correlation_id
from backendnew.app.routes.upload import router as upload_router
from backendnew.app.routes.query import router as query_router
from backendnew.app.routes.embeddings import router as embeddings_router
from contextlib import asynccontextmanager
from backendnew.app.routes.ingest import router as ingest_router
from backendnew.app.routes.training import router as training_router
from backendnew.app.routes.analytics import router as analytics_router
from backendnew.app.metrics import metrics
from backendnew.app.prom_exporter import render_latest, observe_request




# -------------------------------------------------------------------
# Logging (must be first)
# -------------------------------------------------------------------
setup_logging()
logger = logging.getLogger("mindclone")



# -------------------------------------------------------------------
# Correlation ID Middleware
# -------------------------------------------------------------------
class CorrelationIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Get correlation ID from request header or create new one
        cid = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
        set_correlation_id(cid)
        
        start = time.time()
        try:
            response = await call_next(request)
            status_code = response.status_code
        except Exception:
            status_code = 500
            raise
        finally:
            duration = time.time() - start
            try:
                metrics.log_request(
                    endpoint=str(request.url.path),
                    method=request.method,
                    status_code=status_code,
                    duration=duration,
                )
                observe_request(request.method, str(request.url.path), status_code, duration)
            except Exception:
                pass
        
        response.headers["X-Correlation-ID"] = cid
        
        return response


# -------------------------------------------------------------------
# Startup event
# -------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("MindClone backend started successfully")
    
    # Start training monitor in background
    from backendnew.app.training_monitor import training_monitor
    import asyncio
    asyncio.create_task(training_monitor.start())
    logger.info("Training monitor started")
    
    yield
    
    # Cleanup
    training_monitor.stop()
    logger.info("MindClone backend shutting down")


# -------------------------------------------------------------------
# FastAPI app (ONLY ONE)
# -------------------------------------------------------------------
app = FastAPI(
    title="MindClone Backend",
    lifespan=lifespan
)

# Add correlation ID middleware
app.add_middleware(CorrelationIdMiddleware)

# Enable CORS for local web UI and integrations (adjust in prod)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -------------------------------------------------------------------
# Root endpoint
# -------------------------------------------------------------------
@app.get("/")
def root():
    return {
        "status": "ok",
        "message": "MindClone backend running"
    }

# -------------------------------------------------------------------
# Health check
# -------------------------------------------------------------------
@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "mindclone-backend",
        "timestamp": time.time()
    }

# -------------------------------------------------------------------
# Metrics endpoint
# -------------------------------------------------------------------
@app.get("/metrics")
def get_metrics():
    return metrics.get_stats()

# Prometheus exposition format
@app.get("/metrics/prom")
def get_metrics_prom():
    body, content_type = render_latest()
    return Response(body, media_type=content_type)

# -------------------------------------------------------------------
# Routes
# -------------------------------------------------------------------
app.include_router(upload_router, prefix="/upload", tags=["Upload"])
app.include_router(query_router, prefix="/query", tags=["Query"])
app.include_router(embeddings_router, prefix="/embeddings", tags=["Embeddings"])
app.include_router(ingest_router, prefix="/ingest", tags=["Ingest"])
app.include_router(training_router, prefix="/training", tags=["Training"])
app.include_router(analytics_router, prefix="/analytics", tags=["Analytics"])

# Serve minimal web UI
app.mount("/ui", StaticFiles(directory="web", html=True), name="ui")


# -------------------------------------------------------------------
# Global exception handler
# -------------------------------------------------------------------
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
