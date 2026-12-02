"""Classical longevity (ayurdaya) exactly as the books compute it.

Every rule carries its source. Editions used (scans of published books):
  BPHS  = Brihat Parashara Hora Shastra, tr. R. Santhanam (Ranjan), ch. 43 Longevity, ch. 44 Maraka
  BJ    = Brihat Jataka of Varahamihira, tr. B. Suryanarain Rao, ed. B. V. Raman (1957), ch. VII;
          Sanskrit with Bhattotpala's Vivriti, ed. Sitaram Jha
  JP    = Jataka Parijata, tr. V. Subrahmanya Sastri, Adhyaya 5 (Sanskrit: Chowkhamba 1953)
  PHALA = Phaladeepika, tr. V. Subrahmanya Sastri (1950), Adhyaya 22

Where the books differ, each variant is computed separately and labelled, never merged silently.
The one value not stated in these books is the combustion distance; the Surya Siddhanta orbs are
used and labelled as such.
"""

# --- constants ---------------------------------------------------------------------------------

SEVEN = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]

# Deep exaltation points (absolute longitude). BPHS ch.3; Santhanam ch.43 note (l.29919-21).
DEEP_EXALT = {"Sun": 10.0, "Moon": 33.0, "Mars": 298.0, "Mercury": 165.0, "Jupiter": 95.0,
              "Venus": 357.0, "Saturn": 200.0}

# Full years at deep exaltation. BPHS 43.4-8; BJ VII.1; JP 5.3 — identical in all three.
PINDA_YEARS = {"Sun": 19, "Moon": 25, "Mars": 15, "Mercury": 12, "Jupiter": 15, "Venus": 21,
               "Saturn": 20}

# Nisarga years. BPHS 43.16-17; BJ VIII.9; JP 5.2. JP's English (V.S. Sastri) prints Saturn 30,
# but the Sanskrit verse reads "kha-bana" = 50 and its commentary quotes Saravali "pancasat" (50):
# the 30 is a misprint. 50 is used.
NISARGA_YEARS = {"Sun": 20, "Moon": 1, "Mars": 2, "Mercury": 9, "Jupiter": 18, "Venus": 20,
                 "Saturn": 50}

# Jivasharma (BJ VII.9, Bhattotpala): every planet gives 1/7 of 120y 5d at exaltation,
# coded in the verse as 17y 1m 22d 8gh 34p ("saptadasa-ka-dviyama-vasavo-vedagnayah").
JIVASHARMA_YEARS = 120.0 / 7 + 5 / 360 / 7

# Combustion orbs (degrees from the Sun). NOT stated in these books — Surya Siddhanta values.
COMBUST_ORB = {"Moon": 12, "Mars": 17, "Mercury": 14, "Jupiter": 11, "Venus": 10, "Saturn": 15}
COMBUST_ORB_RETRO = {"Mercury": 12, "Venus": 8}

# For the Vyayadi/Chakrapata reduction: "Waning Moon is a benefic for this purpose" (BPHS 43.10-11);
# Santhanam: Moon always benefic, Mercury benefic always.
HARANA_BENEFICS = {"Moon", "Mercury", "Jupiter", "Venus"}
HARANA_MALEFICS = {"Sun", "Mars", "Saturn"}

SIGN_LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter",
             "Saturn", "Saturn", "Jupiter"]
EXALT_SIGN = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3, "Venus": 11, "Saturn": 6}
DEBIL_SIGN = {p: (s + 6) % 12 for p, s in EXALT_SIGN.items()}
OWN_SIGNS = {"Sun": [4], "Moon": [3], "Mars": [0, 7], "Mercury": [2, 5], "Jupiter": [8, 11],
             "Venus": [1, 6], "Saturn": [9, 10]}
NATURAL_ENEMIES = {"Sun": ["Venus", "Saturn"], "Moon": [], "Mars": ["Mercury"],
                   "Mercury": ["Moon"], "Jupiter": ["Mercury", "Venus"], "Venus": ["Sun", "Moon"],
                   "Saturn": ["Sun", "Moon", "Mars"]}

