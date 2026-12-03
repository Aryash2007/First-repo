"""Bṛhaddevatā (book 69; Sanskrit Wikisource) -> data/work/bd_xuses.json
The Bṛhaddevatā names the deity of each Ṛgveda hymn / verse and tells the legends behind them, citing hymns by their
opening words. Each citation found by the pratīka matcher is attached to the Ṛgveda verse as a note (tier D: it is
a statement about the verse, not a ritual prescription), with the Bṛhaddevatā verse quoted."""
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, DATA  # noqa: E402
import pratika  # noqa: E402
from tantra_texts import _verses_numbered  # noqa: E402

D = os.path.join(CORPUS, "wikisource_sa/bd_probe")


def main():
    ix = pratika.build_index()
    out = defaultdict(list)
    n_verses = n_hits = 0
    for a in range(1, 9):
        p = os.path.join(D, f"bd{a}.txt")
        if not os.path.exists(p):
            continue
        t = open(p, encoding="utf-8").read()
        vs = _verses_numbered(t, a, f"Bṛhaddevatā {a}")
        n_verses += len(vs)
        for i, v in enumerate(vs):
            ctx = " ".join(x["text"] for x in vs[max(0, i - 1): i + 2])
            cits = pratika.find_citations(v["text"], ix, prefer=("RV", "RVKh"))
            for cand, hits in cits:
                for corpus, mid in hits:
                    if corpus not in ("RV", "RVKh"):
                        continue
                    out[mid].append({"source": f"Bṛhaddevatā {v['ref']}", "source_books": [69], "how": [], "when": [],
                                     "purpose": [], "en": "Bṛhaddevatā (Śaunaka) on this verse / hymn: deity attribution or "
                                     "the legend (itihāsa) behind it — see the quoted verse.",
                                     "sa": ctx[:300], "cites": [f"BD {v['ref']}"], "tier": "D", "scope": "verse", "matched": cand})
                    n_hits += 1
    json.dump(out, open(os.path.join(DATA, "work/bd_xuses.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("Bṛhaddevatā verses", n_verses, "citations", n_hits, "Ṛgveda verses annotated", len(out))


if __name__ == "__main__":
    main()
