"""Generic GRETIL Purāṇa parser -> list of verses [{ref, ch, v, text, speaker, chapter_title}]
Handles the reference styles found in GRETIL Purāṇa files:
  'text // BrP_13.9 //'  'text // LiP_1,20.2 //'  'text //AP_14.024cd/'  'BhP_08.24.001/1 text'  'text // ŚivP_7.1,19.3cd/'"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS  # noqa: E402

PUR = os.path.join(CORPUS, "gretil_zip/x/1_sanskr/3_purana")

# key: (book_no, English name, [files], id prefix)
GRETIL_PURANAS = {
    "BrahmaP": (34, "Brahma Purāṇa", ["brahmap/brahmpau.htm"]),
    "ViP": (36, "Viṣṇu Purāṇa (Critical Edition)", ["vipce_au.htm"]),
    "SivP": (37, "Śiva Purāṇa (Vidyeśvara & Vāyavīya saṃhitās)", ["sivap1_u.htm", "sivap7_u.htm"]),
    "BhP": (38, "Bhāgavata Purāṇa", [f"bhagp/bhp_{i:02d}u.htm" for i in range(1, 13)]),
    "NarP": (39, "Nārada Purāṇa", ["nardp1_u.htm", "nardp2_u.htm"]),
    "MarkP": (40, "Mārkaṇḍeya Purāṇa (incl. Devī-māhātmya)", ["mkp1-93u.htm"]),
    "AgniP": (41, "Agni Purāṇa", ["agp_bi_u.htm"]),
    "LiP": (44, "Liṅga Purāṇa", ["lip_1_au.htm", "lip_2__u.htm"]),
    "SkP": (46, "Skanda Purāṇa (Adhy. 1–31 & Revākhaṇḍa)", ["skp031au.htm", "skprevku.htm"]),
    "VamP": (47, "Vāmana Purāṇa", ["vamp__u.htm"]),
    "KurmP": (48, "Kūrma Purāṇa", ["kurmp1_u.htm", "kurmp2_u.htm"]),
    "MatsP": (49, "Matsya Purāṇa (Adhy. 1–176)", ["mtp176au.htm"]),
    "GarP": (50, "Garuḍa Purāṇa", ["garup1_u.htm", "garup2_u.htm", "garup3_u.htm"]),
    "BndP": (51, "Brahmāṇḍa Purāṇa", ["brndp1_u.htm", "brndp2_u.htm", "brndp3_u.htm"]),
}

TRAIL = re.compile(r"/{1,2}\s*([A-ZŚ][A-Za-zāūīŚṛ]*_[0-9A-Za-z,\.]+?)(ab|cd|ef|a|b|c|d)?\s*/{1,2}\s*$")
LEAD = re.compile(r"^(BhP_\d\d\.\d\d\.\d\d\d)/(\d)\s+(.*)$")
SPEAKER = re.compile(r"^\S+(?:\s\S+)?\s+uvāca\s*$")
COLO = re.compile(r"^(?::ś\s*)?(?:iti|ity|atha)\s.*(?:dhyāy|sargaḥ|paṭalaḥ)", re.I)


NOTE_LINE = re.compile(r"^\s*:n\b|^\s*\d+\s.*?(?:\b(?:ka|kha|ga|gha|ṅa|ca|cha|ja|jha|ña|ṭa|ṭha|ḍa)\.\.|cihnitapustaka)")


def clean(s):
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"\(\d+\)|:p\s*\d+\s*/?", "", s)
    s = s.replace("&nbsp;", " ").replace("$", " ").replace("&", " ").replace("%", " ")
    return re.sub(r"\s+", " ", s).strip(" /|")


def norm_ref(r):
    pre, _, nums = r.partition("_")
    nums = nums.replace(",", ".").strip(".")
    parts = [p for p in nums.split(".") if p]
    parts = [str(int(p)) if p.isdigit() else p for p in parts]
    out = ".".join(parts)
    return "Rev." + out if pre == "RKS" else out


def parse_file(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    t = t.replace("\r", "")
    out, buf, speaker, title = [], [], "", ""
    started = False
    for raw in t.split("\n"):
        line = raw.strip()
        if not line:
            continue
        m = LEAD.match(re.sub(r"<[^>]+>", "", line))
        if m:
            started = True
            ref = norm_ref(m.group(1))
            txt = clean(m.group(3))
            if SPEAKER.match(txt):
                speaker = txt
                continue
            if out and out[-1]["ref"] == ref:
                out[-1]["text"] += " / " + txt
            else:
                out.append({"ref": ref, "text": txt, "speaker": speaker, "title": title})
            continue
        plain = re.sub(r"<[^>]+>", "", line).strip()
        if NOTE_LINE.search(plain) and not TRAIL.search(plain):
            continue
        m = TRAIL.search(plain)
        if m:
            started = True
            body = clean(plain[:m.start()])
            if body:
                buf.append(body)
            ref = norm_ref(m.group(1))
            txt = " / ".join(buf)
            buf = []
            if out and out[-1]["ref"] == ref:
                out[-1]["text"] += " / " + txt
            else:
                out.append({"ref": ref, "text": txt, "speaker": speaker, "title": title})
            continue
        if not started:
            continue
        if NOTE_LINE.search(plain):
            continue  # editorial variant-reading notes (Agni Purāṇa)
        c = clean(plain)
        if not c or c.startswith("http"):
            continue
        if SPEAKER.match(c):
            speaker = c
            continue
        if COLO.match(c):
            title = c
            if out:
                out[-1]["colophon"] = c
            buf = []
            continue
        buf.append(c)
    return out


def load(key):
    bno, name, files = GRETIL_PURANAS[key]
    verses = []
    for f in files:
        p = os.path.join(PUR, f)
        if os.path.exists(p):
            verses += parse_file(p)
    for v in verses:
        parts = v["ref"].split(".")
        v["ch"] = ".".join(parts[:-1])
        v["v"] = parts[-1]
    return verses


if __name__ == "__main__":
    for k in GRETIL_PURANAS:
        vs = load(k)
        chs = len({v["ch"] for v in vs})
        colo = sum(1 for v in vs if v.get("colophon"))
        print(f"{k:7s} verses {len(vs):6d} chapters {chs:5d} colophons {colo:5d} | {vs[0]['ref'] if vs else ''} {vs[0]['text'][:60] if vs else ''}")
