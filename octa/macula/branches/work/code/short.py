"""Print a table of the harness with short cells: python short.py TABLE.md [only-sections-containing]"""
import sys
t = open(sys.argv[1]).read()
want = sys.argv[2:] 
show = True
for line in t.splitlines():
    if line.startswith("###"):
        show = (not want) or any(w.lower() in line.lower() for w in want)
        if show: print(line[:120])
    elif show and line.startswith("|") and not line.startswith("|---"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        cells[0] = cells[0][:52]
        if len(cells) > 1: cells[1] = cells[1][:40]
        print(" | ".join(cells))
