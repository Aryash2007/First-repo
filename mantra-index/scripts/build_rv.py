"""Rigveda Samhita: one record per verse from VedaWeb (CC BY-NC-SA 4.0).
Devanagari = Eichler (accented), search text = Aufrecht (ISO), English = Griffith, deity/poet group = VedaWeb addressees."""
import csv
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import DATA, write_jsonl, norm_iast  # noqa: E402

VW = "/home/user/vedawebproject/vedaweb-data/rigveda"


def load_tsv(path):
    rows = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 2:
                rows.setdefault(parts[0], []).append(parts[1:])
    return rows


def main():
    aufrecht = load_tsv(os.path.join(VW, "versions/aufrecht.csv"))
    griffith = {k: v[0][-1] for k, v in load_tsv(os.path.join(VW, "translations/eng/griffith.csv")).items()}
    addressees = json.load(open(os.path.join(VW, "info/addressees.json"), encoding="utf-8"))

    # Devanagari (Eichler) from TEI
    deva = {}
    for b in range(1, 11):
        t = open(os.path.join(VW, f"TEI/rv_book_{b:02d}.tei"), encoding="utf-8").read()
        for m in re.finditer(r'<lg xml:id="b(\d\d)_h(\d+)_(\d+)_eichler"[^>]*>(.*?)</lg>', t, re.S):
            key = f"{m.group(1)}.{int(m.group(2)):03d}.{int(m.group(3)):02d}"
            lines = re.findall(r"<l [^>]*>(.*?)</l>", m.group(4), re.S)
            deva[key] = " ".join(x.strip() for x in lines)

    rows = []
    missing_en = []
    for key in sorted(aufrecht):
        m_, h_, v_ = key.split(".")
        hyma = f"{m_}.{h_}"
        iast = " | ".join(p[-1].strip() for p in aufrecht[key]) + " ||"
        add = addressees.get(hyma, [["", ""], ["", ""]])
        deity = add[0][1] if add and len(add[0]) > 1 else ""
        group = add[1][1] if len(add) > 1 and len(add[1]) > 1 else ""
        en = griffith.get(key, "")
        if not en:
            missing_en.append(key)
        loc = f"{int(m_)}.{int(h_)}.{int(v_)}"
        d = deva.get(key, "")
        rows.append({
            "id": f"RV {loc}",
            "book_no": 1, "book": "Rigveda Samhita", "group": "Veda",
            "loc": loc, "hymn": f"{int(m_)}.{int(h_)}",
            "devanagari": (d.replace(" ", " ") + " ॥") if d else "",
            "iast": iast,
            "key": norm_iast(iast),
            "english": en,
            "english_src": "Griffith 1896 (via VedaWeb, CC BY-NC-SA 4.0)" if en else "",
            "deity": deity.strip().rstrip("."),
            "rishi": re.sub(r"^\d+\. group: ", "", group).strip(),
            "text_src": "Aufrecht 1877 / Eichler Devanagari (via VedaWeb, CC BY-NC-SA 4.0)",
        })
    write_jsonl(os.path.join(DATA, "work/rv.jsonl"), rows)
    print("verses:", len(rows), "no devanagari:", sum(1 for r in rows if not r["devanagari"]),
          "no english:", len(missing_en), missing_en[:20])


if __name__ == "__main__":
    main()
