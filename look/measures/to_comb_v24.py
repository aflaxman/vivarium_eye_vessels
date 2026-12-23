"""comb_v24.py from comb_v23.py: branches of every size by one rule.

A drawn vessel, and every branch in turn, gives off branches at uneven distances on both sides; how
long a branch is meant to be is drawn from a power law, the longest are grown first and take the
room; every branch forks towards its end; and the lumen at a place follows from the length of tree
beyond it. The drawn vessels below a lumen are taken off, and every end of a drawn vessel goes on as
such a branch."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
S = HERE.parent / "sheet1"
text = (S / "comb_v23.py").read_text(encoding="utf-8")


def put(old: str, new: str, times: int = 1) -> None:
    global text
    assert text.count(old) == times, (text.count(old), old)
    text = text.replace(old, new)


put('''    # winding by so many degrees a step, forking after so many mm, down to simple_end_um
''', '''    # winding by so many degrees a step, forking after so many mm, down to simple_end_um
    # branches of every size by one rule (twigs_from "self")
    "own_from_um": 0.0,  # drawn vessels below this lumen are taken off first
    "self_every": 0.10,  # mm between two branches on one side of a drawn vessel of 20 um
    "self_every_twig": 0.055,  # and of a branch
    "self_mm": [0.055, 0.60],  # how long a branch is meant to be: the least and the greatest
    "self_power": 2.0,  # the power law between them
    "self_per_um": 0.020,  # the greatest length on a drawn vessel, mm per um of its lumen
    "self_of_host": 0.65,  # the greatest length of a branch of a branch, as a share of what its host has left
    "self_deg": [38.0, 78.0],  # the angle at which it leaves, long ones flatter
    "self_wind_deg": 7.5,  # turn per step of 8 um (memory self_keep)
    "self_keep": 0.72,
    "self_back": 0.05,  # the pull back to the heading at which it left, per step
    "self_turn_deg": [55.0, 75.0],  # never farther from it than that: ends of drawn vessels, branches
    "self_room": 0.35,  # the pull towards the side with more room, per step
    "self_fork": [0.45, 0.8],  # where along its length it forks
    "self_fork_from": 0.10,  # mm: shorter ones do not
    "self_fork_deg": [14.0, 34.0],
    "self_clear": [0.026, 0.042],  # the least distance to what is no kin, for the shortest and the longest
    "self_generations": 4,
    "self_beyond_mm": 0.030,  # the length of tree at which the lumen is self_end_um
    "self_law": 2.7,  # lumen as the length beyond to one over this
    "self_end_um": 7.2,
    "self_most_um": 26.0,
    "self_run_mm": [0.28, 0.55],  # how far the end of a drawn vessel goes on
    "self_run_wind": 0.8,  # winding of such an end over that of a branch
    "ways_twigs_um": 999.0,  # branches of this lumen and more take part in the ways of the lines
''')

put('''def tapered(nodes: Any, seg: Any, tree_roles: tuple[int, ...], p: dict[str, Any]) -> Any:
''', '''class SelfSimilarTwigs:
    """Branches of every size on the drawn vessels, in the arrays of TwigsOfBase."""

    STEP = 0.008
    BOX = 0.05

    def __init__(
        self, drawn: dict[str, np.ndarray], outline: Any, half: float, rng: np.random.Generator,
        p: dict[str, Any],
    ) -> None:
        self.p, self.rng, self.half = p, rng, half
        self.wall_xy, self.wall_r = drawn["xy"], drawn["radius"]
        self.wall_kind, self.tangent = drawn["kind"], drawn["tangent"]
        self.walls = cKDTree(self.wall_xy)
        self.zone = None if outline is None else cKDTree(
            np.concatenate([outline + t * (np.roll(outline, -1, axis=0) - outline) for t in (0.0, 0.5)])
        )
        self.outline = outline
        self.points: list[np.ndarray] = []
        self.parents: list[int] = []
        self.feet: list[int] = []
        self.kinds: list[int] = []
        self.branch: list[int] = []
        self.boxes: dict[tuple[int, int], list[int]] = {}
        self.run_out: list[bool] = []
        self.count = 0
        ends = np.flatnonzero(np.asarray(drawn["end"], dtype=bool))
        ends = [int(v) for v in ends if np.abs(self.wall_xy[v]).max() < half - 0.05]
        self.heap: list[tuple] = []
        self.tie = 0
        for v in ends:
            t = self.tangent[v]
            if np.hypot(*t) < 0.5:
                continue
            lumen = 2000.0 * self.wall_r[v]
            low, top = p["self_run_mm"]
            long = (low + (top - low) * rng.random()) * float(np.clip(lumen / 20.0, 0.7, 1.4))
            self.push(10.0 + long, dict(at=self.wall_xy[v].copy(), heading=math.atan2(t[1], t[0]), before=-1,
                                        foot=v, long=long, generation=0, run=True, host=-1))
        self.ports_on_walls(set(ends))
        while self.heap:
            _, _, spec = heapq.heappop(self.heap)
            self.grow(spec)
        self.finish()

    def push(self, size: float, spec: dict[str, Any]) -> None:
        self.tie += 1
        heapq.heappush(self.heap, (-size, self.tie, spec))

    def length(self, longest: float) -> float:
        low = self.p["self_mm"][0]
        longest = max(min(longest, self.p["self_mm"][1]), 1.05 * low)
        a = self.p["self_power"] - 1.0
        u = self.rng.random()
        if abs(a) < 1e-6:
            return low * (longest / low) ** u
        return low * (1.0 - u * (1.0 - (low / longest) ** a)) ** (-1.0 / a)

    def angle(self, long: float) -> float:
        low, top = self.p["self_deg"]
        share = math.log(long / self.p["self_mm"][0]) / math.log(self.p["self_mm"][1] / self.p["self_mm"][0])
        return math.radians(top - (top - low) * min(max(share, 0.0), 1.0) + 9.0 * self.rng.standard_normal())

    def ports_on_walls(self, ends: set[int]) -> None:
        p, rng = self.p, self.rng
        kept: dict[tuple[int, int, int], list[np.ndarray]] = {}
        size = 0.16
        for v in rng.permutation(len(self.wall_xy)).tolist():
            q = self.wall_xy[v]
            if np.abs(q).max() > self.half - 0.02 or np.hypot(*self.tangent[v]) < 0.5 or v in ends:
                continue
            lumen = 2000.0 * self.wall_r[v]
            gap = p["self_every"] * float(np.clip(lumen / 20.0, 0.7, 1.7)) ** 0.5
            own = gap * rng.uniform(0.45, 1.75)
            i, j = int(q[0] // size), int(q[1] // size)
            around = [(a, b) for a in (i - 1, i, i + 1) for b in (j - 1, j, j + 1)]
            for side in ((1, -1) if rng.random() < 0.5 else (-1, 1)):
                if any(np.hypot(*(o - q)) < own for a, b in around for o in kept.get((a, b, side), ())):
                    continue
                if any(np.hypot(*(o - q)) < 0.22 * gap for a, b in around for o in kept.get((a, b, -side), ())):
                    continue
                kept.setdefault((i, j, side), []).append(q)
                long = self.length(p["self_per_um"] * lumen)
                turn = side * self.angle(long)
                t = self.tangent[v]
                heading = math.atan2(t[1], t[0]) + turn
                start = q + (self.wall_r[v] + 0.001) * np.array([math.cos(heading), math.sin(heading)])
                self.push(long, dict(at=start, heading=heading, before=-1, foot=v, long=long, generation=1, run=False,
                                     host=-1))
                break

    def room(self, q: np.ndarray, spec: dict[str, Any], own: int) -> float:
        """The distance to the nearest wall, branch, rim or edge that is no kin."""
        away = self.half - float(np.abs(q).max())
        d, w = self.walls.query(q, k=6)
        foot = self.wall_xy[spec["foot"]]
        near_foot = 0.03 + self.wall_r[spec["foot"]] + (0.02 if spec["before"] < 0 else 0.0)
        for one, other in zip(d.tolist(), w.tolist()):
            if spec["before"] < 0 and np.hypot(*(self.wall_xy[other] - foot)) < near_foot:
                continue
            away = min(away, one - self.wall_r[other])
        if self.zone is not None:
            away = min(away, float(self.zone.query(q)[0]))
        i, j = int(q[0] // self.BOX), int(q[1] // self.BOX)
        port = spec["at"]
        for a in (i - 1, i, i + 1):
            for b in (j - 1, j, j + 1):
                for u in self.boxes.get((a, b), ()):
                    if u >= own:
                        continue
                    if spec["before"] >= 0 and np.hypot(*(self.points[u] - port)) < 0.034:
                        continue
                    away = min(away, float(np.hypot(*(self.points[u] - q))) - 0.004)
        return away

    def grow(self, spec: dict[str, Any]) -> None:
        p, rng = self.p, self.rng
        long, heading = spec["long"], spec["heading"]
        first_heading = heading
        wind = math.radians(p["self_wind_deg"]) * (p["self_run_wind"] if spec["run"] else 1.0)
        share = min(max(math.log(long / p["self_mm"][0]) / math.log(p["self_mm"][1] / p["self_mm"][0]), 0.0), 1.0)
        clear = p["self_clear"][0] + (p["self_clear"][1] - p["self_clear"][0]) * share
        forks = long >= p["self_fork_from"] and spec["generation"] < int(p["self_generations"])
        fork_at = long * rng.uniform(*p["self_fork"]) if forks else 9.0
        own = len(self.points)
        at, gone, bend = spec["at"].copy(), 0.0, 0.0
        way: list[np.ndarray] = []
        turns: list[float] = []
        forked = False
        while gone < long:
            bend = p["self_keep"] * bend + wind * rng.standard_normal()
            pull = 0.0
            if gone > 0.012:
                sides = []
                for sign in (1, -1):
                    look = heading + sign * 0.75
                    sides.append(min(self.room(at + 0.026 * np.array([math.cos(look), math.sin(look)]), spec, own), 0.07))
                pull = p["self_room"] * (sides[0] - sides[1]) / 0.07
            back = math.atan2(math.sin(first_heading - heading), math.cos(first_heading - heading))
            heading += bend + pull + p["self_back"] * back
            off = math.atan2(math.sin(heading - first_heading), math.cos(heading - first_heading))
            most = math.radians(p["self_turn_deg"][0 if spec["run"] else 1])
            if abs(off) > most:
                heading, bend = first_heading + math.copysign(most, off), 0.0
            step = at + self.STEP * np.array([math.cos(heading), math.sin(heading)])
            free = self.room(step, spec, own)
            if free < min(clear, 0.35 * gone + 0.006) and gone > 0.0:
                break
            at = step
            gone += self.STEP
            way.append(at)
            turns.append(heading)
            if gone >= fork_at:
                forked = True
                break
        least = 0.040 if not spec["run"] else 0.016
        if len(way) * self.STEP < max(least, 0.0 if spec["run"] else 0.22 * long):
            return
        number = self.count
        self.count += 1
        before = spec["before"]
        first = len(self.points)
        for q in way:
            self.boxes.setdefault((int(q[0] // self.BOX), int(q[1] // self.BOX)), []).append(len(self.points))
            self.points.append(q)
            self.parents.append(before)
            self.feet.append(spec["foot"])
            self.kinds.append(int(self.wall_kind[spec["foot"]]))
            self.branch.append(number)
            self.run_out.append(bool(spec["run"]))
            before = len(self.points) - 1
        last = before
        left = max(long - gone, 0.0)
        if forked:
            for sign, much in ((1, rng.uniform(0.8, 1.15)), (-1, rng.uniform(0.45, 0.95))):
                rest = max(much * max(left, 0.35 * long), 0.045)
                way_on = turns[-1] + sign * (1 if rng.random() < 0.5 else -1) * 0.0
                self.push(5.0 * rest + (9.0 if spec["run"] else 0.0), dict(
                    at=self.points[last].copy(),
                    heading=way_on + sign * math.radians(rng.uniform(*p["self_fork_deg"])),
                    before=last, foot=spec["foot"], long=rest, generation=spec["generation"] + 1, run=False, host=number,
                ))
        if spec["generation"] >= int(p["self_generations"]):
            return
        side = 1 if rng.random() < 0.5 else -1
        s = p["self_every_twig"] * rng.uniform(0.5, 1.6)
        total = len(way) * self.STEP
        while s < total - 0.012:
            k = min(int(s / self.STEP), len(way) - 1)
            ahead = (long if not forked else total + 0.5 * left) - s
            most = p["self_of_host"] * max(ahead, 0.4 * long)
            if most > p["self_mm"][0]:
                size = self.length(most)
                self.push(size, dict(
                    at=way[k].copy(), heading=turns[k] + side * self.angle(size), before=first + k, foot=spec["foot"],
                    long=size, generation=spec["generation"] + 1, run=False, host=number,
                ))
            side = -side if rng.random() < 0.72 else side
            s += p["self_every_twig"] * rng.uniform(0.5, 1.8)

    def finish(self) -> None:
        p = self.p
        self.n = len(self.points)
        self.xy = np.array(self.points).reshape(-1, 2)
        self.parent = np.array(self.parents, dtype=np.int64)
        self.foot = np.array(self.feet, dtype=np.int64)
        self.kind = np.array(self.kinds, dtype=np.int64)
        self.children = np.bincount(self.parent[self.parent >= 0], minlength=self.n)
        beyond = np.full(self.n, self.STEP)
        for k in range(self.n - 1, -1, -1):  # a child stands behind its parent
            if self.parent[k] >= 0:
                beyond[self.parent[k]] += beyond[k]
        um = p["self_end_um"] * np.maximum(beyond / p["self_beyond_mm"], 1.0) ** (1.0 / p["self_law"])
        um = np.minimum(um, p["self_most_um"])
        wall = 2000.0 * self.wall_r[self.foot]
        run = np.array(self.run_out, dtype=bool)
        first = self.parent < 0
        # the end of a drawn vessel goes on with the lumen that it has there, and thins to the law over 0.25 mm
        along = np.zeros(self.n)
        for k in range(self.n):
            along[k] = self.STEP + (along[self.parent[k]] if self.parent[k] >= 0 else 0.0)
        ease = np.clip(1.0 - along / 0.25, 0.0, 1.0)
        um = np.where(run, um + ease * np.maximum(wall - um, 0.0), np.minimum(um, 0.8 * wall))
        for k in range(self.n):  # never wider than what it hangs on
            most = um[self.parent[k]] if self.parent[k] >= 0 else wall[k]
            um[k] = min(um[k], most)
        self.um = np.maximum(um, p["self_end_um"])
        self.roots = int(first.sum())


def without_thin(seg: Any, tree_roles: tuple[int, ...], least_um: float) -> tuple[Any, int]:
    """The segments without the drawn vessels below that lumen."""
    thin = np.isin(seg["role"].to_numpy(), tree_roles) & (2000.0 * seg["radius"].to_numpy() < least_um)
    return seg[~thin].reset_index(drop=True), int(thin.sum())


def tapered(nodes: Any, seg: Any, tree_roles: tuple[int, ...], p: dict[str, Any]) -> Any:
''')

put('''    did: dict[str, Any] = {}
    if p["law_k"]:
''', '''    did: dict[str, Any] = {}
    if p["own_from_um"] > 0.0:
        seg, did["thin_pieces_taken_off"] = without_thin(seg, interchange.TREE_ROLES, p["own_from_um"])
    if p["law_k"]:
''')
put('''    if p["twigs_from"] in ("base", "simple"):
        s = (
            TwigsOfBase(nodes, seg, drawn) if p["twigs_from"] == "base"
            else SimpleTwigs(drawn, outline, half, np.random.default_rng(int(p["seed"]) + 6601), p)
        )
''', '''    if p["twigs_from"] in ("base", "simple", "self"):
        make = {"simple": SimpleTwigs, "self": SelfSimilarTwigs}.get(p["twigs_from"])
        s = (
            TwigsOfBase(nodes, seg, drawn) if make is None
            else make(drawn, outline, half, np.random.default_rng(int(p["seed"]) + 6601), p)
        )
''')
put('''            by = np.concatenate([2000.0 * wall_r >= p["ways_from_um"], np.zeros(s.n, dtype=bool)])
            barrier_ = walls > 0
''', '''            wide_twig = (
                s.um[: s.n] >= p["ways_twigs_um"] if p["twigs_from"] in ("simple", "self", "base")
                else np.zeros(s.n, dtype=bool)
            )
            by = np.concatenate([2000.0 * wall_r >= p["ways_from_um"], wide_twig])
            barrier_ = walls > 0
''')
put('''            if p["twigs_from"] != "simple":
''', '''            if p["twigs_from"] not in ("simple", "self"):
''')
put('''        new = np.where(um < knee, knee * (um / knee) ** p["steep_power"], um)
''', '''        new = knee * (um / knee) ** np.where(um < knee, p["steep_power"], p["steep_power_up"])
''')
put('''    # branches of every size by one rule (twigs_from "self")
''', '''    "steep_power_up": 1.0,  # and above the knee: the wide ones wider
    # branches of every size by one rule (twigs_from "self")
''')
put("import json\n", "import heapq\nimport json\n")
(S / "comb_v24.py").write_text(text, encoding="utf-8")
print("lines", text.count("\n"))
