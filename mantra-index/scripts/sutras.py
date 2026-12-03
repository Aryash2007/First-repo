"""Load ritual sūtra / brāhmaṇa texts (GRETIL dotted plaintext or TITUS jsonl) into a uniform list of
{text_key, ref, section, iast} rows."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS  # noqa: E402

GP = os.path.join(CORPUS, "gretil_zip/x/1_sanskr/tei/transformations/plaintext")

GRETIL = {  # key: (file, marker-regex with group(1)=ref, position of text relative to marker, label)
    "AsvGS": ("sa_AzvalAyanagRhyasUtra.txt", r"\(AsvGS_([\d\.\-,]+)\)", "after", "Āśvalāyana Gṛhyasūtra"),
    "AsvSS": ("sa_AzvalAyanazrautasUtra.txt", r"\(AsvSS_([\d\.\-,]+)\)", "after", "Āśvalāyana Śrautasūtra"),
    "SankhGS": ("sa_zAGkhAyanagRhyasUtra.txt", r"śgs_([\d\.]+):", "before", "Śāṅkhāyana Gṛhyasūtra"),
    "SankhSS": ("sa_zAGkhAyanazrautasUtra.txt", r"śśs_([\d\.]+):?", "before", "Śāṅkhāyana Śrautasūtra"),
    "KausS": ("sa_kauzikasUtra.txt", r"\(kauśs_([\d,\.\[\]]+)\)", "before", "Kauśika Sūtra"),
    "VaitS": ("sa_vaitAnazrautasUtra-vaitAnasUtra.txt", r"<(\d+\.\d+\.\d+)>", "before", "Vaitāna Sūtra"),
    "KB": ("sa_kauSItakibrAhmaNa.txt", r"\(KB_([\d,\.]+)\)", "after", "Kauṣītaki Brāhmaṇa"),
    "SankhA": ("sa_zaGkhAyana-AraNyaka.txt", r"(?m)^śā (\d+,\d+)", "before", "Śāṅkhāyana Āraṇyaka"),
    "GB": ("sa_gopathabrAhmaNa.txt", r"\(gbr_([\d,\.]+[a-z]?)\)", "before", "Gopatha Brāhmaṇa"),
    "PB": ("sa_paJcaviMzabrAhmaNa.txt", r"\(pb ([\d\.]+)\)", "before", "Pañcaviṃśa Brāhmaṇa"),
    "ApGS": ("sa_ApastambagRhyasUtra-comm.txt", r"//\s*āpgs_([\d\.]+)\s*//", "line", "Āpastamba Gṛhyasūtra"),
    "RgV": ("sa_RgvidhAna.txt", r"RgV_([\d\.,]+)", "after", "Ṛgvidhāna"),
}

TITUS = {  # key: (label-of-section-levels, label)
    "pargs": "Pāraskara Gṛhyasūtra", "gobhgs": "Gobhila Gṛhyasūtra", "khadgs": "Khādira Gṛhyasūtra",
    "apgs": "Āpastamba Gṛhyasūtra", "baudhgs": "Baudhāyana Gṛhyasūtra", "katyss": "Kātyāyana Śrautasūtra",
    "apss": "Āpastamba Śrautasūtra", "baudhss": "Baudhāyana Śrautasūtra", "ab": "Aitareya Brāhmaṇa",
    "aa": "Aitareya Āraṇyaka", "tb": "Taittirīya Brāhmaṇa", "ta": "Taittirīya Āraṇyaka", "sbm": "Śatapatha Brāhmaṇa",
    "vaikhgs": "Vaikhānasa Gṛhyasūtra", "manb": "Mantra-Brāhmaṇa",
}


def load_gretil(key):
    fn, refre, pos, label = GRETIL[key]
    p = os.path.join(GP, fn)
    if not os.path.exists(p):
        return []
    t = open(p, encoding="utf-8").read()
    i = t.find("# Text")
    t = t[i + 6:] if i >= 0 else t
    rows = []
    if pos == "line":
        for line in t.split("\n"):
            m = re.search(refre, line)
            if m:
                body = re.sub(refre, "", line)
                rows.append((m.group(1), body))
    else:
        ms = list(re.finditer(refre, t))
        for k, m in enumerate(ms):
            if pos == "before":
                body = t[m.end(): ms[k + 1].start() if k + 1 < len(ms) else len(t)]
            else:
                body = t[ms[k - 1].end() if k else 0: m.start()]
            rows.append((m.group(1), body))
    out = []
    for ref, body in rows:
        txt = body.replace(".", " ").replace("/", " ").replace(":", " ").replace("|", " ")
        txt = re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", txt) if key != "VaitS" else txt
        txt = re.sub(r"\s+", " ", txt).strip()
        if not txt:
            continue
        if key == "KausS":
            mm = re.match(r"(\d+),(\d+)(?:\[(\d+)\])?\.(\d+)", ref)
            if mm:
                ref = f"{mm.group(3) or mm.group(2)}.{mm.group(4)}"
        ref = ref.replace(",", ".")
        parts = re.split(r"[\.\-]", ref)
        sec = ".".join(parts[:-1]) if len(parts) > 1 else ref
        out.append({"text_key": key, "label": label, "ref": ref, "section": sec, "iast": txt})
    return out


def load_titus(key):
    p = os.path.join(CORPUS, "titus", key + ".jsonl")
    if not os.path.exists(p):
        return []
    rows = []
    carry = {}
    META = ("Texts", "Veda", "Text collection", "Text", "Sentence", "Verse", "Line")
    for l in open(p, encoding="utf-8"):
        r = json.loads(l)
        lab = r["labels"]
        keys = [k for k in lab if k not in META and re.match(r"^[0-9]", lab[k])]
        # a change at a higher level resets the lower ones
        for k in keys:
            if carry.get(k) != lab[k]:
                ks = list(carry)
                if k in ks:
                    for kk in ks[ks.index(k) + 1:]:
                        carry.pop(kk, None)
            carry[k] = lab[k]
        levels = list(carry.values())
        last = lab.get("Sentence") or lab.get("Verse") or lab.get("Line") or ""
        ref = ".".join(levels + ([last] if last else []))
        txt = re.sub(r"\\\d+\\", " ", r["text"]).replace("\\", " ")
        rows.append({"text_key": key, "label": TITUS[key], "ref": ref, "section": ".".join(levels),
                     "iast": re.sub(r"\s+", " ", txt).strip()})
    return rows


def load_svb():
    """Sāmavidhāna Brāhmaṇa from Sanskrit Wikisource (3 prapāṭhakas)."""
    from pratika import deva_to_iast
    rows = []
    for pr in (1, 2, 3):
        p = os.path.join(CORPUS, "wikisource_sa/sv", f"svb_{pr}.txt")
        if not os.path.exists(p):
            continue
        t = re.sub(r"<[^>]+>|\[https?://\S+\s*([^\]]*)\]", r"\1", open(p, encoding="utf-8").read())
        t = t.translate(str.maketrans("०१२३४५६७८९", "0123456789"))
        for sec in re.split(r"(?m)^\s*(?=\d+\.\d+\s)", t):
            m = re.match(r"\s*(\d+\.\d+)\s", sec)
            if not m:
                continue
            for sm in re.finditer(r"(.*?)॥\s*(\d+)\s*॥", sec[m.end():], re.S):
                deva = re.sub(r"\s+", " ", sm.group(1)).strip()
                if deva:
                    rows.append({"text_key": "SVB", "label": "Sāmavidhāna Brāhmaṇa", "ref": f"{m.group(1)}.{sm.group(2)}",
                                 "section": m.group(1), "iast": deva_to_iast(deva), "deva": deva})
    return rows


def load(key):
    if key == "SVB":
        return load_svb()
    return load_gretil(key) if key in GRETIL else load_titus(key)


if __name__ == "__main__":
    key = sys.argv[1]
    rows = load(key)
    print(key, len(rows))
    seen = set()
    for r in rows:
        if r["section"] not in seen:
            seen.add(r["section"])
            print(r["section"], "|", r["iast"][:150])
