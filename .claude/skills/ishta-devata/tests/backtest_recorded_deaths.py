"""Back-test: run the longevity methods on charts printed in the books, against recorded deaths.

Birth data are taken from the books (Crux of Vedic Astrology charts 8/9/89/91/92/99/100/101;
Bhavartha Ratnakara Hindi ed. for B. V. Raman). Death dates are well-documented historical facts.
This measures the METHODS, not the code: the code is checked separately against the books'
worked examples (test_ayurdaya_book_examples.py).

Run: python3 tests/backtest_recorded_deaths.py
"""
import os
import sys
from datetime import datetime
from types import SimpleNamespace

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import dasha as D  # noqa: E402
import longevity as L  # noqa: E402

CASES = [
    # name, date, time, lat, lon, tz, death date, source of birth data
    ("Swami Vivekananda", "1863-01-12", "06:33", 22.667, 88.5, "LMT", "1902-07-04", "Crux ch.8"),
    ("Sri Ramakrishna", "1836-02-18", "06:44", 21.883, 87.733, "LMT", "1886-08-16", "Crux ch.101"),
    ("Sri Sarada Devi", "1853-12-22", "19:15", 23.233, 87.117, "LMT", "1920-07-21", "Crux ch.100"),
    ("A.C. Bhaktivedanta Swami", "1896-09-01", "15:24", 22.533, 88.367, "LMT", "1977-11-14",
     "Crux ch.99 (Rath's rectified time)"),
    ("Indira Gandhi", "1917-11-19", "23:03", 25.467, 81.867, "Asia/Kolkata", "1984-10-31", "Crux ch.90"),
    ("Rajiv Gandhi", "1944-08-20", "07:11:40", 18.967, 72.833, "Asia/Kolkata", "1991-05-21", "Crux ch.89"),
    ("Princess Diana (book's time)", "1961-07-01", "14:10", 52.833, 0.5, "Europe/London", "1997-08-31",
     "Crux ch.91"),
    ("B. V. Raman", "1912-08-04", "19:23", 12.967, 77.583, "LMT", "1998-12-20",
     "Bhavartha Ratnakara (Hindi ed.)"),
]


def actual_class(age):
    return "short" if age < 32 else "medium" if age < 64 else "long"


def main():
    rows = []
    for name, d, t, lat, lon, tz, death, src in CASES:
        args = SimpleNamespace(date=d, time=t, lat=lat, lon=lon, tz=tz, place=None,
                               ayanamsa="lahiri", node="mean")
        r = L.run(args)
        fmt = "%Y-%m-%d %H:%M:%S" if t.count(":") == 2 else "%Y-%m-%d %H:%M"
        birth = datetime.strptime(f"{d} {t}", fmt)
        dd = datetime.strptime(death, "%Y-%m-%d")
        age = D.age_at(birth, dd)
        spans = {f"{b}:{m}": v["savana_years"] * L.A.SAVANA_TO_SAURA_BPHS
                 for b, ms in r["results"].items() for m, v in ms.items()}
        chosen = r["parashari_span"]
        pr = r["prediction"]
        pred_hit = bool(pr and pr["start"] <= dd <= pr["end"])
        pred_err = None
        if pr:
            mid = pr["start"] + (pr["end"] - pr["start"]) / 2
            pred_err = (mid - dd).days / 365.25
        in_risk = any(x["start"] <= dd <= x["end"] for x in r["risk_periods"])
        lo, hi = L.CLASS_WINDOWS[r["life_class"]]
        cover = sum(min(D.age_at(birth, x["end"]), hi) - max(D.age_at(birth, x["start"]), lo)
                    for x in r["risk_periods"]) / (hi - lo)
        sh = r["shoola"]["indicated"]
        ni = r["shoola"]["niryana_indicated"]
        shoola_hit = bool(sh and sh["start"] <= dd <= sh["end"]) or (ni["start"] <= dd <= ni["end"])
        rows.append((name, age, actual_class(age), r["life_class"], r["parashari_class"], chosen,
                     min(abs(v - age) for v in spans.values()), pred_hit, pred_err, in_risk,
                     cover, shoola_hit, src))
    print(f"{'Person':30s} {'died':>5s} {'actual':7s} {'3-pair':7s} {'Parash':7s} {'span':>6s} "
          f"{'best':>5s} {'pred?':5s} {'pred-err':>8s} {'risk?':5s} {'cover':>5s} {'shoola?':7s}")
    for (name, age, ac, pc, prc, chosen, best, ph, pe, ir, cov, sh, src) in rows:
        print(f"{name:30s} {age:5.1f} {ac:7s} {pc:7s} {prc:7s} {chosen:6.1f} {best:5.1f} "
              f"{'YES' if ph else 'no':5s} {pe if pe is None else round(pe, 1):>8} "
              f"{'YES' if ir else 'no':5s} {cov:5.0%} {'YES' if sh else 'no':7s}")
    n = len(rows)
    print()
    print(f"Life class right (three pairs): {sum(r[2] == r[3] for r in rows)}/{n}; "
          f"(strength-chosen Parashari span): {sum(r[2] == r[4] for r in rows)}/{n}")
    print(f"Single predicted antardasha contains the death: {sum(r[7] for r in rows)}/{n}")
    print(f"Death inside any flagged danger period: {sum(r[9] for r in rows)}/{n} "
          f"(flagged periods cover on average {sum(r[10] for r in rows) / n:.0%} of the window)")
    print(f"Death inside an indicated Jaimini Shoola dasha (Rudra or Niryana): {sum(r[11] for r in rows)}/{n}")
    print("Mean error of the strength-chosen Parashari span: "
          f"{sum(abs(r[5] - r[1]) for r in rows) / n:.1f} years")


if __name__ == "__main__":
    main()
