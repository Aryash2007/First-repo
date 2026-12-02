#!/usr/bin/env python3
"""Classical longevity and death-period reading, computed exactly as the books describe.

OWN CHART ONLY: this script refuses to run unless --confirm-own-chart is given, which asserts the
person asking is the owner of the birth data (policy chosen by the user of this skill).

  python3 longevity.py --confirm-own-chart --date 1990-08-15 --time 14:35 --place Delhi
  python3 longevity.py --confirm-own-chart --date ... --json

Methods (see references/longevity-methods.md for verse citations):
  1. Pindayu / Amsayu / Nisargayu with haranas — BPHS 43, Brihat Jataka VII, Jataka Parijata 5,
     Saravali 39, Phaladeepika 22 — each book's variant computed separately.
  2. Choice of method by strength (Lagna/Sun/Moon) — BPHS 43.30-32 using Shadbala (BPHS 27).
  3. Three-pair method — BPHS 43.33-49; Jaimini 2.1 (Abhyankar & B.S. Rao year bands).
  4. Jaimini Rudra and Shoola dasha — Jaimini 2.1.35-48, 2.3.18.
  5. Maraka dashas (Vimshottari) — BPHS 44, Laghu Parashari, Bhavartha Ratnakara, JP 18.
  6. One predicted period — Santhanam's note to BPHS 44: where the computed span and a maraka
     dasha coincide, death; otherwise 'difficulties equal to death'.
"""
import argparse
import json
import os
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import swisseph as swe  # noqa: E402

import ayurdaya as A  # noqa: E402
import dasha as D  # noqa: E402
import ishta_devata as I  # noqa: E402
import shadbala as SB  # noqa: E402

SIGNS = A_SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio",
                   "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
NATURAL_MALEFICS = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
CLASS_WINDOWS = {  # ages; BPHS 44.10-14 (short <31/32, medium to 64, long 64-100/120)
    "short": (0, 32), "medium": (32, 64), "long": (64, 120)}


def hora_lagna(jd, lat, lon):
    """Sun's longitude at sunrise + 1 sign per hour (2.5 ghatis) elapsed (BPHS ch.4 Hora Lagna)."""
    geo = (lon, lat, 0.0)
    _, t = swe.rise_trans(jd - 1, swe.SUN, swe.CALC_RISE | swe.BIT_DISC_CENTER, geo, 0, 0,
                          swe.FLG_MOSEPH)
    rise = t[0]
    while True:
        _, t = swe.rise_trans(rise + 0.01, swe.SUN, swe.CALC_RISE | swe.BIT_DISC_CENTER, geo, 0,
                              0, swe.FLG_MOSEPH)
        if t[0] > jd:
            break
        rise = t[0]
    sun = swe.calc_ut(rise, swe.SUN, swe.FLG_MOSEPH | swe.FLG_SIDEREAL)[0][0]
    return (sun + (jd - rise) * 24 * 30) % 360, rise


