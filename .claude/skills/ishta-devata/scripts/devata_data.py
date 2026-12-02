"""Reference tables shared by the Ishta Devata scripts.

Every mapping here is labelled with the tradition it comes from, because the
traditions disagree and the skill's job is to show the person *which* rule
produced *which* answer. See references/methods-and-sources.md for citations.
"""

SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]
SIGNS_HI = [
    "Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya",
    "Tula", "Vrischika", "Dhanu", "Makara", "Kumbha", "Meena",
]

PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
PLANETS_HI = {
    "Sun": "Surya", "Moon": "Chandra", "Mars": "Mangal (Kuja)", "Mercury": "Budh",
    "Jupiter": "Guru (Brihaspati)", "Venus": "Shukra", "Saturn": "Shani",
    "Rahu": "Rahu", "Ketu": "Ketu",
}

# Sign lords. Scorpio and Aquarius have co-lords (Ketu, Rahu) in the Jaimini system.
SIGN_LORDS = {
    0: ["Mars"], 1: ["Venus"], 2: ["Mercury"], 3: ["Moon"], 4: ["Sun"], 5: ["Mercury"],
    6: ["Venus"], 7: ["Mars", "Ketu"], 8: ["Jupiter"], 9: ["Saturn"], 10: ["Saturn", "Rahu"],
    11: ["Jupiter"],
}

EXALTATION = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3, "Venus": 11,
              "Saturn": 6, "Rahu": 1, "Ketu": 7}
DEBILITATION = {p: (s + 6) % 12 for p, s in EXALTATION.items()}
OWN_SIGNS = {"Sun": [4], "Moon": [3], "Mars": [0, 7], "Mercury": [2, 5], "Jupiter": [8, 11],
             "Venus": [1, 6], "Saturn": [9, 10], "Rahu": [10], "Ketu": [7]}

# Naisargika (natural) relationships, BPHS ch. 3. Nodes follow the maxim
# "Shanivat Rahu, Kujavat Ketu" (Rahu acts like Saturn, Ketu like Mars).
FRIENDS = {
    "Sun": ["Moon", "Mars", "Jupiter"], "Moon": ["Sun", "Mercury"],
    "Mars": ["Sun", "Moon", "Jupiter"], "Mercury": ["Sun", "Venus"],
    "Jupiter": ["Sun", "Moon", "Mars"], "Venus": ["Mercury", "Saturn"],
    "Saturn": ["Mercury", "Venus"],
}
ENEMIES = {
    "Sun": ["Venus", "Saturn"], "Moon": [], "Mars": ["Mercury"], "Mercury": ["Moon"],
    "Jupiter": ["Mercury", "Venus"], "Venus": ["Sun", "Moon"], "Saturn": ["Sun", "Moon", "Mars"],
}
FRIENDS["Rahu"], ENEMIES["Rahu"] = FRIENDS["Saturn"], ENEMIES["Saturn"]
FRIENDS["Ketu"], ENEMIES["Ketu"] = FRIENDS["Mars"], ENEMIES["Mars"]

NATURAL_BENEFICS = {"Jupiter", "Venus", "Mercury", "Moon"}
# Signs owned by natural malefics (Sun, Mars, Saturn). Used for the
# "Saturn (or Venus) in a malefic sign -> kshudra devata" rule.
MALEFIC_SIGNS = {0, 4, 7, 9, 10}

MOVABLE, FIXED, DUAL = {0, 3, 6, 9}, {1, 4, 7, 10}, {2, 5, 8, 11}

