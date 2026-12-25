from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, Field
import aiosqlite
import bcrypt
import asyncio

from src.DB_func.db_operatios  import DB_PATH, init_db_user

app = FastAPI()


class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


@app.on_event("startup")
async def startup():
    await init_db_user()


@app.post("/signup")
async def signup_user(user: SignupRequest):

    email = str(user.email).lower().strip()

    # Hash password without blocking the async event loop
    password_hash = await asyncio.to_thread(
        bcrypt.hashpw,
        user.password.encode("utf-8"),
        bcrypt.gensalt()
    )

    try:
        async with aiosqlite.connect(DB_PATH) as db:

            cursor = await db.execute(
                """
                INSERT INTO users (email, password_hash)
                VALUES (?, ?)
                """,
                (email, password_hash.decode("utf-8"))
            )

            await db.commit()

            user_id = cursor.lastrowid

        return {
            "message": "Signup successful",
            "user_id": user_id,
            "email": email
        }

    except aiosqlite.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )