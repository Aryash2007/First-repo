"""Purāṇas (books 34–51) -> data/work/purana_full.jsonl

Every verse of every available Purāṇa text is scanned for
  (1) explicit mantras — 'oṃ … namaḥ / svāhā / phaṭ …', bīja syllables, dative + namaḥ/svāhā formulas;
  (2) hymns — runs of salutation verses (namaḥ / namas te / namo 'stu / vande …);
  (3) name-litanies (sahasranāma, aṣṭottaraśata, nāmāṣṭaka …), kavacas / pañjaras, chapters titled stotra / stava / stuti;
and the phalaśruti verses that follow them.  Each hit becomes a record (one per verse) with uses read from the
Purāṇa's own fruit statements (phala.py: English phrase + categories + japa counts + strength tier).
Hand annotations (notes/purana_annotations.tsv) name the famous passages and add uses / translations.
Root text: GRETIL (CC BY-NC-SA) plus Sanskrit Wikisource (CC BY-SA) for Purāṇas GRETIL lacks."""
import csv
import json
import os
import re
import sys
from collections import Counter, OrderedDict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import DATA, REPO, iast_to_deva, write_jsonl  # noqa: E402
from vocab import classify  # noqa: E402
import codes  # noqa: E402
import phala  # noqa: E402
import purana_parse as pp  # noqa: E402

NAMAS = re.compile(r"\bnama[ḥs]\b|\bnamo\b|\bnamas\w*|namāmi|praṇamāmi|praṇato 'smi|\bvande\b|vandāmahe|namāmy|namaskurmaḥ|namasyāmi|"
                   r"namo 'stu|namo namaḥ|\bjaya\b|prapadye|prapadyām|śaraṇaṃ (?:vraj|gat|prapad|bhav)|\bīḍe\b|\bīmahe\b|dhīmahi|"
                   r"\bbhaje\b|bhajāmy|bhajāmahe|stumaḥ|stuvīm|stavīm|stuvanti|gṛṇanti|praṇum|praṇatāḥ sma|natāḥ sma|nato 'smi|"
                   r"\bnamat|ārādhay|prasīda|pāhi\b|rakṣa\b|trāhi|pātu\b|avatu\b")
BIJA = re.compile(r"\b(?:hrīṃ|hrīm|śrīṃ|śrīm|klīṃ|klīm|aiṃ|aim|hūṃ|hūm|hrāṃ|hrūṃ|hraiṃ|hrauṃ|hraḥ|phaṭ|krīṃ|strīṃ|glauṃ|gaṃ|kṣrauṃ|"
                  r"blūṃ|sauḥ|vauṣaṭ|kṣmrauṃ|dūṃ|duṃ|hsauḥ|aiṃ|ṭhaḥ|ṭhaṭha|hum|kroṃ|āṃ|ūṃ|bhrūṃ|jūṃ)\b")