# ---------------------------------------------------------------------------
# Planet -> deity, by tradition
# ---------------------------------------------------------------------------
# "jaimini": Jaimini Upadesa Sutras 1.2.72-82 (B. S. Rao) and BPHS 33.63-74 (Santhanam) /
#            Khemaraj Sanskrit ch.9 v.66-79 — all verified in the book scans.
#            These are the rules astrologers use for the Ishta Devata.
# "avatar":  BPHS ch. 2 (Avatara-kathana): Vishnu's incarnations from the grahas.
#            Use for people of Vaishnava temperament.
# "mahavidya": Tantric correspondence of the ten Mahavidyas (lists vary).
# "popular": Forms commonly prescribed by modern astrologers for remedies.
PLANET_DEITY = {
    "Sun": {
        "jaimini": "Shiva",
        "jaimini_note": "Sun with Ketu -> Shiva (Jaimini 1.2.72 'Ravi-Ketubhyam Shive bhaktih'; BPHS 33.63-74); the Sun alone is read the same way by later teachers",
        "avatar": "Rama", "mahavidya": "Matangi", "popular": ["Surya Narayana", "Gayatri"],
    },
    "Moon": {
        "jaimini": "Gauri (Parvati)",
        "jaimini_note": "Moon -> Gauri, Shiva's consort (Jaimini 1.2.73; BPHS 33.63-74, Moon with Ketu)",
        "avatar": "Krishna", "mahavidya": "Bhuvaneshwari", "popular": ["Parvati", "Lalita", "Annapurna"],
    },
    "Mars": {
        "jaimini": "Skanda (Kartikeya / Murugan / Subrahmanya)",
        "jaimini_note": "Mars -> Skanda (Jaimini 1.2.75; BPHS 33.63-74, Mars with Ketu -> Subramanya)",
        "avatar": "Narasimha", "mahavidya": "Bagalamukhi", "popular": ["Hanuman"],
    },
    "Mercury": {
        "jaimini": "Vishnu",
        "jaimini_note": "Mercury and Saturn -> Vishnu (Jaimini 1.2.76)",
        "avatar": "Buddha", "mahavidya": "Tripura Sundari (Shodashi)", "popular": ["Vishnu", "Ganesha"],
    },
    "Jupiter": {
        "jaimini": "Samba Sadashiva (Shiva with Amba)",
        "jaimini_note": "Jupiter -> Samba Shiva (Jaimini 1.2.77)",
        "avatar": "Vamana", "mahavidya": "Tara", "popular": ["Dakshinamurthy", "Dattatreya", "Guru"],
    },
    "Venus": {
        "jaimini": "Lakshmi",
        "jaimini_note": "Venus -> Lakshmi (Jaimini 1.2.74; BPHS 33.63-74, Venus with Ketu, 'and a wealthy person')",
        "avatar": "Parashurama", "mahavidya": "Kamala", "popular": ["Mahalakshmi", "Annapurna"],
    },
    "Saturn": {
        "jaimini": "Vishnu",
        "jaimini_note": ("Mercury and Saturn -> Vishnu (Jaimini 1.2.76); but Saturn in a "
                         "malefic sign -> kshudra devata (Jaimini 1.2.80; BPHS 33.63-74)"),
        "avatar": "Kurma", "mahavidya": "Kali", "popular": ["Narayana", "Hanuman", "Shani"],
    },
    "Rahu": {
        "jaimini": "Durga (in her Tamasic form)",
        "jaimini_note": "Rahu -> 'tamasyam Durgayam ca' (Jaimini 1.2.78; B. S. Rao: 'evil spirits and Durga'); BPHS 33.63-74: 'Durga or some mean deity'",
        "avatar": "Varaha", "mahavidya": "Chhinnamasta", "popular": ["Durga", "Kali", "Chamunda"],
    },
    "Ketu": {
        "jaimini": "Ganesha (or Skanda)",
        "jaimini_note": "Ketu -> Ganesa and Kumaraswami/Skanda (Jaimini 1.2.79); BPHS 33.63-74: Ketu alone -> Subramanya or Ganesa; Sanskrit adds Heramba",
        "avatar": "Matsya", "mahavidya": "Dhumavati", "popular": ["Ganesha"],
    },
}

KSHUDRA_NOTE = (
    "kshudra devata = 'lesser deity': village/clan/guardian deities, ancestral or nature "
    "spirits. Traditional advice is not to fear this but to (1) honour the Kula Devata and "
    "Grama Devata faithfully, and (2) take the next indicator (lord of the house / other "
    "planets) as the deity for the soul's path. Avoid spirit-tantra without a qualified guru."
)

