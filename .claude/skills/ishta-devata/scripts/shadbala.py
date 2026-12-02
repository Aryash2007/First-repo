"""Shadbala and Bhava Bala — BPHS ch. 27 (R. Santhanam), aspect values from ch. 26.

Units: virupas (60 virupas = 1 rupa). Where ch. 27 is silent the choice made here is listed in
GAPS and returned with every result, so a reader can see exactly what is book and what is not.
"""
import math
from datetime import date, timedelta

import swisseph as swe

SEVEN = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
SIGN_LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter",
             "Saturn", "Saturn", "Jupiter"]
DEEP_DEBIL = {"Sun": 190, "Moon": 213, "Mars": 118, "Mercury": 345, "Jupiter": 275,
              "Venus": 177, "Saturn": 20}
OWN = {"Sun": [4], "Moon": [3], "Mars": [0, 7], "Mercury": [2, 5], "Jupiter": [8, 11],
       "Venus": [1, 6], "Saturn": [9, 10]}
# BPHS ch.3 sl.49-54 (Santhanam p.39): moolatrikona sign and degree range.
MOOLATRIKONA = {"Sun": (4, 0, 20), "Moon": (1, 3, 30), "Mars": (0, 0, 12),
                "Mercury": (5, 15, 20), "Jupiter": (8, 0, 10), "Venus": (6, 0, 15),
                "Saturn": (10, 0, 20)}
FRIENDS = {"Sun": ["Moon", "Mars", "Jupiter"], "Moon": ["Sun", "Mercury"],
           "Mars": ["Sun", "Moon", "Jupiter"], "Mercury": ["Sun", "Venus"],
           "Jupiter": ["Sun", "Moon", "Mars"], "Venus": ["Mercury", "Saturn"],
           "Saturn": ["Mercury", "Venus"]}
ENEMIES = {"Sun": ["Venus", "Saturn"], "Moon": [], "Mars": ["Mercury"], "Mercury": ["Moon"],
           "Jupiter": ["Mercury", "Venus"], "Venus": ["Sun", "Moon"],
           "Saturn": ["Sun", "Moon", "Mars"]}
NAISARGIKA = {"Saturn": 60 / 7, "Mars": 120 / 7, "Mercury": 180 / 7, "Jupiter": 240 / 7,
              "Venus": 300 / 7, "Moon": 360 / 7, "Sun": 60.0}         # BPHS 27.14
REQUIRED_RUPAS = {"Sun": 6.5, "Moon": 6.0, "Mars": 5.0, "Mercury": 7.0, "Jupiter": 6.5,
                  "Venus": 5.5, "Saturn": 5.0}                       # BPHS 27.32-33
CHALDEAN_DESC = ["Sun", "Venus", "Mercury", "Moon", "Saturn", "Jupiter", "Mars"]
WEEKDAY_FROM_1 = {1: "Sun", 2: "Moon", 3: "Mars", 4: "Mercury", 5: "Jupiter", 6: "Venus",
                  0: "Saturn"}

GAPS = [
    "Cheshta bala (Mars-Saturn): BPHS 27.24-25 gives the formula but not the Seeghrochcha or mean "
    "longitudes; modern mean elements (Meeus) are used: superior planets -> seeghrochcha = mean "
    "Sun; Mercury/Venus -> mean planet = mean Sun, seeghrochcha = the planet's mean longitude.",
    "Sun's Cheshta = his Ayana bala before doubling; Moon's Cheshta = her Paksha bala before "
    "doubling (the text does not say which).",
    "Drik bala: Jupiter's and (unafflicted) Mercury's aspects counted at full value, other "
    "benefics +1/4, malefics -1/4 (27.19 'super add the entire aspect of Mercury and Jupiter').",
    "Saptavargaja: moolatrikona (45) applied in the Rasi only, by degree; other vargas use own "
    "sign (30) and compound relationship from the Rasi chart (27.2-4 notes).",
    "Yuddha bala: no rule for the victor is given; planetary war is only flagged.",
    "Bhava bala sl.30-31: 'twilight' taken as within 1 ghati (24 min) of sunrise/sunset; "
    "Scorpio treated as Seershodaya (BPHS ch.4 does not say).",
]


