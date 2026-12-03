"""Pratīka (citation) index over all Saṃhitā texts, and a matcher that finds mantras quoted in ritual
sūtras/brāhmaṇas ('<pratīka> iti …').  Works on letters-only strings so sandhi-joined texts can be matched."""
import json
import os
import re
import sys
import unicodedata
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import DATA, read_jsonl  # noqa: E402

MINLEN = 9
MAXLEN = 60


def flat(s):
    """letters only, no diacritics, lowercase (IAST/ISO input)."""
    s = s.replace("ʰ", "h").replace("r̥", "ṛ").replace("~", "m").replace("m̐", "m")
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z]", "", s)


def deva_to_iast(s):
    from indic_transliteration import sanscript
    s = re.sub(r"[॒॑᳐-᳿꣠-ꣿ]", "", s).replace("ꣳ", "ं").replace("ꣴ", "ं").replace("ँ", "ं")
    return sanscript.transliterate(s, sanscript.DEVANAGARI, sanscript.IAST)


_V = "aāiīuūṛeo"


def sandhi_join(s):
    """Apply common vowel sandhi across word boundaries of an unjoined IAST text."""
    toks = s.split()
    out = []
    for t in toks:
        if out and out[-1] and t and out[-1][-1] in "aā" and t[0] in "aāiīuūeo":
            p = out.pop()
            first = t[0]
            j = {"a": "ā", "ā": "ā", "i": "e", "ī": "e", "u": "o", "ū": "o", "e": "ai", "o": "au"}[first]
            out.append(p[:-1] + j + t[1:])
            continue
        if out and out[-1] and t and out[-1][-1] in "iī" and t[0] in "aāuūeo":
            p = out.pop(); out.append(p[:-1] + "y" + t); continue
        if out and out[-1] and t and out[-1][-1] in "uū" and t[0] in "aāiīeo":
            p = out.pop(); out.append(p[:-1] + "v" + t); continue
        out.append(t)
    return " ".join(out)


class Index:
    def __init__(self):
        self.pref = defaultdict(set)   # prefix -> {(corpus, id)}
        self.n = 0

    def add(self, corpus, mid, text):
        self._add(corpus, mid, text)
        j = sandhi_join(text)
        if j != text:
            self._add(corpus, mid, j)

    def _add(self, corpus, mid, text):
        f = flat(text)
        if len(f) < MINLEN:
            return
        self.n += 1
        for L in range(MINLEN, min(MAXLEN, len(f)) + 1):
            self.pref[f[:L]].add((corpus, mid))

    def save_stats(self):
        return {"entries": self.n, "prefixes": len(self.pref)}


def build_index():
    ix = Index()
    # Rigveda: whole verse and second half (sūtras sometimes quote an ardharca)
    for r in read_jsonl(os.path.join(DATA, "work/rv.jsonl")):
        ix.add("RV", r["id"], r["key"])
        halves = r["iast"].split("|")
        if len(halves) > 1:
            ix.add("RV", r["id"], halves[1])
    for r in read_jsonl(os.path.join(DATA, "work/av_full.jsonl")):
        ix.add("AV", r["id"], r["iast"])
    for corpus, fn in (("VS", "vs_full.jsonl"), ("TS", "ts_full.jsonl")):
        p = os.path.join(DATA, "work", fn)
        if not os.path.exists(p):
            continue
        for r in read_jsonl(p):
            ia = deva_to_iast(r["devanagari"])
            ix.add(corpus, r["id"], ia)
            for seg in re.split(r"[।|]", ia)[1:]:      # each yajus formula inside a kaṇḍikā
                if len(flat(seg)) >= MINLEN:
                    ix.add(corpus, r["id"], seg)
    for fn, corpus in (("sv_full.jsonl", "SV"), ("rvkh_full.jsonl", "RVKh"), ("tb_ta_mantras.jsonl", "TBTA"),
                       ("manb_full.jsonl", "MB")):
        p = os.path.join(DATA, "work", fn)
        if os.path.exists(p):
            for r in read_jsonl(p):
                ix.add(corpus, r["id"], r.get("iast") or deva_to_iast(r.get("devanagari", "")))
    return ix


ITI = re.compile(r"(iti|ity|eti|ety|oti|oty)")


def find_citations(text, ix, prefer=()):
    """Return list of (matched_prefix, [(corpus,id)...]) for pratīkas quoted before 'iti' in text."""
    f = flat(text)
    found = []
    for m in ITI.finditer(f):
        pos = m.start()
        window = f[max(0, pos - 90):pos]
        if m.group(1).startswith("e"):
            window += "a"          # a/ā + iti -> eti
        elif m.group(1).startswith("o"):
            window += "a"          # aḥ + iti -> o iti (approx.)
        best = None
        for trim in (0, 1, 2):          # final letter may be altered by sandhi before 'iti'
            w = window[:len(window) - trim] if trim else window
            for L in range(min(MAXLEN, len(w)), MINLEN - 1, -1):
                cand = w[-L:]
                hits = ix.pref.get(cand)
                if hits:
                    if not best or len(cand) > len(best[0]):
                        best = (cand, hits)
                    break
        if not best:
            continue
        cand, hits = best
        hits = sorted(hits)
        pref_hits = [h for h in hits if h[0] in prefer] if prefer else []
        chosen = pref_hits or hits
        # ambiguity control: short prefixes with many hits are skipped
        if len(chosen) > 3 and len(cand) < 18:
            continue
        found.append((cand, chosen[:3]))
    return found


if __name__ == "__main__":
    ix = build_index()
    print(ix.save_stats())
    tests = ["agna.āyūṃsi.pavasa.iti.tisṛbhiḥ.prajāpate.na.tvad.etāny.anya.iti.ca", "tvam.aryamā.bhavasi.yat.kanīnām.iti.vivāhe.caturthīm",
             "iṣe tvorje tveti śākhām ācchinatti", "āpo hi ṣṭhā mayobhuva iti tisṛbhir mārjayet"]
    for t in tests:
        print(t[:50], "->", find_citations(t, ix, prefer=("RV",)))
