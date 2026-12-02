# First-repo
This is my first repository
<br>
Author-Aryash Nerurkar

## Ishta Devata skill

`.claude/skills/ishta-devata/` is a Claude skill that finds a person's
**Ishta Devata** (chosen deity) the way classical Vedic astrology does:

- **From birth details** — computes the sidereal chart (Swiss Ephemeris, Lahiri
  ayanamsa), finds the Atmakaraka and Karakamsha, and reads the 12th from the
  Karakamsha in the Navamsa (Jaimini Upadesa Sutras 1.2.72–81, BPHS ch. 33).
  Also gives the Palana Devata, Dharma Devata, Atmakaraka lesson, nakshatra
  deity and the popular 5th-house view, and shows where traditions disagree.
- **Unknown birth time** — scans the whole day and shows how stable the answer is.
- **From a kundli** — accepts planet signs and degrees copied from any app.
- **Without any details** — a devotional questionnaire scores which form of the
  Divine the person is already drawn to, and cross-checks it with the chart.

Try the calculator directly:

```bash
pip install --use-pep517 pyswisseph
python3 .claude/skills/ishta-devata/scripts/ishta_devata.py --date 1990-08-15 --time 14:35 --place Delhi
python3 .claude/skills/ishta-devata/scripts/questionnaire.py --print
```

It also computes a **classical longevity / death-period reading for one's own chart only**
(`scripts/longevity.py --confirm-own-chart ...`): Pindayu, Amsayu and Nisargayu with the
haranas as BPHS, Brihat Jataka and Jataka Parijata give them, the BPHS/Jaimini three-pair
method, Jaimini's Shoola dasha, maraka dashas, and the single period a traditional astrologer
would name. The code reproduces Santhanam's worked BPHS example to four decimals
(`tests/test_ayurdaya_book_examples.py`); a back-test on eight historical charts from the books
(`tests/backtest_recorded_deaths.py`) shows the methods themselves did not predict those deaths.

Sources: every rule was read in scans of published editions of BPHS, the Jaimini Sutras,
Brihat Jataka, Phaladeepika, Saravali, Jataka Parijata, Jataka Chandrika / Laghu Parashari,
Uttara Kalamrita, Bhavartha Ratnakara, Crux of Vedic Astrology, the Garuda Purana and the
Katha Upanishad (English and Sanskrit). See `references/methods-and-sources.md` and
`references/longevity-methods.md` in the skill folder.
