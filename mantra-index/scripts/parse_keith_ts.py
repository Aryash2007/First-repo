"""A. B. Keith, The Veda of the Black Yajus School entitled Taittiriya Sanhita (HOS 18–19, 1914; public domain),
archive.org OCR -> data/work/ts_keith.json {"k.p.a": English of the whole anuvāka}

Each anuvāka starts with a line 'iv. 2. 3. a …' (mantra sections, lettered) or 'ii. 1. 1. 1 …' (prose sections,
numbered). Footnote paragraphs (interleaved by the OCR of the two-column notes) are dropped heuristically."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, DATA  # noqa: E402

FILES = [os.path.join(CORPUS, "ia/keith/vedaofblackyajus01keit/vedaofblackyajus01keit_djvu.txt"),
         os.path.join(CORPUS, "ia/keith/vedaofblackyajus02keit/vedaofblackyajus02keit_djvu.txt")]
ROMAN = {"i": 1, "ii": 2, "iii": 3, "iv": 4, "v": 5, "vi": 6, "vii": 7}
HEAD = re.compile(r"^(vii|vi|iv|v|iii|ii|i)\.\s*([\dIl]{1,2})\.\s*([\dIl]{1,2})\.\s*(?:([a-z])\s+|([\dIl]{1,2})\s+)?(?=[A-Z(‘'\"])(.*)$")
NOTE_HINT = re.compile(r"\b(?:KS|MS|VS|TB|TA|ApS|BS|comm|cf|Cf|see|See|read|reads|Weber|Geldner|Oldenberg|Eggeling|Sayana|Bhatta|v\.\s*Schroeder)\b\.?")


def clean(s):
    s = re.sub(r"[®^*†‡§¶■•]", "", s)
    s = re.sub(r"(?<=[a-z,;:.!?])\d{1,2}\b", "", s)  # superscript note numbers glued to words
    return re.sub(r"\s+", " ", s).strip()


def is_note_para(p):
    if re.match(r"^\s*[*†‡§^]", p):
        return True
    return len(NOTE_HINT.findall(p)) >= 2


def main():
    out = {}
    for f in FILES:
        if not os.path.exists(f):
            continue
        text = open(f, encoding="utf-8", errors="replace").read()
        # start after the introduction: first anuvāka header 'i. 1. 1'
        m = re.search(r"\n\s*i\.\s*1\.\s*1\s+Mantra|\n\s*i\.\s*1\.\s*1\.\s*a\s", text)
        if m and f == FILES[0]:
            text = text[m.start():]
        paras = re.split(r"\n\s*\n", text)
        cur = None
        for p in paras:
            if is_note_para(p):
                continue
            for line in p.split("\n"):
                s = line.strip()
                if not s or re.match(r"^\d{1,4}\s+[A-Z]|\]\s*[A-Z][a-z]|^[ivx]+\.\s*\d+\.\s*\d+\s*[—–-]", s):
                    continue  # running heads
                h = HEAD.match(s)
                if h:
                    dg = lambda x: int(x.replace("I", "1").replace("l", "1"))
                    k = f"{ROMAN[h.group(1)]}.{dg(h.group(2))}.{dg(h.group(3))}"
                    cur = k
                    lab = h.group(4) or h.group(5) or ""
                    out.setdefault(k, [])
                    out[k].append((f"({lab}) " if lab else "") + clean(h.group(6)))
                    continue
                if cur and len(s) >= 25 and not NOTE_HINT.search(s):
                    out[cur].append(clean(s))
    res = {k: re.sub(r"\s+", " ", " ".join(v)).replace("- ", "")[:2500] for k, v in out.items()}
    json.dump(res, open(os.path.join(DATA, "work/ts_keith.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("anuvākas with English:", len(res))


if __name__ == "__main__":
    main()
