"""Cross-check with Bloomfield, A Vedic Concordance (HOS 10, 1906; public domain; archive.org OCR).

Each concordance entry is 'pratīka-line  REF; REF; …'. The OCR loses diacritics, so entries are matched to the index
through their Saṃhitā references (RV / AV / VS / TS), not their text.  Output:
  data/work/bloomfield_xref.json  {mantra id: ["KB 25.7", "AśvŚ 2.1.3", …]}  (other texts that contain or cite the line)
  data/bloomfield_coverage.json    coverage statistics (how many concordance entries map to an index record)"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, DATA, read_jsonl  # noqa: E402

SRC = os.path.join(CORPUS, "ia/bloomfield/vedicconcordance00bloouoft/vedicconcordance00bloouoft_djvu.txt")
NUM = r"((?:[\dilIoO|]{1,4}\s*\.\s*){1,3}[\dilIoO|]{1,4})"
SAM = re.compile(r"\b(RV|EV|KV|AV|VS|TS)\s*\.\s*" + NUM)
ANY = re.compile(r"\b([A-Z][A-Za-z]{0,6})\s*\.\s*" + NUM)
FIX = str.maketrans({"i": "1", "l": "1", "I": "1", "|": "1", "o": "0", "O": "0"})
NOT_TEXT = {"See", "Cf", "Vol", "Page", "The", "In", "Of", "Read", "Note", "Comm", "Ed", "Ibid"}


# Bloomfield writes ç for ś; the OCR turns it into g / 9 / c
ABBR = {"Ag": "ĀśvŚ", "Apg": "ĀpŚ", "Lg": "LāṭyŚ", "Mg": "MānŚ", "Kg": "KātyŚ", "Cg": "ŚāṅkhŚ", "gg": "ŚāṅkhŚ", "Kaug": "Kauś",
        "Kaus": "Kauś", "Evidh": "Ṛgvidh", "Rvidh": "Ṛgvidh", "Vait": "Vait", "AG": "ĀśvG", "CG": "ŚāṅkhG", "gG": "ŚāṅkhG",
        "PG": "PārG", "GG": "GobhG", "KhG": "KhādG", "HG": "HirG", "ApG": "ĀpG", "MG": "MānG", "BDh": "BaudhDh", "YDh": "YājñDh",
        "N": "Nirukta", "BrhU": "BṛhU", "MahanU": "MahānU", "SV": "SV", "MS": "MS", "KS": "KS", "TB": "TB", "TA": "TĀ", "TAA": "TĀ(Andhra)",
        "GB": "GB", "KB": "KB", "AB": "AB", "PB": "PB", "JB": "JB", "B": "ŚB?", "SMB": "SāmaMB", "MB": "MantraBr", "ApMB": "ĀpMB"}


def norm(num):
    return ".".join(str(int(x)) for x in re.sub(r"\s+", "", num.translate(FIX)).split(".") if x.isdigit())


def entries(t):
    """Join wrapped lines: an entry starts with a lower-case word at the beginning of a line."""
    cur = []
    for line in t.split("\n"):
        s = line.strip()
        if not s:
            continue
        if re.match(r"^[a-zÀ-ɏ]", s) and cur and re.search(r"[A-Z]{1,4}\s*\.\s*\d", " ".join(cur)):
            yield " ".join(cur)
            cur = []
        cur.append(s)
    if cur:
        yield " ".join(cur)


def main():
    t = open(SRC, encoding="utf-8", errors="replace").read()
    ids = set()
    for part in ("rv_full", "av_full", "vs_full", "ts_full"):
        for r in read_jsonl(os.path.join(DATA, "work", part + ".jsonl")):
            ids.add(r["id"])
    xref = defaultdict(list)
    found = set()
    st = Counter()
    for e in entries(t):
        sams = []
        for m in SAM.finditer(e):
            ab = {"EV": "RV", "KV": "RV"}.get(m.group(1), m.group(1))
            n = norm(m.group(2))
            if not n:
                continue
            sams.append(f"{ab} {n}")
        if not sams:
            continue
        st["entries_with_samhita_ref"] += 1
        hit = [s for s in sams if s in ids]
        if hit:
            st["mapped"] += 1
            found.update(hit)
        others = []
        for m in ANY.finditer(e):
            ab = m.group(1)
            if ab in NOT_TEXT or ab in ("RV", "EV", "KV", "AV", "VS", "TS"):
                continue
            n = norm(m.group(2))
            if n:
                others.append(f"{ABBR.get(ab, ab)} {n}")
        for h in hit:
            for o in dict.fromkeys(others + [s for s in sams if s != h]):
                if o not in xref[h]:
                    xref[h].append(o)
    json.dump(xref, open(os.path.join(DATA, "work/bloomfield_xref.json"), "w"), ensure_ascii=False)
    have = Counter(i.split()[0] for i in xref)
    tot = Counter(i.split()[0] for i in ids)
    st["index_records_found_in_concordance"] = len(found)
    fnd = Counter(i.split()[0] for i in found)
    cov = {"entries": dict(st), "per_samhita": {k: {"index_records": tot[k], "found_in_concordance": fnd[k],
                                                     "with_other_occurrences": have[k]} for k in tot},
           "note": "Matched through Saṃhitā references in the OCR of Bloomfield 1906; misread numbers lower the match rate."}
    json.dump(cov, open(os.path.join(DATA, "bloomfield_coverage.json"), "w"), indent=1)
    print(json.dumps(cov, indent=1))


if __name__ == "__main__":
    main()
