"""Specific Sanskrit ritual terms (Devanagari stems) -> English names, used to write English gists of
commentators' use statements, and citation abbreviations -> source books (numbers refer to sources.csv)."""
import re

TERMS = [
    # soma sacrifice structure
    ("प्रातरनुवाक", "the morning litany (prātaranuvāka) before the Soma pressing"),
    ("आज्यशस्त्र", "the Ājya litany of the morning pressing"),
    ("प्रउग", "the Praüga litany of the morning pressing"),
    ("मरुत्वतीय", "the Marutvatīya litany of the midday pressing"),
    ("निष्केवल्य", "the Niṣkevalya litany of the midday pressing"),
    ("वैश्वदेवशस्त्र", "the Vaiśvadeva litany of the third pressing"),
    ("आग्निमारुत", "the Āgnimāruta litany of the third pressing"),
    ("आश्विनशस्त्र", "the Āśvina litany (Atirātra)"),
    ("षोडशि", "the Ṣoḍaśin rite"),
    ("अतिरात्र", "the Atirātra (overnight Soma rite)"),
    ("उक्थ्य", "the Ukthya Soma rite"),
    ("अग्निष्टोम", "the Agniṣṭoma Soma sacrifice"),
    ("ज्योतिष्टोम", "the Jyotiṣṭoma Soma sacrifice"),
    ("प्रातःसवन", "the morning Soma pressing"),
    ("माध्यन्दिन", "the midday Soma pressing"),
    ("तृतीयसवन", "the third (evening) Soma pressing"),
    ("ग्रावस्तु", "the recitation of the Grāvastut (praise of the pressing stones)"),
    ("अच्छावाक", "the recitation of the Acchāvāka priest"),
    ("मैत्रावरुण", "the recitation of the Maitrāvaruṇa priest"),
    ("ब्राह्मणाच्छंस", "the recitation of the Brāhmaṇācchaṃsin priest"),
    ("होतृ", "the Hotṛ priest's recitation"),
    ("सुब्रह्मण्य", "the Subrahmaṇyā invitation"),
    ("दीक्षणीय", "the consecration offering (dīkṣaṇīyā)"),
    ("प्रायणीय", "the opening offering (prāyaṇīyā)"),
    ("आतिथ्य", "the guest-reception of Soma (ātithya)"),
    ("उपसद", "the Upasad offerings"),
    ("सोमक्रय", "the purchase of Soma"),
    ("सोमप्रवहण", "conveying the Soma"),
    ("अवभृथ", "the final purifying bath (avabhṛtha)"),
    ("उदयनीय", "the concluding offering (udayanīyā)"),
    ("बहिष्पवमान", "the Bahiṣpavamāna chant"),
    ("द्वादशाह", "the twelve-day Soma rite (dvādaśāha)"),
    ("छन्दोम", "the Chandoma days of the twelve-day rite"),
    ("पृष्ठ्य", "the Pṛṣṭhya six-day period"),
    ("अभिप्लव", "the Abhiplava six-day period"),
    ("गवामयन", "the year-long Gavām-ayana"),
    ("महाव्रत", "the Mahāvrata day"),
    ("विषुव", "the Viṣuvat (central) day"),
    ("सत्र", "a Sattra (long sacrificial session)"),
    ("अहीन", "an Ahīna (multi-day) Soma rite"),
    # other srauta
    ("अग्न्याधेय", "setting up the sacred fires (agnyādheya)"),
    ("पुनराधेय", "re-establishing the sacred fires"),
    ("अग्निहोत्र", "the daily Agnihotra"),
    ("दर्शपूर्णमास", "the new- and full-moon sacrifice"),
    ("पौर्णमास", "the full-moon sacrifice"),
    ("आमावास्य", "the new-moon sacrifice"),
    ("चातुर्मास्य", "the four-monthly seasonal sacrifices"),
    ("वैश्वदेवपर्व", "the Vaiśvadeva season-offering"),
    ("वरुणप्रघास", "the Varuṇapraghāsa season-offering"),
    ("साकमेध", "the Sākamedha season-offering"),
    ("शुनासीर", "the Śunāsīrīya season-offering"),
    ("आग्रयण", "the first-fruits offering (āgrayaṇa)"),
    ("पशुबन्ध", "the animal sacrifice (paśubandha)"),
    ("पशौ", "the animal sacrifice"),
    ("प्रवर्ग्य", "the Pravargya (hot-milk rite)"),
    ("अग्निमन्थन", "churning out the fire (agnimanthana)"),
    ("मन्थन", "churning out the fire"),
    ("अग्निप्रणयन", "carrying forward the fire"),
    ("चयन", "building the fire altar (agnicayana)"),
    ("वाजपेय", "the Vājapeya"),
    ("राजसूय", "the royal consecration (rājasūya)"),
    ("अश्वमेध", "the horse sacrifice (aśvamedha)"),
    ("पुरुषमेध", "the Puruṣamedha"),
    ("सौत्रामण", "the Sautrāmaṇī"),
    ("पवमानेष्ट", "the Pavamāna offering (iṣṭi)"),
    ("काम्येष्टि", "a wish-fulfilling offering (kāmyeṣṭi)"),
    ("इष्टौ", "a special offering (iṣṭi)"),
    ("पिण्डपितृयज्ञ", "the ancestral rice-ball offering (piṇḍapitṛyajña)"),
    ("पितृमेध", "the funeral (pitṛmedha)"),
    ("स्विष्टकृत", "the Sviṣṭakṛt offering to Agni"),
    # grhya
    ("विवाह", "the marriage ceremony"),
    ("उपनयन", "the initiation (upanayana)"),
    ("सीमन्त", "the hair-parting rite in pregnancy"),
    ("पुंसवन", "the puṃsavana rite"),
    ("गर्भाधान", "the conception rite"),
    ("जातकर्म", "the birth rite (jātakarma)"),
    ("मेधाजनन", "the rite for producing intelligence (medhājanana)"),
    ("नामकरण", "the naming rite"),
    ("अन्नप्राशन", "the first solid food rite"),
    ("चौल", "the tonsure (caula)"),
    ("चूडाकरण", "the tonsure (cūḍākaraṇa)"),
    ("गोदान", "the first shave (godāna)"),
    ("समावर्तन", "the graduation bath (samāvartana)"),
    ("उपाकर्म", "the opening of the Vedic study term (upākarma)"),
    ("उत्सर्जन", "the closing of the study term (utsarjana)"),
    ("ब्रह्मयज्ञ", "the daily Vedic recitation (brahmayajña)"),
    ("स्वाध्याय", "Vedic self-study (svādhyāya)"),
    ("श्राद्ध", "the śrāddha for the ancestors"),
    ("अष्टका", "the Aṣṭakā ancestral rite"),
    ("वास्तु", "the house-site rite (vāstu)"),
    ("गृहप्रवेश", "entering a new house"),
    ("शूलगव", "the Śūlagava (offering to Rudra)"),
    ("आश्वयुज", "the Āśvayujī rite"),
    ("आग्रहायण", "the Āgrahāyaṇī rite"),
    ("श्रवणाकर्म", "the Śravaṇā (serpent) rite"),
    ("सन्ध्या", "the twilight worship (sandhyā)"),
    ("अन्त्येष्टि", "the funeral (antyeṣṭi)"),
    ("श्मशान", "the cremation ground rites"),
    ("अस्थिसञ्चय", "gathering the bones after cremation"),
    ("प्रायश्चित्त", "an expiation (prāyaścitta)"),
    ("शान्ति", "a pacification rite (śānti)"),
    ("अद्भुत", "a rite against portents"),
    ("दुःस्वप्न", "a rite against bad dreams"),
    ("कृत्या", "a rite against sorcery"),
    ("अभिचार", "a hostile rite (abhicāra)"),
    ("भैषज्य", "a healing rite"),
    ("आयुष्य", "a rite for long life"),
    ("पौष्टिक", "a rite for prosperity"),
    ("सांमनस्य", "a rite for harmony"),
    ("स्त्रीकर्म", "a women's rite"),
    ("राजकर्म", "a royal rite"),
    ("संग्राम", "battle rites"),
    ("सङ्ग्राम", "battle rites"),
]
MODE = [
    ("शस्त्र", "recited as a litany (śastra)"),
    ("याज्या", "recited as the offering verse (yājyā)"),
    ("पुरोनुवाक्य", "recited as the invitatory verse (puronuvākyā)"),
    ("अनुवाक्या", "recited as the invitatory verse (anuvākyā)"),
    ("परिधानीया", "recited as the concluding verse (paridhānīyā)"),
    ("परिदध्यात्", "recited as the concluding verse"),
    ("जपे", "muttered (japa)"),
    ("जपति", "muttered (japa)"),
    ("जुहु", "used in an oblation into the fire"),
    ("होम", "used in an oblation into the fire"),
    ("उपतिष्ठ", "used to worship standing (upasthāna)"),
    ("अभिमन्त्र", "used to consecrate an object (abhimantraṇa)"),
    ("अनुमन्त्र", "used to address/consecrate (anumantraṇa)"),
    ("स्तोत्र", "sung as a chant"),
]

