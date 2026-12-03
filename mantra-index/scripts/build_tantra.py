"""Āgamas / Tantras / mantra compendia (books 52–75) -> data/work/tantra_full.jsonl

Same line-by-line scan as the Purāṇas (build_purana.build_one: hymns, name-litanies, kavacas, mantra-rule chapters,
explicit mantras + phalaśruti), plus:
  * Vaikhānasa Mantrapraśna: every numbered prose mantra is a record (worship mantras);
  * hand annotations in notes/tantra_annotations.tsv (famous mantras / sections: Brahma-mantra and Ādyā-kālī mantra of
    the Mahānirvāṇa, puraścaraṇa chapter of the Kulārṇava, the 112 dhāraṇās of the Vijñāna-bhairava …);
  * standard bīja code-word hints for mantroddhāra passages (bija.py)."""
import csv
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import DATA, REPO, iast_to_deva, strip_accents, write_jsonl  # noqa: E402
from vocab import classify  # noqa: E402
import codes  # noqa: E402
import build_purana as bp  # noqa: E402
import tantra_texts  # noqa: E402


def vaikhanasa_rows(key, bno, bname, verses):
    rows = []
    for v in verses:
        plain = strip_accents(v["text"])
        cl = classify(plain, "ia")
        u = {"source": f"{bname} {v['ref']}", "source_books": [bno], "how": cl["how"] or [codes.H["japa"], codes.H["puja"]],
             "when": cl["when"] or [codes.W["temple"]], "purpose": cl["purpose"] or [codes.P["worship"]],
             "en": "Mantra of the Vaikhānasa liturgy (Mantrapraśna 5–8), recited in the worship of Viṣṇu and the rites of the "
                   "Vaikhānasa tradition.", "sa": "", "cites": [], "tier": "C", "scope": "passage",
             "gkey": f"TAN:{key}:{v['ch']}"}
        r = bp.mkrow(key, {**v, "text": plain}, bno, bname, "GRETIL (CC BY-NC-SA)", f"Vaikhānasa mantra ({key} {v['ref']})",
                     "Viṣṇu", "mantra", [u])
        r["iast"] = v["text"]
        rows.append(r)
    return rows


import phala  # noqa: E402
import bija  # noqa: E402

MFEAT = [r"mantr", r"\bjap|japet|japed|japtvā", r"\bhom|juhuy|hutvā|āhut", r"nyas|nyāsa", r"dhyāy|dhyān", r"ṛṣi", r"chand",
         r"devatā", r"bīj", r"kīlak", r"puraścaraṇ|daśāṃś", r"lakṣ|ayut|sahasr|aṣṭottar", r"vaśy|vaśīkar|ākarṣ|stambh|uccāṭ|vidveṣ|māraṇ|śāntik|pauṣṭik",
         r"siddhi|siddhy|sidhyati", r"yantr|cakr|maṇḍal", r"tarpay|tarpaṇ|abhiṣek|mārjan", r"dīkṣ", r"\bvarṇ|akṣar|arṇ"]
SATKARMA = [(r"śānti|śāntik", "śānti (pacification)"), (r"vaśy|vaśīkar", "vaśya (subjugation)"), (r"ākarṣ", "ākarṣaṇa (attraction)"),
            (r"stambh", "stambhana (paralysis)"), (r"vidveṣ", "vidveṣaṇa (dissension)"), (r"uccāṭ", "uccāṭana (expulsion)"),
            (r"māraṇ|mārayet", "māraṇa (killing)"), (r"puṣṭi|pauṣṭik", "puṣṭi (prosperity)")]


COMPENDIA = {"PrapS", "MMD", "SarT", "MKaum", "PurasA", "MMarn", "RudY", "TantraR", "TSara"}  # texts made almost entirely of mantra rules


def mscore(t):
    t = t.replace("-", "")
    sc = sum(1 for rx in MFEAT if re.search(rx, t)) + min(2, len(bija.hints(t)))
    if bp.is_mantra(t):
        sc += 3
    return sc


