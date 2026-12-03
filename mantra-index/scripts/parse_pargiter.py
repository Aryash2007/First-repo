"""F. E. Pargiter, The Mārkaṇḍeya Purāṇa translated (Bibliotheca Indica, Calcutta 1904; public domain), archive.org OCR
-> data/work/markp_pargiter.json {"MarkP 81.3": English, …}

Pargiter prints each verse number in the margin of the line on which the verse begins.  A verse's English runs from its
marked line to the next marker; a marked line is split at its first sentence break (the words before it close the
previous verse).  Canto from the 'CANTO <roman>.' headings (repeated as page heads); footnotes ('* …', '† …') are
skipped up to the next page head.  Numbers must rise by 1–3 within a canto (OCR misreads of digits are tried)."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, DATA  # noqa: E402

SRC = os.path.join(CORPUS, "ia/pargiter/in.ernet.dli.2015.47519/2015.47519.The-Markandeya-Purana_djvu.txt")
ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}


def roman(s, maxv=137):
    """Roman numeral as OCR'd: T r t f l 1 i ! U → I, n H → II, m → III, Y → V, O → C."""
    s = s.strip(" .,*-/").replace("n", "II").replace("H", "II").replace("m", "III")
    for a in "Trtfl1i!UJ":
        s = s.replace(a, "I")
    s = s.replace("K", "X").replace("Y", "V").replace("y", "V").replace("O", "C").replace("o", "C").replace("x", "X").replace("v", "V").replace("c", "C")
    s = re.sub(r"[^IVXLC]", "", s.upper())
    if not s or re.search(r"IIII|VV|XXXX|LL", s):
        return None
    t, prev = 0, 0
    for ch in reversed(s):
        v = ROMAN[ch]
        t = t - v if v < prev else t + v
        prev = max(prev, v)
    return t if 1 <= t <= maxv else None


def num(tok):
    t = tok.replace("l", "1").replace("I", "1").replace("i", "1").replace("O", "0").replace("o", "0").replace("S", "5")
    return int(t) if t.isdigit() else None


def lis(items, ok):
    """Longest chain of items (in order) where ok(earlier, later) holds between neighbours."""
    best, prev = [1] * len(items), [-1] * len(items)
    for j in range(len(items)):
        for q in range(max(0, j - 60), j):
            if best[q] + 1 > best[j] and ok(items[q], items[j]):
                best[j], prev[j] = best[q] + 1, q
    if not items:
        return []
    j = max(range(len(items)), key=lambda t: best[t])
    keep = []
    while j >= 0:
        keep.append(items[j])
        j = prev[j]
    return keep[::-1]


def main():
    L = open(SRC, encoding="utf-8", errors="replace").read().split("\n")
    # 1. canto headings (repeated as page heads): longest non-decreasing chain; a canto advances by at most one per
    #    ~90 lines (a page) between two kept headings
    heads = []
    for i, raw in enumerate(L):
        mc = re.match(r"^\s*CANTO\s+(\S{1,12}?)\s*$", raw)
        if mc and roman(mc.group(1)):
            heads.append((i, roman(mc.group(1))))
    keep = lis(heads, lambda a, b: 0 <= b[1] - a[1] <= 1 + (b[0] - a[0]) // 90)
    canto_at = dict(keep)
    # 2. lines by canto; marker candidates
    canto, notes = 0, False
    lines = {}  # canto -> [(line text, marker n or None)]
    for i, raw in enumerate(L):
        s = raw.strip()
        if not s:
            continue
        if i in canto_at:
            canto = max(canto, canto_at[i])
            notes = False
            continue
        if re.match(r"^\s*CANTO\b", s) or re.match(r"^\d{1,4}\s*$", s) or (
                len(s) < 60 and s.upper() == s and re.search(r"[A-Z]{4}", s)):
            notes = False
            continue
        if re.match(r"^[*†‡§]\s", s):
            notes = True
            continue
        if notes or not canto:
            continue
        m = re.match(r"^([0-9lIiOoS]{1,3})\s+(.*)$", s)
        n = num(m.group(1)) if m else None
        lines.setdefault(canto, []).append((m.group(2) if n else s, n))
    # 2b. a canto whose heading was never read is merged into the previous one: split where the verse numbers restart
    #     (n <= 3 after n >= 10, confirmed by the next two markers rising) and give the rest to the next canto
    c = min(lines) if lines else 0
    while c <= max(lines or [0]):
        if c not in lines:
            c += 1
            continue
        ls = lines[c]
        cand = [(k, n) for k, (_, n) in enumerate(ls) if n]
        hi = 0
        for q, (k, n) in enumerate(cand):
            nxt = [x[1] for x in cand[q + 1:q + 3]]
            if n <= 3 and hi >= 10 and len(nxt) == 2 and n < nxt[0] <= n + 3 and nxt[0] < nxt[1] <= nxt[0] + 3 \
                    and (c + 1) not in lines:
                lines[c], lines[c + 1] = ls[:k], ls[k:]
                break
            if n <= hi + 4:
                hi = max(hi, n)
        c += 1
    # 3. per canto: verse markers = longest increasing chain (a gap may not exceed the markers skipped + 4)
    buf = {}
    for c, ls in lines.items():
        cand = [(k, n) for k, (_, n) in enumerate(ls) if n]
        chain = lis(cand, lambda a, b: 0 < b[1] - a[1] <= (b[0] - a[0]) + 4)
        if chain and chain[0][1] > 12:
            chain = [x for x in chain if x[1] <= 200]
        marks = dict(chain)
        cur = None
        for k, (t, n) in enumerate(ls):
            if k in marks:
                rest = t
                b = re.search(r"[.?!;:][”\"’']?\s+(?=[A-Z“\"‘'])", rest)
                if cur and b and b.start() < len(rest) * 0.7:
                    buf.setdefault(cur, []).append(rest[:b.end()].strip())
                    rest = rest[b.end():]
                cur = (c, marks[k])
                buf.setdefault(cur, []).append(rest)
            elif cur:
                buf.setdefault(cur, []).append(t if n is None else f"{n} {t}")
    out = {}
    for (c, n), parts in buf.items():
        t = re.sub(r"\s+", " ", " ".join(parts))
        t = re.sub(r"-\s+(?=[a-z])", "", t).replace(" ,", ",").strip()
        out[f"MarkP {c}.{n}"] = t[:1500]
    json.dump(out, open(os.path.join(DATA, "work/markp_pargiter.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    from collections import Counter
    cc = Counter(k.split()[1].split(".")[0] for k in out)
    print("verses", len(out), "cantos", len(cc), "headings kept", len(keep), "of", len(heads))


if __name__ == "__main__":
    main()
