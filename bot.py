from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery
from sqlalchemy import select
from app.config import settings
from app.db import SessionLocal
from app.models import Promise
from app.services import get_or_create_user, create_promise, get_user_promises
from app.i18n import TEXT
from app.keyboards import language_keyboard, promise_keyboard

bot = Bot(token=settings.bot_token)
dp = Dispatcher()

@dp.message(CommandStart())
async def start(message: Message):
    async with SessionLocal() as session:
        user = await get_or_create_user(session, message.from_user)
        await session.commit()
        lang = user.language
    await message.answer(TEXT[lang]["welcome"], reply_markup=language_keyboard())

@dp.callback_query(F.data.startswith("lang:"))
async def set_language(call: CallbackQuery):
    lang = call.data.split(":")[1]
    async with SessionLocal() as session:
        user = await get_or_create_user(session, call.from_user)
        user.language = lang
        await session.commit()
    await call.answer()
    await call.message.answer(TEXT[lang]["language"])

@dp.message(Command("help"))
async def help_command(message: Message):
    async with SessionLocal() as session:
        user = await get_or_create_user(session, message.from_user)
        lang = user.language
        await session.commit()
    await message.answer(TEXT[lang]["create"] + "\\n/my_promises — list your promises\\n/language — choose language")

@dp.message(Command("language"))
async def language_command(message: Message):
    await message.answer("Choose your language / ভাষা নির্বাচন করুন", reply_markup=language_keyboard())

@dp.message(Command("promise"))
async def promise_command(message: Message):
    description = (message.text or "").partition(" ")[2].strip()
    async with SessionLocal() as session:
        user = await get_or_create_user(session, message.from_user)
        lang = user.language
        if not description:
            await session.commit()
            await message.answer(TEXT[lang]["invalid"] + "\\n" + TEXT[lang]["create"])
            return
        item = await create_promise(session, user, message.chat.id, description)
        await session.commit()
        pid = item.id
    await message.answer(
        f"🟣 PromiseKeeper\\n\\n📝 {description}\\n\\n{TEXT[lang]['saved']}",
        reply_markup=promise_keyboard(pid, lang)
    )

@dp.message(Command("my_promises"))
async def my_promises(message: Message):
    async with SessionLocal() as session:
        user = await get_or_create_user(session, message.from_user)
        lang = user.language
        rows = await get_user_promises(session, user.telegram_id)
        await session.commit()
    if not rows:
        await message.answer(TEXT[lang]["empty"])
        return
    lines = [TEXT[lang]["my"]]
    for p in rows:
        lines.append(f"#{p.id} · {p.description[:100]} · {p.status}")
    await message.answer("\\n".join(lines))

@dp.callback_query(F.data.startswith(("confirm:", "done:", "snooze:")))
async def promise_action(call: CallbackQuery):
    action, raw_id = call.data.split(":")
    async with SessionLocal() as session:
        result = await session.execute(select(Promise).where(Promise.id == int(raw_id)))
        item = result.scalar_one_or_none()
        if not item:
            await call.answer("Promise not found", show_alert=True)
            return
        # Only the promise owner or creator may update this initial MVP record.
        if call.from_user.id not in (item.owner_telegram_id,):
            await call.answer("Only the promise owner can update this promise.", show_alert=True)
            return
        user_result = await session.execute(select(User).where(User.telegram_id == call.from_user.id))
        user = user_result.scalar_one_or_none()
        lang = user.language if user else "en"
        if action == "confirm":
            item.confirmed = True
            item.status = "active"
            reply = TEXT[lang]["confirmed"]
        elif action == "done":
            item.status = "completed"
            reply = TEXT[lang]["completed"]
        else:
            from datetime import datetime, timedelta, timezone
            item.reminder_at = datetime.now(timezone.utc) + timedelta(days=1)
            item.reminder_sent = False
            reply = TEXT[lang]["snoozed"]
        await session.commit()
    await call.answer(reply, show_alert=True)

