"""Epics (books 32 Rāmāyaṇa, 33 Mahābhārata incl. Bhagavad-gītā) -> data/work/epic_full.jsonl + data/work/epic_xuses.json

Root text: GRETIL Mahābhārata and Rāmāyaṇa, Critical Edition (BORI / Baroda; GRETIL CC BY-NC-SA), including the
star (*) passages and Appendix (@) passages that GRETIL carries; the Āditya-hṛdaya (absent from the Critical
Edition) from Sanskrit Wikisource (CC BY-SA).
Passages that are mantras / stotras are listed in notes/epic_passages.tsv with the use and claim stated by the
epic itself (phalaśruti); the whole Bhagavad-gītā (700 verses) is indexed.
English: Bhagavad-gītā — Annie Besant 1896 (public domain, OCR); other passages — compiler's translation where
given in notes/epic_english.tsv.
epic_xuses.json: uses that the epic prescribes for Vedic mantras already indexed (Gāyatrī, Aghamarṣaṇa, Śatarudrīya)."""
import csv
import json
import os
import re
import sys
from collections import OrderedDict, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, DATA, REPO, iast_to_deva, write_jsonl  # noqa: E402
from pratika import deva_to_iast  # noqa: E402
import codes  # noqa: E402

EP = os.path.join(CORPUS, "gretil_zip/x/1_sanskr/2_epic")
WS = os.path.join(CORPUS, "wikisource_sa")
DIG = str.maketrans("०१२३४५६७८९", "0123456789")
MBH_LINE = re.compile(r"^(\d\d),(\d\d\d)\.(\d\d\d)([a-f]?)([*@][0-9A-Za-z_]+)?(?:\t|<>)(.*?)<BR>", re.I)
RAM_LINE = re.compile(r"^(\d)\.(\d\d\d)\.(\d\d\d)([a-f]?)\s+(.*?)<br>", re.I)
SPEAKER = re.compile(r"^\S+(?: \S+)? uvāca$|^[a-zśṣṇāīūṛḥṃ]+ḥ$")
MBH_BOOK, RAM_BOOK = 33, 32
MBH_NAME, RAM_NAME = "Mahābhārata (Critical Edition)", "Vālmīki Rāmāyaṇa"
SRC_MBH = "GRETIL Mahābhārata, Critical Edition (CC BY-NC-SA)"
SRC_RAM = "GRETIL Rāmāyaṇa, Critical Edition (CC BY-NC-SA)"

_cache = {}


def mbh_lines(book):
    if book not in _cache:
        out = []
        for line in open(os.path.join(EP, f"mbh/mbh_{book:02d}_u.htm"), encoding="utf-8"):
            m = MBH_LINE.match(line.strip("\r\n"))
            if not m:
                continue
            ref = line.split("\t")[0].split("<>")[0]
            out.append({"ref": ref, "b": int(m.group(1)), "ch": int(m.group(2)), "v": int(m.group(3)), "pada": m.group(4),
                        "mark": m.group(5) or "", "text": m.group(6).strip()})
        _cache[book] = out
    return _cache[book]


def ram_lines(kanda):
    key = ("R", kanda)
    if key not in _cache:
        out = []
        for line in open(os.path.join(EP, f"ramayana/ram_{kanda:02d}_u.htm"), encoding="utf-8"):
            m = RAM_LINE.match(line.strip("\r\n"))
            if m:
                out.append({"ref": line.split()[0], "b": int(m.group(1)), "ch": int(m.group(2)), "v": int(m.group(3)),
                            "pada": m.group(4), "mark": "", "text": m.group(5).strip()})
        _cache[key] = out
    return _cache[key]


