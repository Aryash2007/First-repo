"""Vedic mantras quoted by their opening words ('<pratīka> iti') in the Purāṇas and the Mahābhārata
-> data/work/purana_xuses.json {vedic mantra id: [use, ...]}

The Purāṇas prescribe Vedic mantras for rites (e.g. Matsya 93: 'ā kṛṣṇeneti sūryāya … āpyāyasveti somāya' for the
nine planets).  Each verse of every parsed Purāṇa is run through the same pratīka matcher used for the sūtras."""
import json
import os
import re
import sys
from collections import defaultdict, Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import DATA  # noqa: E402
import pratika  # noqa: E402
import purana_parse as pp  # noqa: E402
import phala  # noqa: E402
from vocab import classify  # noqa: E402
import codes  # noqa: E402

HOWP = {codes.H["homa"]: "offer an oblation with it", codes.H["japa"]: "mutter it", codes.H["bath"]: "bathe / anoint with it",
        codes.H["sprinkle"]: "sprinkle with it", codes.H["puja"]: "worship with it", codes.H["touch"]: "touch with it",
        codes.H["address"]: "consecrate / address with it", codes.H["nyasa"]: "place it on the body (nyāsa)",
        codes.H["stotra"]: "recite it in praise"}


def main():
    ix = pratika.build_index()
    out = defaultdict(list)
    stats = Counter()
    import purana_ws
    sources = [(key, bno, bname, None) for key, (bno, bname, files) in pp.GRETIL_PURANAS.items()]
    sources += [(key, bno, bname, vs) for key, bno, bname, vs in purana_ws.load_all()]
    for key, bno, bname, vs in sources:
        if vs is None:
            vs = pp.load(key)
        for i, v in enumerate(vs):
            t = v["text"].replace("-", "")
            if " iti" not in t and "iti " not in t and "eti" not in t and "ity" not in t:
                continue
            cits = pratika.find_citations(t, ix, prefer=("RV", "VS", "AV", "TS", "SV", "RVKh"))
            if not cits:
                continue
            ctx = " ".join(x["text"] for x in vs[max(0, i - 3): i + 4])
            cl = classify(ctx, "ia")
            pr = phala.read(ctx)
            how = cl["how"] or ([codes.H["homa"]] if re.search(r"juhuy|hom|hotavy|āhuti", ctx) else [codes.H["japa"]])
            when = list(dict.fromkeys(cl["when"] + pr["when"])) or [codes.W["kamya"]]
            purpose = list(dict.fromkeys(cl["purpose"] + pr["purpose"])) or [codes.P["rite"]]
            phr = "; ".join(HOWP[h] for h in how if h in HOWP)
            title = (v.get("title") or "").strip()
            en = f"Prescribed in the {bname} {v['ref']}" + (f" ({title[:120]})" if title else "") + (f": {phr}" if phr else "") + "."
            if pr["en"]:
                en += " Fruit stated nearby: " + "; ".join(pr["en"]) + "."
            for cand, hits in cits:
                for corpus, mid in hits:
                    out[mid].append({"source": f"{bname} {v['ref']}", "source_books": [bno], "how": how, "when": when,
                                     "purpose": purpose, "en": en, "sa": t[:300], "cites": [f"{key} {v['ref']}"],
                                     "tier": "B" if pr["en"] else "C", "scope": "verse", "matched": cand})
                    stats[key] += 1
        print(key, stats[key], flush=True)
    # hand table: Vedic mantras whose Purāṇic use is stated with a short pratīka (below the matcher's safe length)
    import csv
    from mlib import REPO
    for t in csv.DictReader(open(os.path.join(REPO, "notes/purana_vedic_uses.tsv"), encoding="utf-8"), delimiter="\t",
                            quoting=csv.QUOTE_NONE):
        for mid in t["ids"].split(","):
            mid = mid.strip()
            ref = t["source"].split()[-1]
            prev = [u for u in out[mid] if u["cites"] == [f"MatsP {ref}"]]
            for u in prev:
                out[mid].remove(u)
            bmap = {"Matsya": 49, "Śiva": 37, "Agni": 41, "Garuḍa": 50, "Viṣṇu": 36, "Bhāgavata": 38, "Liṅga": 44, "Nārada": 39,
                    "Brahmāṇḍa": 51, "Kūrma": 48, "Skanda": 46, "Padma": 35, "Brahmavaivarta": 43, "Mārkaṇḍeya": 40}
            sb = [b for k, b in bmap.items() if t["source"].startswith(k)][:1] or [49]
            out[mid].append({"source": t["source"], "source_books": sb, "how": codes.expand(t["how"], codes.H),
                             "when": codes.expand(t["when"], codes.W), "purpose": codes.expand(t["purpose"], codes.P),
                             "en": f"For {t['for']}: " + t["use_en"], "sa": t["pratika"], "cites": [t["source"]],
                             "tier": t["tier"], "scope": "verse", "matched": "table"})
    json.dump(out, open(os.path.join(DATA, "work/purana_xuses.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("vedic mantras with Purāṇic uses:", len(out), "uses:", sum(len(x) for x in out.values()))


if __name__ == "__main__":
    main()
