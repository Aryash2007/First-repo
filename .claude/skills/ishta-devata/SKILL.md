---
name: ishta-devata
description: Find a person's Ishta Devata (chosen/personal deity, इष्ट देवता / isht dev) using classical Vedic astrology — Jaimini's Atmakaraka → Karakamsha → 12th-house rule from BPHS and the Jaimini Sutras — plus Palana Devata, Dharma Devata, Atmakaraka lesson, nakshatra deity, mantras and a practice plan; or, with no birth details, through a devotional questionnaire. Use this whenever someone asks "who is my ishta devta / isht dev / which god should I worship / kis bhagwan ki puja karu", shares a date, time and place of birth (or kundli planet degrees) and asks about deity, upasana, mantra or spiritual remedy, mentions Atmakaraka, Karakamsha, Palana or Dharma devata, asks about Kul Devta versus Ishta, or wants to find someone else's ishta devta by asking them questions — even if they don't use the word "skill" or "astrology". Also for questions about one's OWN longevity, ayurdaya, maraka or "death time" (own chart only).
---

# Ishta Devata

Help a person discover the form of the Divine their soul is drawn to, the way a
traditional Jyotishi would: by reading the chart with the classical rules, showing
which rule produced which answer, and checking it against what the person's heart
already says.

Two things the tradition is clear about, and which shape everything below:

1. **The chart points; the heart and the guru confirm.** Jaimini and Parashara give
   rules that *indicate* the deity. Teachers from Ramakrishna to modern Jyotishis
   say the Ishta is recognised, not assigned — it is usually a form the person has
   loved all along. So the skill never announces a deity as fate; it presents the
   indication, its basis, and how strongly the other signs agree.
2. **The traditions disagree in specific, nameable ways** (7 vs 8 karakas, D9 vs D1,
   planets *in* vs *12th from* Karakamsha, the popular 5th-house method). Hiding that
   would make the answer look more certain than it is. The calculator computes each
   variant so you can say exactly where they agree and where they don't.

## Step 1 — See what the person can give you

Ask only for what is missing. In one message, ask for:

- **Date of birth**, **time of birth** (and how sure they are: birth certificate,
  hospital record, parent's memory, or unknown), **place of birth** (city + country).
- Whether they already know their **Kul Devta** (family deity) or have received a
  **mantra/diksha** from a guru — this changes the advice.
- Whether they'd also like the **questionnaire** (recommended as a cross-check; it
  takes ~3 minutes).

Then pick the mode:

| What you have | Mode |
|---|---|
| Date + time + place | **A. Full chart** |
| Date + place, time unknown or very rough | **B. Unknown-time scan** + questionnaire |
| Planet signs & degrees from their kundli/app | **C. Manual chart** |
| Nothing, or they prefer not to share | **D. Questionnaire only** |
| Asking on behalf of someone else | Any of the above; phrase questions for that person |

## Step 2 — Run the calculator

The scripts live in `scripts/` next to this file. They need `pyswisseph`
(Swiss Ephemeris; its built-in Moshier ephemeris needs no data files):

```bash
python3 -c "import swisseph" 2>/dev/null || pip install --use-pep517 pyswisseph
```

(`--use-pep517` avoids a build failure some Debian-patched setuptools produce.)

**A. Full chart**

```bash
python3 scripts/ishta_devata.py --date 1990-08-15 --time 14:35 --place Delhi
python3 scripts/ishta_devata.py --date 1990-08-15 --time 14:35 --lat 26.45 --lon 80.33 --tz Asia/Kolkata
```

- `--place` works for ~70 common cities (see `PLACES` in `scripts/devata_data.py`).
  Otherwise give `--lat/--lon` (north/east positive) and `--tz`. Look up coordinates
  if you don't know them; a town's district HQ is precise enough for this purpose.
- `--tz` takes an IANA zone (`Asia/Kolkata`, `America/New_York`) — preferred, because
  it applies daylight-saving and India's 1942–45 war-time offsets automatically — or
  an offset written `--tz=-05:00` / `--tz UTC-5` (a bare `-05:00` confuses the
  argument parser). Use `--tz LMT` for old records kept in local mean time.
- Defaults: Lahiri ayanamsa, mean nodes, 7-karaka scheme shown first. Use
  `--ayanamsa raman|kp|true-chitra`, `--node true`, `--scheme 8` if the person follows
  a tradition that uses them (SJC/Sanjay Rath students usually use 8 karakas).
- `--json` gives everything in machine-readable form.

**B. Unknown birth time**