def group_units(lines, prefix):
    """Group lines into verse units. Main text: by verse number. Star/appendix: pairs of half-verse lines."""
    units = OrderedDict()
    speaker = ""
    for L in lines:
        t = L["text"].replace("&nbsp;", " ").strip()
        if not t:
            continue
        if SPEAKER.match(t) and len(t.split()) <= 3:
            speaker = t
            continue
        mk = L["mark"]
        if not mk:
            key = ("m", L["ch"], L["v"])
            rid = f"{prefix} {L['b']}.{L['ch']}.{L['v']}"
            loc = f"{L['b']}.{L['ch']}.{L['v']}"
        else:
            pas, _, ln = mk[1:].partition("_")
            ln = int(ln or 0)
            pair = (ln + 1) // 2
            if mk[0] == "*":
                key = ("s", L["ch"], L["v"], pas, pair)
                rid = f"{prefix} {L['b']}.{L['ch']}.{L['v']}*{int(pas)}.{pair}"
                loc = f"{L['b']}.{L['ch']}.{L['v']} *{int(pas)} l.{2 * pair - 1}–{2 * pair}"
            else:
                pnum = pas.lstrip("0") or "0"
                key = ("a", pas, pair)
                rid = f"{prefix} {L['b']}.App{pnum}.{2 * pair - 1}"
                loc = f"{L['b']} App. I No. {pnum}, l.{2 * pair - 1}–{2 * pair}"
        u = units.setdefault(key, {"id": rid, "loc": loc, "lines": [], "speaker": speaker})
        u["lines"].append(t)
    return list(units.values())


def select(sel):
    """sel: 'MBh:<book>:<regex>' ;; 'Ram:<kanda>:<regex>' ;; 'WSRAM:<file>'"""
    out = []
    for part in sel.split(" ;; "):
        kind, a, rx = (part.split(":", 2) + ["", ""])[:3]
        if kind == "MBh":
            r = re.compile(rx)
            out += group_units([L for L in mbh_lines(int(a)) if r.search(L["ref"])], "MBh")
        elif kind == "Ram":
            r = re.compile(rx)
            out += group_units([L for L in ram_lines(int(a)) if r.search(L["ref"])], "Ram")
        elif kind == "WSRAM":
            t = open(os.path.join(WS, a), encoding="utf-8").read()
            t = t[t.find("<poem>") + 6: t.find("</poem>")]
            for m in re.finditer(r"(.*?)॥\s*([०-९0-9]+)\s*॥?", t, re.S):
                txt = re.sub(r"\s+", " ", m.group(1)).strip(" ।॥")
                txt = re.sub(r"^.*?॥\s*आदित्यहृदयम्\s*॥\s*", "", txt).strip()
                txt = re.sub(r"^\S*फलश्रुतिः\s*॥?\s*", "", txt).strip()
                n = int(m.group(2).translate(DIG))
                out.append({"id": f"RamV 6.107.{n}", "loc": f"6.107.{n} (vulgate)", "lines": [txt + " ॥"], "deva": True,
                            "speaker": ""})
    return out


def use(source, how, when, purpose, tier, en, sa="", gkey="", books=()):
    return {"source": source, "source_books": list(books), "how": codes.expand(how, codes.H) if isinstance(how, str) else how,
            "when": codes.expand(when, codes.W) if isinstance(when, str) else when,
            "purpose": codes.expand(purpose, codes.P) if isinstance(purpose, str) else purpose,
            "en": en, "sa": sa, "cites": [], "tier": tier, "scope": "passage" if gkey else "verse",
            **({"gkey": gkey} if gkey else {})}


PH = re.compile(r"paṭh|japa|japy|japed|japet|japtvā|śṛṇu|kīrtay|smaret|smar|mucy|labhate|āpnoti|avāpnuyāt|bhayaṃ|"
                r"jayāvaha|vijayiṣyasi|nāvasīdati|विजयिष्यसि|जपेन्नित्यम्|नावसीदति|कीर्तयन्")


def english_table():
    p = os.path.join(REPO, "notes/epic_english.tsv")
    if not os.path.exists(p):
        return {}
    return {r["id"]: r["english"] for r in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE) if r.get("english")}


def make_row(u, book_no, book, group_key, name, deity, src):
    if u.get("deva"):
        deva = u["lines"][0]
        iast = deva_to_iast(deva)
    else:
        iast = " / ".join(u["lines"])
        deva = " । ".join(iast_to_deva(x) for x in u["lines"]) + " ॥"
    return {"id": u["id"], "book_no": book_no, "book": book, "group": "Itihāsa", "loc": u["loc"], "hymn": group_key,
            "hymn_title": name, "name": name, "devanagari": deva, "iast": iast, "english": "", "english_src": "",
            "deity": deity, "speaker": u.get("speaker", ""), "text_src": src, "uses": []}


