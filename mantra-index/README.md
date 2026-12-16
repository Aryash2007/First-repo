# Viniyoga Mantra Index

An index of the mantras in 76 Hindu scriptures — the four Vedas and their ritual literature, the principal Upaniṣads,
the two epics, the eighteen Purāṇas and the Āgamas, Tantras and mantra compendia. Each mantra is classified by

1. **How** it is used (oblation, muttered repetition, praise-recitation, nyāsa, kavaca, chant …),
2. **When** it is used (daily rites, saṃskāras, Śrauta sacrifices, festivals, battle, illness, kāmya rites …),
3. **Purpose** (worship, health, long life, progeny, wealth, protection, victory, expiation, liberation …),
4. **Strength as the texts claim it** — tier A/B/C/D, quoted with its source — plus any japa / homa count the
   text prescribes and, for explicit formulas, the tantric gender class.

Every use is quoted with its source passage (Sanskrit) and an English summary. Nothing is asserted about a mantra
that its sources do not say; where a record carries only the compiler's summary of a passage, this is marked.

* **Web explorer**: `web/index.html` + `web/data/*.json` (published as a private claude.ai artifact).
* **Spreadsheet**: `data/mantras.xlsx` (one sheet per collection), `data/mantras.csv.gz` (all records, gzipped CSV).
* **Full data**: `data/mantras.jsonl.gz` (one JSON record per mantra with all uses and quotations).
* **Coverage check**: `data/bloomfield_coverage.json`.

## Numbers (current build)

| | |
|---|---|
| Records (mantra verses / formulas / hymn verses) | ≈ 66,700 |
| Records with at least one recorded use | ≈ 61,600 |
| Uses recorded (with source quotation and an English line) | ≈ 95,100 |
| Strength tiers | A ≈ 6,300 · B ≈ 17,000 · C ≈ 38,200 · D ≈ 5,100 |
| Explicit mantra formulas with tantric class | ≈ 810 |
| Records with a prescribed japa / homa count | ≈ 6,100 |
| Records with English translation | ≈ 32,790 (Upaniṣad ≈ 1,610 — all thirteen principal Upaniṣads and the Mahānārāyaṇa, complete; Itihāsa ≈ 1,710, incl. the whole Gītā, the Viṣṇu-sahasranāma, all three Mahābhārata Śiva-sahasranāmas, Bhīṣma's hymn and Vyāsa's Śatarudrīya; Purāṇa ≈ 4,060, incl. the whole Devī-māhātmya, the Lalitā-, Gaṅgā-, Garuḍa and Padma Viṣṇu- and the Liṅga and Śiva Purāṇa Śiva-sahasranāmas, the Pañcākṣara chapters, the Matsya graha-śānti and the Nārada Purāṇa's mantra chapters (Viṣṇu, Nṛsiṃha, Hanumān, the five Prakṛtis, Kārtavīrya kavaca, Lalitā); Tantra ≈ 7,950, incl. the whole Śāradātilaka, Mantra-mahodadhi and Mantrakaumudī, an approximate rendering of every Prapañcasāra verse (its OCR is damaged), the whole Vijñāna-bhairava, every indexed verse of the Kulārṇava, Mahānirvāṇa, Ahirbudhnya, Jayākhya, Lakṣmī-tantra and Sātvata Saṃhitā (the last largely Alaśiṅga Bhaṭṭa's commentary, summarised), the whole Vaikhānasa Mantrapraśna, the Tripurā-rahasya and the Kāmika, Kāraṇa, Raurava and Ajita Āgamas (the Raurava and Ajita from damaged OCR, approximate), and an English summary of every Mantra-mahārṇava and Tantrasāra (Kṛṣṇānanda) passage — the Tantrasāra's OCR is damaged, so these are summaries, not translations) |
| Explicit formulas with a word-by-word meaning | ≈ 680 |

## How to read a record

