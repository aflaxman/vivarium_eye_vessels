"""comb_v17.py from comb_v16.py: twigs of a simple rule of their own ("twigs_from": "simple").

A twig leaves the side of a vessel of the eye at a wide angle, alternately to the left and to the
right at uneven distances, winds a little, forks in two once at the most, thins from its foot to
its end down to the thread of the ground, and stops before it reaches another vessel or twig, so
that no star, no rung and no ring comes of it.
"""

from __future__ import annotations

from pathlib import Path

S = Path(__file__).resolve().parent.parent / "sheet1"
text = (S / "comb_v16.py").read_text(encoding="utf-8")


def swap(old: str, new: str) -> None:
    global text
    if text.count(old) != 1:
        raise SystemExit(f"{text.count(old)} times: {old[:70]!r}")
    text = text.replace(old, new)


swap(
    '    "twig_lets": 40.0,',
    '    # twigs_from "simple": one every so many mm of a flank, on vessels of so many um and more, at an\n'
    '    # angle of so many degrees to the vessel (towards its tip), so many mm long, with so many\n'
    '    # degrees of winding a step of 0.008 mm; a fork in this share of them; never nearer to another\n'
    '    # vessel or twig than so many mm; from so many um at the foot down to so many at the end\n'
    '    "simple_every": 0.14,\n'
    '    "simple_from_um": 9.0,\n'
    '    "simple_deg": [50.0, 85.0],\n'
    '    "simple_mm": [0.09, 0.30],\n'
    '    "simple_wind_deg": 7.0,\n'
    '    "simple_fork": 0.45,\n'
    '    "simple_clear": 0.045,\n'
    '    "simple_um": [9.5, 13.0],\n'
    '    "simple_end_um": 5.8,\n'
    '    "simple_of_wall": 0.75,\n'
    '    "twig_lets": 40.0,',
)
swap(
    "def tapered(nodes: Any, seg: Any,",
    '''class SimpleTwigs:
    """Short winding twigs on the flanks of the drawn vessels, in the arrays of TwigsOfBase."""

    STEP = 0.008

    def __init__(
        self, drawn: dict[str, np.ndarray], outline: Any, half: float, rng: np.random.Generator,
        p: dict[str, Any],
    ) -> None:
        wall_xy, wall_r, kind, tangent = (drawn[k] for k in ("xy", "radius", "kind", "tangent"))
        walls = cKDTree(wall_xy)
        zone = None if outline is None else cKDTree(
            np.concatenate([outline + t * (np.roll(outline, -1, axis=0) - outline) for t in (0.0, 0.5)])
        )
        xy: list[np.ndarray] = []
        um: list[float] = []
        parent: list[int] = []
        foot: list[int] = []
        kinds: list[int] = []
        of_tree: list[int] = []
        taken: dict[tuple[int, int], list[int]] = {}
        box = 0.06

        def near_twig(q: np.ndarray, tree: int, clear: float) -> bool:
            i, j = int(q[0] // box), int(q[1] // box)
            for a in (i - 1, i, i + 1):
                for b in (j - 1, j, j + 1):
                    for v in taken.get((a, b), ()):
                        if of_tree[v] != tree and np.hypot(*(xy[v] - q)) < clear:
                            return True
            return False

        ports: list[tuple[np.ndarray, int]] = []
        port_boxes: dict[tuple[int, int, int], list[np.ndarray]] = {}
        order = rng.permutation(len(wall_xy))
        gap = p["simple_every"]
        for v in order.tolist():
            if 2000.0 * wall_r[v] < p["simple_from_um"] or np.abs(wall_xy[v]).max() > half - 0.02:
                continue
            for side in ((1, -1) if rng.random() < 0.5 else (-1, 1)):
                own = gap * rng.uniform(0.6, 1.5)
                q = wall_xy[v]
                i, j = int(q[0] // (1.6 * gap)), int(q[1] // (1.6 * gap))
                close = any(
                    np.hypot(*(o - q)) < own
                    for a in (i - 1, i, i + 1) for b in (j - 1, j, j + 1)
                    for o in port_boxes.get((a, b, side), ())
                )
                other = any(
                    np.hypot(*(o - q)) < 0.35 * gap
                    for a in (i - 1, i, i + 1) for b in (j - 1, j, j + 1)
                    for o in port_boxes.get((a, b, -side), ())
                )
                if close or other:
                    continue
                port_boxes.setdefault((i, j, side), []).append(q)
                ports.append((q, side * (v + 1)))
                break
        trees = 0
        for q, mark in ports:
            side, v = (1 if mark > 0 else -1), abs(mark) - 1
            tree = trees
            trees += 1
            angle = side * math.radians(rng.uniform(*p["simple_deg"]))
            t = tangent[v]
            if np.hypot(*t) < 0.5:
                continue
            c, s_ = math.cos(angle), math.sin(angle)
            heading = math.atan2(s_ * t[0] + c * t[1], c * t[0] - s_ * t[1])
            long = p["simple_mm"][0] + (p["simple_mm"][1] - p["simple_mm"][0]) * rng.beta(1.6, 1.8)
            start = min(rng.uniform(*p["simple_um"]), p["simple_of_wall"] * 2000.0 * wall_r[v])
            start = max(start, p["simple_end_um"])
            fork_at = rng.uniform(0.045, 0.6 * long) if rng.random() < p["simple_fork"] else 9.0
            first = len(xy)
            heads = [(q + (wall_r[v] + 0.002) * np.array([math.cos(heading), math.sin(heading)]), heading, -1, 0.0, long, start)]
            grown = []
            while heads:
                at, turn, before, gone, whole, wide = heads.pop()
                bend = 0.0
                while gone < whole:
                    d, w = walls.query(at, k=2)
                    away = d - wall_r[w]
                    foreign = away[(np.hypot(*(wall_xy[w] - q).T) > 0.03 + wall_r[v])] if gone > 0.02 else np.array([9.0])
                    if len(foreign) and foreign.min() < p["simple_clear"] * 0.8:
                        break
                    if gone > 0.03 and away.min() < 0.014:
                        break
                    if np.abs(at).max() > half - 0.01 or near_twig(at, tree, p["simple_clear"]):
                        break
                    if zone is not None and zone.query(at)[0] < 0.03:
                        break
                    share = gone / whole
                    grown.append((at, before, p["simple_end_um"] + (wide - p["simple_end_um"]) * (1.0 - share) ** 0.8))
                    before = first + len(grown) - 1
                    if gone >= fork_at and before >= 0:
                        rest = whole - gone
                        spread = math.radians(rng.uniform(18.0, 34.0))
                        lumen = grown[-1][2]
                        for sign, much in ((1, rng.uniform(0.7, 1.0)), (-1, rng.uniform(0.45, 0.9))):
                            way = turn + sign * spread
                            step = self.STEP * np.array([math.cos(way), math.sin(way)])
                            heads.append((at + step, way, before, 0.021, 0.021 + much * rest, 0.9 * lumen))
                        fork_at = 9.0
                        break
                    bend = 0.75 * bend + math.radians(p["simple_wind_deg"]) * rng.standard_normal()
                    turn += bend
                    at = at + self.STEP * np.array([math.cos(turn), math.sin(turn)])
                    gone += self.STEP
            if len(grown) * self.STEP < 0.05:
                continue
            for k, (where, before, lumen) in enumerate(grown):
                taken.setdefault((int(where[0] // box), int(where[1] // box)), []).append(len(xy))
                xy.append(where)
                um.append(lumen)
                parent.append(before)
                foot.append(v)
                kinds.append(int(kind[v]))
                of_tree.append(tree)
        self.n = len(xy)
        self.xy = np.array(xy).reshape(-1, 2)
        self.um = np.array(um)
        self.parent = np.array(parent, dtype=np.int64)
        self.foot = np.array(foot, dtype=np.int64)
        self.kind = np.array(kinds, dtype=np.int64)
        self.children = np.bincount(self.parent[self.parent >= 0], minlength=self.n)


def tapered(nodes: Any, seg: Any,''',
)
swap(
    '    if p["twigs_from"] == "base":\n        s = TwigsOfBase(nodes, seg, drawn)\n',
    '    if p["twigs_from"] in ("base", "simple"):\n'
    '        s = (\n'
    '            TwigsOfBase(nodes, seg, drawn) if p["twigs_from"] == "base"\n'
    '            else SimpleTwigs(drawn, outline, half, np.random.default_rng(int(p["seed"]) + 6601), p)\n'
    '        )\n',
)
swap(
    '            lumen = np.maximum(lumen, p["twig_least_um"])\n',
    '            if p["twigs_from"] != "simple":\n'
    '                lumen = np.maximum(lumen, p["twig_least_um"])\n',
)
(S / "comb_v17.py").write_text(text, encoding="utf-8")
print("comb_v17.py", len(text.splitlines()), "lines")
