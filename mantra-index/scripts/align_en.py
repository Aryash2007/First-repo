"""Align a numbered English translation to the Sanskrit verses of the index when the two editions number verses a
little differently.  Translators of the period keep Sanskrit names and terms (Kālī, Ādyā, Kula, Hrīṃ, Suratha,
Caṇḍikā …); for each chapter a Viterbi pass chooses, verse by verse, the offset d (−10…+10) between the Sanskrit verse v
and the English verse v+d that maximises the shared Sanskrit stems, with a penalty for changing the offset.

    align(sk, en) -> {v: (english, d, score)}
    sk: [(v:int, iast:str)] in order; en: {v:int: english}"""
import re
import unicodedata

D = list(range(-10, 11))
STOP = {"tatha", "sarva", "evam", "iti", "atha", "deva", "devi", "punar", "tasya", "yatha", "maha", "bhavet"}


def _plain(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s


def sk_stems(t):
    t = _plain(t).replace("sh", "s").replace("ch", "c").replace("ng", "m")
    toks = re.findall(r"[a-z]{5,}", t)
    return {w[:5] for w in toks if w[:5] not in STOP}


def en_stems(t):
    t = _plain(t)
    t = re.sub(r"(?<=[a-z])w(?=[a-z])", "n", t)  # OCR: italic ṇ read as w (Mahanirvawa)
    t = t.replace("chh", "c").replace("sh", "s").replace("ch", "c").replace("ng", "m").replace("'", "")
    toks = re.findall(r"[a-z]{5,}", t)
    return {w[:5] for w in toks if w[:5] not in STOP}


def align(sk, en, penalty=0.7):
    if not sk:
        return {}
    E = {v: en_stems(t) for v, t in en.items()}
    S = [(v, sk_stems(t)) for v, t in sk]
    n = len(S)
    score = [[len(st & E.get(v + d, set())) if (v + d) in E else -0.5 for d in D] for v, st in S]
    best = [[0.0] * len(D) for _ in range(n)]
    back = [[0] * len(D) for _ in range(n)]
    for j in range(len(D)):
        best[0][j] = score[0][j] - 0.05 * abs(D[j])
    for i in range(1, n):
        for j in range(len(D)):
            cands = [(best[i - 1][k] - penalty * abs(D[j] - D[k]), k) for k in range(len(D))]
            b, k = max(cands)
            best[i][j] = b + score[i][j] - 0.05 * abs(D[j])
            back[i][j] = k
    j = max(range(len(D)), key=lambda t: best[n - 1][t])
    path = [0] * n
    for i in range(n - 1, -1, -1):
        path[i] = j
        j = back[i][j]
    out = {}
    for i, (v, _) in enumerate(S):
        d = D[path[i]]
        if (v + d) in en:
            out[v] = (en[v + d], d, score[i][path[i]])
    return out


VOCAB = {}


def build_vocab(workdir):
    """English words seen >= 3 times across the translations in data/work (OCR misreads are almost always unique)."""
    import collections
    import json
    import os
    freq = collections.Counter()
    for fn in ("markp_pargiter.json", "matsya_sbh.json", "mnt_avalon.json", "upanisad_muller.json", "bhg_besant.json",
               "vs_griffith.json", "ts_keith.json"):
        p = os.path.join(workdir, fn)
        if os.path.exists(p):
            d = json.load(open(p, encoding="utf-8"))
            for v in (d.values() if isinstance(d, dict) else []):
                if isinstance(v, str):
                    freq.update(re.findall(r"\b[a-z]{3,}\b", v))
    VOCAB.clear()
    VOCAB.update({w: c for w, c in freq.items() if c >= 3})


def en_quality(t):
    """Share of lower-case words (3+ letters) that are known English words; 1.0 when no vocabulary is loaded."""
    toks = re.findall(r"\b[a-z]{3,}\b", t)
    if not VOCAB or not toks:
        return 1.0
    return sum(w in VOCAB for w in toks) / len(toks)


def attach(rows, prefix, en_json, src_label, maxd=4, minq=0.8):
    """Fill 'english' of rows whose id starts with prefix (and that have none) from en_json {"<prefix> c.v": text},
    aligned per chapter by align(); only offsets |d| <= maxd with some shared-stem evidence within ±3 verses."""
    import collections
    import json
    import os
    if not os.path.exists(en_json):
        return 0
    E = json.load(open(en_json, encoding="utf-8"))
    en = collections.defaultdict(dict)
    for k, t in E.items():
        c, _, v = k.split()[1].rpartition(".")
        if v.isdigit():
            en[c][int(v)] = t
    sk = collections.defaultdict(list)
    for r in rows:
        if r["id"].startswith(prefix + " "):
            c, _, v = r["loc"].rpartition(".")
            if v.isdigit():
                sk[c].append((int(v), r.get("iast") or "", r))
    n = 0
    for c, lst in sk.items():
        lst.sort(key=lambda x: x[0])
        seen, uniq = set(), []
        for v, t, r in lst:
            if v not in seen:
                seen.add(v)
                uniq.append((v, t))
        al = align(uniq, en.get(c, {}))
        vs = [v for v, _ in uniq]
        # offset 0 (the same verse number) is accepted wherever the chapter shows offset 0 with evidence somewhere
        zero_ok = any(x[1] == 0 and x[2] > 0 for x in al.values())
        for v, t, r in lst:
            if v not in al or r.get("english"):
                continue
            txt, d, sc = al[v]
            i = vs.index(v)
            local = sum(al[w][2] for w in vs[max(0, i - 3):i + 4] if w in al and al[w][1] == d and al[w][2] > 0)
            if abs(d) <= maxd and (local >= 1 or (d == 0 and zero_ok)) and len(txt) >= 20 and en_quality(txt) >= minq:
                txt = re.sub(r"[\^*†‡§|\\{}<>~_]", "", txt)
                txt = re.sub(r"(?<![\d.,])\b0\b(?=\s+[A-Za-z])", "O", txt)       # OCR: vocative 'O' read as zero
                txt = re.sub(r"^[\s,;:.!?\"“”'‘’]+", "", txt)                       # stray punctuation at the start
                r["english"] = re.sub(r"\s+([,;:.!?])", r"\1", re.sub(r"\s+", " ", txt)).strip()
                r["english_src"] = src_label + ("" if d == 0 else f" (translator's verse {v + d})")
                n += 1
    return n


AUTO = [  # (id prefix, aligned translation in data/work, source label)
    ("MarkP", "markp_pargiter.json",
     "F. E. Pargiter, The Mārkaṇḍeya Purāṇa (1904), public domain — OCR text; verse boundaries approximate"),
    ("MatsP", "matsya_sbh.json",
     "The Matsya Purāṇam, tr. by a Taluqdar of Oudh (Sacred Books of the Hindus, 1916–17), public domain — OCR text; "
     "paragraph-level, verse boundaries approximate"),
    ("MNT", "mnt_avalon.json",
     "Arthur Avalon, Tantra of the Great Liberation (1913), public domain — OCR text; verse boundaries approximate"),
]
AUTO_SRC = tuple(x[2].split(",")[0] for x in AUTO)


def attach_all(rows, workdir):
    """Re-align all automatic translations for these rows (clearing earlier automatic English first)."""
    import os
    if not VOCAB:
        build_vocab(workdir)
    for r in rows:
        if (r.get("english_src") or "").startswith(AUTO_SRC):
            r["english"], r["english_src"] = "", ""
    return {p: attach(rows, p, os.path.join(workdir, f), lab) for p, f, lab in AUTO}
