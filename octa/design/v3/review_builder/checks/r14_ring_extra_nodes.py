"""Why has the closed chain of the ring more pieces in the files than the rule lays nodes (240 against 211 in eye
6001)? Either the courses cut laid pieces that are longer than 12.5 um (then the extra nodes are middles, and every
piece of the role is a fixed capillary of the chain or half of one), or growth put pieces of its own into the chain
(a junction that was split), which only step 9h could have given the role of the ring. The answer decides whether
"9h is not run in the superficial bed" would change a label in the reference eyes.

Read from the delivered networks: the directions of the ring's nodes against the directions of the laid nodes,
theta_k = -pi + 2 pi (k + 0.5) / n (3.2, step 4), and the lengths of its pieces."""
import json

import numpy as np
import pandas as pd

NET = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/networks"
for seed in range(6001, 6009):
    prefix = f"{NET}/eye{seed}_3mm_fovea"
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    seg = pd.read_parquet(prefix + "_segments.parquet", columns=["a", "b", "role", "radius"])
    meta = json.load(open(prefix + ".json"))
    a, b, role = seg["a"].to_numpy(), seg["b"].to_numpy(), seg["role"].to_numpy()
    x, y, z = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
    outline = np.array(meta["avascular_zone_outline_mm"])
    order = np.argsort(np.arctan2(outline[:, 1], outline[:, 0]))
    outline = outline[order]
    line_angle, line_radius = np.arctan2(outline[:, 1], outline[:, 0]), np.hypot(*outline.T)
    perimeter = np.hypot(*(outline - np.roll(outline, 1, axis=0)).T).sum()
    n = max(24, int(round(perimeter / 0.010)))
    ring = np.flatnonzero(role == 4)
    out = lambda i: 1e3 * (np.hypot(x[i], y[i]) - np.interp(np.arctan2(y[i], x[i]), line_angle, line_radius, period=2 * np.pi))
    near = ring[(np.abs(out(a[ring])) <= 6.0) & (np.abs(out(b[ring])) <= 6.0)]  # the chain without the strays of small zones
    on = np.unique(np.r_[a[near], b[near]])
    # the number of a laid node that lies in the direction of each node of the chain, as a fraction
    k = (np.arctan2(y[on], x[on]) + np.pi) / (2 * np.pi) * n - 0.5
    off = np.abs(k - np.round(k))  # 0 at a laid node, 0.5 midway between two
    length = 1e3 * np.sqrt((x[a[near]] - x[b[near]]) ** 2 + (y[a[near]] - y[b[near]]) ** 2 + (z[a[near]] - z[b[near]]) ** 2)
    laid = int((off < 0.25).sum())
    slots = len(np.unique(np.round(k[off < 0.25]).astype(int) % n))
    degree = np.bincount(np.r_[a, b], minlength=len(nodes))
    between = on[off >= 0.25]
    print(f"eye {seed}: laid by rule {n}; pieces of the chain {len(near)}, its nodes {len(on)}: in the direction of a laid node {laid} "
          f"(distinct laid nodes {slots}), between two {len(between)} (of these with two pieces in the whole network: {int((degree[between] == 2).sum())}); "
          f"lengths um: least {length.min():.2f}, under 4 um: {int((length < 4).sum())}, 4 to 8: {int(((length >= 4) & (length < 8)).sum())}, "
          f"8 to 12.5: {int(((length >= 8) & (length < 12.5)).sum())}, longer: {int((length >= 12.5).sum())}")
