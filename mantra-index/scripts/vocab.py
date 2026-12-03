"""Controlled vocabulary for HOW / WHEN / PURPOSE, with Sanskrit (Devanagari + IAST stems) and English cues.

Each entry: label -> list of regex cues. Sanskrit cues are matched against Devanagari text; IAST cues against
lower-cased IAST; English cues against lower-cased English.  Matching is evidence for a category; every match is
stored together with the sentence it came from, so that each category in the index can be checked."""
import re

# ------------------------------------------------------------------ WHEN (occasion / rite / time)
WHEN = {
    # daily
    "Daily — sandhyā (twilight worship)": dict(sa=[r"सन्ध्य", r"संध्य", r"सान्ध्य"], ia=[r"sandhy", r"saṃdhy"], en=[r"twilight worship", r"sandhy", r"morning and evening prayer"]),
    "Daily — agnihotra (morning/evening fire offering)": dict(sa=[r"अग्निहोत्र"], ia=[r"agnihotr"], en=[r"agnihotra"]),
    "Daily — Vedic study (brahmayajña / svādhyāya)": dict(sa=[r"ब्रह्मयज्ञ", r"स्वाध्याय"], ia=[r"brahmayajñ", r"svādhyāy"], en=[r"brahmayajna", r"daily (vedic )?study", r"svadhyaya"]),
    "Daily — five great sacrifices / bali offerings": dict(sa=[r"महायज्ञ", r"बलिहरण", r"बलिकर्म", r"वैश्वदेवबलि"], ia=[r"mahāyajñ", r"baliharaṇ"], en=[r"bali offering", r"five great sacrifices", r"vaisvadeva offering"]),
    # srauta
    "Śrauta — agnyādhāna (setting up the sacred fires)": dict(sa=[r"अग्न्याधे", r"अग्न्याधान", r"पुनराधे"], ia=[r"agnyādhe", r"agnyādhān", r"punarādhe"], en=[r"setting up (of )?the (sacred )?fires", r"agnyadhana", r"agnyadheya"]),
    "Śrauta — new- and full-moon sacrifice (darśa-pūrṇamāsa)": dict(sa=[r"दर्शपूर्णमास", r"दर्शपौर्णमास", r"पौर्णमास्य", r"अमावास्य"], ia=[r"darśapūrṇamās", r"darśapaurṇamās", r"paurṇamās", r"amāvāsy"], en=[r"new[- ]and[- ]full[- ]moon", r"darsapurnamasa", r"full[- ]moon sacrifice", r"new[- ]moon sacrifice"]),
    "Śrauta — four-monthly seasonal sacrifices (cāturmāsya)": dict(sa=[r"चातुर्मास्य", r"वरुणप्रघास", r"साकमेध", r"शुनासीर"], ia=[r"cāturmāsy", r"varuṇapraghās", r"sākamedh", r"śunāsīr"], en=[r"caturmasya", r"seasonal sacrifice", r"sakamedha", r"varunapraghasa"]),
    "Śrauta — first-fruits offering (āgrayaṇa)": dict(sa=[r"आग्रयण", r"नवयज्ञ"], ia=[r"āgrayaṇ", r"navayajñ"], en=[r"first[- ]fruits", r"agrayana"]),
    "Śrauta — animal sacrifice (paśubandha)": dict(sa=[r"पशुबन्ध", r"निरूढपशु", r"पशुयाग", r"अग्नीषोमीय"], ia=[r"paśubandh", r"nirūḍhapaś"], en=[r"animal sacrifice", r"pasubandha"]),
    "Śrauta — Soma sacrifice (agniṣṭoma and its forms)": dict(sa=[r"अग्निष्टोम", r"ज्योतिष्टोम", r"सोमयाग", r"सवने", r"सवनस्य", r"प्रातरनुवाक", r"आज्यशस्त्र", r"प्रउग", r"मरुत्वतीय", r"निष्केवल्य", r"वैश्वदेवशस्त्र", r"आग्निमारुत", r"उक्थ्य", r"षोडशि", r"अतिरात्र", r"आश्विनशस्त्र", r"ग्रावस्तु", r"अच्छावाक", r"मैत्रावरुण", r"ब्राह्मणाच्छंस", r"सोमप्रवाक", r"दीक्षणीय", r"प्रायणीय", r"आतिथ्य", r"उपसद", r"सुब्रह्मण्य", r"बहिष्पवमान", r"अवभृथ", r"उदयनीय", r"सोमक्रय"],
        ia=[r"agniṣṭom", r"jyotiṣṭom", r"somayāg", r"prātaranuvāk", r"prātaḥsavan", r"mādhyandin(e|asya) savan", r"tṛtīyasavan", r"marutvatīy", r"niṣkevaly", r"praug", r"āgnimārut", r"ṣoḍaśin", r"atirātr", r"ukthy", r"grāvastu", r"acchāvāk", r"maitrāvaruṇ", r"dīkṣaṇīy", r"prāyaṇīy", r"avabhṛth", r"somakray"], en=[r"soma sacrifice", r"soma[- ]pressing", r"agnistoma", r"morning litany", r"pressing of soma", r"soma[- ]rite", r"soma[- ]offering"]),
    "Śrauta — twelve-day and year-long Soma rites (dvādaśāha, gavām-ayana, sattra)": dict(sa=[r"द्वादशाह", r"गवामयन", r"सत्र", r"पृष्ठ्य", r"छन्दोम", r"अभिप्लव", r"महाव्रत", r"विषुव", r"दशरात्र", r"अहीन"], ia=[r"dvādaśāh", r"gavāmayan", r"sattr", r"pṛṣṭhy", r"chandom", r"mahāvrat"], en=[r"twelve[- ]day", r"sattra", r"gavam ayana", r"mahavrata"]),
    "Śrauta — Pravargya (hot-milk offering)": dict(sa=[r"प्रवर्ग्य", r"महावीर", r"घर्मदुघ"], ia=[r"pravargy", r"mahāvīr"], en=[r"pravargya", r"hot[- ]milk"]),
    "Śrauta — building the fire altar (agnicayana)": dict(sa=[r"अग्निचयन", r"अग्निचित्", r"(?<!्)चयने", r"उखा", r"इष्टकोपधान"], ia=[r"agnicayan", r"agniciti", r"\bcayan", r"(?<![a-zāīūṛ])ukhā", r"iṣṭakopadhān", r"iṣṭakāḥ"], en=[r"fire[- ]altar", r"agnicayana", r"building of the altar", r"bricks?"]),
    "Śrauta — Vājapeya": dict(sa=[r"वाजपेय"], ia=[r"vājapey"], en=[r"vajapeya"]),
    "Śrauta — royal consecration (rājasūya)": dict(sa=[r"राजसूय", r"अभिषेचनीय", r"दशपेय"], ia=[r"rājasūy", r"abhiṣecanīy"], en=[r"rajasuya", r"royal consecration", r"consecration of (a|the) king"]),
    "Śrauta — horse sacrifice (aśvamedha)": dict(sa=[r"अश्वमेध"], ia=[r"aśvamedh"], en=[r"horse[- ]sacrifice", r"asvamedha"]),
    "Śrauta — Puruṣamedha / Sarvamedha": dict(sa=[r"पुरुषमेध", r"सर्वमेध"], ia=[r"puruṣamedh", r"sarvamedh"], en=[r"purushamedha", r"purusamedha", r"sarvamedha"]),
    "Śrauta — Sautrāmaṇī": dict(sa=[r"सौत्रामण"], ia=[r"sautrāmaṇ"], en=[r"sautramani"]),
    "Śrauta — special offerings (iṣṭi)": dict(sa=[r"इष्टौ", r"इष्टि", r"काम्येष्ट"], ia=[r"iṣṭ(i|au)\b"], en=[r"\bisti\b", r"special offering"]),
    "Ancestral — piṇḍapitṛyajña / pitṛmedha": dict(sa=[r"पिण्डपितृयज्ञ", r"पितृयज्ञ", r"पितृमेध"], ia=[r"piṇḍapitṛyajñ", r"pitṛmedh"], en=[r"pinda[- ]?pitr", r"oblation to the fathers", r"pitrmedha"]),
    # grhya / samskara
    "Saṃskāra — marriage (vivāha)": dict(sa=[r"विवाह", r"पाणिग्रहण", r"उद्वाह", r"सप्तपदी", r"वधू"], ia=[r"vivāh", r"pāṇigrahaṇ", r"saptapad", r"vadhū"], en=[r"marriage", r"wedding", r"bride"]),
    "Saṃskāra — conception (garbhādhāna)": dict(sa=[r"गर्भाधान", r"चतुर्थीकर्म", r"ऋतुगमन"], ia=[r"garbhādhān", r"caturthīkarm"], en=[r"conception", r"garbhadhana", r"impregnation"]),
    "Saṃskāra — puṃsavana (for a male child)": dict(sa=[r"पुंसवन"], ia=[r"puṃsavan"], en=[r"pumsavana", r"male child", r"birth of a son"]),
    "Saṃskāra — sīmantonnayana (parting the hair in pregnancy)": dict(sa=[r"सीमन्त"], ia=[r"sīmant"], en=[r"simantonnayana", r"parting of the hair"]),
    "Saṃskāra — birth (jātakarma) and safe delivery": dict(sa=[r"जातकर्म", r"सूतिका", r"सोष्यन्ती", r"सुखप्रसव", r"प्रसूति"], ia=[r"jātakarm", r"soṣyant", r"sūtikā", r"sukhaprasav"], en=[r"birth ceremony", r"jatakarman", r"new[- ]born", r"safe (child)?birth", r"easy (child)?birth", r"delivery"]),
    "Saṃskāra — naming (nāmakaraṇa)": dict(sa=[r"नामकरण", r"नामधेयकरण"], ia=[r"nāmakaraṇ"], en=[r"naming"]),
    "Saṃskāra — first outing / first solid food (niṣkramaṇa, annaprāśana)": dict(sa=[r"निष्क्रमण", r"अन्नप्राशन"], ia=[r"niṣkramaṇ", r"annaprāśan"], en=[r"first feeding", r"annaprasana", r"first solid food"]),
    "Saṃskāra — tonsure / first shave (cūḍākaraṇa, godāna)": dict(sa=[r"चूडाकरण", r"चौल", r"गोदान", r"केशान्त", r"क्षौर"], ia=[r"cūḍākaraṇ", r"caul", r"godān", r"keśānt"], en=[r"tonsure", r"shaving", r"cudakarana", r"godana"]),
    "Saṃskāra — initiation (upanayana)": dict(sa=[r"उपनयन", r"उपनीत", r"मौञ्जी", r"सावित्र्युपदेश", r"सावित्रीवचन"], ia=[r"upanayan", r"upanīt", r"mauñj"], en=[r"initiation", r"upanayana", r"investiture", r"sacred thread", r"vedic student"]),
    "Saṃskāra — beginning / closing of Vedic study term (upākarma, utsarjana)": dict(sa=[r"उपाकर्म", r"उपाकरण", r"उत्सर्जन", r"वेदारम्भ", r"अध्यायोपाकर्म"], ia=[r"upākarm", r"utsarjan", r"vedārambh"], en=[r"upakarman", r"beginning of (the )?(vedic )?study", r"opening of (the )?term", r"utsarjana"]),
    "Saṃskāra — graduation bath (samāvartana)": dict(sa=[r"समावर्तन", r"स्नातक"], ia=[r"samāvartan", r"snātak"], en=[r"samavartana", r"return(ing)? home", r"snataka", r"graduation"]),
    "Saṃskāra — funeral (antyeṣṭi)": dict(sa=[r"अन्त्येष्टि", r"श्मशान", r"अस्थिसञ्चय", r"प्रेतकर्म", r"प्रेतस्य", r"शवस्य", r"शवं", r"शवदाह", r"चितायाम्", r"पितृमेध"], ia=[r"antyeṣṭ", r"śmaśān", r"preta"], en=[r"funeral", r"cremation", r"burial", r"the dead\b", r"bones of the dead"]),
    "Ancestral — śrāddha / aṣṭakā": dict(sa=[r"श्राद्ध", r"अष्टका", r"अन्वष्टक", r"पिण्डदान"], ia=[r"śrāddh", r"aṣṭak"], en=[r"sraddha", r"ashtaka", r"astaka", r"ancestor offering", r"funeral meal"]),
    "Domestic seasonal rites (śravaṇā, āśvayujī, āgrahāyaṇī, śūlagava, serpent rite)": dict(sa=[r"श्रवणाकर्म", r"आश्वयुज", r"आग्रहायण", r"शूलगव", r"सर्पबलि", r"प्रत्यवरोहण", r"चैत्र्यां"], ia=[r"śravaṇākarm", r"āśvayuj", r"āgrahāyaṇ", r"śūlagav", r"sarpabal"], en=[r"sravana", r"asvayuji", r"agrahayani", r"sulagava", r"serpent (rite|offering)"]),
    "House building / entering a new house (vāstu)": dict(sa=[r"वास्तु", r"गृहप्रवेश", r"शालाकर्म", r"गृहनिर्माण"], ia=[r"vāstu", r"gṛhapraveś"], en=[r"house[- ]building", r"building (of )?a house", r"new house", r"vastu"]),
    "Agriculture — ploughing, sowing, harvest": dict(sa=[r"कृषि", r"लाङ्गल", r"सीतायज्ञ", r"हलाभियोग", r"बीजवप", r"खलयज्ञ"], ia=[r"kṛṣ", r"lāṅgal", r"sītāyajñ"], en=[r"plough", r"sowing", r"harvest", r"agricultur", r"crops?"]),
    "Cattle rites": dict(sa=[r"गोष्ठ", r"पशुपुष्टि", r"गोपुष्टि"], ia=[r"goṣṭh"], en=[r"cattle", r"cows?\b", r"kine"]),
    "Journey / setting out": dict(sa=[r"प्रवास", r"यात्रा", r"प्रस्थान", r"प्रोष्य"], ia=[r"pravās", r"yātr"], en=[r"journey", r"travel", r"setting out"]),
    "Battle / war": dict(sa=[r"संग्राम", r"सङ्ग्राम", r"युद्ध"], ia=[r"saṃgrām", r"saṅgrām", r"yuddh"], en=[r"battle", r"\bwar\b", r"army", r"enemy'?s? (host|army)"]),
    "Illness (healing rite)": dict(sa=[r"रोग", r"व्याधि", r"ज्वर", r"तक्म", r"यक्ष्म", r"भैषज्य", r"चिकित्स"], ia=[r"\broga", r"vyādhi", r"jvar", r"takm", r"yakṣm", r"bhaiṣajy", r"cikits"], en=[r"disease", r"fever", r"healing", r"cure", r"illness", r"sick"]),
    "Omens, portents, bad dreams": dict(sa=[r"अद्भुत", r"उत्पात", r"दुःस्वप्न", r"दुष्वप्न", r"शकुन", r"निमित्त"], ia=[r"adbhut", r"utpāt", r"duḥsvapn", r"duṣvapn"], en=[r"omen", r"portent", r"evil dream", r"bad dream", r"prodig"]),
    "Expiation after a fault (prāyaścitta)": dict(sa=[r"प्रायश्चित्त"], ia=[r"prāyaścitt"], en=[r"expiation", r"atonement", r"prayascitta"]),
    "Temple / image consecration (pratiṣṭhā)": dict(sa=[r"प्राणप्रतिष्ठ", r"देवप्रतिष्ठ", r"प्रतिष्ठाविधि", r"प्रतिमाप्रतिष्ठ", r"प्रासाद"], ia=[r"prāṇapratiṣṭh", r"devapratiṣṭh", r"pratimāpratiṣṭh", r"prāsād", r"devālay", r"devāyatan"], en=[r"consecration of (an|the) image", r"installation of (an|the) (image|idol)", r"temple"]),
    "Royal rites (coronation, king's welfare)": dict(sa=[r"राज्याभिषेक", r"राजकर्म", r"पुष्याभिषेक"], ia=[r"rājyābhiṣek", r"rājakarm"], en=[r"king'?s? (welfare|power)", r"coronation", r"royal"]),
    "Initiation (dīkṣā)": dict(sa=[r"दीक्षा"], ia=[r"dīkṣāvidh", r"dīkṣāṃ dadyāt", r"dīkṣāmaṇḍap"], en=[r"initiation \(diksha\)", r"diksha", r"dīkṣā"]),
    "Festivals and vows (vrata, festival days)": dict(sa=[r"व्रतविधि", r"व्रतं चरे", r"उत्सव", r"नवरात्र", r"शिवरात्र", r"एकादश्याम्", r"एकादशीव्रत"], ia=[r"utsav", r"navarātr", r"śivarātr", r"ekādaśyām", r"vratavidh"], en=[r"festival", r"\bvow\b", r"navaratri", r"sivaratri", r"ekadasi"]),
    "Specific day / lunar day / constellation / eclipse": dict(sa=[r"तिथौ", r"तिथिषु", r"नक्षत्रे", r"(सूर्य|चन्द्र)ग्रहण", r"उपराग", r"चतुर्दश्याम्", r"अष्टम्याम्", r"पूर्णिमायाम्", r"संक्रान्त"], ia=[r"tithau", r"tithiṣu", r"nakṣatre", r"sūryagrahaṇ", r"candragrahaṇ", r"uparāg", r"caturdaśyām", r"aṣṭamyām", r"pūrṇimāyām", r"saṃkrānt"], en=[r"lunar day", r"constellation", r"eclipse", r"full moon day", r"new moon day"]),
    "Any time — rite for a particular wish (kāmya)": dict(sa=[r"काम्य", r"कामः", r"कामस्य", r"कामेन", r"इच्छन्"], ia=[r"kāmy", r"kāmaḥ"], en=[r"one who desires", r"for (the )?attainment of", r"desiring"]),
}

