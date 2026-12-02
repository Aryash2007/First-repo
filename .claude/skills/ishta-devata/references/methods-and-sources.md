# How astrology identifies the Ishta Devata: methods and sources

Read this when the person asks *on what basis* a deity is chosen, wants the
scriptural references, or follows a teacher whose method differs from the default.

## Book-verified basis (read in the scanned editions)

The rules this skill uses were checked line by line in scans of published editions (see
`longevity-methods.md` §1 for the list). What the books themselves say:

- **BPHS 33.63-74 (Santhanam):** "If the Sun and Ketu are in the said 12th the native will worship
  Lord Siva. The Moon and Ketu ... Gauri ... Venus and Ketu ... Lakshmi ... and a wealthy person.
  Mars and Ketu ... Lord Subramanya. Rahu in the 12th from Karakamsa will make one worship Durga or
  some mean deity. Ketu alone ... Subramanya's or Ganesa's worshipper. If Saturn is in the said
  12th in a malefic's sign one will worship mean deities. Venus and Saturn in the said 12th in a
  malefic's sign will also ... Similar inferences can be drawn from the 6th Navamsa counted from
  Amatya Karaka's Navamsa." — the last sentence is the textual source of the **Palana Devata**.
  The 1923 Khemaraj Sanskrit (ch.9 v.66-79) confirms the table and adds Ketu → Heramba (Ganesha),
  Ketu in Aries/Sagittarius with benefic aspect → kaivalya (liberation).
- **Jaimini 1.2.68-83 (B. S. Rao):** 68 benefics in the 12th → superior worlds; 70 Mesha/Dhanus
  12th with Ketu → moksha; 71 malefics there → no bliss; 72 *Ravi-Ketubhyam Shive bhaktih*
  (Sun **with** Ketu → Shiva); 73 Moon → Gauri; 74 Venus → Lakshmi; 75 Mars → Skanda; 76 Mercury
  and Saturn → Vishnu; 77 Jupiter → Samba Shiva; 78 Rahu → "evil spirits and Durga"; 79 Ketu →
  Ganesa and Kumaraswami; 80 Saturn in an evil sign → kshudra devata; 81 Venus likewise;
  82 *Amatya dase caivam* (same from the 6th of the Amatyakaraka); 83 two malefics in trines →
  mantra/tantra. Rao reads these as planets **in** the Karakamsha; Abhyankar, Parashara and Rath
  (Crux 15.5) apply them to the **12th** from it.
- **BPHS ch.2 (avatars):** Sun–Rama, Moon–Krishna, Mars–Narasimha, Mercury–Buddha, Jupiter–Vamana,
  Venus–Parashurama, Saturn–Kurma, Rahu–Varaha, Ketu–Matsya (Meena) — confirmed in the Sanskrit.
- **Planetary deities in the other books:** BPHS ch.3 sl.18 and Jataka Parijata 2.20-21
  (Agni, Varuna, Subrahmanya/Kumara, Vishnu, Indra, Sachi, Brahma); Brihat Jataka II.5
  (Agni, Ambu, Kumara, Kesava, Indra, Indrani, Ka/Brahma); **Phaladeepika II (Rudra, Amba, Guha,
  Vishnu, Brahman, Lakshmi, Kala, Adisesha, Brahman)** — Phaladeepika is closest to the Jaimini
  Ishta table.
- **D20 (BPHS ch.6 sl.17-21):** "Vimsamsa for worship"; its 40 goddesses are in `devata_data.py`.
- **Crux of Vedic Astrology 15.5 (Rath):** Ishta from the 12th from Karakamsa (lord if empty),
  refined in D20; 6th from Amatyakaraka for material sustenance; 4th house kula devata.
- **Renunciation (Pravrajya) by the strongest planet:** Brihat Jataka XV.1, Saravali 20.30-36,
  Phaladeepika 27, BPHS 79 — each lists the sect for each planet (e.g. BJ: Vriddha devoted to
  Eswara, Ajivika to Vishnu).

The web pages and videos below were the starting point; where they differ from the books, the
books are followed.

## Contents
1. The terms: Ishta, Kula, Palana, Dharma devata
2. The classical basis (Jaimini, Parashara)
3. The Karakamsha method step by step
4. Where teachers disagree
5. Other methods in circulation, and how much weight to give them
6. Teachers, lectures and YouTube videos consulted
7. Websites, texts and calculators consulted
8. What could not be verified

