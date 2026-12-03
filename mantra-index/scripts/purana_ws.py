"""Purāṇas (or parts) that GRETIL lacks, from Sanskrit Wikisource (CC BY-SA) -> verse lists for build_purana.py.
Chapter pages carry '<poem>' text with verse numbers '॥ n ॥'; the chapter reference is taken from the numbers in
the page title (khaṇḍa / saṃhitā / adhyāya)."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS  # noqa: E402
from pratika import deva_to_iast  # noqa: E402

WS = os.path.join(CORPUS, "wikisource_sa")
DIG = str.maketrans("०१२३४५६७८९", "0123456789")
# dir: (key, book_no, name, root title, keep(ref_parts) -> bool)
SETS = [
    ("p_bvp", "BVP", 43, "Brahmavaivarta Purāṇa", lambda p: True),
    ("p_siva", "SivP", 37, "Śiva Purāṇa (Rudra, Śatarudra, Koṭirudra, Umā, Kailāsa saṃhitās)", lambda p: p and p[0] in (2, 3, 4, 5, 6)),
    ("p_padma", "PadmaP", 35, "Padma Purāṇa", lambda p: True),
    ("p_bhavisya", "BhavP", 42, "Bhaviṣya Purāṇa", lambda p: True),
    ("p_varaha", "VarP", 45, "Varāha Purāṇa", lambda p: True),
    ("p_matsya", "MatsP", 49, "Matsya Purāṇa (Adhy. 177–291)", lambda p: p and p[-1] >= 177),
    ("p_skanda", "SkP", 46, "Skanda Purāṇa (khaṇḍas, Wikisource)", lambda p: True),
]


def ws_verses(text):
    t = re.sub(r"\{\{[^{}]*\}\}", " ", text)
    m = re.findall(r"<poem>(.*?)</poem>", t, re.S)
    body = "\n".join(m) if m else ""
    body = re.sub(r"<[^>]+>|\[\[[^\]]*\]\]|'''|''", " ", body)
    body = body.replace("।।", "॥").replace("||", "॥").replace("|", "।")
    out, speaker = [], ""
    for mm in re.finditer(r"(.*?)॥\s*((?:[०-९0-9]+[./])*[०-९0-9]+)\s*॥", body, re.S):
        seg = mm.group(1)
        lines = [l.strip(" ।॥\t") for l in seg.split("\n") if l.strip(" ।॥\t")]
        txt_lines = []
        for l in lines:
            if re.fullmatch(r"\S+\s*(?:\S+\s*)?उवाच", l):
                speaker = deva_to_iast(l)
                continue
            txt_lines.append(l)
        if not txt_lines:
            continue
        deva = " । ".join(txt_lines) + " ॥"
        out.append({"v": str(int(re.split(r"[./]", mm.group(2))[-1].translate(DIG))), "deva": deva, "text": deva_to_iast(" / ".join(txt_lines)),
                    "speaker": speaker})
    if len(out) < 3:
        # fallback: verse number written straight after the text at the end of a line ('…वर्द्धनाः१।', '…विभुः २।')
        out, buf, speaker = [], [], ""
        for line in body.split("\n"):
            l = line.strip()
            if not l:
                continue
            if re.fullmatch(r"\S+\s*(?:\S+\s*)?उवाच\s*[।॥]?", l):
                speaker = deva_to_iast(l.strip(" ।॥"))
                continue
            m = re.search(r"\s*([०-९]{1,3})\s*[।॥]*\s*$", l)
            if m:
                buf.append(l[:m.start()].strip(" ।॥"))
                txt_lines = [x for x in buf if x]
                buf = []
                if txt_lines:
                    out.append({"v": str(int(m.group(1).translate(DIG))), "deva": " । ".join(txt_lines) + " ॥",
                                "text": deva_to_iast(" / ".join(txt_lines)), "speaker": speaker})
            else:
                buf.append(l.strip(" ।॥"))
                if len(buf) > 4:
                    buf = buf[-4:]
    return out


def title_parts(title):
    rest = title.split("/", 1)[1] if "/" in title else ""
    nums = [int(x.translate(DIG)) for x in re.findall(r"[०-९0-9]+", rest)]
    return nums


def load_set(dirname, keep):
    d = os.path.join(WS, dirname)
    idx = os.path.join(d, "index.tsv")
    if not os.path.exists(idx):
        return []
    verses, seen = [], set()
    for line in open(idx, encoding="utf-8"):
        if "\t" not in line:
            continue
        n, title = line.rstrip("\n").split("\t", 1)
        p = os.path.join(d, n + ".txt")
        if not os.path.exists(p):
            continue
        t = open(p, encoding="utf-8").read()
        if "<poem>" not in t:
            continue
        parts = title_parts(title)
        if not parts or not keep(parts):
            continue
        ch = ".".join(str(x) for x in parts)
        if ch in seen:
            continue
        seen.add(ch)
        sec = title.split("/", 1)[1] if "/" in title else title
        page = []
        for v in ws_verses(t):
            m = re.search(r"(iti\s*śrī\S*.*?(?:dhyāy|'dhyāy)\S*)", v["text"])
            if m:  # chapter colophon ('iti śrī… X nāma … 'dhyāyaḥ'): keep as the chapter's title
                if page:
                    page[-1]["colophon"] = m.group(1)
                body = v["text"][:m.start()].strip(" /")
                if len(body) < 20:
                    continue
                v = {**v, "text": body}
            ref = f"{ch}.{v['v']}"
            page.append({"ref": ref, "ch": ch, "v": v["v"], "text": v["text"], "deva": v["deva"], "speaker": v["speaker"],
                         "title": sec, "colophon": ""})
        verses += page
    return verses


def lalita():
    """Lalitā-sahasranāma (Brahmāṇḍa Purāṇa, Uttarakhaṇḍa, Hayagrīva–Agastya dialogue) from Wikisource."""
    p = os.path.join(WS, "purana_probe/lalita.txt")
    if not os.path.exists(p):
        return []
    t = open(p, encoding="utf-8").read()
    parts = re.split(r"==\s*श्री ललितासहस्रनामस्तोत्रम्\s*==", t)
    pre, main = parts[0], parts[1] if len(parts) > 1 else ""
    out = []

    def slokas(s):
        s = re.sub(r"<[^>]+>|'''|==[^=]*==", " ", s)
        s = s.replace("।।", "॥")
        res = []
        for mm in re.finditer(r"(.*?)॥", s, re.S):
            lines = [l.strip(" ।\t") for l in mm.group(1).split("\n") if l.strip(" ।\t")]
            lines = [l for l in lines if not re.fullmatch(r"(?:\S+\s*)?(?:उवाच|श्री.*नमः)-?", l) and "सहस्रनामस्तोत्रम्" not in l]
            if lines:
                res.append(lines)
        return res
    for i, ls in enumerate(slokas(pre), 1):
        deva = " । ".join(ls) + " ॥"
        out.append({"ref": f"LSN.0.{i}", "ch": "LSN.0", "v": str(i), "text": deva_to_iast(" / ".join(ls)), "deva": deva,
                    "speaker": "", "title": "Lalitā-sahasranāma, pūrvabhāga", "colophon": ""})
    m = re.search(r"न्यासः\s*।।(.*?)।।\s*ध्यानम्\s*।।(.*?)'''", main, re.S)
    body = main
    if m:
        ny = re.sub(r"<[^>]+>", " ", m.group(1)).strip()
        dh = re.sub(r"<[^>]+>", " ", m.group(2)).strip()
        for ref, txt in (("LSN.1.0a", ny), ("LSN.1.0b", dh)):
            txt = re.sub(r"\s+", " ", txt)
            out.append({"ref": ref, "ch": "LSN.1", "v": ref[-2:], "text": deva_to_iast(txt), "deva": txt, "speaker": "",
                        "title": "Lalitā-sahasranāma: nyāsa / dhyāna", "colophon": ""})
        body = main[m.end():]
    body = body.split("इति श्रीब्रह्माण्डपुराणे")[0]
    for i, ls in enumerate(slokas(body), 1):
        deva = " । ".join(ls) + " ॥"
        out.append({"ref": f"LSN.1.{i}", "ch": "LSN.1", "v": str(i), "text": deva_to_iast(" / ".join(ls)), "deva": deva,
                    "speaker": "", "title": "Lalitā-sahasranāma", "colophon": ""})
    return out


def load_all():
    res = []
    ls = lalita()
    if ls:
        res.append(("BndP", 51, "Brahmāṇḍa Purāṇa — Lalitā-sahasranāma (Uttarakhaṇḍa; Sanskrit Wikisource)", ls))
    for dirname, key, bno, name, keep in SETS:
        vs = load_set(dirname, keep)
        if vs:
            res.append((key, bno, name, vs))
    return res


if __name__ == "__main__":
    for key, bno, name, vs in load_all():
        print(key, name, len(vs), vs[0]["ref"], vs[0]["text"][:60], "…", vs[-1]["ref"])