# Practice details per deity family (widely used, non-initiatory mantras only).
DEITY_PRACTICE = {
    "Shiva": {
        "mantras": ["Om Namah Shivaya", "Maha Mrityunjaya mantra"],
        "texts": ["Shiva Panchakshara Stotram", "Rudrashtakam", "Shri Rudram"],
        "days": "Monday, Pradosh (13th tithi), Masik Shivaratri, Mahashivaratri",
        "offerings": "water/milk abhisheka, bilva leaves, white flowers, vibhuti",
    },
    "Samba Sadashiva": {
        "mantras": ["Om Namah Shivaya", "Om Namo Bhagavate Dakshinamurtaye"],
        "texts": ["Dakshinamurthy Stotram", "Shiva Sahasranama"],
        "days": "Monday and Thursday, Pradosh",
        "offerings": "bilva, yellow & white flowers, worship of Shiva-Parvati together",
    },
    "Gauri": {
        "mantras": ["Om Gauryai Namah", "Sarva Mangala Mangalye (Devi stuti)"],
        "texts": ["Lalita Sahasranama", "Saundarya Lahari"],
        "days": "Monday, Friday, Tritiya (Teej), Navaratri",
        "offerings": "kumkum, red/white flowers, sweets, kheer",
    },
    "Skanda": {
        "mantras": ["Om Saravanabhavaya Namah", "Om Sharavanabhavaya Namah"],
        "texts": ["Skanda Shashti Kavacham", "Subrahmanya Bhujangam"],
        "days": "Tuesday, Shashti (6th tithi), Skanda Shashti, Thaipusam",
        "offerings": "red flowers, panchamritam, lamps with ghee",
    },
    "Vishnu": {
        "mantras": ["Om Namo Narayanaya", "Om Namo Bhagavate Vasudevaya"],
        "texts": ["Vishnu Sahasranama", "Narayana Kavacham"],
        "days": "Thursday, Ekadashi",
        "offerings": "tulsi leaves, yellow flowers, sandal paste",
    },
    "Lakshmi": {
        "mantras": ["Om Shreem Mahalakshmyai Namah"],
        "texts": ["Shri Suktam", "Kanakadhara Stotram", "Mahalakshmi Ashtakam"],
        "days": "Friday, Diwali, Varalakshmi Vratam, Sharad Purnima",
        "offerings": "lotus or pink flowers, ghee lamp, white sweets, cleanliness of home",
    },
    "Durga": {
        "mantras": ["Om Dum Durgayai Namah", "Ya Devi Sarvabhuteshu (Devi stuti)"],
        "texts": ["Durga Saptashati (Devi Mahatmya)", "Argala Stotram", "Durga Chalisa"],
        "days": "Tuesday, Friday, Ashtami, Navaratri",
        "offerings": "red flowers (hibiscus), red cloth, lamps",
        "caution": "Fierce/tamasic forms (Kali, Chamunda) and bija-mantra sadhana need a guru.",
    },
    "Ganesha": {
        "mantras": ["Om Gam Ganapataye Namah", "Vakratunda Mahakaya..."],
        "texts": ["Ganapati Atharvashirsha", "Sankatanashana Ganesha Stotram"],
        "days": "Wednesday, Tuesday, Chaturthi (Sankashti), Ganesh Chaturthi",
        "offerings": "durva grass, modak/laddu, red flowers",
    },
    "Rama": {
        "mantras": ["Shri Ram Jai Ram Jai Jai Ram", "Om Shri Ramaya Namah"],
        "texts": ["Ram Raksha Stotra", "Sundarakanda", "Ramacharitamanas"],
        "days": "Sunday, Navami, Ram Navami",
        "offerings": "tulsi, yellow flowers",
    },
    "Krishna": {
        "mantras": ["Om Namo Bhagavate Vasudevaya", "Hare Krishna maha-mantra"],
        "texts": ["Bhagavad Gita", "Madhurashtakam", "Bhagavata Purana (10th canto)"],
        "days": "Monday, Ekadashi, Janmashtami",
        "offerings": "tulsi, butter/milk sweets, flute music, kirtan",
    },
    "Narasimha": {
        "mantras": ["Om Namo Bhagavate Narasimhaya"],
        "texts": ["Narasimha Kavacham", "Lakshmi Narasimha Karavalamba Stotram"],
        "days": "Tuesday, Saturday, Chaturdashi, Narasimha Jayanti",
        "offerings": "panakam (jaggery water), red flowers",
    },
    "Hanuman": {
        "mantras": ["Om Hanumate Namah", "Om Ham Hanumate Namah"],
        "texts": ["Hanuman Chalisa", "Bajrang Baan", "Sundarakanda"],
        "days": "Tuesday and Saturday, Hanuman Jayanti",
        "offerings": "sindoor with oil, jaggery & gram, red flowers",
    },
    "Surya": {
        "mantras": ["Om Suryaya Namah", "Om Ghrini Suryaya Namah", "Gayatri mantra"],
        "texts": ["Aditya Hridayam", "Surya Ashtakam"],
        "days": "Sunday, Saptami, Makar Sankranti, Chhath",
        "offerings": "arghya (water) at sunrise, red flowers, Surya Namaskar",
    },
    "Saraswati": {
        "mantras": ["Om Aim Saraswatyai Namah"],
        "texts": ["Saraswati Vandana (Ya Kundendu)", "Saraswati Stotram"],
        "days": "Wednesday, Thursday, Vasant Panchami",
        "offerings": "white flowers, books & instruments placed before her",
    },
    "Dattatreya": {
        "mantras": ["Om Dram Dattatreyaya Namah", "Digambara Digambara Shripada Vallabha Digambara"],
        "texts": ["Guru Charitra", "Datta Stavam"],
        "days": "Thursday, Datta Jayanti",
        "offerings": "yellow flowers, service to teachers and cows",
    },
    "Kshudra": {
        "mantras": ["(Kula Devata's own mantra from family elders)"],
        "texts": ["Kula Devata / Grama Devata worship as per family custom", "Hanuman Chalisa or Bhairava worship for protection"],
        "days": "As per family/village tradition; Amavasya for ancestors (pitri tarpana)",
        "offerings": "as per family tradition",
    },
}

