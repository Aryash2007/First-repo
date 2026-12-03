"""Arthur Avalon (J. Woodroffe), Tantra of the Great Liberation (Mahānirvāṇa Tantra), London 1913 — public domain;
two archive.org OCR copies (dli.ernet.205077: chapters I–VIII; dli.csl.5754: VII–XIV)
-> data/work/mnt_avalon.json {"MNT 3.12": English, …}

Avalon's translation is continuous prose with the verse numbers in parentheses after each sentence group: '(5)',
'(5-6)'.  The text before a marker belongs to that verse (to each verse of a range, marked '[vv. a–b]').  Chapters from
'CHAPTER <roman>' headings (the longest rising chain, so the table of contents is ignored; a restart of the verse numbers
without a heading opens the next chapter).  Footnotes run from a line that starts with a note mark to the next page
head ('… TANTRA OF THE GREAT LIBERATION …')."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, DATA  # noqa: E402
from parse_pargiter import lis, roman  # noqa: E402

SRCS = [os.path.join(CORPUS, "ia/avalon_mnt/dli.ernet.205077/205077-Tantra Of Great Liberation_djvu.txt"),
        os.path.join(CORPUS, "ia/avalon_mnt/dli.csl.5754/5754_djvu.txt")]
MARK = re.compile(r"\(\s*([0-9ilIoOS]{1,3})(?:\s*[-–—]\s*([0-9ilIoOS]{1,3}))?\s*\)")
NOTE = re.compile(r"^\s*(?:[1-9][0-9]?|[\^®©°*†‡§¹²³⁴⁵⁶⁷⁸⁹])\s+\S")


def num(t):
    t = t.replace("i", "1").replace("l", "1").replace("I", "1").replace("o", "0").replace("O", "0").replace("S", "5")
    return int(t) if t.isdigit() else None


def parse(path):
    L = open(path, encoding="utf-8", errors="replace").read().split("\n")
    heads = []
    for i, l in enumerate(L):
        m = re.match(r"^\s*CHAPTE\s?R\s+([IVXLl1]{1,6})\s*\.?\s*$", l)
        if m and roman(m.group(1)):
            heads.append((i, roman(m.group(1))))
    keep = lis(heads, lambda a, b: 0 <= b[1] - a[1] <= 1 + (b[0] - a[0]) // 300 and b[0] - a[0] > 40 or b[1] == a[1])
    if not keep:
        return {}
    starts = {}
    for i, c in keep:
        starts.setdefault(c, i)
    order = sorted(starts.items(), key=lambda x: x[1])
    text = {}  # chapter -> list of main-text lines
    for k, (c, i0) in enumerate(order):
        i1 = order[k + 1][1] if k + 1 < len(order) else len(L)
        notes, out = False, []
        for l in L[i0 + 1:i1]:
            s = re.sub(r"\s+", " ", l).strip()
            if not s:
                continue
            if "GREAT LIBERATION" in s.upper() or re.match(r"^\s*CHAPTE\s?R\b", s) or re.match(r"^\d{1,3}\s*$", s):
                notes = False
                continue
            if NOTE.match(s) and not MARK.search(s[:12]):
                notes = True
                continue
            if notes:
                continue
            out.append(s)
        text[c] = out
    # a chapter whose heading was not read: split where the verse markers restart (≤ 2 after ≥ 20, then rising)
    for c in sorted(text):
        if (c + 1) in text:
            continue
        t = " ".join(text[c])
        ms = [(m.start(), num(m.group(1))) for m in MARK.finditer(t)]
        hi = 0
        for q, (p0, a) in enumerate(ms):
            if a is None:
                continue
            nxt = [x[1] for x in ms[q + 1:q + 4] if x[1]]
            if a <= 8 and hi >= 30 and len(nxt) >= 3 and nxt == sorted(nxt) and nxt[-1] <= a + 8 and nxt[0] > a:
                cut = t.rfind(". ", 0, p0) + 1
                text[c], text[c + 1] = [t[:cut]], [t[cut:]]
                break
            if a <= hi + 20:
                hi = max(hi, a)
    res = {}
    for c, lines in text.items():
        t = " ".join(lines)
        t = re.sub(r"\s+", " ", t)
        t = re.sub(r"(?<=[a-z])-\s+(?=[a-z])", "", t).replace("¬ ", "")
        cand = []
        for m in MARK.finditer(t):
            a_ = num(m.group(1))
            b_ = num(m.group(2)) if m.group(2) else a_
            if a_ and b_ and a_ <= b_ <= a_ + 12:
                cand.append((len(cand), a_, b_, m.start(), m.end()))
        chain = lis(cand, lambda x, y: x[2] <= y[1] <= x[2] + (y[0] - x[0]) + 6 and y[1] >= x[1] + (0 if y[2] > x[2] else 1))
        pos = 0
        for _, a_, b_, st, en in chain:
            seg = t[pos:st].strip(" .;,")
            pos = en
            seg = re.sub(r"[\^®©°†‡§¹²³⁴⁵⁶⁷⁸⁹]|(?<=[A-Za-z,;.!?\"”’])\d{1,2}(?=\s|$)", "", seg)
            seg = re.sub(r"\s+([,;:.!?])", r"\1", re.sub(r"\s+", " ", seg)).strip()
            if len(seg) < 8:
                continue
            for v in range(a_, b_ + 1):
                key = f"MNT {c}.{v}"
                if key not in res:
                    res[key] = ((f"[vv. {a_}–{b_}] " if b_ > a_ else "") + seg)[:1500]
    return res


def main():
    out = {}
    for p in SRCS:
        if os.path.exists(p):
            for k, v in parse(p).items():
                out.setdefault(k, v)
    json.dump(out, open(os.path.join(DATA, "work/mnt_avalon.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    from collections import Counter
    cc = Counter(int(k.split()[1].split(".")[0]) for k in out)
    print("verses", len(out), dict(sorted(cc.items())))


if __name__ == "__main__":
    main()
