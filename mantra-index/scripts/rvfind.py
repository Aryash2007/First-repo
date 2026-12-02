"""Find Rigveda verses whose text starts with / contains a pratika. Usage: python3 rvfind.py 'apo hi stha' [...]"""
import json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import DATA

def flat(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z]", "", s)

ROWS = [json.loads(l) for l in open(os.path.join(DATA, "work/rv.jsonl"), encoding="utf-8")]
IDX = [(r["loc"], flat(r["key"]), r["deity"]) for r in ROWS]

def find(q, mode="start", limit=8):
    f = flat(q)
    hits = [(loc, d) for loc, k, d in IDX if (k.startswith(f) if mode == "start" else f in k)]
    return hits[:limit]

if __name__ == "__main__":
    for q in sys.argv[1:]:
        h = find(q) or find(q, "any")
        print(q, "->", h)
