"""Atharvaveda (Śaunaka) -> data/work/av_full.jsonl
Text: GRETIL (Whitney-Roth ed.) + Sanskrit Wikisource Devanagari; seer/deity/metre: Wikisource (Anukramaṇī);
uses: Sāyaṇa's AV-bhāṣya (citing Kauśika Sūtra), Whitney 1905 titles + notes; English: Griffith (en.wikisource) / Whitney."""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, DATA, iast_to_deva, norm_iast, read_jsonl, write_jsonl  # noqa: E402
import ws_parse as W  # noqa: E402
from ritual_terms import gist, cite_books  # noqa: E402
from vocab import classify  # noqa: E402
import codes  # noqa: E402

GRETIL = os.path.join(CORPUS, "gretil_zip/x/1_sanskr/1_veda/1_sam/avs___u.htm")
WS = os.path.join(CORPUS, "wikisource_sa/vedas2")
GR = os.path.join(CORPUS, "wikisource_en/av_griffith")


def gretil_verses():
    t = html.unescape(re.sub(r"<[^>]+>", "", open(GRETIL, encoding="utf-8", errors="replace").read()))
    V = {}
    for m in re.finditer(r"\(AVŚ_(\d+),(\d+)(?:\[[^\]]*\])?\.(\d+)(?:\[[^\]]*\])?([a-z]*)\)\s*(.*)", t):
        b, h, v = int(m.group(1)), int(m.group(2)), int(m.group(3))
        txt = re.sub(r"\|\|\s*\d+\s*\|\|.*$", "||", m.group(5)).strip()
        txt = re.sub(r"\s*\[\d+\]|\s*\{\d+\}", "", txt)
        V.setdefault((b, h, v), []).append(txt)
    return {k: " ".join(x).replace(" | ", " | ").strip() for k, x in V.items()}


def griffith(b, h):
    p = os.path.join(GR, f"av{b:02d}_{h:03d}.txt")
    if not os.path.exists(p):
        return None, {}
    t = open(p, encoding="utf-8").read()
    title = re.search(r"'''(.*?)'''", t)
    body = re.search(r"<pre>(.*?)</pre>", t, re.S)
    verses = {}
    if body:
        cur, buf = None, []
        for line in body.group(1).split("\n"):
            m = re.match(r"^\s*(\d+)\.\s+(.*)", line)
            if m:
                if cur:
                    verses[cur] = " ".join(buf)
                cur, buf = int(m.group(1)), [m.group(2).strip()]
            elif cur and line.strip():
                buf.append(line.strip())
        if cur:
            verses[cur] = " ".join(buf)
    return (re.sub(r"\[\[[^\]|]*\|?([^\]]*)\]\]", r"\1", title.group(1)).strip() if title else None), verses


def ws_page(b, h):
    p = os.path.join(WS, f"av{b:02d}_{h:03d}.txt")
    if not os.path.exists(p):
        return None
    t = open(p, encoding="utf-8").read()
    hd = W.header(t)
    verses = W.poem_verses(t)
    d, m = W.notes_split(hd.get("notes", ""))
    n = max(verses) if verses else 0
    return {"rishi": hd.get("author", "").strip(), "verses": verses, "deity": W.parse_spec(d, n),
            "metre": W.parse_spec(m, n), "vini": W.viniyoga(W.bhashya(t))}


KAUS = re.compile(r"कौ\s*सू|कौसू|कौशिक")


def sayana_av(vini):
    uses = []
    for vi in vini:
        s = vi["text"]
        cl = classify(s, "sa")
        g = gist(s)
        kaus = bool(KAUS.search(s))
        if not (cl["how"] or cl["when"] or cl["purpose"] or g):
            continue
        books = cite_books(vi["cites"])
        src = "Sāyaṇa, Atharvaveda-bhāṣya" + (" citing Kauśika Sūtra" if kaus else "")
        en = ("Used " + g) if g else ""
        uses.append({"source": src, "source_books": sorted({x[1] for x in books if x[1]}),
                     "how": cl["how"], "when": cl["when"], "purpose": cl["purpose"], "en": en,
                     "sa": s[:600], "cites": vi["cites"], "tier": "C", "scope": "hymn"})
    return uses


