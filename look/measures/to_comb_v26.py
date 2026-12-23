"""comb_v26.py from comb_v25.py: the dark centre. Small arteries and veins run on to its rim, the
rim is one thread from tip to tip, and between the tips the net opens towards it."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
S = HERE.parent / "sheet1"
text = (S / "comb_v25.py").read_text(encoding="utf-8")


def put(old: str, new: str, times: int = 1) -> None:
    global text
    assert text.count(old) == times, (text.count(old), old)
    text = text.replace(old, new)


put('''    "self_uneven": 0.0,''', '''    "arrive": 0,  # 1: vessels that end near the dark centre go on to its rim
    "arrive_own_mm": 0.45,  # a thin own vessel that ends nearer to the rim than that stays
    "arrive_own_um": 8.6,  # if it is at least so wide at its end
    "arrive_ends_mm": 0.60,  # ends nearer to the rim than that go on to it
    "arrive_gap_mm": 0.42,  # the longest stretch of rim without an arrival before one more is sent
    "arrive_from_mm": [0.10, 0.90],  # how far from the rim one that is sent may begin
    "arrive_um": [9.5, 13.5],  # the least lumen at the rim and 0.35 mm before it
    "arrive_pull": 0.10,
    "arrive_clear": 0.022,
    "arrive_apart_mm": 0.0,  # an end whose place on the rim lies nearer to one that is there does not go on
    "arrive_bare_mm": 0.05,  # no side branch of an arriving vessel nearer to the rim than that
    "self_rim_mm": 0.03,  # other branches stay so far from the rim
    "rim_chords": 0,  # 1: the rim is the line from tip to tip
    "rim_deepest_mm": 0.045,  # how far inside the outline that line may lie
    "rim_bow_mm": 0.008,
    "self_uneven": 0.0,''')

# --- thin own vessels that lead to the rim stay
put('''def without_thin(seg: Any, tree_roles: tuple[int, ...], least_um: float) -> tuple[Any, int]:
    """The segments without the drawn vessels below that lumen."""
    thin = np.isin(seg["role"].to_numpy(), tree_roles) & (2000.0 * seg["radius"].to_numpy() < least_um)
''', '''def dense(outline: np.ndarray, step: float = 0.004) -> np.ndarray:
    """The closed line of the rim as points at that step, in order."""
    after = np.roll(outline, -1, axis=0)
    parts = [
        a + t * (b - a)
        for a, b in zip(outline, after)
        for t in np.arange(0.0, 1.0, 1.0 / max(1, math.ceil(np.hypot(*(b - a)) / step)))
    ]
    return np.array(parts)


def leading_to(
    nodes: Any, seg: Any, tree_roles: tuple[int, ...], least_um: float, outline: Any, p: dict[str, Any]
) -> np.ndarray:
    """Which thin drawn segments lie on the way from an end near the rim to a vessel that stays."""
    stay = np.zeros(len(seg), dtype=bool)
    if outline is None:
        return stay
    rows = np.flatnonzero(np.isin(seg["role"].to_numpy(), tree_roles))
    a, b = seg["a"].to_numpy()[rows], seg["b"].to_numpy()[rows]
    um, kind = 2000.0 * seg["radius"].to_numpy()[rows], seg["kind"].to_numpy()[rows]
    xy = nodes[["x", "y"]].to_numpy()
    rim = cKDTree(dense(outline))
    at: dict[int, list[int]] = {}
    for k, (u, v) in enumerate(zip(a.tolist(), b.tolist())):
        at.setdefault(u, []).append(k)
        at.setdefault(v, []).append(k)
    for node, some in at.items():
        if len(some) != 1 or not p["arrive_own_um"] <= um[some[0]] < least_um:
            continue
        if rim.query(xy[node])[0] > p["arrive_own_mm"]:
            continue
        came, here, path = some[0], node, []
        while len(path) < 600:
            path.append(came)
            here = int(b[came]) if int(a[came]) == here else int(a[came])
            on = [k for k in at[here] if k != came and kind[k] == kind[came]]
            if not on:
                break
            best = max(on, key=lambda k: um[k])
            if um[best] >= least_um or um[best] < um[came] - 1e-9:
                break
            came = best
        stay[rows[path]] = True
    return stay


def rim_of_tips(outline: np.ndarray, tips: np.ndarray, rng: np.random.Generator, p: dict[str, Any]) -> np.ndarray:
    """The rim as a line from tip to tip, nowhere farther inside the outline than allowed."""
    about = outline.mean(axis=0)
    off = outline - about
    turn, far = np.arctan2(off[:, 1], off[:, 0]) % (2 * math.pi), np.hypot(off[:, 0], off[:, 1])
    by = np.argsort(turn)
    phi = np.arange(0.0, 2 * math.pi, math.pi / 120)
    whole = np.interp(phi, turn[by], far[by], period=2 * math.pi)
    t = tips - about
    at = np.argsort(np.arctan2(t[:, 1], t[:, 0]) % (2 * math.pi))
    t = t[at]
    where = np.arctan2(t[:, 1], t[:, 0]) % (2 * math.pi)
    new = whole.copy()
    for k in range(len(t)):
        one, two = t[k], t[(k + 1) % len(t)]
        low, wide = where[k], (where[(k + 1) % len(t)] - where[k]) % (2 * math.pi)
        if len(t) > 1 and not 0.0 < wide < 0.95 * math.pi:
            continue
        gone = (phi - low) % (2 * math.pi)
        inside = gone < wide
        u = np.stack([np.cos(phi[inside]), np.sin(phi[inside])], axis=1)
        d = two - one
        chord = (one[0] * d[1] - one[1] * d[0]) / (u[:, 0] * d[1] - u[:, 1] * d[0])
        bow = p["rim_bow_mm"] * rng.standard_normal() * np.sin(math.pi * gone[inside] / wide)
        new[inside] = np.maximum(chord + bow, whole[inside] - p["rim_deepest_mm"])
    return about + new[:, None] * np.stack([np.cos(phi), np.sin(phi)], axis=1)


def without_thin(
    seg: Any, tree_roles: tuple[int, ...], least_um: float, stay: np.ndarray | None = None
) -> tuple[Any, int]:
    """The segments without the drawn vessels below that lumen."""
    thin = np.isin(seg["role"].to_numpy(), tree_roles) & (2000.0 * seg["radius"].to_numpy() < least_um)
    if stay is not None:
        thin &= ~stay
''')
put('''        seg, did["thin_pieces_taken_off"] = without_thin(seg, interchange.TREE_ROLES, p["own_from_um"])
''', '''        stay = (
            leading_to(nodes, seg, interchange.TREE_ROLES, p["own_from_um"], outline, p)
            if int(p["arrive"]) else None
        )
        seg, did["thin_pieces_taken_off"] = without_thin(seg, interchange.TREE_ROLES, p["own_from_um"], stay)
        thin_own = np.isin(seg["role"].to_numpy(), interchange.TREE_ROLES) & (
            2000.0 * seg["radius"].to_numpy() < p["own_from_um"]
        )
        did["thin_own_pieces_that_stay"] = int(thin_own.sum())
''')
put('''    drawn = sheet4.drawn_of(nodes, seg, interchange.TREE_ROLES)
    wall_xy, wall_r = drawn["xy"], drawn["radius"]
''', '''    if int(p["arrive"]) and p["own_from_um"] > 0.0 and thin_own.any() and outline is not None:
        xy_ = nodes[["x", "y"]].to_numpy()
        mid_ = 0.5 * (xy_[seg["a"].to_numpy()[thin_own]] + xy_[seg["b"].to_numpy()[thin_own]])
        d_, _ = cKDTree(dense(outline)).query(mid_)
        least_ = np.interp(d_, (0.0, 0.35), p["arrive_um"])
        radius_ = seg["radius"].to_numpy().copy()
        radius_[thin_own] = np.maximum(radius_[thin_own], least_ / 2000.0)
        seg = seg.copy()
        seg["radius"] = radius_
    drawn = sheet4.drawn_of(nodes, seg, interchange.TREE_ROLES)
    wall_xy, wall_r = drawn["xy"], drawn["radius"]
''')

# --- ends near the rim go on to it, and gaps get one more
put('''        self.run_out: list[bool] = []
        self.count = 0
''', '''        self.run_out: list[bool] = []
        self.sent: list[bool] = []
        self.tips: list[np.ndarray] = []
        self.tip_kind: list[int] = []
        self.count = 0
        self.went: set[int] = set()
        self.arrive = bool(int(p["arrive"])) and outline is not None
        if self.arrive:
            self.rim = dense(outline)
            self.rim_tree = cKDTree(self.rim)
            self.around = len(self.rim) * float(np.hypot(*(self.rim[1] - self.rim[0])))
''')
put('''        self.heap: list[tuple] = []
        self.tie = 0
        for v in ends:
            t = self.tangent[v]
            if np.hypot(*t) < 0.5:
                continue
''', '''        self.heap: list[tuple] = []
        self.tie = 0
        if self.arrive:
            self.to_the_rim(ends)
        for v in ends:
            t = self.tangent[v]
            if np.hypot(*t) < 0.5:
                continue
            if self.arrive and v in self.went:
                continue
''')
put('''    def push(self, size: float, spec: dict[str, Any]) -> None:
        self.tie += 1
''', '''    def to_the_rim(self, ends: list[int]) -> None:
        """Ends near the rim go on to it, the nearest first; then a stretch of the rim to which
        nothing comes gets a branch of the nearest vessel, rather of the kind that its neighbours
        are not."""
        p, rng = self.p, self.rng
        far, at = self.rim_tree.query(self.wall_xy[ends]) if ends else (np.zeros(0), np.zeros(0, dtype=int))
        for k in np.argsort(far).tolist():
            v = ends[k]
            t = self.tangent[v]
            if far[k] >= p["arrive_ends_mm"] or np.hypot(*t) < 0.5:
                continue
            # not straight inward: a goal on the rim that lies somewhat ahead of the vessel
            ahead = self.wall_xy[v] + 0.6 * far[k] * t
            j = int(self.rim_tree.query(ahead)[1])
            if any(float(np.hypot(*(q - self.rim[j]))) < p["arrive_apart_mm"] for q in self.tips):
                continue
            self.went.add(v)
            self.arriving(self.wall_xy[v].copy(), math.atan2(t[1], t[0]), self.rim[j], v, True)
        n = len(self.rim)
        places = [int(self.rim_tree.query(q)[1]) for q in self.tips]
        kinds = list(self.tip_kind)
        d, j = self.rim_tree.query(self.wall_xy)
        for v in np.flatnonzero(d - self.wall_r < 0.022).tolist():
            places.append(int(j[v]))
            kinds.append(int(self.wall_kind[v]))
        for _ in range(14):
            if not places:
                break
            order = np.argsort(places)
            here = np.array(places)[order]
            gap = np.diff(np.append(here, here[0] + n))
            k = int(np.argmax(gap))
            if gap[k] * self.around / n < p["arrive_gap_mm"]:
                break
            goal_at = int(here[k] + gap[k] * rng.uniform(0.38, 0.62)) % n
            goal = self.rim[goal_at]
            beside = [kinds[order[k]], kinds[order[(k + 1) % len(order)]]]
            low, top = p["arrive_from_mm"]
            out = goal - self.rim.mean(axis=0)
            out = out / np.hypot(*out)
            walls = np.flatnonzero(np.hypot(*(self.wall_xy - goal).T) < top + 0.1)
            best, cost = -1, 9.0
            for v in walls.tolist():
                way = self.wall_xy[v] - goal
                long = float(np.hypot(*way))
                if not low <= long <= top or np.hypot(*self.tangent[v]) < 0.5 or float(way @ out) < 0.35 * long:
                    continue
                one = long + 0.16 * beside.count(int(self.wall_kind[v])) + 0.05 * rng.random()
                if one < cost:
                    best, cost = v, one
            done = False
            if best >= 0:
                way = goal - self.wall_xy[best]
                aim = math.atan2(way[1], way[0])
                t = self.tangent[best]
                along = math.atan2(t[1], t[0])
                turn = math.atan2(math.sin(aim - along), math.cos(aim - along))
                turn = math.copysign(min(max(abs(turn), math.radians(38.0)), math.radians(80.0)), turn)
                heading = along + turn
                start = self.wall_xy[best] + (self.wall_r[best] + 0.001) * np.array([math.cos(heading), math.sin(heading)])
                done = self.arriving(start, heading, goal, best, False)
            places.append(goal_at if not done else int(self.rim_tree.query(self.tips[-1])[1]))
            kinds.append(int(self.wall_kind[best]) if best >= 0 else 0)

    def arriving(self, at: np.ndarray, heading: float, goal: np.ndarray, foot: int, run: bool) -> bool:
        """One vessel on its way to a place on the rim; whether it got there."""
        p, rng = self.p, self.rng
        wind = math.radians(p["self_wind_deg"])
        spec = dict(at=at.copy(), foot=foot, before=-1)
        own = len(self.points)
        far = float(np.hypot(*(goal - at)))
        way: list[np.ndarray] = []
        turns: list[float] = []
        gone, bend, reached = 0.0, 0.0, False
        while gone < 1.7 * far + 0.06:
            d, j = self.rim_tree.query(at)
            if d < 0.0075:
                reached = True
                break
            aim = goal if float(np.hypot(*(goal - at))) > 0.05 else self.rim[j]
            off = math.atan2(aim[1] - at[1], aim[0] - at[0]) - heading
            off = math.atan2(math.sin(off), math.cos(off))
            bend = p["self_keep"] * bend + wind * rng.standard_normal()
            heading += bend + min(max(p["arrive_pull"] * off, -0.3), 0.3)
            found = None
            for more in (0.0, 0.3, -0.3, 0.6, -0.6, 0.95, -0.95):
                q = at + self.STEP * np.array([math.cos(heading + more), math.sin(heading + more)])
                if self.room(q, spec, own, rim=False) >= min(p["arrive_clear"], 0.35 * gone + 0.004):
                    found = more
                    break
            if found is None:
                break
            heading += found
            at = at + self.STEP * np.array([math.cos(heading), math.sin(heading)])
            gone += self.STEP
            way.append(at)
            turns.append(heading)
        if len(way) * self.STEP < 0.024 and not reached:
            return False
        number = self.count
        self.count += 1
        before, first = -1, len(self.points)
        for q in way:
            self.boxes.setdefault((int(q[0] // self.BOX), int(q[1] // self.BOX)), []).append(len(self.points))
            self.points.append(q)
            self.parents.append(before)
            self.feet.append(foot)
            self.kinds.append(int(self.wall_kind[foot]))
            self.branch.append(number)
            self.run_out.append(run)
            self.sent.append(True)
            before = len(self.points) - 1
        if reached:
            self.tips.append(way[-1] if way else at)
            self.tip_kind.append(int(self.wall_kind[foot]))
        side = 1 if rng.random() < 0.5 else -1
        s, total = p["self_every_twig"] * rng.uniform(0.6, 1.6), len(way) * self.STEP
        while s < total - 0.05:
            k = min(int(s / self.STEP), len(way) - 1)
            size = self.length(max(0.35 * (total - s), 0.10))
            if float(self.rim_tree.query(way[k])[0]) > p["arrive_bare_mm"]:
                self.push(size, dict(
                    at=way[k].copy(), heading=turns[k] + side * self.angle(size), before=first + k, foot=foot,
                    long=size, generation=2, run=False, host=number,
                ))
            side = -side if rng.random() < 0.72 else side
            s += p["self_every_twig"] * rng.uniform(0.7, 1.9)
        return reached

    def push(self, size: float, spec: dict[str, Any]) -> None:
        self.tie += 1
''')
put('''    def room(self, q: np.ndarray, spec: dict[str, Any], own: int) -> float:
''', '''    def room(self, q: np.ndarray, spec: dict[str, Any], own: int, rim: bool = True) -> float:
''')
put('''        if self.zone is not None:
            away = min(away, float(self.zone.query(q)[0]))
        i, j = int(q[0] // self.BOX), int(q[1] // self.BOX)
        port = spec["at"]
''', '''        if self.zone is not None and rim:
            away = min(away, float(self.zone.query(q)[0]) - max(self.p["self_rim_mm"] - 0.03, 0.0))
        i, j = int(q[0] // self.BOX), int(q[1] // self.BOX)
        port = spec["at"]
''')
put('''            self.run_out.append(bool(spec["run"]))
            before = len(self.points) - 1
''', '''            self.run_out.append(bool(spec["run"]))
            self.sent.append(False)
            before = len(self.points) - 1
''')
put('''        um = np.where(run, um + ease * np.maximum(wall - um, 0.0), np.minimum(um, 0.8 * wall))
''', '''        self.sent_ = np.array(self.sent, dtype=bool)
        if self.arrive and self.sent_.any():
            d, _ = self.rim_tree.query(self.xy)
            um = np.where(self.sent_, np.maximum(um, np.interp(d, (0.0, 0.35), p["arrive_um"])), um)
        um = np.where(run, um + ease * np.maximum(wall - um, 0.0), np.minimum(um, 0.8 * wall))
''')

# --- the rim from tip to tip
put('''        if p["twig_forks_apart"] > 0.0:
''', '''        if int(p["arrive"]) and p["twigs_from"] == "self" and outline is not None:
            did["arrivals"] = len(s.tips)
            did["arrivals_of_kind"] = [s.tip_kind.count(1), s.tip_kind.count(2)]
            if int(p["rim_chords"]) and len(s.tips) >= 3:
                close = [np.asarray(q) for q in s.tips]
                d_, j_ = s.rim_tree.query(wall_xy)
                last_ = -99
                for v_ in np.flatnonzero(d_ - wall_r < 0.012).tolist():
                    if abs(int(j_[v_]) - last_) > 40:
                        close.append(s.rim[int(j_[v_])])
                        last_ = int(j_[v_])
                outline = rim_of_tips(outline, np.array(close), np.random.default_rng(int(p["seed"]) + 7301), p)
        if p["twig_forks_apart"] > 0.0:
''')
put('''                s.um[: s.n] >= p["ways_twigs_um"] if p["twigs_from"] in ("simple", "self", "base")
                else np.zeros(s.n, dtype=bool)
            )
''', '''                s.um[: s.n] >= p["ways_twigs_um"] if p["twigs_from"] in ("simple", "self", "base")
                else np.zeros(s.n, dtype=bool)
            )
            if int(p["arrive"]) and p["twigs_from"] == "self":
                wide_twig |= s.sent_
''')
# --- the distance between lines may grow next to the rim beyond the three fixed scales
put('''    if p["stem_wider"] > 0.0 or p["between_spread"] > 0.18:
''', '''    if p["stem_wider"] > 0.0 or p["between_spread"] > 0.18 or p["near_wider"] > 0.3:
''')
put('''        high = math.ceil(math.log(min(float(np.quantile(closer, 0.98)), 3.0)) / 0.2)
''', '''        high = math.ceil(math.log(min(float(np.quantile(closer, 0.98 if p["near_wider"] <= 0.3 else 0.9985)), 3.0)) / 0.2)
''')
(S / "comb_v26.py").write_text(text, encoding="utf-8")
print("comb_v26.py,", text.count("\\n"), "lines")
