# Longevity and death-period methods — as the books give them

Read this before presenting a longevity reading, and whenever the person asks how a figure was
reached. Every rule below is taken from scans of published editions (archive.org), read line by
line in the key chapters, English and Sanskrit. Line numbers refer to those OCR texts.

## Contents
1. Editions used
2. The lifespan formulas (Pindayu, Amsayu, Nisargayu) and their reductions
3. Choosing the method — strength (Shadbala, BPHS 27)
4. The three-pair method (BPHS 43 / Jaimini 2.1)
5. Jaimini Rudra and Niryana Shoola dasha
6. Maraka (killer) planets and the dasha of death
7. How the single "traditional" period is chosen
8. What the books say about all this (conduct, karma, Yama)
9. Verification: what was proved, and the back-test
10. Known gaps and edition differences

---

## 1. Editions used
| Book | Edition(s) |
|---|---|
| Brihat Parashara Hora Shastra | R. Santhanam, English, 2 vols; Sanskrit + Hindi Subodhini, Khemaraj, Mumbai 1923 |
| Jaimini Upadesa Sutras | B. Suryanarain Rao (transliteration + notes); K. V. Abhyankar (Sanskrit + English) |
| Brihat Jataka | B. Suryanarain Rao, ed. B. V. Raman, 1957; Sanskrit with Bhattotpala's Vivriti, ed. Sitaram Jha |
| Phaladeepika | V. Subrahmanya Sastri, 1950; Sanskrit + Hindi, G. K. Ojha, Motilal 1975 |
| Jataka Parijata | V. Subrahmanya Sastri, 2 vols; Sanskrit + Hindi, Chowkhamba 1953 |
| Saravali | Sanskrit + Kantimati Hindi, M. Chaturvedi, Motilal |
| Laghu Parashari | O. P. Verma (English) |
| Bhavartha Ratnakara | B. V. Raman (English); Hindi ed., Alpha Publication 2021 |
| Crux of Vedic Astrology | Sanjay Rath, 1998 (modern; methods and example charts) |
| Garuda Purana | Motilal Banarsidass 1957, Parts 1–3 |
| Katha Upanishad | Gita Press 1951 (Sanskrit + Shankara); Gambhirananda; Max Müller SBE 15 |

## 2. Lifespan formulas
**Pindayu** (BPHS 43.4-8; BJ VII.1; JP 5.3; Saravali 39; Sanskrit BPHS Uttara 10.3-4 in number-words
*atidhriti, tattva, pancadasa, dvadasa, tithi, murccha, nakha*): full years at deep exaltation
Sun 19, Moon 25, Mars 15, Mercury 12, Jupiter 15, Venus 21, Saturn 20; half at deep fall;
rule of three between. Code: `ayurdaya.proportional_years`.

**Nisargayu** (BPHS 43.16-17; BJ VIII.9; JP 5.2): Sun 20, Moon 1, Mars 2, Mercury 9, Jupiter 18,
Venus 20, Saturn 50. *JP's English prints Saturn 30; the Sanskrit "kha-banah" = 50 and the
commentary quotes Saravali "pancasat".* The BPHS Sanskrit gives these as fixed constants
(sum 120); JP's Hindi (5.32-33) says to process them like Pindayu — the code does that.

**Amsayu** (BPHS 43.18-22; BJ VII.9-13 Satyacharya; JP 5.17-21): longitude in minutes ÷ 200
(= navamsas from Aries), multiples of 12 cast off. Multipliers differ by book:
BPHS "some scholars": ×3 exalted/own sign, ×2 own navamsa/drekkana; BJ/JP/Saravali (Satya):
×3 exalted or retrograde, ×2 vargottama/own sign/own navamsa/own drekkana — only the largest.

**Lagna's share** (BPHS 43.14-15): signs from Aries + degrees/30; navamsas instead if the
Navamsa-Lagna lord is stronger than the Lagna lord (Varahamihira: always navamsas).

**Reductions (haranas)**: combust ½ except Venus and Saturn; enemy sign ⅓ unless retrograde
(BJ "vakram hitva" may also exempt Mars); visible half — malefic in 12th…7th loses 1, ½, ⅓, ¼,
⅕, ⅙, benefic half that, only the strongest planet in a bhava loses; malefic rising (krurodaya)
— BPHS: Lagna longitude in minutes × that planet's share ÷ 21600; BJ: the same fraction taken
from the TOTAL; halved by a benefic aspect. BPHS/JP: only the single largest reduction;
BJ (Bhattotpala): chakrapata first, then the largest of the others.
*Santhanam's graded Vyayadi formula is garbled in the OCR; the form that reproduces every
number of his worked example is loss = c ÷ (14 − H − DP/BL).*

**Units**: results are savana years (360 days). BPHS (Santhanam) ×0.9856034 → solar; JP ×360/365.

## 3. Choosing the method
BPHS 43.30-32, BJ VII (Bhattotpala), Saravali 39: strongest of Lagna / Sun / Moon → Amsayu /
Pindayu / Nisargayu; equal → average; Saravali: all weak → each planet 1/7 of the maximum.
JP 5.33 extends to eight methods by the strongest planet. Phaladeepika 22.29 averages the three.
Strength = Shadbala (BPHS 27) for planets and Bhava Bala for the Lagna (`scripts/shadbala.py`).