OM = re.compile(r"(?:^|[\s/])(?:oṃ|om|ॐ)(?:\s|$)")
FORMULA = re.compile(r"(?:āya|aye|āyai|yai|ebhyaḥ|ābhyaḥ|āyaiḥ)\s+(?:namaḥ|svāhā|vauṣaṭ|vaṣaṭ|svadhā)\b")
NAMELIST = re.compile(r"nāmasahasr|sahasranām|nāmnāṃ sahasr|nāmnām sahasr|aṣṭottaraśat|nāmāṣṭaśat|nāmnām aṣṭaśat|nāmnāṃ śat|śatanām|nāmāṣṭak|dvādaśanām|nāmāṣṭottar|ṣoḍaśanām|nāmāni (?:vakṣyāmi|śṛṇu)")
KAVACA = re.compile(r"kavac|pañjar|vajrapañjar")
KAVACA_NEAR = re.compile(r"kavac|pañjar|varma|rakṣāṃ|rakṣām|rakṣāyai|rakṣārth")  # announcement of a protective hymn
STOTRAW = re.compile(r"stotr|stav|stuti|stuv|aṣṭak|hṛday|gītā|mantr|vidyā|japy")
DEITIES = [
    ("Viṣṇu", r"viṣṇ|hari|nārāyaṇ|vāsudev|keśav|govind|mādhav|janārdan|acyut|puruṣottam|hṛṣīkeś|padmanābh|dāmodar|trivikram|vaikuṇṭh|cakrapāṇ"),
    ("Kṛṣṇa", r"kṛṣṇ|gopāl|nandanandan|yaśodā|vrajeś|rādhikā|rādh"), ("Rāma", r"\brām(?:a|āya|aḥ|eṇa)\b|raghunāth|rāghav|daśarath|sītāpat"),
    ("Nṛsiṃha", r"nṛsiṃh|narasiṃh|nārasiṃh"), ("Śiva", r"śiv|śaṅkar|śaṃkar|rudr|maheś|mahādev|har(?:a|āya)\b|īśān|tryamba|nīlakaṇṭh|pinākin|śūlin|paśupat|umāpat|bhav(?:a|āya)\b|śarv|kapardin|gaṅgādhar|candraśekhar"),
    ("Devī", r"dev(?:i|ī|yai)\b|durg|caṇḍ|ambik|bhavān|pārvat|gaur|kālik|kāli\b|mahāmāy|lalit|tripur|kātyāyan|jagadamb|jagaddhātr|śaktiḥ|umā\b|ume\b"),
    ("Lakṣmī", r"lakṣm|kamal(?:ā|e)\b|padmālay|śrīdev|indir|haripriy"), ("Sarasvatī", r"sarasvat|vāgdev|bhārat(?:ī|i)\b|vāgīśvar|śāradā"),
    ("Gaṇeśa", r"gaṇeś|gaṇapat|vināyak|gajānan|vighneś|lambodar|heramb|ekadant|gaṇādhip"), ("Sūrya", r"sūry|āditya|bhāskar|\brav(?:i|e|aye)\b|savit|divākar|mārtaṇḍ|dinakar|bhānu|vivasvat|aruṇ|tapan"),
    ("Agni", r"\bagn(?:e|aye|iḥ)\b|hutāśan|vahn|pāvak|jātaved|vaiśvānar"), ("Skanda", r"skand|kumār(?:a|āya)\b|guh(?:a|āya)\b|kārttikey|ṣaṇmukh|senān"),
    ("Brahmā", r"brahm(?:an|ā|aṇe)\b|pitāmah|caturmukh|hiraṇyagarbh|virañc|kamalāsan"), ("Gaṅgā", r"gaṅg|jāhnav|bhāgīrath"),
    ("Hanumān", r"hanum|āñjaney|mārut(?:e|i)\b|vāyuputr|pavanasut"), ("Garuḍa", r"garuḍ|vainatey|suparṇ|tārkṣy"),
    ("Navagraha", r"navagrah|śanaiścar|\brāhu|aṅgārak|bṛhaspat|\bbudh(?:a|āya)\b"), ("Tulasī", r"tulas"),  # not 'grahāḥ' (seizers), 'ketu' (banner)
    ("Kārtavīrya", r"kārtavīry|haihay|sahasrārjun"), ("Dattātreya", r"dattātrey"),
    ("Yamunā", r"yamun|kālind"), ("Pitṛs", r"pitṛ|pitar|pitṝ"), ("Yama", r"\byam(?:a|āya)\b|dharmarāj|vaivasvat"),
]
SRC = "GRETIL (CC BY-NC-SA)"


def deity_of(text):
    c = Counter()
    for name, rx in DEITIES:
        c[name] = len(re.findall(rx, text))
    best = [n for n, k in c.most_common(2) if k >= 2]
    return " / ".join(best[:1]) if best else ""


def deity_in_title(title):
    t = (title or "").lower()
    for name, rx in DEITIES:
        if re.search(rx, t):
            return name
    return ""


def is_mantra(t):
    t = t.replace("-", "")
    return bool((OM.search(t) and re.search(r"namaḥ|nama iti|namo nama|svāhā|svāheti|phaṭ|hūṃ|vauṣaṭ|vaṣaṭ|svadhā|hrīṃ|śrīṃ|klīṃ", t))
                or len(BIJA.findall(t)) >= 2 or (BIJA.search(t) and FORMULA.search(t)) or len(FORMULA.findall(t)) >= 2)


def title_name(colophon):
    if not colophon:
        return ""
    m = re.search(r"(\S+?)\s*(?:nāma|nāmā)\s+\S+\s*'?\s*(?:dhyāy|adhyāy)", colophon)
    if m:
        return m.group(1)
    m = re.search(r"(\S+(?:stotra|stava|stuti|kavaca|nāma\w*|sahasranāma)\w*)", colophon)
    return m.group(1) if m else ""


