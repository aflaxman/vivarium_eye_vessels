"""Which elementary functions of numpy give other last digits on its other code paths?
Run once per code path; the arrays are compared by the second call (argument: compare)."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
out = HERE / "units" / "logs" / "sin"
rng = np.random.default_rng(7)
x, y = rng.uniform(-3, 3, 200000), rng.uniform(-3, 3, 200000)
arg = x * 127.1 + y * 311.7 + 9.0 * 74.7
values = dict(
    sin=np.sin(arg), cos=np.cos(arg), exp=np.exp(x), log=np.log(np.abs(x) + 1e-3), hypot=np.hypot(x, y), arctan2=np.arctan2(y, x), sqrt=np.sqrt(np.abs(x)),
    hash01=np.mod(np.sin(arg) * 43758.5453123, 1.0),
)
if sys.argv[1] != "compare":
    np.savez(out / f"{sys.argv[1]}.npz", **values)
else:
    a, b = np.load(out / "avx512.npz"), np.load(out / "avx2.npz")
    for k in values:
        d = np.abs(a[k] - b[k])
        print(f"{k:8s} values that differ: {int((d > 0).sum()):6d} of {len(d)}   largest difference {d.max():.3e}")
    h = np.abs(a["hash01"] - b["hash01"])
    h = np.minimum(h, 1 - h)
    print("hash01: values that differ", int((h > 0).sum()), "largest (circular)", f"{h.max():.3e}", "decisions 'hash < 0.5' that flip:", int(((a["hash01"] < 0.5) != (b["hash01"] < 0.5)).sum()))
