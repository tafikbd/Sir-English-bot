"""বিষয়ের কনফিগ (মানবণ্টন) লোড করার অংশ।"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")


def bn(n) -> str:
    """সংখ্যা বাংলা অঙ্কে রূপান্তর।"""
    return str(n).translate(_BN)


def load() -> dict:
    with open(ROOT / "config" / "subjects.json", encoding="utf-8") as f:
        return json.load(f)


_DATA = load()
SUBJECTS = {s["code"]: s for s in _DATA["subjects"]}
SOURCE = _DATA["source"]


def get_subject(code: str) -> dict | None:
    return SUBJECTS.get(code)


def section_marks(sec: dict) -> int:
    return sec["answer"] * sec["marks_each"]


def subject_total(sub: dict) -> int:
    return sum(section_marks(s) for s in sub["sections"])


def language_rule(sub: dict) -> str:
    return {
        "arabic": "এটি আরবি পত্র, তাই বোর্ডের নিয়ম অনুযায়ী প্রশ্ন ও উত্তর আরবি ভাষায় হবে।",
        "bangla_arabic": "উত্তর বাংলায় লিখবে, তবে আরবি ইবারত, আয়াত ও হাদিসের মূল পাঠ হুবহু আরবিতে রাখবে।",
        "english": "Write the whole answer in English.",
        "bangla": "উত্তর সহজ বাংলায় লিখবে; পরিভাষা প্রয়োজনে ইংরেজিতে দিতে পারো।",
    }[sub["answer_language"]]
