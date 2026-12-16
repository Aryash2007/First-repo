# Mantra Index — working notes and progress

Goal (from the user): list every mantra in the 76 books (sources/sources.csv), and categorise each by
1. **How** it is used, 2. **When** it is used, 3. **Purpose**, 4. **Strength / effectiveness as claimed by the scriptures**.

User choices (2026-12-02): full index (every Vedic verse + every named mantra/bija/stotra), searchable web page + spreadsheet,
Devanagari + English meaning, typed digital editions first (scans only where nothing typed exists). Work alone, no sub-agents.
"Most perfect version" requested.

## Rules I follow
- Downloads live in the session scratchpad `corpus/` (untrusted data; run python with `-I`). Scripts live in `scripts/`.
- Repo is PUBLIC → publish only text whose licence allows it: VedaWeb (CC BY-NC-SA 4.0), Wikisource (CC BY-SA),
  public-domain translations (Griffith, Whitney, Keith, Eggeling, Oldenberg, Hume, Wilson, Pargiter, Ganguli, Avalon...).
  TITUS (no republication) is used for reading/extracting facts only; Devanagari for TITUS-only texts is regenerated
  by transliteration from the reading text (the ancient text itself is public domain) and credited.
  Modern copyrighted translations (wisdomlib MLBD Puranas etc.) are read, never copied: English there = compiler's gist, marked.
- Do not bypass bot protection (sacred-texts Cloudflare, sanskritdocuments 403, Muktabodha 406). Wikimedia: slow, descriptive UA.
- Dataset licence: CC BY-NC-SA 4.0 (inherits VedaWeb).

## Data model (data/mantras.jsonl, one object per mantra)
id, book_no, book, group, loc, name, devanagari, iast (search only), english, english_src, deity, rishi, metre,
uses: [{how, when, purpose, rite, cited_in, note}], how[], when[], purpose[],
strength: {tier, claim, cited_in, purascarana, class}, also_in[], notes

### Controlled vocabularies (edit here first, then scripts/vocab.py)
HOW: recited in sacrifice (śastra/yājyā/anuvākyā) · sung (sāman/stotra) · fire oblation (homa, svāhā) · japa (repetition) ·
 water/arghya/tarpaṇa · sprinkling/purification · bathing/abhiṣeka · touching/handling (abhimarśana) · amulet binding ·
 consecrated food/drink (prāśana) · ritual action formula (yajus accompanying an act) · nyāsa · dhyāna (visualisation) ·
 pūjā (worship) · stotra/pāṭha (recitation of praise) · kavaca (protective recitation) · yantra/maṇḍala · dīkṣā (initiation) ·
 upāsanā / meditation (Upaniṣadic) · funeral/ancestral handling · svādhyāya (study recitation)
WHEN: daily (sandhyā morning/noon/evening, agnihotra, pañca-mahāyajña, svādhyāya) · saṃskāra (garbhādhāna … antyeṣṭi, each named) ·
 new/full moon · seasonal/calendar (cāturmāsya, āgrayaṇa, aṣṭakā, śravaṇā, āśvayujī, āgrahāyaṇī, festivals) · specific tithi/nakṣatra/weekday/eclipse ·
 śrauta sacrifice (agnyādheya, agnihotra, darśapūrṇamāsa, soma/agniṣṭoma, agnicayana, vājapeya, rājasūya, aśvamedha, sautrāmaṇī, pravargya …) ·
 house/building · agriculture & cattle · journey · battle · illness/crisis · omen/bad dream · expiation after a fault · temple/consecration (pratiṣṭhā) ·
 initiation · any time (kāmya, as desired)
PURPOSE: worship/praise · health/healing · longevity · progeny/safe birth · marriage/love/harmony · wealth/prosperity · cattle/agriculture ·
 protection (rakṣā) · victory/power/kingship · expiation of sin · purification · knowledge/intellect/memory · liberation (mokṣa) ·
 peace/averting evil (śānti) · rain/weather · hostile magic (abhicāra, recorded as stated) · ancestors (pitṛ) · heaven (svarga) ·
 supernatural attainment (siddhi) · removal of obstacles · general ritual completion (part of a rite, no separate goal)