# ------------------------------------------------------------------ HOW (mode of use)
HOW = {
    "Recited as litany in sacrifice (śastra)": dict(sa=[r"शस्त्र", r"शंसे", r"शंसति"], ia=[r"śastr", r"śaṃs"], en=[r"litany", r"recited by the hotr", r"sastra"]),
    "Recited as offering verse (yājyā)": dict(sa=[r"याज्य"], ia=[r"yājy"], en=[r"offering[- ]verse", r"yajya"]),
    "Recited as invitatory verse (puronuvākyā / anuvākyā)": dict(sa=[r"पुरोनुवाक्य", r"अनुवाक्य"], ia=[r"puronuvāky", r"anuvāky"], en=[r"invitatory", r"anuvakya", r"puronuvakya"]),
    "Sung as a chant (sāman / stotra of the Udgātṛ)": dict(sa=[r"स्तोत्रे", r"साम्नि", r"सामगान", r"गेयम्", r"उद्गात"], ia=[r"sāman", r"udgāt", r"stotr(e|am)\b"], en=[r"chant(ed|s)?\b", r"saman", r"sung\b", r"udgatr"]),
    "Fire oblation (homa / āhuti, with svāhā)": dict(sa=[r"होम", r"जुहो", r"जुहुया", r"हुत्वा", r"आहुति", r"स्वाहाकार"], ia=[r"hom", r"juho", r"juhuy", r"hutvā", r"āhut"], en=[r"oblation", r"offer(s|ed|ing)? (ghee|butter|into the fire)", r"pours? (ghee|butter)", r"sacrifices? into the fire", r"homa"]),
    "Muttered repetition (japa)": dict(sa=[r"जप", r"जपेत्", r"जपति"], ia=[r"jap"], en=[r"mutter", r"japa", r"repeat(s|ed)? (silently|the)", r"recite[sd]? \d+ times"]),
    "Addressing / consecrating an object (abhimantraṇa)": dict(sa=[r"अभिमन्त्र", r"अनुमन्त्र"], ia=[r"abhimantr", r"anumantr"], en=[r"address(es|ed)? (the|it)", r"consecrat(es|ed) (the|it) with", r"pronounc(es|ed) over"]),
    "Standing worship / adoration (upasthāna)": dict(sa=[r"उपस्थान", r"उपतिष्ठ"], ia=[r"upasthān", r"upatiṣṭh"], en=[r"worships? (the|it) standing", r"adores?", r"upasthana"]),
    "Sprinkling / purification (prokṣaṇa, mārjana)": dict(sa=[r"प्रोक्ष", r"मार्जन", r"अभ्युक्ष", r"अवोक्ष", r"पावयति"], ia=[r"prokṣ", r"mārjan", r"abhyukṣ"], en=[r"sprinkl", r"purif"]),
    "Bathing / ablution (snāna, abhiṣeka)": dict(sa=[r"स्नान", r"स्नापय", r"अभिषि", r"अभिषेक", r"आप्लाव"], ia=[r"snān", r"abhiṣ"], en=[r"bath", r"ablution", r"wash", r"anoint"]),
    "Touching (ālambhana, abhimarśana)": dict(sa=[r"आलभ", r"अभिमृश", r"स्पृश", r"संस्पृश"], ia=[r"ālabh", r"abhimṛś", r"spṛś"], en=[r"touch(es|ed|ing)"]),
    "Binding an amulet (maṇi-bandhana)": dict(sa=[r"मणि", r"बध्ना", r"बन्धन", r"प्रतिसर"], ia=[r"maṇiṃ", r"maṇim", r"badhnāti", r"badhnīyāt", r"pratisar"], en=[r"amulet", r"binds? (on|an)", r"talisman"]),
    "Giving consecrated food or drink (prāśana)": dict(sa=[r"प्राशय", r"प्राश्ना", r"भक्ष", r"पाययति", r"पिबति"], ia=[r"prāśay", r"prāśnāti", r"prāśnīyāt", r"bhakṣay", r"pāyay"], en=[r"eat(s|en)?\b", r"drink(s)?\b", r"to eat", r"to drink", r"feed(s)?\b"]),
    "Kindling / placing fire-sticks (samidh, agni-manthana)": dict(sa=[r"समिध", r"मन्थन", r"इध्म", r"अग्निं प्रणय"], ia=[r"samidh", r"manthan", r"idhm"], en=[r"fuel", r"fire[- ]sticks?", r"kindl", r"churning of fire"]),
    "Water offering (tarpaṇa, arghya)": dict(sa=[r"तर्पण", r"अर्घ्य", r"उदकाञ्जलि", r"उदकं ददा"], ia=[r"tarpaṇ", r"arghy"], en=[r"libation of water", r"water[- ]offering", r"tarpana", r"arghya"]),
    "Ritual action formula (yajus spoken while performing an act)": dict(sa=[], ia=[], en=[]),
    "Recitation of praise (stotra / pāṭha)": dict(sa=[r"स्तोत्रं पठे", r"स्तवं", r"स्तवराज", r"पाठ", r"पठे", r"पठन"], ia=[r"stotr", r"stav", r"pāṭh", r"paṭh"], en=[r"hymn of praise", r"stotra", r"recit(e|ation) of (this|the) (hymn|praise)", r"read(s|ing)? (this|the)"]),
    "Protective recitation (kavaca, rakṣā)": dict(sa=[r"कवच", r"रक्षाबन्ध"], ia=[r"kavac"], en=[r"kavacha", r"armour", r"protective"]),
    "Placing on the body (nyāsa)": dict(sa=[r"न्यास", r"न्यसे"], ia=[r"nyās", r"nyase"], en=[r"nyasa", r"placing (it )?on the (limbs|body)"]),
    "Meditation / visualisation (dhyāna, upāsanā)": dict(sa=[r"ध्यान", r"ध्याये", r"उपासीत", r"उपासना", r"चिन्तये"], ia=[r"dhyān", r"dhyāye", r"upāsīt", r"upāsan"], en=[r"meditat", r"contemplat", r"visuali"]),
    "Worship with offerings (pūjā)": dict(sa=[r"पूजा", r"पूजये", r"अर्चये", r"अर्चन", r"नैवेद्य", r"उपचार"], ia=[r"pūj", r"arcan"], en=[r"worship", r"puja", r"offerings of flowers"]),
    "Diagram / yantra / maṇḍala": dict(sa=[r"यन्त्रं", r"यन्त्रे", r"मण्डलं लिख", r"मण्डले पूज", r"चक्रं लिख"], ia=[r"yantraṃ", r"yantre", r"maṇḍalaṃ likh", r"cakraṃ likh"], en=[r"yantra", r"mandala", r"diagram"]),
    "Study / continuous recitation (svādhyāya, pārāyaṇa)": dict(sa=[r"पारायण", r"अध्ययन"], ia=[r"pārāyaṇ", r"adhyayan"], en=[r"continuous recitation", r"parayana", r"studied"]),
}

