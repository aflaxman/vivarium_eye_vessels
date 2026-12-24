"""thin_places.py EYE:X:Y:SIDE [...]: where the intermediate bed thins out, in what a field saves: what is asked, what its lines were laid to hold with the noise of their distances, and what the network
has, by classes of what is asked; of the lines alone (role 7) and of all pieces of the bed; and the same with the lines as lay gives them, before anything is removed or added."""

import sys

import numpy as np
from common import clock, eye, plan_of

from vivarium_eye_vessels.retina import capillaries, lines, tissue

for word in sys.argv[1:]:
    seed, x, y, side = word.split(":")
    seed, x, y, side = int(seed), float(x), float(y), float(side)
    state, table = eye(seed)
    build = capillaries._built(state, table, (x, y), side, plan=plan_of(seed))
    x0, x1, y0, y1 = build.saved
    cell = 0.05
    i, j = int(round((x1 - x0) / cell)), int(round((y1 - y0) / cell))
    gx, gy = np.meshgrid(x0 + cell * (np.arange(i) + 0.5), y0 + cell * (np.arange(j) + 0.5), indexing="ij")
    asked = build.fields.length(2, gx, gy)
    rule = capillaries._line_rule(build.params, 2)
    key = tissue.hash_u64(build.key, tissue.STREAMS["bed"], 2)
    patch = lines._noise(key, "line_patch", rule.uneven_lengths, gx, gy)
    uneven = asked * np.exp(-rule.uneven * patch)

    def laid(px, py, long):
        held, _, _ = np.histogram2d(px, py, bins=(i, j), range=((x0, x1), (y0, y1)), weights=long)
        return held / cell**2

    nodes, segments = build.result[0], build.result[1]
    a, b, bed, role = (segments[c].to_numpy() for c in ("a", "b", "bed", "role"))
    at = nodes[["x", "y"]].to_numpy()
    middle, long = 0.5 * (at[a] + at[b]), np.hypot(*(at[a] - at[b]).T)
    of = {f"role {r}": (bed == 2) & (role == r) for r in np.unique(role[bed == 2]).tolist()}
    maps = {name: laid(*middle[some].T, long[some]) for name, some in of.items()}
    grown = build.beds[2].bed
    mx, my = (0.5 * (v[grown.a] + v[grown.b]) for v in (grown.x, grown.y))
    maps["as laid"] = laid(mx, my, np.hypot(grown.x[grown.a] - grown.x[grown.b], grown.y[grown.a] - grown.y[grown.b]))
    print(clock(), word, "lines apart at the most", rule.between[1], "amount", rule.amount, {k: v for k, v in grown.counts.items() if k in ("strands", "left_out", "pieces_kept", "ends_in_the_open", "tied_to_others")})
    for low, high in ((0, 3), (3, 3.3), (3.3, 4), (4, 5), (5, 6), (6, 8.5), (8.5, 20)):
        here = (asked >= low) & (asked < high)
        if here.sum() > 50:
            print(f"   asked {low} to {high}: {asked[here].mean():.2f}, with the noise {uneven[here].mean():.2f}, on {here.sum() * cell**2:.2f} mm^2; " + ", ".join(f"{name} {held[here].mean():.2f}" for name, held in maps.items()), flush=True)