SECOND = re.compile(r"\b(?:tvam|tvaṃ|tvām|tvāṃ|tvayā|tvayi|tava|te|tvatt?\w*|bhavān|bhavataḥ|bhavantam|bhavantaṃ|tubhyam|tubhyaṃ|yuvām|yuvāṃ|vām)\b")
RELCOR = re.compile(r"\b(?:yasya|yasmin|yena|yataḥ|yasmāt|yo|yaḥ|yā|yad|yat|yatra)\b.*\b(?:tam|taṃ|tasmai|tasya|tat|taṃ|sa|tām|tāṃ|tasyai)\b")
FIRST = re.compile(r"\b(?:vayam|vayaṃ|aham|ahaṃ|asmi|smaḥ|naḥ|no|me|mama|asmān|asmākam|mām|māṃ)\b")
VOC = re.compile(r"bhagava[nṃ]|prabho\b|deveśa|jagannātha|jagatpate|jagadīśa|\bhare\b|viṣṇo\b|keśava\b|govinda\b|mādhava\b|acyuta\b|janārdana\b|"
                 r"hṛṣīkeśa\b|jagadguro|parameśvara\b|maheśvara\b|śambho|mahādeva\b|\bdevi\b|mātar\b|mātaḥ|\bambe\b|\bśive\b|bhavāni\b|caṇḍike|"
                 r"\bdurge\b|viśvātman|viśveśa|sureśa|lokanātha|sarveśa|devadeva\b|bhāno\b|vibho\b|puruṣottama\b|adhokṣaja\b|nārāyaṇa\b|parameśa|"
                 r"jagadvandya|jagadyone|jagadātman|lokeśa|dayānidhe|kṛpānidhe|maheśāni|parameśvari|jagadambike|surottama|tridaśeśvara|tvaṃ hi|tvam eva|tvameva")
NARR = re.compile(r"uvāca|abravīt|jagāma|āsīt|babhūva|cakāra|dadarśa|\btataḥ\b|\btadā\b|ityuktv|ity uktv|evamukt|evam ukt|ājagām|prayayau|samāgamya|śrutvā")


def hymn_score(t):
    t = t.replace("-", "")
    s = 2.0 * bool(NAMAS.search(t)) + 1.0 * bool(SECOND.search(t) or VOC.search(t)) + 0.6 * bool(RELCOR.search(t)) \
        + 0.4 * bool(FIRST.search(t)) + 0.6 * bool(VOC.search(t))
    return s - 1.6 * bool(NARR.search(t))


NARR = re.compile(r"(?:ām āsa|āmāsa|ayāṃ cakre|ayāṃcakre)\b|\b(?:abravīt|abruvan|uvāca|ūcuḥ|jagāma|jagmuḥ|babhūva|babhūvuḥ|"
                  r"cakāra|cakruḥ|dadau|dadṛśe|dṛṣṭvā|śrutvā|gatvā|kṛtvā|tataḥ|tatas|tadā|atha|sma|āsīt|āsan|abhavat|prāha|"
                  r"provāca|vākyam|vacanam)\b")


def narr_rate(txt):
    """Share of verses with a narrative verb or connective: low in name-litanies, high in stories."""
    return sum(1 for t in txt if NARR.search(t)) / max(1, len(txt))


TOC = re.compile(r"kath|ākhyān|māhātmy|tīrth|kīrtan|varṇan|nirūpaṇ|khaṇḍ|adhyāy")


def names_stretch(txt, a0, end, minlen):
    """Longest stretch in txt[a0:end+1] whose 8-verse windows are mostly free of narrative verbs, if long and clean enough.
    A story that mentions 'a thousand names' has narrative verbs throughout; a table of contents (lists of shrines and
    chapters, e.g. Nārada 1.104) is a list but of kathā / tīrtha / māhātmya, so it is refused too."""
    flags = [1 if NARR.search(t) else 0 for t in txt]
    best, k = None, a0
    while k <= end:
        if sum(flags[k:k + 8]) / len(flags[k:k + 8]) < 0.5:
            j = k
            while j + 1 <= end and sum(flags[j + 1:j + 9]) / len(flags[j + 1:j + 9]) < 0.5:
                j += 1
            s0, e0 = k, min(end, j + 7)
            while s0 < e0 and flags[s0]:
                s0 += 1
            while e0 > s0 and flags[e0]:
                e0 -= 1
            if best is None or e0 - s0 > best[1] - best[0]:
                best = (s0, e0)
            k = j + 1
        else:
            k += 1
    if not best or best[1] - best[0] + 1 < minlen:
        return None
    n = best[1] - best[0] + 1
    if sum(flags[best[0]:best[1] + 1]) / n >= 0.25 or sum(1 for t in txt[best[0]:best[1] + 1] if TOC.search(t)) / n >= 0.3:
        return None
    return best


