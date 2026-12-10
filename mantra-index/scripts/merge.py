"""Merge all mantra records + uses -> data/mantras.jsonl, data/mantras.csv, data/mantras.xlsx, web/data/*.json"""
import csv
import json
import os
import re
import sys
from collections import Counter, OrderedDict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import DATA, REPO, read_jsonl  # noqa: E402
import gloss  # noqa: E402
import align_en  # noqa: E402
from vocab import ALL_LABELS  # noqa: E402

PARTS = ["rv_full", "rvkh_full", "av_full", "vs_full", "ts_full", "sv_full", "upanisad_full", "epic_full", "purana_full",
         "tantra_full"]
TIER_ORDER = {"A": 0, "B": 1, "C": 2, "D": 3}
TIER_TEXT = {"A": "A — declared supreme / unfailing / equal to the Veda by the source",
             "B": "B — explicit fruit (phalaśruti) stated by the source",
             "C": "C — prescribed in a rite, no explicit claim of power",
             "D": "D — no claim and no recorded use in the books searched"}


def named_patterns():
    pats = []
    for r in csv.DictReader(open(os.path.join(REPO, "notes/named_mantras.tsv"), encoding="utf-8"), delimiter="\t"):
        p = r["pattern"].strip()
        pre, loc = p.split(" ", 1)
        if loc.endswith(".*"):
            base = loc[:-2]
            pats.append((lambda rid, pre=pre, base=base: rid.startswith(f"{pre} {base}.") or rid == f"{pre} {base}", r["name"], 1))
        elif "-" in loc.split(".")[-1]:
            head = ".".join(loc.split(".")[:-1])
            a, b = map(int, loc.split(".")[-1].split("-"))
            ids = {f"{pre} {head}.{k}" for k in range(a, b + 1)}
            pats.append((lambda rid, ids=ids: rid in ids, r["name"], 2))
        else:
            pats.append((lambda rid, full=f"{pre} {loc}": rid == full, r["name"], 3))
    return pats


MANTRA_RX = re.compile(r"((?:oṃ|om|hrīṃ|śrīṃ|klīṃ|aiṃ|krīṃ|hūṃ|glauṃ)\b.{0,400}?\b(?:namaḥ|nama|svāhā|phaṭ|hūṃ phaṭ|vauṣaṭ|vaṣaṭ|svadhā))(?:\s|$|/|\||iti|।)")
VOWELS = re.compile(r"ai|au|[aāiīuūṛṝḷeo]")
NYASA_RX = re.compile(r"bhyāṃ|hṛdayāya|śirase|śikhāyai|kavacāya|netra\S*āya|netrābhyāṃ|astrāya|karatala|ṛṣaye|chandase|devatāyai|bījāya|kīlakāya")


def main_formula(r):
    """The explicit mantra formula of a record — the longest one that is not a nyāsa formula (finger / limb / ṛṣyādi
    placements) — or ''."""
    t = (r.get("iast") or "").replace("-", "").lower()
    if not t:
        return ""
    cands = [m.group(1).strip() for m in MANTRA_RX.finditer(t)]
    cands = [f for f in cands if not NYASA_RX.search(f)]
    return max(cands, key=len) if cands else ""


def tantric_class(r):
    """Gender class of an explicit mantra formula by its ending, as stated in Śāradātilaka 2.58–59
    (hūṃ phaṭ → masculine, svāhā → feminine, namaḥ → neuter), plus its syllable count."""
    f = main_formula(r)
    if not f:
        return ""
    end = f.split()[-1]
    g = {"phaṭ": "masculine (ends in hūṃ phaṭ / phaṭ)", "hūṃ": "masculine (ends in hūṃ)", "svāhā": "feminine (ends in svāhā)",
         "namaḥ": "neuter (ends in namaḥ)", "nama": "neuter (ends in namaḥ)"}.get(end, "")
    n = len(VOWELS.findall(f.replace(" ", "")))
    return (f"Formula: {f[:120]} · {n} syllables" + (f" · {g} — Śāradātilaka 2.58–59" if g else ""))


