from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

from app.auth.auth_handler import decode_token
from app.database.database import SessionLocal
from app.models.user import User

security = HTTPBearer()


def get_current_user(token=Depends(security)):
    db = SessionLocal()

    try:
        payload = decode_token(token.credentials)
        if not payload:
            raise HTTPException(status_code=401, detail="Token expired or invalid")
        user_id = payload.get("user_id")

        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")

        user = db.query(User).filter(User.id == user_id).first()

        if not user:
            raise HTTPException(status_code=401, detail="User not found")

        return user
    finally:
        db.close()