def sripati_starts(jd, lat, lon):
    cusps, _ = swe.houses_ex(jd, lat, lon, b"S", swe.FLG_SIDEREAL)
    return list(cusps[:12])


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def house_of(lon, asc):
    return (int(lon // 30) - int(asc // 30)) % 12 + 1


# --- Jaimini ---------------------------------------------------------------------------------

def jaimini_sign_strength(s, lons):
    """Jaimini rasi strength (B.S. Rao notes to 1.1/2.1, as recorded): more planets; then planets
    in exaltation; then dual > fixed > movable; then the lord's degree."""
    occ = [p for p in A.SEVEN + ["Rahu", "Ketu"] if A.sign_of(lons[p]) == s]
    exalted = sum(1 for p in occ if p in A.EXALT_SIGN and A.EXALT_SIGN[p] == s)
    typ = 3 if s in A.DUAL else 2 if s in A.FIXED else 1
    lord = A.SIGN_LORD[s]
    return (len(occ), exalted, typ, lons[lord] % 30)


def jaimini_planet_strength(p, lons):
    occ = sum(1 for q in A.SEVEN + ["Rahu", "Ketu"] if q != p and
              A.sign_of(lons[q]) == A.sign_of(lons[p]))
    dig = 1 if (p in A.EXALT_SIGN and A.EXALT_SIGN[p] == A.sign_of(lons[p])) or \
        (p in A.OWN_SIGNS and A.sign_of(lons[p]) in A.OWN_SIGNS[p]) else 0
    return (occ, dig, lons[p] % 30)


def shoola_dasha(lons, asc, birth, life_class):
    """Jaimini 2.3.18 (Niryana Shoola): start from the stronger of Lagna and 7th; 9 years per sign
    in zodiacal order (Rath: Shoola dasa 9 years each, 108 total). Rudra = stronger of the lords of
    the 8th from Lagna and the 8th from the 7th (Jaimini 2.1.35); death in the dasa of a trine of
    Rudra's sign — 1st, 2nd or 3rd such trine for short, medium or long life (2.1.43)."""
    l1 = A.sign_of(asc)
    l7 = (l1 + 6) % 12
    start = l1 if jaimini_sign_strength(l1, lons) >= jaimini_sign_strength(l7, lons) else l7
    r1, r2 = A.SIGN_LORD[(l1 + 7) % 12], A.SIGN_LORD[(l7 + 7) % 12]
    rudra = r1 if jaimini_planet_strength(r1, lons) >= jaimini_planet_strength(r2, lons) else r2
    rs = A.sign_of(lons[rudra])
    trines = {rs, (rs + 4) % 12, (rs + 8) % 12}
    periods, hits = [], []
    t = birth
    for k in range(12):
        s = (start + k) % 12
        end = D.add_years(t, 9)
        periods.append({"sign": SIGNS[s], "start": t, "end": end})
        if s in trines:
            hits.append(periods[-1])
        t = end
    pick = {"short": 0, "medium": 1, "long": 2}[life_class]
    # Niryana Shoola (Jaimini 2.3.18): the trines (1,5,9) of the starting sign itself; exactly
    # one falls in each 36-year third, and the life class selects the third.
    niryana = [periods[0], periods[4], periods[8]]
    return {"start_sign": SIGNS[start], "rudra": rudra, "rudra_sign": SIGNS[rs],
            "rudra_trines": [SIGNS[s] for s in sorted(trines)], "periods": periods,
            "shoola_periods": hits, "indicated": hits[pick] if pick < len(hits) else None,
            "niryana_periods": niryana, "niryana_indicated": niryana[pick]}


def jaimini_years(pairs_res, lons, asc):
    """Jaimini class with both translators' year bands. B.S. Rao: short 0-32, medium 33-66, long
    67-100, interpolated by degree (34 y / 30 deg); Abhyankar: up to 36, 36-72, 72-108."""
    c = pairs_res["class"]
    bands_rao = {"short": (0, 32), "medium": (33, 66), "long": (67, 100)}
    bands_abh = {"short": (0, 36), "medium": (36, 72), "long": (72, 108)}
    contributors = [p for p in pairs_res["pairs"] if p["class"] == c]
    degs = [d for p in contributors for d in p["degrees"]]
    avg = sum(degs) / len(degs)
    lo, hi = bands_rao[c]
    rao = lo + (hi - lo) * avg / 30
    return {"class": c, "rao_band": bands_rao[c], "abhyankar_band": bands_abh[c],
            "rao_interpolated": rao, "avg_degree": avg}


# --- Maraka ----------------------------------------------------------------------------------

def maraka_planets(lons, asc):
    """BPHS 44.3-24 (+ Laghu Parashari): returns planet -> list of reasons."""
    l1 = A.sign_of(asc)
    lord = lambda h: A.SIGN_LORD[(l1 + h - 1) % 12]  # noqa: E731
    occupants = lambda h: [p for p in A.SEVEN + ["Rahu", "Ketu"]  # noqa: E731
                           if A.sign_of(lons[p]) == (l1 + h - 1) % 12]
    m = {}

    def add(p, why):
        m.setdefault(p, [])
        if why not in m[p]:
            m[p].append(why)
    add(lord(2), "lord of 2nd (strongest maraka house) — BPHS 44.3")
    add(lord(7), "lord of 7th — BPHS 44.3")
    for h in (2, 7):
        for p in occupants(h):
            if p in NATURAL_MALEFICS:
                add(p, f"malefic in {ordinal(h)} — BPHS 44.3")
    for h in (2, 7):
        ls = A.sign_of(lons[lord(h)])
        for p in A.SEVEN + ["Rahu", "Ketu"]:
            if p in NATURAL_MALEFICS and p != lord(h) and A.sign_of(lons[p]) == ls:
                add(p, f"malefic with the {ordinal(h)} lord — BPHS 44.3")
    add(lord(8), "lord of 8th: 'end may descend in the 8th lord's dasa' — BPHS 44.6-7")
    add(lord(12), "lord of 12th (death house) — BPHS 44.6-7")
    sat_related = any(r for r in m if r != "Saturn" and A.sign_of(lons[r]) == A.sign_of(lons["Saturn"]))
    if sat_related or "Saturn" in m:
        add("Saturn", "Saturn related to a maraka 'kills first' — BPHS 44.9")
    for node in ("Rahu", "Ketu"):
        h = house_of(lons[node], asc)
        if h in (1, 7, 8, 12, 2):
            add(node, f"{node} in {ordinal(h)} — BPHS 44.22-24")
    moon_s = A.sign_of(lons["Moon"])
    for h in (2, 12):
        p = A.SIGN_LORD[(moon_s + h - 1) % 12]
        if p in NATURAL_MALEFICS:
            add(p, f"malefic lord of {ordinal(h)} from Moon — BPHS 44.15-21")
    add(lord(6), "6th lord's dasa may bring death — BPHS 44.15-21")
    return m


TARA = {"short": ("Vipat", 3), "medium": ("Pratyak", 5), "long": ("Vadha", 7)}


def tara_lord(moon_lon, n):
    nak = int(moon_lon // (360 / 27))
    return D.DASHA_ORDER[(nak + n - 1) % 9]


def risk_periods(vim, birth, marakas, moon_lon, life_class, asc, lons):
    """Every antardasha in the class window whose MD and AD lords are both marakas, applying
    BPHS 44.8 (a malefic's dasa kills in a malefic's sub-period, not a benefic's)."""
    lo, hi = CLASS_WINDOWS[life_class]
    tname, tn = TARA[life_class]
    t_lord = tara_lord(moon_lon, tn)
    l1 = A.sign_of(asc)
    dusthana_lords = {A.SIGN_LORD[(l1 + h - 1) % 12] for h in (6, 8, 12)}
    out = []
    for md in vim["mahadashas"]:
        for ad in md["antardashas"]:
            a0, a1 = D.age_at(birth, ad["start"]), D.age_at(birth, ad["end"])
            if a1 < lo or a0 > hi:
                continue
            score, why = 0, []
            if md["lord"] in marakas:
                score += 2
                why.append(f"MD {md['lord']}: " + marakas[md["lord"]][0])
            if md["lord"] == t_lord:
                score += 2
                why.append(f"MD lord rules the {tname} star (BPHS 44.15 for {life_class} life)")
            if ad["lord"] in marakas:
                score += 1
                why.append(f"AD {ad['lord']}: " + marakas[ad["lord"]][0])
            if ad["lord"] in dusthana_lords and ad["lord"] != md["lord"]:
                score += 1
                why.append("AD lord rules 6/8/12 (BPHS 44.15-21)")
            if md["lord"] in NATURAL_MALEFICS and ad["lord"] not in NATURAL_MALEFICS and \
                    ad["lord"] not in marakas:
                score -= 2
                why.append("malefic MD in a benefic's AD does not kill (BPHS 44.8)")
            if score >= 3:
                out.append({"md": md["lord"], "ad": ad["lord"], "start": ad["start"],
                            "end": ad["end"], "age": (a0, a1), "score": score, "why": why})
    return out, t_lord


def predict(risks, birth, span_years, shoola_periods):
    """How the texts combine (Santhanam's note to BPHS 44; Jaimini 2.1.43): the life class fixes
    the window, the maraka dasha and the indicated Shoola dasha should coincide, and the period
    nearest the computed span is preferred. Overlap with the Shoola adds 2 to the maraka score."""
    if not risks:
        return None
    target = D.add_years(birth, span_years)
    for r in risks:
        r["shoola_overlap"] = any(sp and r["start"] < sp["end"] and r["end"] > sp["start"]
                                  for sp in shoola_periods)
        r["final_score"] = r["score"] + (2 if r["shoola_overlap"] else 0)

    def key(r):
        mid = r["start"] + (r["end"] - r["start"]) / 2
        return (-r["final_score"], abs((mid - target).days))
    best = sorted(risks, key=key)[0]
    contains = best["start"] <= target <= best["end"]
    return dict(best, target=target, coincides=contains)


# --- driver ----------------------------------------------------------------------------------

def run(args):
    lat, lon, tz = I.resolve_place(args)
    fmt = "%Y-%m-%d %H:%M:%S" if args.time.count(":") == 2 else "%Y-%m-%d %H:%M"
    local = datetime.strptime(f"{args.date} {args.time}", fmt)
    off, tzlabel = I.utc_offset(tz, local, lon)
    jd, utc = I.julian_day(local, off)
    lons, retro, ayan = I.compute_longitudes(jd, lat, lon, args.ayanamsa, args.node)
    asc = lons["Asc"]
    seven = {p: lons[p] for p in A.SEVEN}
    sb = SB.compute(jd, lat, lon, seven, asc, ayan, local.date(), off.total_seconds() / 3600)
    strength = {p: v["total_virupa"] for p, v in sb["planets"].items()}
    ctx = A.Ctx(seven, retro, asc, sripati_starts(jd, lat, lon), strength)

    l_lord = A.SIGN_LORD[A.sign_of(asc)]
    n_lord = A.SIGN_LORD[A.navamsa_sign(asc)]
    use_nav = strength.get(n_lord, 0) > strength.get(l_lord, 0)
    results = {
        "BPHS": {"Pindayu": A.pindayu(ctx, "BPHS", use_nav),
                 "Amsayu": A.amsayu(ctx, "BPHS"),
                 "Nisargayu": A.nisargayu(ctx, "BPHS", use_nav)},
        "Brihat Jataka": {"Pindayu (Maya/Yavana)": A.pindayu(ctx, "BJ", True),
                          "Amsayu (Satyacharya)": A.amsayu(ctx, "BJ"),
                          "Jivasharma": A.jivasharma(ctx, "BJ")},
        "Jataka Parijata": {"Pindayu": A.pindayu(ctx, "JP", use_nav),
                            "Amsayu": A.amsayu(ctx, "JP"),
                            "Nisargayu": A.nisargayu(ctx, "JP", use_nav)},
    }
    lagna_bb = sb["lagna_bhava_bala"]["total_virupa"]
    comp = {"Lagna": lagna_bb, "Sun": strength["Sun"], "Moon": strength["Moon"]}
    chosen = A.choose_method(comp)
    top = max(comp.values())
    close = [k for k, v in comp.items() if v >= 0.9 * top]
    bp = results["BPHS"]
    avg3 = sum(bp[m]["savana_years"] for m in ("Pindayu", "Amsayu", "Nisargayu")) / 3

    hl, _ = hora_lagna(jd, lat, lon)   # _ = sunrise JD
    pairs = A.three_pairs(ctx, hl)
    jy = jaimini_years(pairs, seven, asc)
    life_class = pairs["class_after_saturn_jupiter"]

    full = dict(seven, Rahu=lons["Rahu"], Ketu=lons["Ketu"])
    vim = D.vimshottari(lons["Moon"], local, levels=2)
    marakas = maraka_planets(full, asc)
    risks, t_lord = risk_periods(vim, local, marakas, lons["Moon"], life_class, asc, full)
    parashari_span = bp[chosen[0]]["savana_years"] * A.SAVANA_TO_SAURA_BPHS if chosen else avg3
    shoola = shoola_dasha(full, asc, local, life_class)
    # The class (three pairs) governs the window; Rao's interpolated Jaimini span lies inside it.
    pred = predict(risks, local, jy["rao_interpolated"],
                   [shoola["indicated"], shoola["niryana_indicated"]])
    hl_near_sunrise = min(abs(jd - _), abs(_ + 1 - jd)) * 24 < 0.25   # previous or next sunrise
    lo, hi = CLASS_WINDOWS[life_class]
    parashari_class = ("short" if parashari_span < 32 else "medium" if parashari_span < 64
                       else "long")

    return {"meta": {"birth": local.isoformat(sep=" "), "tz": tzlabel,
                     "place": f"{lat}, {lon}", "ayanamsa": args.ayanamsa},
            "shadbala_rupas": {p: round(v / 60, 2) for p, v in strength.items()},
            "lagna_bhava_bala_rupas": round(lagna_bb / 60, 2),
            "strength_comparison": {k: round(v / 60, 2) for k, v in comp.items()},
            "bphs_choice": chosen, "close_call": close if len(close) > 1 else None,
            "lagna_share_by": "navamsa" if use_nav else "rasi",
            "results": results, "phaladeepika_average_of_three": avg3,
            "three_pairs": pairs, "hora_lagna": hl, "jaimini": jy, "life_class": life_class,
            "marakas": marakas, "tara_lord": t_lord, "risk_periods": risks,
            "prediction": pred, "shoola": shoola, "shadbala_gaps": SB.GAPS,
            "parashari_span": parashari_span, "parashari_class": parashari_class,
            "hl_near_sunrise": hl_near_sunrise}


def fmt_y(y):
    return f"{y:6.2f} y ({A.ymd(y)})"


def report(r):
    L = ["# Classical longevity reading (own chart)", "",
         f"Birth {r['meta']['birth']} ({r['meta']['tz']}), {r['meta']['place']}", "",
         "## 1. Which method applies (BPHS 43.30-32)",
         f"Strength in rupas — Lagna (Bhava Bala) {r['strength_comparison']['Lagna']}, Sun "
         f"{r['strength_comparison']['Sun']}, Moon {r['strength_comparison']['Moon']}  ->  "
         f"**{', '.join(r['bphs_choice'])}**"]
    if r["close_call"]:
        L.append(f"Close call between {', '.join(r['close_call'])} (within 10%): read the "
                 "corresponding methods together.")
    L += ["", "## 2. Lifespan by each book (savana years; x0.9856 = solar years)", "",
          "| Book | Method | Years |", "|---|---|---|"]
    for book, ms in r["results"].items():
        for m, v in ms.items():
            L.append(f"| {book} | {m} | {fmt_y(v['savana_years'])} |")
    L.append(f"| Phaladeepika 22.29 | average of the three (BPHS figures) | "
             f"{fmt_y(r['phaladeepika_average_of_three'])} |")
    p = r["three_pairs"]
    L += ["", "## 3. Three-pair method (BPHS 43.33-49 / Jaimini 2.1)"]
    for pr in p["pairs"]:
        L.append(f"- {pr['pair']}: {', '.join(SIGNS[s] for s in pr['signs'])} "
                 f"({'/'.join(pr['types'])}) -> {pr['class']}")
    L.append(f"- Result: **{p['class']} life** ({p['rule']}); after Saturn/Jupiter rules: "
             f"**{r['life_class']}**")
    L += [f"- BPHS rectified span: Sanskrit (Khemaraj 1923, v.34-58: khanda {p['sanskrit_khanda']} "
          f"per agreeing pair, full at 0 deg, nil at 30 deg) = {p['net_sanskrit_khemaraj']:.1f} y; "
          f"Santhanam's English table {p['basic_years']} y with his printed arithmetic "
          f"{p['net_santhanam']:.1f} y (contradicted by the Sanskrit v.37)."]
    j = r["jaimini"]
    L.append(f"- Jaimini bands: B.S. Rao {j['rao_band']} (interpolated {j['rao_interpolated']:.1f} y),"
             f" Abhyankar {j['abhyankar_band']}")
    for n in p["notes"]:
        L.append(f"  - {n}")
    s = r["shoola"]
    L += ["", "## 4. Jaimini Shoola dasha (2.1.35-48, 2.3.18)",
          f"Starts from {s['start_sign']}; Rudra = {s['rudra']} in {s['rudra_sign']}; trines "
          f"{', '.join(s['rudra_trines'])}."]
    for k, h in enumerate(s["shoola_periods"], 1):
        L.append(f"- Shoola {k}: {h['sign']} dasha {D.fmt_date(h['start'])} -> {D.fmt_date(h['end'])}")
    if s["indicated"]:
        L.append(f"- Rudra Shoola for {r['life_class']} life (2.1.43): {s['indicated']['sign']} "
                 f"dasha {D.fmt_date(s['indicated']['start'])} -> {D.fmt_date(s['indicated']['end'])}")
    ni = s["niryana_indicated"]
    L.append(f"- Niryana Shoola for {r['life_class']} life (2.3.18): {ni['sign']} dasha "
             f"{D.fmt_date(ni['start'])} -> {D.fmt_date(ni['end'])}")
    if r.get("hl_near_sunrise"):
        L.append("- CAUTION: birth within 15 minutes of sunrise — the Hora Lagna (and so the "
                 "third pair) depends on the exact sunrise convention.")
    L += ["", "## 5. Maraka planets (BPHS 44)"]
    for pl, why in r["marakas"].items():
        L.append(f"- {pl}: {'; '.join(why)}")
    L += ["", "## 6. Danger periods in the life-class window (Vimshottari)"]
    for x in sorted(r["risk_periods"], key=lambda x: x["start"]):
        x.setdefault("final_score", x["score"]); x.setdefault("shoola_overlap", False)
        L.append(f"- {x['md']}-{x['ad']} {D.fmt_date(x['start'])} -> {D.fmt_date(x['end'])} "
                 f"(age {x['age'][0]:.1f}-{x['age'][1]:.1f}), score {x['final_score']}"
                 f"{' + Shoola' if x['shoola_overlap'] else ''}")
    pr = r["prediction"]
    L += ["", "## 7. The single period a traditional astrologer would name",
          f"Life class from the three pairs: **{r['life_class']}**. The strength-chosen Parashari "
          f"span is {r['parashari_span']:.1f} solar years ({r['parashari_class']} life)" +
          (" — the methods AGREE on the class." if r['parashari_class'] == r['life_class'] else
           " — the methods DISAGREE on the class; the three-pair class is used, as both BPHS and "
           "Jaimini give the pairs for classifying life."), ""]
    if pr:
        L.append(f"**{pr['md']} mahadasha / {pr['ad']} antardasha, {D.fmt_date(pr['start'])} to "
                 f"{D.fmt_date(pr['end'])}** (age {pr['age'][0]:.1f}-{pr['age'][1]:.1f}).")
        L.append(f"Jaimini span (Rao's interpolation) ends {D.fmt_date(pr['target'])}; this maraka "
                 f"period {'contains it' if pr['coincides'] else 'is the strongest near it'}"
                 f"{' and falls inside the indicated Shoola dasha' if pr['shoola_overlap'] else ''}. "
                 "Santhanam (BPHS 44 note): where span and maraka dasha coincide, death is "
                 "indicated; otherwise 'difficulties equal to death'.")
        for w in pr["why"]:
            L.append(f"  - {w}")
    else:
        L.append("No period meets the books' maraka conditions in the life-class window.")
    L += ["", "## What the texts themselves say about such predictions",
          "- BPHS 43.1-3: 'knowing longevity is difficult even for the gods'; the books disagree "
          "by decades, as the table above shows.",
          "- Saravali 39.25 and Phaladeepika 22.32: the spans hold only for people of wholesome "
          "conduct and diet; BPHS 44.10-14 prescribes protection by prayer, offerings and "
          "medicine; Bhattotpala (BJ VII): conduct and medicine can alter the span.",
          "- Garuda Purana (Pretakhanda 24): a man is meant to live a hundred years; deeds "
          "shorten or lengthen it. Katha Upanishad 1.1.21-29: Yama will not reveal death's "
          "secret as a forecast; he teaches the deathless Self instead.",
          "- This is classical astrology, not a medical or scientific forecast. If health is a "
          "worry, see a doctor."]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--confirm-own-chart", action="store_true",
                    help="required: confirms these are the requester's own birth details")
    ap.add_argument("--date", required=True)
    ap.add_argument("--time", required=True)
    ap.add_argument("--place")
    ap.add_argument("--lat", type=float)
    ap.add_argument("--lon", type=float)
    ap.add_argument("--tz")
    ap.add_argument("--ayanamsa", default="lahiri", choices=sorted(I.AYANAMSAS))
    ap.add_argument("--node", default="mean", choices=["mean", "true"])
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if not args.confirm_own_chart:
        raise SystemExit("Refusing: the longevity reading is only computed for the requester's own "
                         "chart. Re-run with --confirm-own-chart if these are your own details.")
    r = run(args)
    if args.json:
        print(json.dumps(r, indent=2, default=str))
    else:
        print(report(r))


if __name__ == "__main__":
    main()
