"""বোর্ডের প্রশ্নের ধারা ও নম্বরবণ্টন সাজিয়ে দেখানো।"""
from .config import bn, section_marks, subject_total, SOURCE

_KIND = {"mcq": "বহুনির্বাচনি", "written": "লিখিত", "practical": "ব্যবহারিক", "oral": "মৌখিক"}


def format_pattern(sub: dict) -> str:
    lines = [f"📋 {sub['name']} [{sub['code']}]", f"পূর্ণমান: {bn(subject_total(sub))}", ""]
    for s in sub["sections"]:
        if s["questions"] == s["answer"]:
            q = f"{bn(s['answer'])}টি × {bn(s['marks_each'])}"
        else:
            q = f"{bn(s['questions'])}টির {bn(s['answer'])}টি × {bn(s['marks_each'])}"
        lines.append(f"• {s['name']}\n   {q} = {bn(section_marks(s))} নম্বর ({_KIND[s['kind']]})")
        if s.get("note"):
            lines.append(f"   ℹ️ {s['note']}")
    if sub.get("books"):
        lines += ["", "📚 নির্ধারিত বই/পাঠ:"] + [f"– {b}" for b in sub["books"]]
    lines += ["", f"সূত্র: {SOURCE}"]
    return "\n".join(lines)