# Parashari full aspects (BPHS ch.26): all planets the 7th; Mars 4,8; Jupiter 5,9; Saturn 3,10.
SPECIAL_ASPECTS = {"Mars": [4, 7, 8], "Jupiter": [5, 7, 9], "Saturn": [3, 7, 10]}

SAVANA_TO_SAURA_BPHS = 0.9856034   # Santhanam ch.43 example
SAVANA_TO_SAURA_JP = 360 / 365     # JP 5.34 "Sourayus"


def sign_of(lon):
    return int(lon // 30) % 12


def navamsa_sign(lon):
    return int(lon // (10 / 3)) % 12


def drekkana_sign(lon):
    s, d = sign_of(lon), lon % 30
    return (s + 4 * int(d // 10)) % 12     # Parashari drekkana: 1st, 5th, 9th from the sign


def aspects(planet, from_sign, to_sign):
    n = (to_sign - from_sign) % 12 + 1
    return n in SPECIAL_ASPECTS.get(planet, [7])


def ymd(years):
    """Years -> 'Yy Mm Dd' using 360-day years (savana), 30-day months, as the books do."""
    y = int(years)
    m_f = (years - y) * 12
    m = int(m_f)
    d = int(round((m_f - m) * 30))
    if d == 30:
        m, d = m + 1, 0
    if m == 12:
        y, m = y + 1, 0
    return f"{y}y {m}m {d}d"


# --- chart context --------------------------------------------------------------------------------

class Ctx:
    """Everything the haranas need: positions, retrogression, bhavas, strengths."""

    def __init__(self, lons, retro, asc, bhava_starts, strength=None):
        self.lon = lons                      # planet -> absolute sidereal longitude
        self.retro = retro or {}
        self.asc = asc
        self.starts = bhava_starts           # 12 bhava starting points (Sripati), bhava 1 first
        self.strength = strength or {}       # planet -> Shadbala (rupas); used for "strongest"

    def bhava(self, lon):
        """Return (bhava number 1-12, fraction elapsed, bhava length)."""
        for i in range(12):
            a, b = self.starts[i], self.starts[(i + 1) % 12]
            length = (b - a) % 360
            off = (lon - a) % 360
            if off < length:
                return i + 1, off / length, length
        return 1, 0.0, 30.0

    def combust(self, p):
        if p == "Sun":
            return False
        orb = (COMBUST_ORB_RETRO.get(p) if self.retro.get(p) else None) or COMBUST_ORB[p]
        sep = abs((self.lon[p] - self.lon["Sun"] + 180) % 360 - 180)
        return sep <= orb

    def enemy_sign(self, p):
        return SIGN_LORD[sign_of(self.lon[p])] in NATURAL_ENEMIES[p]

    def exalted(self, p):
        return sign_of(self.lon[p]) == EXALT_SIGN[p]

    def debilitated(self, p):
        return sign_of(self.lon[p]) == DEBIL_SIGN[p]

    def strongest(self, planets):
        if not self.strength:
            return None
        return max(planets, key=lambda q: self.strength.get(q, 0))

    def benefic_aspects_lagna(self):
        ls = sign_of(self.asc)
        return [p for p in ("Jupiter", "Venus", "Mercury", "Moon")
                if aspects(p, sign_of(self.lon[p]), ls)]


# --- basic contributions -----------------------------------------------------------------------

def proportional_years(full, planet, lon):
    """BPHS 43.4-8 rule of three: full at deep exaltation, half at deep fall.
    'Deduct the actual position from the deep exaltation point; if less than 6 signs deduct it
    again from 12 signs; multiply by the years and divide by 12 (signs).'"""
    d = (lon - DEEP_EXALT[planet]) % 360
    arc = d if d > 180 else 360 - d
    return full * arc / 360


def amsa_years(lon):
    """BPHS 43.18-19, BJ VII.10, JP 5.17: navamsas from Aries (longitude in minutes / 200),
    multiples of 12 cast off."""
    return (lon * 60 / 200) % 12


def lagna_share(asc, use_navamsa):
    """BPHS 43.14-15: signs gained from Aries plus degrees (30 deg = 1 year); if the Navamsa
    Lagna lord is stronger than the Lagna lord, count Navamsas instead (3 deg 20' = 1 year)."""
    return amsa_years(asc) if use_navamsa else (asc / 30) % 12


# --- haranas ----------------------------------------------------------------------------------

def vyayadi_loss(ctx, p, c, graded=True):
    """BPHS 43.10-11 (Santhanam's graded form, reproduced from his worked example):
    loss = c / (14 - H - DP/BL) for a malefic in bhava H (7..12); benefics lose half.
    graded=False gives the sloka's flat steps (12th full ... 7th one sixth), as BJ VII.3 uses."""
    h, frac, _ = ctx.bhava(ctx.lon[p])
    if h < 7:
        return 0.0, h
    loss = c / (14 - h - frac) if graded else c / (13 - h)
    if p in HARANA_BENEFICS:
        loss /= 2
    return loss, h


def bphs_haranas(ctx, p, c, rule_set):
    """Return list of (name, loss) candidates for planet p with basic contribution c."""
    cands = []
    if p not in ("Venus", "Saturn") and ctx.combust(p):
        cands.append(("Astangata (combust): 1/2", c / 2))
    if ctx.enemy_sign(p) and not ctx.retro.get(p):
        if not (rule_set.get("mars_exempt_enemy") and p == "Mars"):
            cands.append(("Shatru-kshetra (enemy sign): 1/3", c / 3))
    if rule_set.get("debilitation_halving") and ctx.debilitated(p):
        cands.append(("Neecha (debilitated): 1/2", c / 2))
    h = ctx.bhava(ctx.lon[p])[0]
    if h >= 7:
        same = [q for q in SEVEN if ctx.bhava(ctx.lon[q])[0] == h]
        strongest = ctx.strongest(same) if len(same) > 1 else p
        if strongest == p or strongest is None:
            loss, _ = vyayadi_loss(ctx, p, c, graded=rule_set.get("vyayadi_graded", True))
            tag = "" if strongest == p else " (strength unknown: applied to all)"
            cands.append((f"Vyayadi/Chakrapata (bhava {h}){tag}", loss))
    if rule_set.get("krurodaya_per_planet") and p in HARANA_MALEFICS and \
            ctx.bhava(ctx.lon[p])[0] == 1:
        loss = c * ctx.asc / 360          # 'ascendant sphuta in minutes x years / 21600'
        if ctx.benefic_aspects_lagna():
            loss /= 2
        cands.append(("Krurodaya (malefic rising)", loss))
    return cands


def apply_reductions(ctx, p, c, rule_set):
    cands = bphs_haranas(ctx, p, c, rule_set)
    if not cands:
        return c, []
    if rule_set.get("combine") == "largest_only":
        # BPHS (Santhanam rule 5a) and JP 5.21: only the single highest reduction.
        name, loss = max(cands, key=lambda x: x[1])
        return c - loss, [(name, loss)]
    # BJ (Bhattotpala): chakrapata first, then the largest of the remaining losses.
    chakra = [x for x in cands if x[0].startswith("Vyayadi")]
    rest = [x for x in cands if not x[0].startswith("Vyayadi")]
    applied, val = [], c
    if chakra:
        val -= chakra[0][1]
        applied.append(chakra[0])
    if rest:
        name, _ = max(rest, key=lambda x: x[1])
        frac = 0.5 if "1/2" in name else 1 / 3
        loss = val * frac
        val -= loss
        applied.append((name, loss))
    return val, applied


# --- methods -------------------------------------------------------------------------------------

RULE_SETS = {
    "BPHS": {"combine": "largest_only", "vyayadi_graded": True, "krurodaya_per_planet": True,
             "label": "BPHS ch.43 (Santhanam)"},
    "BJ": {"combine": "chakrapata_then_largest", "vyayadi_graded": False,
           "krurodaya_per_planet": False, "krurodaya_on_total": True, "mars_exempt_enemy": False,
           "label": "Brihat Jataka ch.VII (Maya/Yavana; Bhattotpala)"},
    "JP": {"combine": "largest_only", "vyayadi_graded": False, "krurodaya_per_planet": True,
           "label": "Jataka Parijata Adh.5"},
}


def pindayu(ctx, rule="BPHS", lagna_navamsa=False, years_table=None, name="Pindayu"):
    rs = RULE_SETS[rule]
    table = years_table or PINDA_YEARS
    rows, total = [], 0.0
    for p in SEVEN:
        c = proportional_years(table[p], p, ctx.lon[p])
        net, red = apply_reductions(ctx, p, c, rs)
        rows.append({"body": p, "basic": c, "reductions": red, "net": net})
        total += net
    lg = lagna_share(ctx.asc, lagna_navamsa)
    rows.append({"body": "Lagna", "basic": lg, "reductions": [], "net": lg,
                 "note": "navamsas from Aries" if lagna_navamsa else "signs from Aries"})
    total += lg
    kr = None
    if rs.get("krurodaya_on_total"):
        rising = [p for p in HARANA_MALEFICS if ctx.bhava(ctx.lon[p])[0] == 1]
        if rising:
            loss = total * ctx.asc / 360   # BJ VII.4: total x navamsas risen / 108
            if ctx.benefic_aspects_lagna():
                loss /= 2
            kr = {"malefics": rising, "loss": loss}
            total -= loss
    return {"method": f"{name} — {rs['label']}", "rows": rows, "krurodaya_total": kr,
            "savana_years": total}


def nisargayu(ctx, rule="BPHS", lagna_navamsa=False):
    """Nisarga years processed exactly like Pindayu (JP 5.32-33 Hindi: 'do the same process for
    Nisargayu as for Pindayu'; BPHS Thakur Prasad edition per Santhanam). The bare BPHS text
    gives only the years, which always total 120."""
    return pindayu(ctx, rule, lagna_navamsa, years_table=NISARGA_YEARS, name="Nisargayu")


def jivasharma(ctx, rule="BJ", lagna_navamsa=True):
    table = {p: JIVASHARMA_YEARS for p in SEVEN}
    return pindayu(ctx, rule, lagna_navamsa, years_table=table, name="Jivasharma's Pindayu")


def own_drekkana(p, lon):
    return SIGN_LORD[drekkana_sign(lon)] == p


def amsayu(ctx, rule="BPHS"):
    """BPHS 43.18-22 / BJ VII.9-13 (Satyacharya) / JP 5.17-21."""
    rs = RULE_SETS[rule]
    rows, total = [], 0.0
    for p in SEVEN:
        lon = ctx.lon[p]
        c = amsa_years(lon)
        own_nav = SIGN_LORD[navamsa_sign(lon)] == p
        own_sign = sign_of(lon) in OWN_SIGNS[p]
        vargottama = navamsa_sign(lon) == sign_of(lon)
        mult, why = 1, ""
        if rule == "BPHS":
            # 'Some scholars': x3 exalted or own house; x2 own navamsa or own decanate.
            if ctx.exalted(p) or own_sign:
                mult, why = 3, "x3 exalted/own sign"
            elif own_nav or own_drekkana(p, lon):
                mult, why = 2, "x2 own navamsa/drekkana"
        else:
            # Satyacharya (BJ VII.11, JP 5.19): x3 exalted or retrograde; x2 vargottama,
            # own navamsa, own sign, own drekkana. Only the largest multiplier.
            if ctx.exalted(p) or ctx.retro.get(p):
                mult, why = 3, "x3 exalted/retrograde"
            elif vargottama or own_nav or own_sign or own_drekkana(p, lon):
                mult, why = 2, "x2 vargottama/own navamsa/sign/drekkana"
        c2 = c * mult
        rs2 = dict(rs, debilitation_halving=(rule == "BPHS"), krurodaya_per_planet=False)
        net, red = apply_reductions(ctx, p, c2, rs2)
        rows.append({"body": p, "basic": c, "multiplier": why, "reductions": red, "net": net})
        total += net
    lg = amsa_years(ctx.asc)
    rows.append({"body": "Lagna", "basic": lg, "reductions": [], "net": lg,
                 "note": "navamsas from Aries"})
    total += lg
    return {"method": f"Amsayu — {rs['label']}", "rows": rows, "savana_years": total}


# --- BPHS 43.33-49: the three-pair method --------------------------------------------------------

MOVABLE, FIXED, DUAL = {0, 3, 6, 9}, {1, 4, 7, 10}, {2, 5, 8, 11}


def sign_type(s):
    return "movable" if s in MOVABLE else "fixed" if s in FIXED else "dual"


def pair_class(s1, s2):
    """BPHS 43.33-40 table (Santhanam): LONG both movable, or fixed+dual; MEDIUM movable+fixed,
    or both dual; SHORT movable+dual, or both fixed."""
    t = sorted([sign_type(s1), sign_type(s2)])
    if t in (["movable", "movable"], ["dual", "fixed"]):
        return "long"
    if t in (["fixed", "movable"], ["dual", "dual"]):
        return "medium"
    return "short"


BASIC_SPAN = {"long": {3: 120, 2: 108, 1: 96}, "medium": {3: 80, 2: 72, 1: 64},
              "short": {3: 32, 2: 36, 1: 40}}            # BPHS 43.41-44


def three_pairs(ctx, hora_lagna):
    lagna_sign = sign_of(ctx.asc)
    l1 = SIGN_LORD[lagna_sign]
    l8 = SIGN_LORD[(lagna_sign + 7) % 12]
    pairs = [
        ("Lagna lord & 8th lord", (l1, l8), (sign_of(ctx.lon[l1]), sign_of(ctx.lon[l8])),
         (ctx.lon[l1] % 30, ctx.lon[l8] % 30)),
        ("Saturn & Moon", ("Saturn", "Moon"),
         (sign_of(ctx.lon["Saturn"]), sign_of(ctx.lon["Moon"])),
         (ctx.lon["Saturn"] % 30, ctx.lon["Moon"] % 30)),
        ("Lagna & Hora Lagna", ("Lagna", "Hora Lagna"), (lagna_sign, sign_of(hora_lagna)),
         (ctx.asc % 30, hora_lagna % 30)),
    ]
    out = []
    for name, bodies, signs, degs in pairs:
        out.append({"pair": name, "bodies": bodies, "signs": signs, "degrees": degs,
                    "types": [sign_type(s) for s in signs], "class": pair_class(*signs)})
    classes = [p["class"] for p in out]
    counts = {c: classes.count(c) for c in set(classes)}
    if max(counts.values()) >= 2:
        chosen = max(counts, key=counts.get)
        rule = f"{counts[chosen]} of 3 pairs agree (BPHS 43.33-40)"
    else:
        moon_h = (sign_of(ctx.lon["Moon"]) - lagna_sign) % 12 + 1
        if moon_h in (1, 7):
            chosen, rule = out[1]["class"], "all differ; Moon in 1st/7th -> Saturn-Moon pair"
        else:
            chosen, rule = out[2]["class"], "all differ -> Lagna/Hora Lagna pair decides"
    n = counts.get(chosen, 1)
    contributors = [p for p in out if p["class"] == chosen]
    # Saturn/Jupiter class change (BPHS 43.47-50; Jaimini 2.1.10-14).
    shift, notes = 0, []
    moon_waxing = (ctx.lon["Moon"] - ctx.lon["Sun"]) % 360 < 180
    benefic = lambda q: q in ("Jupiter", "Venus") or (q == "Moon" and moon_waxing) or \
        (q == "Mercury")  # noqa: E731

    def associates(planet):
        ps = sign_of(ctx.lon[planet])
        out = []
        for q in SEVEN:
            if q == planet:
                continue
            if sign_of(ctx.lon[q]) == ps or aspects(q, sign_of(ctx.lon[q]), ps):
                out.append(q)
        return out
    sat_contrib = any("Saturn" in p["bodies"] for p in contributors)
    sat_sign = sign_of(ctx.lon["Saturn"])
    if sat_contrib:
        assoc = associates("Saturn")
        if sat_sign in OWN_SIGNS["Saturn"] or sat_sign == EXALT_SIGN["Saturn"]:
            notes.append("Saturn contributes but is in own/exaltation sign: no change (43.47).")
        elif assoc and not any(benefic(q) for q in assoc):
            notes.append(f"Saturn contributes but is joined/aspected only by malefics "
                         f"({', '.join(assoc)}): no change (43.47; Jaimini 2.1.12-13).")
        else:
            shift -= 1
            notes.append("Saturn contributes: class declines one step (43.47; Jaimini 2.1.10). "
                         "'Some advocate an increase' — not applied.")
    jup_h = (sign_of(ctx.lon["Jupiter"]) - lagna_sign) % 12 + 1
    if jup_h in (1, 7):
        assoc = associates("Jupiter")
        if assoc and all(benefic(q) for q in assoc):
            shift += 1
            notes.append("Jupiter in Lagna/7th joined/aspected only by benefics: class rises "
                         "(43.48; Jaimini 2.1.14).")
    order = ["short", "medium", "long"]
    final_class = order[max(0, min(2, order.index(chosen) + shift))]
    basic = BASIC_SPAN[chosen][n]
    degs = [d for p in contributors for d in p["degrees"]]
    avg = sum(degs) / len(degs)
    santhanam_basic = basic * n
    net_santhanam = avg * santhanam_basic / 30
    net_literal = basic * (30 - avg) / 30
    # BPHS Sanskrit (Khemaraj 1923, Purva ch.24 v.34-37, 48-58): khanda per agreeing pair
    # (32/36/40 as read from v.34-35, OCR partly unclear), each pair 'full at the beginning,
    # nil at the end' of the sign (v.37 'purnam adau hanir ante'), the pair's value being half
    # the sum of its two members (v.50).
    khanda = {"short": 32, "medium": 36, "long": 40}[chosen]
    sanskrit_pairs = [khanda * (30 - sum(p["degrees"]) / 2) / 30 for p in contributors]
    net_sanskrit = sum(sanskrit_pairs)
    return {"pairs": out, "class": chosen, "agreeing_pairs": n, "rule": rule,
            "class_after_saturn_jupiter": final_class, "notes": notes,
            "basic_years": basic, "avg_degree": avg,
            "net_santhanam": net_santhanam, "santhanam_basic": santhanam_basic,
            "net_literal_first_sentence": net_literal, "net_sanskrit_khemaraj": net_sanskrit,
            "sanskrit_khanda": khanda}


def choose_method(strengths):
    """BPHS 43.30-32: strongest of Lagna / Sun / Moon -> Amsayu / Pindayu / Nisargayu;
    equal strengths -> average. JP 5.33 extends to other planets (Mercury Rasmi, Mars Bhinna
    Ashtakavarga, Venus Kalachakra, Jupiter Nakshatra-dasa, Saturn Samudaya Ashtakavarga)."""
    if not strengths:
        return None
    order = sorted(strengths.items(), key=lambda kv: kv[1], reverse=True)
    top = [k for k, v in order if abs(v - order[0][1]) < 1e-9]
    mapping = {"Lagna": "Amsayu", "Sun": "Pindayu", "Moon": "Nisargayu"}
    return [mapping[k] for k in top]
