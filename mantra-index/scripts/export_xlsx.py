"""data/mantras.jsonl -> data/mantras.xlsx (one sheet per collection + summary + read-me) and data/mantras.jsonl.gz"""
import gzip
import json
import os
import shutil
import sys
from collections import Counter, OrderedDict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import DATA  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Font, Alignment  # noqa: E402
from openpyxl.cell import WriteOnlyCell  # noqa: E402

COLL = OrderedDict([("RV", "Rigveda"), ("RVKh", "Rigveda Khila"), ("AV", "Atharvaveda"), ("VS", "Shukla YV (Vajasaneyi)"),
                    ("TS", "Krishna YV (Taittiriya)"), ("SV", "Samaveda"), ("UP", "Upanishads"), ("EP", "Epics"),
                    ("PU", "Puranas"), ("TA", "Agamas-Tantras")])
COLS = ["Ref", "Name / hymn", "Devanagari", "English", "English source", "Deity", "Seer (rishi)", "Metre",
        "How it is used", "When / occasion", "Purpose", "Strength tier", "Strength claim (quoted from source)",
        "Number of recorded uses", "Uses (source: description)", "Count prescribed (japa / homa)", "Tantric class",
        "Formula word by word", "Text source"]
TIER = {"A": "A - declared supreme", "B": "B - fruit stated", "C": "C - prescribed use", "D": "D - no use found"}


from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE as ILLEGAL  # noqa: E402


def main():
    rows = [json.loads(l) for l in open(os.path.join(DATA, "mantras.jsonl"), encoding="utf-8")]
    wb = Workbook(write_only=True)
    bold = Font(bold=True)
    # read me
    ws = wb.create_sheet("Read me")
    for line in [
        "Viniyoga Mantra Index - Vedic portion (release 1)",
        "Each row is one mantra (verse, or prose formula/section for the Yajurveda).",
        "How / When / Purpose: categories from the uses recorded in commentaries (Sayana), the Rgvidhana, Grhya- and Srauta-sutras and Brahmanas.",
        "Strength tier is what the source texts claim, never an opinion: A declared supreme/unfailing; B explicit fruit stated; C prescribed in a rite; D no use found.",
        "A claim or use marked as applying to a whole hymn / chapter / mandala applies to every verse of it.",
        "Sources and licences: VedaWeb (CC BY-NC-SA 4.0), Sanskrit Wikisource (CC BY-SA), GRETIL (CC BY-NC-SA where stated); translations Griffith and Whitney (public domain); TITUS used for references only.",
        "This workbook is released under CC BY-NC-SA 4.0.",
    ]:
        ws.append([line])
    # summary
    ws = wb.create_sheet("Category counts")
    ws.append(["Dimension", "Category", "Mantras"])
    for dim in ("purpose", "when", "how"):
        c = Counter(x for r in rows for x in r[dim])
        for k, n in c.most_common():
            ws.append([dim, k, n])
    c = Counter(r["strength_tier"] for r in rows)
    for k in "ABCD":
        ws.append(["strength", TIER[k], c.get(k, 0)])
    by = OrderedDict()
    for r in rows:
        by.setdefault(r["id"].split(" ")[0], []).append(r)
    for key, recs in by.items():
        ws = wb.create_sheet(COLL.get(key, key)[:31])
        hdr = []
        for c in COLS:
            cell = WriteOnlyCell(ws, value=c)
            cell.font = bold
            hdr.append(cell)
        ws.append(hdr)
        for r in recs:
            uses = " || ".join(f"{u.get('source','')}: {u.get('en','')}" for u in r["uses"][:25])
            claim = " || ".join(f"{c['source']}: {c['en']}" for c in r["strength_claims"][:3])
            row = [r["id"], r["name"] or r["hymn_title"], r["devanagari"], r["english"], r["english_src"], r["deity"],
                   r["rishi"], r["metre"], "; ".join(r["how"]), "; ".join(r["when"]), "; ".join(r["purpose"]),
                   TIER[r["strength_tier"]], claim[:3000], len(r["uses"]), uses[:30000], "; ".join(r.get("japa_counts") or []),
                   r.get("tantric_class", ""), r.get("formula_meaning", ""), r["text_src"]]
            ws.append([ILLEGAL.sub("", x) if isinstance(x, str) else x for x in row])
    wb.save(os.path.join(DATA, "mantras.xlsx"))
    with open(os.path.join(DATA, "mantras.jsonl"), "rb") as fi, gzip.open(os.path.join(DATA, "mantras.jsonl.gz"), "wb") as fo:
        shutil.copyfileobj(fi, fo)
    with open(os.path.join(DATA, "mantras.csv"), "rb") as fi, gzip.open(os.path.join(DATA, "mantras.csv.gz"), "wb") as fo:
        shutil.copyfileobj(fi, fo)
    print("xlsx", os.path.getsize(os.path.join(DATA, "mantras.xlsx")) / 1e6, "MB; gz",
          os.path.getsize(os.path.join(DATA, "mantras.jsonl.gz")) / 1e6, "MB")


if __name__ == "__main__":
    main()