# Which practice entry to use for each Jaimini deity string / planet.
PLANET_PRACTICE_KEY = {
    "Sun": "Shiva", "Moon": "Gauri", "Mars": "Skanda", "Mercury": "Vishnu",
    "Jupiter": "Samba Sadashiva", "Venus": "Lakshmi", "Saturn": "Vishnu",
    "Rahu": "Durga", "Ketu": "Ganesha",
}
AVATAR_PRACTICE_KEY = {"Rama": "Rama", "Krishna": "Krishna", "Narasimha": "Narasimha"}

# Short notes on the Atmakaraka (soul significator) — common Jaimini/SJC teaching.
AK_LESSON = {
    "Sun": "lesson of ego and pride; the soul must learn humility and right leadership",
    "Moon": "lesson of emotions and attachment; the soul must learn care without clinging",
    "Mars": "lesson of anger and force; the soul must turn aggression into courage and protection",
    "Mercury": "lesson of speech and intellect; the soul must learn truthful, careful speech",
    "Jupiter": "lesson of knowledge and guidance; the soul must respect teachers and avoid self-righteousness",
    "Venus": "lesson of desire and relationships; the soul must purify love and pleasure",
    "Saturn": "lesson of sorrow and duty; the soul must learn patience, service and detachment",
    "Rahu": "lesson of illusion and obsession; the soul must see through deception (including its own)",
}

