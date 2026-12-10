"""Yajurveda: Vājasaneyi Saṃhitā (Mādhyandina, Śukla) and Taittirīya Saṃhitā (Kṛṣṇa) from Sanskrit Wikisource.
-> data/work/vs_full.jsonl, data/work/ts_full.jsonl"""
import csv
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, DATA, REPO, write_jsonl  # noqa: E402
from ritual_terms import gist  # noqa: E402
from vocab import classify  # noqa: E402
import codes  # noqa: E402

WS = os.path.join(CORPUS, "wikisource_sa/vedas2")


def strip_templates(t, names=("भाष्यम्", "टिप्पणी", "सायणभाष्यम्")):
    for name in names:
        while True:
            i = t.find("{{" + name)
            if i < 0:
                break
            depth, j = 0, i
            while j < len(t):
                if t.startswith("{{", j):
                    depth += 1; j += 2; continue
                if t.startswith("}}", j):
                    depth -= 1; j += 2
                    if depth == 0:
                        break
                    continue
                j += 1
            t = t[:i] + t[j:]
    return t


def poem(t):
    t = strip_templates(t)
    blocks = re.findall(r"<poem>(.*?)</poem>", t, re.S)
    body = "\n".join(re.sub(r"<[^>]+>", "", b) for b in blocks)
    return body.translate(str.maketrans("०१२३४५६७८९", "0123456789"))


def vs_records():
    rites = list(csv.DictReader(open(os.path.join(REPO, "notes/vs_adhyaya_rites.tsv"), encoding="utf-8"), delimiter="\t"))

    def key(s):
        a, b = s.split(".")
        return (int(a), int(b))

    def rite_for(a, k):
        for r in rites:
            if key(r["from"]) <= (a, k) <= key(r["to"]):
                return r
        return None

    gri = json.load(open(os.path.join(DATA, "work/vs_griffith.json"), encoding="utf-8")) if os.path.exists(os.path.join(DATA, "work/vs_griffith.json")) else {}
    rows = []
    for a in range(1, 41):
        p = os.path.join(WS, f"vs{a:02d}.txt")
        if not os.path.exists(p):
            continue
        body = poem(open(p, encoding="utf-8").read())
        units, cur, heads = {}, None, []
        for line in body.split("\n"):
            s = line.strip()
            if not s:
                continue
            m = re.match(r"^(\d+)\.(\d+)\b\s*(?:\{[^}]*\})?\s*(.*)$", s)
            if m and int(m.group(1)) == a:
                cur = int(m.group(2))
                units[cur] = []
                if m.group(3).strip():
                    units[cur].append(m.group(3).strip())
                continue
            if cur is None:
                heads.append(s)
                continue
            units[cur].append(s)
        G = gri.get(str(a), {})
        for k in sorted(units):
            text = " ".join(units[k]).strip()
            if not text:
                continue
            rr = rite_for(a, k)
            uses = []
            if rr:
                uses.append({"source": "Vājasaneyi Saṃhitā arrangement (chapter rite; cf. Śatapatha Brāhmaṇa and Kātyāyana Śrautasūtra)",
                             "source_books": [7, 26], "how": codes.expand(rr["how"], codes.H),
                             "when": codes.expand(rr["when"], codes.W), "purpose": codes.expand(rr["purpose"], codes.P),
                             "en": rr["rite_en"], "sa": " ".join(heads)[:300], "cites": [f"VS {rr['from']}–{rr['to']}"],
                             "tier": "C", "scope": "chapter"})
            note = G.get("notes", {}).get(str(k), "")
            if note:
                cl = classify(note, "en")
                uses.append({"source": "Griffith 1899, note on the ritual use (after Mahīdhara)", "source_books": [],
                             "how": cl["how"], "when": [], "purpose": [], "en": re.sub(r"\s+", " ", note)[:700],
                             "sa": "", "cites": [], "tier": "C", "scope": "verse"})
            en = G.get("verses", {}).get(str(k), "")
            rows.append({"id": f"VS {a}.{k}", "book_no": 2, "book": "Yajurveda — Vājasaneyi Saṃhitā (Śukla, Mādhyandina)",
                         "group": "Veda", "loc": f"{a}.{k}", "hymn": f"{a}", "devanagari": text, "iast": "", "key": "",
                         "english": re.sub(r"\s+", " ", en), "english_src": "Griffith 1899 (archive.org OCR)" if en else "",
                         "section_sa": " ".join(heads)[:200], "text_src": "Sanskrit Wikisource (Vājasaneyi Saṃhitā)", "uses": uses})
    return rows


TS_EXTRA = {"बर्हिराहरण": "fetching the sacred grass (barhis)", "सांन्नाय्य": "the milk offering (sāṃnāyya)",
            "पात्रप्रोक्षण": "sprinkling the vessels", "हविर्निर्वाप": "pouring out the offering material",
            "वेदि": "preparing the altar (vedi)", "पुरोडाश": "the rice-cake (puroḍāśa)", "यूप": "the sacrificial post",
            "स्रुच": "the offering ladles", "उपांशु": "the Upāṃśu cup", "ग्रह": "the Soma cups (graha)",
            "पत्नीसंयाज": "offerings with the sacrificer's wife", "दीक्षा": "consecration (dīkṣā)", "इष्टका": "altar bricks",
            "उखा": "the fire-pan (ukhā)", "शतरुद्रीय": "the Śatarudrīya (Rudra)", "चमक": "the Camaka", "वसोर्धारा": "the stream of wealth",
            "अश्वमेध": "the horse sacrifice", "राजसूय": "the royal consecration", "वाजपेय": "the Vājapeya", "सौत्रामणी": "the Sautrāmaṇī",
            "काम्येष्टि": "wish-fulfilling offerings", "काम्यपशु": "wish-fulfilling animal offerings", "प्रायश्चित्त": "expiations"}