# ------------------------------------------------------------------ PURPOSE
PURPOSE = {
    "Worship / praise of the deity": dict(sa=[r"स्तुति", r"स्तुत्य", r"प्रीत्य", r"प्रीतये"], ia=[r"prītyartham", r"prīṇāti"], en=[r"praise", r"to the gods?\b", r"in praise of", r"hymn to"]),
    "Health / healing of disease": dict(sa=[r"रोग", r"व्याधि", r"ज्वर", r"तक्म", r"यक्ष्म", r"भैषज्य", r"आरोग्य", r"विषनाश", r"विषहर", r"विषापह", r"सर्पविष", r"विषचिकित्स", r"कृमि", r"किलास", r"चिकित्स"], ia=[r"\broga", r"vyādhi", r"jvar", r"takm", r"yakṣm", r"bhaiṣajy", r"ārogy", r"kṛmi", r"kilās", r"viṣanāś", r"sarpaviṣ"], en=[r"disease", r"fever", r"cure", r"heal", r"poison", r"worms", r"leprosy", r"cough", r"wound", r"illness", r"sick", r"medicin", r"remed", r"takman", r"yaksma", r"consumption", r"dropsy", r"jaundice", r"headache", r"ophthalm", r"bleeding", r"snake", r"serpent'?s? (bite|poison)"]),
    "Long life / averting untimely death": dict(sa=[r"आयुष्य", r"आयुष्काम", r"आयुर्वृद्धि", r"दीर्घायु", r"शतायु", r"मृत्युञ्जय", r"अपमृत्यु", r"अकालमृत्यु"], ia=[r"āyuṣy", r"āyuṣkām", r"dīrghāy", r"śatāy", r"mṛtyuñjay", r"apamṛty"], en=[r"long life", r"length of life", r"longevity", r"from death", r"against death", r"old age", r"hundred (years|autumns)"]),
    "Children / progeny / safe pregnancy": dict(sa=[r"पुत्रकाम", r"पुत्रार्थ", r"पुत्रप्राप्ति", r"पुत्रलाभ", r"पुत्रजनन", r"प्रजाकाम", r"प्रजार्थ", r"प्रजालाभ", r"गर्भरक्षा", r"गर्भार्थ", r"गर्भकाम", r"गर्भधारण", r"गर्भाधान", r"गर्भस्राव", r"सन्तान", r"अपत्यकाम"], ia=[r"putrakām", r"prajākām", r"prajārth", r"garbh", r"santān", r"apatyakām", r"pumāṃs"], en=[r"offspring", r"progeny", r"children", r"son\b", r"sons\b", r"pregnan", r"embryo", r"fertil", r"conception"]),
    "Marriage, love and harmony": dict(sa=[r"विवाह", r"सौभाग्य", r"वशीकरण", r"पतिकाम", r"स्त्रीकाम", r"संमनस", r"सांमनस्य", r"संज्ञानकाम"], ia=[r"vivāh", r"saubhāgy", r"vaśīkaraṇ", r"sāṃmanasy", r"saṃjñānakām", r"patikām", r"strīkām"], en=[r"\blove\b", r"husband", r"wife", r"marri", r"harmony", r"concord", r"affection", r"union of", r"woman'?s? (love|favour)", r"a woman"]),
    "Wealth, prosperity and success": dict(sa=[r"धनकाम", r"धनार्थ", r"धनप्राप्ति", r"धनलाभ", r"श्रीकाम", r"लक्ष्मी", r"ऐश्वर्य", r"पुष्टिकाम", r"पौष्टिक", r"समृद्धि", r"वाणिज्य", r"सम्पत्ति", r"अर्थसिद्धि", r"अर्थलाभ"], ia=[r"dhanakām", r"dhanārth", r"śrīkām", r"puṣṭikām", r"pauṣṭik", r"samṛddh", r"aiśvaryakām", r"vāṇijy", r"rayikām", r"bhūtikām"], en=[r"wealth", r"prosperity", r"riches", r"success", r"fortune", r"trade", r"gain", r"abundance", r"plenty", r"thriv"]),
    "Cattle, crops and food": dict(sa=[r"पशुकाम", r"पशुपुष्टि", r"गोपुष्टि", r"कृषि", r"अन्नकाम", r"अन्नाद्य", r"सस्य"], ia=[r"paśukām", r"paśupuṣṭ", r"kṛṣikarm", r"annakām", r"annādyakām", r"sasy"], en=[r"cattle", r"\bcows?\b", r"kine", r"crops?", r"grain", r"barley", r"\bfood\b", r"pasture", r"horses"]),
    "Protection from harm, demons and sorcery": dict(sa=[r"रक्षा", r"रक्षोघ्न", r"रक्षोहण", r"राक्षस", r"पिशाच", r"अभय", r"कृत्यापरिहरण", r"कृत्यादूषण", r"ग्रहपीडा", r"बालग्रह", r"भूतबाधा", r"भूतप्रेत", r"यातुधान"], ia=[r"rakṣoghn", r"rakṣohaṇ", r"rākṣas", r"piśāc", r"abhay", r"kṛtyā", r"yātudhān", r"svastyayan"], en=[r"protect", r"demons?", r"sorcer", r"witchcraft", r"rakshas", r"pisacas?", r"evil spirits?", r"safety", r"against (the )?(evil|harm)", r"fiends?", r"guard"]),
    "Victory, power and kingship": dict(sa=[r"विजय", r"जयकाम", r"जयार्थ", r"शत्रुनाश", r"शत्रुजय", r"सपत्नक्षय", r"राज्यकाम", r"राज्यलाभ", r"राज्यप्राप्ति", r"राज्ञः", r"सेनाजय"], ia=[r"vijay", r"jayakām", r"śatru", r"sapatn", r"rājyakām", r"saṃgrām", r"saṅgrām"], en=[r"victory", r"enemies", r"enemy", r"rival", r"conquer", r"king", r"sovereign", r"royal", r"battle", r"superiority"]),
    "Expiation of sin or ritual fault": dict(sa=[r"प्रायश्चित्त", r"पाप", r"एनस", r"स्तेय", r"ब्रह्महत्य", r"किल्बिष", r"दुरित"], ia=[r"prāyaścitt", r"pāpa", r"enas", r"kilbiṣ", r"durit"], en=[r"expiat", r"sin\b", r"sins\b", r"guilt", r"atone", r"fault", r"transgression"]),
    "Purification": dict(sa=[r"शुद्ध", r"पवित्र", r"पावन", r"शौच", r"शोधन"], ia=[r"śuddh", r"pāvan", r"śaucakām"], en=[r"purif", r"cleans", r"pure\b"]),
    "Knowledge, intellect, speech and memory": dict(sa=[r"मेधाजनन", r"मेधाकाम", r"मेधार्थ", r"मेधावृद्धि", r"प्रज्ञाकाम", r"विद्याकाम", r"विद्याप्राप्ति", r"बुद्धिवृद्धि", r"वाक्सिद्धि", r"ब्रह्मवर्चस"], ia=[r"medhājanan", r"medhākām", r"medhāyai", r"prajñākām", r"vidyākām", r"brahmavarcas"], en=[r"wisdom", r"intellect", r"knowledge", r"learning", r"memory", r"intelligence", r"speech", r"eloquence", r"sacred lore", r"brilliance"]),
    "Liberation and spiritual realisation": dict(sa=[r"मोक्ष", r"मुक्ति", r"कैवल्य", r"ब्रह्मज्ञान", r"आत्मज्ञान", r"निर्वाण", r"परमपद", r"सायुज्य"], ia=[r"mokṣ", r"mukt", r"kaivaly", r"brahmajñān", r"ātmajñān"], en=[r"liberation", r"release from (rebirth|samsara)", r"moksha", r"realisation", r"realization", r"union with (the )?(supreme|brahman)", r"immortality"]),
    "Peace and averting misfortune (śānti)": dict(sa=[r"शान्ति", r"अद्भुत", r"दुःस्वप्न", r"दुष्वप्न", r"अरिष्ट", r"उत्पात", r"निर्ऋति", r"अलक्ष्मी"], ia=[r"śānt", r"adbhut", r"ariṣṭ", r"nirṛt"], en=[r"peace", r"avert", r"misfortune", r"evil dream", r"bad dream", r"omen", r"portent", r"calamit", r"ill[- ]luck", r"nirrti"]),
    "Rain and weather": dict(sa=[r"वृष्टि", r"वर्षकाम", r"पर्जन्य"], ia=[r"vṛṣṭi", r"vṛṣṭikām", r"parjany"], en=[r"\brain\b", r"rains\b", r"weather", r"parjanya", r"storm"]),
    "Hostile magic (abhicāra) — as described in the text": dict(sa=[r"अभिचार", r"मारण", r"उच्चाटन", r"विद्वेषण", r"स्तम्भन", r"द्विषन्त"], ia=[r"abhicār", r"māraṇ", r"uccāṭan", r"vidveṣaṇ", r"stambhan"], en=[r"imprecation", r"curse", r"against (an )?enem(y|ies)", r"hostile", r"destruction of", r"to destroy", r"witchcraft against"]),
    "Ancestors' welfare": dict(sa=[r"पितृ", r"पितर", r"स्वधा", r"श्राद्ध"], ia=[r"pitṛ", r"pitar", r"svadh", r"śrāddh"], en=[r"fathers", r"ancestors", r"manes", r"the dead"]),
    "Heaven and the next world": dict(sa=[r"स्वर्ग", r"स्वर्लोक", r"परलोक"], ia=[r"svarg", r"svarlok", r"paralok"], en=[r"heaven", r"next world", r"world of (the )?(fathers|gods)", r"svarga"]),
    "Supernatural attainments (siddhi)": dict(sa=[r"सिद्धि", r"सिद्ध्य"], ia=[r"siddh"], en=[r"siddhi", r"supernatural power", r"perfection of the mantra"]),
    "Removal of obstacles": dict(sa=[r"विघ्न"], ia=[r"vighn"], en=[r"obstacle", r"impediment"]),
    "Completion of the rite (part of a larger ceremony)": dict(sa=[], ia=[], en=[]),
}

DIMS = {"how": HOW, "when": WHEN, "purpose": PURPOSE}


def _compile(table, key):
    def mk(c):
        if key == "en" and not c.startswith("\\b"):
            c = r"\b" + c
        return re.compile(c)
    return {lab: [mk(c) for c in cues[key]] for lab, cues in table.items() if cues[key]}


_C = {dim: {k: _compile(t, k) for k in ("sa", "ia", "en")} for dim, t in DIMS.items()}


def classify(text, script="en", dims=("how", "when", "purpose")):
    """Return {dim: [labels]} found in text. script: 'sa' (Devanagari), 'ia' (IAST), 'en' (English)."""
    t = text if script == "sa" else text.lower()
    out = {}
    for dim in dims:
        hits = []
        for lab, pats in _C[dim][script].items():
            if any(p.search(t) for p in pats):
                hits.append(lab)
        out[dim] = hits
    return out


ALL_LABELS = {dim: list(t.keys()) for dim, t in DIMS.items()}
