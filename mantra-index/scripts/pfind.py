"""pfind.py KEY 'regex' [max] -> refs + text (for locating passages while annotating)"""
import re, sys
import purana_parse as pp
key, rx = sys.argv[1], re.compile(sys.argv[2])
mx = int(sys.argv[3]) if len(sys.argv) > 3 else 8
n = 0
for v in pp.load(key):
    if rx.search(v["text"]):
        print(v["ref"], "|", v["text"][:120]); n += 1
        if n >= mx: break