STRENGTH (only what texts claim — never my opinion):
 A = text calls it supreme / best of mantras / mahāmantra, or says nothing is higher;
 B = text states explicit fruit (phalaśruti) or a quantified result;
 C = prescribed for a purpose in a rite, no explicit claim of power;
 D = no claim and no recorded use in these books.
 Extra fields: purascarana (japa count the text requires), class (tantric: male/female/neuter; piṇḍa/kartarī/bīja/mantra/mālā by length) with citation.

## Phases / status
- [x] Network: GRETIL, TITUS, en.wikisource, sacred-texts(Cloudflare-blocked), muktabodha(406) added to environment
- [x] GRETIL full Sanskrit zip (2020) downloaded; GRETIL TEI catalogue (798 texts) listed
- [x] VedaWeb Rigveda (Devanagari Eichler, Aufrecht, Griffith, addressees) cloned at /home/user/vedawebproject/vedaweb-data
- [ ] Phase 1 sources for 76 books (sources/sources.csv status column)
- [ ] Phase 2 Samhitas: RV · AV · VS · TS · SV
- [ ] Phase 3 uses: Grihya/Shrauta sutras, Brahmanas, Rigvidhana, Samavidhana, Brihaddevata, Kausika (aux)
- [ ] Phase 4 Upanishads, epics, Puranas
- [ ] Phase 5 Agamas, Tantras, compendiums (mantroddhara decoding)
- [ ] Phase 6 Bloomfield cross-check
- [ ] Phase 7 strength tiers + web page + xlsx

## Key data sources found (beyond the plan)
- VedaWeb (Cologne) Rigveda: Eichler Devanagari + Aufrecht + Griffith aligned per verse, CC BY-NC-SA → /home/user/vedawebproject/vedaweb-data
- Sanskrit Wikisource: RV (seer, per-verse deity & metre, Sāyaṇa bhāṣya with viniyoga), AV (same, Sāyaṇa quoting Kauśika),
  Śukla YV (Devanagari with adhyāya rite headings), Taittirīya Saṃhitā (anuvāka rite headings). Crawled to corpus/wikisource_sa/{rv,vedas2}
- Whitney AV (archive.org OCR) parsed → data/work/av_whitney.jsonl (534/588 hymns: purpose title, anukr, Kauśika notes)
- Griffith AV on en.wikisource is incomplete (many 404) → corpus/wikisource_en/av_griffith
- GRETIL bundle has: SV, RV-Khila, Kauśika, Ṛgvidhāna, Āśv/Śāṅkh GS+ŚS, KB, ŚāṅkhĀ, GB, PB, Upaniṣads, Āp GS, Vaikh mantrapraśna,
  Vijñānabhairava, most Purāṇas, Rāmāyaṇa, MBh, Gītā (tei/transformations/plaintext). TITUS has VS/TS/AB/TB/TA/KātyŚS/PārGS/GobhGS/KhādGS/BaudhGS+ŚS/ĀpŚS.

## Pipeline (scripts/)
mlib.py (fetch, transliteration iast_to_deva, ia_fulltext) · vocab.py (categories) · codes.py (short codes) · ritual_terms.py (gists)
build_rv.py → rv.jsonl · build_rv_full.py → rv_full.jsonl (+ Sāyaṇa + Ṛgvidhāna) · parse_whitney.py · ws_parse.py · crawl_ws.py · rvfind.py

