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
async def signup_user(email: str, password: str):
    email = email.lower().strip()

    try:
        async with aiosqlite.connect(DB_PATH) as db:

            cursor = await db.execute(
                """
                INSERT INTO users (email, password_hash)
                VALUES (?, ?)
                """,
                (email, password)
            )

            await db.commit()

            user_id = cursor.lastrowid

        return {
            "success": True,
            "message": "Signup successful",
            "user_id": user_id,
            "email": email
        }

    except aiosqlite.IntegrityError:
        return {
            "success": False,
            "message": "Email already registered"
        }