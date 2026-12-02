#!/usr/bin/env python3
"""Ishta Devata calculator (Jaimini / Parashara methods).

Computes a sidereal (Vedic) birth chart with the Swiss Ephemeris and reads:
  * Atmakaraka (7- and 8-karaka schemes) and Karakamsha
  * Ishta Devata   - 12th from Karakamsha in the Navamsa (D9)       [Jaimini, BPHS 33]
  * Palana Devata  - 6th from Amatyakaraka in the D9                [SJC teaching]
  * Dharma Devata  - 9th from Karakamsha in the D9                  [SJC teaching]
  * Alternate readings so disagreements are visible: planets IN Karakamsha,
    12th from Karakamsha counted in the Rashi chart, the popular 5th/9th-house
    method, Moon-nakshatra deity, D20 (Vimshamsha) deities, birth weekday.

Examples
  python3 ishta_devata.py --date 1990-08-15 --time 14:35 --place Delhi
  python3 ishta_devata.py --date 1990-08-15 --time 14:35 --lat 28.61 --lon 77.21 --tz Asia/Kolkata
  python3 ishta_devata.py --date 1990-08-15 --time-unknown --place Delhi
  python3 ishta_devata.py --manual "Sun=Leo 28.4, Moon=Ari 3 10, Mars=Gem 12, Mercury=Leo 5, \
        Jupiter=Gem 20, Venus=Can 1, Saturn=Cap 25, Rahu=Cap 2, Asc=Lib 12"
Add --json for machine-readable output.

Requires: pip install pyswisseph   (if a plain install fails to build, use
          pip install --use-pep517 pyswisseph)
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from devata_data import (  # noqa: E402
    AK_LESSON, AVATAR_PRACTICE_KEY, D20_EVEN, D20_ODD, DEBILITATION, DEITY_PRACTICE, DUAL,
    ENEMIES, EXALTATION, FIXED, FRIENDS, KSHUDRA_NOTE, MOVABLE, NAKSHATRAS, NATURAL_BENEFICS,
    OWN_SIGNS, PLACES, PLANET_DEITY, PLANET_PRACTICE_KEY, PLANETS, SIGN_LORDS, SIGNS, SIGNS_HI,
    WEEKDAY_LORD,
)

try:
    import swisseph as swe
except ImportError:  # manual mode still works without the ephemeris
    swe = None

KARAKA_NAMES_7 = ["AK", "AmK", "BK", "MK", "PK", "GK", "DK"]
KARAKA_NAMES_8 = ["AK", "AmK", "BK", "MK", "PiK", "PK", "GK", "DK"]
KARAKA_LONG = {
    "AK": "Atmakaraka (soul)", "AmK": "Amatyakaraka (minister/career)",
    "BK": "Bhratrikaraka (siblings/guru)", "MK": "Matrikaraka (mother)",
    "PiK": "Pitrikaraka (father)", "PK": "Putrakaraka (children)",
    "GK": "Gnatikaraka (rivals/disease)", "DK": "Darakaraka (spouse)",
}
NAV = 30.0 / 9.0  # 3 deg 20 min

# ---------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------

def fmt_deg(d):
    d = d % 30
    deg = int(d)
    minutes = int(round((d - deg) * 60))
    if minutes == 60:
        deg, minutes = deg + 1, 0
    return f"{deg:02d}°{minutes:02d}'"


def sign_name(s):
    return f"{SIGNS[s]} ({SIGNS_HI[s]})"


def nth_from(sign, n):
    """Sign that is the n-th counted from `sign` (sign itself = 1st)."""
    return (sign + n - 1) % 12


def navamsa_sign(lon):
    return int(lon // NAV) % 12


def vimshamsha(lon):
    sign, deg = int(lon // 30) % 12, lon % 30
    part = min(int(deg // 1.5), 19)
    start = 0 if sign in MOVABLE else (8 if sign in FIXED else 4)
    deity = (D20_ODD if sign % 2 == 0 else D20_EVEN)[part]  # Aries (index 0) is an odd sign
    return (start + part) % 12, deity


def nakshatra(lon):
    span = 360.0 / 27
    idx = int(lon // span) % 27
    pada = int((lon % span) // (span / 4)) + 1
    return idx, pada


def rashi_aspects(src, dst):
    """Jaimini rashi drishti: movable->fixed (not adjacent), fixed->movable (not adjacent), dual->dual."""
    if src in MOVABLE:
        return dst in FIXED and dst != (src + 1) % 12
    if src in FIXED:
        return dst in MOVABLE and dst != (src - 1) % 12
    return dst in DUAL and dst != src


def dignity(planet, sign):
    if EXALTATION.get(planet) == sign:
        return "exalted", 4
    if DEBILITATION.get(planet) == sign:
        return "debilitated", -1
    if sign in OWN_SIGNS.get(planet, []):
        return "own sign", 3
    lord = SIGN_LORDS[sign][0]
    if lord in FRIENDS.get(planet, []):
        return "friendly sign", 2
    if lord in ENEMIES.get(planet, []):
        return "enemy sign", 0
    return "neutral sign", 1


def karaka_degree(planet, lon):
    d = lon % 30
    return 30 - d if planet == "Rahu" else d


# ---------------------------------------------------------------------------
# time & ephemeris
# ---------------------------------------------------------------------------

def fmt_offset(off):
    secs = int(off.total_seconds())
    sign, secs = ("+" if secs >= 0 else "-"), abs(secs)
    h, m, sec = secs // 3600, secs % 3600 // 60, secs % 60
    return f"{sign}{h:02d}:{m:02d}" + (f":{sec:02d}" if sec else "")


def parse_offset(tz):
    m = re.fullmatch(r"(?:UTC|GMT)?\s*([+-])?(\d{1,2})(?::?(\d{2}))?", tz.strip(), re.I)
    if not m:
        return None
    sign = -1 if m.group(1) == "-" else 1
    return timedelta(hours=sign * int(m.group(2)), minutes=sign * int(m.group(3) or 0))


def utc_offset(tz, local_dt, lon=None):
    if tz.strip().upper() == "LMT":
        if lon is None:
            raise SystemExit("--tz LMT needs --lon (or --place).")
        off = timedelta(seconds=round(lon / 15.0 * 3600))
        return off, f"Local Mean Time (UTC{fmt_offset(off)})"
    off = parse_offset(tz)
    if off is not None:
        return off, f"UTC{fmt_offset(off)}"
    from zoneinfo import ZoneInfo
    z = ZoneInfo(tz)
    off = z.utcoffset(local_dt.replace(tzinfo=None))
    return off, f"{tz} (UTC{fmt_offset(off)})"


def julian_day(local_dt, offset):
    utc = local_dt - offset
    h = utc.hour + utc.minute / 60 + utc.second / 3600
    return swe.julday(utc.year, utc.month, utc.day, h, swe.GREG_CAL), utc


AYANAMSAS = {"lahiri": "SIDM_LAHIRI", "raman": "SIDM_RAMAN", "kp": "SIDM_KRISHNAMURTI",
             "true-chitra": "SIDM_TRUE_CITRA"}


def ephe_flags():
    if os.environ.get("SE_EPHE_PATH"):
        swe.set_ephe_path(os.environ["SE_EPHE_PATH"])
        return swe.FLG_SWIEPH
    return swe.FLG_MOSEPH  # built-in Moshier ephemeris, no data files needed


def compute_longitudes(jd, lat, lon, ayanamsa, node, with_asc=True):
    swe.set_sid_mode(getattr(swe, AYANAMSAS[ayanamsa]), 0, 0)
    flags = ephe_flags() | swe.FLG_SIDEREAL | swe.FLG_SPEED
    ids = {"Sun": swe.SUN, "Moon": swe.MOON, "Mars": swe.MARS, "Mercury": swe.MERCURY,
           "Jupiter": swe.JUPITER, "Venus": swe.VENUS, "Saturn": swe.SATURN}
    out, retro = {}, {}
    for p, pid in ids.items():
        xx, _ = swe.calc_ut(jd, pid, flags)
        out[p], retro[p] = xx[0] % 360, xx[3] < 0
    xx, _ = swe.calc_ut(jd, swe.TRUE_NODE if node == "true" else swe.MEAN_NODE, flags)
    out["Rahu"], out["Ketu"] = xx[0] % 360, (xx[0] + 180) % 360
    retro["Rahu"] = retro["Ketu"] = True
    if with_asc and lat is not None:
        _, ascmc = swe.houses_ex(jd, lat, lon, b"W", swe.FLG_SIDEREAL)
        out["Asc"] = ascmc[0] % 360
    return out, retro, swe.get_ayanamsa_ut(jd)


def vedic_weekday(local_dt, offset, lat, lon):
    """Weekday counted sunrise-to-sunrise, as in the panchanga."""
    civil = local_dt.weekday()  # Mon=0
    try:
        midnight = local_dt.replace(hour=0, minute=0, second=0, microsecond=0)
        jd0, _ = julian_day(midnight, offset)
        res, tret = swe.rise_trans(jd0, swe.SUN, swe.CALC_RISE, (lon, lat, 0.0), 0.0, 0.0,
                                   ephe_flags())
        jd_birth, _ = julian_day(local_dt, offset)
        if res == 0 and jd_birth < tret[0]:
            return (civil - 1) % 7, True
    except Exception:
        pass
    return civil, False


# ---------------------------------------------------------------------------
# chart analysis
# ---------------------------------------------------------------------------

def build_chart(lons, retro=None):
    retro = retro or {}
    chart = {}
    for body, L in lons.items():
        nk, pada = nakshatra(L)
        d20s, d20d = vimshamsha(L)
        chart[body] = {
            "lon": L, "sign": int(L // 30) % 12, "deg": L % 30, "d9": navamsa_sign(L),
            "d20": d20s, "d20_deity": d20d, "nakshatra": NAKSHATRAS[nk][0],
            "nakshatra_deity": NAKSHATRAS[nk][1], "pada": pada,
            "retro": retro.get(body, False),
        }
    return chart


def chara_karakas(chart, scheme):
    cands = PLANETS[:7] + (["Rahu"] if scheme == 8 else [])
    ranked = sorted(cands, key=lambda p: karaka_degree(p, chart[p]["lon"]), reverse=True)
    names = KARAKA_NAMES_8 if scheme == 8 else KARAKA_NAMES_7
    return {names[i]: p for i, p in enumerate(ranked)}, ranked


def placements(chart, varga):
    key = {"D1": "sign", "D9": "d9"}[varga]
    return {p: chart[p][key] for p in PLANETS}


def strength(planet, chart):
    """Simple, transparent strength score: dignity in D1 counts double, plus D9 dignity."""
    d1 = dignity(planet, chart[planet]["sign"])[1]
    d9 = dignity(planet, chart[planet]["d9"])[1]
    return 2 * d1 + d9, karaka_degree(planet, chart[planet]["lon"])


def stronger_co_lord(lords, sign, place, chart=None):
    """Jaimini-style choice between co-lords of Scorpio (Mars/Ketu) or Aquarius (Saturn/Rahu)."""
    if len(lords) == 1:
        return lords[0], "sole lord"
    inside = [l for l in lords if place[l] == sign]
    if len(inside) == 1:
        other = [l for l in lords if l not in inside][0]
        return other, f"{inside[0]} occupies the sign itself, so the other co-lord ({other}) rules"
    counts = {l: sum(1 for p, s in place.items() if s == place[l] and p != l) for l in lords}
    if counts[lords[0]] != counts[lords[1]]:
        best = max(lords, key=lambda l: counts[l])
        return best, f"{best} is conjoined with more planets"
    dig = {l: dignity(l, place[l])[1] for l in lords}
    if dig[lords[0]] != dig[lords[1]]:
        best = max(lords, key=lambda l: dig[l])
        return best, f"{best} has the better dignity ({dignity(best, place[best])[0]})"
    if chart is not None:
        best = max(lords, key=lambda l: karaka_degree(l, chart[l]["lon"]))
        return best, f"{best} has more degrees in its sign"
    return lords[0], f"{lords[0]} taken as primary lord (co-lords equal)"


def read_house(chart, target, varga, purpose):
    place = placements(chart, varga)
    occ = [p for p in PLANETS if place[p] == target]
    aspecting = [p for p in PLANETS if p not in occ and rashi_aspects(place[p], target)]
    lords = SIGN_LORDS[target]
    notes = []
    basis = None
    if occ:
        non_ketu = [p for p in occ if p != "Ketu"]
        cands = non_ketu or ["Ketu"]
        ranked = sorted(cands, key=lambda p: strength(p, chart), reverse=True)
        primary = ranked[0]
        basis = "occupant" if len(cands) == 1 else "strongest occupant"
        if "Ketu" in occ and non_ketu:
            named = [p for p in non_ketu if p in ("Sun", "Moon", "Venus", "Mars")]
            if named:
                notes.append(f"Ketu sits with {', '.join(named)}: BPHS 33.63-74 (Santhanam) names exactly these "
                             f"combinations (Ketu+Sun Shiva, +Moon Gauri, +Venus Lakshmi, +Mars Skanda), "
                             f"so the companion's deity rules, with a strong renunciation colour.")
            else:
                notes.append(f"Ketu sits with {', '.join(non_ketu)}; the companion planet's deity is "
                             f"taken, and Ketu adds a renunciation (moksha) colour.")
        if len(cands) > 1:
            notes.append("Several planets here; ranked by dignity (D1 x2 + D9): " +
                         ", ".join(f"{p} [{strength(p, chart)[0]}]" for p in ranked) +
                         ". Weigh all of them — each is a valid devotional pull.")
    else:
        primary, why = stronger_co_lord(lords, target, place, chart)
        basis = "lord of empty house"
        notes.append(f"No planet in this sign, so its lord decides ({why}).")
        if aspecting:
            notes.append("Some SJC teachers first weigh planets aspecting the empty sign by rashi "
                         f"drishti: {', '.join(aspecting)}.")
    info = PLANET_DEITY[primary]
    deity = info["jaimini"]
    practice = PLANET_PRACTICE_KEY[primary]
    kshudra = False
    if basis != "lord of empty house" and primary == "Saturn":
        if target in (0, 4, 7):
            kshudra = True
        elif target in (9, 10):
            notes.append("Saturn is in its own sign (Capricorn/Aquarius). Some read Saturn's signs as "
                         "'malefic signs' (giving kshudra devata, BPHS 33.63-74); most take Saturn's own "
                         "sign as strength and read Vishnu.")
    if basis != "lord of empty house" and primary == "Venus" and target in (0, 4, 7, 9, 10):
        notes.append("Venus is in a malefic-owned sign. Jaimini 1.2.81 'Shukre cha' and BPHS 33.63-74 ('Venus and Saturn ... in a malefic's sign') "
                     "extend the kshudra-devata rule to Venus here; most practitioners still read Lakshmi.")
    if primary == "Rahu":
        notes.append("BPHS reads Rahu here as Durga 'or a kshudra devata'; fierce forms of the Mother "
                     "(Durga, Chandi, Kali) are the usual recommendation.")
    fallback = None
    if kshudra:
        deity = "Kshudra devata (Saturn in a malefic sign)"
        practice = "Kshudra"
        others = [p for p in occ if p not in ("Saturn",)]
        alt_planet = (sorted([p for p in others if p != "Ketu"] or others,
                             key=lambda p: strength(p, chart), reverse=True) or [None])[0]
        if alt_planet is None:
            alt_planet, _ = stronger_co_lord(lords, target, place, chart)
        fallback = {"planet": alt_planet, "deity": PLANET_DEITY[alt_planet]["jaimini"]}
        notes.append(KSHUDRA_NOTE)
        notes.append(f"Practical pointer: the next indicator is {alt_planet} -> {fallback['deity']}.")
    if purpose == "ishta":
        if any(p in NATURAL_BENEFICS and EXALTATION[p] == target for p in occ):
            notes.append("An exalted benefic in the 12th from Karakamsha: Jaimini's 'ucche shubhe "
                         "kaivalyam' — a classical indication of liberation (moksha).")
        if "Ketu" in occ:
            notes.append("Ketu in the 12th from Karakamsha is itself a classical moksha indicator "
                         "(BPHS 33), especially with benefic association.")
    return {
        "purpose": purpose, "varga": varga, "sign": target, "sign_name": sign_name(target),
        "occupants": occ, "aspecting": aspecting, "lords": lords,
        "planet": primary, "basis": basis, "deity": deity, "practice_key": practice,
        "avatar": info["avatar"], "mahavidya": info["mahavidya"], "popular": info["popular"],
        "rule": info["jaimini_note"], "fallback": fallback, "notes": notes,
    }


def devata_readings(chart, scheme):
    karakas, ranked = chara_karakas(chart, scheme)
    ak, amk = karakas["AK"], karakas["AmK"]
    kk = chart[ak]["d9"]
    res = {
        "scheme": scheme, "karakas": karakas, "atmakaraka": ak, "amatyakaraka": amk,
        "karakamsha": kk, "karakamsha_name": sign_name(kk),
        "ishta": read_house(chart, nth_from(kk, 12), "D9", "ishta"),
        "palana": read_house(chart, nth_from(chart[amk]["d9"], 6), "D9", "palana"),
        "dharma": read_house(chart, nth_from(kk, 9), "D9", "dharma"),
        "ishta_rashi_view": read_house(chart, nth_from(kk, 12), "D1", "ishta"),
    }
    in_kk = [p for p in PLANETS if chart[p]["d9"] == kk and p != ak]
    res["in_karakamsha"] = [{"planet": p, "deity": PLANET_DEITY[p]["jaimini"]} for p in in_kk]
    # close-call checks
    warn = []
    d = [karaka_degree(p, chart[p]["lon"]) for p in ranked]
    if d[0] - d[1] < 0.5:
        warn.append(f"Atmakaraka is a close call: {ranked[0]} leads {ranked[1]} by only "
                    f"{(d[0]-d[1])*60:.0f}'. A different ayanamsa or birth-time error could swap them.")
    for label, p in (("Atmakaraka", ak), ("Amatyakaraka", amk)):
        rem = chart[p]["lon"] % NAV
        edge = min(rem, NAV - rem)
        if edge < 10 / 60:
            warn.append(f"{label} {p} is within {edge*60:.0f}' of a navamsa boundary; its D9 sign "
                        f"(and so this reading) may change with the ayanamsa used.")
    if ak == "Moon" or amk == "Moon":
        warn.append("The Moon is a chara karaka here; it moves ~0.5° per hour, so birth-time accuracy matters.")
    res["warnings"] = warn
    return res


def popular_readings(chart):
    out = {}
    moon = chart["Moon"]
    out["moon_nakshatra"] = {"nakshatra": moon["nakshatra"], "pada": moon["pada"],
                             "deity": moon["nakshatra_deity"]}
    if "Asc" in chart:
        asc = chart["Asc"]["sign"]
        place = placements(chart, "D1")
        for n in (5, 9):
            s = nth_from(asc, n)
            occ = [p for p in PLANETS if place[p] == s]
            lord, _ = stronger_co_lord(SIGN_LORDS[s], s, place, chart)
            out[f"house{n}_from_lagna"] = {
                "sign": sign_name(s), "occupants": occ, "lord": lord,
                "deity_by_lord": PLANET_DEITY[lord]["jaimini"],
                "deity_by_occupants": [PLANET_DEITY[p]["jaimini"] for p in occ],
            }
        out["d20_lagna_deity"] = chart["Asc"]["d20_deity"]
    s = nth_from(moon["sign"], 5)
    place = placements(chart, "D1")
    lord, _ = stronger_co_lord(SIGN_LORDS[s], s, place, chart)
    out["house5_from_moon"] = {"sign": sign_name(s), "lord": lord,
                               "occupants": [p for p in PLANETS if place[p] == s],
                               "deity_by_lord": PLANET_DEITY[lord]["jaimini"]}
    return out


# ---------------------------------------------------------------------------
# input parsing
# ---------------------------------------------------------------------------
P_ALIASES = {
    "su": "Sun", "sun": "Sun", "surya": "Sun", "ravi": "Sun",
    "mo": "Moon", "moon": "Moon", "chandra": "Moon", "chandrama": "Moon",
    "ma": "Mars", "mars": "Mars", "mangal": "Mars", "kuja": "Mars",
    "me": "Mercury", "mercury": "Mercury", "budh": "Mercury", "budha": "Mercury",
    "ju": "Jupiter", "jupiter": "Jupiter", "guru": "Jupiter", "brihaspati": "Jupiter",
    "ve": "Venus", "venus": "Venus", "shukra": "Venus", "sukra": "Venus",
    "sa": "Saturn", "saturn": "Saturn", "shani": "Saturn", "sani": "Saturn",
    "ra": "Rahu", "rahu": "Rahu", "ke": "Ketu", "ketu": "Ketu",
    "asc": "Asc", "as": "Asc", "la": "Asc", "lagna": "Asc", "ascendant": "Asc",
}
S_ALIASES = {}
for i, (en, hi) in enumerate(zip(SIGNS, SIGNS_HI)):
    S_ALIASES[en.lower()] = S_ALIASES[en.lower()[:3]] = S_ALIASES[hi.lower()] = i
S_ALIASES.update({"vrishchika": 7, "vrischik": 7, "vrishabh": 1, "mithun": 2, "kark": 3, "simh": 4,
                  "kanya": 5, "tula": 6, "dhanu": 8, "dhanus": 8, "makar": 9, "kumbh": 10, "meen": 11,
                  "mesh": 0})


def parse_manual(text):
    lons = {}
    for chunk in re.split(r"[,;\n]+", text):
        chunk = chunk.strip()
        if not chunk:
            continue
        m = re.match(r"([A-Za-z]+)\s*[:=]?\s*([A-Za-z]+)\s*(\d+(?:\.\d+)?)\s*(?:°|d|deg)?\s*"
                     r"(?:(\d+(?:\.\d+)?)\s*(?:'|m|min)?)?\s*(?:(\d+(?:\.\d+)?)\s*(?:\"|s|sec)?)?\s*(?:R|\(R\))?$",
                     chunk)
        if not m:
            raise SystemExit(f"Could not parse '{chunk}'. Use e.g. 'Sun=Leo 28 24' or 'Moon: Ari 3.5'.")
        body = P_ALIASES.get(m.group(1).lower())
        sign = S_ALIASES.get(m.group(2).lower())
        if body is None or sign is None:
            raise SystemExit(f"Unknown planet or sign in '{chunk}'.")
        deg = float(m.group(3)) + float(m.group(4) or 0) / 60 + float(m.group(5) or 0) / 3600
        if deg >= 30:
            raise SystemExit(f"Degree must be within the sign (0-30): '{chunk}'.")
        lons[body] = sign * 30 + deg
    if "Rahu" in lons and "Ketu" not in lons:
        lons["Ketu"] = (lons["Rahu"] + 180) % 360
    if "Ketu" in lons and "Rahu" not in lons:
        lons["Rahu"] = (lons["Ketu"] + 180) % 360
    missing = [p for p in PLANETS if p not in lons]
    if missing:
        raise SystemExit(f"Manual chart is missing: {', '.join(missing)}")
    return lons


def resolve_place(args):
    if args.place and args.lat is None:
        key = args.place.strip().lower()
        if key not in PLACES:
            raise SystemExit(f"'{args.place}' is not in the built-in list. Pass --lat, --lon and --tz "
                             f"(IANA name like Asia/Kolkata, or an offset like +05:30).")
        lat, lon, tz = PLACES[key]
        return lat, lon, args.tz or tz
    if args.lat is None or args.lon is None or not args.tz:
        raise SystemExit("Give --place (built-in city) or all of --lat, --lon, --tz.")
    return args.lat, args.lon, args.tz


# ---------------------------------------------------------------------------
# reporting
# ---------------------------------------------------------------------------

def practice_for(reading):
    out = [reading["practice_key"]]
    return {k: DEITY_PRACTICE[k] for k in out if k in DEITY_PRACTICE}


def text_house(title, r):
    lines = [f"### {title}",
             f"- Sign examined: {r['sign_name']} in {r['varga']}",
             f"- Planets in it: {', '.join(r['occupants']) or 'none'}; lord(s): {'/'.join(r['lords'])}",
             f"- Deciding planet: **{r['planet']}** ({r['basis']})",
             f"- Deity (Jaimini/Parashara): **{r['deity']}**",
             f"- Same planet in other traditions: Vishnu-avatar **{r['avatar']}**, Mahavidya "
             f"**{r['mahavidya']}**, popular forms: {', '.join(r['popular'])}",
             f"- Rule: {r['rule']}"]
    if r["fallback"]:
        lines.append(f"- Next indicator: {r['fallback']['planet']} -> {r['fallback']['deity']}")
    lines += [f"  - note: {n}" for n in r["notes"]]
    return "\n".join(lines)


def text_report(meta, chart, readings, primary_scheme, popular):
    L = ["# Ishta Devata reading", ""]
    for k, v in meta.items():
        L.append(f"- {k}: {v}")
    L += ["", "## Planetary positions (sidereal)", "",
          "| Body | Sign (D1) | Degree | Nakshatra-pada | D9 sign | D20 sign | D1 dignity |",
          "|---|---|---|---|---|---|---|"]
    for b in ["Asc"] + PLANETS:
        if b not in chart:
            continue
        c = chart[b]
        dig = dignity(b, c["sign"])[0] if b != "Asc" else "-"
        r = " (R)" if c["retro"] and b not in ("Rahu", "Ketu") else ""
        L.append(f"| {b}{r} | {SIGNS[c['sign']]} | {fmt_deg(c['deg'])} | {c['nakshatra']}-{c['pada']} | "
                 f"{SIGNS[c['d9']]} | {SIGNS[c['d20']]} | {dig} |")
    order = [primary_scheme] + [s for s in (7, 8) if s != primary_scheme]
    same_keys = all(readings[7][k] == readings[8][k] for k in ("atmakaraka", "amatyakaraka"))
    for scheme in order:
        r = readings[scheme]
        tag = "PRIMARY" if scheme == primary_scheme else "ALTERNATE"
        label = ("7 chara karakas, Sun-Saturn" if scheme == 7
                 else "8 chara karakas incl. Rahu (BPHS 32 / SJC)")
        if tag == "ALTERNATE" and same_keys:
            L += ["", f"## {tag}: {label}", "",
                  "Chara karakas: " + ", ".join(f"{k}={p}" for k, p in r["karakas"].items()),
                  "Atmakaraka and Amatyakaraka are the same as above, so the Ishta, Palana and "
                  "Dharma readings are identical."]
            continue
        L += ["", f"## {tag}: {label}", "",
              "Chara karakas: " + ", ".join(f"{k}={p}" for k, p in r["karakas"].items()),
              f"Atmakaraka **{r['atmakaraka']}** — {AK_LESSON.get(r['atmakaraka'], '')}",
              f"Karakamsha (AK in D9): **{r['karakamsha_name']}**", ""]
        L.append(text_house("Ishta Devata — 12th from Karakamsha (D9)", r["ishta"]))
        L.append("")
        L.append(text_house("Palana Devata — 6th from Amatyakaraka (D9)", r["palana"]))
        L.append("")
        L.append(text_house("Dharma Devata — 9th from Karakamsha (D9)", r["dharma"]))
        L += ["", "### Cross-checks within the Jaimini system",
              f"- 12th from Karakamsha counted in the Rashi chart (D1): {r['ishta_rashi_view']['planet']} "
              f"-> {r['ishta_rashi_view']['deity']} ({r['ishta_rashi_view']['basis']})",
              "- Planets IN the Karakamsha (B.S. Rao's literal reading of Jaimini 1.2.72-79 = natural "
              "devotional pull): " + (", ".join(f"{x['planet']} -> {x['deity']}" for x in r["in_karakamsha"])
                                      or "none besides the AK")]
        for w in r["warnings"]:
            L.append(f"- WARNING: {w}")
    a, b = readings[7]["ishta"], readings[8]["ishta"]
    L += ["", "## Agreement"]
    if a["deity"] == b["deity"]:
        L.append(f"- Both karaka schemes give the same Ishta Devata: **{a['deity']}**.")
    else:
        L.append(f"- The schemes differ: 7-karaka -> {a['deity']} ({a['planet']}); "
                 f"8-karaka -> {b['deity']} ({b['planet']}). Present both.")
    L += ["", "## Popular / secondary methods (not the classical Ishta rule)"]
    mn = popular["moon_nakshatra"]
    L.append(f"- Moon nakshatra {mn['nakshatra']} pada {mn['pada']}: Vedic presiding deity **{mn['deity']}**")
    for n in (5, 9):
        k = f"house{n}_from_lagna"
        if k in popular:
            h = popular[k]
            L.append(f"- {n}th house from Lagna: {h['sign']}, lord {h['lord']} -> {h['deity_by_lord']}; "
                     f"occupants: {', '.join(h['occupants']) or 'none'}")
    h = popular["house5_from_moon"]
    L.append(f"- 5th from Moon: {h['sign']}, lord {h['lord']} -> {h['deity_by_lord']}")
    if "d20_lagna_deity" in popular:
        L.append(f"- D20 (Vimshamsha) deity of the Lagna degree: {popular['d20_lagna_deity']}")
    ak = readings[primary_scheme]["atmakaraka"]
    L.append(f"- D20 deity of the Atmakaraka's degree ({ak}): {chart[ak]['d20_deity']}")
    return "\n".join(L)


def summarize(readings, primary_scheme):
    r = readings[primary_scheme]
    return {
        "atmakaraka": r["atmakaraka"], "karakamsha": SIGNS[r["karakamsha"]],
        "ishta": f"{r['ishta']['deity']} via {r['ishta']['planet']}",
        "palana": f"{r['palana']['deity']} via {r['palana']['planet']}",
        "dharma": f"{r['dharma']['deity']} via {r['dharma']['planet']}",
    }


def scan_unknown_time(args, lat, lon, tz):
    """Birth time unknown: step through the day and report how stable each result is."""
    day = datetime.strptime(args.date, "%Y-%m-%d")
    step = args.step
    windows = {7: [], 8: []}
    for minute in range(0, 1440, step):
        local = day + timedelta(minutes=minute)
        off, _ = utc_offset(tz, local, lon)
        jd, _ = julian_day(local, off)
        lons, retro, _ = compute_longitudes(jd, None, None, args.ayanamsa, args.node, with_asc=False)
        chart = build_chart(lons, retro)
        for scheme in (7, 8):
            r = devata_readings(chart, scheme)
            key = (r["atmakaraka"], SIGNS[r["karakamsha"]], r["ishta"]["deity"], r["ishta"]["planet"],
                   r["palana"]["deity"], r["dharma"]["deity"])
            w = windows[scheme]
            if w and w[-1]["key"] == key:
                w[-1]["end"] = minute + step
            else:
                w.append({"key": key, "start": minute, "end": minute + step})
    out = {}
    for scheme, w in windows.items():
        out[scheme] = [{
            "from": f"{x['start']//60:02d}:{x['start']%60:02d}",
            "to": f"{min(x['end'],1440)//60:02d}:{min(x['end'],1440)%60:02d}",
            "share_of_day": round((min(x["end"], 1440) - x["start"]) / 1440, 3),
            "atmakaraka": x["key"][0], "karakamsha": x["key"][1],
            "ishta": f"{x['key'][2]} via {x['key'][3]}", "palana": x["key"][4], "dharma": x["key"][5],
        } for x in w]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--date", help="birth date YYYY-MM-DD")
    ap.add_argument("--time", help="local birth time HH:MM or HH:MM:SS (24h)")
    ap.add_argument("--time-unknown", action="store_true", help="scan the whole day")
    ap.add_argument("--step", type=int, default=5, help="minutes per step for --time-unknown")
    ap.add_argument("--place", help="city from the built-in list (e.g. Delhi, Mumbai, London)")
    ap.add_argument("--lat", type=float, help="latitude, north positive")
    ap.add_argument("--lon", type=float, help="longitude, east positive")
    ap.add_argument("--tz", help="IANA zone (Asia/Kolkata) or UTC offset (+05:30)")
    ap.add_argument("--manual", help="chart from a kundli: 'Sun=Leo 28 24, Moon=Ari 3.5, ... , Asc=Lib 12'")
    ap.add_argument("--ayanamsa", default="lahiri", choices=sorted(AYANAMSAS))
    ap.add_argument("--node", default="mean", choices=["mean", "true"])
    ap.add_argument("--scheme", type=int, default=7, choices=[7, 8],
                    help="which chara-karaka scheme to present first (both are always computed)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    meta = {}
    if args.manual:
        lons = parse_manual(args.manual)
        chart = build_chart(lons)
        meta["Input"] = "manual chart (positions as given; D9/D20 derived from the degrees)"
    else:
        if swe is None:
            raise SystemExit("pyswisseph is not installed. Run: pip install --use-pep517 pyswisseph")
        if not args.date:
            raise SystemExit("--date is required (or use --manual).")
        lat, lon, tz = resolve_place(args)
        if args.time_unknown or not args.time:
            res = scan_unknown_time(args, lat, lon, tz)
            if args.json:
                print(json.dumps({"mode": "time-unknown", "date": args.date, "tz": tz,
                                  "ayanamsa": args.ayanamsa, "windows": res}, indent=2))
                return
            print(f"# Birth time unknown — scan of {args.date} ({tz}, {args.ayanamsa} ayanamsa)\n")
            for scheme in (args.scheme, 15 - args.scheme):
                print(f"## {scheme}-karaka scheme")
                for x in res[scheme]:
                    print(f"- {x['from']}–{x['to']} ({x['share_of_day']*100:.0f}% of day): AK {x['atmakaraka']}, "
                          f"Karakamsha {x['karakamsha']}, Ishta **{x['ishta']}**, Palana {x['palana']}, "
                          f"Dharma {x['dharma']}")
                print()
            print("Lagna-based methods (5th/9th house) cannot be used without a birth time.")
            return
        fmt = "%Y-%m-%d %H:%M:%S" if args.time.count(":") == 2 else "%Y-%m-%d %H:%M"
        local = datetime.strptime(f"{args.date} {args.time}", fmt)
        off, tzlabel = utc_offset(tz, local, lon)
        jd, utc = julian_day(local, off)
        lons, retro, ayan = compute_longitudes(jd, lat, lon, args.ayanamsa, args.node)
        chart = build_chart(lons, retro)
        wd, before_sunrise = vedic_weekday(local, off, lat, lon)
        meta.update({
            "Birth (local)": local.strftime("%Y-%m-%d %H:%M:%S"), "Time zone": tzlabel,
            "UTC": utc.strftime("%Y-%m-%d %H:%M:%S"), "Place": f"{args.place or ''} lat {lat}, lon {lon}",
            "Ayanamsa": f"{args.ayanamsa} = {int(ayan)}°{(ayan % 1) * 60:.1f}'", "Nodes": args.node,
            "Vedic weekday": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday",
                              "Sunday"][wd] + f" (lord {WEEKDAY_LORD[wd]})" +
                             (" — before sunrise, so the previous day's vara" if before_sunrise else ""),
        })
        if local.year < 1955 and tz in ("Asia/Kolkata", "Asia/Calcutta"):
            meta["Caution"] = ("Pre-1955 Indian birth times were often recorded in local or railway time; "
                               "confirm the clock used.")
    readings = {s: devata_readings(chart, s) for s in (7, 8)}
    popular = popular_readings(chart)
    if args.json:
        print(json.dumps({"meta": meta, "chart": chart, "readings": readings, "popular": popular,
                          "summary": summarize(readings, args.scheme),
                          "practice": {s: practice_for(readings[s]["ishta"]) for s in (7, 8)}},
                         indent=2, default=str))
    else:
        print(text_report(meta, chart, readings, args.scheme, popular))


if __name__ == "__main__":
    main()