## 4. Three-pair method
Pairs: (Lagna lord, 8th lord), (Saturn, Moon), (Lagna, Hora Lagna) — BPHS 43.33-40; Jaimini 2.1.2-8
(Jaimini's *manda* = Saturn by katapayadi). Movable+movable or fixed+dual = long; movable+fixed
or dual+dual = medium; movable+dual or fixed+fixed = short. Majority decides; all different →
Lagna/Hora-Lagna pair, unless the Moon is in the 1st/7th (then Saturn/Moon).
Saturn as contributor lowers the class unless in own/exaltation sign or joined/aspected only by
malefics; Jupiter in 1st/7th with only benefics raises it (BPHS 43.47-50; Jaimini 2.1.10-14).
Years: Santhanam's English table 120/108/96, 80/72/64, 32/36/40; the Sanskrit (Khemaraj v.34-58)
gives khandas per agreeing pair, each "full at the beginning, nil at the end" of the sign.
Jaimini year bands (not in the sutras): B. S. Rao 0-32/33-66/67-100 with degree interpolation;
Abhyankar 0-36/36-72/72-108.

## 5. Jaimini Shoola dasha
Each sign 9 years from the stronger of Lagna and 7th. **Niryana Shoola** (2.3.18): trines 1, 5, 9
of that starting sign — one falls in each 36-year third; the life class picks the third.
**Rudra** (2.1.35-43) = stronger of the lords of the 8th from Lagna and from the 7th; death in a
trine of Rudra's sign — 1st/2nd/3rd for short/medium/long. Maheshwara (8th lord from the
Atmakaraka) and Brahma are recorded in the notes but not used for timing here.

## 6. Maraka planets and the dasha of death
BPHS 44 (+ Sanskrit 22-23): 3rd and 8th are life houses, the 12th from each (2nd, 7th) maraka;
2nd stronger; their lords, malefics in them, malefics with their lords. Also the 8th and 12th
lords, a benefic related to the 12th lord, the 6th lord's dasa and 6/8/12 lords' sub-periods;
Saturn related to a maraka "kills first"; Rahu/Ketu in 1/7/8/12; malefic lords of 2nd/12th
from the Moon. Class-specific star dashas: short → Vipat (3rd from birth star), medium →
Pratyak (5th), long → Vadha (7th). A malefic's dasa kills in a malefic's sub-period, not a
benefic's (44.8 — in Santhanam; not found in the Sanskrit edition). Bhavartha Ratnakara and
Laghu Parashari give specific dasa/bhukti pairs (e.g. 2nd lord dasa with 12th lord bhukti).

## 7. The single "traditional" period
Santhanam's note to BPHS 44: decide the span first; where a maraka dasha coincides with it,
death; otherwise "difficulties equal to death". The code takes the class from the three pairs,
scores every antardasha in that window by the maraka rules above, adds weight when it overlaps
the indicated Jaimini Shoola dasha, and names the strongest period nearest the Jaimini span.

## 8. What the books say about this
- BPHS 43.1-3: "knowing longevity is difficult even for the gods".
- BPHS 44.10-14: longevity cannot be decided before age 20; protect the child by prayer,
  offerings and medicine — early death comes from the sins of parents or of past lives.
- Saravali 39.25, Phaladeepika 22.32: spans hold only for those of good conduct and diet.
  Bhattotpala: conduct and medicine can change the span.
- Garuda Purana (Pretakhanda ch.24, 32): a man is meant to live 100 years; misdeeds shorten it.
  It has no horoscopic longevity method; its Ayurvedic fatal signs give no lead time.
- Katha Upanishad 1.1.20-29: asked about death, Yama first refuses, then offers Naciketa any
  number of years instead; the text gives no means of predicting a death — it teaches that the
  Self is not born and does not die (1.2.18-19).

## 9. Verification
1. **Planet positions**: match published charts (Ram Mandir muhurta; Vivekananda) and PyJHora
   to the arc-minute (Rahu differs only by mean vs true node).
2. **Vimshottari dashas**: match PyJHora within one day (365.25 vs 365.256-day year).
3. **Book worked example**: Santhanam's Pindayu example (21 May 1944) reproduced planet by
   planet — 82.2501 vs printed 82.2502 savana years (81.066 solar). `tests/test_ayurdaya_book_examples.py`.
4. **Shadbala components**: BPHS 27 examples reproduced (Uchcha 50.75; Ahargana 65295 →
   Jupiter/Venus/Venus; Ayana conversions). The chapter has no full worked chart; PyJHora uses
   B. V. Raman's conventions and exceeds the BPHS 60-virupa cap for Dig bala, so it cannot
   referee.
5. **Back-test** on 8 charts printed in the books, with recorded death dates
   (`tests/backtest_recorded_deaths.py`): life class right 4/8 (three pairs), 3/8 (strength-chosen
   Parashari span); the single predicted antardasha contained the death 0/8; death fell inside a
   flagged danger period 2/8 although those periods cover ~62% of the window (worse than
   chance); death inside an indicated Jaimini Shoola dasha 1/8; mean error of the Parashari span
   21.9 years. Two rule corrections from the texts (Saturn's exception, Niryana Shoola) were made
   after the first run; they changed life-class 3→4/8 and Shoola 0→1/8.
   **Conclusion: the code follows the books; the books' methods did not predict these deaths.**

## 10. Known gaps and edition differences
- Combustion distances are not in these books — Surya Siddhanta orbs are used.
- Shadbala gaps (BPHS 27): Cheshta constants, planetary war, Drik bala details — see
  `shadbala.GAPS`.
- Hora Lagna is sunrise-convention sensitive (births near sunrise can change the third pair).
- BPHS English vs Sanskrit differ in chapter numbering and in the three-pair years; the 22nd-
  decanate maraka rule is in Santhanam but not the 1923 Sanskrit.
- Jaimini translators differ (Rao vs Abhyankar) on Maheshwara exceptions, year bands, and
  several katapayadi readings — Abhyankar follows the decoded numbers.
