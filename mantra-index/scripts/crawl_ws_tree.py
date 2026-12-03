"""Recursively fetch Wikisource subpages from index pages (follow [[...]] links until pages contain <poem>)."""
import os, re, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, read
from crawl_ws import get

def links(t, parent):
    out = []
    for m in re.finditer(r"\[\[([^\]|#]+)(?:\|[^\]]*)?\]\]", t):
        L = m.group(1).strip()
        if L.startswith(("File:", "चित्रम्:", "वर्गः:", "Category:", "w:", "wikipedia:")):
            continue
        out.append(parent + L if L.startswith("/") else L)
    return out

def main(outname, roots, maxdepth=3):
    outdir = os.path.join(CORPUS, "wikisource_sa", outname)
    os.makedirs(outdir, exist_ok=True)
    idx = open(os.path.join(outdir, "index.tsv"), "a", encoding="utf-8")
    seen = set()
    stack = [(r, 0) for r in roots]
    n = 0
    while stack:
        title, d = stack.pop(0)
        if title in seen:
            continue
        seen.add(title)
        n += 1
        dest = os.path.join(outdir, f"{n:04d}.txt")
        p, final = get(title, dest)
        if not p:
            print("FAILED", title, flush=True); continue
        idx.write(f"{n:04d}\t{final}\n"); idx.flush()
        t = read(p)
        if "<poem>" not in t and d < maxdepth:
            for L in links(t, final):
                flt = os.environ.get("TREE_FILTER", "सामवेद")
                if L not in seen and (re.search(flt, L) or re.match(r"^\d", L) or L.startswith(final)):
                    stack.append((L, d + 1))
    print("done", n, flush=True)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
