"""The Matsya Purāṇam, translated by a Taluqdar of Oudh (Sacred Books of the Hindus 17, Allahabad 1916–17; public
domain), archive.org OCR: Part I (dli.2015.461403, chapters 1–128) and Part II (india.history.resource.118363,
chapters 129–292) -> data/work/matsya_sbh.json {"MatsP 13.25": English, …}

Each paragraph of the translation ends with the numbers of the verses it renders: '…—42.' or '…—1-3.'.  The paragraph
is attached to each of those verses ('[vv. a–b]' for a range).  Chapters from 'CHAPTER <roman>.' headings (longest
rising chain; the running heads repeat them); footnotes are skipped up to the next page head."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, DATA  # noqa: E402
from parse_pargiter import lis, roman  # noqa: E402

SRCS = [os.path.join(CORPUS, "ia/sbh/in.ernet.dli.2015.461403/2015.461403.The-Sacred_djvu.txt"),
        os.path.join(CORPUS, "ia/sbh/india.history.resource.118363/118363_djvu.txt")]
MARK = re.compile(r"[—–]\s*([0-9ilIoOS]{1,3})(?:\s*[-–—]\s*([0-9ilIoOS]{1,3}))?\s*\.(?=\s|$|[\"”’'])")
NOTE = re.compile(r"^\s*(?:[*†‡§¶]|\+|[1-9]\s+[A-Z][a-z]+\s*[=:,]|t\s)\s*\S")


def num(t):
    t = t.replace("i", "1").replace("l", "1").replace("I", "1").replace("o", "0").replace("O", "0").replace("S", "5")
    return int(t) if t.isdigit() else None


UNITS = {"one": 1, "first": 1, "two": 2, "second": 2, "three": 3, "third": 3, "four": 4, "fourth": 4, "five": 5,
         "fifth": 5, "six": 6, "sixth": 6, "seven": 7, "seventh": 7, "eight": 8, "eighth": 8, "nine": 9, "ninth": 9,
         "ten": 10, "tenth": 10, "eleven": 11, "eleventh": 11, "twelve": 12, "twelfth": 12, "thirteen": 13,
         "thirteenth": 13, "fourteen": 14, "fourteenth": 14, "fifteen": 15, "fifteenth": 15, "sixteen": 16,
         "sixteenth": 16, "seventeen": 17, "seventeenth": 17, "eighteen": 18, "eighteenth": 18, "nineteen": 19,
         "nineteenth": 19, "twenty": 20, "twentieth": 20, "thirty": 30, "thirtieth": 30, "forty": 40, "fortieth": 40,
         "fifty": 50, "fiftieth": 50, "sixty": 60, "sixtieth": 60, "seventy": 70, "seventieth": 70, "eighty": 80,
         "eightieth": 80, "ninety": 90, "ninetieth": 90}


def ordinal_words(s):
    """'Here ends the one hundred and forty-third chapter …' -> 143."""
    m = re.search(r"ends?\s+the\s+(.{3,60}?)\s+chapter", s, re.I)
    if not m:
        return None
    total, cur = 0, 0
    for w in re.findall(r"[a-z]+", m.group(1).lower()):
        if w == "hundred":
            cur = (cur or 1) * 100
        elif w in UNITS:
            cur += UNITS[w]
        elif w == "and":
            continue
        else:
            return None
    total += cur
    return total or None


def parse(path):
    L = open(path, encoding="utf-8", errors="replace").read().split("\n")
    heads = []
    for i, l in enumerate(L):
        m = re.match(r"^\s*CHAPTER\s+([IVXLCTltKY1]{1,10})\s*[.,]?\s*\S{0,6}\s*$", l)
        if m and roman(m.group(1), 300):
            heads.append((i, roman(m.group(1), 300)))
    keep = lis(heads, lambda a, b: 0 <= b[1] - a[1] <= 1 + (b[0] - a[0]) // 60)
    kept = dict(keep)
    if not keep:
        return {}
    # chapter of each line: kept headings, and 'Here ends the <ordinal> chapter' (next line starts chapter n + 1)
    chap_lines, c = {}, keep[0][1]
    notes = False
    for i in range(keep[0][0], len(L)):
        s = re.sub(r"\s+", " ", L[i]).strip()
        if not s:
            continue
        if i in kept:
            if kept[i] >= c:
                c = kept[i]
            notes = False
            continue
        if s.startswith("Here ends") or s.startswith("Hore ends") or s.startswith("Here end"):
            n = ordinal_words(s)
            if n and c - 1 <= n <= c + 5:
                c = n + 1
            notes = False
            continue
        if "MATSYA PUR" in s.upper() or re.match(r"^\s*CHAPTER\b", s) or re.match(r"^\d{1,3}\s*$", s):
            notes = False
            continue
        if NOTE.match(s):
            notes = True
            continue
        if notes:
            continue
        chap_lines.setdefault(c, []).append(s)
    res = {}
    for c, out in chap_lines.items():
        t = " ".join(out)
        t = re.sub(r"(?<=[a-z])[-¬]\s+(?=[a-z])", "", t)
        cand = []
        for m in MARK.finditer(t):
            a = num(m.group(1))
            b = num(m.group(2)) if m.group(2) else a
            if a and b and a <= b <= a + 15:
                cand.append((len(cand), a, b, m.start(), m.end()))
        chain = lis(cand, lambda x, y: x[2] < y[1] <= x[2] + (y[0] - x[0]) + 6)
        pos = 0
        for _, a, b, st, en in chain:
            seg = t[pos:st].strip(" .;,")
            pos = en
            seg = re.sub(r"[\^®©°†‡§¹²³⁴⁵⁶⁷⁸⁹*]", "", seg)
            seg = re.sub(r"\s+([,;:.!?])", r"\1", re.sub(r"\s+", " ", seg)).strip()
            seg = re.split(r"\b[NnAa]\W?ote\s*[.:,]?\s*[—–-]", seg)[0].strip()
            if len(seg) < 10:
                continue
            for v in range(a, b + 1):
                key = f"MatsP {c}.{v}"
                if key not in res:
                    res[key] = ((f"[vv. {a}–{b}] " if b > a else "") + seg)[:1500]
    return res


def main():
    out = {}
    for p in SRCS:
        if os.path.exists(p):
            for k, v in parse(p).items():
                out.setdefault(k, v)
    json.dump(out, open(os.path.join(DATA, "work/matsya_sbh.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    from collections import Counter
    cc = Counter(int(k.split()[1].split(".")[0]) for k in out)
    print("verses", len(out), "chapters", len(cc), "first/last", min(cc or [0]), max(cc or [0]))
    print("missing", [c for c in range(1, 292) if c not in cc][:80])


if __name__ == "__main__":
    main()
