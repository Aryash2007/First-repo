"""Sāmaveda (Kauthuma) from Sanskrit Wikisource -> data/work/sv_full.jsonl
English via the Ṛgveda parallel (Griffith) where the page gives one; uses from Ārṣeya-kalpa notes on the pages."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, DATA, read_jsonl, write_jsonl  # noqa: E402
from ritual_terms import gist  # noqa: E402
from vocab import classify  # noqa: E402
import codes  # noqa: E402

D = os.path.join(CORPUS, "wikisource_sa/svtree")
DIG = str.maketrans("०१२३४५६७८९", "0123456789")


def dkey(s):
    s = re.sub(r"[\u0951\u0952\u1CD0-\u1CFF\uA8E0-\uA8FF३२१]", "", s)
    return re.sub(r"[^\u0915-\u0939\u0905-\u0914\u093E-\u094C\u0902\u0903\u0960\u0961\u0933]", "", s)


RVIDX = {}


def main():
    rv = {r["loc"]: r for r in read_jsonl(os.path.join(DATA, "work/rv.jsonl"))}
    for r in rv.values():
        k = dkey(r["devanagari"])[:16]
        RVIDX.setdefault(k, r["loc"])
    idx = [l.rstrip("\n").split("\t") for l in open(os.path.join(D, "index.tsv"), encoding="utf-8") if "\t" in l]
    rows = {}
    for n, title in idx:
        t = open(os.path.join(D, n + ".txt"), encoding="utf-8").read()
        if "<poem>" not in t and "<table" not in t:
            continue
        part = "Uttarārcika" if "उत्तरार्चिक" in title else ("Āraṇyaka-ārcika" if "आरण्य" in title else
                                                          ("Mahānāmnī" if "महानाम्न" in title else "Pūrvārcika"))
        if "<table" in t:
            body = t[t.find("<table"):]
            body = re.sub(r"<(?:BR|br)\s*/?>", "\n", body)
            body = re.sub(r"</tr>", "\n", body)
            body = re.sub(r"<td>\s*[^<]*?(?=<|$)", "", body)  # drop pada-annotation cells
            body = re.sub(r"<(?!/?ref)[^>]+>", " ", body)
            body = body.replace("||", "॥").replace("|", "।")
        else:
            body = "\n".join(re.findall(r"<poem>(.*?)</poem>", t, re.S))
        body = re.sub(r"<span[^>]*>|</span>", "", body)
        body = body.replace("।।", "॥").replace("||", "॥").replace("। ।", "॥")
        pending_notes, buf = [], []
        for line in body.split("\n"):
            refs = re.findall(r"<ref>(.*?)</ref>", line)
            for rf in refs:
                txt = re.sub(r"\[https?://\S+\s*([^\]]*)\]", r"\1", rf)
                txt = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", txt)
                pending_notes.append(re.sub(r"\s+", " ", txt).strip())
            line = re.sub(r"<ref>.*?</ref>", "", line)
            s = line.strip()
            if not s or re.fullmatch(r"[०-९0-9]+", s):
                continue
            m = re.search(r"॥\s*([०-९0-9]+)\s*(?:॥)?(.*)$", s)
            if m:
                buf.append(s[:m.start()].strip())
                num = int(m.group(1).translate(DIG))
                tail = m.group(2)
                rvref = re.search(r"ऋ\.\s*(?:\[[^\]]*?\s|\[\[[^\]|]*\|)?([०-९0-9]+\.[०-९0-9]+\.[०-९0-9]+)", tail)
                rvloc = rvref.group(1).translate(DIG) if rvref else ""
                text = " ".join(x for x in buf if x) + " ॥"
                uses = []
                for note in pending_notes:
                    cl = classify(note, "sa")
                    g = gist(note)
                    uses.append({"source": "Ārṣeya-kalpa (Sāmaveda ritual manual), as noted on Sanskrit Wikisource",
                                 "source_books": [9], "how": cl["how"] or [codes.H["saman"]],
                                 "when": cl["when"] or [codes.W["soma"]], "purpose": cl["purpose"] or [codes.P["rite"]],
                                 "en": ("Sung " + g) if g else "Sung as a sāman in the Soma sacrifice (see note)",
                                 "sa": note[:400], "cites": [], "tier": "C", "scope": "verse"})
                if part == "Uttarārcika" and not uses:
                    uses.append({"source": "Sāmaveda arrangement (Uttarārcika: triplets sung as stotras of the Soma sacrifice)",
                                 "source_books": [3], "how": [codes.H["saman"]], "when": [codes.W["soma"]],
                                 "purpose": [codes.P["rite"]], "en": "Sung by the Udgātṛ priests as part of a stotra (chant) in the Soma sacrifice",
                                 "sa": "", "cites": [], "tier": "C", "scope": "verse"})
                if part in ("Pūrvārcika", "Āraṇyaka-ārcika") and not uses:
                    uses.append({"source": "Sāmaveda arrangement (Pūrvārcika: source verses (yoni) of the sāman melodies)",
                                 "source_books": [3], "how": [codes.H["saman"]], "when": [codes.W["soma"]] if part == "Pūrvārcika" else [codes.W["svadhyaya"]],
                                 "purpose": [codes.P["rite"]], "en": "Source verse (yoni) on which sāman melodies are learned and sung",
                                 "sa": "", "cites": [], "tier": "C", "scope": "verse"})
                if not rvloc:
                    k = dkey(text)[:16]
                    cand = RVIDX.get(k)
                    if cand:
                        rvloc = cand
                en, ensrc = "", ""
                if rvloc and rvloc in rv:
                    en, ensrc = rv[rvloc]["english"], f"Griffith, Ṛgveda {rvloc} (same verse)"
                rows[num] = {"id": f"SV {num}", "book_no": 3, "book": "Sāmaveda Saṃhitā (Kauthuma)", "group": "Veda",
                             "loc": str(num), "hymn": part, "devanagari": text, "iast": "", "key": "",
                             "english": en, "english_src": ensrc, "section_sa": part + (f" · ṚV {rvloc}" if rvloc else ""),
                             "rv_parallel": rvloc, "text_src": "Sanskrit Wikisource (Sāmaveda, Kauthuma)", "uses": uses}
                buf, pending_notes = [], []
            else:
                if not s.startswith("[") and not s.startswith("{{"):
                    buf.append(s)
    out = [rows[k] for k in sorted(rows)]
    write_jsonl(os.path.join(DATA, "work/sv_full.jsonl"), out)
    print("SV verses", len(out), "max", max(rows), "with RV parallel", sum(1 for r in out if r["rv_parallel"]),
          "with english", sum(1 for r in out if r["english"]), "with Arseya note",
          sum(1 for r in out if any('Ārṣeya' in u['source'] for u in r['uses'])))


if __name__ == "__main__":
    main()
