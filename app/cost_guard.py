import redis
import time
from fastapi import HTTPException
from app.config import settings

# Initialize Redis connection
try:
    r = redis.from_url(settings.REDIS_URL, decode_responses=True)
except Exception:
    r = None

def check_budget(user_id: str):
    """
    Check if the user has exceeded their monthly budget.
    """
    if not r:
        return

    current_month = time.strftime("%Y-%m")
    key = f"cost:{user_id}:{current_month}"
    
    current_spent = float(r.get(key) or 0.0)
    
    if current_spent >= settings.MONTHLY_BUDGET_USD:
        raise HTTPException(
            status_code=402,
            detail="Monthly budget exceeded. Please upgrade your plan."
        )

def record_cost(user_id: str, amount: float):
    """
    Record cost for a user request.
    """
    if not r:
        return

    current_month = time.strftime("%Y-%m")
    key = f"cost:{user_id}:{current_month}"
    
    try:
        r.incrbyfloat(key, amount)
        # Set expiry for 2 months to keep some history but clean up
        r.expire(key, 60 * 60 * 24 * 60)
    except redis.RedisError:
        pass