def ts_records():
    rows = []
    for kanda, npr in {1: 8, 2: 6, 3: 5, 4: 7, 5: 7, 6: 6, 7: 5}.items():
        for pr in range(1, npr + 1):
            p = os.path.join(WS, f"ts{kanda}_{pr}.txt")
            if not os.path.exists(p):
                continue
            body = poem(open(p, encoding="utf-8").read())
            anu, head, buf, vno = None, "", [], None

            def flush():
                if anu is None:
                    return
                text = " ".join(buf).strip()
                if not text:
                    return
                n = vno or 1
                cl = classify(head, "sa")
                extra = [en for sa, en in TS_EXTRA.items() if sa in head]
                g = gist(head)
                en_head = "; ".join(dict.fromkeys(([g] if g else []) + extra))
                uses = [{"source": "Taittirīya Saṃhitā section heading (traditional, Sanskrit Wikisource)", "source_books": [2],
                         "how": cl["how"] or [codes.H["yajus"]], "when": cl["when"], "purpose": cl["purpose"] or [codes.P["rite"]],
                         "en": ("Section: " + en_head) if en_head else "", "sa": head, "cites": [f"TS {kanda}.{pr}.{anu}"],
                         "tier": "C", "scope": "section"}] if head else []
                rows.append({"id": f"TS {kanda}.{pr}.{anu}.{n}", "book_no": 2,
                             "book": "Yajurveda — Taittirīya Saṃhitā (Kṛṣṇa)", "group": "Veda",
                             "loc": f"{kanda}.{pr}.{anu}.{n}", "hymn": f"{kanda}.{pr}.{anu}", "devanagari": text,
                             "iast": "", "key": "", "english": "", "english_src": "", "section_sa": head,
                             "text_src": "Sanskrit Wikisource (Taittirīya Saṃhitā)", "uses": uses})

            for line in body.split("\n"):
                s = line.strip()
                if not s:
                    continue
                m = re.match(r"^(\d+)\.(\d+)\.(\d+)\s*अनुवाक[ः]?\s*\d*\s*(.*)$", s)
                if m:
                    flush(); buf = []
                    anu, head, vno = int(m.group(3)), m.group(4).strip(), None
                    continue
                mv = re.match(r"^VERSE:\s*(\d+)\s*(.*)$", s)
                if mv:
                    flush(); buf = []
                    vno = int(mv.group(1))
                    if mv.group(2):
                        buf.append(mv.group(2))
                    continue
                if anu is not None and not re.match(r"^\d+\.\d+\s+प्रपाठक", s) and "तैत्तिरीय संहिता" not in s:
                    buf.append(s)
            flush()
    return dedupe_ts(rows)


def dedupe_ts(rows):
    """The Wikisource pages carry the text twice (by kaṇḍikā, and again by anuvāka with cross-reference links), so
    units recur, sometimes under the first kaṇḍikā's number.  Clean link markup and stray verse digits; keep the first
    record of each text: a later one is dropped when its opening matches an earlier record, or when it shares an id with
    a near-identical one; a genuinely different text under a used id gets a '~2' suffix."""
    import difflib
    out, seen_pref, by_id = [], set(), {}
    for r in rows:
        t = re.sub(r"(?:तैब्रा|तै\.?ब्रा\.?)?\s*\[https?://\S+\s*[^\]]*\]", " ", r["devanagari"])
        t = re.sub(r"\s+", " ", t).strip()
        mh = re.match(r"^([^\d॥]{3,120}?)\s*\b1\s+(?=\S)", t)
        if mh:  # a section heading in front of verse '1' (the second copy): keep it as the heading, not as text
            if not r.get("section_sa"):
                r["section_sa"] = mh.group(1).strip(" ।")
            t = t[mh.end():]
        t = re.sub(r"^\s*\d+\s+", "", t).strip()
        r["devanagari"] = t
        k = re.sub(r"[\s।॥ꣳ॒॑-]", "", t)[:40]
        if not k or k in seen_pref:
            continue
        prev = by_id.get(r["id"], [])
        if any(difflib.SequenceMatcher(None, t[:300], q[:300]).ratio() > 0.7 for q in prev):
            continue
        seen_pref.add(k)
        if prev:
            r = {**r, "id": f"{r['id']}~{len(prev) + 1}", "loc": f"{r['loc']}~{len(prev) + 1}"}
        by_id.setdefault(r["id"].split("~")[0], []).append(t)
        out.append(r)
    return out


def main():
    vs = vs_records()
    ts = ts_records()
    write_jsonl(os.path.join(DATA, "work/vs_full.jsonl"), vs)
    kp = os.path.join(DATA, "work/ts_keith.json")
    if os.path.exists(kp):
        keith = json.load(open(kp, encoding="utf-8"))
        for r in ts:
            k = ".".join(r["loc"].split(".")[:3])
            if not r.get("english") and keith.get(k):
                r["english"] = keith[k]
                r["english_src"] = f"Keith 1914 (HOS 18–19; public domain; OCR) — translation of the whole anuvāka {k}"
        print("TS units with Keith English:", sum(1 for r in ts if r.get("english")))
    write_jsonl(os.path.join(DATA, "work/ts_full.jsonl"), ts)
    print("VS kandikas", len(vs), "with english", sum(1 for r in vs if r["english"]),
          "| TS kandikas", len(ts), "with section heading", sum(1 for r in ts if r["section_sa"]))


if __name__ == "__main__":
    main()
