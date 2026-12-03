"""Ṛgveda-Khilāni (Scheftelowitz ed., GRETIL, CC BY-NC-SA 4.0) -> data/work/rvkh_full.jsonl
English: compiler's own translation for the Śrī Sūkta (marked); hymn titles for the khilas used in rites."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, DATA, iast_to_deva, norm_iast, write_jsonl  # noqa: E402
import pratika  # noqa: E402

F = os.path.join(CORPUS, "gretil_zip/x/1_sanskr/tei/transformations/plaintext/sa_RgvedakhilAni.txt")

SRI_EN = {
    1: "Bring to me, O Jātavedas, Lakṣmī — golden-hued, like a doe, wearing garlands of gold and silver, radiant as the moon, made of gold.",
    2: "Bring to me, O Jātavedas, that Lakṣmī who never departs, through whom I may gain gold, cattle, horses and people.",
    3: "I invoke the goddess Śrī, with horses before her and chariots in her midst, delighting in the trumpeting of elephants: may the goddess Śrī be gracious to me.",
    4: "I invoke here Śrī — smiling, encased in gold, moist (with compassion), blazing, content and giving content, seated on the lotus, lotus-coloured.",
    5: "I take refuge in Śrī — moon-like, shining, blazing with fame, worshipped by the gods in the world, generous, rimmed with lotuses: may misfortune (Alakṣmī) perish for me; I choose you.",
    6: "O sun-coloured one, from your austerity was born your tree, the bilva, lord of the forest: may its fruits, by austerity, drive away misfortunes within and without.",
    7: "May the friend of the gods (Kubera) come to me with fame and the jewel; I am born in this realm — may he grant me fame and increase.",
    8: "I destroy Alakṣmī, the elder sister, the dirt of hunger and thirst: drive out from my house all non-prosperity and failure.",
    9: "I invoke here Śrī — whose doorway is fragrance, unassailable, ever-nourished, rich in cattle, queen of all beings.",
    10: "May we obtain the wish of the mind, its intention, and truth of speech; may the beauty of cattle and of food, prosperity and fame dwell in me.",
    11: "Through Kardama (Śrī's son) she has offspring: O Kardama, dwell in me; make Śrī, the mother garlanded with lotuses, dwell in my family.",
    12: "May the waters bring forth gentle things; O Ciklīta (Śrī's son), dwell in my house, and make the divine mother Śrī dwell in my house.",
    13: "Bring to me, O Jātavedas, Lakṣmī — moist, born of the lotus-pool, nourishing, tawny, garlanded with lotuses, sun-like, golden.",
    14: "Bring to me, O Jātavedas, Lakṣmī — moist, of the lotus-pool, a support (like a staff), fair, garlanded with gold, moon-like, golden.",
    15: "Bring to me, O Jātavedas, that Lakṣmī who never departs, through whom I may gain abundant gold, cattle, servants, horses and people.",
    26: "Lakṣmī Gāyatrī: May we know Mahālakṣmī; may we meditate on the consort of Viṣṇu; may Lakṣmī inspire us.",
}
TITLES = {
    (2, 6): "Śrī Sūkta (hymn to Śrī-Lakṣmī, for prosperity)",
    (4, 5): "Pratyaṅgirā hymn (against sorcery, 'yāṃ kalpayanti')",
    (4, 6): "Dākṣāyaṇa hymn (gold amulet for long life)",
    (4, 8): "Medhā Sūkta (for intelligence)",
    (4, 11): "Śivasaṅkalpa (may my mind be of auspicious resolve)",
    (4, 13): "Nejameṣa (for conception)",
}


def main():
    t = open(F, encoding="utf-8").read()
    t = t[t.find("# Text"):]
    rows = []
    buf = []
    for line in t.split("\n"):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        m = re.search(r"RvKh_(\d+),(\d+)\.(\d+)\s*$", s)
        body = re.sub(r"RvKh_[\d,\.]+\s*$", "", s)
        buf.append(body)
        if m:
            a, h, v = int(m.group(1)), int(m.group(2)), int(m.group(3))
            txt = " ".join(buf)
            buf = []
            txt = re.sub(r"\(\s*\.?\s*p\.\s*\d+\s*\.?\s*\)", " ", txt)
            txt = re.sub(r"<[^>]*>|//\d*|\.\s*\|", " ", txt).replace(".", " ").replace("/", " | ")
            iast = re.sub(r"\s+", " ", txt).strip(" |") + " ||"
            en, src = "", ""
            if (a, h) == (2, 6) and v in SRI_EN:
                en, src = SRI_EN[v], "compiler's translation"
            rows.append({"id": f"RVKh {a}.{h}.{v}", "book_no": 1, "book": "Rigveda Samhita — Khila (appendix)",
                         "group": "Veda", "loc": f"{a}.{h}.{v}", "hymn": f"Kh {a}.{h}", "devanagari": iast_to_deva(iast),
                         "iast": iast, "key": norm_iast(iast), "english": en, "english_src": src,
                         "hymn_title": TITLES.get((a, h), ""),
                         "text_src": "Ṛgveda-Khilāni, ed. Scheftelowitz (via GRETIL, CC BY-NC-SA 4.0)", "uses": []})
    # attach Ṛgvidhāna khila uses (resolved by pratīka)
    kh = json.load(open(os.path.join(DATA, "work/rv_khila_uses.json"), encoding="utf-8"))
    for prat, use in kh:
        f = pratika.flat(prat.replace("ṃ", "m"))
        hits = [r for r in rows if pratika.flat(pratika.sandhi_join(r["iast"])).startswith(f[:12]) or pratika.flat(r["iast"]).startswith(f[:12])] if prat != "mahānāmnī" else []
        if not hits:
            continue
        r0 = hits[0]
        hymn = r0["hymn"]
        whole = "sūkta" in use["en"].lower() or "hymn" in use["en"].lower() or (prat.startswith("hiraṇya"))
        for r in rows:
            if (whole and r["hymn"] == hymn) or r is r0:
                r["uses"].append(dict(use, scope="hymn" if whole else "verse"))
    write_jsonl(os.path.join(DATA, "work/rvkh_full.jsonl"), rows)
    print("khila verses", len(rows), "with english", sum(1 for r in rows if r["english"]), "with uses", sum(1 for r in rows if r["uses"]))


if __name__ == "__main__":
    main()
