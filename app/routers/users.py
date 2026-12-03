from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, UserLogin, Token
from app.services.security import hash_password, verify_password
from app.services.auth import create_access_token
from app.core.logging_config import logger

router = APIRouter()

@router.post("/users/register", response_model=UserResponse)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
  hashed_password = hash_password(user.password)
  new_user = User(username = user.username, email = user.email, hashed_password = hashed_password)
  db.add(new_user)
  db.commit()
  db.refresh(new_user)
  logger.info("User registered successfully. User ID: %s", new_user.id)
  return new_user


@router.post("/users/login", response_model= Token)
def login_user(user: UserLogin, db: Session = Depends(get_db)):
  find_user = db.query(User).filter(User.email == user.email).first()

  if not find_user:
    logger.warning("User not found. Email: %s", user.email)
    raise HTTPException(status_code=404, detail="User not found")
  

  if not verify_password(user.password, find_user.hashed_password):
    logger.warning("Invalid password for user. User ID: %s", find_user.id)
    raise HTTPException(status_code=401, detail="Invalid password")
  access_token = create_access_token({"sub": str(find_user.id)})
  logger.info("User logged in successfully. User ID: %s", find_user.id)
  return {"access_token": access_token, "token_type": "bearer"}