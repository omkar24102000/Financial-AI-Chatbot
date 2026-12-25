import asyncio

import aiosqlite
import bcrypt

from src.DB_func.db_operatios import DB_PATH


async def login_user(email: str, password: str):
    email = email.lower().strip()

    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row

        async with db.execute(
            """
            SELECT user_id, account_id, email, password_hash
            FROM users
            WHERE email = ?
            """,
            (email,)
        ) as cursor:
            user = await cursor.fetchone()

    if user is None or user["password_hash"] != password:
        return {
            "success": False,
            "message": "Invalid email or password"
        }

    return {
        "success": True,
        "message": "Login successful",
        "user_id": user["user_id"],
        "account_id": user["account_id"],
        "email": user["email"]
    }