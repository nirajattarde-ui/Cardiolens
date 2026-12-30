import os
import secrets
import time
from datetime import timedelta
import bcrypt
import jwt
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .db import User, get_db, now

SECRET = os.getenv("SECRET_KEY")
if not SECRET:
    if os.getenv("DATABASE_URL"):
        raise RuntimeError("Set SECRET_KEY")
    SECRET = secrets.token_hex(32)  # local use only

router = APIRouter(prefix="/auth")
bearer = HTTPBearer()
failures = {}
DUMMY = bcrypt.hashpw(b"dummy", bcrypt.gensalt())

class Login(BaseModel):
    email: str = Field(max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=8, max_length=72)

def encode_password(text):
    data = text.encode()
    if len(data) > 72:
        raise HTTPException(422, "Password is too long")
    return data

@router.post("/register", status_code=201)
def register(body: Login, db: Session = Depends(get_db)):
    hashed = bcrypt.hashpw(encode_password(body.password), bcrypt.gensalt()).decode()
    db.add(User(email=body.email.lower(), password=hashed))
    try:
        db.commit()
    except IntegrityError:
        raise HTTPException(409, "Email already registered")
    return {"message": "Account created"}

@router.post("/login")
def login(body: Login, request: Request, db: Session = Depends(get_db)):
    email = body.email.lower()
    key = (email, request.client.host)
    recent = [t for t in failures.get(key, []) if time.time() - t < 900]
    if len(recent) >= 5:
        raise HTTPException(429, "Too many attempts. Try again later")
    user = db.scalar(select(User).where(User.email == email))
    stored = user.password.encode() if user else DUMMY
    if not bcrypt.checkpw(encode_password(body.password), stored) or not user:
        failures[key] = recent + [time.time()]
        raise HTTPException(401, "Wrong email or password")
    failures.pop(key, None)
    token = jwt.encode({"sub": str(user.id), "exp": now() + timedelta(hours=12)},
                       SECRET, algorithm="HS256")
    return {"token": token}

def current_user(cred: HTTPAuthorizationCredentials = Depends(bearer),
                 db: Session = Depends(get_db)):
    try:
        data = jwt.decode(cred.credentials, SECRET, algorithms=["HS256"],
                          options={"require": ["exp", "sub"]})
        user = db.get(User, int(data["sub"]))
    except (jwt.InvalidTokenError, ValueError):
        user = None
    if not user:
        raise HTTPException(401, "Please log in again")
    return user