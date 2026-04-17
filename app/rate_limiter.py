import time
import redis
from fastapi import HTTPException
from app.config import settings

# Initialize Redis connection
try:
    r = redis.from_url(settings.REDIS_URL, decode_responses=True)
except Exception:
    # Fallback or handled in readiness check
    r = None

def check_rate_limit(user_id: str):
    """
    Sliding window rate limit using Redis.
    Limit: 10 requests per minute per user.
    """
    if not r:
        # If redis is down, we might want to fail open or closed.
        # For production, we usually check this in /ready.
        return

    now = time.time()
    key = f"rate_limit:{user_id}"
    window_start = now - 60

    try:
        # Start a pipeline
        pipe = r.pipeline()
        # Remove old requests
        pipe.zremrangebyscore(key, 0, window_start)
        # Count current requests in window
        pipe.zcard(key)
        # Add current request
        pipe.zadd(key, {str(now): now})
        # Set expiry for the key
        pipe.expire(key, 60)
        
        results = pipe.execute()
        current_count = results[1]

        if current_count >= settings.RATE_LIMIT_PER_MINUTE:
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded. Max {settings.RATE_LIMIT_PER_MINUTE} requests per minute."
            )
    except redis.RedisError as e:
        # Log error but maybe allow request if redis is just lagging?
        # For this lab, we'll just print or pass
        print(f"Redis error in rate limiter: {e}")
