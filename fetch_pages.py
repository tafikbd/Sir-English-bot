"""ওয়েবসাইট থেকে পাতা নামিয়ে data/raw/ এ রাখার সংগ্রাহক (ধাপ ৩-এর শুরু)।

ব্যবহার:  python -m collector.fetch_pages
- collector/sources.json এ নির্ভরযোগ্য সাইটের URL দাও:
  [{"url": "https://example.com/page", "subject": "336", "trust": "high"}]
- robots.txt মানা হয়, দুই অনুরোধের মাঝে বিরতি থাকে।
- নামানো লেখা সরাসরি নোট হয়ে যায় না। আগে নিজে দেখে ঠিক মনে হলে data/notes/<কোড>/ এ সরাও।
  কুরআন, হাদিস ও আরবি ইবারত অবশ্যই যাচাই করবে।
- যে সাইট স্ক্র্যাপ নিষেধ করে বা কপিরাইটযুক্ত, সেখান থেকে পুরো লেখা কপি করো না।
"""
import hashlib
import json
import time
import urllib.robotparser
from pathlib import Path
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
UA = "AlimStudyBot/0.1 (student project)"


def allowed(url: str) -> bool:
    p = urlparse(url)
    rp = urllib.robotparser.RobotFileParser(f"{p.scheme}://{p.netloc}/robots.txt")
    try:
        rp.read()
        return rp.can_fetch(UA, url)
    except Exception:
        return False


def extract_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style", "nav", "footer", "header", "aside"]):
        t.decompose()
    return "\n".join(l.strip() for l in soup.get_text("\n").splitlines() if l.strip())


def main():
    src_file = ROOT / "collector" / "sources.json"
    if not src_file.exists():
        print("collector/sources.json নেই। আগে URL এর তালিকা বানাও।")
        return
    for s in json.loads(src_file.read_text(encoding="utf-8")):
        url = s["url"]
        if not allowed(url):
            print("robots.txt অনুমতি দেয়নি, বাদ:", url)
            continue
        r = httpx.get(url, headers={"User-Agent": UA}, timeout=30, follow_redirects=True)
        if r.status_code != 200:
            print(r.status_code, url)
            continue
        out = ROOT / "data" / "raw" / urlparse(url).netloc
        out.mkdir(parents=True, exist_ok=True)
        name = hashlib.md5(url.encode()).hexdigest()[:10] + ".txt"
        header = f"SOURCE: {url}\nSUBJECT: {s.get('subject')}\nTRUST: {s.get('trust', 'unknown')}\n\n"
        (out / name).write_text(header + extract_text(r.text), encoding="utf-8")
        print("সংরক্ষিত:", url)
        time.sleep(3)


if __name__ == "__main__":
    main()
