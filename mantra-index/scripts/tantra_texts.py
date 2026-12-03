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


def ocr_root_verses(paths, title, unit="पटल", maxch=999):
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
                if c and ords.index(c[0]) + 1 <= maxch:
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


def prapancasara():
    """Prapañcasāra (Works of Śaṅkarācārya vols 19–20, Vani Vilas 1910; OCR). Paṭala ordinals up to 36."""
    import glob
    global ORDN
    saved = ORDN
    try:
        ORDN = ORDN_EXT
        fs = sorted(glob.glob(os.path.join(CORPUS, "ia/tantra2/wg107[45]/*.txt")))
        return ocr_root_verses(fs, "Prapañcasāra", maxch=36)
    finally:
        ORDN = saved


_replace("PrapS", ("PrapS", 70, "Prapañcasāra Tantra (OCR of the 1910 Vani Vilas edition; may contain OCR errors)", prapancasara))


RAURAVA_TITLES = {  # from the edition's contents and the chapter colophons (IFP vol. 1, ed. N. R. Bhatt, 1961)
    "V1": "Upodghāta", "V2": "Śivatattvāni", "V3": "Tantrāvatāra", "V4": "Adhvavidhi", "V5": "Mudrālakṣaṇa",
    "V6": "Pañcabrahmakalāvidhi", "V7": "Dhāraṇāvidhi", "V9": "Ātmasaṅkrānti", "V10": "Mantrārthavarṇana",
    "K1": "Mantroddhāravidhi", "K2": "Kalānyāsavidhi", "K3": "Śivapañcākṣaravidhi", "K4": "Japavidhi",
    "K5": "Śaucavidhi", "K6": "Ācamanavidhi", "K7": "Snānavidhi", "K8": "Bhasmasnānavidhi", "K9": "Arcanāṅgavidhi",
    "K10": "Śivārcanāvidhi", "K24": "Navādhikasahasrakalaśasnapanavidhi", "K25": "Pavitrāropaṇavidhi",
    "K26": "Kṛttikādīpāropaṇavidhi", "SP": "Saurapūjāvidhi (appendix)",
}