Each card on the web page (and each row of the spreadsheet) is one mantra unit — a Vedic verse or formula, a hymn
verse, a name-litany verse, or a mantra-rule verse — identified by its book and reference (e.g. `RV 7.59.12`,
`BhP 8.3.2`, `MNT 3.12`).

* **Name** — the named mantra or the passage it belongs to (e.g. "Mahāmṛtyuñjaya (Tryambaka) mantra",
  "Gajendra-stuti"). Automatically detected passages are named "Hymn of praise to …", "Litany of names to …",
  "Mantra rules for …", with the chapter title from the text's own colophon where available.
* **Devanagari** — the text; **English** — a published public-domain translation (source shown) or the compiler's.
* **Strength claimed** — the highest tier among the uses (A–D, see above).
* **Tags** — how / when / purpose, aggregated over all recorded uses.
* **Recorded uses** — each with its source reference, an English summary, the tier, and the Sanskrit passage it rests
  on. "Applies to the whole hymn/passage" marks uses prescribed for the hymn or passage as a unit.
* **Count prescribed** — japa / homa counts stated in the text (e.g. "one lakh repetitions", "homa of one-tenth").
* **Tantric class** — for explicit formulas: the formula, its syllable count and gender class (Śāradātilaka 2.58–59),
  with a **word-by-word meaning** (praṇava, seed-syllables with the deity each is assigned to, closing words such as
  namaḥ / svāhā / phaṭ, names in the dative) from a fixed lexicon (`scripts/gloss.py`); words outside it are left as
  they are.
* **Also found in (Bloomfield)** — for Vedic verses, the other texts that contain or cite the line.

## Strength tiers (claims made by the texts, not measurements)

* **A** — the source calls the mantra supreme, unfailing, the essence of the Veda, equal to a horse sacrifice, etc.
* **B** — the source states an explicit fruit (phalaśruti: "whoever recites this … obtains …").
* **C** — prescribed in a rite without a claim of power.
* **D** — no use or claim found in the books searched (or only a descriptive note).

Japa counts ("one lakh repetitions", "homa of one-tenth", "108 times" …) are read from the text and shown separately.
**Tantric class**: for explicit formulas the ending is classified as stated in Śāradātilaka 2.58–59 — *hūṃ phaṭ* →
masculine, *svāhā* → feminine, *namaḥ* → neuter — with the syllable count.

## Method

* **Vedic Saṃhitās** (books 1–4): every verse. Uses from Sāyaṇa's viniyoga notes, the Ṛgvidhāna, Sāmavidhāna,
  Ārṣeya-kalpa notes, and — by matching the opening words (pratīka) with which ritual texts quote mantras — the Gṛhya
  and Śrauta Sūtras and Brāhmaṇas (books 5–10, 24–31, 67–68), with hand-made rite tables (`notes/sutra_rites_*.tsv`).
