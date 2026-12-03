"""Principal Upaniṣads (books 11-23) -> data/work/upanisad_full.jsonl
Root text: GRETIL (CC BY-NC-SA) where cleanly marked, else Sanskrit Wikisource (CC BY-SA).
Uses: hand annotations (notes/upanisad_annotations.tsv) + the Upaniṣad's own phala statements ('ya evaṃ veda')."""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, DATA, REPO, iast_to_deva, write_jsonl  # noqa: E402
from pratika import flat, deva_to_iast  # noqa: E402
from vocab import classify  # noqa: E402
import codes  # noqa: E402

GP = os.path.join(CORPUS, "gretil_zip/x/1_sanskr/tei/transformations/plaintext")
WS = os.path.join(CORPUS, "wikisource_sa")
DIG = str.maketrans("०१२३४५६७८९", "0123456789")

BOOKS = {  # abbr: (book_no, English name)
    "BAU": (11, "Bṛhadāraṇyaka Upaniṣad"), "ChU": (12, "Chāndogya Upaniṣad"), "TU": (13, "Taittirīya Upaniṣad"),
    "AiU": (14, "Aitareya Upaniṣad"), "KauU": (15, "Kauṣītaki Upaniṣad"), "KeU": (16, "Kena Upaniṣad"),
    "KaU": (17, "Kaṭha Upaniṣad"), "IsU": (18, "Īśa Upaniṣad"), "SvU": (19, "Śvetāśvatara Upaniṣad"),
    "MuU": (20, "Muṇḍaka Upaniṣad"), "PrU": (21, "Praśna Upaniṣad"), "MaU": (22, "Māṇḍūkya Upaniṣad"),
    "MNU": (23, "Mahānārāyaṇa Upaniṣad"),
}


def gretil(fn):
    t = open(os.path.join(GP, fn), encoding="utf-8").read()
    return t[t.find("# Text"):]


def units_start_mode(fn, tag):
    """GRETIL commented files: 'start <x> 1,1.1' followed by root text ending '|| <x>_1,1.1 ||'."""
    t = gretil(fn)
    out = []
    lines = t.split("\n")
    cur = None
    for line in lines:
        ms = re.match(r"\s*start (?:[a-z]+ )?([\d,\.]+)\s*$", line)
        if ms:
            cur = ms.group(1).replace(",", ".")
            continue
        me = re.search(r"\|\|\s*[a-z]+_([\d,\.]+)\s*\|\|", line)
        if me and cur:
            txt = re.sub(r"\|\|\s*[a-z]+_[\d,\.]+\s*\|\|", "", line)
            out.append((cur, re.sub(r"\s+", " ", txt).strip(), "iast"))
            cur = None
    return out


def units_trailing(fn, refre, refmap=lambda r: r):
    t = gretil(fn)
    out, buf = [], []
    for line in t.split("\n"):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        m = re.search(refre, s)
        if m:
            buf.append(re.sub(refre, "", s))
            txt = re.sub(r"\s+", " ", " ".join(buf)).strip(" /")
            out.append((refmap(m.group(1)), txt, "iast"))
            buf = []
        else:
            buf.append(s)
    return out


def ws_text(path):
    t = open(os.path.join(WS, path), encoding="utf-8").read()
    t = re.sub(r"\{\{[^{}]*\}\}", "", t)
    t = re.sub(r"<[^>]+>|\[\[[^\]]*\]\]|=+", " ", t)
    return t.replace("।।", "॥").replace("||", "॥")


def units_ws_numbered(paths, sectioned=False):
    """Split Wikisource text on '॥ n ॥' or '॥ a.b.c ॥'; restart => new section."""
    out = []
    sec = 1
    last = 0
    for pi, path in enumerate(paths):
        if not os.path.exists(os.path.join(WS, path)):
            continue
        if sectioned and pi:
            sec += 1; last = 0
        t = ws_text(path)
        for m in re.finditer(r"(.*?)॥\s*([०-९0-9][०-९0-9\.]*)\s*॥", t, re.S):
            txt = re.sub(r"\s+", " ", m.group(1)).strip(" ।॥")
            if not txt:
                continue
            num = m.group(2).translate(DIG).strip(".")
            if "." in num:
                ref = num
            else:
                n = int(num)
                if not sectioned and n <= last and n == 1:
                    sec += 1
                last = n
                ref = f"{sec}.{n}"
            out.append((ref, txt + " ॥", "deva"))
    return out


