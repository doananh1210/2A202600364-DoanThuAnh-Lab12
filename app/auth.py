from fastapi import Header, HTTPException, Depends
from app.config import settings

def verify_api_key(x_api_key: str = Header(...)) -> str:
    """
    Verify the API key provided in the X-API-Key header.
    Returns a dummy user_id derived from the API key for simplicity.
    """
    if x_api_key != settings.AGENT_API_KEY:
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key"
        )
    
    # In a real app, you'd map API keys to specific user_ids in a DB.
    # Here we'll treat the API key as the user identifier or extract a part of it.
    return "user_1"  # Static for demo, or could be based on the key
