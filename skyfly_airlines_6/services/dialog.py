from typing import Dict, Optional

from skyfly_airlines_6.db.init_db import SessionLocal
from skyfly_airlines_6.db.models import DialogStep, User

import sqlalchemy as sa


async def save_dialog_step(chat_id: str, step_name: str, context: Dict):
    async with SessionLocal() as session:
        user_q = await session.execute(
            sa.select(User.id)
            .select_from(User)
            .where(User.chat_id == chat_id)
        )
        user = user_q.first()

        dialog = await session.execute(
            sa.select(DialogStep.id)
            .select_from(DialogStep)
            .where(DialogStep.user_id == user.id)
        )

        if not dialog.first():
            await session.execute(
                sa.insert(DialogStep)
                .values({
                    DialogStep.user_id: user.id,
                    DialogStep.context: context,
                    DialogStep.step_name: step_name,
                })
            )
        else:
            await session.execute(
                sa.update(DialogStep)
                .values({
                    DialogStep.context: context,
                    DialogStep.step_name: step_name,
                })
                .where(DialogStep.user_id == user.id)
            )

        await session.commit()


async def delete_dialog(chat_id: str):
    async with SessionLocal() as session:
        user_q = await session.execute(
            sa.select(User.id)
            .select_from(User)
            .where(User.chat_id == chat_id)
        )
        user = user_q.first()

        await session.execute(
            sa.delete(DialogStep)
            .where(DialogStep.user_id == user.id)
        )
        await session.commit()


async def get_dialog_step(message) -> Optional[str]:
    async with SessionLocal() as session:
        dialog_query = await session.execute(
            sa.select(DialogStep.step_name)
            .select_from(DialogStep)
            .join(User, User.id == DialogStep.user_id)
            .where(User.chat_id == message.chat.id)
        )
        dialog = dialog_query.first()
        if not dialog:
            return None

        return dialog.step_name


async def get_dialog_context(chat_id: str) -> Optional[Dict]:
    async with SessionLocal() as session:
        dialog_query = await session.execute(
            sa.select(DialogStep.context)
            .select_from(DialogStep)
            .join(User, User.id == DialogStep.user_id)
            .where(User.chat_id == chat_id)
        )
        dialog = dialog_query.first()
        if not dialog:
            return None

        return dialog.context
