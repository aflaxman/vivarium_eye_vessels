"""Print context windows around regex matches in a text file. Usage: ctx.py FILE WIDTH PATTERN [PATTERN...]"""
import re
import sys

import os
MAXN = int(os.environ.get("MAXN", "4"))
path, width = sys.argv[1], int(sys.argv[2])
text = open(path, encoding="utf-8", errors="replace").read()
for pat in sys.argv[3:]:
    print(f"=== /{pat}/")
    last_end = -1
    n = 0
    for m in re.finditer(pat, text, flags=re.I):
        if m.start() < last_end:
            continue
        a, b = max(0, m.start() - width), min(len(text), m.end() + width)
        last_end = b
        n += 1
        print(f"[{m.start()}] ..." + text[a:b].replace("\n", " // ") + "...")
        if n >= MAXN:
            print("(more matches omitted)")
            break
    if n == 0:
        print("(no match)")