RITUAL = re.compile(r"āvāhy|āvāhay|avaguṇṭh|mūlamantr|mūlena|nyaset|vinyas|mudrayā|arghyaṃ|pādyaṃ|ācamanīy|naivedy|"
                    r"visarjay|upacār|āvaraṇ|aṅgāni|dhyātvā|japet|juhuyāt|homay|yajet|pūjayet|arcayet|svāhā|phaṭ|vidmahe|bīja")


PROTECT = re.compile(r"pātu|pātv|pāntu|pāyā[tdnc]|(?<!bh)avatu|(?<!bh)avatv|'vatu|'vatv|(?<![bdhk])avyā[tdnc]|'vyā[tdnc]|avatā[tdj]|"
                     r"rakṣatu|rakṣatv|rakṣantu|gopāyatu|trāyatām|punātu")  # sandhi forms too: pāyān, rakṣatvasau, 'vatu, pātvapathyād


def protect_runs(txt):
    """Runs of at least four verses (gaps of up to two) that ask a deity to protect a part of the body or a quarter."""
    hits = [k for k, t in enumerate(txt) if PROTECT.search(t)]
    runs, i = [], 0
    while i < len(hits):
        j = i
        while j + 1 < len(hits) and hits[j + 1] - hits[j] <= 3:
            j += 1
        if j - i + 1 >= 4:
            runs.append((hits[i], hits[j]))
        i = j + 1
    return runs