---

## 1. The terms

| Term | Meaning | How it is found |
|---|---|---|
| **Ishta Devata** (इष्ट देवता) | The chosen deity who guides the soul toward liberation (moksha) | 12th from Karakamsha in the Navamsa (Jaimini/Parashara) |
| **Palana Devata** (पालन देवता) | The sustaining deity who protects livelihood and well-being in this life | 6th from the Amatyakaraka in the Navamsa (SJC teaching) |
| **Dharma Devata** (धर्म देवता) | The deity who guides one's dharma, ethics and right path | 9th from Karakamsha in the Navamsa (SJC teaching) |
| **Kula Devata** (कुल देवता) | The family or lineage deity, worshipped by the family for generations | Family tradition. There is no standard chart rule; ask elders or the family priest |
| **Grama Devata** | Village or locality guardian deity | Local tradition |
| **Guru Devata** | The deity linked to one's teacher | Methods vary widely, for example via the Bhratrikaraka in D9. Not computed by the skill |

The word *ishta* means "desired, cherished". In Hindu practice the Ishta is the form
of God the devotee loves most and meditates on (Wikipedia, *Ishtadevata*). The astrological
rules are a way to *recognise* that form. They do not replace devotion or a guru's guidance.

## 2. The classical basis

### 2.1 Chara karakas and the Atmakaraka (BPHS ch. 32; Jaimini 1.1)
- Rank the planets by degrees travelled *within their sign*. The highest is the
  **Atmakaraka (AK)**, the "soul significator". The second is the **Amatyakaraka (AmK)**,
  and so on.
- **Seven or eight karakas?** Jaimini says the AK is the highest "among seven or
  eight". Parashara (BPHS 32) includes Rahu. Rahu moves backwards, so its degree
  is counted as **30° − its degree**. Sanjay Rath's SJC tradition uses eight. Most calculators and
  the K.N. Rao school use seven. The skill computes both.

### 2.2 Karakamsha
The sign the AK occupies in the **Navamsa (D9)** is the **Karakamsha**. The Karakamsha
is treated as the lagna of the soul, and Jaimini reads many of the soul's matters from the houses counted from it.

### 2.3 Jaimini Upadesa Sutras, Adhyaya 1, Pada 2 (sutras ~72–81)
Numbering follows B. Suryanarain Rao's edition. Other editions shift the numbers by a few.

| Sutra | Text (transliterated) | Meaning |
|---|---|---|
| 72 | *Ravi-Ketubhyām Śive bhaktiḥ* | Sun with Ketu: devotion to Shiva |
| 73 | *Candreṇa Gauryām* | Moon: devotion to Gauri |
| 74 | *Śukreṇa Lakṣmyām* | Venus: devotion to Lakshmi |
| 75 | *Kujena Skande* | Mars: devotion to Skanda (Kartikeya) |
| 76 | *Budha-Śanibhyām Viṣṇau* | Mercury and Saturn: devotion to Vishnu |
| 77 | *Guruṇā Sāmbaśive* | Jupiter: devotion to Samba Shiva (Shiva with Amba) |
| 78 | *Rāhuṇā Tāmasyāṃ Durgāyām* | Rahu: Durga in her tamasic form |
| 79 | *Ketunā Gaṇeśe Skande ca* | Ketu: Ganesha, and Skanda |
| 80 | *Pāparkṣe Mande kṣudra-devatāḥ* | Saturn in a malefic sign: minor deities (kshudra devata) |
| 81 | *Śukre ca* | Also Venus (in a malefic sign), per some readings |

**The big interpretive split.** B.S. Rao's translation reads these sutras as
"if the planet *joins the Karakamsha*". Example: "76. Budhasanibhyam vishnow. If Budha and Sani
join Karakamsa, he will worship Vishnu." Parashara places the same deities on planets
in the **12th from Karakamsha** (2.4 below). The sutras just before these discuss the 12th from
Karakamsha, and most living teachers follow Parashara. So the skill:
- uses the **12th from Karakamsha** for the Ishta Devata, and
- reports planets **in** the Karakamsha separately, as the person's natural devotional pull.

