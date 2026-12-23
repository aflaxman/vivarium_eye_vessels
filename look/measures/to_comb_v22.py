"""comb_v22.py from comb_v21.py: the ends of the drawn vessels go on in one to three tapering twigs."""
from pathlib import Path

S = Path(__file__).resolve().parent.parent / "sheet1"
text = (S / "comb_v21.py").read_text(encoding="utf-8")


def swap(old: str, new: str, times: int = 1) -> None:
    global text
    if text.count(old) != times:
        raise SystemExit(f"{text.count(old)} times: {old[:70]!r}")
    text = text.replace(old, new)


swap(
    '    # twigs upon twigs,',
    '    # with twigs_from "simple": the end of a drawn vessel goes on for so many mm (0: it does not),\n'
    '    # winding by so many degrees a step, forking after so many mm, down to simple_end_um\n'
    '    "tip_mm": [0.0, 0.0],\n'
    '    "tip_wind_deg": 5.0,\n'
    '    "tip_fork_mm": [0.05, 0.20],\n'
    '    "tip_fork_deg": [14.0, 32.0],\n'
    '    "tip_forks": 2,\n'
    '    # twigs upon twigs,',
)
swap(
    "        begun = 0\n        for _ in range(int(p[\"second_rounds\"])):\n",
    '''        if p["tip_mm"][1] > 0.0:
            ends = np.flatnonzero(np.asarray(drawn["end"], dtype=bool))
            for v in ends[rng.permutation(len(ends))].tolist():
                q, t = wall_xy[v], tangent[v]
                if np.abs(q).max() > half - 0.05 or np.hypot(*t) < 0.5:
                    continue
                tree = trees
                trees += 1
                long = rng.uniform(*p["tip_mm"])
                heads_2 = [(q.copy(), math.atan2(t[1], t[0]), -1, 0.0, long, max(2000.0 * wall_r[v], p["simple_end_um"]), int(p["tip_forks"]))]
                while heads_2:
                    at, heading, before, gone, whole, wide, forks = heads_2.pop()
                    fork_at = gone + rng.uniform(*p["tip_fork_mm"]) if forks > 0 else 9.0
                    bend = 0.0
                    start_gone = gone
                    while gone < whole:
                        bend = 0.8 * bend + math.radians(p["tip_wind_deg"]) * rng.standard_normal()
                        heading += bend
                        at = at + self.STEP * np.array([math.cos(heading), math.sin(heading)])
                        gone += self.STEP
                        d, w = walls.query(at, k=2)
                        away = (d - wall_r[w])[np.hypot(*(wall_xy[w] - q).T) > 0.03 + wall_r[v]]
                        if len(away) and away.min() < 0.030:
                            break
                        if np.abs(at).max() > half - 0.01 or near_twig(at, tree, 0.036):
                            break
                        if zone is not None and zone.query(at)[0] < 0.022:
                            break
                        left = max(1.0 - (gone - start_gone) / max(whole - start_gone, 1e-6), 0.0)
                        lumen = p["simple_end_um"] + (wide - p["simple_end_um"]) * left**0.7
                        taken.setdefault((int(at[0] // box), int(at[1] // box)), []).append(len(xy))
                        xy.append(at)
                        um.append(lumen)
                        parent.append(before)
                        foot.append(v)
                        kinds.append(int(kind[v]))
                        of_tree.append(tree)
                        before = len(xy) - 1
                        if gone >= fork_at:
                            for sign, much in ((1, rng.uniform(0.75, 1.0)), (-1, rng.uniform(0.5, 0.95))):
                                turn_ = heading + sign * math.radians(rng.uniform(*p["tip_fork_deg"]))
                                heads_2.append((at.copy(), turn_, before, gone, gone + much * (whole - gone), 0.9 * lumen, forks - 1))
                            break
        begun = 0
        for _ in range(int(p["second_rounds"])):
''',
)
(S / "comb_v22.py").write_text(text, encoding="utf-8")
print("comb_v22.py", len(text.splitlines()), "lines")
