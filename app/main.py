import json
import logging
import signal
import sys
import time
from datetime import datetime, timezone
from contextlib import asynccontextmanager

import redis
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import JSONResponse

from app.config import settings
from app.auth import verify_api_key
from app.rate_limiter import check_rate_limit, r as redis_client
from app.cost_guard import check_budget, record_cost
from utils.mock_llm import ask as llm_ask

# ─────────────────────────────────────────────────────────
# Structured Logging
# ─────────────────────────────────────────────────────────
class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
        }
        if hasattr(record, "extra"):
            log_entry.update(record.extra)
        return json.dumps(log_entry)

logger = logging.getLogger("app")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logger.addHandler(handler)

# ─────────────────────────────────────────────────────────
# Lifespan & Graceful Shutdown
# ─────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application starting up")
    yield
    logger.info("Application shutting down")

app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

# Handle SIGTERM for graceful shutdown
def handle_sigterm(*_):
    logger.info("Received SIGTERM, initiating graceful shutdown")
    # In a real app, you might wait for pending tasks or close connections
    sys.exit(0)

signal.signal(signal.SIGTERM, handle_sigterm)

# ─────────────────────────────────────────────────────────
# Endpoints
# ─────────────────────────────────────────────────────────

@app.get("/")
async def root():
    """Welcome endpoint"""
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health")
async def health():
    """Liveness check"""
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}

@app.get("/ready")
async def ready():
    """Readiness check — checks Redis connection"""
    try:
        if redis_client and redis_client.ping():
            return {"status": "ready"}
        raise Exception("Redis not responding")
    except Exception as e:
        logger.error(f"Readiness check failed: {str(e)}")
        raise HTTPException(status_code=503, detail="Service not ready: Redis connection failed")

@app.post("/ask")
async def ask(
    request: Request,
    user_id: str = Depends(verify_api_key),
    _rate_limit: None = Depends(check_rate_limit),
    _budget: None = Depends(check_budget)
):
    """
    Main AI Agent endpoint.
    Handles conversation history, LLM call, and cost tracking.
    """
    try:
        body = await request.json()
        question = body.get("question")
        if not question:
            raise HTTPException(status_code=400, detail="Missing 'question' in body")
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON body")

    # 1. Get conversation history from Redis
    history_key = f"history:{user_id}"
    history = []
    if redis_client:
        history_json = redis_client.get(history_key)
        if history_json:
            history = json.loads(history_json)

    # 2. Call LLM (Injected with history if it was supported)
    # For now, just pass the question.
    answer = llm_ask(question)

    # 3. Update history and save to Redis
    history.append({"q": question, "a": answer, "ts": time.time()})
    # Keep only last 5 exchanges
    history = history[-5:]
    
    if redis_client:
        redis_client.setex(history_key, 3600, json.dumps(history)) # 1 hour expiry

    # 4. Record cost ($0.01 per query for demo)
    record_cost(user_id, 0.01)

    logger.info(f"Answered question for user {user_id}", extra={"user_id": user_id, "question": question})

    return {
        "answer": answer,
        "user_id": user_id,
        "history_count": len(history)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)