def build_gita(EN):
    besant = json.load(open(os.path.join(DATA, "work/bhg_besant.json"), encoding="utf-8"))
    rows = []
    lines = [L for L in mbh_lines(6) if 23 <= L["ch"] <= 40 and not L["mark"]]
    for u in group_units(lines, "MBh"):
        b, ch, v = map(int, u["id"].split(" ")[1].split("."))
        c = ch - 22
        r = make_row(u, MBH_BOOK, "Bhagavad-gītā (Mahābhārata 6.23–40)", "BhG", "Bhagavad-gītā", "Kṛṣṇa (Bhagavān)", SRC_MBH)
        r["id"], r["loc"] = f"BhG {c}.{v}", f"{c}.{v} (MBh 6.{ch}.{v})"
        r["hymn_title"] = f"Bhagavad-gītā, chapter {c}"
        r["name"] = ""
        if f"BhG {c}.{v}" in EN:
            r["english"], r["english_src"] = EN[f"BhG {c}.{v}"], "compiler's translation"
        elif f"{c}.{v}" in besant:
            r["english"], r["english_src"] = besant[f"{c}.{v}"], "Annie Besant 1896 (public domain; OCR)"
        r["uses"].append(use("Bhagavad-gītā 18.68–71 (its own phalaśruti)", "study,stotra", "svadhyaya,kamya",
                             "liberation,knowledge,worship,heaven", "A",
                             "Whoever teaches this supreme secret to devotees shall come to Me without doubt; whoever studies "
                             "this dialogue worships Me with the sacrifice of knowledge; even one who only hears it with faith "
                             "and without envy is freed and reaches the worlds of the meritorious.",
                             "ya imaṃ paramaṃ guhyaṃ madbhakteṣv abhidhāsyati … adhyeṣyate ca ya imaṃ dharmyaṃ saṃvādam āvayoḥ "
                             "jñānayajñena tenāham iṣṭaḥ syām … śraddhāvān anasūyaś ca śṛṇuyād api yo naraḥ so 'pi muktaḥ",
                             gkey="BhG", books=[33]))
        r["uses"].append(use("Padma Purāṇa, Uttarakhaṇḍa 175–192 (Gītā-māhātmya)", "study,stotra", "svadhyaya,kamya",
                             "liberation,expiation,protection,longevity,heaven", "B",
                             "The Gītā-māhātmya of the Padma Purāṇa tells a story for each of the eighteen chapters: reciting or "
                             "hearing even one chapter frees beings from ghosthood, animal births, hells and curses; the "
                             "glory of the Gītā is 'sin-destroying, holy, purifying, life-giving, heaven-giving, auspicious'.",
                             "ityevaṃ gītāmāhātmyaṃ kathitaṃ pāpanāśanam / puṇyaṃ pavitramāyuṣyaṃ svargyaṃ svastyayanaṃ mahat",
                             gkey="BhG:padma", books=[35]))
        rows.append(r)
    NYASA = {"2.11": "bīja (seed)", "18.66": "śakti and kīlaka (power and lock)", "2.23": "aṅguṣṭha / tarjanī nyāsa (thumbs, index fingers)",
             "2.24": "madhyamā / anāmikā nyāsa (middle, ring fingers)", "11.5": "kaniṣṭhikā / karatala nyāsa (little fingers, palms)"}
    TRAD = {"4.24": ("eat", "mahayajna", "worship,purification", "Recited before meals (offering the food to Brahman)."),
            "15.14": ("eat", "mahayajna", "health,worship", "Recited before meals (the Lord as the digestive fire Vaiśvānara)."),
            "18.78": ("stotra", "kamya", "victory,wealth", "Closing maṅgala verse of Gītā recitation: where Kṛṣṇa and Arjuna are, there are fortune, victory and prosperity.")}
    for r in rows:
        k = r["id"].split(" ")[1]
        if k in NYASA:
            r["uses"].append(use("Gītā-pārāyaṇa nyāsa (traditional; as printed in pārāyaṇa editions — outside the 76 listed books)",
                                 "nyasa,japa", "svadhyaya", "worship,liberation", "C",
                                 f"In the nyāsa before reciting the Gītā (seer Vedavyāsa, metre anuṣṭubh, deity Śrīkṛṣṇa paramātmā) this verse is the {NYASA[k]}."))
        if k in TRAD:
            h, w, p, en = TRAD[k]
            r["uses"].append(use("Traditional practice (outside the 76 listed books)", h, w, p, "C", en))
    return rows