def raurava():
    """Rauravāgama vol. 1 (IFP 1961; DLI scan, OCR): Vidyāpāda 1–4, Kriyāpāda 1–26, Rauravasūtrasaṃgraha
    Vidyāpāda 4 (42–52)–10, Saurapūjā appendix. Verses are printed one śloka per line.  Chapters: every running head
    ('<pāda> <ordinal> पटलः <page>'), chapter-start heading ('[<ordinal> पटलः]') and colophon ('… <ordinal> पटलः')
    is evidence; OCR garbles ordinals, so within each pāda the heaviest non-decreasing sequence of evidence is kept
    and each verse takes the chapter of the last kept evidence before it."""
    import difflib
    import glob
    fs = glob.glob(os.path.join(CORPUS, "ia/raurava/in.ernet.dli.2015.495924/*.txt"))
    if not fs:
        return []
    L = [l.strip() for l in open(fs[0], encoding="utf-8", errors="replace").read().split("\n")]
    ords = ORDN_EXT[:30]
    alias = {"तुरीय": 4}

    def ordinal(w):
        w = re.sub(r"[^\u0900-\u097f]", "", w).rstrip("ःः:")
        if w in alias:
            return alias[w]
        c = difflib.get_close_matches(w, ords + list(alias), n=1, cutoff=0.5)
        return (alias.get(c[0]) or ords.index(c[0]) + 1) if c else None

    # 1. sections (pāda) and chapter evidence
    sec, secs, ev = None, [], []
    end = len(L)
    for i, l in enumerate(L):
        if i < 840 or not l:
            continue
        if re.search(r"सो?ौ?रपूज.विधिपटल", l):
            end = i
            break
        if re.search(r"इति\s*\S*श्रीमद्रौरवतन्\S*\s*वि\S*पादः", l):
            secs.append((i, "SP"))
            continue
        mp = re.match(r"^[\[\|]?\s*(वि\S{0,4}|क्रि\S{0,4})पाद\S{0,2}ः\s*[\]\|।]*\s*$", l)
        if mp:
            secs.append((i, "K" if mp.group(1).startswith("क्रि") else "V"))
            continue
        mh = re.match(r"^(\S*पा?दे?|\S*पदे?)\s+(\S+?)\s*पट\S*", l) if re.match(r"^(वि|क्रि|विध)", l) else None
        mb = re.match(r"^[\[\|]\s*(\S+?)\s*पट\S*", l) or re.match(r"^(\S+?ः)\s*पट?लः\s*[\]\|।.]*\s*$", l)
        mc = re.search(r"(\S+?)\s*पटल\S*\s*[\]\|।]*\s*$", l) if re.match(r"^\S{0,4}\s?इति", l) else None
        if mh or mb:
            o = ordinal((mh or mb).group(2 if mh else 1))
            if o:
                ev.append((i, o, 1 if mh else 3))
        elif mc:
            o = ordinal(re.sub(r"^.*?(?:न[ा।]ं?म[ाे]?|नमि)(?=\S{3})", "", mc.group(1)))
            if o:
                ev.append((i, o + 1, 3))
    secs.sort()
    chap_at = []  # (line, chapter label) breakpoints
    for k, (s0, pd) in enumerate(secs):
        s1 = secs[k + 1][0] if k + 1 < len(secs) else end
        if pd == "SP":
            chap_at.append((s0, "SP"))
            continue
        e = [x for x in ev if s0 <= x[0] < s1]
        start = 4 if pd == "V" and k > 0 else 1
        e = [x for x in e if x[1] >= start]
        best = [x[2] for x in e]
        prev = [-1] * len(e)
        for j in range(len(e)):
            for q in range(j):
                if e[q][1] <= e[j][1] <= e[q][1] + 4 and best[q] + e[j][2] > best[j]:
                    best[j], prev[j] = best[q] + e[j][2], q
        chap_at.append((s0, f"{pd}{start}"))
        if e:
            j = max(range(len(e)), key=lambda t: best[t])
            keep = []
            while j >= 0:
                keep.append(e[j])
                j = prev[j]
            for i, o, _ in sorted(keep):
                chap_at.append((i, f"{pd}{o}"))
    chap_at.sort()

    # 2. verse lines
    noise = re.compile(r"[°'\"*`^‘’“”{}()<>~+=_$%&#@!?;:,.\[\]/\\A-Za-z0-9€‰¢£©¶§]")
    rows, pend, ci, notes = [], None, 0, False
    for i in range(840, end):
        l = L[i]
        while ci + 1 < len(chap_at) and chap_at[ci + 1][0] <= i:
            ci += 1
        ch = chap_at[ci][1] if chap_at else "V1"
        # page layout: root text, then footnotes (variant readings, parallel passages quoted from other Āgamas);
        # a page head (even pages '<n> रौरवागमः', odd pages '<pāda> <ordinal> पटलः <n>') or a heading starts root text
        if (len(l) < 26 and "वागम" in l) or re.match(r"^(वि|क्रि|विध)\S*\s+\S+\s*पट", l) or re.match(r"^[\[\|]", l):
            notes = False
        elif len(re.findall(r"[A-Za-z]", l)) > 3 or "--" in l or re.match(r"^[0-9०-९]{1,2}\s*\S*\s.*[;:]", l):
            notes = True
        if notes:
            pend = None
            continue
        mr = re.match(r"^\[\s*([०-९]{1,3})\s*-\s*[०-९]{1,3}\s*\S*\]", l)
        if mr:
            rows.append((ch, None, None, int(mr.group(1).translate(DIG))))  # '[42–52 ślokas]': numbering resumes
            continue
        if not l or "पटल" in l or "--" in l or "सूत्रसंग्रह" in l or re.match(r"^\S{0,4}इति", l) \
                or len(re.findall(r"[A-Za-z]", l)) > 3:
            pend = None
            continue
        tail = re.search(r"(॥|।|\|)\s*([०-९]{1,3})?\s*(?:[॥।|]\s*)?$", l)
        if not tail:
            pend = None
            continue
        n = int(tail.group(2).translate(DIG)) if tail.group(2) else None
        body = noise.sub("", l[:tail.start()])
        body = re.sub(r"(?<=\S)[०-९]+|[०-९]+(?=\S)", "", body)
        body = re.sub(r"\s+", " ", body).strip(" ।|")
        dev = sum(1 for c in body if "\u0900" <= c <= "\u097f")
        if not body or dev < 0.85 * len(body.replace(" ", "")):
            pend = None
            continue
        toks = body.split()
        if re.search(r"[\u093e-\u094c]{2}|\s\S?ऽ", body) or sum(len(t) <= 2 for t in toks) > 0.4 * len(toks):
            pend = None  # OCR debris (doubled vowel signs, strings of fragments)
            continue
        parts = re.split(r"\s*[।|]\s*", body)
        if len(parts) == 2 and all(12 <= len(x) <= 85 for x in parts) and (tail.group(1) == "॥" or n is not None):
            rows.append((ch, parts[0], parts[1], n))
            pend = None
        elif len(parts) == 1 and 12 <= len(body) <= 85:
            if tail.group(1) in "।|" and n is None:
                pend = body
            elif pend:
                rows.append((ch, pend, body, n))
                pend = None
        else:
            pend = None

    # 3. numbering: per chapter, the printed verse numbers that form the longest plausible increasing run are anchors;
    #    lines between two anchors take the numbers between them (surplus lines — OCR'd notes — get a '~k' suffix)
    out, seen = [], set()
    groups, order = {}, []
    start = {}
    for c, a, b, n in rows:
        if a is None:
            start[c] = n - 1
            groups.setdefault(c + "@", [])
            order.append(c + "@")
            continue
        g = c + "@" if c + "@" in groups and c in start else c
        if g not in groups:
            groups[g] = []
            order.append(g)
        groups[g].append((a, b, n))
    def variants(n):
        d = str(n)
        out_ = {n}
        for i_ in range(len(d)):
            for x, y in (("5", "7"), ("7", "5"), ("9", "1"), ("1", "9")):
                if d[i_] == x:
                    out_.add(int(d[:i_] + y + d[i_ + 1:]))
            if len(d) == 3:
                out_.add(int(d[:i_] + d[i_ + 1:]))
        return out_

    for g in order:
        rs, c = groups[g], g.rstrip("@")
        base = start.get(c, 0) if g.endswith("@") else 0
        # long unnumbered runs are quoted parallels / lists, not root verses (the edition numbers every verse)
        keep_, run = [True] * len(rs), []
        for k, r in enumerate(rs + [("", "", 0)]):
            if r[2] is None:
                run.append(k)
                continue
            if len(run) >= 12:
                for k0 in run:
                    keep_[k0] = False
            run = []
        rs = [r for r, ok in zip(rs, keep_) if ok]
        # OCR digit confusions (७→५, १↔९, a stray third digit): take the variant that fits the running sequence
        la, since = base, 0
        for k, (a, b, n) in enumerate(rs):
            since += 1
            if n is None:
                continue
            exp = la + since
            cands = [x for x in variants(n) if la < x <= exp + 8]
            if cands:
                n2 = min(cands, key=lambda x: (abs(x - exp), x != n))
                rs[k] = (a, b, n2)
                la, since = n2, 0
        idx = [k for k, r in enumerate(rs) if r[2] is not None and r[2] > base]
        best, prev = {}, {}
        for q, k in enumerate(idx):
            n = rs[k][2]
            best[k], prev[k] = (1 if n - base <= k + 6 else 0), None
            for k0 in idx[:q]:
                n0 = rs[k0][2]
                if n0 < n <= n0 + (k - k0) + 8 and best[k0] + 1 > best[k]:
                    best[k], prev[k] = best[k0] + 1, k0
        anchors = []
        if idx:
            k = max(idx, key=lambda t: (best[t], -t))
            while k is not None:
                anchors.append(k)
                k = prev[k]
        anchors = sorted(anchors)
        nums = [None] * len(rs)
        pts = [(-1, base)] + [(k, rs[k][2]) for k in anchors]
        for (k0, v0), (k1, v1) in zip(pts, pts[1:] + [(len(rs), None)]):
            for t, k in enumerate(range(k0 + 1, k1)):
                v = v0 + 1 + t
                nums[k] = (v, 1) if v1 is None or v < v1 else (v1 - 1 if v1 - 1 > v0 else v0, t - (v1 - v0 - 1) + 2)
            if k1 < len(rs):
                nums[k1] = (v1, 1)
        for (a, b, _), (v, dup) in zip(rs, nums):
            ref = f"{c}.{v}" + (f"~{dup}" if dup > 1 else "")
            while ref in seen:
                dup += 1
                ref = f"{c}.{v}~{dup}"
            seen.add(ref)
            t = RAURAVA_TITLES.get(c, "")
            if c == "SP":
                title = f"Rauravāgama, {t}"
            else:
                title = f"Rauravāgama, {'Vidyāpāda' if c[0] == 'V' else 'Kriyāpāda'} paṭala {c[1:]}" + (f": {t}" if t else "")
            out.append({"ref": ref, "ch": c, "v": str(v), "text": deva_to_iast(f"{a} / {b}"), "deva": f"{a} । {b} ॥",
                        "speaker": "", "title": title, "colophon": "", "ocr": True})
    return out


