import numpy as np
import interchange as ix
for prefix in ("n6001_3", "n6001_6"):
    nodes, seg, meta = ix.load(prefix)
    x, y, z = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    near = (np.hypot(mx - 1.007, my + 0.862) < 0.035)
    s = seg[near].assign(mx=mx[near].round(4), my=my[near].round(4), za=(1e3 * z[a[near]]).round(1), zb=(1e3 * z[b[near]]).round(1), d=(2e3 * seg["radius"][near]).round(1))
    print(prefix)
    print(s.groupby(["bed", "role", "kind", "link"]).agg(n=("mx", "size"), mx=("mx", "mean"), my=("my", "mean"), za=("za", "min"), zb=("zb", "max"), d=("d", "mean")).round(3).to_string())