def main():
    EN = english_table()
    table = list(csv.DictReader(open(os.path.join(REPO, "notes/epic_passages.tsv"), encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))
    rows = build_gita(EN)
    seen = {r["id"] for r in rows}
    by_key = OrderedDict()
    for t in table:
        by_key.setdefault(t["key"], []).append(t)
    stats = {}
    for key, ts in by_key.items():
        head = ts[0]
        units = select(head["sel"])
        is_ram = head["sel"].startswith(("Ram:", "WSRAM:"))
        bno, bname = (RAM_BOOK, RAM_NAME) if is_ram else (MBH_BOOK, MBH_NAME)
        src = ("Sanskrit Wikisource (CC BY-SA)" if head["sel"].startswith("WSRAM") else SRC_RAM) if is_ram else SRC_MBH
        prow = []
        for u in units:
            if u["id"] in seen:
                continue
            seen.add(u["id"])
            r = make_row(u, bno, bname, key, head["name"], head["deity"], src)
            if u["id"] in EN:
                r["english"], r["english_src"] = EN[u["id"]], "compiler's translation"
            prow.append(r)
        phala = [r for r in prow if PH.search(r["iast"]) or PH.search(r["devanagari"])]
        sa = " … ".join((r["iast"] or r["devanagari"])[:140] for r in phala[:4])
        for t in ts:
            u = use(f"{bname} — {t['source_ref']}", t["how"], t["when"], t["purpose"], t["tier"], t["use_en"],
                    sa=sa, gkey=f"EPIC:{key}", books=[bno])
            for r in prow:
                r["uses"].append(u)
        rows += prow
        stats[key] = len(prow)
    # ---- verse-specific uses / names
    byid = {r["id"]: r for r in rows}
    for t in csv.DictReader(open(os.path.join(REPO, "notes/epic_verse_uses.tsv"), encoding="utf-8"), delimiter="\t",
                            quoting=csv.QUOTE_NONE):
        r = byid.get(t["id"])
        if not r:
            print("verse use: id not found", t["id"])
            continue
        r["name"] = t["name"]
        r["uses"].append(use(t["source"], t["how"], t["when"], t["purpose"], t["tier"], t["use_en"],
                             sa=(r["iast"] or "")[:200], books=[r["book_no"]]))
    write_jsonl(os.path.join(DATA, "work/epic_full.jsonl"), rows)
    # ---- uses the epic prescribes for Vedic mantras indexed elsewhere
    x = defaultdict(list)
    for rid in ("RV 3.62.10",):
        x[rid].append(use("Mahābhārata 12.189–193 (Jāpaka episode)", "japa", "sandhya,svadhyaya", "liberation,heaven,knowledge", "B",
                          "The reciter (jāpaka) who mutters the Sāvitrī / the saṃhitā with a controlled mind is visited by the "
                          "Mother of the Vedas and reaches the world of Brahman / liberation; the Mahābhārata contrasts it "
                          "with japa done from desire, which leads to hell.", books=[33]))
    for rid in ("RV 10.190.1", "RV 10.190.2", "RV 10.190.3"):
        x[rid].append(use("Mahābhārata 12.148.26; 12.207.13; 13.26.53", "japa,bath", "expiation", "expiation,purification", "B",
                          "Immersed in water, mutter the Aghamarṣaṇa three times: expiation for grave sin (12.148), for a "
                          "seminal emission in a dream (12.207), and at the Kulyā tīrtha (13.26).", books=[33]))
    from mlib import read_jsonl
    for fn, pre in (("vs_full", "VS 16."), ("ts_full", "TS 4.5.")):
        for r in read_jsonl(os.path.join(DATA, "work", fn + ".jsonl")):
            if r["id"].startswith(pre):
                x[r["id"]].append(use("Mahābhārata 7.173.79, 7.173.104", "stotra,japa", "battle,kamya", "victory,worship,longevity", "B",
                                      "Vyāsa tells Arjuna that the supreme Śatarudrīya is laid down in the Veda for Śiva; one who "
                                      "constantly recites the Śatarudrīya obtains his desires when Tryambaka is pleased.",
                                      gkey=f"MBhUse:{pre.strip('.')}", books=[33]))
    json.dump(x, open(os.path.join(DATA, "work/epic_xuses.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("rows", len(rows), "gita", sum(1 for r in rows if r["id"].startswith("BhG")), stats)
    print("with english", sum(1 for r in rows if r["english"]), "xuses", len(x))


if __name__ == "__main__":
    main()
