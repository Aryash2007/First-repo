"""Loaders for the Āgamas / Tantras / mantra compendia (books 52–75) -> lists of verses for build_tantra.py.
Sources: Sanskrit Wikisource (CC BY-SA; Mahānirvāṇa e-text from Muktabodha, CC BY-NC), GRETIL (CC BY-NC-SA)."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS  # noqa: E402
from pratika import deva_to_iast  # noqa: E402
import purana_ws  # noqa: E402

WS = os.path.join(CORPUS, "wikisource_sa")
GP = os.path.join(CORPUS, "gretil_zip/x/1_sanskr/tei/transformations/plaintext")
DIG = str.maketrans("०१२३४५६७८९", "0123456789")


def _verses_numbered(body, ch, title, speaker_rx=r"(?:\S+\s*)?उवाच"):
    out, speaker = [], ""
    body = body.replace("।।", "॥")
    for mm in re.finditer(r"(.*?)॥\s*([०-९0-9]+)\s*॥", body, re.S):
        lines = [l.strip(" ।॥\t") for l in mm.group(1).split("\n") if l.strip(" ।॥\t")]
        keep = []
        for l in lines:
            l = re.sub(r"\(पृ०\s*[०-९0-9]+\)\s*", "", l).strip()
            if not l or l.startswith(("=", "_", "{", "}", "[[", "<")):
                continue
            if re.fullmatch(speaker_rx, l):
                speaker = deva_to_iast(l)
                continue
            keep.append(l)
        if not keep:
            continue
        v = str(int(mm.group(2).translate(DIG)))
        deva = " । ".join(keep) + " ॥"
        out.append({"ref": f"{ch}.{v}", "ch": str(ch), "v": v, "text": deva_to_iast(" / ".join(keep)), "deva": deva,
                    "speaker": speaker, "title": title, "colophon": ""})
    return out


def kularnava():
    p = os.path.join(WS, "tantra_probe/kularnava.txt")
    if not os.path.exists(p):
        return []
    t = open(p, encoding="utf-8").read()
    parts = re.split(r"==\s*(अथ\s*[^=]*?ल्लासः)\s*==", t)
    out = []
    for i in range(1, len(parts) - 1, 2):
        out += _verses_numbered(parts[i + 1], (i + 1) // 2, parts[i].strip())
    return out


def mahanirvana():
    """Root verses only (commentary blocks between underscore rules are skipped). Chapters from the ullāsa headings;
    verse numbers from the text where printed, otherwise counted on from the last printed number."""
    p = os.path.join(WS, "tantra_probe/mahanirvana.txt")
    if not os.path.exists(p):
        return []
    t = open(p, encoding="utf-8").read()
    chaps = re.split(r"\n(\S*ोल्लासः)\s*\n", t)
    out = []
    ch = 0
    for i in range(1, len(chaps) - 1, 2):
        ch += 1
        last = 0
        for b in re.split(r"\n_{8,}\s*\n", chaps[i + 1]):
            lines = [l for l in b.split("\n") if l.strip()]
            if not lines:
                continue
            tabbed = sum(1 for l in lines if l.startswith("\t"))
            avg = sum(len(l) for l in lines) / len(lines)
            if tabbed or avg > 58 or re.search(r"[A-Za-z]{4}", b) or b.lstrip().startswith("इति"):
                continue
            body = b.replace("।।", "॥")
            for mm in re.finditer(r"(.*?)॥\s*([०-९0-9]+)?\s*॥?", body, re.S):
                seg = [re.sub(r"\(पृ०\s*[०-९0-9]+\)\s*", "", l).strip(" ।॥\t") for l in mm.group(1).split("\n")]
                seg = [l for l in seg if l and not re.fullmatch(r"(?:\S+\s*)?उवाच", l) and not re.fullmatch(r"[०-९0-9 ]+", l)]
                if not seg:
                    continue
                n = int(mm.group(2).translate(DIG)) if mm.group(2) else last + 1
                if n <= last:
                    n = last + 1
                last = n
                deva = " । ".join(seg) + " ॥"
                out.append({"ref": f"{ch}.{n}", "ch": str(ch), "v": str(n), "text": deva_to_iast(" / ".join(seg)), "deva": deva,
                            "speaker": "", "title": chaps[i], "colophon": ""})
    return out


def vijnanabhairava():
    p = os.path.join(GP, "sa_vijJAnabhairava.txt")
    if not os.path.exists(p):
        return []
    t = open(p, encoding="utf-8").read()
    t = t[t.find("# Text"):]
    out, speaker = [], ""
    for mm in re.finditer(r"(.*?)\|\|\s*(\d+)\s*\|\|", t, re.S):
        lines = [l.strip(" |") for l in mm.group(1).split("\n") if l.strip(" |")]
        keep = []
        for l in lines:
            if re.fullmatch(r"(?:śrī\s*)?\S+\s+uvāca", l):
                speaker = l
                continue
            if l.startswith("#"):
                continue
            keep.append(l)
        if keep:
            v = mm.group(2)
            out.append({"ref": f"1.{v}", "ch": "1", "v": v, "text": " / ".join(keep), "speaker": speaker,
                        "title": "Vijñāna-bhairava", "colophon": ""})
    return out


def vaikhanasa_mp():
    """Vaikhānasa Mantrapraśna 5–8: each numbered line is a mantra used in worship / rites."""
    p = os.path.join(GP, "sa_vaikhAnasamantraprazna5-8.txt")
    if not os.path.exists(p):
        return []
    out = []
    for line in open(p, encoding="utf-8"):
        m = re.match(r"^(\d+\.\d+\.\d+\.\d+)\s+(.*)$", line.strip())
        if m:
            ref = m.group(1)
            txt = re.sub(r"\[\*\d+\]", "", m.group(2))
            parts = ref.split(".")
            out.append({"ref": ref, "ch": ".".join(parts[:2]), "v": ".".join(parts[2:]), "text": txt, "speaker": "",
                        "title": "Vaikhānasa Mantrapraśna", "colophon": "", "prose_mantra": True})
    return out


def ws_set(dirname):
    return purana_ws.load_set(dirname, lambda p: True)


# key: (book_no, English name, loader)
TEXTS = [
    ("KamikaA", 52, "Kāmika Āgama (pūrvabhāga)", lambda: ws_set("t_kamika")),
    ("VBT", 56, "Vijñāna-bhairava Tantra", vijnanabhairava),
    ("JayS", 57, "Jayākhya Saṃhitā", lambda: ws_set("t_jayakhya")),
    ("AhirS", 58, "Ahirbudhnya Saṃhitā", lambda: ws_set("t_ahirbudhnya")),
    ("SatS", 59, "Sātvata (Sāttvata) Saṃhitā", lambda: ws_set("t_satvata")),
    ("LakT", 60, "Lakṣmī Tantra", lambda: ws_set("t_laksmi")),
    ("VaikhMP", 61, "Vaikhānasa Mantrapraśna 5–8 (Vaikhānasa Āgama tradition)", vaikhanasa_mp),
    ("MNT", 62, "Mahānirvāṇa Tantra", mahanirvana),
    ("KulT", 63, "Kulārṇava Tantra", kularnava),
    ("TantraR", 65, "Tantrarāja Tantra (with commentary, Wikisource)", lambda: ws_set("t_tantraraja")),
    ("TripR", 66, "Tripurā-rahasya (Jñāna-khaṇḍa)", lambda: ws_set("t_tripura")),
    ("MMarn", 73, "Mantra-mahārṇava", lambda: ws_set("t_mmarnava")),
]


def load_all():
    for key, bno, name, fn in TEXTS:
        vs = fn()
        if vs:
            yield key, bno, name, vs


if __name__ == "__main__":
    for key, bno, name, vs in load_all():
        print(f"{key:8s} {len(vs):6d} {vs[0]['ref']} {vs[0]['text'][:50]} … {vs[-1]['ref']}")


ORDN = ["प्रथम", "द्वितीय", "तृतीय", "चतुर्थ", "पञ्चम", "षष्ठ", "सप्तम", "अष्टम", "नवम", "दशम", "एकादश", "द्वादश", "त्रयोदश",
        "चतुर्दश", "पञ्चदश", "षोडश", "सप्तदश", "अष्टादश", "एकोनविंश", "विंश", "एकविंश", "द्वाविंश", "त्रयोविंश", "चतुर्विंश",
        "पञ्चविंश"]
HINDI = re.compile(r"(?:^|\s)(?:है|हैं|होता|होती|होते|करना|करें|करे|करके|के|की|का|में|से|और|यह|इस|उस|भी|लिए|चाहिए|हो|गया|गये|जाता|वाला|अर्थात्‌?)(?=\s|$|।)")


def ocr_root_verses(paths, title, unit="पटल"):
    """Root verses from an OCR'd printed edition with commentary/translation: a verse-metre line pair whose second line
    ends '॥ n ॥', with no Hindi function words and no commentary tell-tales. Chapter from the running headers
    '<ordinal> पटलः' (fuzzy-matched against the ordinals, as OCR garbles them)."""
    import difflib
    out, ch, seen = [], 1, set()
    ords = [o.replace("ञ्च", "ञ्च") for o in ORDN]
    for p in paths:
        if not os.path.exists(p):
            continue
        lines = [l.strip() for l in open(p, encoding="utf-8", errors="replace").read().split("\n")]
        for i in range(1, len(lines)):
            mh = re.match(r"^[\^\s]*(?:अथ\s*)?(\S{2,12}?)ः?\s*" + unit + r"[ःः:]", lines[i])
            if mh and "समाप्त" not in lines[i]:
                w = mh.group(1).rstrip("ः:")
                c = difflib.get_close_matches(w, ords, n=1, cutoff=0.6)
                if c:
                    ch = ords.index(c[0]) + 1
                continue
            m = re.search(r"॥\s*([०-९]{1,3})\s*॥\s*$", lines[i])
            if not m:
                continue
            a, b = lines[i - 1], lines[i][:m.start()].strip(" ।")
            if not (15 <= len(a) <= 90 and 12 <= len(b) <= 90):
                continue
            if HINDI.search(a) or HINDI.search(b) or re.search(r"इत्य(?:र्थ|न्वय)|अर्थः|इति\s*$|[A-Za-z]{3}", a + " " + b):
                continue
            if a.endswith("॥") or re.search(r"[0-9]", a + b):
                continue
            n = int(m.group(1).translate(DIG))
            if n > 170:
                continue  # page numbers / OCR noise
            ref = f"{ch}.{n}"
            if ref in seen:
                continue
            seen.add(ref)
            a = a.strip(" ।")
            deva = f"{a} । {b} ॥"
            out.append({"ref": ref, "ch": str(ch), "v": str(n), "text": deva_to_iast(f"{a} / {b}"), "deva": deva,
                        "speaker": "", "title": f"{title}, paṭala {ch}", "colophon": "", "ocr": True})
    out.sort(key=lambda v: (int(v["ch"]), int(v["v"])))
    return out


def sarada():
    base = os.path.join(CORPUS, "ia/tantra2")
    return ocr_root_verses([os.path.join(base, "sharada-tilaka-tantram-i-sudhakar-malaviya/Sharada Tilaka Tantram I - Sudhakar Malaviya_djvu.txt"),
                            os.path.join(base, "SharadaTilakaTantramIISudhakarMalaviya/Sharada Tilaka Tantram II - Sudhakar Malaviya_djvu.txt")],
                           "Śāradātilaka")


TEXTS.append(("SarT", 71, "Śāradātilaka of Lakṣmaṇa Deśika (root verses from OCR of a printed edition; may contain OCR errors)", sarada))


HEAD = re.compile(r"अथ\s+\S+?(?:ो|\s)?ऽ?(?:ध्यायः|पटलः|उल्लासः|तरङ्गः|प्रकाशः|परिच्छेदः|श्वासः|स्तबकः|अंशः)")


def generic_page(dirname, title):
    """Single-page e-texts (root verses possibly interleaved with commentary). Verse numbers '॥ n ॥', '॥ ch/n ॥',
    '॥ ch-n ॥'; chapters from compound numbers, 'atha … adhyāyaḥ/paṭalaḥ' headings, or restarts of numbering.
    The first occurrence of a verse number is taken as the root verse; long prose blocks (commentary) are skipped."""
    d = os.path.join(WS, dirname)
    files = sorted(f for f in os.listdir(d) if f.endswith(".txt")) if os.path.isdir(d) else []
    out, seen = [], set()
    ch, last, part = 0, 0, 0
    for fn in files:
        t = open(os.path.join(d, fn), encoding="utf-8").read()
        if "॥" not in t and "||" not in t and "।।" not in t:
            continue
        part += 1
        t = re.sub(r"\{\{[^{}]*\}\}|<[^>]+>|\[\[[^\]]*\]\]|'{2,3}", " ", t)
        t = t.replace("||", "॥").replace("।।", "॥").replace("|", "।")
        ch, last = 0, 0
        for mm in re.finditer(r"(.*?)॥\s*((?:[०-९0-9]+[/\-.])?[०-९0-9]+)\s*॥?", t, re.S):
            seg = mm.group(1)
            if HEAD.search(seg):
                ch += 1
                last = 0
            parts = re.split(r"[/\-.]", mm.group(2).translate(DIG))
            if len(parts) == 2:
                c, n = int(parts[0]), int(parts[1])
            else:
                n = int(parts[0])
                if n < last and n <= 2:
                    ch += 1
                ch = max(ch, 1)
                c = ch
            chk = f"{part}.{c}" if part > 1 or len(files) > 1 else str(c)
            last = n
            lines = [l.strip(" ।॥\t") for l in seg.split("\n") if l.strip(" ।॥\t")]
            lines = [l for l in lines if not HEAD.search(l) and not re.fullmatch(r"(?:\S+\s*)?(?:उवाच|-+)", l)
                     and not l.endswith("--") and not l.startswith(("=", "{", "["))]
            if not lines:
                continue
            avg = sum(len(l) for l in lines) / len(lines)
            if avg > 75:
                continue
            ref = f"{chk}.{n}"
            if ref in seen:
                continue
            seen.add(ref)
            lines = lines[-4:]
            deva = " । ".join(lines) + " ॥"
            out.append({"ref": ref, "ch": chk, "v": str(n), "text": deva_to_iast(" / ".join(lines)), "deva": deva,
                        "speaker": "", "title": title, "colophon": ""})
    return out


def _replace(key, entry):
    for i, e in enumerate(TEXTS):
        if e[0] == key:
            TEXTS[i] = entry
            return
    TEXTS.append(entry)


_replace("KamikaA", ("KamikaA", 52, "Kāmika Āgama (pūrvabhāga)", lambda: generic_page("t_kamika", "Kāmika Āgama")))
_replace("TantraR", ("TantraR", 65, "Tantrarāja Tantra (root verses from the edition with the Manoramā commentary)",
                     lambda: generic_page("t_tantraraja", "Tantrarāja")))
_replace("TripR", ("TripR", 66, "Tripurā-rahasya (Jñāna-khaṇḍa)", lambda: generic_page("t_tripura", "Tripurā-rahasya")))
_replace("PurasA", ("PurasA", 0, "Puraścaryārṇava (supplementary mantra compendium, outside the 76-book list)",
                    lambda: generic_page("t_puras", "Puraścaryārṇava")))
_replace("MKaum", ("MKaum", 0, "Mantrakaumudī (supplementary mantra compendium, outside the 76-book list)",
                   lambda: generic_page("t_mkaumudi", "Mantrakaumudī")))


def ocr_inline_verses(path, title, minlen=25):
    """OCR of critical editions that print verses as running text with inline numbers ('… ।११८ ।', '… ॥ १२ ॥').
    Lines with Latin script or Hindi function words are dropped; chapters from '<ordinal> पटलः' headings."""
    import difflib
    if not os.path.exists(path):
        return []
    out, seen, ch = [], set(), 1
    buf = []
    for line in open(path, encoding="utf-8", errors="replace"):
        s = line.strip()
        if not s:
            continue
        mh = re.match(r"^[\^\s]*(?:अथ\s*)?(\S{2,12}?)ः?\s*पटल[ःः:]", s)
        if mh and "समाप्त" not in s:
            c = difflib.get_close_matches(mh.group(1).rstrip("ः:"), ORDN, n=1, cutoff=0.6)
            if c:
                ch = ORDN.index(c[0]) + 1
                buf = []
            continue
        if re.search(r"[A-Za-z]{3}", s) or HINDI.search(s) or len(re.findall(r"[ऀ-ॿ]", s)) < 0.6 * len(s.replace(" ", "")):
            continue
        buf.append(s)
        joined = " ".join(buf)
        parts = re.split(r"[।॥|]\s*([०-९]{1,3})\s*[।॥|]?", joined)
        if len(parts) < 3:
            continue
        for i in range(0, len(parts) - 2, 2):
            txt, num = parts[i].strip(" ।॥|'\"“”"), parts[i + 1]
            n = int(num.translate(DIG))
            if len(txt) < minlen or n > 400:
                continue
            txt = re.split(r"[।॥]", txt)
            txt = " । ".join(x.strip() for x in txt[-4:] if x.strip())
            ref = f"{ch}.{n}"
            if ref in seen:  # numbering restarts inside the chapter (stotras, sub-sections): keep with a suffix
                k = 2
                while f"{ref}~{k}" in seen:
                    k += 1
                ref = f"{ref}~{k}"
            seen.add(ref)
            out.append({"ref": ref, "ch": str(ch), "v": str(n), "text": deva_to_iast(txt.replace(" । ", " / ")), "deva": txt + " ॥",
                        "speaker": "", "title": f"{title}, paṭala {ch}", "colophon": "", "ocr": True})
        buf = [parts[-1]] if parts[-1].strip() else []
    out.sort(key=lambda v: (int(v["ch"]), int(v["v"])))
    return out


_AG = os.path.join(CORPUS, "ia/agama")
_replace("AjitaA", ("AjitaA", 54, "Ajita Āgama, vol. I (OCR of the IFP critical edition; mantra-rule verses only; may contain OCR errors)",
                    lambda: ocr_inline_verses(os.path.join(_AG, "AjitagamaVolIN.R.Bhatt/Ajitagama Vol I - N.R. Bhatt_djvu.txt"), "Ajita Āgama")))
_replace("KaranaA", ("KaranaA", 53, "Kāraṇa Āgama (OCR of a printed edition; mantra-rule verses only; may contain OCR errors)",
                     lambda: ocr_inline_verses(os.path.join(_AG, "juje-karanagama-ed.-ram-chandra-pandey/Karanagama - Ed. Ram Chandra Pandey_djvu.txt"), "Kāraṇa Āgama")))


def mantramahodadhi():
    p = os.path.join(CORPUS, "ia/tantra3/unas-mantra-mahodadhi-mahidhar-trans.-by-sudhakar-malav/"
                     "Mantra Mahodadhi - Mahidhar - Trans. by Sudhakar Malaviya_djvu.txt")
    return ocr_root_verses([p], "Mantra-mahodadhi", unit="तरङ्ग")


_replace("MMD", ("MMD", 72, "Mantra-mahodadhi of Mahīdhara (root verses from OCR of a printed edition; may contain OCR errors)",
                 mantramahodadhi))


ORDN_EXT = ORDN + ["षड्विंश", "सप्तविंश", "अष्टाविंश", "एकोनत्रिंश", "त्रिंश", "एकत्रिंश", "द्वात्रिंश", "त्रयस्त्रिंश",
                   "चतुस्त्रिंश", "पञ्चत्रिंश", "षट्त्रिंश", "सप्तत्रिंश", "अष्टात्रिंश", "एकोनचत्वारिंश", "चत्वारिंश",
                   "एकचत्वारिंश", "द्विचत्वारिंश", "त्रिचत्वारिंश", "चतुश्चत्वारिंश", "पञ्चचत्वारिंश", "षट्चत्वारिंश",
                   "सप्तचत्वारिंश", "अष्टचत्वारिंश", "एकोनपञ्चाश", "पञ्चाश", "एकपञ्चाश", "द्विपञ्चाश", "त्रिपञ्चाश",
                   "चतुःपञ्चाश", "पञ्चपञ्चाश", "षट्पञ्चाश", "सप्तपञ्चाश", "अष्टपञ्चाश", "एकोनषष्टितम", "षष्टितम",
                   "एकषष्टितम", "द्विषष्टितम", "त्रिषष्टितम", "चतुःषष्टितम", "पञ्चषष्टितम", "षट्षष्टितम"]


def rudrayamala():
    """Rudrayāmala, Uttaratantra (ed. R. P. Tripathi, 2 parts; OCR). Chapters from '<ordinal> पटलः' headings with
    ordinals up to 66 (strict fuzzy match)."""
    import difflib
    base = os.path.join(CORPUS, "ia/tantra4")
    parts = ["QjOF_rudrayamalam-uttar-tantra-part-1-of-madan-mishra-by-ram-prasad-tripathi-sampurna",
             "RudrayamalamUttaraTantramIIRamPrasadTripathi"]
    global ORDN
    saved = ORDN
    out = []
    try:
        ORDN = ORDN_EXT
        for d in parts:
            dd = os.path.join(base, d)
            if not os.path.isdir(dd):
                continue
            f = os.path.join(dd, [x for x in os.listdir(dd) if x.endswith(".txt")][0])
            out += ocr_inline_verses(f, "Rudrayāmala (Uttaratantra)")
    finally:
        ORDN = saved
    res, seen = [], set()
    for v in out:
        while v["ref"] in seen:
            v = {**v, "ref": v["ref"] + "'"}
        seen.add(v["ref"])
        res.append(v)
    return res


_replace("RudY", ("RudY", 64, "Rudrayāmala, Uttaratantra (OCR of R. P. Tripathi's edition; may contain OCR errors)", rudrayamala))
