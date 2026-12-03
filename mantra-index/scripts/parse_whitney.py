"""Parse Whitney's Atharva-Veda translation (HOS 7-8, 1905; public domain) from archive.org OCR.
Line-based. Output: data/work/av_whitney.jsonl, one record per hymn:
 {book, hymn, title, anukr, notes, verses: {n: translation}}"""
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, DATA, write_jsonl  # noqa: E402

FILES = [os.path.join(CORPUS, "ia/atharvavedasamhi01whituoft/atharvavedasamhi01whituoft_djvu.txt"),
         os.path.join(CORPUS, "ia/atharvavedasamhi02whituoft/atharvavedasamhi02whituoft_djvu.txt")]
ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8, "IX": 9, "X": 10, "XI": 11,
         "XII": 12, "XIII": 13, "XIV": 14, "XV": 15, "XVI": 16, "XVII": 17, "XVIII": 18, "XIX": 19, "XX": 20}
RUNHDR = re.compile(r"(TRANSLATION\s+AND\s+NOTES|THE\s+ATHARVA)", re.I)
BOOKWORD = re.compile(r"BOOK\s+([IVXL]{1,5})\b", re.I)
ANUKR_HINT = re.compile(r"(devaty|stubh|stubk|gayatr|gdyatr|jagat|rcam|as\s+above|etc\.|anu-?\s*stub|brhat|pankt|"
                        r"virdd|virad|bhurij|uszik|usnih|uṣṇih|pada|dsuri|asuri|prajapatya|nicrt|svarad)", re.I)
HEADLINE = re.compile(r"^\s*([^\s.()]{1,4})\.?\s*(?:\(\s*[^\s()]{1,4}\s*\)\.?)?\s{2,}([A-Z\[\"'(][^.]{1,140}.*)$")
VERSELINE = re.compile(r"^\s*(\S{1,3})\.\s{1,}(\S.*)$")


def ocr_int(tok):
    t = tok.strip().strip("|[(")
    t = t.replace("I", "1").replace("l", "1").replace("i", "1").replace("O", "0").replace("o", "0").replace("S", "5")
    return int(t) if t.isdigit() else None


def load_lines():
    lines = []
    for f in FILES:
        lines += open(f, encoding="utf-8", errors="replace").read().split("\n")
    return [l.rstrip() for l in lines]


BOUNDS = [(11274, 1), (13371, 2), (16065, 3), (19411, 4), (23884, 5), (27472, 6), (33796, 7), (38897, 8),
          (41564, 9), (44230, 10), (47011, 11), (49993, 12), (52860, 13), (54550, 14), (56284, 15), (57672, 16),
          (58476, 17), (58906, 18), (63662, 19)]
ANUKR_START = re.compile(r"^\s*[\[\\|_L{(^]+\s*\^?\s*\S.{0,70}?—")


EXPECTED = {1: 35, 2: 36, 3: 31, 4: 40, 5: 31, 6: 142, 7: 118, 8: 10, 9: 10, 10: 10, 11: 10, 12: 5,
            13: 4, 14: 2, 15: 18, 16: 9, 17: 1, 18: 4, 19: 72}


def book_of(i):
    b = 0
    for start, n in BOUNDS:
        if i >= start:
            b = n
    return b


def main():
    L = load_lines()
    hymns, cur = [], None
    mode = "notes"
    verse_buf = None
    i = BOUNDS[0][0]
    while i < len(L):
        l = L[i]
        s = l.strip()
        if RUNHDR.search(s) or re.fullmatch(r"\d{1,4}", s):
            i += 1
            continue
        book = book_of(i)
        mh = HEADLINE.match(l)
        if mh and len(mh.group(2)) < 110:
            j, look, anuk = i + 1, 0, None
            while j < len(L) and look < 2:
                if L[j].strip():
                    look += 1
                    if ANUKR_START.match(L[j]):
                        anuk = j
                        break
                j += 1
            if anuk is not None:
                n = ocr_int(mh.group(1))
                prev = cur["hymn"] if cur and cur["book"] == book else 0
                hint = ANUKR_HINT.search(L[anuk] + " " + L[anuk + 1])
                cap = EXPECTED.get(book, 999)
                if n is not None and prev < n <= min(prev + 3, cap) and (hint or n == prev + 1):
                    pass
                elif hint and len(mh.group(2)) < 80 and prev + 1 <= cap:
                    n = prev + 1
                else:
                    anuk = None
            if anuk is not None:
                if cur:
                    if mode == "verse" and verse_buf:
                        cur["verses"][str(len(cur["verses"]))] = " ".join(verse_buf)
                    hymns.append(cur)
                cur = {"book": book, "hymn": n, "title": mh.group(2).strip(), "anukr": L[anuk].strip(),
                       "notes": [], "verses": {}}
                k = anuk + 1
                while k < len(L) and L[k].strip() and not re.match(r"^\s*[A-Z][a-z]", L[k]) and k < anuk + 3:
                    cur["anukr"] += " " + L[k].strip(); k += 1
                i = k
                mode = "notes"; verse_buf = None
                continue
        if cur is not None:
            mv = VERSELINE.match(l)
            v = ocr_int(mv.group(1)) if mv else None
            nxt = len(cur["verses"]) + 1
            prev_blank = (i == 0 or not L[i - 1].strip() or re.search(r"[.)\]J;]\s*$", L[i - 1].strip()) is not None)
            if v == nxt and prev_blank and not re.match(
                    r"(Ppp\.|Prat\.|Kau[cgsçq9]|Vait\.|RV\.|MS\.|TS\.|VS\.|See |Cf\.|Found |Used |Translated|Discussed|The comm|The verse|The hymn|This verse|The Anukr|Our text|The mss|The pada)", mv.group(2)):
                if mode == "verse" and verse_buf:
                    cur["verses"][str(len(cur["verses"]))] = " ".join(verse_buf)
                verse_buf = [mv.group(2).strip()]
                cur["verses"][str(v)] = ""
                mode = "verse"
            elif mode == "verse":
                if s:
                    verse_buf.append(s)
                else:
                    cur["verses"][str(len(cur["verses"]))] = " ".join(verse_buf)
                    mode = "after"; verse_buf = None
            elif mode == "notes" and not cur["verses"]:
                if s:
                    cur["notes"].append(s)
        i += 1
    if cur:
        hymns.append(cur)
    for h in hymns:
        h["notes"] = re.sub(r"(\w)- (\w)", r"\1\2", " ".join(h["notes"]))
        for k, v in list(h["verses"].items()):
            h["verses"][k] = re.sub(r"(\w)- (\w)", r"\1\2", v)
    write_jsonl(os.path.join(DATA, "work/av_whitney.jsonl"), hymns)
    c = Counter(h["book"] for h in hymns)
    print("hymns:", len(hymns), dict(sorted(c.items())))
    print("verses:", sum(len(h["verses"]) for h in hymns))
    return hymns


if __name__ == "__main__":
    main()
