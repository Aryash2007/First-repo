"""Find mantras quoted in ritual sūtras / brāhmaṇas and record their ritual use.
-> data/work/sutra_uses.json  {mantra_id: [use, ...]}"""
import csv
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import DATA, REPO  # noqa: E402
import pratika  # noqa: E402
import sutras  # noqa: E402
import codes  # noqa: E402
from vocab import classify  # noqa: E402

# key: (book number in sources.csv, preferred corpora)
TEXTS = {
    "AsvGS": (24, ("RV", "RVKh")), "AsvSS": (24, ("RV", "RVKh")), "SankhGS": (25, ("RV", "RVKh")),
    "SankhSS": (25, ("RV", "RVKh")), "KB": (6, ("RV",)), "SankhA": (6, ("RV",)), "ab": (5, ("RV",)), "aa": (5, ("RV",)),
    "KausS": (0, ("AV",)), "VaitS": (0, ("AV",)), "GB": (10, ("AV",)),
    "pargs": (27, ("VS",)), "katyss": (26, ("VS",)), "sbm": (7, ("VS",)),
    "apgs": (28, ("TS", "TBTA")), "ApGS": (28, ("TS", "TBTA")), "apss": (28, ("TS", "TBTA")), "baudhgs": (29, ("TS", "TBTA")),
    "baudhss": (29, ("TS", "TBTA")), "tb": (8, ("TS",)), "ta": (8, ("TS",)), "vaikhgs": (61, ("TS", "TBTA")),
    "SVB": (68, ("SV", "RV")),
    "gobhgs": (30, ("SV", "MB", "RV")), "khadgs": (31, ("SV", "MB", "RV")), "PB": (9, ("SV", "RV")),
}
TABLES = {"AsvGS": "sutra_rites_AsvGS.tsv", "SankhGS": "sutra_rites_SankhGS.tsv", "pargs": "sutra_rites_pargs.tsv",
          "gobhgs": "sutra_rites_gobhgs.tsv", "khadgs": "sutra_rites_khadgs.tsv"}

HOW_PHRASE = {
    codes.H["homa"]: "offers an oblation with it", codes.H["japa"]: "mutters it", codes.H["upa"]: "worships standing with it",
    codes.H["address"]: "addresses / consecrates an object with it", codes.H["touch"]: "touches with it",
    codes.H["bath"]: "bathes / anoints with it", codes.H["sprinkle"]: "sprinkles with it", codes.H["eat"]: "gives food or drink with it",
    codes.H["fuel"]: "puts on fuel / kindles fire with it", codes.H["amulet"]: "binds an amulet with it",
    codes.H["sastra"]: "recites it as a litany", codes.H["yajya"]: "recites it as offering verse",
    codes.H["anuvakya"]: "recites it as invitatory verse", codes.H["saman"]: "chants it",
}


def sec_key(s):
    return tuple(int(x) for x in s.split(".") if x.isdigit())


def load_table(key):
    fn = TABLES.get(key)
    if not fn:
        return []
    rows = list(csv.DictReader(open(os.path.join(REPO, "notes", fn), encoding="utf-8"), delimiter="\t"))
    for r in rows:
        r["_from"], r["_to"] = sec_key(r["from"]), sec_key(r["to"])
    return rows


def rite_from_table(table, section):
    s = sec_key(section)[:2]
    for r in table:
        if r["_from"] <= s <= r["_to"]:
            return r
    return None


import re as _re
FRUIT = _re.compile(r"avāpnoti|āpnoti|prīṇāti|amṛtatvam|svargaṃ lokam|labhate|vindate|mucyate|pramucyate|sidhyati|bhavati ya evaṃ veda")


def tier_for(key, iast):
    if key in ("SVB", "RgV") and FRUIT.search(iast):
        return "B"
    return "C"


def main():
    ix = pratika.build_index()
    print("index", ix.save_stats(), flush=True)
    out = defaultdict(list)
    stats = Counter()
    for key, (book_no, prefer) in TEXTS.items():
        rows = sutras.load(key)
        if not rows:
            print("skip (no text yet)", key); continue
        table = load_table(key)
        # auto rite per section for texts without a hand table
        sec_when = {}
        if not table:
            agg = defaultdict(Counter)
            for r in rows:
                for lab in classify(r["iast"], "ia", dims=("when",))["when"]:
                    agg[r["section"]][lab] += 1
            for sec, c in agg.items():
                sec_when[sec] = [lab for lab, n in c.most_common(2) if n >= 2]
        label = rows[0]["label"]
        for r in rows:
            cits = pratika.find_citations(r["iast"], ix, prefer=prefer)
            if not cits:
                continue
            cl = classify(r["iast"], "ia")
            tr = rite_from_table(table, r["section"]) if table else None
            if tr:
                when = codes.expand(tr["when"], codes.W)
                purpose = codes.expand(tr["purpose"], codes.P)
                rite_en = tr["rite_en"]
            else:
                when = sorted(set(sec_when.get(r["section"], []) + cl["when"]))
                purpose = cl["purpose"]
                rite_en = ""
            how = cl["how"]
            phr = "; ".join(HOW_PHRASE[h] for h in how if h in HOW_PHRASE)
            for cand, hits in cits:
                for corpus, mid in hits:
                    en = (rite_en + (" — " if rite_en and phr else "") + (phr[0].upper() + phr[1:] if phr and not rite_en else phr)).strip()
                    out[mid].append({
                        "source": f"{label} {r['ref']}", "source_books": [book_no] if book_no else [],
                        "how": how, "when": when, "purpose": purpose or ([codes.P["rite"]] if when else []),
                        "en": en or f"Quoted in {label} {r['ref']}", "sa": r["iast"][:400], "cites": [f"{label} {r['ref']}"],
                        "tier": tier_for(key, r["iast"]), "scope": "verse", "matched": cand})
                    stats[key] += 1
        print(key, "citations", stats[key], flush=True)
    json.dump(out, open(os.path.join(DATA, "work/sutra_uses.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("mantras with sutra uses:", len(out), "total uses:", sum(len(v) for v in out.values()))


if __name__ == "__main__":
    main()