def blocks_for_chapter(vs, title):
    n = len(vs)
    txt = [v["text"] for v in vs]
    namas = [len(NAMAS.findall(t)) > 0 for t in txt]
    blocks = []
    # (0) density windows (hymns that address the deity without a salutation in every verse)
    sc = [hymn_score(t) for t in txt]
    avg = [sum(sc[max(0, k - 2): k + 3]) / len(sc[max(0, k - 2): k + 3]) for k in range(n)]
    k = 0
    while k < n:
        if avg[k] >= 0.9:
            j = k
            while j + 1 < n and avg[j + 1] >= 0.9:
                j += 1
            a, b = k, j
            while a < b and sc[a] <= 0.4:
                a += 1
            while b > a and sc[b] <= 0.4:
                b -= 1
            pr = sum(namas[a:b + 1])
            if b - a + 1 >= 4 and pr >= 2 and pr / (b - a + 1) >= 0.2:
                blocks.append([a, b, "hymn"])
            k = j + 1
        else:
            k += 1
    # (a) salutation runs
    i = 0
    while i < n:
        if namas[i]:
            j, last, cnt = i, i, 0
            while j < n and j - last <= 3:
                if namas[j]:
                    last, cnt = j, cnt + 1
                j += 1
            if cnt >= 4 or (cnt >= 3 and STOTRAW.search(title or "")):
                blocks.append([i, last, "hymn"])
            i = last + 1
        else:
            i += 1
    # (b) name litanies
    tl = title or ""
    ann = next((k for k, t in enumerate(txt) if NAMELIST.search(t) and "nām" in t), None)
    if NAMELIST.search(tl) or ann is not None:
        end = n - 1
        if ann is not None:  # a litany announced in the text runs about as long as its announced size, not to the chapter end
            w = NAMELIST.search(txt[ann]).group(0)
            cap = 330 if "sahasr" in w else 50 if re.search(r"śat|aṣṭottar", w) else 14 if re.search(r"aṣṭak|dvādaś|ṣoḍaś", w) else 45
            end = min(n - 1, ann + cap)
        a0 = ann if ann is not None else 0
        seg = names_stretch(txt, a0, end, 4 if end - a0 <= 14 else 12)
        if seg:  # the list itself, with its announcement when that is just before it
            s0, e0 = seg
            blocks.append([a0 if s0 - a0 <= 8 else s0, e0, "names"])
    # (c) kavaca / pañjara: a run of 'may … protect (pātu)' verses announced as a kavaca nearby, or a chapter titled so.
    # The word alone is not enough: it is also a warrior's armour, a name (Rukmakavaca) and the armour gesture of
    # worship ('kavacenāvaguṇṭhayet').
    for a, b in protect_runs(txt):
        near = [k for k in range(max(0, a - 15), b + 1) if KAVACA_NEAR.search(txt[k])]
        if near or KAVACA.search(tl):
            ann = [k for k in near if k < a and a - k <= 6]
            # the kavaca often goes on past its 'pātu' verses (curses on harmful beings, the deity's names) until it
            # names itself again ('ya idaṃ … kavacaṃ paṭhet'); extend to that verse if nothing in between is narrative
            later = [k for k in range(b + 1, min(n, b + 100)) if KAVACA_NEAR.search(txt[k])]
            if later and narr_rate(txt[b + 1:later[-1] + 1]) < 0.25:
                b = later[-1]
            blocks.append([ann[0] if ann else a, b, "kavaca"])
    if KAVACA.search(tl) and not any(x[2] == "kavaca" for x in blocks):
        blocks.append([0, n - 1, "kavaca"])
    # (e) worship procedure dense with mantra steps (invocation, nyāsa, mudrā, offerings, japa, homa)
    rit = [k for k, t in enumerate(txt) if RITUAL.search(t)]
    if len(rit) >= max(8, n // 6):
        # a mantra chapter usually ends with the mantra spelled out (yantra, letters) and its fruit, which the step words
        # above do not catch: run to the chapter end when that is near
        blocks.append([rit[0], n - 1 if n - 1 - rit[-1] <= 25 else rit[-1], "mantravidhi"])
    # (d) chapter titled as a stotra with no block found
    if not blocks and re.search(r"stotr|stav|stuti|aṣṭak", tl):
        blocks.append([0, n - 1, "hymn"])
    # phala extension
    for b in blocks:
        j, last = b[1] + 1, b[1]
        while j < n and j - last <= 3 and j - b[1] <= 25:
            if phala.is_phala(txt[j]):
                last = j
            j += 1
        b[1] = last
    # merge overlaps
    blocks.sort()
    merged = []
    for b in blocks:
        if merged and b[0] <= merged[-1][1] + 1:
            m = merged[-1]
            if b[2] != "hymn" and (m[2] == "hymn" or b[1] - b[0] > m[1] - m[0]):
                m[2] = b[2]  # the larger specific block names the merged passage; a small kavaca inside a litany does not
            m[1] = max(m[1], b[1])
        else:
            merged.append(list(b))
    return merged


MVIDHI = re.compile(r"puraścaraṇ|daśāṃś|lakṣa\w* jap|jap\w* lakṣ|ayutaṃ jap|mantroddhār|ṛṣiś chand|ṛṣiśchand|bījaṃ śakti|aṅganyās|ṣaḍaṅg|mantrarāj|mantraṃ vakṣy|mantro 'yaṃ|ity ayaṃ mantr|vahnijāyā|vahnivallabh|māyābīj|tārādy|praṇavādy|dhyānam ucyate|dhyāyet")
KIND_NAME = {"mantravidhi": "Mantra-śāstra rules (mantra-vidhi)", "hymn": "Hymn of praise (stotra)",
             "names": "Litany of names (nāmāvalī)", "kavaca": "Kavaca (protective armour-hymn)"}  # Sanskrit word for search
KIND_EN = {"mantravidhi": "Mantra-śāstra rules (mantra, seer/metre/deity, nyāsa, dhyāna, japa count, homa)", "hymn": "Hymn of praise", "names": "Litany of names (nāmāvalī / sahasranāma)", "kavaca": "Protective armour-hymn (kavaca)",
           "mantra": "Mantra"}


def use_from(phala_texts, kind, deity, speaker, src_ref, book_no, gkey=None, ctx=""):
    joined = " ".join(phala_texts)
    pr = phala.read(joined)
    how = [codes.H["japa"], codes.H["nyasa"], codes.H["dhyana"]] if kind == "mantravidhi" else (
        [codes.H["stotra"]] if kind != "mantra" else [codes.H["japa"]])
    if kind == "kavaca":
        how.append(codes.H["kavaca"])
    if re.search(r"jap", joined + ctx):
        how.append(codes.H["japa"])
    if re.search(r"juhuy|hom|hut", joined + ctx):
        how.append(codes.H["homa"])
    if re.search(r"pūj|arcay|arcan", joined + ctx):
        how.append(codes.H["puja"])
    if re.search(r"nyas|nyāsa", joined + ctx):
        how.append(codes.H["nyasa"])
    if re.search(r"dhyāy|dhyān", joined + ctx):
        how.append(codes.H["dhyana"])
    cl = classify(joined, "ia") if joined else {"purpose": [], "when": [], "how": []}
    purpose = list(dict.fromkeys(pr["purpose"] + cl["purpose"])) or [codes.P["worship"]]
    when = list(dict.fromkeys(pr["when"] + cl["when"])) or [codes.W["kamya"]]
    tier = "A" if pr["strong"] and phala_texts else ("B" if pr["en"] else "C")
    who = f" spoken by {speaker.replace(' uvāca', '')}" if speaker else ""
    to = f" to {deity}" if deity else ""
    en = f"{KIND_EN[kind]}{to}{who}."
    if pr["en"]:
        en += " Fruit stated: " + "; ".join(pr["en"]) + "."
    if pr["when_en"]:
        en += " When: " + "; ".join(pr["when_en"]) + "."
    if pr["counts"]:
        en += " Count prescribed: " + "; ".join(pr["counts"]) + "."
    if kind in ("mantravidhi", "mantra"):
        import bija
        hb = bija.hints(ctx)
        if len(hb) >= 2:
            en += " Bīja code-words named (standard equivalents): " + "; ".join(hb[:8]) + "."
    u = {"source": src_ref, "source_books": [book_no], "how": list(dict.fromkeys(how)), "when": when, "purpose": purpose,
         "en": en, "sa": " … ".join(t[:160] for t in phala_texts[:3]), "cites": [], "tier": tier,
         "scope": "passage" if gkey else "verse", "counts": pr["counts"]}
    if gkey:
        u["gkey"] = gkey
    return u


def load_ann():
    p = os.path.join(REPO, "notes/purana_annotations.tsv")
    if not os.path.exists(p):
        return []
    return list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))


