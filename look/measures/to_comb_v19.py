"""comb_v19.py from comb_v18.py: the simple twigs carry smaller twigs of their own."""
from pathlib import Path

S = Path(__file__).resolve().parent.parent / "sheet1"
text = (S / "comb_v18.py").read_text(encoding="utf-8")


def swap(old: str, new: str) -> None:
    global text
    if text.count(old) != 1:
        raise SystemExit(f"{text.count(old)} times: {old[:70]!r}")
    text = text.replace(old, new)


swap(
    '    "simple_of_wall": 0.75,\n',
    '    "simple_of_wall": 0.75,\n'
    '    # twigs upon twigs, so many times over: on a twig of so many um and more, one every so many mm,\n'
    '    # so many mm long, starting at so much of the lumen that carries them, so far from every other\n'
    '    "second_rounds": 0,\n'
    '    "second_from_um": 7.0,\n'
    '    "second_every": 0.055,\n'
    '    "second_mm": [0.05, 0.17],\n'
    '    "second_deg": [40.0, 75.0],\n'
    '    "second_share": 0.9,\n'
    '    "second_clear": 0.030,\n',
)
swap(
    "        self.n = len(xy)\n        self.xy = np.array(xy).reshape(-1, 2)\n        self.um = np.array(um)\n        self.parent = np.array(parent, dtype=np.int64)\n        self.foot = np.array(foot, dtype=np.int64)\n        self.kind = np.array(kinds, dtype=np.int64)\n        self.children = np.bincount(self.parent[self.parent >= 0], minlength=self.n)\n\n\ndef tapered(",
    '''        begun = 0
        for _ in range(int(p["second_rounds"])):
            until = len(xy)
            hosts = begun + rng.permutation(until - begun)
            begun = until
            ports_2: list[tuple[np.ndarray, int]] = []
            for v in hosts.tolist():
                if um[v] < p["second_from_um"] or parent[v] < 0:
                    continue
                q = xy[v]
                side = 1 if rng.random() < 0.5 else -1
                own = p["second_every"] * rng.uniform(0.7, 1.5)
                if any(np.hypot(*(o - q)) < (own if w == side else 0.45 * own) for o, w in ports_2):
                    continue
                t = q - xy[parent[v]]
                size = np.hypot(*t)
                if size < 1e-6:
                    continue
                ports_2.append((q, side))
                heading = math.atan2(t[1], t[0]) + side * math.radians(rng.uniform(*p["second_deg"]))
                long = p["second_mm"][0] + (p["second_mm"][1] - p["second_mm"][0]) * rng.beta(1.6, 1.8)
                start = max(p["second_share"] * um[v], p["simple_end_um"])
                tree, host = trees, of_tree[v]
                trees += 1
                first = len(xy)
                at, before, gone, bend = q.copy(), v, 0.0, 0.0
                grown_2: list[tuple[np.ndarray, int, float]] = []
                while gone < long:
                    bend = 0.75 * bend + math.radians(p["simple_wind_deg"]) * rng.standard_normal()
                    heading += bend
                    at = at + self.STEP * np.array([math.cos(heading), math.sin(heading)])
                    gone += self.STEP
                    d, w = walls.query(at)
                    if d - wall_r[w] < 0.016 or np.abs(at).max() > half - 0.01:
                        break
                    if zone is not None and zone.query(at)[0] < 0.03:
                        break
                    i, j = int(at[0] // box), int(at[1] // box)
                    near = False
                    for a in (i - 1, i, i + 1):
                        for b in (j - 1, j, j + 1):
                            for u in taken.get((a, b), ()):
                                if of_tree[u] == host and np.hypot(*(xy[u] - q)) < 0.045:
                                    continue
                                near |= bool(np.hypot(*(xy[u] - at)) < p["second_clear"])
                    if near:
                        break
                    share = gone / long
                    grown_2.append((at, before, p["simple_end_um"] + (start - p["simple_end_um"]) * max(1.0 - share, 0.0) ** 0.8))
                    before = first + len(grown_2) - 1
                if len(grown_2) * self.STEP < 0.03:
                    continue
                for where, before, lumen in grown_2:
                    taken.setdefault((int(where[0] // box), int(where[1] // box)), []).append(len(xy))
                    xy.append(where)
                    um.append(lumen)
                    parent.append(before)
                    foot.append(foot[v])
                    kinds.append(kinds[v])
                    of_tree.append(tree)
        self.n = len(xy)
        self.xy = np.array(xy).reshape(-1, 2)
        self.um = np.array(um)
        self.parent = np.array(parent, dtype=np.int64)
        self.foot = np.array(foot, dtype=np.int64)
        self.kind = np.array(kinds, dtype=np.int64)
        self.children = np.bincount(self.parent[self.parent >= 0], minlength=self.n)


def tapered(''',
)
(S / "comb_v19.py").write_text(text, encoding="utf-8")
print("comb_v19.py", len(text.splitlines()), "lines")
