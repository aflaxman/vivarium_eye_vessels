"""The tips of drawn vessels with nothing at them in a network that holds the nerve head: where they lie and how wide they are.
A tip is a node with one piece, that piece drawn, no cut end. Given per tip: distance from the centre of the disc in disc
radii, the lumen (um), artery or vein; and whether it is a ROOT of the eye's node table or an end at the cup (inside 0.55
disc radii, where no bed is by rule 2.2).   python jw_tips.py PREFIX OUT.json"""
import json, sys
from pathlib import Path
import numpy as np
import jm_bed as B
net = B.load(sys.argv[1]); meta = net["meta"]
x, y, a, b, role, kind, radius = (net[k] for k in ("x", "y", "a", "b", "role", "kind", "radius"))
n = len(x); cx, cy = meta["field"]["centre"]; half = meta["field"]["side"] / 2; margin = meta["field"]["margin"]
disc = np.asarray(meta["anat"]["disc"], float); dr = float(meta["anat"]["disc_radius"]); cup = float(meta["anat"].get("cup_radius", 0.0))
deg = np.bincount(np.r_[a, b], minlength=n)
edge = np.minimum(half + margin - np.abs(x - cx), half + margin - np.abs(y - cy))
piece = np.full(n, -1); piece[a] = np.arange(len(a)); piece[b] = np.arange(len(a))
tip = np.flatnonzero((deg == 1) & (edge > 0.025) & (role[piece] == 0) & (np.abs(x - cx) <= half) & (np.abs(y - cy) <= half))
rr = np.hypot(x[tip] - disc[0], y[tip] - disc[1]) / dr
lum = 2e3 * radius[piece[tip]]
rows = sorted(zip(rr.round(3).tolist(), lum.round(1).tolist(), kind[piece[tip]].tolist()))
res = dict(prefix=sys.argv[1], disc_radius_mm=dr, cup_radius_over_disc_radius=cup / dr if dr else None, bare_tips_in_the_field_proper=int(len(tip)),
           inside_0_55_disc_radii=int((rr < 0.55).sum()), between_0_55_and_1_0=int(((rr >= 0.55) & (rr <= 1.0)).sum()), beyond_the_head=int((rr > 1.0).sum()),
           wider_than_40_um=int((lum > 40).sum()), tips_by_distance_lumen_kind=rows)
Path(sys.argv[2]).parent.mkdir(parents=True, exist_ok=True); Path(sys.argv[2]).write_text(json.dumps(res, indent=1) + "\n")
print(Path(sys.argv[1]).name, {k: v for k, v in res.items() if k not in ("prefix", "tips_by_distance_lumen_kind")}, "| (radii, lumen um, kind):", rows)
