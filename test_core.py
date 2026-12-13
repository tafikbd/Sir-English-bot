"""সাধারণ পরীক্ষা: python -m tests.test_core"""
import json
import tempfile
from pathlib import Path

from engine import suggest
from engine.config import SUBJECTS, subject_total
from engine.knowledge import KnowledgeBase
from engine.pattern import format_pattern


def test_marks():
    assert len(SUBJECTS) == 15
    for s in SUBJECTS.values():
        assert subject_total(s) == 100, s["name"]
    compulsory = [s for s in SUBJECTS.values() if not s["elective"]]
    assert len(compulsory) == 13
    # মানবিক: ১৩টি আবশ্যিক (১৩০০) + ঐচ্ছিক ২ পত্র (২০০) = ১৫০০
    assert sum(subject_total(s) for s in compulsory) + 200 == 1500


def test_pattern():
    t = format_pattern(SUBJECTS["336"])
    assert "বালাগাত" in t and "৯টির ৫টি × ১০" in t


def test_knowledge():
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "336").mkdir()
        (Path(d) / "336" / "a.txt").write_text(
            "বালাগাত শব্দের অর্থ পৌঁছানো।\n\nমানতিক হলো চিন্তার ভুল থেকে রক্ষাকারী বিদ্যা।", encoding="utf-8")
        (Path(d) / "331").mkdir()
        (Path(d) / "331" / "b.txt").write_text("হজ ফরজ হওয়ার শর্ত পাঁচটি।", encoding="utf-8")
        kb = KnowledgeBase(Path(d))
        r = kb.search("336", "বালাগাতের অর্থ কী?")
        assert r and "পৌঁছানো" in r[0][0]
        assert kb.search("336", "হজ ফরজের শর্ত") == []  # এক বই অন্য বইয়ের তথ্য দেয় না
        assert kb.count("999") == 0


def test_suggest(tmp=None):
    with tempfile.TemporaryDirectory() as d:
        suggest.QDIR = Path(d)
        rows = [{"year": y, "section": "balagha", "topic": "খবর", "text": "x"} for y in (2021, 2022, 2023)]
        rows += [{"year": 2023, "section": "balagha", "topic": "ইনশা", "text": "y"}]
        (Path(d) / "336.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
        a = suggest.analyze("336")
        assert a["rows"][0]["topic"] == "খবর" and a["rows"][0]["tier"] == "high"
        assert "নিশ্চিত ভবিষ্যদ্বাণী নয়" in suggest.format_suggestion("336", "বালাগাত")
        assert "যোগ হয়নি" in suggest.format_suggestion("000", "x")


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("OK", name)
