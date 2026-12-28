"""near_711.py DOC: which rows of the table of 7.11 are not near by the rule of 7.1 on the eyes of the fit and on the twelve others, which are near by a tenth of the median alone, and which by the wide spread alone"""
import math, re, sys
from pathlib import Path
text = Path(sys.argv[1]).read_text(encoding="utf-8"); part = text[text.index("### 7.11"):]; part = part[:part.index("**What is not near.**")]
rows, key = [], None
for line in part.split("\n"):
    if not line.startswith("| ") or line.startswith("|---") or "What is read" in line: continue
    c = [x.strip() for x in line.strip("|").split("|")]
    if c[0]:
        m = re.search(r"\(`(\w[\w.]*)`\)", c[0]); key = m.group(1) if m else "QUOTIENT"
    n = [float("nan") if x == "-" else float(x) for x in c[2:7]]; rows.append((key, c[1], *n))
print(len(rows), "rows")
for which, col in (("fit", 2), ("twelve others", 3)):
    print("==", which)
    for r in rows:
        v, real, s = r[col], r[4], r[6]; off, tenth = abs(v - real), 0.1 * abs(real)
        d = f"{(v - real) / s:+.2f} sd" if s and not math.isnan(s) else "no spread"
        if math.isnan(s):
            if off > tenth + 1e-12: print(f"  ?  {r[0]:30}{r[1]:13} {v} for {real}: more than a tenth, no spread known")
        elif off > max(tenth, 2 * s): print(f"  NOT NEAR {r[0]:30}{r[1]:13} {v} for {real} ({d})")
        elif off > 2 * s: print(f"  by a tenth alone {r[0]:30}{r[1]:13} {v} for {real} ({d})")
        elif s and off > 1.75 * s: print(f"  at the border {r[0]:30}{r[1]:13} {v} for {real} ({d})")