```bash
python3 scripts/ishta_devata.py --date 1995-06-21 --time-unknown --place Mumbai
```

The Karakamsha method uses planets, not the Lagna, so it often survives an unknown
time — unless the Moon is a contender for Atmakaraka or the Atmakaraka sits near a
navamsa boundary. The scan shows each result with the share of the day it holds.
If one Ishta covers most of the day, give it with medium confidence. If it splits,
show the windows, ask whether they know even roughly when they were born
(morning/evening, before/after sunrise), and lean on the questionnaire.

**C. Manual chart** (positions copied from their kundli; must be sidereal/Vedic):

```bash
python3 scripts/ishta_devata.py --manual "Sun=Leo 28 24, Moon=Ari 3.5, Mars=Gem 12, Mercury=Leo 5, Jupiter=Gem 20, Venus=Can 1, Saturn=Cap 25, Rahu=Cap 2, Asc=Lib 12"
```

Sign names may be English, 3-letter, or Hindi (Mesh, Vrishabh…); degrees as `28 24`
(deg min) or `28.4`. Ketu is derived from Rahu. Degrees are essential — the
Atmakaraka is the planet with the most degrees, and D9 is derived from them — so if
the person only has a chart image without degrees, ask for the degree list
(most apps show it under "planetary positions").

## Step 3 — Questionnaire (mode D, or as a cross-check)

```bash
python3 scripts/questionnaire.py --print
```

Don't paste all eleven questions at once — it feels like a form. Ask them
conversationally in 3–4 small batches, in the person's language (Hindi/Hinglish is
fine), and accept free-text answers; map each answer to the closest option code(s)
yourself. Also ask the four family/initiation questions at the end. Then score:

```bash
python3 scripts/questionnaire.py --answers "1a,2a,3af,4a,5a,6a,7a,8f,9a,10a,11a" --chart-deity "Samba Sadashiva"
```

`--chart-deity` reports whether the chart's deity matches the heart's top choice by
name or by *family* (Vaishnava / Shaiva / Shakta). A family match counts as agreement:
the chart names the family, the heart names the form (e.g. chart: Vishnu via Saturn;
heart: Krishna → worship Krishna).

## Step 4 — Weigh the evidence

Use this order; explain it to the person in a sentence or two.

1. **Primary chart indication — Ishta Devata:** planet in the 12th from Karakamsha in
   the Navamsa; if several, the strongest; if empty, the lord (for Scorpio/Aquarius,
   the stronger co-lord). This is the rule in BPHS ch. 33 and the Jaimini Sutras as
   taught by most living Jyotishis. It is about the soul's path to *moksha*, which is
   why the 12th (house of liberation) is used.
2. **If the 7- and 8-karaka schemes differ,** give both; say the 8-karaka (with Rahu)
   view is Parashara's and the one SJC uses, the 7-karaka view is used by K.N. Rao's
   school and most calculators.