## Log
- 2026-12-02: setup, source survey, decisions above.
- 2026-12-03: RV base (10,552 verses) done; Ṛgvidhāna fully read → notes/rgvidhana_annotations.tsv (267 rows, tiers A50/B169/C48);
  RV merge with Sāyaṇa viniyoga working (re-run build_rv_full.py when rv crawl finishes).
  NEXT: AV build (GRETIL + Wikisource Sāyaṇa/Kauśika + Whitney + Griffith), RV-Khila records (Śrī Sūkta etc.), VS, TS, SV.
- 2026-12-03 (later): AV/VS/TS/SV/RV-Khila built; sutra matcher (pratika.py + sutras.py + build_sutra_uses.py) over GRETIL+TITUS
  sūtras/brāhmaṇas + Sāmavidhāna → 10,213 uses; rite tables notes/sutra_rites_*.tsv (ĀśvGS, ŚāṅkhGS, PārGS, GobhGS, KhādGS).
  Release 1 published (artifact https://claude.ai/artifact/6cbJ1LeYeJ64Wbhp6zyW1v), repo data/mantras.csv/.xlsx/.jsonl.gz.
  Upaniṣads built (1,613 units, 55 annotated in notes/upanisad_annotations.tsv; GRETIL + Wikisource). Release 2 published.
  Pipeline order: build_rv.py → build_rv_full.py → build_av.py → build_yv.py → build_sv.py → build_rvkh.py → build_upanisad.py
  → build_sutra_uses.py → merge.py → export_xlsx.py ; web: web/index.html + web/data/*.json
  NEXT: Epics (Rāmāyaṇa: Āditya-hṛdaya etc.; MBh: Gītā, Viṣṇu-sahasranāma, other stotras), 18 Purāṇas (stotras, kavacas,
  sahasranāmas, bīja/mūla mantras, phalaśruti → strength), then Āgamas/Tantras/compendia (mantroddhāra), Bloomfield.
  Known gaps: English for ~50% AV, most VS/TS; Upaniṣad English only for annotated units.
- 2026-12-03 (session 3): Epics (build_epic.py: Gītā 700 + 22 MBh/Rām passages, Besant PD English (parse_besant.py),
  compiler translations notes/epic_english.tsv, verse uses notes/epic_verse_uses.tsv, Vedic xuses).
  Purāṇas: purana_parse.py (all GRETIL ref styles), build_purana.py (hymn/name-litany/kavaca/mantra-rule/explicit-mantra
  detection + phala.py fruit reader; 42 hand-located passages notes/purana_annotations.tsv), purana_ws.py (Wikisource:
  Lalitā-sahasranāma, Brahmavaivarta, Śiva saṃhitās 2–6, …), build_puranic_citations.py (Vedic pratīkas in Purāṇas +
  notes/purana_vedic_uses.tsv navagraha table). Tantras: tantra_texts.py + build_tantra.py (Kulārṇava, Mahānirvāṇa,
  VBT, Vaikhānasa MP, Lakṣmī T, Jayākhya, Sātvata, Ahirbudhnya, Kāmika, Tantrarāja, Tripurārahasya, Śāradātilaka OCR,
  Ajita/Kāraṇa OCR, Puraścaryārṇava + Mantrakaumudī supplementary), bija.py hints, notes/tantra_annotations.tsv.
  Bṛhaddevatā notes (build_brhaddevata.py), Bloomfield cross-check (build_bloomfield.py; data/bloomfield_coverage.json).
  merge.py: *_xuses.json, passage gkeys, Śāradātilaka 2.58–59 gender class, japa counts, concordance xrefs.
  Web release 3 published (text-group facet, count/formula filters). README.md written.
  Pipeline: … build_upanisad → build_sutra_uses → parse_besant → build_epic → build_purana → build_puranic_citations
  → build_tantra → build_brhaddevata → build_bloomfield → merge → export_xlsx.
  NEXT: integrate Wikisource Padma / Bhaviṣya / Varāha / Matsya 177+ / Skanda when crawled (crawl_puranas*.sh);
  more hand annotations for famous Purāṇa / Tantra mantras; English for more stotras.
- 2026-12-03 (session 3, later): Wikisource Purāṇas integrated as they arrive (purana_ws.load_set: '॥ n ॥', dotted
  numbers, Padma-style 'text१।' fallback, colophons → chapter titles). Padma (708 pages) done; Bhaviṣya, Matsya 177+ being
  crawled by /tmp/.../scratchpad/crawl_puranas3.sh (log crawl_puranas3.log); Skanda still to crawl
  (TREE_FILTER="स्कन्दपुराण" python3 crawl_ws_tree.py p_skanda "स्कन्दपुराणम्" — background jobs die after 2 h; rerun resumes from cache).
  build_purana.py: deity from chapter title, verse-level mantra-rule pass for mantra-dense chapters, Agni ':n' notes
  stripped. Mantras CSV now shipped gzipped (data/mantras.csv.gz; plain CSV git-ignored).
  After crawls: build_purana → build_puranic_citations → merge → export_xlsx → republish artifact (list files first:
  Artifact action=list scope=files, then publish with all web/data files) → commit.
- 2026-12-03 (session 3, release 4+): English alignment added — parse_griffith_vs.py fixed (VS 1,077), parse_keith_ts.py
  (Keith 1914 TS, 1,183 units by anuvāka), AV via RV parallels (+799), parse_muller.py (Müller SBE 1/15 Upaniṣads, 836
  units; explicit OCR line spans in RANGES). Bhaviṣya/Matsya crawled; Skanda crawl running (crawl_skanda.sh, resumable).
  Release 4 published (Version 4). Pipeline additions: parse_griffith_vs → build_yv (uses ts_keith.json);
  parse_muller → build_upanisad. NEXT: finish Skanda crawl → build_purana → build_puranic_citations → merge → export →
  republish (Artifact list files first) → commit.
- Release 6: Mantra-mahodadhi (Malaviya ed. OCR, taraṅgas via ocr_root_verses(unit="तरङ्ग")) and Rudrayāmala Uttaratantra
  (Tripathi ed. OCR, ocr_inline_verses with ordinals to 66; repeated verse numbers kept with '~n' suffix); compendia use
  mantra-rule threshold 2. Not available: Raurava (OCR garbage), Prapañcasāra (commentary-dominated scans),
  Mantramuktāvalī (manuscript images), Kṛṣṇānanda's Tantrasāra (scan yields ~60 verses).
- Release 7: Prapañcasāra (Vani Vilas 1910, wg1074/5 OCR; ocr_root_verses with ORDN_EXT, maxch=36) — 1,073 root verses.
- Release 8: Raurava vol. 1 (DLI scan 2015.495924; tantra_texts.raurava): chapters fitted as the heaviest non-decreasing
  sequence of running heads / '[n पटलः]' headings / colophons per pāda; footnote zones skipped per page; runs of ≥ 12
  unnumbered lines dropped (quoted parallels); verse numbers anchored on printed numbers (७→५, ९↔१ OCR confusions
  corrected) — 1,039 verses. Kṛṣṇānanda's Tantrasāra (Chowkhamba 1938 fasc. 1–9, archive.org aulj_…;
  tantra_texts.tantrasara): paricchedas 1–2, 1,088 prose/verse units, sections from 'atha …' headings. Compendia:
  mantra-rule passages extended over neighbouring verses with ≥ 1 mantra feature. Tantric class now taken from the
  longest non-nyāsa formula. Annotations: Raurava K1–K4, V10; Tantrasāra Bhuvaneśvarī, Śūlinī, Gaṇapati (2).
  Still unavailable: Mantramuktāvalī (manuscript images only).
- Release 9: English for Purāṇa / Tantra verses. parse_pargiter.py (Mārkaṇḍeya, Pargiter 1904: canto chain from OCR'd
  roman heads, margin-number chain, number-column pages as verse ranges), parse_sbh_matsya.py (SBH Matsya 1916–17:
  paragraph ranges '—n.' / '—a-b.', chapters from headings and 'Here ends the <ordinal> chapter'), parse_avalon.py
  (Mahānirvāṇa, Avalon 1913: '(n)' markers, two complementary DLI scans). align_en.py aligns each chapter to the
  Sanskrit by shared name stems (Viterbi over offsets −10…+10), keeps |d| ≤ 4 with local evidence (or d = 0 where the
  chapter shows it), rejects OCR-garbled English (share of known words < 0.8, vocabulary built from the translations).
  The alignment now runs in merge.py (attach_all), as do the hand tables notes/*_english.tsv, so new translations need
  only merge + export. Compiler's translations added: Gajendra-stuti (BhP 8.3), Nārāyaṇa-kavaca (BhP 6.8),
  Mahāmṛtyuñjaya chapter (SivP 2.2.38) and every Devī-māhātmya verse Pargiter's alignment left without English.
  gloss.py: word-by-word meaning of explicit formulas (formula_meaning field; web card; spreadsheet column).
  Spreadsheet gains count / tantric class / word-by-word columns.
- Release 10 (quality audit): merge.py now (1) removes GRETIL debris from Purāṇa / Tantra texts (separator lines,
  chapter headers, 'BrP_33.22a' line markers, '{speaker uvāca:}' braces, page refs, preceding colophons) and regenerates
  GRETIL Devanagari from the cleaned IAST; (2) drops OCR apparatus / index lines (> 5 % Latin/digits/symbols, or ≥ 3
  'n.nn' index refs); (3) makes every id unique (identical duplicates dropped, different texts '~k'); (4) writes an
  English line for every use that lacked one (from its how/when/purpose and citation). build_yv.dedupe_ts: the TS
  Wikisource pages carry the text twice → 650 distinct units (was 1,317 with duplicates); section headings kept.
  Compiler's English: the whole Lalitā-sahasranāma (BndP LSN). Web: search ranks name matches, then names beginning
  with the query, then tier. Checked in headless Chromium: no console errors.
- Release 11: compiler's English for the Mahābhārata's Viṣṇu-sahasranāma (13.135) and Śiva-sahasranāma (13.17,
  incl. the starred passages) in notes/epic_english.tsv; 20,949 records with English.
- Release 12: compiler's English for the three Pañcākṣara (namaḥ śivāya) passages — Liṅga 1.85 (rules, nyāsa, receiving
  the mantra, japa kinds and counts, rosaries, viniyoga for health, planets, dreams, expiation), Śiva Purāṇa 1.17
  (praṇava and pañcākṣara, japa counts, puraścaraṇa) and Vāyavīya 7.2.12–14; GRETIL '<…>' editorial headings and
  'LiP, 1, 85 /' headers removed from verse texts. 21,507 records with English.
- Release 13: compiler's English for the Nārada Purāṇa's Hanumān mantra chapter (1.74), Bhīṣma's hymn (MBh 12.47),
  Vyāsa's Śatarudrīya (MBh 7.173), the end of Dakṣa's hymn (12.274), the Gaṅgā-sahasranāma (Skanda 4.29) and three
  Purāṇa Śiva-sahasranāmas (Liṅga 1.65 and 1.98, Śiva 4.35); chapter headers after a separator line now removed too.
  22,507 records with English.
- Release 14: compiler's English for the whole Vijñāna-bhairava (162 verses), Kulārṇava 15 (puraścaraṇa: places,
  seats, breath-control, rosaries, the sixty defects of mantras, the ten purifications, the siddha–sādhya–susiddha–ari
  chart, conduct during japa) and 17 (inner meanings of guru, dīkṣā, japa, nyāsa, mudrā, yantra …), and the Nārada
  Purāṇa's mantra chapters for Viṣṇu/Varāha/Dharaṇī (1.70) and Nṛsiṃha (1.71). The corrupt spelling-out of the
  'thousand-syllable' Nṛsiṃha mantra (1.71.162–203) is rendered as the recoverable formula words with a note.
- Release 15: passage detection in the Purāṇas reworked after an audit of the largest automatic passages. Kavacas now
  need a run of 'may … protect' verses (sandhi forms included) announced as kavaca / varma / rakṣā and run to the
  kavaca's closing self-mention; name-litanies are the stretch free of narrative verbs after their announcement
  (stories and tables of contents refused); worship procedures dense with mantra steps are mantra-rule passages.
  Dropped as false: genealogies, battle and story chapters, the Skanda table of contents (≈ 6,800 records); added:
  mantra chapters such as Nārada 1.84–1.87 (Devī, yakṣiṇī mantras), Agni Purāṇa rites (≈ 6,400). Link, footnote and
  heading debris of the online sources removed from verse texts; records that had only Devanagari (VS, TS, SV and
  six Upaniṣads) now carry an IAST transliteration. English added: Garuḍa and Padma Viṣṇu-sahasranāmas, Padma 7.17,
  Nārada 1.77, 1.82, 1.83, 1.89, Matsya 93, Skanda 1.17, the Mahābhārata appendix Śiva-sahasranāma (12 App. 28),
  Īśa and Māṇḍūkya. 24,741 records with English.
- Release 16: kavaca passages carry the Sanskrit genre word in their names (search 'kavaca' finds them); new deities
  Kārtavīrya and Dattātreya, and the planet (Navagraha) deity no longer triggered by any mention of 'graha' or 'ketu';
  mantra-rule passages run to the chapter's end when the rite continues there; the Śaṅkara commentary interleaved in
  the Taittirīya records removed; nasal marks of the Mahānārāyaṇa source fixed; search ranks an exact phrase first.
  Compiler's English completes the principal Upaniṣads: Kaṭha, Aitareya, Taittirīya, Muṇḍaka, Kauṣītaki,
  Śvetāśvatara, Chāndogya and Bṛhadāraṇyaka gaps, and the whole Mahānārāyaṇa (1,609 of 1,613 Upaniṣad records).
  25,461 records with English.
- Release 17: compiler's English for every indexed verse of the Śāradātilaka (1,248 verses, paṭalas 1–25: the
  emanation of sound, maṇḍalas and fire-pits, initiation, the mantra defects and ten purifications, the mātṛkā and
  script of the elements, Sarasvatī, Lakṣmī, Bhuvaneśvarī, Durgā, Tripurā, Gaṇapati, the Sun, Viṣṇu's forms,
  Nṛsiṃha, Sudarśana, Kṛṣṇa, Śiva, Dakṣiṇāmūrti, Aghora, the Gāyatrī, the six rites and the yantras, yoga). Coded
  mantra extractions are rendered with the decoded seed in brackets where it is clear and marked (?) where it is
  not; harmful rites are translated as the text gives them, without endorsement. The Mantra-mahārṇava's long prose
  passages (yakṣiṇī, apsaras, kinnarī and Kātyāyanī rites, the Dhanadā procedure) carry an English summary,
  labelled as such. 26,796 records with English.
- Release 18: compiler's English for every indexed verse of the Mantra-mahodadhi (1,658 verses, taraṅgas 1–24:
  bhūtaśuddhi and the fire rite, Gaṇeśa, Kālī and Sumukhī, Tārā and Nīla-Sarasvatī, Chinnamastā, the yakṣiṇīs,
  Bālā and Laghuśyāmā, Bagalāmukhī and Annapūrṇā, Vārāhī, Śrīvidyā and its nine enclosures, Hanumān, Viṣṇu,
  Nṛsiṃha and Kṛṣṇa, the Sun, Mars and Vyāsa, Mahāmṛtyuñjaya, Kubera and Gaṅgā, Kārtavīrya and the lamp rite, the
  six rites, Navārṇa and the Saptaśatī, the earthen liṅga, Yama and Citragupta, Āsurī, the yantras, daily
  worship, the Damanaka and Pavitra festivals, and the purification of mantras). Coded extractions keep the decoded
  mantra in brackets where it is clear; the Hindi glosses and Sanskrit commentary lines of the source are
  translated and marked as such. 28,454 records with English.
- Release 19: English for every indexed verse of the Prapañcasāra (262). Its OCR text is damaged in many places, so
  these are labelled "compiler's rendering (OCR text damaged in places; approximate)", with unreadable stretches
  marked. Of the books named in the request, every mantra compendium now has English except Kṛṣṇānanda's
  Tantrasāra, whose Bengali-print OCR is too garbled for a verse translation; supplementary compendia outside the
  76-book list (Puraścaryārṇava, Mantrakaumudī, Tantrarāja, Rudrayāmala and others) are still without English.
- Release 20: an English summary for every indexed passage of Kṛṣṇānanda's Tantrasāra (743 records: the
  preliminaries, initiation, the Mātṛkā and bhūtaśuddhi, then the mantras of Bhuvaneśvarī, Śūlinī, Durgā,
  Mahiṣamardinī, Jayadurgā, Nityā and Vajraprastāriṇī, Sarasvatī/Vāgīśvarī and Pārijāta-Sarasvatī, the Gaṇapati
  family (Mahāgaṇapati, Heramba, Kṣipraprasāda, Haridrā and Ucchiṣṭa Gaṇeśa), Lakṣmī and Mahālakṣmī). The Bengali-
  print OCR is too garbled for a verse translation, so each is labelled "compiler's summary of the passage (OCR text
  damaged)"; mantras are given decoded where the extraction is clear and marked "(?)" where not. With this, every
  mantra compendium named in the request has English. 29,459 records with English.
- Release 21: English for every indexed verse of the smaller Āgamas and Saṃhitās — the Ahirbudhnya (206), Jayākhya
  (269) and Lakṣmī-tantra (322) Saṃhitās, the Tripurā-rahasya (11), the Kāmika (54), Kāraṇa (25), Raurava (109) and
  Ajita (22) Āgamas, and the remaining gaps of the Kulārṇava (57) and Mahānirvāṇa (40). The Raurava and Ajita scans
  are damaged OCR, so those are labelled approximate; commentary lines (the Lakṣmī-tantra's, the edition's Hindi
  glosses) are translated and marked as commentary; coded name- and seed-mantras are given decoded with their
  meaning (e.g. the Lakṣmī-tantra's Śrī-sūkta name-mantras, the Ahirbudhnya weapon-mantras). 30,574 records with
  English.
- Release 22: English for every indexed passage of the Sātvata Saṃhitā (349; most records are lines of Alaśiṅga
  Bhaṭṭa's commentary, so those carry a labelled summary, the verses a translation) and for most of the Vaikhānasa
  Mantrapraśna (473 of 609: the index lines are described as such; the long lists of invocation, svāhā and namaḥ
  formulas are rendered name by name; quoted Vedic verses are translated or identified). 31,396 records with English.
- Release 23: the rest of the Vaikhānasa Mantrapraśna (all 609 indexed passages now have English; praśna 7's
  obscure oblation hymn to Viṣṇu as the Supreme Self, in two recensions, is summarised and labelled approximate).
  The Mantrakaumudī (1,257 passages) is in progress.
- Release 24: English for the whole Mantrakaumudī (all 1,257 indexed passages), including its closing catalogue of
  coded mantras (chapter 36: Dhūmāvatī, Durgā, Śūlinī, Chinnamastā, Tripurabhairavī, the Śrīvidyā kūṭas, Mahākālī,
  Mātaṅgī, Gaṇapati, Rāma, Varāha, Nṛsiṃha, Gopāla-Kṛṣṇa, Dakṣiṇāmūrti, Aghora-astra and others), each decoded where
  the code is clear and marked "(?)" where it is not. 32,789 records with English. The Tantrarāja is in progress.
