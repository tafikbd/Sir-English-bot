import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from aiogram.types import Update
from app.config import settings
from app.db import init_db
from app.bot import bot, dp
from app.scheduler import reminder_loop

scheduler_task = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global scheduler_task
    await init_db()
    if settings.webhook_base_url:
        await bot.set_webhook(
            f"{settings.webhook_base_url.rstrip('/')}/telegram/webhook",
            secret_token=settings.webhook_secret
        )
    scheduler_task = asyncio.create_task(reminder_loop())
    yield
    if scheduler_task:
        scheduler_task.cancel()
    await bot.session.close()

app = FastAPI(title="PromiseKeeper API", version="0.1.0", lifespan=lifespan)

@app.get("/health")
async def health():
    return {"status": "ok", "service": "PromiseKeeper"}

@app.post("/telegram/webhook")
async def telegram_webhook(request: Request):
    if request.headers.get("X-Telegram-Bot-Api-Secret-Token") != settings.webhook_secret:
        raise HTTPException(status_code=403, detail="Invalid webhook secret")
    payload = await request.json()
    update = Update.model_validate(payload, context={"bot": bot})
    await dp.feed_update(bot, update)
    return {"ok": True}
