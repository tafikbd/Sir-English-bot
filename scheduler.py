import asyncio
from datetime import datetime, timezone
from sqlalchemy import select
from app.db import SessionLocal
from app.models import Promise
from app.bot import bot
from app.config import settings

async def reminder_loop():
    while True:
        try:
            now = datetime.now(timezone.utc)
            async with SessionLocal() as session:
                result = await session.execute(
                    select(Promise).where(
                        Promise.status == "active",
                        Promise.reminder_sent.is_(False),
                        Promise.reminder_at.is_not(None),
                        Promise.reminder_at <= now
                    ).limit(100)
                )
                due = result.scalars().all()
                for item in due:
                    try:
                        await bot.send_message(
                            item.owner_telegram_id,
                            f"⏰ Promise reminder\\n{item.description}\\n\\nUse /my_promises to review."
                        )
                        item.reminder_sent = True
                    except Exception:
                        # Keep unsent reminders eligible for retry; do not mark as sent.
                        continue
                await session.commit()
        except Exception:
            # The process remains alive; production should add structured error monitoring.
            pass
        await asyncio.sleep(max(10, settings.scheduler_interval_seconds))
