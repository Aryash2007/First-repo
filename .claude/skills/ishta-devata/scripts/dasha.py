"""Vimshottari dasha (BPHS ch. 46) and small chart helpers used by longevity.py.

Vimshottari: 120-year cycle. The first mahadasha belongs to the lord of the
Moon's birth nakshatra; the balance at birth is the unelapsed fraction of that
nakshatra times the lord's years. Antardashas run in the same order starting
from the mahadasha lord, each lasting MD_years * AD_years / 120.
"""
from datetime import datetime, timedelta

DASHA_ORDER = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
DASHA_YEARS = {"Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7, "Rahu": 18,
               "Jupiter": 16, "Saturn": 19, "Mercury": 17}
NAK_SPAN = 360.0 / 27

# Year length used to convert dasha years to calendar time. BPHS does not fix it
# unambiguously; 365.25 days (Julian year) is the common software default.
DEFAULT_YEAR_DAYS = 365.25


def add_years(dt, years, year_days=DEFAULT_YEAR_DAYS):
    return dt + timedelta(days=years * year_days)


def vimshottari(moon_lon, birth_dt, levels=2, span_years=120, year_days=DEFAULT_YEAR_DAYS):
    """Return mahadashas (with antardashas if levels>=2) covering span_years from birth."""
    nak = int(moon_lon // NAK_SPAN)
    lord = DASHA_ORDER[nak % 9]
    frac_left = 1 - (moon_lon % NAK_SPAN) / NAK_SPAN
    # The running MD started before birth: compute its notional start.
    md_start = add_years(birth_dt, -(1 - frac_left) * DASHA_YEARS[lord], year_days)
    out, i = [], DASHA_ORDER.index(lord)
    end_limit = add_years(birth_dt, span_years, year_days)
    while md_start < end_limit:
        md = DASHA_ORDER[i % 9]
        md_end = add_years(md_start, DASHA_YEARS[md], year_days)
        entry = {"lord": md, "start": md_start, "end": md_end}
        if levels >= 2:
            ads, a_start, j = [], md_start, DASHA_ORDER.index(md)
            for k in range(9):
                ad = DASHA_ORDER[(j + k) % 9]
                a_end = add_years(a_start, DASHA_YEARS[md] * DASHA_YEARS[ad] / 120, year_days)
                ads.append({"lord": ad, "start": a_start, "end": a_end})
                a_start = a_end
            entry["antardashas"] = ads
        out.append(entry)
        md_start, i = md_end, i + 1
    return {"birth_nakshatra_lord": lord, "balance_years": frac_left * DASHA_YEARS[lord],
            "mahadashas": out}


def age_at(birth_dt, dt, year_days=DEFAULT_YEAR_DAYS):
    return (dt - birth_dt).total_seconds() / 86400 / year_days


def fmt_date(dt):
    return dt.strftime("%Y-%m-%d")
