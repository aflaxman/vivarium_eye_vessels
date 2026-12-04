import time, numpy as np
import assemble as A
from plan import eye_plan
plan = eye_plan(2001)
pts = plan["state"]["pts"]
print("sites", len(pts), "x", pts[:, 0].min().round(2), pts[:, 0].max().round(2), "y", pts[:, 1].min().round(2), pts[:, 1].max().round(2))
print("disc", plan["traits"]["disc"], plan["traits"]["disc_radius"], "drawn x", plan["x"].min().round(2), plan["x"].max().round(2))
print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in plan["traits"].items() if k not in ("engine_faz",)})
for c in [(-8.0, 0.0), (-10.0, 0.0), (0.0, 8.5), (0.0, -7.0), (10.0, 0.0)]:
    t = time.time()
    res = A.make(2001, c, 0.6, 0.4)
    seg, nodes = res["segments"], res["nodes"]
    x = nodes["x"].to_numpy(); y = nodes["y"].to_numpy(); z = nodes["depth"].to_numpy()
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    L = np.sqrt((x[a]-x[b])**2 + (y[a]-y[b])**2 + (z[a]-z[b])**2)
    mx, my = 0.5*(x[a]+x[b]), 0.5*(y[a]+y[b])
    ins = (abs(mx-c[0]) < 0.3) & (abs(my-c[1]) < 0.3)
    print(c, "s", round(time.time()-t, 2), "units", len(res["out"]["units"]), "L/A by bed", [round(L[ins & (seg["bed"].to_numpy()==k)].sum()/0.36, 1) for k in range(5)], "unsolved", len(res["meta"]["unsolved_units"]))
