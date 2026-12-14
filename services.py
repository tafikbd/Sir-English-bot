from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import User, Promise

async def get_or_create_user(session: AsyncSession, tg_user):
    result = await session.execute(select(User).where(User.telegram_id == tg_user.id))
    user = result.scalar_one_or_none()
    if user is None:
        user = User(telegram_id=tg_user.id, first_name=tg_user.first_name or "")
        session.add(user)
        await session.flush()
    else:
        user.first_name = tg_user.first_name or user.first_name
    return user

async def create_promise(session, user, chat_id, description):
    now = datetime.now(timezone.utc)
    item = Promise(
        creator_id=user.id, owner_telegram_id=user.telegram_id,
        recipient_telegram_id=None, chat_id=chat_id,
        description=description[:2000], status="active",
        confirmed=True, reminder_at=now + timedelta(hours=23)
    )
    session.add(item)
    await session.flush()
    return item

async def get_user_promises(session, telegram_id):
    result = await session.execute(
        select(Promise).where(Promise.owner_telegram_id == telegram_id)
        .order_by(Promise.created_at.desc()).limit(20)
    )
    return result.scalars().all()