def whitney_uses(wh):
    out = []
    if wh.get("title"):
        cl = classify(wh["title"], "en")
        out.append({"source": "Whitney 1905, hymn title (after the Anukramaṇī and Kauśika)", "source_books": [],
                    "how": [], "when": cl["when"], "purpose": cl["purpose"], "en": "Hymn: " + wh["title"],
                    "sa": "", "cites": [], "tier": "C", "scope": "hymn"})
    notes = wh.get("notes", "")
    for sent in re.split(r"(?<=[.;])\s+", notes):
        if re.search(r"Kau[cgsçq9]\.|Kauç|Vait\.|used|Used|employ|rite|ceremon", sent) and len(sent) > 25:
            sent = re.sub(r"\s+", " ", sent).strip()
            cl = classify(sent, "en")
            if cl["how"] or cl["when"] or cl["purpose"]:
                out.append({"source": "Kauśika/Vaitāna Sūtra as reported by Whitney 1905", "source_books": [],
                            "how": cl["how"], "when": cl["when"], "purpose": cl["purpose"], "en": sent[:500],
                            "sa": "", "cites": re.findall(r"\(\s*\d+\.\s*\d+[^)]*\)", sent), "tier": "C", "scope": "hymn"})
    return out


def main():
    gv = gretil_verses()
    whit = {(h["book"], h["hymn"]): h for h in read_jsonl(os.path.join(DATA, "work/av_whitney.jsonl"))}
    rows = []
    cache = {}
    for (b, h, v) in sorted(gv):
        if (b, h) not in cache:
            ws = ws_page(b, h)
            gt, gvs = griffith(b, h)
            wh = whit.get((b, h), {})
            uses = (sayana_av(ws["vini"]) if ws else []) + whitney_uses(wh)
            cache[(b, h)] = (ws, gt, gvs, wh, uses)
        ws, gt, gvs, wh, uses = cache[(b, h)]
        iast = gv[(b, h, v)]
        deva = ws["verses"].get(v) if ws and ws["verses"] else None
        en, en_src = "", ""
        if gvs.get(v):
            en, en_src = gvs[v], "Griffith 1895-96 (via Wikisource)"
        elif wh.get("verses", {}).get(str(v)):
            en, en_src = wh["verses"][str(v)], "Whitney 1905 (archive.org OCR)"
        rows.append({
            "id": f"AV {b}.{h}.{v}", "book_no": 4, "book": "Atharvaveda Samhita (Śaunaka)", "group": "Veda",
            "loc": f"{b}.{h}.{v}", "hymn": f"{b}.{h}",
            "devanagari": deva or iast_to_deva(iast), "iast": iast, "key": norm_iast(iast),
            "english": en, "english_src": en_src,
            "hymn_title": gt or wh.get("title", ""),
            "rishi_sa": ws["rishi"] if ws else "", "deity_sa": ws["deity"].get(v, "") if ws else "",
            "metre_sa": ws["metre"].get(v, "") if ws else "",
            "text_src": "GRETIL (Whitney-Roth ed.) / Sanskrit Wikisource",
            "uses": uses,
        })
    # English for verses that are also Ṛgveda verses (book 20 and many others): Griffith's Ṛgveda translation
    from build_sv import dkey
    rvx = {}
    for r in read_jsonl(os.path.join(DATA, "work/rv.jsonl")):
        rvx.setdefault(dkey(r["devanagari"])[:18], r)
    added = 0
    for r in rows:
        if r.get("english") or not r.get("devanagari"):
            continue
        k = dkey(r["devanagari"])[:18]
        if len(k) >= 14 and k in rvx and rvx[k].get("english"):
            r["english"] = rvx[k]["english"]
            r["english_src"] = f"Griffith, Ṛgveda {rvx[k]['loc']} (same verse)"
            added += 1
    print("AV english borrowed from RV parallels:", added)
    write_jsonl(os.path.join(DATA, "work/av_full.jsonl"), rows)
    print("AV verses", len(rows), "ws", sum(1 for r in rows if r["rishi_sa"]), "english", sum(1 for r in rows if r["english"]),
          "with uses", sum(1 for r in rows if r["uses"]))


if __name__ == "__main__":
    main()
