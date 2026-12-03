"""pch.py KEY ch [ch ...] -> verse count, first/last ref, phala verses"""
import sys
import purana_parse as pp, phala
key = sys.argv[1]
vs = pp.load(key)
for ch in sys.argv[2:]:
    c = [v for v in vs if v["ch"] == ch]
    if not c:
        print(ch, "-- none"); continue
    ph = [v["v"] for v in c if phala.is_phala(v["text"])]
    print(f"{key} {ch}: n={len(c)} {c[0]['v']}..{c[-1]['v']} phala={','.join(ph[:14])} | {c[0]['text'][:50]} || {c[-1]['text'][:50]}")
