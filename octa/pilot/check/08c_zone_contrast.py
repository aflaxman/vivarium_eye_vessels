"""Check 2, deep sets: can the avascular zone be seen in a deep picture at all?

    EVAL_PY -I -B 08c_zone_contrast.py

The deep label is a ring round the zone, so a network can only place it where the picture shows the
zone. Per picture with a label (simulated deep sets; the 25 ROSE-1 deep training pictures through the
harness's loader, numbers only): the ring is found from the label as in 04b_ring_cover.py; "inside" are
the pixels more than 3 px inside the inner edge, "band" the pixels from the edge to 245 um beyond it.
Measured: mean grey of the band minus mean grey inside, over the standard deviation of the picture
(how much darker the zone is than its ring), and how many pictures have less than 0.25 sd.
Also, for two superficial labels of the colleague's sets and their neighbours, how alike the mesh set and
the set without twigs are (Dice of labels/all, correlation of the pictures). Writes out/zone_contrast.json.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402
from skimage.morphology import convex_hull_image  # noqa: E402

import checklib as cl  # noqa: E402

sys.path.insert(0, str(cl.EVAL_CODE))
import datasets  # noqa: E402

SECTORS, REACH_UM = 36, 245.0


def zone_contrast(picture: np.ndarray, lines: np.ndarray, valid: np.ndarray | None = None) -> float:
    if lines.sum() < 20:
        return float("nan")
    valid = np.ones(lines.shape, bool) if valid is None else valid
    hull = convex_hull_image(lines)
    cy, cx = ndi.center_of_mass(hull)
    yy, xx = np.indices(lines.shape)
    radius = np.hypot(yy - cy, xx - cx) * cl.UM
    sector = np.minimum((np.arctan2(-(yy - cy), xx - cx) % (2 * np.pi) / (2 * np.pi) * SECTORS).astype(int), SECTORS - 1)
    inner = np.full(SECTORS, np.nan)
    for k in range(SECTORS):
        pick = lines & (sector == k)
        if pick.any():
            inner[k] = radius[pick].min()
    have = np.isfinite(inner)
    if have.sum() < SECTORS // 2:
        return float("nan")
    edge = ndi.uniform_filter1d(np.where(have, inner, np.nanmedian(inner)), 3, mode="wrap")
    beyond = radius - edge[sector]
    inside = (beyond < -3 * cl.UM) & valid
    band = (beyond >= 0) & (beyond <= REACH_UM) & valid
    if inside.sum() < 50 or band.sum() < 50:
        return float("nan")
    return float((picture[band].mean() - picture[inside].mean()) / (picture[valid].std() or 1.0))


def summary(values: list[float]) -> dict:
    v = np.array([x for x in values if x == x])
    return dict(n=int(v.size), mean=float(v.mean()), median=float(np.median(v)), min=float(v.min()), under_0p25=int((v < 0.25).sum()), under_0p5=int((v < 0.5).sum()))


result = {"zone": {}}
result["zone"]["REAL rose1_dvc (train, 25)"] = summary([zone_contrast(255.0 * s.image, s.centre, s.valid) for s in datasets.load("rose1_dvc", "train")])
for name in cl.set_names():
    if name.endswith("_dvc") and not name.startswith("trees"):
        result["zone"][name] = summary([zone_contrast(cl.image(name, s), cl.label(name, "thin", s)) for s in cl.ids(name)])
print("how much darker the zone is than its ring (sd of the picture): mean | median | smallest | pictures under 0.25 sd | under 0.5 sd")
for name, e in result["zone"].items():
    print(f"  {name:28s} {e['mean']:.2f} | {e['median']:.2f} | {e['min']:.2f} | {e['under_0p25']} of {e['n']} | {e['under_0p5']} of {e['n']}")

# ablation b beside mesh, same instrument
dices, corrs, identical = [], [], 0
for s in cl.ids("mesh_physics_svc"):
    a, b = cl.label("mesh_physics_svc", "all", s), cl.label("meshnotwigs_physics_svc", "all", s)
    dices.append(2.0 * (a & b).sum() / (a.sum() + b.sum()))
    pa, pb = cl.image("mesh_physics_svc", s), cl.image("meshnotwigs_physics_svc", s)
    corrs.append(float(np.corrcoef(pa.ravel(), pb.ravel())[0, 1]))
    identical += int(np.array_equal(pa, pb))
tree_dices = []
for s in cl.ids("mesh_physics_svc"):
    a, b = cl.label("mesh_physics_svc", "thick", s), cl.label("meshnotwigs_physics_svc", "thick", s)
    tree_dices.append(2.0 * (a & b).sum() / max(a.sum() + b.sum(), 1))
result["mesh_with_meshnotwigs"] = dict(dice_all_median=float(np.median(dices)), dice_all_min=float(np.min(dices)), picture_correlation_median=float(np.median(corrs)),
                                       identical_pictures=identical, dice_thick_median=float(np.median(tree_dices)))
print("mesh_physics_svc with meshnotwigs_physics_svc:", result["mesh_with_meshnotwigs"])
cl.write_json(cl.OUT / "zone_contrast.json", result)
