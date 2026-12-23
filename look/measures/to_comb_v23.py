"""comb_v23.py from comb_v22.py: every strand strays on its own, some strands are not there, few lines
stand on a wall, and lumens differ more from strand to strand."""
from pathlib import Path

S = Path(__file__).resolve().parent.parent / "sheet1"
text = (S / "comb_v22.py").read_text(encoding="utf-8")


def swap(old: str, new: str, times: int = 1) -> None:
    global text
    if text.count(old) != times:
        raise SystemExit(f"{text.count(old)} times: {old[:70]!r}")
    text = text.replace(old, new)


swap(
    '    "foot_ahead": 0,\n',
    '    "foot_ahead": 0,\n'
    '    # feet of lines on one side of a wall stand so many mm apart at least; a line without a foot\n'
    '    # ends before the sleeve (0: every line has its foot)\n'
    '    "foot_apart": 0.0,\n'
    '    # every strand of the ground strays sideways on its own by so many um (one spread), over so\n'
    '    # many mm; its ends stay\n'
    '    "stray_um": 0.0,\n'
    '    "stray_mm": 0.014,\n'
    '    # the share of the strands of the ground that are not there\n'
    '    "drop_share": 0.0,\n'
    '    "lumen_held": [0.8, 1.25],\n',
)
swap(
    "    spread = np.clip(1.0 + p[\"lumen_spread\"] * rng.standard_normal(len(a)), 0.8, 1.25)\n",
    "    spread = np.clip(np.exp(p[\"lumen_spread\"] * rng.standard_normal(len(a))), *p[\"lumen_held\"])\n",
)
swap(
    "    # what is seen, and as what lumen\n",
    '''    if p["stray_um"] > 0.0:
        for e in range(len(a)):
            xy = e_xy[e]
            if twig_edge[e] or ring_edge[e] or len(xy) < 5:
                continue
            step = np.hypot(*np.diff(xy, axis=0).T)
            along = np.concatenate([[0.0], np.cumsum(step)])
            fine = np.arange(0.0, along[-1] + 0.004, 0.004)
            wave = ndimage.gaussian_filter1d(rng.standard_normal(len(fine) + 24), p["stray_mm"] / 0.004)[12:-12]
            wave *= math.sqrt(2.0 * math.sqrt(math.pi) * p["stray_mm"] / 0.004)
            ease_in = np.clip(np.minimum(fine, fine[-1] - fine) / 0.018, 0.0, 1.0)
            off = np.interp(along, fine, 0.001 * p["stray_um"] * wave * ease_in)
            way_ = np.gradient(xy, axis=0)
            way_ /= np.maximum(np.hypot(way_[:, 0], way_[:, 1]), 1e-9)[:, None]
            moved = xy + off[:, None] * np.column_stack([-way_[:, 1], way_[:, 0]])
            moved[0], moved[-1] = xy[0], xy[-1]
            e_xy[e] = moved

    # what is seen, and as what lumen
''',
)
swap(
    "        xy, h = e_xy[e], e_h[e]\n        if len(xy) < 2:\n            continue\n        h = ndimage",
    '''        xy, h = e_xy[e], e_h[e]
        if len(xy) < 2:
            continue
        if p["drop_share"] > 0.0 and not twig_edge[e] and not ring_edge[e] and rng.random() < p["drop_share"]:
            continue
        h = ndimage''',
)
swap(
    "    feet = []\n    for e, ids, lumen in kept_runs:\n",
    '''    feet = []
    if p["foot_apart"] > 0.0:
        # of two feet on one side of a wall that stand too close, the one drawn first stays
        stands = [v for e, ids, lumen in kept_runs for v in (ids[0], ids[-1]) if v < count and is_foot[v]]
        _, at_ = cKDTree(wall_xy).query(all_xy[stands])
        side_ = np.sign(
            drawn["tangent"][at_][:, 0] * (all_xy[stands] - wall_xy[at_])[:, 1]
            - drawn["tangent"][at_][:, 1] * (all_xy[stands] - wall_xy[at_])[:, 0]
        )
        tree_ = cKDTree(all_xy[stands])
        gone_ = np.zeros(len(stands), dtype=bool)
        stays_ = np.zeros(len(stands), dtype=bool)
        for k in rng.permutation(len(stands)).tolist():
            if gone_[k]:
                continue
            stays_[k] = True
            for q_ in tree_.query_ball_point(all_xy[stands[k]], p["foot_apart"] * rng.uniform(0.6, 1.5)):
                if q_ != k and not stays_[q_] and side_[q_] == side_[k]:
                    gone_[q_] = True
        for k, v in enumerate(stands):
            if gone_[k]:
                is_foot[v] = False
    for e, ids, lumen in kept_runs:
''',
)
(S / "comb_v23.py").write_text(text, encoding="utf-8")
print("comb_v23.py", len(text.splitlines()), "lines")
