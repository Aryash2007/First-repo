"""Phalaśruti reader: turn the Sanskrit (IAST) fruit-statements of stotras / mantras into
English phrases + controlled categories (purpose / when / how) + strength tier + japa counts.
Every phrase is triggered by an explicit Sanskrit expression in the text (no inference)."""
import re
import codes

P, W, H = codes.P, codes.W, codes.H

# (regex on IAST, English phrase, purpose codes, when codes)
FRUITS = [
    (r"sarvapāp\w*\s*(?:pra|vi)?mucyate|sarvapāpaiḥ|pāpāt pramucyate|pāpair vimucyate|sarvapāpavinirmukt|pāpanāśan|sarvapāpaharam|kilbiṣ\w* (?:nāś|mucy)|pātakaiḥ|mahāpātak|brahmahatyā", "freedom from all sins", ["expiation"], []),
    (r"putr\w*\s+(?:labhate|labhet|āpnoti|āpnuyāt|avāpnoti|avāpnuyāt|vindati|prāpnoti)|putrakām|putrārth|putralābh|aputr\w* labhet|santān|santati|prajārth", "obtaining sons / children", ["progeny"], []),
    (r"garbh\w* (?:dhār|labh)|sukhaprasav|prasava|garbhiṇī", "safe pregnancy and childbirth", ["progeny"], []),
    (r"dhan\w* (?:labh|āpn|vind|prāpn)|dhanārth|dhanakām|dhanaṃ|śriyam|śrīr|lakṣmīm|lakṣmīr|aiśvary|dāridry|vipulāṃ śriyaṃ|bahudhan|ratnasaṃcay|sampad", "wealth and prosperity", ["wealth"], []),
    (r"āyuṣ|āyur|dīrghāyu|cirajīv|śatāyu|varṣaśataṃ|apamṛtyu|akālamṛtyu|mṛtyuṃ jayet|kālamṛtyu", "long life / averting untimely death", ["longevity"], []),
    (r"rog\w* (?:mucy|nāś|vinaś)|rogāt|vyādhi|ārogy|arogo|jvar|kuṣṭh|rogārt|rogaghn|rogaharam|nīrog", "freedom from disease / health", ["health"], []),
    (r"vijay|jayam āpnoti|jayī|jayaṃ labh|śatrūn|śatru\w*\s*(?:nāś|jay|kṣay)|ripūn|ripu|saṃgrāme|raṇe jay|parājay", "victory / defeat of enemies", ["victory"], ["battle"]),
    (r"rājy\w* (?:labh|āpn|prāpn)|rājyakām|rājyaṃ|naṣṭarājy", "kingship / recovering a lost kingdom", ["victory"], ["royal"]),
    (r"vidyā\w* (?:labh|āpn|prāpn)|vidyārth|medhā|jñānaṃ|jñānam|buddhi|vāksiddh|kavitv|sarvaśāstr|vedavid", "knowledge, intelligence and eloquence", ["knowledge"], []),
    (r"na bhayaṃ|bhayāt|bhayaṃ na|abhay|nirbhay|bhayanāśan|bhayāpah|sarvabhay", "freedom from fear", ["protection"], []),
    (r"grah\w*pīḍ|grahabādh|grahadoṣ|grahāḥ|navagrah", "relief from planetary afflictions", ["peace"], []),
    (r"bhūt\w*(?:pret|piśāc)|piśāc|vetāl|rākṣas|rakṣas|brahmarākṣas|ḍākin|yakṣarakṣ|grahabhūt|bālagrah|kṛtyā|abhicār", "protection from evil spirits and sorcery", ["protection"], []),
    (r"viṣ\w* (?:nāś|harat|na kram|vinaś)|sarpabhay|sarpāt|viṣaghn|viṣāpah|nāgabhay|sarpa|vṛścik", "protection from poison and snakes", ["protection"], []),
    (r"bandhanāt|bandhan\w* mucy|baddho mucy|kārāgṛh|nigaḍ", "release from bondage / imprisonment", ["protection"], []),
    (r"svarg\w* (?:gacch|yāti|āpn|labh|vrajet|vased|modate)|svargam|svargalok|divi modate|nāke", "heaven", ["heaven"], []),
    (r"viṣṇulok|vaikuṇṭh|haripad|viṣṇupad|vaiṣṇavaṃ padam", "reaching Viṣṇu's world", ["liberation"], []),
    (r"śivalok|rudralok|śivasāyujy|śivapad|śivasālok", "reaching Śiva's world", ["liberation"], []),
    (r"brahmalok|brahmasāyujy", "reaching Brahmā's world", ["heaven"], []),
    (r"devīlok|maṇidvīp|devīpad", "reaching the Goddess's world", ["liberation"], []),
    (r"sūryalok|ravilok|sauraṃ padam", "reaching the Sun's world", ["heaven"], []),
    (r"mokṣ|mukti|muktim|nirvāṇ|paraṃ padam|paramāṃ gatim|parāṃ gatim|kaivaly|sāyujy|na punar|punarjanma na|bhavabandh|saṃsārabandh", "liberation", ["liberation"], []),
    (r"sarvakām|kāmān (?:avāpnuyāt|āpnuyāt|labhate|prāpnuyāt|āpnoti)|manoratha|īpsit|abhīṣṭ|vāñchit|yaṃ yaṃ kāmam|sarvārthasādhak|sarvasiddhi", "fulfilment of all desires", ["wealth"], ["kamya"]),
    (r"kany\w* (?:labh|vind)|bhartāraṃ|patiṃ labh|patikām|vivāh|strīlābh|bhāryāṃ labh|patnīṃ labh", "obtaining a spouse / marriage", ["love"], ["marriage"]),
    (r"vaśy|vaśīkar|vaśam ānay|vaśam āyāti|mohayet|ākarṣa|saubhāgy", "attraction / winning favour (vaśīkaraṇa)", ["love"], []),
    (r"māraṇ|uccāṭ|vidveṣaṇ|stambhan|śatruṃ māray", "hostile magic (māraṇa / uccāṭana / stambhana)", ["abhicara"], []),
    (r"duḥsvapn|duḥsvapna|svapnadoṣ|durnimitt|utpāt|ariṣṭ", "averting bad dreams and evil omens", ["peace"], ["omen"]),
    (r"vighn|vighnanāś|nirvighn|vighnaharam", "removal of obstacles", ["obstacles"], []),
    (r"śānti|śāntikar|śāntim āpnoti", "peace / pacification", ["peace"], []),
    (r"kīrti|yaśas|yaśaḥ|yaśo", "fame", ["wealth"], []),
    (r"vṛṣṭi|varṣ\w* (?:kur|pravarṣ)|anāvṛṣṭi|meghā", "rain", ["rain"], ["agri"]),
    (r"aśvamedh\w*|rājasūy\w*|vājapey|yajñaphal|kratuphal|sarvayajñ\w*phal|agniṣṭom", "the fruit of great sacrifices (aśvamedha etc.)", ["heaven"], []),
    (r"tīrthaphal|sarvatīrth\w*phal|gaṅgāsnān\w*phal|tīrthasnān", "the merit of bathing in all sacred fords", ["purification"], []),
    (r"godāna|gosahasr|kanyādān\w*phal|dānaphal", "the merit of great gifts", ["heaven"], []),
    (r"pitṝṇ|pitaras tṛpt|pitṛtṛpt|pitṛlok|pitṛgaṇ", "satisfaction of the ancestors", ["ancestors"], ["sraddha"]),
    (r"śuddh|pūtātmā|pavitr|nirmal", "purification", ["purification"], []),
    (r"bhakti\w* (?:labh|jāy|prāpn)|bhaktim|haribhakti|śivabhakti", "devotion", ["worship"], []),
    (r"siddhi\w* (?:labh|prāpn|āpn)|aṇimā|aṣṭasiddh|khecar|mantrasiddh", "supernatural attainments (siddhi)", ["siddhi"], []),
    (r"āpad\w*|saṅkaṭ|durgāṇy atitar|durgaṃ tarati|kṛcchr", "crossing calamities and dangers", ["protection"], []),
]
WHEN = [
    (r"prātar|prabhāt|uṣasi|sūryodaye|udite sūrye|kalya utthāya|sadotthāya|brāhme muhūrt", "at dawn", ["sandhya"]),
    (r"trisaṃdhy|trisandhy|saṃdhyāsu|ubhe saṃdhye|saṃdhyākāle|sāyaṃ prātar", "at the twilights (sandhyā)", ["sandhya"]),
    (r"madhyāhn", "at midday", ["sandhya"]),
    (r"niśāyām|niśi|rātrau|ardharātr|niśīth", "at night", ["kamya"]),
    (r"aṣṭamyāṃ|aṣṭamī|caturdaśyāṃ|caturdaśī|navamyāṃ|navamī|ekādaśyāṃ|ekādaśī|dvādaśyāṃ|saptamyāṃ|ṣaṣṭhyāṃ|pañcamyāṃ|tṛtīyāyāṃ|caturthyāṃ|pūrṇimā|paurṇamāsy|amāvāsy|darśe|saṃkrānt|grahaṇe|uparāge|vyatīpāt", "on specified lunar days / eclipses / saṅkrānti", ["day"]),
    (r"śrāddh\w*", "at the śrāddha", ["sraddha"]),
    (r"saṃgrām|yuddh|raṇe|samare", "before battle", ["battle"]),
    (r"yātrā|prasthān|gamane|pathi", "when setting out on a journey", ["journey"]),
    (r"nityaṃ|pratyahaṃ|anudinaṃ|dine dine|sadā", "daily", []),
]
STRONG = re.compile(r"amogh|avyarth|sarvottam|uttamottam|mantrarāj|stotrarāj|stavarāj|kavacarāj|vidyārāj|nātaḥ param|nāsmāt param|anena sadṛś\w* nāsti|na tatsam|na samaṃ|paramaṃ guhy|guhyād guhyatar|vedais tuly|vedatuly|vedasammit|vedasaṃmit|sarvavedasār|brahmāstr|sarvamantr\w* (?:śreṣṭh|uttam)|mahāmantr|anuttam|niścitaṃ siddh|na saṃśayaḥ siddh")
JAPA_COUNT = [
    (r"koṭi\w*\s*jap|jap\w*\s*koṭi", "one crore (10,000,000) repetitions"),
    (r"daśalakṣ", "ten lakh (1,000,000) repetitions"),
    (r"(?:pañca|ṣaḍ|sapta|aṣṭa|nava|tri|dvi|catur)lakṣ\w*", "several lakh repetitions"),
    (r"lakṣ\w*\s*(?:ekaṃ\s*)?jap|jap\w*\s*lakṣ|lakṣaṃ japet|lakṣajap", "one lakh (100,000) repetitions"),
    (r"ayut\w*\s*jap|jap\w*\s*ayut|ayutaṃ japet|ayutajap", "ten thousand (ayuta) repetitions"),
    (r"sahasraṃ japet|sahasr\w*\s*jap|jap\w*\s*sahasr", "one thousand repetitions"),
    (r"aṣṭottaraśat\w*|aṣṭaśat\w*\s*jap|aṣṭottaraṃ śatam", "108 repetitions"),
    (r"trir japet|triḥ paṭhet|trivāraṃ|triguṇitaṃ|tri\w* āvart", "three repetitions"),
    (r"daśāṃś\w*\s*hom|daśāṃśena|homaṃ daśāṃś", "a homa of one-tenth of the japa count (puraścaraṇa)"),
    (r"puraścaraṇ\w*", "puraścaraṇa (preliminary course of repetitions)"),
]


