from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.services.auth import decode_access_token
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User

security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
  payload = decode_access_token(credentials.credentials)
  if payload is None:
    raise HTTPException(status_code=401, detail="Invalid or expired token")
  user_id = int(payload.get("sub"))
  user = db.query(User).filter(User.id == user_id).first()
  if user is None:
    raise HTTPException(status_code=401, detail="User not found")
  return user