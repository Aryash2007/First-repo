"""F. Max Müller, The Upanishads (SBE 1, 1879; SBE 15, 1884; public domain), archive.org OCR
-> data/work/upanisad_muller.json {"ChU 1.1.1": English, …}

Within each Upaniṣad, ordinal headings ('FIRST PRAPÂTHAKA.', 'First Khanda.', 'SECOND VALLÎ.' …) set the section
levels and numbered paragraphs ('1.', '2.' …) the verse.  Footnotes (lines starting with a note number) are skipped
until the next page head; the verse then continues."""
import difflib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, DATA  # noqa: E402

V1 = os.path.join(CORPUS, "ia/muller/upanishads01mluoft/upanishads01mluoft_djvu.txt")
V2 = os.path.join(CORPUS, "ia/muller/upanishads02ml/upanishads02ml_djvu.txt")
ORD = ["FIRST", "SECOND", "THIRD", "FOURTH", "FIFTH", "SIXTH", "SEVENTH", "EIGHTH", "NINTH", "TENTH", "ELEVENTH",
       "TWELFTH", "THIRTEENTH", "FOURTEENTH", "FIFTEENTH", "SIXTEENTH", "SEVENTEENTH", "EIGHTEENTH", "NINETEENTH",
       "TWENTIETH", "TWENTY-FIRST", "TWENTY-SECOND", "TWENTY-THIRD", "TWENTY-FOURTH", "TWENTY-FIFTH", "TWENTY-SIXTH"]
UNITS = ["PRAPATHAKA", "KHANDA", "ADHYAYA", "BRAHMANA", "VALLI", "MUNDAKA", "ANUVAKA", "QUESTION", "ARANYAKA"]
# abbr: (volume, start marker regex, end marker regex, level unit names in order)
CONF = {
    "ChU": (V1, r"^FIRST\s+PRAPA", r"TALAVAKARA|KENA-UPANISHAD", ["PRAPATHAKA", "KHANDA"]),
    "KeU": (V1, r"^FIRST\s+KHA\S*\.?\s*$", r"AITAREYA", ["KHANDA"]),
    "KauU": (V1, r"KAUSH\S*TAKI.{0,30}UPANISHAD", r"VAGASANEYI|VAJASANEYI|ISA-UPANISHAD", ["ADHYAYA"]),
    "IsU": (V1, r"VAGASANEYI.{0,20}UPANISHAD|ISA-UPANISHAD", None, []),
    "KaU": (V2, r"^FIRST\s+ADHYAYA", r"MUNDAKA-UPANISHAD|MUWDAKA", ["ADHYAYA", "VALLI"]),
    "MuU": (V2, r"^FIRST\s+MU\S*AKA", r"TAITTIRIYAKA|TAITTIRIYA", ["MUNDAKA", "KHANDA"]),
    "TU": (V2, r"^FIRST\s+VALL", r"BRIHADARANYAKA|BRIHAD", ["VALLI", "ANUVAKA"]),
    "BAU": (V2, r"^FIRST\s+ADHYAYA", r"SVETASVATARA|SVETA", ["ADHYAYA", "BRAHMANA"]),
    "SvU": (V2, r"^FIRST\s+ADHYAYA", r"PRASNA-UPANISHAD|PRA.NA-UPANISHAD", ["ADHYAYA"]),
    "PrU": (V2, r"^FIRST\s+QUESTION", r"MAITRAYA", ["QUESTION"]),
}
ORDER = {V1: ["ChU", "KeU", "KauU", "IsU"], V2: ["KaU", "MuU", "TU", "BAU", "SvU", "PrU"]}


def unit_of(word):
    w = re.sub(r"[^A-Z]", "", word.upper())
    c = difflib.get_close_matches(w, UNITS, n=1, cutoff=0.5)
    return c[0] if c else None


def ord_of(word):
    c = difflib.get_close_matches(word.upper().strip(".,"), ORD, n=1, cutoff=0.75)
    return ORD.index(c[0]) + 1 if c else None


def parse_span(lines, levels):
    out, lv = {}, [0] * len(levels)
    if levels:
        lv[-1] = 0
    cur, notes, last = None, False, 0
    for raw in lines:
        s = raw.strip()
        if not s:
            continue
        m = re.match(r"^([A-Za-z\-]+)\s+([A-Za-z0-9\^/\\\-!*]+)\.?\s*1?$", s)
        if m and ord_of(m.group(1)) and unit_of(m.group(2)) in levels:
            i = levels.index(unit_of(m.group(2)))
            lv[i] = ord_of(m.group(1))
            for j in range(i + 1, len(lv)):
                lv[j] = 0
            last = 0
            if i + 1 == len(levels) or not levels:
                pass
            cur, notes = None, False
            continue
        if re.search(r"UPANISHAD\.?\s*$|PRAPA|KHA\S*DA,|ADHYAYA,|VALLI,|BRAHMANA,|^\[\d+\]|^[IVX]+\s+[A-Z]+,", s) and len(s) < 70:
            notes = False  # page head: a verse broken by footnotes continues
            continue
        mv = re.match(r"^([0-9il]{1,2})\.\s+(.*)$", s)
        nn = int(mv.group(1).replace("i", "1").replace("l", "1")) if mv else 0
        if mv and (not levels or all(lv)) and last < nn <= last + 3:
            n = nn
            last = n
            key = ".".join(str(x) for x in lv + [n]) if levels else str(n)
            cur, notes = key, False
            out.setdefault(key, []).append(mv.group(2))
            continue
        if re.match(r"^\d\s+[A-Z(‘'\"]", s) or re.match(r"^[*†]\s", s):
            notes = True
            continue
        if cur and not notes:
            out[cur].append(s)
    return {k: re.sub(r"\s+", " ", " ".join(v)).replace("- ", "") for k, v in out.items()}


RANGES = {  # line spans in the two OCR volumes (located by their headings; see git history for the search)
    "ChU": (V1, 5882, 12728, ["PRAPATHAKA", "KHANDA"]), "KeU": (V1, 12737, 13045, ["KHANDA"]),
    "KauU": (V1, 18560, 20330, ["ADHYAYA"]),
    "KaU": (V2, 2487, 3523, ["ADHYAYA", "VALLI"]), "MuU": (V2, 3528, 4146, ["MUNDAKA", "KHANDA"]),
    "TU": (V2, 4150, 5315, ["VALLI", "ANUVAKA"]), "BAU": (V2, 5315, 12786, ["ADHYAYA", "BRAHMANA"]),
    "SvU": (V2, 12794, 14580, ["ADHYAYA"]), "PrU": (V2, 14587, 15270, ["QUESTION"]),
}


def main():
    res = {}
    cache = {}
    for ab, (vol, a, b, levels) in RANGES.items():
        if not os.path.exists(vol):
            continue
        lines = cache.setdefault(vol, open(vol, encoding="utf-8", errors="replace").read().split("\n"))
        sec = parse_span(lines[a:b], levels)
        for k, v in sec.items():
            res[f"{ab} {k}"] = re.sub(r"(?<=[a-z,;.])\d{1,2}\b", "", v)[:2000]
        print(ab, "verses", len(sec))
    json.dump(res, open(os.path.join(DATA, "work/upanisad_muller.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("total", len(res))


if __name__ == "__main__":
    main()