CITE_BOOK = [
    (r"आश्व\S*\s*श्रौ", "Āśvalāyana Śrautasūtra", 24),
    (r"आश्व\S*\s*गृ", "Āśvalāyana Gṛhyasūtra", 24),
    (r"(शां|शाङ्ख|शाङ्खा)\S*\s*श्रौ", "Śāṅkhāyana Śrautasūtra", 25),
    (r"(शां|शाङ्ख|शाङ्खा)\S*\s*गृ", "Śāṅkhāyana Gṛhyasūtra", 25),
    (r"ऐ\.?\s*ब्रा", "Aitareya Brāhmaṇa", 5),
    (r"ऐ\.?\s*आ", "Aitareya Āraṇyaka", 5),
    (r"(कौ|कौषी)\S*\s*ब्रा", "Kauṣītaki Brāhmaṇa", 6),
    (r"(तै|तैत्ति)\S*\s*सं", "Taittirīya Saṃhitā", 2),
    (r"(तै|तैत्ति)\S*\s*ब्रा", "Taittirīya Brāhmaṇa", 8),
    (r"(तै|तैत्ति)\S*\s*आ", "Taittirīya Āraṇyaka", 8),
    (r"(श|शत)\S*\s*ब्रा", "Śatapatha Brāhmaṇa", 7),
    (r"(कात्या|का)\S*\s*श्रौ", "Kātyāyana Śrautasūtra", 26),
    (r"(पार|पा)\S*\s*गृ", "Pāraskara Gṛhyasūtra", 27),
    (r"(आप|आपस्त)\S*\s*(श्रौ|गृ)", "Āpastamba Sūtra", 28),
    (r"(बौ|बौधा)\S*\s*(श्रौ|गृ)", "Baudhāyana Sūtra", 29),
    (r"(गो|गोभि)\S*\s*गृ", "Gobhila Gṛhyasūtra", 30),
    (r"(खा|खादि)\S*\s*गृ", "Khādira Gṛhyasūtra", 31),
    (r"(कौ|कौशि)\S*\s*सू", "Kauśika Sūtra (auxiliary)", 0),
    (r"वै\S*\s*सू", "Vaitāna Sūtra (auxiliary)", 0),
    (r"ऋग्विधान|ऋ\.?\s*वि", "Ṛgvidhāna", 67),
    (r"बृहद्देवता|बृ\.?\s*दे", "Bṛhaddevatā", 69),
    (r"शौनक", "Śaunaka (Ṛgvidhāna / Bṛhaddevatā)", 67),
    (r"(पि|पिङ्गल)\S*\s*\d|छन्द", "Piṅgala's Chandaḥsūtra (metre)", 0),
    (r"(जै|जैमि)\S*\s*सू", "Jaimini's Mīmāṃsā Sūtra", 0),
    (r"(नि|निरु)\S*\s*\d", "Yāska's Nirukta", 0),
    (r"(पा)\.?\s*\d", "Pāṇini (grammar)", 0),
]


def cite_books(cites):
    out = []
    for c in cites:
        for pat, name, no in CITE_BOOK:
            if re.search(pat, c):
                out.append((name, no, c))
                break
    return out


def gist(sentence):
    """Compose an English gist from known terms in a Sanskrit use statement."""
    modes = [en for sa, en in MODE if sa in sentence]
    rites, hit = [], []
    for sa, en in TERMS:
        if sa in sentence and en not in rites and not any(sa in h for h in hit):
            rites.append(en)
            hit.append(sa)
    parts = []
    if modes:
        parts.append(" / ".join(dict.fromkeys(modes)))
    if rites:
        parts.append("in " + "; ".join(rites[:4]))
    return (" ".join(parts)).strip()
