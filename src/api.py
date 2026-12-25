import os
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from pydantic import BaseModel, EmailStr, Field

from src.auth.signup import signup_user
from src.auth.login import login_user

app = FastAPI()
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY is missing from .env")
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 30

security = HTTPBearer()


class AuthRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


def create_token(user_id: int):

    payload = {
        "sub": str(user_id),
        "exp": datetime.now(timezone.utc)
        + timedelta(minutes=TOKEN_EXPIRE_MINUTES)
    }

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):

    try:
        payload = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = int(payload["sub"])

        return {"user_id": user_id}

    except (JWTError, ValueError, KeyError):
        raise HTTPException(status_code=401, detail="Invalid or expired token")


@app.post("/signup")
async def signup(request: AuthRequest):

    result = await signup_user(request.email, request.password)

    if not result["success"]:
        raise HTTPException(status_code=409, detail=result["message"])

    return result


@app.post("/login")
async def login(request: AuthRequest):

    result = await login_user(request.email, request.password)

    if not result["success"]:
        raise HTTPException(status_code=401, detail=result["message"])

    token = create_token(result["user_id"])

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "user_id": result["user_id"],
            "account_id": result["account_id"],
            "email": result["email"]
        }
    }


@app.get("/me")
async def me(user=Depends(get_current_user)):
    return user