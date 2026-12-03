"""Word-by-word meaning (padārtha) of an explicit mantra formula, from a small fixed lexicon: the praṇava and the common
seed-syllables (with the deity each is traditionally assigned to), the closing words (namaḥ, svāhā, phaṭ …), frequent
mantra words, and dative forms of names ('vāsudevāya' → 'to Vāsudeva').  Words not in the lexicon are left unglossed —
nothing is guessed.  Seed meanings follow the standard tantric assignments (e.g. Śāradātilaka, Mantra-mahodadhi)."""
import re

SEEDS = {
    "oṃ": "praṇava — Brahman", "om": "praṇava — Brahman", "hrīṃ": "seed of Bhuvaneśvarī / Māyā",
    "śrīṃ": "seed of Lakṣmī", "klīṃ": "seed of Kāma — attraction", "aiṃ": "seed of Sarasvatī — speech",
    "krīṃ": "seed of Kālī", "hūṃ": "kūrca seed — armour / wrath", "huṃ": "kūrca seed — armour / wrath",
    "glauṃ": "earth seed — of Gaṇapati", "gaṃ": "seed of Gaṇapati", "duṃ": "seed of Durgā", "strīṃ": "seed of Tārā",
    "sauḥ": "parā seed — of Tripurā", "hsauḥ": "seed of Bhairava / Parā", "kṣrauṃ": "seed of Narasiṃha",
    "hrauṃ": "seed of Śiva", "rāṃ": "seed of Rāma / of fire", "yaṃ": "seed of air", "raṃ": "seed of fire",
    "laṃ": "seed of earth", "vaṃ": "seed of water", "haṃ": "seed of ether", "aṃ": "the first letter",
    "hrāṃ": "limb-seed (heart)", "hrūṃ": "limb-seed (tuft)", "hraiṃ": "limb-seed (armour)", "hraḥ": "limb-seed (weapon)",
    "ṭhaḥ": "ṭha ṭha — the 'svāhā' sign", "aṃ": "the first letter",
}
CLOSE = {
    "namaḥ": "salutation", "namo": "salutation", "namas": "salutation", "nama": "salutation", "namaś": "salutation",
    "svāhā": "'hail' — the offering call", "phaṭ": "the weapon-syllable — 'strike!'", "vaṣaṭ": "offering call",
    "vauṣaṭ": "offering call", "svadhā": "offering to the ancestors",
}
WORDS = {
    "bhagavate": "to the Lord", "bhagavati": "O Goddess / O Lady", "tubhyaṃ": "to you", "tubhyam": "to you", "te": "to you",
    "astu": "be", "'stu": "be", "dhīmahi": "we meditate on", "pracodayāt": "may [he] inspire", "rakṣa": "protect",
    "jvala": "blaze", "prajvala": "flare up", "hana": "strike", "daha": "burn", "paca": "consume", "kuru": "make / do",
    "jaya": "be victorious", "vijaya": "be triumphant", "sarva": "all", "mama": "my", "me": "my / for me",
    "vaśam": "under control", "vaśamānaya": "bring under control", "ānaya": "bring", "vara": "boon",
    "varada": "giver of boons", "sarvajanaṃ": "all people", "chindi": "cut", "bhindi": "split", "trāhi": "save",
    "mahā": "great", "śrī": "auspicious", "bhūr": "earth", "bhuvaḥ": "atmosphere", "svaḥ": "heaven",
    "tat": "that", "savitur": "of Savitṛ", "vareṇyaṃ": "most excellent", "bhargo": "radiance", "devasya": "of the god",
    "dhiyo": "thoughts", "yo": "who", "naḥ": "our", "rakṣa rakṣa": "protect, protect", "vada": "speak",
    "vāgvādini": "O goddess of speech", "āgaccha": "come", "tiṣṭha": "stay", "sānnidhyaṃ": "presence",
    "devāya": "to the god", "devyai": "to the Goddess", "nityaṃ": "always", "śūlini": "O trident-bearer (Śūlinī)",
    "duṣṭagraha": "evil seizing spirits", "śivāya": "to Śiva", "śivāyai": "to Śivā", "durge": "O Durgā",
    "durgāyai": "to Durgā", "caṇḍikāyai": "to Caṇḍikā", "cāmuṇḍāyai": "to Cāmuṇḍā", "vicce": "(seed-word of the Navārṇa)",
    "mahālakṣmyai": "to Mahālakṣmī", "rāmāya": "to Rāma", "kṛṣṇāya": "to Kṛṣṇa", "hanumate": "to Hanumat",
}


def _dative(w):
    for suf, rep in (("āyai", "ā"), ("yai", "ī"), ("āya", "a"), ("ave", "u"), ("aye", "i"), ("iṇe", "in"), ("ine", "in"),
                     ("vate", "vat"), ("mate", "mat"), ("ātmane", "ātman"), ("ṇe", "n")):
        if w.endswith(suf) and len(w) > len(suf) + 2:
            stem = w[: -len(suf)] + rep
            return "to " + stem[:1].upper() + stem[1:]
    return ""


def gloss(formula):
    """'oṃ namo bhagavate vāsudevāya' -> 'oṃ (praṇava — Brahman) · namo (salutation) · bhagavate (to the Lord) ·
    vāsudevāya (to Vāsudeva)'.  Returns '' when fewer than half of the words could be glossed."""
    toks = [t for t in re.split(r"[\s/|।]+", formula.strip()) if t]
    out, known = [], 0
    for i, t in enumerate(toks):
        w = t.lower().strip(".,;:'\"")
        g = SEEDS.get(w) or CLOSE.get(w) or WORDS.get(w) or _dative(w)
        if not g and i + 1 < len(toks) and f"{w} {toks[i + 1].lower()}" in WORDS:
            g = WORDS[f"{w} {toks[i + 1].lower()}"]
        if g:
            known += 1
            out.append(f"{t} ({g})")
        else:
            out.append(t)
    if not toks or known < max(2, len(toks) / 2):
        return ""
    return " · ".join(out)