_replace("RauA", ("RauA", 55, "Rauravāgama, vol. 1 (OCR of the IFP edition, ed. N. R. Bhatt, 1961; may contain OCR errors)", raurava))


def tantrasara():
    """Tantrasāra of Kṛṣṇānanda Āgamavāgīśa (Chowkhamba Sanskrit Series 491, fasc. 1–9, 1938; OCR).  A digest: prose
    rules with mantras given inline, and verses quoted from its sources ('tathā ca …-tantre'), whose printed numbers
    restart with each quotation.  Units: each verse ('… ॥ n ॥') and each prose sentence group (≤ 350 characters);
    numbered in sequence within the pariccheda (from the running heads); sections from the 'atha …' headings."""
    import difflib
    import glob
    fs = glob.glob(os.path.join(CORPUS, "ia/tantrasara/aulj_*/*.txt"))
    if not fs:
        return []
    L = open(fs[0], encoding="utf-8", errors="replace").read().split("\n")
    pords = ["प्रथम", "द्वितीय", "तृतीय", "चतुर्थ"]
    fix = {"vāraniyabhaḥ": "vāraniyamaḥ (weekdays)", "tithinirṇaya āgamapnakalpadume": "tithinirṇayaḥ (lunar days)",
           "nakṣatraniṇuṃyaḥ": "nakṣatranirṇayaḥ (asterisms)", "mālāyāṃ niyama": "mālāyāṃ niyamaḥ (rules of the rosary)",
           "bhūvalipiḥ": "bhūtalipiḥ", "kūhmaicakrapū": "kūrmacakram", "kalāvatīdīkṣāprayogaḥ": "kalāvatī-dīkṣā-prayogaḥ",
           "svalpasavetobhadraḥ": "svalpa-sarvatobhadraḥ", "saṃdhyāprayogaḥ": "sandhyā-prayogaḥ",
           "bhucaneśvarīmantrāḥ": "bhuvaneśvarī-mantrāḥ", "tripuṭāmannāī": "tripuṭā-mantrāḥ", "nityā mattrāḥ": "nityā-mantrāḥ",
           "śūlinīmantrāḥ": "śūlinī-mantrāḥ", "gaṇeśamantrā": "gaṇeśa-mantrāḥ"}
    ch, sec, k = 1, "", 0
    out, buf = [], []

    def flush(force=False):
        nonlocal buf, k
        text = re.sub(r"\s+", " ", " ".join(buf)).strip(" ।|-")
        buf = []
        if sum(1 for c in text if "ऀ" <= c <= "ॿ") < 15:
            return
        k += 1
        deva = text if text.endswith("॥") else text + " ।"
        sx = fix.get(sec, sec)
        out.append({"ref": f"{ch}.{k}", "ch": str(ch), "v": str(k), "text": deva_to_iast(text.replace("॥", "/").replace("।", "/")),
                    "deva": deva, "speaker": "", "title": f"Tantrasāra, pariccheda {ch}" + (f": {sx}" if sx else ""),
                    "colophon": "", "ocr": True})

    for raw in L[168:]:
        l = raw.strip()
        if not l or "Public Domain" in l or "Digitized" in l or "Gangotri" in l:
            continue
        mh = re.match(r"^[\W\d]*(\S{3,9}?)परिच्छेद\S*\s*[।|!)?]*\s*[\d०-९]*", l)
        if mh and len(l) < 45:
            c = difflib.get_close_matches(re.sub(r"[^ऀ-ॿ]", "", mh.group(1)), pords, n=1, cutoff=0.5)
            if c and ch <= pords.index(c[0]) + 1 <= ch + 1:
                if pords.index(c[0]) + 1 > ch:
                    flush()
                    ch, k = pords.index(c[0]) + 1, 0
            continue
        # drop tokens that are Latin (Devanagari misread by the OCR) and stray symbols
        toks = [t for t in l.split() if not re.search(r"[A-Za-z]", t)]
        l = re.sub(r"[|]", "।", " ".join(toks))
        l = re.sub(r"[\\/\[\]{}<>~^*_=+#@$%&'\"`“”‘’()!?;:]", "", l)
        l = re.sub(r"^[\s।\-—]+", "", l).strip()
        if sum(1 for c in l if "ऀ" <= c <= "ॿ") < 4:
            continue
        mt = re.match(r"^अथ\s+(.{3,45}?)[\s\-—–।:]*$", l)
        if mt and "॥" not in l and len(l) < 55 and not re.search(r"व[क्चद]्?[षय]्?य|प्रवक्ष", l) \
                and re.search(r"(?:ः|:|!|ा)\s*[-—–]*\s*[।|]?\s*$|[-—–]{1,2}\s*[।|]?\s*$|ः\s*[-—–]", raw.strip()):
            flush()
            sec = deva_to_iast(re.sub(r"[-—–].*$", "", mt.group(1))).strip(" -").replace("\u200c", "").replace("\u200d", "")
            continue
        mv = re.match(r"^अथ\s+(?:व[क्चद]्?[षय]्?ये|प्रवक्ष्यामि)\s+(.{3,40}?)\s*[।]?\s*$", l)
        if mv and "मन्त्र" in l:
            flush()
            sec = deva_to_iast(mv.group(1)).strip(" -").replace("\u200c", "").replace("\u200d", "")
        buf.append(l)
        if re.search(r"॥\s*[०-९\d]{0,3}\s*॥?\s*$", l):
            flush()
        elif sum(len(x) for x in buf) > 350:
            text = " ".join(buf)
            cut = text.rfind("।", 0, 350)
            if cut > 80:
                buf = [text[:cut + 1]]
                rest = text[cut + 1:]
                flush()
                buf = [rest] if rest.strip() else []
            else:
                flush()
    flush()
    return out


_replace("TSara", ("TSara", 75, "Tantrasāra of Kṛṣṇānanda Āgamavāgīśa (OCR of the Chowkhamba 1938 edition, fasc. 1–9: paricchedas 1–2; may contain OCR errors)", tantrasara))
