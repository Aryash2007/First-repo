"""Rigveda: merge VedaWeb verses + Sanskrit Wikisource (seer, per-verse deity & metre, Sāyaṇa's viniyoga)
+ Ṛgvidhāna hand annotations  ->  data/work/rv_full.jsonl"""
import csv
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, DATA, REPO, read_jsonl, write_jsonl  # noqa: E402
import ws_parse as W  # noqa: E402
from ritual_terms import gist, cite_books  # noqa: E402
from vocab import classify  # noqa: E402
import codes  # noqa: E402

WSDIR = os.path.join(CORPUS, "wikisource_sa", "rv")


def dflat(s):
    """Devanagari key: drop accents, spaces, punctuation, avagraha, nukta variants."""
    s = unicodedata.normalize("NFC", s)
    s = re.sub(r"[॒॑॓॔᳐-᳿꣠-ꣿ]", "", s)  # vedic accents
    s = s.replace("ॐ", "")
    return re.sub(r"[^ऀ-ॣ०-ॿ]|[।॥ऽ।॥]", "", s)


def quoted(s):
    return [q.strip() for q in re.findall(r"[\'‘’\"“”]([^\'‘’\"“”]{3,60})[\'‘’\"“”]", s)]


def ws_hymn(m, h):
    p = os.path.join(WSDIR, f"rv{m:02d}_{h:03d}.txt")
    if not os.path.exists(p):
        return None
    t = open(p, encoding="utf-8").read()
    hd = W.header(t)
    verses = W.poem_verses(t)
    deity_spec, metre_spec = W.notes_split(hd.get("notes", ""))
    return {"rishi": hd.get("author", "").strip().rstrip("।").strip(), "verses": verses,
            "deity": W.parse_spec(deity_spec, max(verses) if verses else 0),
            "metre": W.parse_spec(metre_spec, max(verses) if verses else 0),
            "vini": W.viniyoga(W.bhashya(t))}


def sayana_uses(hy, hymn_id, nverses):
    """Return {verse_no or 0(hymn): [use dicts]}"""
    out = {}
    vkeys = {n: dflat(v) for n, v in hy["verses"].items()}
    first_keys = {k: v[:12] for k, v in vkeys.items() if v}
    for vi in hy["vini"]:
        s = vi["text"]
        # keep clause about this hymn when sentence compares with another hymn ('यथा ... तथा ...')
        parts = re.split(r"\sतथा\s", s)
        target = None
        for part in parts:
            for q in quoted(part):
                qk = dflat(q)
                if len(qk) < 4:
                    continue
                for n, fk in first_keys.items():
                    if vkeys[n].startswith(qk) or (len(qk) >= 6 and fk.startswith(qk[:len(fk)])):
                        target = (n, part)
                        break
                if target:
                    break
            if target:
                break
        clause = target[1] if target else s
        scope_n = target[0] if target else 0
        if target and re.search(r"सूक्त|इत्यादि|तृच", clause):
            scope_n = 0
        cl = classify(clause, "sa")
        g = gist(clause)
        books = cite_books(vi["cites"])
        if not (cl["how"] or cl["when"] or g):
            continue
        ritual_books = [x for x in books if x[1]]
        if books and not ritual_books and not cl["when"]:
            continue   # grammatical / Mīmāṃsā discussion, not a use
        use = {"source": "Sāyaṇa, Ṛgveda-bhāṣya (14th c.)" + (" citing " + ", ".join(sorted({b[0] for b in books})) if books else ""),
               "source_books": sorted({b[1] for b in books if b[1]}),
               "how": cl["how"], "when": cl["when"], "purpose": cl["purpose"] or [codes.P["rite"]] if cl["when"] else cl["purpose"],
               "en": ("Used " + g) if g else "",
               "sa": clause[:600], "cites": [b[2] for b in books] or vi["cites"],
               "tier": "C", "scope": "verse" if scope_n else "hymn"}
        out.setdefault(scope_n, []).append(use)
    return out