def mantra_rule_rows(key, bno, bname, src, verses, taken):
    """Verses carrying mantra-rule content (not already in a hymn/annotated block), grouped into passages."""
    rows, st = [], Counter()
    thr = 2 if key in COMPENDIA else 3
    sc = [mscore(v["text"]) for v in verses]
    sel = [i for i, v in enumerate(verses) if v["ref"] not in taken and sc[i] >= thr]
    if key in COMPENDIA:
        # a compendium's mantra rite runs on through its dhyāna / worship verses: extend each passage over neighbouring
        # verses of the same chapter that carry at least one mantra feature
        seeds, ext = set(sel), set(sel)
        changed = True
        while changed:
            changed = False
            for i in sorted(ext):
                for j in (i - 2, i - 1, i + 1, i + 2):
                    if 0 <= j < len(verses) and j not in ext and verses[j]["ref"] not in taken and sc[j] >= 1 \
                            and verses[j]["ch"] == verses[i]["ch"]:
                        ext.add(j)
                        changed = True
        sel = sorted(ext)
    groups, cur = [], []
    for i in sel:
        if cur and (i - cur[-1] > 2 or verses[i]["ch"] != verses[cur[-1]]["ch"]):
            groups.append(cur)
            cur = []
        cur.append(i)
    if cur:
        groups.append(cur)
    for g in groups:
        seg = verses[g[0]: g[-1] + 1]
        text = " ".join(v["text"] for v in seg)
        deity = bp.deity_of(text)
        pr = phala.read(text)
        sk = [name for rx, name in SATKARMA if re.search(rx, text)]
        hb = bija.hints(text)
        u = bp.use_from([v["text"] for v in seg if phala.is_phala(v["text"])], "mantravidhi", deity, "",
                        f"{bname} {seg[0]['ref']}–{seg[-1]['ref']}", bno, gkey=f"TAN:{key}:{seg[0]['ref']}", ctx=text[:5000])
        extra = []
        if sk:
            extra.append("Rite-types (ṣaṭkarma) named: " + "; ".join(sk) + ".")
        if hb and "Bīja code-words" not in u["en"]:
            extra.append("Bīja code-words named: " + "; ".join(hb[:8]) + ".")
        if extra:
            u["en"] += " " + " ".join(extra)
        if sk:
            for rx, lab in ((r"māraṇ|uccāṭ|vidveṣ|stambh", codes.P["abhicara"]), (r"vaśy|ākarṣ", codes.P["love"]),
                            (r"śānti", codes.P["peace"]), (r"puṣṭi|pauṣṭik", codes.P["wealth"])):
                if re.search(rx, text) and lab not in u["purpose"]:
                    u["purpose"].append(lab)
        name = f"Mantra rules{' for ' + deity if deity else ''} ({key} {seg[0]['ref']}–{seg[-1]['ref'].split('.')[-1]})"
        title = seg[0].get("title") or ""
        if title:
            name = f"{title[:60]} — " + name
        for v in seg:
            rows.append(bp.mkrow(key, v, bno, bname, src, name, deity, "mantravidhi", [dict(u)]))
        st["mantra-rules"] += 1
    return rows, st


def main():
    p = os.path.join(REPO, "notes/tantra_annotations.tsv")
    bp.ANN = list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE)) if os.path.exists(p) else []
    bp.GROUP["name"] = "Āgama / Tantra"
    allrows, tot = [], Counter()
    for key, bno, bname, verses in tantra_texts.load_all():
        src = "GRETIL (CC BY-NC-SA)" if key in ("VBT", "VaikhMP") else (
            "archive.org scan (OCR of the Chowkhamba 1938 edition, prose and verse; may contain OCR errors)" if key == "TSara" else (
            "Muktabodha e-text via Sanskrit Wikisource (CC BY-NC)" if key == "MNT" else (
                "archive.org scan (OCR of printed edition; root verses only; may contain OCR errors)" if key in ("SarT", "MMD", "RudY", "AjitaA", "KaranaA", "PrapS", "RauA")
                else "Sanskrit Wikisource (CC BY-SA)")))
        if key == "VaikhMP":
            rows = vaikhanasa_rows(key, bno, bname, verses)
            st = Counter({"mantra": len(rows)})
        else:
            rows, st = bp.build_one(key, verses, bno, bname, src)
            taken = {r["loc"] for r in rows}
            mr, st2 = mantra_rule_rows(key, bno, bname, src, verses, taken)
            rows += mr
            st.update(st2)
        print(f"{key:8s} verses {len(verses):6d} -> records {len(rows):5d} {dict(st)}", flush=True)
        allrows += rows
        tot.update(st)
    # English (compiler) for selected records
    p = os.path.join(REPO, "notes/tantra_english.tsv")
    if os.path.exists(p):
        byid = {r["id"]: r for r in allrows}
        for a in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
            if a["id"] in byid:
                byid[a["id"]]["english"], byid[a["id"]]["english_src"] = a["english"], a.get("src") or "compiler's translation"
    import align_en
    print("Avalon English attached:", align_en.attach(
        allrows, "MNT", os.path.join(DATA, "work/mnt_avalon.json"),
        "Arthur Avalon, Tantra of the Great Liberation (1913), public domain — OCR text; verse boundaries approximate"))
    for r in allrows:
        r.pop("_annlen", None)
    write_jsonl(os.path.join(DATA, "work/tantra_full.jsonl"), allrows)
    print("total records", len(allrows), dict(tot))


if __name__ == "__main__":
    main()
