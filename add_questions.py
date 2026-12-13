"""পুরনো বোর্ড প্রশ্ন যোগ করার টুল।

একটি প্রশ্ন:
  python -m tools.add_questions add 336 2023 balagha "ইলমুল মাআনী: খবর" "প্রশ্নের লেখা"
CSV থেকে (কলাম: year,section,topic,text):
  python -m tools.add_questions csv 336 file.csv
"""
import csv
import json
import sys

from engine.suggest import QDIR, load_questions


def save(code, rows):
    QDIR.mkdir(parents=True, exist_ok=True)
    (QDIR / f"{code}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")


def main(argv):
    if len(argv) >= 7 and argv[1] == "add":
        code = argv[2]
        rows = load_questions(code)
        rows.append({"year": int(argv[3]), "section": argv[4], "topic": argv[5], "text": argv[6]})
        save(code, rows)
        print("যোগ হয়েছে, মোট:", len(rows))
    elif len(argv) == 4 and argv[1] == "csv":
        code = argv[2]
        rows = load_questions(code)
        with open(argv[3], encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                rows.append({"year": int(r["year"]), "section": r["section"], "topic": r["topic"], "text": r["text"]})
        save(code, rows)
        print("মোট প্রশ্ন:", len(rows))
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