3. **Heart signs (questionnaire, a guru's mantra, a lifelong pull):** if they agree with
   the chart (same deity or same family), confidence is high. If they clearly point
   elsewhere, say so plainly and give the heart's choice equal or greater weight — the
   tradition does. A mantra already received from a guru should not be replaced; frame
   the chart deity as complementary.
4. **Secondary signals** (popular 5th-house lord, Moon-nakshatra deity, D20 deities,
   planets *in* the Karakamsha): mention briefly as supporting colour, never as the
   answer, unless the person's own astrologer uses that method and asks.

**Confidence:** *High* = reliable time, schemes agree, heart agrees. *Medium* = one of
those missing. *Low* = time unknown and result splits, or chart and heart disagree.
Read every WARNING line the script prints and pass relevant ones on.

## Step 5 — Write the reading

Use this structure (adapt length to the person; a casual asker wants the first block
and the practice, a student of Jyotish wants the derivation):

```markdown
## Ishta Devata reading for <name or "you">

**Ishta Devata:** <deity> — <one line on why: "Saturn rules the empty 12th from your Karakamsha (Pisces) in the Navamsa">
**Confidence:** <High/Medium/Low> — <reason>
**Palana Devata (sustains you in this life):** <deity>
**Dharma Devata (guides your dharma):** <deity>
**Atmakaraka:** <planet> — <the soul's lesson in one line>
**Kul Devta:** <as given / "ask family elders — honour them alongside the Ishta">

### How this was worked out
<3–6 bullets: AK and degree, Karakamsha, the 12th sign, occupants/lord, rule cited>

### Where the methods agree or differ
<7 vs 8 karakas, D1 view, planets in Karakamsha, popular 5th-house view, questionnaire>

### Your practice
- Mantra(s): <from the script's practice data / references/deity-guide.md>
- Day & observances: <…>
- Simple daily sadhana: <5–10 min suggestion>
- Form to meditate on: <choose using the person's sampradaya — see deity guide>

### Good to know
<1–3 caveats that genuinely apply: unknown time, close calls, kshudra, guru>
```

For a Vaishnava, offer the Vishnu-avatar form of the same planet (Sun→Rama, Moon→Krishna,
Mars→Narasimha…); for a Shakta, the Mahavidya form only if they have a guru. The full
tables and the reasoning behind each deity are in `references/deity-guide.md` — read it
before writing the practice section, and for any kshudra-devata, Rahu or Ketu result.

## Care and ethics

- **No fear, no upsell.** Never say a deity is "angry", never prescribe paid pujas,
  gemstones or donations as necessary. Everything suggested should be doable at home
  for free.
- **Initiatory practices need a guru.** Give only the openly-chanted mantras listed;
  for fierce forms (Kali, Chamunda, Mahavidyas, Bhairava) and bija-mantra sadhana, say
  that diksha from a qualified teacher is the traditional route.
- **Kshudra devata results** are a known source of anxiety. Explain the term gently
  (village, clan and guardian deities), point to the next indicator the script gives,
  and to Kul Devta worship.
- **Respect the person's path.** If they belong to a particular sampradaya, or are not
  Hindu, adapt the language; never pressure a change of deity.
- **Birth details are personal.** Don't send them to outside services; the calculator
  runs locally. Looking up a town's coordinates is fine — send only the place name.

## Longevity and death-period reading (own chart only)

The skill can compute classical longevity (ayurdaya) and maraka (death) periods exactly as BPHS,
Jaimini, Brihat Jataka, Phaladeepika, Jataka Parijata and Saravali describe them. The user who
set up this skill decided this runs **only for the person's own chart**:

- Run it only when the person asks about **their own** birth details. Ask them to confirm the
  details are theirs if it is not obvious; pass `--confirm-own-chart` only after they have.
- For anyone else (a parent, partner, friend, client, celebrity, or "just checking"), do not
  compute it. Explain the methods instead (`references/longevity-methods.md`) and say this
  reading is only done for one's own chart.
- If the person seems frightened, unwell or in crisis, put the reading aside, respond with care,
  and encourage them to talk to someone they trust or a doctor; offer local helplines if there
  is any hint of self-harm.

```bash
python3 scripts/longevity.py --confirm-own-chart --date 1990-08-15 --time 14:35 --place Delhi
```

The output has, in order: which method applies by strength (Shadbala); the lifespan from each
book's variant; the three-pair class; Jaimini's Shoola dashas; the maraka planets; every
danger period (dasha–antardasha) in the class window; and the single period a traditional
astrologer would name. Present it in that spirit:

1. Lead with the **range** and the **life class**, and how much the books disagree.
2. List the danger periods as periods for care (health, caution), not as dates of death.
3. Give the single "traditional" period clearly labelled as the classical method's answer.
4. Always include the back-test result from `references/longevity-methods.md` §9 in plain
   words: on eight historical charts printed in the books, the single predicted period never
   contained the actual death, and the danger periods did worse than chance. The books
   themselves (BPHS 43.1-3, Saravali 39.25, Katha Upanishad 1.1.21-29) say lifespan is uncertain
   and shaped by conduct — say so.
5. Read every CAUTION line the script prints (births near sunrise, close strengths).

## Reference files

- `references/methods-and-sources.md` — the classical basis (Jaimini sutras, BPHS
  verses), every method in use, where teachers disagree, and the books, websites and
  YouTube lectures this skill was researched from. Read it when the person asks *why*
  or *on what basis*, or wants sources.
- `references/deity-guide.md` — each planet's deity in every tradition, choosing the
  form, mantras, days, offerings, sacred places, kshudra/Rahu/Ketu guidance, Kul Devta.
- `scripts/ishta_devata.py` — chart calculator (`--help` for all options).
- `scripts/questionnaire.py` — interview and scorer.
- `scripts/devata_data.py` — all tables (edit here to change a mapping everywhere).
- `references/longevity-methods.md` — every longevity/maraka rule with book and verse, edition
  differences, verification and back-test results. Read before presenting a longevity reading.
- `scripts/longevity.py` (+ `ayurdaya.py`, `shadbala.py`, `dasha.py`) — the longevity engine.
- `tests/` — book worked-example tests and the recorded-deaths back-test.
