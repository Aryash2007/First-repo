import sys, purana_parse as pp
key=sys.argv[1]; vs=pp.load(key)
for spec in sys.argv[2:]:
    ch, a, b = spec.rsplit(":",2) if spec.count(":")==2 else (spec, "1", "999")
    for v in vs:
        if v["ch"]==ch and a<= v["v"] and v["v"].isdigit() and int(a)<=int(v["v"])<=int(b):
            print(v["ref"], v["text"][:75])
    print("--")
