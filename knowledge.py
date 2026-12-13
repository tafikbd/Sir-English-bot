"""নোট থেকে তথ্য খোঁজার অংশ (বিষয়ভিত্তিক আলাদা সূচি, BM25)।

নোট রাখার নিয়ম: data/notes/<বিষয়-কোড>/ ফোল্ডারে .txt, .md বা .pdf ফাইল।
এক বইয়ের নোট অন্য বইয়ের সাথে মিশবে না, কারণ প্রতি বিষয়ের সূচি আলাদা।
"""
import math
import re
from collections import Counter
from pathlib import Path

from .config import ROOT

TOKEN_RE = re.compile(r"[A-Za-z0-9\u0980-\u09FF\u0600-\u06FF]+")
# আরবি হরকত বাদ দিয়ে মেলানো সহজ করা
HARAKAT = re.compile(r"[\u064B-\u065F\u0670]")
BN_SUFFIXES = ("গুলো", "গুলি", "দের", "েরা", "ের", "রা", "কে", "তে", "টি", "টা", "ে", "র")


def tokenize(text: str) -> list[str]:
    text = HARAKAT.sub("", text.lower())
    out = []
    for t in TOKEN_RE.findall(text):
        for suf in BN_SUFFIXES:
            if t.endswith(suf) and len(t) - len(suf) >= 2:
                t = t[: -len(suf)]
                break
        out.append(t)
    return out


def chunk_text(text: str, size: int = 700, overlap: int = 120) -> list[str]:
    text = re.sub(r"\n{3,}", "\n\n", text.strip())
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks, cur = [], ""
    for p in paras:
        if len(cur) + len(p) + 2 <= size:
            cur = f"{cur}\n\n{p}" if cur else p
            continue
        if cur:
            chunks.append(cur)
        while len(p) > size:  # লম্বা অনুচ্ছেদ ভাঙা
            chunks.append(p[:size])
            p = p[size - overlap:]
        cur = p
    if cur:
        chunks.append(cur)
    return chunks


def read_file(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError:
            return ""
        return "\n\n".join((pg.extract_text() or "") for pg in PdfReader(str(path)).pages)
    return path.read_text(encoding="utf-8", errors="ignore")


class BM25:
    def __init__(self, docs: list[list[str]], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.tf = [Counter(d) for d in docs]
        self.len = [len(d) for d in docs]
        self.n = len(docs)
        self.avg = (sum(self.len) / self.n) if self.n else 0
        self.df = Counter()
        for d in docs:
            self.df.update(set(d))

    def top(self, query: list[str], k: int = 4) -> list[tuple[int, float]]:
        scores = []
        for i in range(self.n):
            s = 0.0
            for t in set(query):
                f = self.tf[i].get(t, 0)
                if not f:
                    continue
                idf = math.log(1 + (self.n - self.df[t] + 0.5) / (self.df[t] + 0.5))
                s += idf * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.len[i] / (self.avg or 1)))
            if s > 0:
                scores.append((i, s))
        return sorted(scores, key=lambda x: -x[1])[:k]


class KnowledgeBase:
    def __init__(self, notes_dir: Path | None = None):
        self.notes_dir = Path(notes_dir) if notes_dir else ROOT / "data" / "notes"
        self._idx: dict[str, tuple[BM25, list[tuple[str, str]]]] = {}

    def _build(self, code: str):
        folder = self.notes_dir / code
        chunks: list[tuple[str, str]] = []  # (টেক্সট, ফাইলের নাম)
        if folder.is_dir():
            for f in sorted(folder.rglob("*")):
                if f.suffix.lower() in {".txt", ".md", ".pdf"}:
                    for c in chunk_text(read_file(f)):
                        chunks.append((c, f.name))
        bm = BM25([tokenize(c) for c, _ in chunks])
        self._idx[code] = (bm, chunks)

    def reload(self, code: str | None = None):
        if code:
            self._idx.pop(code, None)
        else:
            self._idx.clear()

    def count(self, code: str) -> int:
        if code not in self._idx:
            self._build(code)
        return len(self._idx[code][1])

    def search(self, code: str, query: str, k: int = 4) -> list[tuple[str, str]]:
        if code not in self._idx:
            self._build(code)
        bm, chunks = self._idx[code]
        return [chunks[i] for i, _ in bm.top(tokenize(query), k)]

    def sample(self, code: str, k: int = 3) -> list[tuple[str, str]]:
        """প্রশ্ন বানানোর জন্য এলোমেলো কয়েকটি অংশ।"""
        import random
        if code not in self._idx:
            self._build(code)
        chunks = self._idx[code][1]
        return random.sample(chunks, min(k, len(chunks)))
