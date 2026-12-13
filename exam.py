"""বোর্ডের মানবণ্টন ধরে মডেল টেস্ট ও প্র্যাকটিস প্রশ্ন।"""
import random

from . import llm
from .config import bn, section_marks, subject_total
from .knowledge import KnowledgeBase


def outline(sub: dict) -> str:
    lines = [f"📝 {sub['name']} - মডেল টেস্ট (পূর্ণমান {bn(subject_total(sub))})", ""]
    for i, s in enumerate(sub["sections"], 1):
        lines.append(f"{bn(i)}. {s['name']}: {bn(s['answer'])}টি × {bn(s['marks_each'])} = {bn(section_marks(s))}")
    return "\n".join(lines)


async def generate_paper(sub: dict, kb: KnowledgeBase):
    """অংশ ধরে ধরে প্রশ্ন তৈরি করে (জেনারেটর)।"""
    for s in sub["sections"]:
        if s["kind"] in ("practical", "oral"):
            yield f"🧪 {s['name']} ({bn(section_marks(s))} নম্বর)\nএটি ব্যবহারিক/মৌখিক অংশ, শিক্ষকের কাছে অনুশীলন করো।"
            continue
        chunks = kb.sample(sub["code"], 4)
        if not chunks:
            yield f"⚠️ {s['name']}: এই বিষয়ের নোট এখনো যোগ হয়নি।"
            continue
        n = min(s["questions"], 8)
        label = " (নমুনা)" if s["kind"] == "mcq" and s["questions"] > n else ""
        text = await llm.make_questions(sub, s, chunks, n)
        yield f"📌 {s['name']}{label}\nউত্তর দিতে হবে {bn(s['answer'])}টি, প্রতিটি {bn(s['marks_each'])} নম্বর\n\n{text}"


def pick_practice(sub: dict, kb: KnowledgeBase):
    """একটি লিখিত অংশ ও নোটের অংশ বেছে নেয়। না পেলে None।"""
    secs = [s for s in sub["sections"] if s["kind"] == "written"]
    chunks = kb.sample(sub["code"], 3)
    if not secs or not chunks:
        return None
    return random.choice(secs), chunks
