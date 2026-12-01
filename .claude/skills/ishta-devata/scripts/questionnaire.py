#!/usr/bin/env python3
"""Ishta Devata questionnaire — devotional-inclination interview and scorer.

The tradition (Ramakrishna, Vivekananda, and most living gurus) holds that the
Ishta Devata is the form of the Divine the heart is *already* drawn to; the
chart only points at it. This interview gathers those spontaneous signs and
scores them, so it can be used alone (no birth details) or to cross-check a
chart reading.

  python3 questionnaire.py --print              # show all questions (markdown)
  python3 questionnaire.py --answers "1a,2c,3b,3f,4a,..."   # score (multi-select ok)
  python3 questionnaire.py --answers "..." --chart-deity Vishnu   # compare with chart
  add --json for machine-readable output

Answer codes: question number + option letter. Several letters for one question
are allowed (e.g. "3bf"); each selected option counts. Skip a question by
leaving it out. Free-text answers should be mapped by Claude to the closest
option(s) before scoring.
"""
import argparse
import json
import re

DEITIES = {
    "shiva": ("Shiva", ["Sun", "Jupiter"]),
    "gauri": ("Gauri / Parvati / Lalita", ["Moon"]),
    "durga": ("Durga / Kali (fierce Mother)", ["Rahu", "Saturn"]),
    "lakshmi": ("Lakshmi", ["Venus"]),
    "saraswati": ("Saraswati", ["Mercury", "Jupiter"]),
    "vishnu": ("Vishnu / Narayana / Venkateshwara / Jagannath", ["Mercury", "Saturn"]),
    "rama": ("Rama", ["Sun"]),
    "krishna": ("Krishna", ["Moon"]),
    "narasimha": ("Narasimha", ["Mars"]),
    "hanuman": ("Hanuman", ["Mars", "Saturn"]),
    "ganesha": ("Ganesha", ["Ketu"]),
    "skanda": ("Skanda / Murugan / Kartikeya", ["Mars", "Ketu"]),
    "surya": ("Surya / Gayatri", ["Sun"]),
    "guru": ("Dattatreya / Dakshinamurthy / Guru", ["Jupiter"]),
}

# Sampradaya families: a chart deity and a felt deity in the same family are
# treated as agreeing (e.g. chart says Vishnu, heart says Krishna).
FAMILIES = {
    "Vaishnava (Vishnu and his avatars)": {"vishnu", "rama", "krishna", "narasimha"},
    "Shaiva (Shiva and his family)": {"shiva", "gauri", "ganesha", "skanda", "guru"},
    "Shakta (the Divine Mother)": {"durga", "gauri", "lakshmi", "saraswati"},
}