def search_key(r):
    import unicodedata
    ia = r.get("iast") or ""
    if not ia and r.get("devanagari"):
        try:
            from pratika import deva_to_iast
            ia = deva_to_iast(r["devanagari"])
        except Exception:
            ia = ""
    s = unicodedata.normalize("NFD", ia.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z' ]+", " ", s).strip()[:600]


def main():
    sutra = json.load(open(os.path.join(DATA, "work/sutra_uses.json"), encoding="utf-8"))
    import glob
    for xf in sorted(glob.glob(os.path.join(DATA, "work/*_xuses.json"))):
        for k, v in json.load(open(xf, encoding="utf-8")).items():
            sutra.setdefault(k, []).extend(v)
    pats = named_patterns()
    bpath = os.path.join(DATA, "work/bloomfield_xref.json")
    bloom = json.load(open(bpath, encoding="utf-8")) if os.path.exists(bpath) else {}
    out = []
    # hand translations (notes/*_english.tsv) override automatic alignments, as in the builds; applied here too so a
    # new translation needs only merge + export
    hand = {}
    for fn in ("epic_english.tsv", "purana_english.tsv", "tantra_english.tsv"):
        hp = os.path.join(REPO, "notes", fn)
        if os.path.exists(hp):
            for a in csv.DictReader(open(hp, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
                if a.get("id") and a.get("english"):
                    hand[a["id"]] = (a["english"], a.get("src") or "compiler's translation")
    for part in PARTS:
        p = os.path.join(DATA, "work", part + ".jsonl")
        if not os.path.exists(p):
            continue
        rows = list(read_jsonl(p))
        for r in rows:
            if r["id"] in hand:
                r["english"], r["english_src"] = hand[r["id"]]
        if part in ("purana_full", "tantra_full"):
            print(part, "public-domain English aligned:", align_en.attach_all(rows, os.path.join(DATA, "work")))
        for r in rows:
            uses = list(r.get("uses", [])) + sutra.get(r["id"], [])
            seen, U = set(), []
            for u in uses:
                k = (u.get("source"), u.get("en", "")[:120], u.get("scope"))
                if k in seen:
                    continue
                seen.add(k)
                U.append(u)
            agg = {d: Counter() for d in ("how", "when", "purpose")}
            for u in U:
                for d in agg:
                    for lab in u.get(d, []):
                        agg[d][lab] += 1
            tiers = [u.get("tier", "C") for u in U]
            tier = min(tiers, key=lambda t: TIER_ORDER[t]) if tiers else "D"
            claims = [u for u in U if u.get("tier") in ("A", "B")]
            names = [n for f, n, prio in sorted(pats, key=lambda x: -x[2]) if f(r["id"])]
            rec = OrderedDict()
            rec["id"] = r["id"]
            rec["book_no"] = r["book_no"]
            rec["book"] = r["book"]
            rec["group"] = r["group"]
            rec["loc"] = r["loc"]
            rec["name"] = names[0] if names else (r.get("name") or "")
            rec["hymn_title"] = r.get("hymn_title", "")
            rec["devanagari"] = r.get("devanagari", "")
            rec["iast"] = r.get("iast", "")
            rec["english"] = r.get("english", "")
            rec["english_src"] = r.get("english_src", "")
            rec["deity"] = r.get("deity_sa") or r.get("deity", "")
            rec["deity_en"] = r.get("deity", "") if r.get("deity_sa") else ""
            rec["rishi"] = r.get("rishi_sa", "")
            rec["metre"] = r.get("metre_sa", "")
            rec["section"] = r.get("section_sa", "")
            rec["how"] = [k for k, _ in agg["how"].most_common()]
            rec["when"] = [k for k, _ in agg["when"].most_common()]
            rec["purpose"] = [k for k, _ in agg["purpose"].most_common()]
            rec["strength_tier"] = tier
            rec["strength_claims"] = [{"source": c["source"], "en": c.get("en", ""), "sa": c.get("sa", "")} for c in claims]
            rec["uses"] = U
            rec["text_src"] = r.get("text_src", "")
            rec["tantric_class"] = tantric_class(r) if r.get("group") in ("Purāṇa", "Āgama / Tantra", "Itihāsa") or r.get("kind") else ""
            rec["formula_meaning"] = gloss.gloss(main_formula(r)) if rec["tantric_class"] else ""
            cnts = []
            for u in U:
                for c in u.get("counts", []) or []:
                    if c not in cnts:
                        cnts.append(c)
            rec["japa_counts"] = cnts
            rec["concordance"] = bloom.get(r["id"], [])[:40]
            out.append(rec)
    # ---------- write full jsonl
    with open(os.path.join(DATA, "mantras.jsonl"), "w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    # ---------- CSV
    cols = ["id", "book_no", "book", "loc", "name", "hymn_title", "devanagari", "english", "deity", "rishi", "metre",
            "how", "when", "purpose", "strength_tier", "strength_claim", "japa_counts", "tantric_class", "formula_meaning", "concordance_bloomfield", "sources", "english_src", "text_src"]
    with open(os.path.join(DATA, "mantras.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in out:
            w.writerow([r["id"], r["book_no"], r["book"], r["loc"], r["name"], r["hymn_title"], r["devanagari"], r["english"],
                        r["deity"], r["rishi"], r["metre"], " | ".join(r["how"]), " | ".join(r["when"]), " | ".join(r["purpose"]),
                        r["strength_tier"], " || ".join(f"{c['source']}: {c['en']}" for c in r["strength_claims"][:3]),
                        "; ".join(r["japa_counts"]), r["tantric_class"], r["formula_meaning"], "; ".join(r["concordance"]),
                        " | ".join(sorted({u['source'] for u in r['uses']}))[:3000], r["english_src"], r["text_src"]])
    # ---------- web data (compact, per corpus)
    wd = os.path.join(REPO, "web", "data")
    os.makedirs(wd, exist_ok=True)
    LAB = {d: {lab: i for i, lab in enumerate(ALL_LABELS[d])} for d in ("how", "when", "purpose")}
    groups = OrderedDict()
    for r in out:
        corp = r["id"].split(" ")[0]
        first = r["loc"].split(".")[0]
        if corp in ("RV", "AV", "TS") and first.isdigit():
            corp = f"{corp}-{int(first):02d}"
        groups.setdefault(corp, []).append(r)
    manifest = {"labels": ALL_LABELS, "tiers": TIER_TEXT, "corpora": []}
    def group_key(rid, scope):
        pre, loc = rid.split(" ", 1)
        parts = loc.split(".")
        if scope == "maṇḍala":
            return f"{pre} {parts[0]}"
        if scope == "chapter":
            return f"{pre} {parts[0]}"
        if scope in ("hymn", "section"):
            return f"{pre} {'.'.join(parts[:-1])}" if len(parts) > 1 else rid
        return None

    def cu(u):
        return [u.get("source", ""), (u.get("en") or "")[:400], u.get("tier", "C"), u.get("scope", ""), (u.get("sa") or "")[:160]]

    for corp, rows in groups.items():
        shared = {}
        compact = []
        for r in rows:
            own, gkeys = [], []
            for u in r["uses"]:
                gk = u.get("gkey") or group_key(r["id"], u.get("scope", "verse"))
                if gk:
                    lst = shared.setdefault(gk, [])
                    cuu = cu(u)
                    if cuu not in lst:
                        lst.append(cuu)
                    if gk not in gkeys:
                        gkeys.append(gk)
                else:
                    own.append(cu(u))
            compact.append([
                r["id"], r["name"] or r["hymn_title"], r["devanagari"], r["english"],
                r["deity_en"] or r["deity"], r["rishi"],
                [LAB["how"][x] for x in r["how"] if x in LAB["how"]],
                [LAB["when"][x] for x in r["when"] if x in LAB["when"]],
                [LAB["purpose"][x] for x in r["purpose"] if x in LAB["purpose"]],
                r["strength_tier"], own[:15], gkeys, len(r["uses"]), r["english_src"], r["book_no"],
                search_key(r), r["group"],
                r["tantric_class"] + (("\nWord by word: " + r["formula_meaning"]) if r["formula_meaning"] else ""),
                "; ".join(r["japa_counts"][:4]),
                "; ".join(r["concordance"][:20]),
            ])
        fn = f"{corp}.json"
        json.dump({"rows": compact, "shared": shared}, open(os.path.join(wd, fn), "w", encoding="utf-8"),
                  ensure_ascii=False, separators=(",", ":"))
        manifest["corpora"].append({"key": corp, "book": rows[0]["book"], "count": len(rows), "file": fn,
                                    "with_use": sum(1 for r in rows if r["uses"])})
    json.dump(manifest, open(os.path.join(wd, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # ---------- stats
    st = Counter(r["strength_tier"] for r in out)
    print("records", len(out), "with uses", sum(1 for r in out if r["uses"]), "tiers", dict(st))
    for c in manifest["corpora"]:
        print("  ", c["key"], c["count"], "with use", c["with_use"], f"{os.path.getsize(os.path.join(wd, c['file'])) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
