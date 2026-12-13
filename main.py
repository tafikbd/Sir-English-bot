"""আলিম স্টাডি টেলিগ্রাম বট: মেনু, প্রশ্নোত্তর, প্র্যাকটিস, মডেল টেস্ট, সাজেশন।
চালাও:  python -m bot.main
"""
import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv

from engine import exam, llm
from engine.config import SUBJECTS, bn, get_subject
from engine.knowledge import KnowledgeBase
from engine.pattern import format_pattern
from engine.suggest import format_suggestion

router = Router()
kb = KnowledgeBase()


class S(StatesGroup):
    asking = State()
    answering = State()


WELCOME = ("আসসালামু আলাইকুম! আমি আলিম (মানবিক) পরীক্ষার প্রস্তুতির বট।\n"
           "নিচ থেকে বিষয় বেছে নাও।")


def subjects_kb():
    b = InlineKeyboardBuilder()
    for code, s in SUBJECTS.items():
        b.button(text=s["name"], callback_data=f"sub:{code}")
    b.adjust(2)
    return b.as_markup()


def menu_kb(code: str):
    b = InlineKeyboardBuilder()
    for text, key in (("📋 মানবণ্টন", "pat"), ("❓ প্রশ্ন করো", "ask"), ("✍️ প্র্যাকটিস", "prac"),
                      ("🧪 মডেল টেস্ট", "exam"), ("📊 সাজেশন", "sug")):
        b.button(text=text, callback_data=f"{key}:{code}")
    b.button(text="⬅️ বিষয় তালিকা", callback_data="home")
    b.adjust(2, 2, 1, 1)
    return b.as_markup()


async def send_long(msg: Message, text: str, **kw):
    for i in range(0, len(text), 3900):
        await msg.answer(text[i:i + 3900], **kw)


@router.message(CommandStart())
@router.message(Command("menu"))
async def start(m: Message, state: FSMContext):
    await state.clear()
    await m.answer(WELCOME, reply_markup=subjects_kb())


@router.message(Command("cancel"))
async def cancel(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("বাতিল। /menu দিয়ে আবার শুরু করো।")


@router.callback_query(F.data == "home")
async def home(c: CallbackQuery, state: FSMContext):
    await state.clear()
    await c.message.answer(WELCOME, reply_markup=subjects_kb())
    await c.answer()


@router.callback_query(F.data.startswith("sub:"))
async def open_subject(c: CallbackQuery, state: FSMContext):
    await state.clear()
    code = c.data.split(":")[1]
    sub = get_subject(code)
    n = kb.count(code)
    status = f"নোট যোগ আছে: {bn(n)}টি অংশ" if n else "⚠️ এই বিষয়ের নোট এখনো যোগ হয়নি"
    await c.message.answer(f"{sub['name']}\n{status}", reply_markup=menu_kb(code))
    await c.answer()


@router.callback_query(F.data.startswith("pat:"))
async def show_pattern(c: CallbackQuery):
    await send_long(c.message, format_pattern(get_subject(c.data.split(":")[1])))
    await c.answer()


@router.callback_query(F.data.startswith("sug:"))
async def show_suggestion(c: CallbackQuery):
    code = c.data.split(":")[1]
    await send_long(c.message, format_suggestion(code, get_subject(code)["name"]))
    await c.answer()


@router.callback_query(F.data.startswith("ask:"))
async def ask_mode(c: CallbackQuery, state: FSMContext):
    code = c.data.split(":")[1]
    await state.set_state(S.asking)
    await state.update_data(code=code)
    await c.message.answer(f"{get_subject(code)['name']}: তোমার প্রশ্ন লেখো। বের হতে /cancel")
    await c.answer()


@router.message(S.asking, F.text, ~F.text.startswith("/"))
async def do_ask(m: Message, state: FSMContext):
    code = (await state.get_data())["code"]
    sub = get_subject(code)
    chunks = kb.search(code, m.text)
    if not chunks:
        await m.answer("এই বিষয়ে নোট নেই বা মেলার মতো অংশ পাওয়া যায়নি।")
        return
    reply = await llm.answer(sub, m.text, chunks)
    srcs = ", ".join(sorted({s for _, s in chunks}))
    await send_long(m, f"{reply}\n\n📎 সূত্র: {srcs}")


@router.callback_query(F.data.startswith("prac:"))
async def practice(c: CallbackQuery, state: FSMContext):
    code = c.data.split(":")[1]
    sub = get_subject(code)
    picked = exam.pick_practice(sub, kb)
    if not picked:
        await c.message.answer("প্র্যাকটিসের জন্য এই বিষয়ের নোট দরকার। data/notes/ এ যোগ করো।")
        await c.answer()
        return
    sec, chunks = picked
    q = await llm.make_questions(sub, sec, chunks, 1)
    await state.set_state(S.answering)
    await state.update_data(code=code, question=q, marks=sec["marks_each"])
    await c.message.answer(f"✍️ {sec['name']} ({bn(sec['marks_each'])} নম্বর)\n\n{q}\n\nউত্তর লেখো। বের হতে /cancel")
    await c.answer()


@router.message(S.answering, F.text, ~F.text.startswith("/"))
async def do_grade(m: Message, state: FSMContext):
    d = await state.get_data()
    sub = get_subject(d["code"])
    chunks = kb.search(d["code"], d["question"] + " " + m.text, k=4)
    result = await llm.grade(sub, d["question"], m.text, d["marks"], chunks)
    await state.clear()
    await send_long(m, f"{result}\n\nআবার প্র্যাকটিস করতে /menu")


@router.callback_query(F.data.startswith("exam:"))
async def model_test(c: CallbackQuery):
    code = c.data.split(":")[1]
    sub = get_subject(code)
    await c.message.answer(exam.outline(sub) + "\n\nপ্রশ্ন তৈরি হচ্ছে, একটু অপেক্ষা করো...")
    await c.answer()
    async for part in exam.generate_paper(sub, kb):
        await send_long(c.message, part)


async def main():
    load_dotenv()
    logging.basicConfig(level=logging.INFO)
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token or not os.getenv("GROQ_API_KEY"):
        raise SystemExit(".env ফাইলে TELEGRAM_BOT_TOKEN ও GROQ_API_KEY দাও (.env.example দেখো)।")
    bot = Bot(token)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