* **Upaniṣads** (11–23): every unit; hand annotations for the mantras with traditional uses; self-stated fruits.
* **Epics** (32–33): the whole Bhagavad-gītā; 22 named stotras and mantras of the Mahābhārata and Rāmāyaṇa
  (Viṣṇu- and Śiva-sahasranāma, Āditya-hṛdaya, Arjuna's Durgā-stotra, Śamī and Āstīka mantras, Balā–Atibalā …)
  located by scanning every line for phalaśruti, with the epic's own statement of fruit.
* **Purāṇas** (34–51): every verse scanned. Detected: hymns (salutation density + address to the deity),
  name-litanies, kavacas, mantra-rule chapters and explicit mantras; their phalaśruti is read into categories
  (`scripts/phala.py`). 42 famous passages were located by hand (Devī-māhātmya, Gajendra-stuti, Nārāyaṇa-kavaca,
  Lalitā-sahasranāma, Pañcākṣara chapters …). Vedic mantras prescribed in the Purāṇas (e.g. Matsya 93: the nine
  planets) are attached to the Vedic records.
* **Āgamas, Tantras, compendia** (52–75): every verse scanned for mantra-rule content (seer / metre / deity, nyāsa,
  dhyāna, japa counts, homa, the six rites); in the mantra compendia (Prapañcasāra, Śāradātilaka, Mantra-mahodadhi,
  Tantrasāra …) a passage of mantra rules is extended over the neighbouring verses of the same rite (its meditation,
  worship and fruit). Standard bīja code-words in mantroddhāra are reported as hints (`scripts/bija.py`); hand
  annotations for central mantras (Mahānirvāṇa's Brahma-mantra and Ādyā-kālī mantra, Kulārṇava's puraścaraṇa chapter,
  the 112 dhāraṇās of the Vijñāna-bhairava, the Raurava's mantroddhāra and Vyomavyāpin exposition, the Tantrasāra's
  Bhuvaneśvarī, Śūlinī and Gaṇapati mantras …). The tantric class is given for the mantra itself, not for the nyāsa
  formulas around it.
* **Bloomfield's Vedic Concordance** (76): used to verify coverage and to list, for each Vedic verse, the other texts
  that contain or cite it.

## Status by book

| Books | Status |
|---|---|
| 1–4 Vedic Saṃhitās | complete (RV 10,552 · AV 5,839 · VS 1,962 · TS 650 units — kaṇḍikās where the source marks them, otherwise anuvākas · SV 1,870) |
| 5–10 Brāhmaṇas / Āraṇyakas | used as sources of uses (citations of mantras), not indexed as mantras |
| 11–23 Upaniṣads | complete text; uses for the units that have them |
| 24–31 Kalpa-sūtras | used as sources of uses (≈ 10,000 citations) |
| 32–33 Rāmāyaṇa, Mahābhārata | Gītā complete; named stotras / mantras; uses for Vedic mantras |
| 34, 36–41, 43–44, 47–51 Purāṇas | scanned verse by verse (GRETIL; Brahmavaivarta, Śiva saṃhitās, Lalitā-sahasranāma from Wikisource) |
| 35 Padma, 42 Bhaviṣya, 45 Varāha, Matsya 177–291 | scanned verse by verse from Sanskrit Wikisource |
| 46 Skanda | GRETIL (Adhy. 1–31, Revākhaṇḍa) + all khaṇḍas from Sanskrit Wikisource (1,730 chapter pages), scanned verse by verse |
| 52 Kāmika, 56–63, 65–66 | scanned (Wikisource / GRETIL / Muktabodha) |
| 53 Kāraṇa, 54 Ajita, 64 Rudrayāmala (Uttaratantra), 70 Prapañcasāra, 71 Śāradātilaka, 72 Mantra-mahodadhi | from OCR of printed editions (Rudrayāmala: R. P. Tripathi's edition, 58 of 66 paṭalas; Prapañcasāra: 1910 Vani Vilas edition, 27 of 36 paṭalas; Mantra-mahodadhi: 24 of 25 taraṅgas) — verses with mantra content kept; OCR errors possible |
| 55 Raurava | vol. 1 of the IFP edition (N. R. Bhatt, 1961; OCR): Vidyāpāda 1–10 (with the Rauravasūtrasaṃgraha), Kriyāpāda 1–26, Saurapūjā appendix — 1,039 root verses; footnote quotations from other Āgamas excluded; verse numbers follow the printed numbers where the OCR kept them |
| 75 Tantrasāra (Kṛṣṇānanda) | Chowkhamba 1938 edition, fascicles 1–9 (OCR): paricchedas 1–2 (guru and disciple, times, rosary, dīkṣā, daily rite; mantras of Bhuvaneśvarī, Tripurā, the Nityās, Śūlinī, Vāgīśvarī, Gaṇapati, Śrī …), prose and quoted verse in 1,088 units; the later paricchedas are not in this scan |
| 73 Mantra-mahārṇava | only the part available on Wikisource |
| 74 Mantramuktāvalī | no usable digital text found — it exists online only as manuscript images; not indexed |
| 69 Bṛhaddevatā | used for deity / legend notes on the Ṛgveda verses it cites |
| 76 Bloomfield | coverage check: RV 96.9 %, AV 88 %, VS 94.5 % of index records found in the concordance |

Supplementary (outside the 76 books, used because they are mantra compendia): Puraścaryārṇava, Mantrakaumudī.

## Sources and licences

Texts: VedaWeb (Cologne; CC BY-NC-SA), GRETIL (Göttingen; CC BY-NC-SA where stated), Sanskrit Wikisource (CC BY-SA),
Muktabodha e-text of the Mahānirvāṇa (CC BY-NC), archive.org scans (Śāradātilaka, Ajita, Kāraṇa, Raurava, Prapañcasāra,
Mantra-mahodadhi, Rudrayāmala, Tantrasāra, Bloomfield, Whitney, Besant). TITUS (Frankfurt) was read for references only and is not republished. English: Griffith, Whitney, Besant
(public domain), otherwise the compiler's translation or summary, marked as such. The compiled dataset is released
under CC BY-NC-SA 4.0.

## Rebuilding

The corpus is downloaded to a scratch directory by the crawl scripts (`scripts/crawl_*.py`, `mlib.fetch`), then:

```
build_rv.py → build_rv_full.py → parse_whitney.py → build_av.py → parse_griffith_vs.py → parse_keith_ts.py → build_yv.py
→ build_sv.py → build_rvkh.py → parse_muller.py → build_upanisad.py → build_sutra_uses.py → parse_besant.py → build_epic.py
→ build_purana.py → build_puranic_citations.py → build_tantra.py → build_brhaddevata.py → build_bloomfield.py
→ merge.py → export_xlsx.py
```

Hand-made tables live in `notes/` (rite tables, annotations of famous passages, translations).

## Known limitations

* English translation is aligned for the Ṛgveda (Griffith), most of the Atharvaveda (Whitney / Griffith), the Sāmaveda
  (via the Ṛgveda), the Vājasaneyi (Griffith), the Taittirīya Saṃhitā (Keith, per anuvāka), most of the principal
  Upaniṣads (Müller), the Gītā (Besant), the Mārkaṇḍeya Purāṇa incl. the Devī-māhātmya (Pargiter 1904), the Matsya
  Purāṇa (Sacred Books of the Hindus, 1916–17), the Mahānirvāṇa Tantra (Avalon 1913) and the hand-annotated passages.
  These old translations number verses a little differently from the Sanskrit editions used here, so they are aligned
  chapter by chapter by the Sanskrit names and terms both share (`scripts/align_en.py`); only small, supported offsets
  are kept, the source line names the translator's verse when it differs, and boundaries between neighbouring verses
  are approximate. Their text is OCR and may contain misread letters. Other Purāṇa and Tantra verses carry the English
  summary of their use; no numbered public-domain English was found for them (Dutt's Garuḍa and Wilson's Viṣṇu are
  unnumbered prose).
* Automatic detection in the Purāṇas and Tantras finds hymns and mantra-rule passages by their wording; its use texts
  are generated from the explicit fruit-statements and may be terse. Hand-checked passages are marked "annotated".
* Bīja code-word hints name standard equivalents only; full mantroddhāra decoding is not attempted.
* Every record has a unique reference. Where a source repeats a verse number for a different verse, the later one is
  marked '~2'; exact duplicates in the sources (the Taittirīya pages carry the text twice) are dropped. OCR'd footnote
  apparatus and index pages are filtered out, and the separators, chapter headers and line markers of the GRETIL files
  are removed from the verse texts.
* OCR-derived texts (Śāradātilaka, Ajita, Kāraṇa, Raurava, Prapañcasāra, Mantra-mahodadhi, Rudrayāmala, Tantrasāra,
  Bloomfield) can contain misread letters and numbers; where printed verse numbers were lost, references are counted
  in sequence and may be off by a few verses (a '~2' suffix marks a second unit under the same number).
