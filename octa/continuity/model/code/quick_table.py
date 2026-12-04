"""A table of chosen targets: real beside chosen variants (medians over the networks that have every variant).
    python quick_table.py DEVICE SLAB VARIANT ... [eyes=6001,6002]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tables_m as tm
args = [a for a in sys.argv[1:] if "=" not in a]
opts = dict(a.split("=") for a in sys.argv[1:] if "=" in a)
device, slab, variants = args[0], args[1], args[2:]
eyes = tuple(opts["eyes"].split(",")) if "eyes" in opts else None
cols = tm.columns(device, slab, variants=variants, eyes=eyes)
reals = [k for k in cols if k not in variants]
have = [v for v in variants if v in cols]
nets = set.intersection(*[{r["net"] for r in cols[v]} for v in have]) if have else set()
print(f"{device} {slab}; networks with every variant: {sorted(nets)}")
print("| quantity | " + " | ".join(reals) + " | " + " | ".join(have) + " |")
print("|---|" + "---|" * (len(reals) + len(have)))
for target, label, key, digits in tm.TARGETS:
    cells = []
    for name in reals:
        s = tm.ct.stats([tm.value(r, key) for r in cols[name]])
        cells.append(f"{s['median']:.{digits}f} ({s['sd']:.{digits}f})" if s["n"] else "-")
    for v in have:
        s = tm.ct.stats([tm.value(r, key) for r in cols[v] if r["net"] in nets])
        cells.append(f"{s['median']:.{digits}f}" if s["n"] else "-")
    print(f"| {label} | " + " | ".join(cells) + " |")
