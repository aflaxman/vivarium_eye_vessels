"""pocket.py: why the label of the small field leaves out a strand that lies inside it."""
import pickle

import numpy as np

from vivarium_eye_vessels.retina import beds

with open("/dev/shm/pull_g/builds/small_patch.pkl", "rb") as file:
    build = pickle.load(file)
nodes, segments, meta, _ = build.result
label = np.array(meta["avascular_zone"]["outline_mm"])
x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
near = np.hypot(x, y) < 0.95
ok = near[a] & near[b]
rx, ry, ra, rb, part, made = beds.resolve_crossings(x, y, a[ok], b[ok], float(np.hypot(x[a] - x[b], y[a] - y[b])[ok].max()), 8)
way, pieces = beds.way_about_the_origin(rx, ry, ra, rb)
print("made", made, "way", len(way), "label", len(label), np.abs(np.column_stack([rx[way], ry[way]]) - label).max() if len(way) == len(label) else None)
box = (0.325, 0.41, 0.335, 0.40)
inside = lambda p, q: (p > box[0]) & (p < box[1]) & (q > box[2]) & (q < box[3])
on_way = np.zeros(len(rx), bool)
on_way[way] = True
number = np.flatnonzero(inside(rx[ra], ry[ra]) & inside(rx[rb], ry[rb]))
orig = np.flatnonzero(ok)
for k in number:
    s = orig[part[k]]
    print(f"{ra[k]:6d}{'*' if on_way[ra[k]] else ' '}({rx[ra[k]]:.4f},{ry[ra[k]]:.4f}) - {rb[k]:6d}{'*' if on_way[rb[k]] else ' '}({rx[rb[k]]:.4f},{ry[rb[k]]:.4f}) role {segments['role'].iloc[s]} bed {segments['bed'].iloc[s]} kind {segments['kind'].iloc[s]} strand {str(segments['strand'].iloc[s])[:6]} um {2000 * segments['radius'].iloc[s]:.1f} depth {nodes['depth'].iloc[a[s]]*1000:.0f}-{nodes['depth'].iloc[b[s]]*1000:.0f}")
# the border of the face
tail, head, following, count, face = beds._faces(rx, ry, ra, rb)
w = list(way)
i0 = [k for k in range(len(w)) if inside(rx[w[k]], ry[w[k]])]
print("way here:", [(int(w[k]), round(float(rx[w[k]]), 4), round(float(ry[w[k]]), 4)) for k in i0])
