from skyfly_airlines_6.db.init_db import SessionLocal
from skyfly_airlines_6.db.models import User

import sqlalchemy as sa


async def get_balance(chat_id: str) -> float:
    async with SessionLocal() as session:
        result = await session.execute(
            sa.select(User.balance)
            .select_from(User)
            .where(User.chat_id == int(chat_id))
        )
        return result.scalar() or 0.0


async def top_up_balance(chat_id: str, amount: int):
    async with SessionLocal() as session:
        user_q = await session.execute(
            sa.select(User.id)
            .select_from(User)
            .where(User.chat_id == chat_id)
        )
        user = user_q.first()

        result = await session.execute(
            sa.select(User.balance)
            .select_from(User)
            .where(User.id == user.id)
        )
        balance = result.scalar()
        await session.execute(
            sa.update(User)
            .values({User.balance: balance + amount})
            .where(User.id == user.id)
        )
        await session.commit()


async def write_off_balance(chat_id: str, amount: float):
    async with SessionLocal() as session:
        user_q = await session.execute(
            sa.select(User.id)
            .select_from(User)
            .where(User.chat_id == chat_id)
        )
        user = user_q.first()

        result = await session.execute(
            sa.select(User.balance)
            .select_from(User)
            .where(User.id == user.id)
        )
        balance = result.scalar()
        await session.execute(
            sa.update(User)
            .values({User.balance: balance - amount})
            .where(User.id == user.id)
        )
        await session.commit()


async def add_user(chat_id: str, username: str, first_name: str, last_name: str):
    async with SessionLocal() as session:
        user = await session.execute(
            sa.select(User.id)
            .select_from(User)
            .where(User.chat_id == chat_id)
        )
        if not user.first():
            await session.execute(
                sa.insert(User)
                .values({
                    User.chat_id: chat_id,
                    User.username: username,
                    User.first_name: first_name,
                    User.last_name: last_name,
                })
            )
            await session.commit()
