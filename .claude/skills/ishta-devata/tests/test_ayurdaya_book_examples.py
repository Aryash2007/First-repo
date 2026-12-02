"""Unit tests: reproduce the worked examples printed in the books.

Run: python3 -m pytest tests/ -q   (or: python3 tests/test_ayurdaya_book_examples.py)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import ayurdaya as A  # noqa: E402


def dms(sign, d, m, s=0):
    return sign * 30 + d + m / 60 + s / 3600


# BPHS ch.43, R. Santhanam's worked Pindayu example (bphs1.txt l.29925-30377):
# male born 21-5-1944, 19h 01m 15s (war time), 13N40 79E20, Lahiri 23-4-12.
SANTHANAM = {
    "Sun": dms(1, 7, 12, 18), "Moon": dms(0, 27, 35, 46), "Mars": dms(3, 6, 18, 46),
    "Mercury": dms(0, 14, 54, 13), "Jupiter": dms(3, 26, 7, 13), "Venus": dms(0, 27, 17, 50),
    "Saturn": dms(2, 3, 9, 41),
}
SANTHANAM_ASC = dms(7, 0, 48, 34)
# Bhava starting points printed in the book (Sripati), bhava 1 first.
SANTHANAM_BHAVAS = [dms(6, 15, 48, 15), dms(7, 15, 48, 15), dms(8, 15, 47, 39),
                    dms(9, 15, 47, 2), dms(10, 15, 47, 1), dms(11, 15, 47, 38),
                    dms(0, 15, 48, 15), dms(1, 15, 48, 15), dms(2, 15, 47, 38),
                    dms(3, 15, 47, 1), dms(4, 15, 47, 1), dms(5, 15, 47, 38)]
# The book's strength judgements: Sun strongest of the 7th-bhava planets; Navamsa-Lagna lord
# (Moon) stronger than Lagna lord (Mars).
SANTHANAM_STRENGTH = {"Sun": 9, "Moon": 8, "Venus": 7, "Mars": 6, "Jupiter": 5, "Mercury": 4,
                      "Saturn": 3}
BOOK_BASIC = {"Sun": 17.5642, "Moon": 24.6247, "Mars": 8.4036, "Mercury": 6.9968,
              "Jupiter": 14.1200, "Venus": 19.2327, "Saturn": 12.3979}
BOOK_NET = {"Sun": 11.7095, "Moon": 12.3124, "Mars": 6.4564, "Mercury": 6.9968,
            "Jupiter": 12.1886, "Venus": 19.2327, "Saturn": 10.1110, "Lagna": 3.2428}


def santhanam_ctx():
    return A.Ctx(SANTHANAM, {}, SANTHANAM_ASC, SANTHANAM_BHAVAS, SANTHANAM_STRENGTH)


def test_bphs_pindayu_basic_contributions():
    ctx = santhanam_ctx()
    for p, want in BOOK_BASIC.items():
        got = A.proportional_years(A.PINDA_YEARS[p], p, ctx.lon[p])
        assert abs(got - want) < 0.00051, (p, got, want)


def test_bphs_pindayu_full_example():
    res = A.pindayu(santhanam_ctx(), "BPHS", lagna_navamsa=True)
    rows = {r["body"]: r for r in res["rows"]}
    for p, want in BOOK_NET.items():
        assert abs(rows[p]["net"] - want) < 0.003, (p, rows[p]["net"], want, rows[p]["reductions"])
    assert abs(res["savana_years"] - 82.2502) < 0.01, res["savana_years"]
    assert abs(res["savana_years"] * A.SAVANA_TO_SAURA_BPHS - 81.06) < 0.02


def test_bphs_three_pair_example():
    # Santhanam: Hora Lagna Taurus 20-32-12; two pairs short -> 36 basic; his arithmetic 31.18.
    res = A.three_pairs(santhanam_ctx(), dms(1, 20, 32, 12))
    assert [p["class"] for p in res["pairs"]] == ["long", "short", "short"], res["pairs"]
    assert res["class"] == "short" and res["agreeing_pairs"] == 2 and res["basic_years"] == 36


def test_jivasharma_coded_constant():
    # BJ VII.9: 17y 1m 22d 8gh 34p = 1/7 of 120y 5d (verse in word-numerals).
    assert A.ymd(A.JIVASHARMA_YEARS).startswith("17y 1m 22d")


def test_nisarga_years_sanskrit_reading():
    # JP 5.2 'kha-banah' = 50 for Saturn (the English '30' is a misprint).
    assert A.NISARGA_YEARS["Saturn"] == 50 and sum(A.NISARGA_YEARS.values()) == 120


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            try:
                fn()
                print("PASS", name)
            except AssertionError as e:
                print("FAIL", name, e)
