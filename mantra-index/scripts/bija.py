"""Standard code-names for bīja syllables used in mantroddhāra ('extraction' of a mantra in coded words) in the
Tantric compendia and the mantra chapters of the Purāṇas (Śāradātilaka, Prapañcasāra, Nārada Purāṇa, Agni Purāṇa …).
Only widely agreed equivalents are listed; a hit is reported as a hint ('code-word → syllable'), never as a decoding
of the whole mantra."""
import re

CODES = [
    (r"\btār(?:a|aṃ|am|ā|ādy)\w*|\bpraṇav\w*|oṃkār\w*|dhruv(?:aṃ|am)\b", "tāra / praṇava", "oṃ"),
    (r"\bmāy(?:ā|āṃ|ām|ābīj)\w*|bhuvaneś(?:ī|ībīj)\w*|hṛllekh\w*|\blajjā\w*", "māyā / bhuvaneśī / hṛllekhā", "hrīṃ"),
    (r"\bram(?:ā|āṃ|ām|ābīj)\b|śrībīj\w*|lakṣmībīj\w*|kamalābīj\w*|\bindir(?:ā|āṃ)\b|padmābīj", "ramā / śrī-bīja", "śrīṃ"),
    (r"kāmabīj\w*|\bmanmath\w*|\bsmar(?:a|aṃ|am)\b|manobhav\w*|\bmadan(?:a|aṃ)\b|kandarp\w*|\bkām(?:aṃ|am)\b", "kāma / smara", "klīṃ"),
    (r"vāgbhav\w*|vāgbīj\w*|sārasvatabīj|\bvāṇī\b|sarasvatībīj", "vāgbhava", "aiṃ"),
    (r"\bvarm(?:a|aṃ|am|ā)\b|kavacabīj|\bkūrc(?:a|aṃ|am)\b|krodhabīj", "varma / kūrca", "hūṃ"),
    (r"\bastr(?:a|aṃ|am|ānt)\w*", "astra", "phaṭ"),
    (r"vahnijāy\w*|vahnivallabh\w*|vahnipriy\w*|dahanapriy\w*|dviṭh\w*|ṭhadvay\w*|ṭhayugal\w*|agnijāy\w*|svāhānt\w*", "vahnijāyā / dviṭha", "svāhā"),
    (r"\bhṛd(?:aya|ayaṃ|ayam|antik)?\b|\bnat(?:iḥ|im|iṃ)\b|namo'nt|namontaḥ", "hṛd / nati", "namaḥ"),
    (r"\baṅkuś(?:a|aṃ|am)\b|\bsṛṇi\w*", "aṅkuśa", "kroṃ"),
    (r"\bpāś(?:a|aṃ|am)\b", "pāśa", "āṃ"),
    (r"vadhūbīj\w*|\bvadhū\b|\bvadhūṃ\b", "vadhū", "strīṃ"),
    (r"\bparābīj\w*|\bparā\b", "parā", "sauḥ"),
    (r"prāsādabīj\w*|\bprāsād(?:a|aṃ|am)\b", "prāsāda", "hauṃ"),
    (r"gaṇapatibīj|gāṇapat(?:yaṃ|ya)\b|vighnarājabīj", "gaṇapati-bīja", "gaṃ / glauṃ"),
    (r"kālībīj\w*|kālikābīj\w*|\bkrīṃkār", "kālī-bīja", "krīṃ"),
    (r"\bśikh(?:ā|āṃ|ām)\b(?=.{0,40}(?:nyas|vaṣaṭ|aṅga))", "śikhā (aṅga)", "vaṣaṭ"),
    (r"\bnetr(?:a|aṃ|am)\b(?=.{0,40}(?:nyas|vauṣaṭ|aṅga))", "netra (aṅga)", "vauṣaṭ"),
    (r"\bhaṃs(?:a|aṃ|aḥ)\b", "haṃsa", "haṃsaḥ"),
    (r"\bbindu\w*", "bindu", "ṃ (anusvāra)"),
    (r"\bvisarg\w*", "visarga", "ḥ"),
]


def hints(iast):
    t = (iast or "").lower().replace("-", "")
    out = []
    for rx, name, syl in CODES:
        if re.search(rx, t):
            out.append(f"{name} → {syl}")
    return out