# weight: spontaneous, lifelong signs count most (3); preferences (2); temperament (1).
QUESTIONS = [
    {"q": "In sudden fear or trouble, whose name comes to your lips first, without thinking?", "w": 3, "o": [
        ("Shiva / Mahadev / Bholenath", {"shiva": 1}), ("Rama", {"rama": 1}),
        ("Krishna / Govinda / Radhe", {"krishna": 1}), ("Hanuman / Bajrangbali", {"hanuman": 1}),
        ("Mata Rani / Durga / Kali / Amma", {"durga": 1}), ("Lakshmi", {"lakshmi": 1}),
        ("Ganesha / Ganpati Bappa", {"ganesha": 1}), ("Murugan / Kartikeya / Subrahmanya", {"skanda": 1}),
        ("Narayana / Venkateshwara / Jagannath / Vitthal", {"vishnu": 1}),
        ("Guru / Datta / Sai / my spiritual teacher", {"guru": 1}),
        ("Saraswati", {"saraswati": 1}), ("Narasimha", {"narasimha": 1}),
        ("Parvati / Gauri / Lalita", {"gauri": 1}), ("Surya / Gayatri", {"surya": 1}),
    ]},
    {"q": "Which divine form have you felt drawn to since childhood — an image you kept looking at, or that seemed to look back at you?", "w": 3, "o": [
        ("Shiva (lingam, meditating yogi, Nataraja)", {"shiva": 1}), ("Rama (with bow, Sita, Lakshmana)", {"rama": 1}),
        ("Krishna (child, flute, Radha, Gita)", {"krishna": 1}), ("Hanuman", {"hanuman": 1}),
        ("Durga on her lion / Kali", {"durga": 1}), ("Lakshmi on the lotus", {"lakshmi": 1}),
        ("Ganesha", {"ganesha": 1}), ("Murugan with the vel / peacock", {"skanda": 1}),
        ("Vishnu reclining / Balaji / Jagannath", {"vishnu": 1}), ("Saraswati with the veena", {"saraswati": 1}),
        ("Narasimha", {"narasimha": 1}), ("Parvati / Annapurna / Lalita", {"gauri": 1}),
        ("The rising Sun", {"surya": 1}), ("Dattatreya / a guru-figure", {"guru": 1}),
    ]},
    {"q": "Have you had recurring dreams or visions with any of these symbols?", "w": 3, "o": [
        ("Bull (Nandi), snake on a neck, trident, lingam, ash, Kailash", {"shiva": 1}),
        ("Peacock feather, flute, cows, Yamuna, Vrindavan", {"krishna": 1}),
        ("Bow and arrow, Ayodhya, 'Ram' written", {"rama": 1}),
        ("Lion or tiger, red sari, many-armed goddess, weapons", {"durga": 1}),
        ("Owl, lotus, gold coins, elephants pouring water", {"lakshmi": 1}),
        ("Elephant, mouse, modak", {"ganesha": 1}),
        ("Monkey, mace (gada), flying over the sea", {"hanuman": 1}),
        ("Spear (vel), peacock, six faces, hill temple", {"skanda": 1}),
        ("Conch, discus (chakra), Garuda, ocean of milk, Tirupati hill", {"vishnu": 1}),
        ("Swan, veena, white lotus, books", {"saraswati": 1}),
        ("Lion-faced figure, pillar", {"narasimha": 1}),
        ("Blazing sun, fire, chariot of seven horses", {"surya": 1}),
        ("An old sage / ascetic teacher, three-headed figure with dogs", {"guru": 1}),
        ("Serene mother, crescent moon, Himalayas", {"gauri": 1}),
    ]},
    {"q": "Which festival stirs you emotionally (not just socially)?", "w": 2, "o": [
        ("Mahashivaratri / Shravan Mondays", {"shiva": 1}), ("Janmashtami / Holi in Braj", {"krishna": 1}),
        ("Ram Navami / Diwali as Rama's return", {"rama": 1}), ("Navaratri / Durga Puja / Kali Puja", {"durga": 1}),
        ("Diwali Lakshmi Puja / Varalakshmi Vratam", {"lakshmi": 1}), ("Ganesh Chaturthi", {"ganesha": 1}),
        ("Skanda Shashti / Thaipusam", {"skanda": 1}), ("Hanuman Jayanti", {"hanuman": 1}),
        ("Vasant Panchami", {"saraswati": 1}), ("Makar Sankranti / Chhath / Ratha Saptami", {"surya": 1}),
        ("Vaikuntha Ekadashi / Rath Yatra / Brahmotsavam", {"vishnu": 1}),
        ("Guru Purnima / Datta Jayanti", {"guru": 1}), ("Teej / Gauri Puja / Mangala Gauri", {"gauri": 1}),
        ("Narasimha Jayanti", {"narasimha": 1}),
    ]},
    {"q": "Which way of worship feels most natural to you?", "w": 2, "o": [
        ("Silent meditation, solitude, mountains, simplicity", {"shiva": 1, "guru": 0.5}),
        ("Singing, kirtan, dancing, a loving and playful bond", {"krishna": 1}),
        ("Living by ideals, duty, discipline, keeping one's word", {"rama": 1}),
        ("Intense practice: fasting, night vigils, fierce energy", {"durga": 1}),
        ("Beauty: flowers, lamps, a clean decorated altar, generosity", {"lakshmi": 1}),
        ("Praying before every new beginning, asking obstacles to go", {"ganesha": 1}),
        ("Physical seva and courage: service, strength, protection", {"hanuman": 1}),
        ("Study, music, art, learning as worship", {"saraswati": 1}),
        ("Sun salutation, fire ritual (havan), Gayatri", {"surya": 1}),
        ("Surrender to a guru; satsang", {"guru": 1}),
        ("Temple ritual, archana, Sahasranama recitation", {"vishnu": 1}),
        ("Vows (vrata) for family wellbeing, gentle mother-devotion", {"gauri": 1}),
    ]},
    {"q": "Which stotra or mantra do you keep coming back to, or did one 'stick' the first time you heard it?", "w": 2, "o": [
        ("Om Namah Shivaya / Mahamrityunjaya / Rudram", {"shiva": 1}),
        ("Hare Krishna / Om Namo Bhagavate Vasudevaya / Gita", {"krishna": 1}),
        ("Ram naam / Ram Raksha / Ramcharitmanas", {"rama": 1}), ("Hanuman Chalisa", {"hanuman": 1}),
        ("Durga Saptashati / Devi Kavacham / Durga Chalisa", {"durga": 1}),
        ("Shri Suktam / Kanakadhara / Lakshmi Ashtakam", {"lakshmi": 1}),
        ("Ganapati Atharvashirsha / Vakratunda", {"ganesha": 1}),
        ("Skanda Shashti Kavacham / Murugan songs", {"skanda": 1}),
        ("Vishnu Sahasranama / Om Namo Narayanaya", {"vishnu": 1}),
        ("Gayatri / Aditya Hridayam", {"surya": 1}), ("Lalita Sahasranama / Saundarya Lahari", {"gauri": 1}),
        ("Saraswati Vandana", {"saraswati": 1}), ("Guru Stotram / Guru Charitra", {"guru": 1}),
        ("Narasimha Kavacham", {"narasimha": 1}),
    ]},
    {"q": "What grace do you most long for?", "w": 2, "o": [
        ("Liberation, inner silence, freedom from the ego", {"shiva": 1, "ganesha": 0.5}),
        ("Pure love and closeness to God", {"krishna": 1}),
        ("Strength to do what is right", {"rama": 1}),
        ("Protection from enemies, fear, black magic, sudden danger", {"durga": 1, "narasimha": 0.5, "hanuman": 0.5}),
        ("Prosperity, a happy home, harmony", {"lakshmi": 1}),
        ("Removal of obstacles, success in undertakings", {"ganesha": 1}),
        ("Knowledge, clarity, creative gifts", {"saraswati": 1, "guru": 0.5}),
        ("Health, vitality, confidence", {"surya": 1}),
        ("Courage and victory in struggles", {"skanda": 1, "hanuman": 0.5}),
        ("Wisdom and the right teacher", {"guru": 1}),
        ("Steady faith and refuge (sharanagati)", {"vishnu": 1}),
    ]},
    {"q": "How do you naturally relate to God?", "w": 1, "o": [
        ("As Mother", {"durga": 0.5, "gauri": 0.5, "lakshmi": 0.5}),
        ("As Father / Lord of the universe", {"shiva": 0.5, "vishnu": 0.5}),
        ("As friend or beloved", {"krishna": 1}),
        ("As a child I care for (Bal Gopal, baby Ganesha / Murugan)", {"krishna": 0.5, "ganesha": 0.5, "skanda": 0.5}),
        ("As master, with me as servant", {"rama": 0.5, "hanuman": 0.5}),
        ("As inner Self / formless witness", {"shiva": 1}),
        ("As teacher", {"guru": 1}),
    ]},
    {"q": "Which sacred place pulls at you most?", "w": 1, "o": [
        ("Kashi / Kedarnath / Kailash / any Jyotirlinga", {"shiva": 1}),
        ("Vrindavan / Mathura / Dwarka / Guruvayur / Udupi", {"krishna": 1}),
        ("Ayodhya / Chitrakoot / Rameswaram", {"rama": 1}),
        ("Vaishno Devi / Kamakhya / Kalighat / any Shakti Peeth", {"durga": 1}),
        ("Kolhapur Mahalakshmi / Sripuram", {"lakshmi": 1}),
        ("Siddhivinayak / Ashtavinayak", {"ganesha": 1}),
        ("Palani / Tiruchendur / Swamimalai", {"skanda": 1}),
        ("Salasar Balaji / Hanumangarhi / Mehandipur", {"hanuman": 1}),
        ("Tirupati / Puri Jagannath / Pandharpur / Srirangam", {"vishnu": 1}),
        ("Konark / Modhera / Arasavalli", {"surya": 1}),
        ("Ganagapur / Girnar / Shirdi", {"guru": 1}),
        ("Sringeri Sharada / Basar / Kashmir (Sharada Peeth)", {"saraswati": 1}),
        ("Ahobilam / Simhachalam", {"narasimha": 1}),
        ("Madurai Meenakshi / Kanchi Kamakshi / Mount Kailash-Manasarovar", {"gauri": 1}),
    ]},
    {"q": "Which fast or weekly observance do you keep (or feel like keeping)?", "w": 1, "o": [
        ("Monday / Pradosh / Shivaratri", {"shiva": 1}), ("Ekadashi", {"vishnu": 0.5, "krishna": 0.5}),
        ("Tuesday", {"hanuman": 0.5, "durga": 0.5, "skanda": 0.5}), ("Thursday", {"vishnu": 0.5, "guru": 0.5}),
        ("Friday", {"lakshmi": 0.5, "durga": 0.5, "gauri": 0.5}), ("Saturday", {"hanuman": 0.5, "vishnu": 0.25}),
        ("Sankashti Chaturthi", {"ganesha": 1}), ("Shashti", {"skanda": 1}), ("Sunday", {"surya": 1}),
        ("Navaratri fasts", {"durga": 1}),
    ]},
    {"q": "Which temperament describes you best? (pick up to two)", "w": 1, "o": [
        ("Detached, introspective, drawn to solitude", {"shiva": 0.5, "ganesha": 0.5}),
        ("Emotional, nurturing, devoted to family", {"gauri": 0.5, "krishna": 0.5}),
        ("Principled, proud, a natural leader", {"rama": 0.5, "surya": 0.5}),
        ("Energetic, competitive, protective, quick to anger", {"hanuman": 0.5, "skanda": 0.5, "narasimha": 0.5}),
        ("Witty, intellectual, communicative", {"vishnu": 0.5, "saraswati": 0.5}),
        ("Wise, teaching, ethical, a counsellor", {"guru": 0.5, "shiva": 0.25}),
        ("Artistic, loving comfort and beauty", {"lakshmi": 0.5, "krishna": 0.25}),
        ("Hard-working, austere, patient, serving", {"vishnu": 0.25, "hanuman": 0.5}),
        ("Intense, unconventional, drawn to the hidden", {"durga": 0.5}),
    ]},
]

