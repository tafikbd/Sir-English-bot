"""পুরনো বোর্ড প্রশ্ন বিশ্লেষণ করে সম্ভাব্য গুরুত্বপূর্ণ টপিকের র‍্যাংক।

গুরুত্বপূর্ণ: এটি পরিসংখ্যান, ভবিষ্যদ্বাণী নয়। আসবেই বা আসবেই না, এমন নিশ্চয়তা নেই।
প্রশ্ন রাখার নিয়ম: data/questions/<বিষয়-কোড>.json
  [{"year": 2023, "section": "balagha", "topic": "ইলমুল মাআনী: খবর", "text": "প্রশ্নের লেখা"}]
"""
import json
from collections import defaultdict

from .config import ROOT

QDIR = ROOT / "data" / "questions"


def load_questions(code: str) -> list[dict]:
    p = QDIR / f"{code}.json"
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8"))


def analyze(code: str) -> dict:
    qs = load_questions(code)
    years = sorted({q["year"] for q in qs})
    topics = defaultdict(set)
    for q in qs:
        topics[q["topic"]].add(q["year"])
    rows = []
    for t, ys in topics.items():
        ratio = len(ys) / len(years) if years else 0
        tier = "high" if ratio >= 0.6 else "mid" if ratio >= 0.3 else "low"
        rows.append({"topic": t, "years": sorted(ys), "count": len(ys), "ratio": ratio, "tier": tier,
                     "last": max(ys)})
    rows.sort(key=lambda r: (-r["ratio"], -r["last"]))
    return {"years": years, "rows": rows}


def format_suggestion(code: str, name: str) -> str:
    a = analyze(code)
    if not a["years"]:
        return (f"📊 {name}\n\nএই বিষয়ের পুরনো বোর্ড প্রশ্ন এখনো যোগ হয়নি, তাই সাজেশন বানানো যাচ্ছে না।\n"
                "প্রশ্ন যোগ করতে tools/add_questions.py ব্যবহার করো।")
    icon = {"high": "🔴 প্রায়ই আসে", "mid": "🟡 মাঝে মাঝে আসে", "low": "⚪ কম এসেছে"}
    out = [f"📊 {name}: সাজেশন বিশ্লেষণ", f"বিশ্লেষিত বছর: {', '.join(map(str, a['years']))}", ""]
    for tier in ("high", "mid", "low"):
        rs = [r for r in a["rows"] if r["tier"] == tier]
        if rs:
            out.append(icon[tier])
            out += [f"• {r['topic']} ({r['count']}/{len(a['years'])} বছর, শেষ: {r['last']})" for r in rs[:12]]
            out.append("")
    if len(a["years"]) < 3:
        out.append("⚠️ ৩ বছরের কম প্রশ্ন আছে, তাই এই র‍্যাংক দুর্বল।")
    out.append("ℹ️ এটি আগের প্রশ্নের হিসাব, নিশ্চিত ভবিষ্যদ্বাণী নয়। কোনো টপিক বাদ দিয়ে পড়ো না।")
    return "\n".join(out)