def parse_rv_ref(ref):
    """'1.23.16-24' -> [(m,h,v)...]; '1.1' -> hymn; '9' -> mandala; returns ('verses'|'hymn'|'mandala', data)"""
    ref = ref.strip()
    if ref.startswith("kh:") or not ref:
        return None
    parts = ref.split(".")
    if len(parts) == 1:
        return ("mandala", int(parts[0]))
    if len(parts) == 2:
        return ("hymn", (int(parts[0]), int(parts[1])))
    m, h, v = parts
    if "-" in v:
        a, b = v.split("-")
        return ("verses", [(int(m), int(h), k) for k in range(int(a), int(b) + 1)])
    return ("verses", [(int(m), int(h), int(v))])


def rgvidhana_uses():
    rows = list(csv.DictReader(open(os.path.join(REPO, "notes/rgvidhana_annotations.tsv"), encoding="utf-8"), delimiter="\t"))
    per_verse, per_hymn, per_mandala, khila = {}, {}, {}, []
    for r in rows:
        use = {"source": f"Ṛgvidhāna {r['rgv']}", "source_books": [67],
               "how": codes.expand(r["how"], codes.H), "when": codes.expand(r["when"], codes.W),
               "purpose": codes.expand(r["purpose"], codes.P), "en": r["gist"], "sa": r["skt"],
               "cites": [f"Ṛgvidhāna {r['rgv']}"], "tier": r["tier"]}
        for ref in [x for x in r["rv"].split(",") if x.strip()]:
            if ref.startswith("kh:"):
                khila.append((ref[3:].strip(), dict(use, scope="hymn")))
                continue
            pr = parse_rv_ref(ref)
            if not pr:
                continue
            kind, data = pr
            if kind == "verses":
                sc = "verse" if len(data) == 1 else "verses"
                for mhv in data:
                    per_verse.setdefault(mhv, []).append(dict(use, scope=sc))
            elif kind == "hymn":
                per_hymn.setdefault(data, []).append(dict(use, scope="hymn"))
            else:
                per_mandala.setdefault(data, []).append(dict(use, scope="maṇḍala"))
    return per_verse, per_hymn, per_mandala, khila


def main():
    base = read_jsonl(os.path.join(DATA, "work/rv.jsonl"))
    pv, ph, pm, khila = rgvidhana_uses()
    hymn_cache = {}
    n_ws = 0
    out = []
    for r in base:
        m, h, v = map(int, r["loc"].split("."))
        if (m, h) not in hymn_cache:
            hy = ws_hymn(m, h)
            su = sayana_uses(hy, f"{m}.{h}", 0) if hy else {}
            hymn_cache[(m, h)] = (hy, su)
        hy, su = hymn_cache[(m, h)]
        uses = []
        r["hymn_group"] = r.pop("rishi", "")
        if hy:
            n_ws += 1
            r["rishi_sa"] = hy["rishi"]
            r["deity_sa"] = re.sub(r"\s*\($", "", hy["deity"].get(v, "")).strip().rstrip("(").strip()
            if r["deity_sa"].count("(") > r["deity_sa"].count(")"):
                r["deity_sa"] += ")"
            r["metre_sa"] = hy["metre"].get(v, "")
            uses += su.get(v, []) + su.get(0, [])
        uses += pv.get((m, h, v), []) + ph.get((m, h), []) + pm.get(m, [])
        r["uses"] = uses
        out.append(r)
    write_jsonl(os.path.join(DATA, "work/rv_full.jsonl"), out)
    json.dump(khila, open(os.path.join(DATA, "work/rv_khila_uses.json"), "w", encoding="utf-8"), ensure_ascii=False)
    withuse = sum(1 for r in out if r["uses"])
    print("verses", len(out), "with wikisource", n_ws, "with >=1 use", withuse, "khila uses", len(khila))


if __name__ == "__main__":
    main()