def read(iast_text):
    """Return dict(en=[phrases], purpose=[labels], when=[labels], when_en=[..], counts=[..], strong=bool)"""
    t = (iast_text or "").lower().replace("-", "")
    en, pur, whe, when_en, counts = [], [], [], [], []
    for rx, phrase, ps, ws in FRUITS:
        if re.search(rx, t):
            if phrase not in en:
                en.append(phrase)
            pur += [P[p] for p in ps]
            whe += [W[w] for w in ws]
    for rx, phrase, ws in WHEN:
        if re.search(rx, t):
            when_en.append(phrase)
            whe += [W[w] for w in ws]
    for rx, phrase in JAPA_COUNT:
        if re.search(rx, t) and phrase not in counts:
            counts.append(phrase)
    dedup = lambda xs: list(dict.fromkeys(xs))
    return {"en": en, "purpose": dedup(pur), "when": dedup(whe), "when_en": dedup(when_en), "counts": counts,
            "strong": bool(STRONG.search(t))}


PH = re.compile(r"\b(?:ya|yaś|yas|yo|yaḥ|ye)\b.{0,60}(?:paṭh|japet|japed|japati|japanti|śṛṇuyāt|śṛṇoti|śṛṇvanti|kīrtay|smaret|dhāray|stuv)|"
                r"paṭhet|paṭhed|paṭhec|paṭhanti|paṭhate|paṭhitvā|japet|japed|japtvā|śṛṇuyāt|śṛṇuyād|kīrtayet|kīrtayed|smaret|smared|"
                r"(?:pra|vi)mucyate|labhate|labhet|āpnuyāt|avāpnuyāt|prāpnuyāt|avāpnoti|prāpnoti|vindati|nātra saṃśayaḥ|na saṃśayaḥ|"
                r"stoṣyat|paṭhiṣyat|śroṣyat|kīrtayiṣyat|smariṣyat|japiṣyat|nāśayiṣyām|śṛṇvanti|paṭhanti|kīrtayanti|"
                r"anukīrtay|saṃkīrtay|śṛṇvan|gṛṇan|paṭhan\b|smaran\b|dhārayed|dhārayet|bibharti|na bhayaṃ|bhayaṃ na")


def is_phala(iast_text):
    return bool(PH.search((iast_text or "").replace("-", "")))
