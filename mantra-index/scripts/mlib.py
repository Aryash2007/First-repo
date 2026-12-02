"""Shared helpers for the mantra index: paths, polite fetching, transliteration.

Downloaded files are untrusted data: they are only read as text, never executed.
"""
import html
import json
import os
import re
import subprocess
import time
import unicodedata
import urllib.parse

SCRATCH = "/tmp/claude-0/-home-user-First-repo/27fed338-6f8a-5eaa-9b4d-c83854e347a4/scratchpad"
CORPUS = os.path.join(SCRATCH, "corpus")
REPO = "/home/user/First-repo/mantra-index"
DATA = os.path.join(REPO, "data")
UA = "MantraIndexResearch/0.1 (non-commercial scholarly research script; low request rate)"

_last = {}


def fetch(url, dest, min_interval=1.5, timeout=120, tries=3, force=False):
    """Download url to dest with curl (proxy/CA already configured). Polite per-host spacing.
    Returns dest path, or None on failure. Skips if dest already exists and is non-empty."""
    if not force and os.path.exists(dest) and os.path.getsize(dest) > 0:
        return dest
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    host = urllib.parse.urlparse(url).netloc
    for attempt in range(tries):
        wait = min_interval - (time.time() - _last.get(host, 0))
        if wait > 0:
            time.sleep(wait)
        _last[host] = time.time()
        tmp = dest + ".part"
        r = subprocess.run(["curl", "-sL", "--max-time", str(timeout), "-A", UA,
                            "-o", tmp, "-w", "%{http_code}", url],
                           capture_output=True, text=True)
        code = r.stdout.strip()
        if code == "200" and os.path.exists(tmp) and os.path.getsize(tmp) > 0:
            os.replace(tmp, dest)
            return dest
        if os.path.exists(tmp):
            os.remove(tmp)
        if code in ("404", "403", "410"):
            return None
        time.sleep(5 * (attempt + 1))
    return None


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def strip_tags(t):
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", t)
    t = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</h\d>|</tr>|</li>", "\n", t)
    t = re.sub(r"<[^>]+>", "", t)
    return html.unescape(t)


# ---------------- archive.org ----------------

def ia_search(query, rows=50, fields=("identifier", "title", "date", "language")):
    q = urllib.parse.quote(query)
    fl = "".join("&fl%5B%5D=" + f for f in fields)
    url = f"https://archive.org/advancedsearch.php?q={q}{fl}&rows={rows}&output=json"
    dest = os.path.join(CORPUS, "_ia_search", re.sub(r"[^A-Za-z0-9]+", "_", query)[:120] + ".json")
    p = fetch(url, dest, force=True)
    if not p:
        return []
    try:
        return json.load(open(p))["response"]["docs"]
    except Exception:
        return []


def ia_files(identifier):
    dest = os.path.join(CORPUS, "_ia_meta", identifier + ".json")
    p = fetch(f"https://archive.org/metadata/{identifier}", dest)
    if not p:
        return []
    try:
        return json.load(open(p)).get("files", [])
    except Exception:
        return []


def ia_fulltext(identifier, dest_dir):
    """Full OCR text of an archive.org item via the /stream/ page (download hosts are blocked here)."""
    files = ia_files(identifier)
    txts = [f["name"] for f in files if f["name"].endswith("_djvu.txt")]
    out = []
    for name in txts:
        dest = os.path.join(dest_dir, identifier, name.replace("/", "_") + ".html")
        url = f"https://archive.org/stream/{identifier}/{urllib.parse.quote(name)}"
        p = fetch(url, dest, timeout=300)
        if not p:
            continue
        t = read(p)
        m = re.search(r"<pre[^>]*>(.*?)</pre>", t, re.S)
        if m:
            txt = html.unescape(m.group(1))
            tp = dest[:-5]
            open(tp, "w", encoding="utf-8").write(txt)
            out.append(tp)
    return out


# ---------------- transliteration ----------------

_ACC = {"\u0301", "\u0300", "\u0302"}          # udātta / anudātta / svarita marks in IAST/ISO
_VOWEL_BASES = set("aeiouAEIOU")


def strip_accents(s):
    """Remove Vedic accent marks from vowels only (keeps ś, ñ, ṅ etc.)."""
    d = unicodedata.normalize("NFD", s)
    out = []
    base = ""
    for ch in d:
        if unicodedata.combining(ch):
            if ch in _ACC and (base in _VOWEL_BASES or (base in "rRlL" and out and out[-1] in ("\u0325", "\u0323"))):
                continue
            out.append(ch)
        else:
            base = ch
            out.append(ch)
    s = unicodedata.normalize("NFC", "".join(out))
    # ISO 15919 -> IAST conventions
    s = s.replace("r\u0325\u0304", "ṝ").replace("r\u0325", "ṛ").replace("l\u0325", "ḹ" if False else "ḷ")
    s = s.replace("ṁ", "ṃ").replace("ē", "e").replace("ō", "o")
    return s


