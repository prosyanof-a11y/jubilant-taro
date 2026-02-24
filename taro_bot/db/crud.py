from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from .models import User, Reading, ChatHistory
from datetime import datetime


# ─── USER ────────────────────────────────────────────────────────────────────

async def get_or_create_user(session: AsyncSession, telegram_id: int, name: str) -> User:
    result = await session.execute(select(User).where(User.telegram_id == telegram_id))
    user = result.scalar_one_or_none()
    if not user:
        user = User(telegram_id=telegram_id, name=name)
        session.add(user)
        await session.commit()
        await session.refresh(user)
    elif name and user.name != name:
        # Update name if provided and different
        user.name = name
        await session.commit()
        await session.refresh(user)
    return user


async def update_user_profile(session: AsyncSession, telegram_id: int, **kwargs) -> User:
    result = await session.execute(select(User).where(User.telegram_id == telegram_id))
    user = result.scalar_one_or_none()
    if user:
        for key, value in kwargs.items():
            setattr(user, key, value)
        await session.commit()
        await session.refresh(user)
    return user


async def get_user(session: AsyncSession, telegram_id: int) -> User | None:
    result = await session.execute(select(User).where(User.telegram_id == telegram_id))
    return result.scalar_one_or_none()


# ─── READINGS ────────────────────────────────────────────────────────────────

async def save_reading(session: AsyncSession, user_telegram_id: int,
                       spread_type: str, question: str,
                       cards_drawn: dict, interpretation: str) -> Reading:
    reading = Reading(
        user_telegram_id=user_telegram_id,
        spread_type=spread_type,
        question=question,
        cards_drawn=cards_drawn,
        interpretation=interpretation
    )
    session.add(reading)

    # increment counter
    result = await session.execute(select(User).where(User.telegram_id == user_telegram_id))
    user = result.scalar_one_or_none()
    if user:
        user.readings_count += 1

    await session.commit()
    return reading


async def get_user_readings(session: AsyncSession, telegram_id: int, limit: int = 5) -> list[Reading]:
    result = await session.execute(
        select(Reading)
        .where(Reading.user_telegram_id == telegram_id)
        .order_by(Reading.created_at.desc())
        .limit(limit)
    )
    return result.scalars().all()


# ─── CHAT HISTORY ────────────────────────────────────────────────────────────

async def add_message(session: AsyncSession, user_telegram_id: int, role: str, content: str):
    msg = ChatHistory(user_telegram_id=user_telegram_id, role=role, content=content)
    session.add(msg)
    await session.commit()


async def get_history(session: AsyncSession, user_telegram_id: int, limit: int = 10) -> list[dict]:
    result = await session.execute(
        select(ChatHistory)
        .where(ChatHistory.user_telegram_id == user_telegram_id)
        .order_by(ChatHistory.created_at.desc())
        .limit(limit)
    )
    messages = result.scalars().all()
    return [{"role": m.role, "content": m.content} for m in reversed(messages)]


async def clear_history(session: AsyncSession, user_telegram_id: int):
    await session.execute(delete(ChatHistory).where(ChatHistory.user_telegram_id == user_telegram_id))
    await session.commit()
