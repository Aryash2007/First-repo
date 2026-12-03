"""Annie Besant, The Bhagavad Gita or the Lord's Song (1896; public domain), archive.org OCR (bhagavadgt00besagoog)
-> data/work/bhg_besant.json {"c.v": english}"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, DATA  # noqa: E402

SRCS = [os.path.join(CORPUS, "ia/besant2/bhagavadgt00besagoog/bhagavadgt00besagoog_djvu.txt"),
        os.path.join(CORPUS, "ia/besant2/in.ernet.dli.2015.96466/2015.96466.The-Bhagavad-Gita_djvu.txt")]
COUNTS = [47, 72, 43, 42, 29, 47, 30, 28, 34, 42, 55, 20, 35, 27, 20, 24, 28, 78]


ORD = ["FIRST", "SECOND", "THIRD", "FOURTH", "FIFTH", "SIXTH", "SEVENTH", "EIGHTH", "NINTH", "TENTH", "ELEVENTH",
       "TWELFTH", "THIRTEENTH", "FOURTEENTH", "FIFTEENTH", "SIXTEENTH", "SEVENTEENTH", "EIGHTEENTH"]
STATE = {"ch": 1}


def clean_para(p):
    import difflib
    out = []
    for l in p.split("\n"):
        s = l.strip()
        if not s:
            continue
        mh = re.match(r"^([A-Za-z]+)\s+DISCOURSE", s)
        if mh:
            c = difflib.get_close_matches(mh.group(1).upper(), ORD, n=1, cutoff=0.6)
            if c:
                STATE["ch"] = ORD.index(c[0]) + 1
            continue
        if re.match(r"^\d*\s*THE BHAGAVAD", s, re.I):
            continue
        s = re.sub(r"\b[S\d][\d ]*\s*THE BHAGAVAD \S+\.?", "", s)
        if out and out[-1].endswith("-"):
            out[-1] = out[-1][:-1] + s
        else:
            out.append(s)
    return " ".join(out)


def parse(src):
    STATE["ch"] = 1
    t = open(src, encoding="utf-8", errors="replace").read()
    t = re.sub(r"[ \t]+", " ", t)
    t = t[t.find("FIRST DISCOURSE"):]
    out, clean = {}, set()
    ch, buf, prev = 1, [], (0, 0)
    for p in re.split(r"\n\s*\n", t):
        s = clean_para(p)
        if not s:
            continue
        ch = STATE["ch"]
        if re.search(r"glorious Upanishad", s[:40], re.I):
            buf = []
            continue
        s = re.sub(r"\(([0-9ilIoOS]{1,2})\)", lambda m: "(" + m.group(1).translate(str.maketrans("ilIoOS", "111005")) + ")", s)
        if re.match(r"^['\"*†‡]|^t [A-Z]|^\d\s+[A-Z]", s):
            continue
        last_end = 0
        for m in re.finditer(r"\((\d{1,2})\)", s):
            seg = s[last_end:m.start()].strip()
            last_end = m.end()
            n = int(m.group(1))
            buf.append(seg)
            txt = re.sub(r"\s+", " ", " ".join(x for x in buf if x)).strip(" .,;")
            txt = re.sub(r"(?<![A-Za-z])0 ", "O ", txt).replace(" ,", ",").replace(" ;", ";").replace(" :", ":")
            txt = re.sub(r"\s*\*\s*", " ", txt)
            buf = []
            if ch <= 18 and txt and n <= COUNTS[ch - 1] and f"{ch}.{n}" not in out:
                out[f"{ch}.{n}"] = txt
                if n == 1 or prev == (ch, n - 1):
                    clean.add(f"{ch}.{n}")
                prev = (ch, n)
        tail = s[last_end:].strip()
        if tail:
            buf.append(tail)
    return out, clean


def confirmed(A, B, c, v):
    """B's numbering agrees with A's around this verse (a neighbour's text is near-identical)."""
    import difflib
    for w in (v - 1, v + 1, v - 2, v + 2):
        a, b = A.get(f"{c}.{w}"), B.get(f"{c}.{w}")
        if a and b and difflib.SequenceMatcher(None, a[:150], b[:150]).ratio() > 0.6:
            return True
    return False


def main():
    A, ca = parse(SRCS[0])
    B, cb = parse(SRCS[1])
    out, flag = {}, 0
    for c in range(1, 19):
        for v in range(1, COUNTS[c - 1] + 1):
            k = f"{c}.{v}"
            if k in ca:
                out[k] = A[k]
            elif k in cb and confirmed(A, B, c, v):
                out[k] = B[k]
            elif k in A:
                out[k] = A[k] + " [OCR: may include the preceding verse]"
                flag += 1
    print("clean A", len(ca), "clean B", len(cb), "flagged", flag)
    json.dump(out, open(os.path.join(DATA, "work/bhg_besant.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    got = {c: sum(1 for k in out if k.startswith(f"{c}.")) for c in range(1, 19)}
    print("verses", len(out), got)


if __name__ == "__main__":
    main()
