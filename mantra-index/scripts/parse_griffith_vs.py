"""Griffith, The Texts of the White Yajurveda (1899, public domain), archive.org OCR.
-> data/work/vs_griffith.json : {book: {"intro": str, "verses": {n: text}, "notes": {n: text}}}
Verse translation paragraphs and note paragraphs both start with the verse number; notes begin with a
lemma followed by a colon (e.g. '2 Strainer of Vasu: cleanser ...'), translations do not."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, DATA  # noqa: E402

F = os.path.join(CORPUS, "ia/textswhiteyajur01grifgoog/textswhiteyajur01grifgoog_djvu.txt")
ORD = ["FIRST", "SECOND", "THIRD", "FOURTH", "FIFTH", "SIXTH", "SEVENTH", "EIGHTH", "NINTH", "TENTH",
       "ELEVENTH", "TWELFTH", "THIRTEENTH", "FOURTEENTH", "FIFTEENTH", "SIXTEENTH", "SEVENTEENTH", "EIGHTEENTH",
       "NINETEENTH", "TWENTIETH", "TWENTY-FIRST", "TWENTY-SECOND", "TWENTY-THIRD", "TWENTY-FOURTH", "TWENTY-FIFTH",
       "TWENTY-SIXTH", "TWENTY-SEVENTH", "TWENTY-EIGHTH", "TWENTY-NINTH", "THIRTIETH", "THIRTY-FIRST",
       "THIRTY-SECOND", "THIRTY-THIRD", "THIRTY-FOURTH", "THIRTY-FIFTH", "THIRTY-SIXTH", "THIRTY-SEVENTH",
       "THIRTY-EIGHTH", "THIRTY-NINTH", "FORTIETH"]
HDR = re.compile(r"WHITE\s+[TY]AJ[UV]R|^\s*\d{1,3}\s*$|Digitized by|^\s*[ivxlc]+\s*$", re.I)


def num(tok):
    t = tok.replace("I", "1").replace("l", "1").replace("i", "1").replace("O", "0").replace("o", "0").replace("S", "5").replace("a", "3")
    return int(t) if t.isdigit() else None


def main():
    lines = open(F, encoding="utf-8", errors="replace").read().split("\n")
    books = {}
    book = 0
    paras, cur = [], []
    for l in lines:
        s = l.strip().strip("|").strip()
        s = re.sub(r"^[\^'‘*•»«]+\s*", "", s)
        m = re.match(r"B[O0Q]{2}K\s+T[HB][EB]\s+([A-Za-z\- ,]+?)[\.,]?$", s)
        if m:
            import difflib
            key = re.sub(r"[^A-Z]", "", m.group(1).upper())
            cands = {re.sub(r"[^A-Z]", "", o): i + 1 for i, o in enumerate(ORD)}
            best = difflib.get_close_matches(key, list(cands), n=1, cutoff=0.6)
            nb = cands[best[0]] if best else None
            if nb and book < nb <= book + 3:
                if cur:
                    paras.append((book, " ".join(cur))); cur = []
                book = nb
                continue
        if HDR.search(s):
            continue
        if not s:
            if cur:
                paras.append((book, " ".join(cur))); cur = []
            continue
        # a new numbered item starts a new paragraph even without blank line
        if re.match(r"^\S{1,3}\s+[A-Z‘'\"(]", s) and num(s.split()[0]) and cur:
            paras.append((book, " ".join(cur))); cur = []
        cur.append(s)
    if cur:
        paras.append((book, " ".join(cur)))
    for b, p in paras:
        if b == 0:
            continue
        B = books.setdefault(b, {"intro": "", "verses": {}, "notes": {}, "_nv": 1, "_nn": 1})
        m = re.match(r"^(\S{1,3})\s+(.*)$", p)
        n = num(m.group(1)) if m else None
        body = m.group(2) if m else p
        is_note = bool(re.match(r"^[^.:;]{1,70}\s?[:;]", body)) or body.startswith(("Spoken", "The ", "He ", "Cf", "See "))
        if n is None and not B["verses"] and not B["notes"] and B["intro"] == "" and not is_note and len(body) > 30:
            B["verses"][1] = p; B["_nv"] = 2; B["_last"] = ("v", 1)
        elif n is not None and is_note and B["_nn"] <= n <= B["_nn"] + 12:
            B["notes"][n] = body; B["_nn"] = n + 1; B["_last"] = ("n", n)
        elif n is not None and not is_note and B["_nv"] <= n <= B["_nv"] + 12:
            B["verses"][n] = body; B["_nv"] = n + 1; B["_last"] = ("v", n)
        elif n is None and not B["verses"] and not B["notes"]:
            B["intro"] += " " + p
        elif n is None and "_last" in B:
            kind, k = B["_last"]
            if p[:1].islower() or kind == "n":
                (B["notes"] if kind == "n" else B["verses"])[k] += " " + p
    for b in books.values():
        for k in ("_nv", "_nn", "_last"):
            b.pop(k, None)
    json.dump(books, open(os.path.join(DATA, "work/vs_griffith.json"), "w", encoding="utf-8"), ensure_ascii=False)
    for b in sorted(books):
        print(b, "verses", len(books[b]["verses"]), "notes", len(books[b]["notes"]), "intro", len(books[b]["intro"]))


if __name__ == "__main__":
    main()