_CONS = [("kh", "ख"), ("gh", "घ"), ("ch", "छ"), ("jh", "झ"), ("ṭh", "ठ"), ("ḍh", "ढ"), ("th", "थ"),
         ("dh", "ध"), ("ph", "फ"), ("bh", "भ"), ("ḷh", "ळ्ह"),
         ("k", "क"), ("g", "ग"), ("ṅ", "ङ"), ("c", "च"), ("j", "ज"), ("ñ", "ञ"), ("ṭ", "ट"), ("ḍ", "ड"),
         ("ṇ", "ण"), ("t", "त"), ("d", "द"), ("n", "न"), ("p", "प"), ("b", "ब"), ("m", "म"), ("y", "य"),
         ("r", "र"), ("l", "ल"), ("v", "व"), ("ś", "श"), ("ṣ", "ष"), ("s", "स"), ("h", "ह"), ("ḷ", "ळ")]
_VOW = [("ai", "ऐ", "ै"), ("au", "औ", "ौ"), ("ā", "आ", "ा"), ("ī", "ई", "ी"), ("ū", "ऊ", "ू"),
        ("ṝ", "ॠ", "ॄ"), ("ṛ", "ऋ", "ृ"), ("ḹ", "ॡ", "ॣ"), ("a", "अ", ""), ("i", "इ", "ि"),
        ("u", "उ", "ु"), ("e", "ए", "े"), ("o", "ओ", "ो")]
_DIG = str.maketrans("0123456789", "०१२३४५६७८९")
_FINAL_CONS = set("kgṅcjñṭḍṇtdnpbmyrlvśṣsh")


def _word_to_deva(w):
    out = []
    i = 0
    pending = False          # last emitted a consonant still needing a vowel
    n = len(w)
    while i < n:
        ch = w[i]
        # vocalic ḷ inside a cluster (kḷp-) vs consonant ळ
        if ch == "ḷ" and pending and not w.startswith("ḷh", i):
            out.append("ॢ"); pending = False; i += 1; continue
        matched = False
        for lat, dev in _CONS:
            if w.startswith(lat, i):
                if pending:
                    out.append("्")
                out.append(dev); pending = True; i += len(lat); matched = True
                break
        if matched:
            continue
        for lat, ind, mat in _VOW:
            if w.startswith(lat, i):
                out.append(mat if pending else ind); pending = False; i += len(lat); matched = True
                break
        if matched:
            continue
        if pending:
            out.append("्"); pending = False
        if ch in "ṃ":
            out.append("ं")
        elif ch == "ḥ":
            out.append("ः")
        elif ch == "'" or ch == "’":
            out.append("ऽ")
        elif ch == "~" or ch == "\u0310":
            out.append("ँ")
        else:
            out.append(ch)
        i += 1
    if pending:
        out.append("्")
    return "".join(out)


def iast_to_deva(s, join=True):
    """Vedic-aware IAST/ISO -> Devanagari (accents dropped).
    join=True writes consonant-final words together with the next word, as printed editions do."""
    s = strip_accents(unicodedata.normalize("NFC", s)).lower()
    s = s.replace("||", " ॥ ").replace("|", " । ")
    words = s.split()
    # final m before consonant -> anusvara (printed convention); 'oṃ'/'om' -> ॐ
    res = []
    for k, w in enumerate(words):
        nxt = words[k + 1] if k + 1 < len(words) else ""
        if w in ("oṃ", "om"):
            res.append("ॐ"); continue
        if w.endswith("m") and nxt and nxt[0] not in "aāiīuūṛeo।॥":
            w = w[:-1] + "ṃ"
        res.append(w)
    out = []
    for k, w in enumerate(res):
        d = w if w in ("ॐ", "।", "॥") else _word_to_deva(w)
        if join and out and out[-1].endswith("्") and d not in ("।", "॥", "ॐ") and not d[0].isdigit():
            prev = out.pop()
            # consonant + following vowel letter -> matra
            first = d[0]
            for lat, ind, mat in _VOW:
                if first == ind:
                    d = prev[:-1] + mat + d[1:]
                    break
            else:
                d = prev + d
        out.append(d)
    return " ".join(out).translate(_DIG)


def norm_iast(s):
    """Normalised key for matching (lower, no accents, no punctuation)."""
    s = strip_accents(s.lower())
    s = re.sub(r"[^a-zāīūṛṝḷḹṃḥṅñṭḍṇśṣ' ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def write_jsonl(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]