def units_mnu():
    t = ws_text("upanisad/0013.txt")
    t = t[: t.find("<poem>", 200)] if "<poem>" in t[200:] else t
    out = []
    for block in re.split(r"\n\s*(\d+)\s+[^\n]*?ऽनुवाकः\s*।?", "\n" + t):
        pass
    parts = re.split(r"\n\s*(\d+)\s+\S*?ऽनुवाकः\s*।?", "\n" + t)
    # parts: [pre, num, text, num, text, ...]
    for i in range(1, len(parts) - 1, 2):
        anu = int(parts[i])
        for m in re.finditer(r"(.*?)॥\s*([०-९0-9]+)\s*॥", parts[i + 1], re.S):
            txt = re.sub(r"\s+", " ", m.group(1)).strip(" ।॥")
            if txt:
                out.append((f"{anu}.{int(m.group(2).translate(DIG))}", txt + " ॥", "deva"))
    return out


def units_tu():
    out = []
    for vi, path in enumerate(["upanisad2/0006.txt", "upanisad2/0007.txt", "upanisad2/0008.txt"], 1):
        if not os.path.exists(os.path.join(WS, path)):
            continue
        t = open(os.path.join(WS, path), encoding="utf-8").read()
        t = re.sub(r"\{\{[^{}]*\}\}|<[^>]+>", " ", t)
        anus = re.split(r"॥\s*\S+ऽनुवाकः\s*॥", t)
        for ai, body in enumerate(anus[1:], 1):
            txt = re.sub(r"\s+|=+", " ", body).strip(" ।")
            txt = re.sub(r"\[\[[^\]]*\]\]", "", txt).strip()
            if txt:
                out.append((f"{vi}.{ai}", txt[:3000], "deva"))
    return out


def load_units():
    U = {}
    U["ChU"] = units_start_mode("sa_chAndogyopaniSad-comm.txt", "chup")
    U["BAU"] = units_start_mode("sa_bRhadAraNyakopaniSadkANva-recension-comm.txt", "brhup")
    U["PrU"] = units_start_mode("sa_praznopaniSad-comm.txt", "prup")
    U["AiU"] = units_start_mode("sa_aitareyopaniSad-comm.txt", "aiup")

    def kau_ref(r):
        v, n = r.split(".")
        v = int(v)
        return f"{1 if v <= 3 else 2}.{(v - 1) % 3 + 1}.{n}"
    U["KaU"] = units_trailing("sa_kathopaniSad.txt", r"//\s*kau_([\d\.]+)\s*//", kau_ref)
    ks = ws_text("upanisad2/0015.txt") if os.path.exists(os.path.join(WS, "upanisad2/0015.txt")) else ""
    m = re.search(r"(ॐ\s*सह नाववतु.*?शान्तिः\s*॥)", ks, re.S)
    if m:
        U["KaU"].insert(0, ("0 (śānti)", re.sub(r"\s+", " ", m.group(1)), "deva"))
    U["SvU"] = units_trailing("sa_zvetAzvataropaniSad.txt", r"//\s*SvetUp_([\d\.]+)\s*/*")
    U["IsU"] = units_ws_numbered(["upanisad/0001.txt"])
    U["KeU"] = units_ws_numbered(["upanisad/0002.txt"])
    U["MuU"] = units_ws_numbered(["upanisad/0005.txt"])
    U["MaU"] = units_ws_numbered(["upanisad/0006.txt"])
    U["KauU"] = units_ws_numbered(["upanisad/0012.txt"])
    U["MNU"] = units_mnu()
    U["TU"] = units_tu()
    return U


