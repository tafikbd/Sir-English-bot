"""Groq API দিয়ে উত্তর, প্রশ্ন তৈরি ও মূল্যায়ন।"""
import logging
import os

from .config import language_rule, section_marks

MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
_client = None
ERR = "⚠️ এই মুহূর্তে উত্তর তৈরি করা যাচ্ছে না। একটু পরে আবার চেষ্টা করো।"

BASE = ("তুমি আলিম (বাংলাদেশ মাদ্রাসা শিক্ষা বোর্ড) পরীক্ষার্থীর সহায়ক শিক্ষক। "
        "শুধু নিচে দেওয়া 'নোট' থেকে কাজ করবে। নোটে না থাকলে বানিয়ে লিখবে না। "
        "কুরআনের আয়াত, হাদিস ও আরবি ইবারত নোটে যেভাবে আছে হুবহু সেভাবে দেবে; নিজে তৈরি বা সংশোধন করবে না।")


def _get():
    global _client
    if _client is None:
        from groq import AsyncGroq
        _client = AsyncGroq(api_key=os.environ["GROQ_API_KEY"])
    return _client


async def chat(system: str, user: str, temperature: float = 0.2, max_tokens: int = 1500) -> str:
    try:
        r = await _get().chat.completions.create(
            model=MODEL, temperature=temperature, max_tokens=max_tokens,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
        return r.choices[0].message.content.strip()
    except Exception:
        logging.exception("Groq error")
        return ERR


def _ctx(chunks: list[tuple[str, str]]) -> str:
    return "\n\n".join(f"[{src}]\n{txt}" for txt, src in chunks)


async def answer(sub: dict, question: str, chunks: list[tuple[str, str]]) -> str:
    system = f"{BASE}\nবিষয়: {sub['name']}\n{language_rule(sub)}\n" \
             "নোটে উত্তর না পেলে শুধু লিখবে: 'এই প্রশ্নের উত্তর নোটে পাওয়া যায়নি।'"
    return await chat(system, f"নোট:\n{_ctx(chunks)}\n\nপ্রশ্ন: {question}")


async def make_questions(sub: dict, sec: dict, chunks: list[tuple[str, str]], n: int) -> str:
    system = f"{BASE}\nবিষয়: {sub['name']}\n{language_rule(sub)}\nউত্তর লিখবে না, শুধু প্রশ্ন দেবে।"
    user = (f"নোট:\n{_ctx(chunks)}\n\nউপরের নোট থেকে '{sec['name']}' অংশের ধাঁচে {n}টি প্রশ্ন বানাও। "
            f"প্রতিটি প্রশ্ন {sec['marks_each']} নম্বরের মানের হবে। নম্বর দিয়ে সংখ্যা সাজাও।")
    return await chat(system, user, temperature=0.5, max_tokens=900)


async def grade(sub: dict, question: str, student: str, marks: int, chunks: list[tuple[str, str]]) -> str:
    system = f"{BASE}\nবিষয়: {sub['name']}\n{language_rule(sub)}\nতুমি পরীক্ষক হয়ে নম্বর দেবে।"
    user = (f"নোট:\n{_ctx(chunks)}\n\nপ্রশ্ন ({marks} নম্বর): {question}\n\nশিক্ষার্থীর উত্তর:\n{student}\n\n"
            f"এভাবে লেখো:\n১) প্রাপ্ত নম্বর: X/{marks}\n২) যা ঠিক আছে\n৩) যা বাদ গেছে বা ভুল (নোট অনুযায়ী)\n"
            "৪) আদর্শ উত্তরের সংক্ষিপ্ত রূপ (শুধু নোট থেকে)")
    return await chat(system, user, temperature=0.1, max_tokens=1100)