def fold(d):
    d %= 360
    return 360 - d if d > 180 else d


def sign(lon):
    return int(lon // 30) % 12


# --- divisional signs for Saptavargaja ----------------------------------------------------------

def varga_signs(lon):
    s, d = sign(lon), lon % 30
    odd = s % 2 == 0
    hora = (4 if d < 15 else 3) if odd else (3 if d < 15 else 4)
    drek = (s + 4 * int(d // 10)) % 12
    sapt = ((s if odd else s + 6) + int(d // (30 / 7))) % 12
    nav = int(lon // (10 / 3)) % 12
    dvad = (s + int(d // 2.5)) % 12
    if odd:
        trim = 0 if d < 5 else 10 if d < 10 else 8 if d < 18 else 2 if d < 25 else 6
    else:
        trim = 1 if d < 5 else 5 if d < 12 else 11 if d < 20 else 9 if d < 25 else 7
    return {"Rasi": s, "Hora": hora, "Drekkana": drek, "Saptamsa": sapt, "Navamsa": nav,
            "Dvadasamsa": dvad, "Trimsamsa": trim}


def compound_relation(p, q, lons):
    """Panchadha maitri from the Rasi chart: natural + temporary (2,3,4,10,11,12 = friend)."""
    nat = 1 if q in FRIENDS[p] else -1 if q in ENEMIES[p] else 0
    h = (sign(lons[q]) - sign(lons[p])) % 12 + 1
    tmp = 1 if h in (2, 3, 4, 10, 11, 12) else -1
    total = nat + tmp
    return {2: "great friend", 1: "friend", 0: "neutral", -1: "enemy", -2: "great enemy"}[total]


SAPTA_VIRUPA = {"moolatrikona": 45, "own": 30, "great friend": 20, "friend": 15, "neutral": 10,
                "enemy": 4, "great enemy": 2}


def saptavargaja(p, lons):
    total, detail = 0.0, {}
    for varga, s in varga_signs(lons[p]).items():
        if varga == "Rasi":
            mt_s, a, b = MOOLATRIKONA[p]
            if s == mt_s and a <= lons[p] % 30 < b:
                kind = "moolatrikona"
            elif s in OWN[p]:
                kind = "own"
            else:
                kind = compound_relation(p, SIGN_LORD[s], lons)
        else:
            kind = "own" if s in OWN[p] else compound_relation(p, SIGN_LORD[s], lons)
        detail[varga] = kind
        total += SAPTA_VIRUPA[kind]
    return total, detail


# --- aspects (BPHS ch.26 notes) -------------------------------------------------------------------

def drishti_value(aspector, theta):
    t = theta % 360
    if 30 < t <= 60:
        v = (t - 30) / 2
    elif 60 < t <= 90:
        v = (t - 60) + 15
    elif 90 < t <= 120:
        v = (120 - t) / 2 + 30
    elif 120 < t <= 150:
        v = 150 - t
    elif 150 < t <= 180:
        v = (t - 150) * 2
    elif 180 < t < 300:
        v = (300 - t) / 2
    else:
        v = 0.0
    if aspector == "Mars" and (90 <= t <= 120 or 210 <= t <= 240):
        v += 15
    if aspector == "Jupiter" and (120 <= t <= 150 or 240 <= t <= 270):
        v += 30
    if aspector == "Saturn" and (60 <= t <= 90 or 270 <= t <= 300):
        v += 45
    return v


def benefic_nature(lons):
    moon_waxing = (lons["Moon"] - lons["Sun"]) % 360 < 180
    merc_with_malefic = any(sign(lons[m]) == sign(lons["Mercury"]) for m in ("Sun", "Mars", "Saturn"))
    nature = {"Sun": "malefic", "Mars": "malefic", "Saturn": "malefic", "Jupiter": "benefic",
              "Venus": "benefic", "Moon": "benefic" if moon_waxing else "malefic",
              "Mercury": "malefic" if merc_with_malefic else "benefic"}
    return nature


def drik_on(target_lon, lons, exclude=None):
    nature = benefic_nature(lons)
    total = 0.0
    for q in SEVEN:
        if q == exclude:
            continue
        v = drishti_value(q, target_lon - lons[q])
        if nature[q] == "benefic":
            total += v if q in ("Jupiter", "Mercury") else v / 4
        else:
            total -= v / 4
    return total


# --- time helpers ---------------------------------------------------------------------------------

def sun_events(jd_ut, lat, lon):
    """Sunrise before (or at) the birth and the following sunset/sunrise."""
    geo = (lon, lat, 0.0)
    flags = swe.FLG_MOSEPH
    _, t = swe.rise_trans(jd_ut - 1.0, swe.SUN, swe.CALC_RISE, geo, 0.0, 0.0, flags)
    rise = t[0]
    while True:
        _, t = swe.rise_trans(rise + 0.01, swe.SUN, swe.CALC_RISE, geo, 0.0, 0.0, flags)
        if t[0] > jd_ut:
            break
        rise = t[0]
    _, t = swe.rise_trans(rise + 0.01, swe.SUN, swe.CALC_SET, geo, 0.0, 0.0, flags)
    sset = t[0]
    _, t = swe.rise_trans(rise + 0.01, swe.SUN, swe.CALC_RISE, geo, 0.0, 0.0, flags)
    next_rise = t[0]
    return rise, sset, next_rise


def ahargana(d):
    """Santhanam's abbreviated Ahargana: 65142 on 0 January 1984 (27.13 example), plain day count."""
    return 65142 + (d - date(1983, 12, 31)).days


def mean_longitudes_tropical(jd_tt):
    T = (jd_tt - 2451545.0) / 36525
    return {"Sun": (280.46646 + 36000.76983 * T) % 360,
            "Mercury": (252.250906 + 149472.6746358 * T) % 360,
            "Venus": (181.979801 + 58517.8156760 * T) % 360,
            "Mars": (355.433 + 19140.2993039 * T) % 360,
            "Jupiter": (34.351519 + 3034.9056606 * T) % 360,
            "Saturn": (50.077444 + 1222.1138488 * T) % 360}


# --- main computation -----------------------------------------------------------------------------

def compute(jd_ut, lat, lon, lons, asc, ayanamsa, local_date, utc_offset_hours=0.0):
    """lons: sidereal longitudes; asc: sidereal ascendant. Returns dict with per-planet components."""
    flags = swe.FLG_MOSEPH
    cusps, ascmc = swe.houses_ex(jd_ut, lat, lon, b"O", swe.FLG_SIDEREAL)
    c1, c4, c7, c10 = asc, cusps[3], (asc + 180) % 360, ascmc[1] if False else cusps[9]
    rise, sset, next_rise = sun_events(jd_ut, lat, lon)
    day_birth = rise <= jd_ut < sset
    nature = benefic_nature(lons)
    lagna_sign = sign(asc)
    res = {}

    # Nathonnatha: apparent midnight from sunrise/sunset symmetry.
    noon = (rise + sset) / 2
    midnights = [noon - 0.5, noon + 0.5]
    unnata_days = min(abs(jd_ut - m) for m in midnights)
    unnata_gh = unnata_days * 60
    natha = 2 * (30 - unnata_gh)
    # Paksha
    d_ms = fold(lons["Moon"] - lons["Sun"])
    pk_benefic = d_ms / 3
    # Tribhaga
    if day_birth:
        part = int((jd_ut - rise) / ((sset - rise) / 3))
        tri_lord = ["Mercury", "Sun", "Saturn"][min(part, 2)]
    else:
        part = int((jd_ut - sset) / ((next_rise - sset) / 3))
        tri_lord = ["Moon", "Venus", "Mars"][min(part, 2)]
    # Abda / Masa / Vara / Hora
    # Vedic day runs sunrise to sunrise: use the local date of the sunrise preceding birth.
    y, m, d_, h = swe.revjul(rise + utc_offset_hours / 24)
    vdate = date(y, m, d_)
    A = ahargana(vdate)
    abda = WEEKDAY_FROM_1[(A // 360 * 3 + 1) % 7]
    masa = WEEKDAY_FROM_1[(A // 30 * 2 + 1) % 7]
    vara = WEEKDAY_FROM_1[A % 7]
    hora_idx = int((jd_ut - rise) * 24)
    hora = CHALDEAN_DESC[(CHALDEAN_DESC.index(vara) + hora_idx) % 7]
    # Declinations for Ayana bala; mean longitudes for Cheshta
    jd_tt = jd_ut + swe.deltat(jd_ut)
    mean = mean_longitudes_tropical(jd_tt)
    ids = {"Sun": swe.SUN, "Moon": swe.MOON, "Mars": swe.MARS, "Mercury": swe.MERCURY,
           "Jupiter": swe.JUPITER, "Venus": swe.VENUS, "Saturn": swe.SATURN}

    for p in SEVEN:
        lp = lons[p]
        uchcha = fold(lp - DEEP_DEBIL[p]) / 3
        sapta, sapta_detail = saptavargaja(p, lons)
        nav = int(lp // (10 / 3)) % 12
        female = p in ("Moon", "Venus")
        oja = (15 if (sign(lp) % 2 == 1) == female else 0) + (15 if (nav % 2 == 1) == female else 0)
        h = (sign(lp) - lagna_sign) % 12 + 1
        kendra = 60 if h in (1, 4, 7, 10) else 30 if h in (2, 5, 8, 11) else 15
        third = int((lp % 30) // 10)
        drek = 15 if third == {"Sun": 0, "Mars": 0, "Jupiter": 0, "Moon": 1, "Venus": 1,
                               "Mercury": 2, "Saturn": 2}[p] else 0
        sthana = uchcha + sapta + oja + kendra + drek

        zero = {"Sun": c4, "Mars": c4, "Jupiter": c7, "Mercury": c7, "Venus": c10, "Moon": c10,
                "Saturn": c1}[p]
        dig = fold(lp - zero) / 3

        if p == "Mercury":
            nath = 60.0
        elif p in ("Moon", "Mars", "Saturn"):
            nath = natha
        else:
            nath = 60 - natha
        paksha = pk_benefic if nature[p] == "benefic" else 60 - pk_benefic
        paksha_final = paksha * 2 if p == "Moon" else paksha
        tribhaga = 60.0 if (p == "Jupiter" or p == tri_lord) else 0.0
        avmh = (15 if p == abda else 0) + (30 if p == masa else 0) + \
               (45 if p == vara else 0) + (60 if p == hora else 0)
        xx, _ = swe.calc_ut(jd_ut, ids[p], flags | swe.FLG_EQUATORIAL)
        decl = xx[1]
        if p in ("Moon", "Saturn"):
            D = 23.45 - decl
        elif p == "Mercury":
            D = 23.45 + abs(decl)
        else:
            D = 23.45 + decl
        ayana = D * 60 / 46.9
        ayana_final = ayana * 2 if p == "Sun" else ayana
        kala = nath + paksha_final + tribhaga + avmh + ayana_final

        if p == "Sun":
            cheshta = ayana
        elif p == "Moon":
            cheshta = paksha
        else:
            true_trop = (lp + ayanamsa) % 360
            if p in ("Mars", "Jupiter", "Saturn"):
                madhya, seeghra = mean[p], mean["Sun"]
            else:
                madhya, seeghra = mean["Sun"], mean[p]
            avg = madhya + (((true_trop - madhya + 180) % 360) - 180) / 2
            cheshta = fold(seeghra - avg) / 3

        drik = drik_on(lp, lons, exclude=p)
        total = sthana + dig + kala + cheshta + NAISARGIKA[p] + drik
        res[p] = {"sthana": sthana, "uchcha": uchcha, "saptavargaja": sapta,
                  "saptavarga_detail": sapta_detail, "ojayugma": oja, "kendradi": kendra,
                  "drekkana": drek, "dig": dig, "nathonnatha": nath, "paksha": paksha_final,
                  "tribhaga": tribhaga, "abda_masa_vara_hora": avmh, "ayana": ayana_final,
                  "kala": kala, "cheshta": cheshta, "naisargika": NAISARGIKA[p], "drik": drik,
                  "total_virupa": total, "rupas": total / 60,
                  "required_rupas": REQUIRED_RUPAS[p]}

    war = [(a, b) for i, a in enumerate(SEVEN[2:]) for b in SEVEN[2 + i + 1:]
           if abs(((lons[a] - lons[b] + 180) % 360) - 180) < 1.0]
    lagna = bhava_bala_lagna(asc, c1, c4, c7, c10, lons, res, jd_ut, rise, sset, next_rise)
    return {"planets": res, "lagna_bhava_bala": lagna, "planetary_war": war,
            "lords": {"abda": abda, "masa": masa, "vara": vara, "hora": hora,
                      "tribhaga": tri_lord}, "day_birth": day_birth, "gaps": GAPS}


SEERSHODAYA = {2, 4, 5, 6, 7, 8, 10}       # Gemini, Leo, Virgo, Libra, Scorpio*, Sagittarius, Aquarius
PRISHTODAYA = {0, 1, 3, 9}                 # Aries, Taurus, Cancer, Capricorn  (Pisces: both)
DUAL = {2, 5, 8, 11}


def bhava_bala_lagna(asc, c1, c4, c7, c10, lons, planet_res, jd_ut, rise, sset, next_rise):
    """BPHS 27.26-31 for the 1st bhava (used to compare the Lagna with the Sun and Moon)."""
    s, d = sign(asc), asc % 30
    if s in (5, 2, 6, 10) or (s == 8 and d < 15):
        zero, kind = c7, "human sign: strong at Lagna"
    elif s in (0, 1, 4) or (s == 9 and d < 15) or (s == 8 and d >= 15):
        zero, kind = c4, "quadruped sign: strong at 10th"
    elif s in (3, 7):
        zero, kind = c1, "Cancer/Scorpio: strong at 7th"
    else:
        zero, kind = c10, "watery sign: strong at 4th"
    dig = fold(asc - zero) / 3
    drik = drik_on(asc, lons)
    lord = SIGN_LORD[s]
    lord_strength = planet_res[lord]["total_virupa"]
    occupants = [p for p in SEVEN if sign(lons[p]) == s]
    occ = sum(60 for p in occupants if p in ("Jupiter", "Mercury")) - \
        sum(60 for p in occupants if p in ("Sun", "Mars", "Saturn"))
    twilight = min(abs(jd_ut - rise), abs(jd_ut - sset), abs(jd_ut - next_rise)) * 24 * 60 <= 24
    if twilight:
        bonus = 15 if s in DUAL else 0
    elif rise <= jd_ut < sset:
        bonus = 15 if s in SEERSHODAYA or s == 11 else 0
    else:
        bonus = 15 if s in PRISHTODAYA or s == 11 else 0
    total = dig + drik + lord_strength + occ + bonus
    return {"dig": dig, "dig_rule": kind, "drik": drik, "lord": lord,
            "lord_strength": lord_strength, "occupants_adjustment": occ, "time_bonus": bonus,
            "total_virupa": total, "rupas": total / 60}