# Presiding deities of the 27 nakshatras (Taittiriya Brahmana / Vedanga Jyotisha).
NAKSHATRAS = [
    ("Ashwini", "Ashwini Kumaras"), ("Bharani", "Yama"), ("Krittika", "Agni"),
    ("Rohini", "Prajapati (Brahma)"), ("Mrigashira", "Soma (Chandra)"), ("Ardra", "Rudra"),
    ("Punarvasu", "Aditi"), ("Pushya", "Brihaspati"), ("Ashlesha", "Sarpas (Nagas)"),
    ("Magha", "Pitris (ancestors)"), ("Purva Phalguni", "Bhaga"), ("Uttara Phalguni", "Aryaman"),
    ("Hasta", "Savitr"), ("Chitra", "Tvashtr (Vishvakarma)"), ("Swati", "Vayu"),
    ("Vishakha", "Indra-Agni"), ("Anuradha", "Mitra"), ("Jyeshtha", "Indra"),
    ("Mula", "Nirriti"), ("Purva Ashadha", "Apas (the Waters)"), ("Uttara Ashadha", "Vishvedevas"),
    ("Shravana", "Vishnu"), ("Dhanishta", "Ashta Vasus"), ("Shatabhisha", "Varuna"),
    ("Purva Bhadrapada", "Aja Ekapada"), ("Uttara Bhadrapada", "Ahir Budhnya"), ("Revati", "Pushan"),
]

# Vimshamsha (D20) presiding deities, BPHS ch.6 sl.17-21 (Santhanam): odd signs, even signs.
# ("Megha" as printed by Santhanam; other editions read "Medha".) BPHS: D20 is for worship.
D20_ODD = ["Kali", "Gauri", "Jaya", "Lakshmi", "Vijaya", "Vimala", "Sati", "Tara",
           "Jwalamukhi", "Shweta", "Lalita", "Bagalamukhi", "Pratyangira", "Shachi",
           "Raudri", "Bhavani", "Varada", "Jaya", "Tripura", "Sumukhi"]
D20_EVEN = ["Daya", "Megha", "Chhinnashirsha", "Pishachini", "Dhumavati", "Matangi", "Bala",
            "Bhadra", "Aruna", "Anala", "Pingala", "Chuchchuka", "Ghora", "Varahi",
            "Vaishnavi", "Sita", "Bhuvaneshi", "Bhairavi", "Mangala", "Aparajita"]

WEEKDAY_LORD = ["Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Sun"]  # Mon..Sun