PHALA = re.compile(r"yaevaṃveda|yaevamveda|evaṃvidvān|evamvidvan|yaevaṃvidvān|yaetadevaṃveda|yaetadveda|sayohavaitad")


def main():
    U = load_units()
    ann = list(csv.DictReader(open(os.path.join(REPO, "notes/upanisad_annotations.tsv"), encoding="utf-8"), delimiter="\t"))
    rows = []
    for abbr, units in U.items():
        bno, bname = BOOKS[abbr]
        seen = set()
        for ref, txt, kind in units:
            rid = f"{abbr} {ref}"
            if rid in seen:
                continue
            seen.add(rid)
            iast = txt if kind == "iast" else deva_to_iast(txt)
            deva = iast_to_deva(txt) if kind == "iast" else txt
            rows.append({"id": rid, "book_no": bno, "book": bname, "group": "Upaniṣad", "loc": ref, "hymn": abbr,
                         "devanagari": deva, "iast": iast if kind == "iast" else "", "_flat": flat(iast),
                         "english": "", "english_src": "", "name": "",
                         "text_src": "GRETIL (CC BY-NC-SA 4.0)" if kind == "iast" else "Sanskrit Wikisource (CC BY-SA)",
                         "uses": []})
    # annotations
    unmatched = []
    for a in ann:
        key = flat(deva_to_iast(a["pratika"]))
        hit = None
        for r in rows:
            if r["hymn"] == a["up"] and key and key in r["_flat"]:
                hit = r
                break
        if not hit:
            hit = next((r for r in rows if key and key in r["_flat"]), None)
        if not hit:
            unmatched.append(a["up"] + " " + a["pratika"])
            continue
        hit["name"] = hit["name"] or a["name"]
        if a["english"] and not hit["english"]:
            hit["english"], hit["english_src"] = a["english"], "compiler's translation"
        hit["uses"].append({"source": "Compiler's annotation from the Upaniṣad and its traditional use", "source_books": [BOOKS[a["up"]][0]],
                            "how": codes.expand(a["how"], codes.H), "when": codes.expand(a["when"], codes.W),
                            "purpose": codes.expand(a["purpose"], codes.P), "en": a["use_en"], "sa": a["pratika"],
                            "cites": [], "tier": a["tier"], "scope": "verse"})
    # self-stated fruit
    nphala = 0
    for r in rows:
        if PHALA.search(r["_flat"]):
            cl = classify(r["iast"] or deva_to_iast(r["devanagari"]), "ia")
            r["uses"].append({"source": f"{r['book']} itself (statement of fruit: 'whoever knows thus…')", "source_books": [r["book_no"]],
                              "how": [codes.H["dhyana"]], "when": [codes.W["kamya"]],
                              "purpose": cl["purpose"] or [codes.P["liberation"]],
                              "en": "The text promises a fruit to the one who knows / meditates on this teaching.",
                              "sa": (r["iast"] or "")[:200], "cites": [], "tier": "B", "scope": "verse"})
            nphala += 1
    mp = os.path.join(DATA, "work/upanisad_muller.json")
    if os.path.exists(mp):
        import json as _json
        mul = _json.load(open(mp, encoding="utf-8"))
        nm = 0
        for r in rows:
            k = f"{r['hymn']} {r['loc']}"
            if not r["english"] and k in mul:
                r["english"], r["english_src"] = mul[k], "Max Müller, SBE 1/15 (1879/1884; public domain; OCR)"
                nm += 1
        print("Müller English attached:", nm)
    for r in rows:
        r.pop("_flat", None)
    write_jsonl(os.path.join(DATA, "work/upanisad_full.jsonl"), rows)
    from collections import Counter
    print("units", len(rows), dict(Counter(r["hymn"] for r in rows)))
    print("annotated", sum(1 for r in rows if r["name"]), "unmatched", unmatched, "phala", nphala)


if __name__ == "__main__":
    main()
