"""Parsing helpers for Sanskrit Wikisource pages (raw wikitext). Content is CC BY-SA; treated as data only."""
import re

DEV_DIG = str.maketrans("०१२३४५६७८९", "0123456789")


def dnum(s):
    return int(s.translate(DEV_DIG)) if s and s.translate(DEV_DIG).isdigit() else None


def header(t):
    m = re.search(r"\{\{header(.*?)\n\}\}", t, re.S)
    out = {}
    if not m:
        return out
    for line in m.group(1).split("\n"):
        mm = re.match(r"\s*\|\s*(\w+)\s*=\s*(.*)", line)
        if mm:
            out[mm.group(1)] = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", mm.group(2)).strip()
    return out


def poem_verses(t):
    """Return {n: text} for verses inside <poem> ... ending with ॥n॥ ."""
    m = re.search(r"<poem>(.*?)</poem>", t, re.S)
    if not m:
        return {}
    body = re.sub(r"<[^>]+>", "", m.group(1))
    body = body.replace("ॐ", "ॐ ")
    verses = {}
    buf = []
    for line in body.split("\n"):
        line = line.strip()
        if not line:
            continue
        buf.append(line)
        mm = re.search(r"॥\s*([०-९0-9]+)\s*॥\s*$", line)
        if mm:
            n = dnum(mm.group(1))
            txt = " ".join(buf)
            txt = re.sub(r"॥\s*[०-९0-9]+\s*॥\s*$", "॥", txt).strip()
            verses[n] = re.sub(r"^ॐ\s*", "", txt) if n == 1 else txt
            buf = []
    return verses


def bhashya(t, name="सायणभाष्यम्"):
    i = t.find("{{" + name)
    if i < 0:
        return ""
    # balanced braces
    depth, j = 0, i
    while j < len(t):
        if t.startswith("{{", j):
            depth += 1; j += 2; continue
        if t.startswith("}}", j):
            depth -= 1; j += 2
            if depth == 0:
                break
            continue
        j += 1
    return t[i + len(name) + 3:j - 2]


def sentences(s):
    s = re.sub(r"\s+", " ", s)
    parts = re.split(r"(?<=[।॥])\s*", s)
    return [p.strip() for p in parts if p.strip()]


VINI = re.compile(r"विनियो|विनियुक्त|सूत्रित|इति सूत्र|शंसति|शंसेत्|शस्त्रे|याज्या|पुरोनुवाक्य|अनुवाक्या|परिदध्यात्|जपेत्|जपति|जुहुयात्|जुहोति|उपतिष्ठेत|उपतिष्ठते|अभिमन्त्रय|अनुमन्त्रय|प्रायश्चित्त|प्रयोक्तव्य|कर्मसु विनि|काम्येष्टि|कामस्य|काम्यम्")
CITE = re.compile(r"\(\s*([^()]{2,40}?\s*[०-९0-9]+[\s\.,०-९0-9]*)\)")


def viniyoga(bh):
    out = []
    for s in sentences(bh):
        if VINI.search(s) and len(s) < 900:
            cites = [c.strip() for c in CITE.findall(s)]
            out.append({"text": s, "cites": cites})
    return out


def parse_spec(spec, nverses):
    """'१-३ वायुः, ४-६ इन्द्र-वायू' -> {verse: value}. Handles 'X (१-२, ८-९ Y, १० Z)' and bare numbers
    that take the next value ('१,२ त्रिष्टुप्'). Unnumbered item = default for remaining verses."""
    res = {}
    default = None
    spec = spec.replace("–", "-")
    m = re.match(r"^([^()]*?)\s*\((.*)\)\s*$", spec.strip())
    if m and not re.match(r"^[०-९0-9]", m.group(1).strip() or "x"):
        default = m.group(1).strip() or None
        spec = m.group(2)
    pending = []
    for item in re.split(r"[,;]\s*", spec):
        item = item.strip().strip("।").strip().strip("()").strip()
        if not item:
            continue
        mm = re.match(r"^([०-९0-9][०-९0-9\- ]*)(?:\s+(.*))?$", item)
        if mm:
            nums = []
            for part in mm.group(1).split():
                if "-" in part:
                    x, y = part.split("-")[:2]
                    x, y = dnum(x), dnum(y)
                    if x and y:
                        nums += list(range(x, y + 1))
                else:
                    k = dnum(part)
                    if k:
                        nums.append(k)
            val = (mm.group(2) or "").strip()
            if val:
                for k in pending + nums:
                    res[k] = val
                pending = []
            else:
                pending += nums
        else:
            if pending:
                for k in pending:
                    res[k] = item
                pending = []
            elif default is None:
                default = item
    for k in range(1, nverses + 1):
        res.setdefault(k, default or "")
    return res


def notes_split(notes):
    """'दे. अग्निः। गायत्री' -> (deity_spec, metre_spec)"""
    n = notes.strip()
    n = re.sub(r"^दे\.?\s*", "", n)
    parts = [p.strip() for p in re.split(r"।", n) if p.strip()]
    deity = parts[0] if parts else ""
    metre = parts[1] if len(parts) > 1 else ""
    return deity, metre