ANN = None


def build_one(key, verses, bno, bname, src):
    global ANN
    if ANN is None:
        ANN = load_ann()
    rows, stats = [], Counter()
    chapters = OrderedDict()
    for v in verses:
        chapters.setdefault(v["ch"], []).append(v)
    in_block = set()
    pos = {}
    for i, v in enumerate(verses):
        pos.setdefault(v["ref"], i)  # first occurrence (numbering can restart inside a chapter)
    byref = {}
    # (0) hand-located famous passages
    def resolve(ref):
        """exact ref, or the last verse of the same chapter numbered at or below it"""
        if ref in pos:
            return ref
        ch, _, n = ref.rpartition(".")
        cands = [v["ref"] for v in verses if v["ch"] == ch and v["v"].isdigit() and n.isdigit() and int(v["v"]) <= int(n)]
        return cands[-1] if cands else ref
    for a in [a for a in ANN if a["key"] == key]:
        a = dict(a)
        a["to"] = resolve(a["to"]) if a.get("to") else a["to"]
        if a["from"] not in pos or (a["to"] or a["from"]) not in pos:
            if any(v["ch"] == a["from"].rpartition(".")[0] for v in verses):
                print("  annotation range not found:", key, a["from"], a["to"])
            continue
        i0 = pos[a["from"]]
        ch_to, _, n_to = (a["to"] or a["from"]).rpartition(".")
        ends = [i for i, v in enumerate(verses) if i >= i0 and v["ch"] == ch_to and v["v"].isdigit() and n_to.isdigit()
                and int(v["v"]) <= int(n_to)]
        seg = verses[i0: (ends[-1] if ends else pos[a["to"] or a["from"]]) + 1]
        if not seg:
            continue
        gkey = f"ANN:{key}:{a['from']}"
        ua = {"source": f"{bname} {a['source']}", "source_books": [bno], "how": codes.expand(a["how"], codes.H),
              "when": codes.expand(a["when"], codes.W), "purpose": codes.expand(a["purpose"], codes.P), "en": a["use_en"],
              "sa": "", "cites": [], "tier": a["tier"], "scope": "passage", "gkey": gkey}
        if a.get("phala_from") and a["phala_from"] in pos:
            pseg = verses[pos[a["phala_from"]]: pos[a.get("phala_to") or a["phala_from"]] + 1]
        else:
            pseg = seg
        ph = [v["text"] for v in pseg if phala.is_phala(v["text"])]
        ua["sa"] = " … ".join(t[:160] for t in ph[:3])
        uses = [ua]
        if ph:
            ux = use_from(ph, "names" if "sahasra" in a["name"].lower() else "hymn", a["deity"], "", f"{bname} {pseg[0]['ref']}–{pseg[-1]['ref']} (phalaśruti, read automatically)", bno, gkey=gkey + ":auto")
            uses.append(ux)
        for v in seg:
            if v["ref"] in byref:  # nested annotation: smaller range names the verse, uses accumulate
                r = byref[v["ref"]]
                if len(seg) < r.get("_annlen", 10 ** 6):
                    r["name"] = r["hymn"] = r["hymn_title"] = a["name"]
                    r["deity"] = a["deity"] or r["deity"]
                    r["_annlen"] = len(seg)
                r["uses"] = [dict(u) for u in uses] + r["uses"]
                continue
            in_block.add(v["ref"])
            r = mkrow(key, v, bno, bname, src, a["name"], a["deity"], "annotated", [dict(u) for u in uses])
            r["_annlen"] = len(seg)
            byref[v["ref"]] = r
            rows.append(r)
        stats["annotated"] += 1
    for ch, vs in chapters.items():
        colo = next((v.get("colophon") for v in reversed(vs) if v.get("colophon")), "")
        tname = title_name(colo)
        for b0, b1, kind in blocks_for_chapter(vs, colo):
            seg = [v for v in vs[b0:b1 + 1] if v["ref"] not in in_block]
            if len(seg) < 2:
                continue
            nm = sum(1 for v in seg if MVIDHI.search(v["text"].replace("-", "")))
            if "mantr" in (tname or "") or nm >= max(3, len(seg) // 15):
                kind = "mantravidhi"
            if GROUP["name"] != "Purāṇa" and kind in ("kavaca", "names", "mantravidhi") and not re.search(r"kavac|nām|stotr|stav", tname or ""):
                continue  # in Tantras 'kavaca' is usually the aṅga-nyāsa limb; mantra rules are picked verse by verse instead
            alltext = " ".join(v["text"] for v in seg)
            deity = deity_in_title(tname) or deity_of(alltext)
            speaker = next((v["speaker"] for v in seg if v.get("speaker")), "")
            ph = [v["text"] for v in seg if phala.is_phala(v["text"])]
            ref0, ref1 = seg[0]["ref"], seg[-1]["ref"]
            gkey = f"PUR:{key}:{ref0}"
            name = (tname + " — " if tname and STOTRAW.search(tname + kind) else "") + \
                   f"{KIND_NAME[kind]}{' to ' + deity if deity else ''} ({key} {ref0}–{ref1.split('.')[-1]})"
            u = use_from(ph, kind, deity, speaker, f"{bname} {ref0}–{ref1}", bno, gkey=gkey, ctx=alltext[:4000])
            for v in seg:
                in_block.add(v["ref"])
                rows.append(mkrow(key, v, bno, bname, src, name, deity, kind, [dict(u)]))
            stats[kind] += 1
    # explicit mantras outside blocks
    allv = verses
    for i, v in enumerate(allv):
        if v["ref"] in in_block or not is_mantra(v["text"]):
            continue
        ctx = allv[max(0, i - 4): i + 6]
        ph = [c["text"] for c in ctx if phala.is_phala(c["text"]) and c is not v]
        deity = deity_of(" ".join(c["text"] for c in ctx))
        u = use_from(ph, "mantra", deity, v.get("speaker", ""), f"{bname} {v['ref']} (with context {ctx[0]['ref']}–{ctx[-1]['ref']})",
                     bno, ctx=" ".join(c["text"] for c in ctx))
        rows.append(mkrow(key, v, bno, bname, src, f"Mantra{' to ' + deity if deity else ''} ({key} {v['ref']})", deity, "mantra", [u]))
        stats["mantra"] += 1
    return rows, stats


GROUP = {"name": "Purāṇa"}


def mkrow(key, v, bno, bname, src, name, deity, kind, uses):
    iast = v["text"]
    deva = v.get("deva") or (iast_to_deva(iast.replace(" / ", " । ")) + " ॥")
    return {"id": f"{key} {v['ref']}", "book_no": bno, "book": bname, "group": GROUP["name"], "loc": v["ref"], "hymn": name,
            "hymn_title": name, "name": name, "kind": kind, "devanagari": deva,
            "iast": iast, "english": "", "english_src": "", "deity": deity, "speaker": v.get("speaker", ""),
            "text_src": src, "uses": uses}


def annotations(rows):
    p = os.path.join(REPO, "notes/purana_annotations.tsv")
    if not os.path.exists(p):
        return
    byid = {r["id"]: r for r in rows}
    order = [r["id"] for r in rows]
    pos = {rid: i for i, rid in enumerate(order)}
    for a in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        a0, a1 = a["from"], a.get("to") or a["from"]
        if a0 not in pos or a1 not in pos:
            print("annotation range not found:", a0, a1)
            continue
        ids = order[pos[a0]: pos[a1] + 1]
        gkey = f"ANN:{a0}"
        u = {"source": a["source"], "source_books": [byid[a0]["book_no"]], "how": codes.expand(a["how"], codes.H),
             "when": codes.expand(a["when"], codes.W), "purpose": codes.expand(a["purpose"], codes.P), "en": a["use_en"],
             "sa": "", "cites": [], "tier": a["tier"], "scope": "passage", "gkey": gkey}
        for rid in ids:
            r = byid[rid]
            if a.get("name"):
                r["name"] = r["hymn_title"] = a["name"]
            if a.get("deity"):
                r["deity"] = a["deity"]
            r["uses"].insert(0, dict(u))


def pargiter_english(rows):
    """Mārkaṇḍeya Purāṇa: F. E. Pargiter's translation (1904, public domain; parse_pargiter.py), aligned to the
    Sanskrit verses by shared names and terms (align_en.py); OCR symbols removed."""
    import align_en
    n = align_en.attach(rows, "MarkP", os.path.join(DATA, "work/markp_pargiter.json"),
                        "F. E. Pargiter, The Mārkaṇḍeya Purāṇa (1904), public domain — OCR text; verse boundaries approximate")
    for r in rows:
        if r["id"].startswith("MarkP ") and r.get("english_src", "").startswith("F. E. Pargiter"):
            t = re.sub(r"[\^*†‡§|\\{}<>~_]", "", r["english"])
            r["english"] = re.sub(r"\s+([,;:.!?])", r"\1", re.sub(r"\s+", " ", t)).strip()
    return n


def english_table(rows):
    p = os.path.join(REPO, "notes/purana_english.tsv")
    if not os.path.exists(p):
        return
    byid = {r["id"]: r for r in rows}
    for a in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        if a["id"] in byid:
            byid[a["id"]]["english"], byid[a["id"]]["english_src"] = a["english"], a.get("src") or "compiler's translation"


def mantra_chapters_pass(key, verses, bno, bname, src, rows):
    """Verse-level mantra-rule records (as for the Tantras) in chapters dense with mantra rules (≥15 % of verses)."""
    import build_tantra as bt
    taken = {r["loc"] for r in rows}
    bych = OrderedDict()
    for v in verses:
        bych.setdefault(v["ch"], []).append(v)
    dense = []
    for ch, vs in bych.items():
        k = sum(1 for v in vs if bt.mscore(v["text"]) >= 3)
        if len(vs) >= 8 and k >= max(3, 0.15 * len(vs)):
            dense += vs
    if not dense:
        return [], Counter()
    return bt.mantra_rule_rows(key, bno, bname, src, dense, taken)


def main():
    allrows, tot = [], Counter()
    for key, (bno, bname, files) in pp.GRETIL_PURANAS.items():
        verses = pp.load(key)
        rows, st = build_one(key, verses, bno, bname, SRC)
        mr, st2 = mantra_chapters_pass(key, verses, bno, bname, SRC, rows)
        rows += mr
        st.update(st2)
        print(f"{key:7s} verses {len(verses):6d} -> records {len(rows):5d} {dict(st)}", flush=True)
        allrows += rows
        tot.update(st)
    # extra Purāṇas from Sanskrit Wikisource (if crawled)
    try:
        import purana_ws
        for key, bno, bname, verses in purana_ws.load_all():
            rows, st = build_one(key, verses, bno, bname, "Sanskrit Wikisource (CC BY-SA)")
            mr, st2 = mantra_chapters_pass(key, verses, bno, bname, "Sanskrit Wikisource (CC BY-SA)", rows)
            rows += mr
            st.update(st2)
            print(f"{key:7s} verses {len(verses):6d} -> records {len(rows):5d} {dict(st)} [Wikisource]", flush=True)
            allrows += rows
            tot.update(st)
    except ImportError:
        pass
    english_table(allrows)
    print("Pargiter English attached:", pargiter_english(allrows))
    import align_en
    print("SBH Matsya English attached:", align_en.attach(
        allrows, "MatsP", os.path.join(DATA, "work/matsya_sbh.json"),
        "The Matsya Purāṇam, tr. by a Taluqdar of Oudh (Sacred Books of the Hindus, 1916–17), public domain — OCR text; "
        "paragraph-level, verse boundaries approximate"))
    for r in allrows:
        r.pop("_annlen", None)
    write_jsonl(os.path.join(DATA, "work/purana_full.jsonl"), allrows)
    print("total records", len(allrows), dict(tot), "tiers", dict(Counter(min((u["tier"] for u in r["uses"]), default="D") for r in allrows)))


if __name__ == "__main__":
    main()
