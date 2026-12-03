"""Polite sequential crawler for Sanskrit Wikisource: follows the {{header}} 'next' link.
Usage: python3 crawl_ws.py <outdir-name> <start title> [max_pages] [stop_regex]
Saves raw wikitext as NNNNN.txt plus index.tsv (n, title)."""
import os
import re
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import CORPUS, fetch, read  # noqa: E402

API = "https://" + os.environ.get("WS_HOST", "sa.wikisource.org") + "/w/index.php?title={}&action=raw"


def get(title, dest):
    for attempt in range(6):
        p = fetch(API.format(urllib.parse.quote(title.replace(" ", "_"))), dest, min_interval=2.5, force=False)
        if p:
            t = read(p)
            if t.lstrip().startswith("<!DOCTYPE") or "too many requests" in t.lower():
                os.remove(p)
                time.sleep(60 * (attempt + 1))
                continue
            m = re.match(r"\s*#\S+\s*\[\[([^\]|#]+)", t, re.I)
            if m:
                os.remove(p)
                title = m.group(1).strip()
                continue
            return p, title
        return None, title   # fetch() already retried transient errors; 404/403 are final
    return None, title


def main_list():
    """python3 crawl_ws.py --list <outdir-name> <titles.txt>  (one 'key<TAB>title' per line)"""
    outdir = os.path.join(CORPUS, os.environ.get("WS_DIR", "wikisource_sa"), sys.argv[2])
    os.makedirs(outdir, exist_ok=True)
    done = 0
    for line in open(sys.argv[3], encoding="utf-8"):
        if not line.strip():
            continue
        key, title = line.rstrip("\n").split("\t")
        dest = os.path.join(outdir, key + ".txt")
        if os.path.exists(dest):
            continue
        p, final = get(title, dest)
        if not p:
            print("FAILED", key, title, flush=True)
            continue
        done += 1
        if done % 50 == 0:
            print(done, key, flush=True)
    print("done", done, flush=True)


def main():
    if sys.argv[1] == "--list":
        return main_list()
    outdir = os.path.join(CORPUS, "wikisource_sa", sys.argv[1])
    title = sys.argv[2]
    maxp = int(sys.argv[3]) if len(sys.argv) > 3 else 100000
    stop = re.compile(sys.argv[4]) if len(sys.argv) > 4 else None
    os.makedirs(outdir, exist_ok=True)
    idx = open(os.path.join(outdir, "index.tsv"), "a", encoding="utf-8")
    n = len(open(os.path.join(outdir, "index.tsv"), encoding="utf-8").read().splitlines())
    seen = set()
    if n:
        last = open(os.path.join(outdir, "index.tsv"), encoding="utf-8").read().splitlines()[-1].split("\t")
        lastp = os.path.join(outdir, f"{int(last[0]):05d}.txt")
        m = re.search(r"\|\s*next\s*=\s*\[\[([^\]|]+)", read(lastp))
        if not m:
            print("finished already"); return
        title = m.group(1).strip()
    while n < maxp and title and title not in seen:
        seen.add(title)
        dest = os.path.join(outdir, f"{n + 1:05d}.txt")
        p, title = get(title, dest)
        if not p:
            print("FAILED", title, flush=True); break
        n += 1
        idx.write(f"{n}\t{title}\n"); idx.flush()
        t = read(p)
        m = re.search(r"\|\s*next\s*=\s*\[\[([^\]|]+)", t)
        title = m.group(1).strip() if m else None
        if n % 25 == 0:
            print(n, title, flush=True)
        if stop and title and stop.search(title):
            break
    print("done", n, "last next:", title, flush=True)


if __name__ == "__main__":
    main()
