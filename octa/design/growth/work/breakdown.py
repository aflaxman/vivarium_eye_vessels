import sys
import numpy as np, pandas as pd
import interchange as ix
prefix = sys.argv[1]
nodes, seg, meta = ix.load(prefix)
x, y, d = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
L = np.sqrt((x[a]-x[b])**2 + (y[a]-y[b])**2 + (d[a]-d[b])**2)
cx, cy = meta["field"]["centre"]; side = meta["field"]["side"]
mx, my = 0.5*(x[a]+x[b]), 0.5*(y[a]+y[b])
inside = (np.abs(mx-cx) < side/2) & (np.abs(my-cy) < side/2)
seg = seg.assign(L=L, D=2000*seg["radius"])[inside]
area = side**2
print("length per area (mm/mm2) by role and kind")
print((seg.groupby(["role", "bed", "kind"])["L"].sum()/area).round(2).to_string())
tree = seg[seg["role"] == 0]
bins = [0, 8, 10, 12, 15, 20, 30, 50, 200]
print("tree vessels by lumen diameter (um): mm/mm2")
print((tree.groupby([pd.cut(tree["D"], bins), "kind"], observed=True)["L"].sum()/area).round(2).to_string())
own = seg[seg["role"].isin([2, 3, 4, 5, 7])]
print("bed vessels (mesh, ring, stubs, links, radial) by lumen diameter: mm/mm2")
print((own.groupby([pd.cut(own["D"], [0, 5, 6, 7, 8, 10, 12, 15, 20]), "bed"], observed=True)["L"].sum()/area).round(2).unstack().to_string())
print("traits", meta["bed_traits"], meta["anat"].get("eye", {}).get("caliber"))