FAMILY_QUESTIONS = [
    "What is your Kula Devata (family deity)? Do you know the temple/village?",
    "Is there a Grama Devata (village/locality deity) your family honours?",
    "Have you received diksha (initiation) or a mantra from a guru? Which deity?",
    "Has any deity been suggested to you by a guru, elder or astrologer before? Did it feel right?",
]


def print_questions():
    print("# Ishta Devata questionnaire\n")
    print("Answer with the question number and option letter(s), e.g. `1c, 2c, 3a`. "
          "Several letters are fine. Free-text answers are welcome too.\n")
    for i, q in enumerate(QUESTIONS, 1):
        print(f"**{i}. {q['q']}**")
        for j, (label, _) in enumerate(q["o"]):
            print(f"   {chr(97 + j)}) {label}")
        print()
    print("**Family & initiation (recorded, not scored):**")
    for f in FAMILY_QUESTIONS:
        print(f"- {f}")


def score(answer_text):
    totals = {k: 0.0 for k in DEITIES}
    used = []
    for token in re.split(r"[,\s;]+", answer_text.strip()):
        if not token:
            continue
        m = re.fullmatch(r"(\d+)([a-z]+)", token.lower())
        if not m:
            raise SystemExit(f"Bad answer code '{token}'. Use e.g. 3b or 3bf.")
        qi = int(m.group(1)) - 1
        if not 0 <= qi < len(QUESTIONS):
            raise SystemExit(f"No question {qi + 1}.")
        q = QUESTIONS[qi]
        for letter in m.group(2):
            oi = ord(letter) - 97
            if not 0 <= oi < len(q["o"]):
                raise SystemExit(f"Question {qi + 1} has no option '{letter}'.")
            label, pts = q["o"][oi]
            for d, v in pts.items():
                totals[d] += v * q["w"]
            used.append(f"{qi + 1}{letter}: {label}")
    ranked = sorted(((v, k) for k, v in totals.items() if v > 0), reverse=True)
    total = sum(v for v, _ in ranked) or 1
    result = [{"key": k, "deity": DEITIES[k][0], "score": round(v, 2), "share": round(v / total, 2),
               "planets": DEITIES[k][1]} for v, k in ranked]
    if len(result) == 1 or (len(result) >= 2 and result[0]["score"] >= 1.5 * result[1]["score"]):
        conf = "clear"
    elif len(result) >= 2 and result[0]["score"] > result[1]["score"]:
        conf = "leaning"
    else:
        conf = "mixed"
    return {"ranking": result, "pattern": conf, "answers_used": used}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--print", action="store_true", help="print the questionnaire")
    ap.add_argument("--answers", help="answer codes, e.g. '1a,2c,3bf,5a'")
    ap.add_argument("--chart-deity", help="deity from the chart reading, to compare")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.print or not a.answers:
        print_questions()
        return
    res = score(a.answers)
    if a.chart_deity:
        cd = a.chart_deity.lower()
        hits = [r for r in res["ranking"] if r["key"] in cd or any(w in cd for w in r["deity"].lower().split(" / "))]
        res["chart_match"] = ({"deity": hits[0]["deity"], "rank": res["ranking"].index(hits[0]) + 1}
                              if hits else None)
        chart_keys = {k for k, (name, _) in DEITIES.items()
                      if k in cd or any(w in cd for w in name.lower().split(" / "))}
        top = res["ranking"][0]["key"] if res["ranking"] else None
        res["family_match"] = [fam for fam, members in FAMILIES.items()
                               if top in members and chart_keys & members]
    if a.json:
        print(json.dumps(res, indent=2))
        return
    print("# Questionnaire result\n")
    for i, r in enumerate(res["ranking"][:6], 1):
        print(f"{i}. **{r['deity']}** — score {r['score']} ({r['share'] * 100:.0f}%); "
              f"chart planets that point here: {', '.join(r['planets'])}")
    print(f"\nPattern: **{res['pattern']}** "
          "(clear = top choice at least 1.5x the next; leaning = ahead but close; mixed = tie)")
    if a.chart_deity:
        cm = res.get("chart_match")
        print(f"\nChart deity '{a.chart_deity}': " +
              (f"appears at rank {cm['rank']} in the heart's answers." if cm else
               "does not appear by name in the answers."))
        if res["family_match"]:
            print(f"Same family as the top answer: {', '.join(res['family_match'])} — treat as agreement "
                  "(the chart names the family, the heart names the form).")
        elif not cm:
            print("Different families — present both to the person; tradition gives the heart's pull "
                  "and a guru's guidance the final word.")


if __name__ == "__main__":
    main()