### 2.4 BPHS ch. 33: effects of the Karakamsha (Santhanam numbering)
- 33.67: Ketu alone in the 12th without benefic influence denies liberation.
  With benefics it supports moksha.
- 33.68: **Ketu + Sun** in the 12th from Karakamsha: devotion to **Shiva**.
- 33.69: **Ketu + Moon**: devotion to **Gauri** (Parvati).
- 33.70: **Ketu + Venus**: devotion to **Lakshmi**, and prosperity.
- 33.71: **Ketu + Mars**: devotion to **Subrahmanya** (Skanda).
- Ch. 33, following verses: **Rahu** in the 12th gives worship of **Durga "or a mean
  (kshudra) deity"**. **Ketu alone** gives a worshipper of **Subrahmanya or Ganesha**.
- 33.73: *kārakāṃśād vyaye sauriḥ pāparāśau yadā bhavet*. **Saturn in the 12th from
  Karakamsha in a malefic sign** gives devotion to a **kshudra devata**.
- The chapter also says an exalted benefic in the 12th, or Ketu with benefic influence there,
  indicates liberation. Jaimini states the same idea as *ucche śubhe kaivalyam*.

### 2.5 BPHS ch. 2: Vishnu's avatars from the planets
Parashara says Janardana (Vishnu) gives beings the fruits of their karma in the form
of the planets. Each graha is linked to an avatar: **Sun–Rama, Moon–Krishna,
Mars–Narasimha, Mercury–Buddha, Jupiter–Vamana, Venus–Parashurama, Saturn–Kurma,
Rahu–Varaha, Ketu–Matsya**. Vaishnava astrologers use this table to name the Ishta
in avatar form.

### 2.6 Divisional and nakshatra deities
- **D20 Vimshamsha** is the chart of upasana (worship). Each 1°30′ portion has a presiding
  goddess (BPHS ch. 7). The list for odd signs starts Kali, Gauri, Jaya, Lakshmi, Vijaya, and so on.
  Some teachers read the D20 deity of the AK or the D20 lagna as the form "most accessible"
  to the native. This is a secondary indicator.
- **Nakshatra deities** come from the Taittiriya Brahmana: Ashwini–Ashwini Kumaras,
  Bharani–Yama … Shravana–Vishnu … Revati–Pushan. These are the Vedic presiding powers of the birth star.
  They are not the Ishta, but they are a meaningful devotional link.

## 3. The Karakamsha method step by step (what the script does)
1. Compute sidereal longitudes (Lahiri by default) for Sun through Saturn and Rahu.
2. Rank the planets by degrees within their sign. Rahu's degree is reversed. The highest planet is the AK.
3. Find the AK's Navamsa sign. This is the **Karakamsha**.
4. Count 12 signs from the Karakamsha, with the Karakamsha itself as sign 1. This gives the Ishta sign.
5. In the **D9**, take the planet occupying that sign:
   - If there are several, take the strongest. The script scores dignity, with the D1 dignity counted double plus the D9 dignity.
     Ketu defers to its companion, as in BPHS 33.68–71.
   - If the sign is empty, take its lord. For Scorpio and Aquarius, take the stronger co-lord by the Jaimini
     order: a co-lord sitting in the sign itself gives way to the other co-lord. After that, more conjunctions,
     then better dignity, then more degrees.
   - Some SJC teachers weigh planets aspecting an empty sign (rashi drishti) before
     its lord. The script lists them.