# A small gazetteer so common birthplaces work without a lookup.
# name -> (latitude, longitude, IANA time zone)
PLACES = {
    "delhi": (28.6139, 77.2090, "Asia/Kolkata"), "new delhi": (28.6139, 77.2090, "Asia/Kolkata"),
    "mumbai": (19.0760, 72.8777, "Asia/Kolkata"), "bombay": (19.0760, 72.8777, "Asia/Kolkata"),
    "kolkata": (22.5726, 88.3639, "Asia/Kolkata"), "calcutta": (22.5726, 88.3639, "Asia/Kolkata"),
    "chennai": (13.0827, 80.2707, "Asia/Kolkata"), "madras": (13.0827, 80.2707, "Asia/Kolkata"),
    "bengaluru": (12.9716, 77.5946, "Asia/Kolkata"), "bangalore": (12.9716, 77.5946, "Asia/Kolkata"),
    "hyderabad": (17.3850, 78.4867, "Asia/Kolkata"), "pune": (18.5204, 73.8567, "Asia/Kolkata"),
    "ahmedabad": (23.0225, 72.5714, "Asia/Kolkata"), "surat": (21.1702, 72.8311, "Asia/Kolkata"),
    "jaipur": (26.9124, 75.7873, "Asia/Kolkata"), "lucknow": (26.8467, 80.9462, "Asia/Kolkata"),
    "kanpur": (26.4499, 80.3319, "Asia/Kolkata"), "nagpur": (21.1458, 79.0882, "Asia/Kolkata"),
    "indore": (22.7196, 75.8577, "Asia/Kolkata"), "bhopal": (23.2599, 77.4126, "Asia/Kolkata"),
    "patna": (25.5941, 85.1376, "Asia/Kolkata"), "varanasi": (25.3176, 82.9739, "Asia/Kolkata"),
    "prayagraj": (25.4358, 81.8463, "Asia/Kolkata"), "allahabad": (25.4358, 81.8463, "Asia/Kolkata"),
    "ayodhya": (26.7922, 82.1998, "Asia/Kolkata"), "agra": (27.1767, 78.0081, "Asia/Kolkata"),
    "mathura": (27.4924, 77.6737, "Asia/Kolkata"), "haridwar": (29.9457, 78.1642, "Asia/Kolkata"),
    "dehradun": (30.3165, 78.0322, "Asia/Kolkata"), "chandigarh": (30.7333, 76.7794, "Asia/Kolkata"),
    "amritsar": (31.6340, 74.8723, "Asia/Kolkata"), "ludhiana": (30.9010, 75.8573, "Asia/Kolkata"),
    "jammu": (32.7266, 74.8570, "Asia/Kolkata"), "srinagar": (34.0837, 74.7973, "Asia/Kolkata"),
    "shimla": (31.1048, 77.1734, "Asia/Kolkata"), "guwahati": (26.1445, 91.7362, "Asia/Kolkata"),
    "bhubaneswar": (20.2961, 85.8245, "Asia/Kolkata"), "puri": (19.8135, 85.8312, "Asia/Kolkata"),
    "ranchi": (23.3441, 85.3096, "Asia/Kolkata"), "raipur": (21.2514, 81.6296, "Asia/Kolkata"),
    "visakhapatnam": (17.6868, 83.2185, "Asia/Kolkata"), "vijayawada": (16.5062, 80.6480, "Asia/Kolkata"),
    "tirupati": (13.6288, 79.4192, "Asia/Kolkata"), "madurai": (9.9252, 78.1198, "Asia/Kolkata"),
    "coimbatore": (11.0168, 76.9558, "Asia/Kolkata"), "kochi": (9.9312, 76.2673, "Asia/Kolkata"),
    "thiruvananthapuram": (8.5241, 76.9366, "Asia/Kolkata"), "mysuru": (12.2958, 76.6394, "Asia/Kolkata"),
    "mysore": (12.2958, 76.6394, "Asia/Kolkata"), "mangaluru": (12.9141, 74.8560, "Asia/Kolkata"),
    "goa": (15.4909, 73.8278, "Asia/Kolkata"), "panaji": (15.4909, 73.8278, "Asia/Kolkata"),
    "udaipur": (24.5854, 73.7125, "Asia/Kolkata"), "jodhpur": (26.2389, 73.0243, "Asia/Kolkata"),
    "gwalior": (26.2183, 78.1828, "Asia/Kolkata"), "ujjain": (23.1765, 75.7885, "Asia/Kolkata"),
    "kathmandu": (27.7172, 85.3240, "Asia/Kathmandu"), "dhaka": (23.8103, 90.4125, "Asia/Dhaka"),
    "karachi": (24.8607, 67.0011, "Asia/Karachi"), "lahore": (31.5204, 74.3587, "Asia/Karachi"),
    "colombo": (6.9271, 79.8612, "Asia/Colombo"), "singapore": (1.3521, 103.8198, "Asia/Singapore"),
    "dubai": (25.2048, 55.2708, "Asia/Dubai"), "london": (51.5074, -0.1278, "Europe/London"),
    "new york": (40.7128, -74.0060, "America/New_York"), "toronto": (43.6532, -79.3832, "America/Toronto"),
    "san francisco": (37.7749, -122.4194, "America/Los_Angeles"),
    "los angeles": (34.0522, -118.2437, "America/Los_Angeles"),
    "chicago": (41.8781, -87.6298, "America/Chicago"), "houston": (29.7604, -95.3698, "America/Chicago"),
    "sydney": (-33.8688, 151.2093, "Australia/Sydney"), "melbourne": (-37.8136, 144.9631, "Australia/Melbourne"),
}
