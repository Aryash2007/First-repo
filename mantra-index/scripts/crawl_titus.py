"""Sequential polite crawler for TITUS text pages (read-only use; TITUS forbids republication).
Usage: python3 crawl_titus.py <key> <frame-url> [<key> <frame-url> ...]
Saves pages to corpus/titus/<key>/NNN.htm and a parsed corpus/titus/<key>.jsonl with {ref, labels, text}."""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, fetch, read  # noqa: E402

BASE = "https://titus.uni-frankfurt.de/texte/"


def norm(s):
    s = s.replace("ʰ", "h").replace("r̥̄", "ṝ").replace("r̥", "ṛ").replace("l̥", "ḷ").replace("ṁ", "ṃ")
    return re.sub(r"\s+", " ", s).strip()


def parse_page(t):
    s = html.unescape(re.sub(r"<[^>]+>", " ", t))
    s = re.sub(r"[ \t]+", " ", s)
    out = []
    labels = {}
    for line in s.split("\n"):
        line = line.strip()
        if not line:
            continue
        for m in re.finditer(r"([A-Z][a-z]+(?:\s[a-z]+)?):\s*([0-9A-Za-z\.,\-]+)", line):
            labels[m.group(1)] = m.group(2)
        m = re.search(r"(Sentence|Verse|Line|Paragraph|Mantra|Sutra|Kandika)\s*:\s*([0-9A-Za-z\.,\-]+)\s+(.*)$", line)
        if m:
            txt = norm(m.group(3))
            out.append({"labels": dict(labels), "text": txt})
    return out


def crawl(key, frame_url):
    d = os.path.join(CORPUS, "titus", key)
    os.makedirs(d, exist_ok=True)
    fp = fetch(frame_url, os.path.join(d, "frame.htm"), min_interval=1.5)
    if not fp:
        print("no frame", key); return
    m = re.search(r'src="?([A-Za-z_]+?)(\d{3})\.htm', read(fp), re.I)
    if not m:
        print("no first page", key); return
    prefix = m.group(1)
    dirurl = frame_url.rsplit("/", 1)[0] + "/"
    rows, misses, n = [], 0, 1
    while misses < 2 and n < 2000:
        p = fetch(f"{dirurl}{prefix}{n:03d}.htm", os.path.join(d, f"{n:03d}.htm"), min_interval=1.5)
        if not p:
            misses += 1; n += 1; continue
        misses = 0
        for r in parse_page(read(p)):
            r["page"] = n
            rows.append(r)
        n += 1
    with open(os.path.join(CORPUS, "titus", key + ".jsonl"), "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(key, "pages", n - 3, "units", len(rows), flush=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    for i in range(0, len(args), 2):
        crawl(args[i], BASE + args[i + 1])