6. Map the planet to its deity using the Jaimini/BPHS table, then apply the sign rules (kshudra for Saturn in Aries,
   Leo or Scorpio; notes for Saturn's own signs and for Venus).
7. Repeat with the 6th from the AmK for the **Palana** devata and the 9th from the Karakamsha for the **Dharma** devata.

## 4. Where teachers disagree
| Question | Positions | What the skill does |
|---|---|---|
| 7 or 8 karakas | 7 (K.N. Rao, most calculators); 8 with Rahu (Parashara, SJC) | Computes both. Shows 7 first unless `--scheme 8` is given |
| Planets *in* Karakamsha or *12th from* it | In: B.S. Rao's reading of Jaimini. 12th: Parashara, SJC and most modern teachers | 12th for the Ishta; "in" reported separately |
| Count in D9 or D1 | D9 for most. Some also place the Karakamsha sign on the Rashi chart | D9 primary; D1 view listed |
| Empty 12th | The lord (most). Aspecting planets first (some SJC) | Lord, with aspecting planets listed |
| Is Saturn's own sign "malefic"? | Literal reading: yes, so kshudra. Common reading: own sign means strength, so Vishnu | Vishnu, with a note |
| Venus in a malefic sign | Some editions extend kshudra to Venus ("Śukre ca") | Lakshmi, with a note |
| Ayanamsa | Lahiri (Indian government standard), Raman, KP, True Chitra | Lahiri; others selectable |
| Can a chart decide the Ishta at all? | Many gurus: the Ishta "chooses you". The chart only confirms, and a guru's word supersedes it | The skill presents the chart as an indication and cross-checks it with the questionnaire |

## 5. Other methods in circulation
| Method | Where it comes from | Weight |
|---|---|---|
| **5th house** from the lagna (lord, occupants): the house of mantra, purva-punya and devotion. Also argued as the "9th from the 9th" | Very common in Hindi YouTube and astrology portals. Teaches that the 5th rules mantra and upasana | Secondary. Useful for *mantra* and *upasana* inclination |
| **9th house / 9th lord** (dharma, guru, faith) | General Parashari reasoning | Secondary |
| **Lagna lord's deity** | Popular remedial astrology | Weak |
| **Moon-sign lord's deity** ("rashi wise god") | Magazines and apps | Weak. Useful only when no time and no degrees are known |
| **Weekday of birth** (vara lord's deity) | Listed by some pandits among "five ways" | Weak |
| **Moon nakshatra deity** | Vedic nakshatra devatas | Meaningful, but a different concept |
| **D20 Vimshamsha deity** | BPHS divisional chart of worship | Secondary, and it needs an exact time |
| **Atmakaraka itself** (AK planet's deity) | Some calculators | Weak. Classical texts use the 12th from it |
| **Ten Mahavidyas** (Kali–Saturn, Tara–Jupiter, Shodashi–Mercury, Bhuvaneshwari–Moon, Chhinnamasta–Rahu, Dhumavati–Ketu, Bagalamukhi–Mars, Matangi–Sun, Kamala–Venus, Bhairavi–Lagna) | Tantric correspondence. Lists vary | Shakta form of the result. Needs a guru |

## 6. Teachers, lectures and YouTube videos consulted
These are listed for further study. Titles are as published, and inclusion is not an endorsement.

**English**
- Pt. Sanjay Rath (SJC) lecture channel: https://www.youtube.com/c/sanjayrathji. Includes "Devata of planets N02s12": https://www.youtube.com/watch?v=HgPGR3Orhcw
- "Jaimini/Upadesha Sutras Concepts Lecture 15: Ishta Devatā, Deity worshipped 12th from Kārakāmsha": https://www.youtube.com/watch?v=IZ_C2bLflkQ
- "Find your Ishta Devta through Karakamsha": https://www.youtube.com/watch?v=EOVfLIo_h_s
- "How can I know my Ishta Devata?": https://www.youtube.com/watch?v=DQwVbTzHRbw
- "Atmakaraka & Ishta Devata: Should You Worship a Male or Female Deity?": https://www.youtube.com/watch?v=AqMR1nMuQjU
- "Who is Ishta Devata? How to find with the help of Vedic Astrology? #Atmakarka": https://www.youtube.com/watch?v=4Kn2YyLlD4g
- "Atmakaraka in Navamsa (Karakamsha) with Barry Rosen and Navjeet Kaur": https://www.youtube.com/watch?v=CWbbdLvXg_E
- "How to Find Ishta Devata: 5th House Lord": https://www.youtube.com/watch?v=Ex6LzlZ3PmU
- "How to Find Your Ishta Devata During Spiritual Journey, explained by Rajarshi Nandy". Takes an experiential, sadhana-centred view rather than a chart-centred one: https://www.youtube.com/watch?v=m5pwVW43o_w
- "Ishta Devata by Mahendra Pandit": https://www.youtube.com/watch?v=-uISbcR_GlU

**Hindi**
- "आत्मकारक और इष्टदेवी: पूर्वजन्म, आत्मकारक और 10 महाविद्याएं": https://www.youtube.com/watch?v=jcxatxyegFY
- "Jaimini आत्मकारक को समझने की सही विधि": https://www.youtube.com/watch?v=d9nAgp_ZsQE
- "इष्ट देवता कैसे पहचाने… Pandit Rajesh Mishra". Gives several methods, including the weekday lord and the strongest planet in the 5th: https://www.youtube.com/watch?v=jcA-XbwsvB4
- "Isht Dev Kaun hain: कैसे जानें कौन हैं आपके ईष्टदेव": https://www.youtube.com/watch?v=zmsoJd3LTd4
- "कुंडली से अपने इष्ट देव कैसे पहचाने" (5th-house method): https://www.youtube.com/watch?v=Crmef0Pl7cs
- "Part 6: कुंडली में इष्ट देव को कैसे देखे": https://www.youtube.com/watch?v=tnG_ySKgS84
- "कैसे पहचाने अपने इष्ट देव को? Isth Devta In Kundli": https://www.youtube.com/watch?v=KqBAbeZWC0Y
- "Isht Dev Kaise Pata Kare: आपके ईष्टदेव कौन हैं?": https://www.youtube.com/watch?v=nXT_pM2i7do

What the videos converge on: English and Jaimini-trained teachers use the
Atmakaraka → Karakamsha → 12th-in-D9 rule. Many Hindi channels teach the
**5th house** (and its lord) as the house of the Ishta, sometimes alongside the 9th.
Sadhana-focused teachers stress that the Ishta is revealed through practice and a guru.

## 7. Websites, texts and calculators consulted
- BPHS ch. 33, Effects of Karakamsa: http://jyotishvidya.com/ch33.htm. Also https://barbarapijan.com/bpa/Amsha/karakamsha_BPHS.htm
- BPHS ch. 33 Sanskrit with word glosses: https://enjoylearningsanskrit.com/scriptures/parashara/chapter-33/verse-68 (and verses 67–73)
- BPHS ch. 2, Avatara-kathana: https://enjoylearningsanskrit.com/scriptures/parashara/chapter-2
- BPHS, R. Santhanam translation: https://archive.org/download/BPHSEnglish/BPHS%20-%201%20RSanthanam.pdf
- Jaimini Sutras, B. Suryanarain Rao (1955): https://archive.org/stream/Jaiminisutras1955EditionByBSRao/ and https://www.horasad.com/download/ebooks/JAIMINI%20SUTRAS.pdf
- Sanjay Rath, *Spirituality in Jyotish*: https://srath.com/spirituality/spirituality-in-jyotish/
- Palana and Dharma devata notes: http://sanjayprabhakaran.blogspot.com/2006/04/devata-worship.html, https://planets4u.com/ishta-devata-dharma-devata-kul-palan-guru-devata/, https://www.indiadivine.org/content/topic/1524455-ishta-devata-p%C3%A4lana-devata-and-dharma-devata-questions/
- Seven vs eight karakas: https://astromedha.in/insights/atmakaraka/atmakaraka-seven-or-eight-karakas
- D20: https://barbarapijan.com/bpa/Varga/D20_Vimshamsha.htm
- Mahavidya–planet links: https://www.rudraksha-ratna.com/articles/dus-mahavidyas, https://kamakhya.org/dashamahavidyas-of-kamakhya/, https://www.vedanet.com/?p=20881
- On choosing a deity in Hindu practice: https://en.wikipedia.org/wiki/Ishtadevata, https://himalayanacademy.com/view/gr_2001-04-02_how-do-i-choose-a-god-to
- Calculators reviewed: AstroSage, AstroTalk, InstaAstro, VedicMarga, OnlineJyotish, PanchangBodh, KundliGPT. They mostly use the 7-karaka Karakamsha method, and some use the Moon nakshatra.

## 8. What could not be verified (initial web research — since superseded by the book reading above)
- Direct page fetches were blocked while this skill was researched. The verse
  contents above were confirmed through search-result extracts of the sites listed. Jaimini
  sutras 72–76 and BPHS 33.68–70 and 33.73 were confirmed this way. The wording of sutras 77–81 follows
  the standard editions but was not re-checked line by line.
- Two Mahavidya links (Bagalamukhi–Mars, Dhumavati–Ketu) are widely circulated but were not found in a
  primary source.
- No classical rule for the **Kula Devata** was found. Family tradition remains the source.
- Guru Devata methods vary between teachers, so the skill does not compute one.
