"""The two rules of the larger vessels, in the package's form, onto a copy of the package: python patch_p.py ROOT (the folder that holds vivarium_eye_vessels)"""
import sys
R = sys.argv[1] + "/vivarium_eye_vessels/retina/"


def put(f, pairs):
    t = open(R + f).read()
    for a, b in pairs:
        assert t.count(a) == 1, (f, t.count(a), a[:80]); t = t.replace(a, b)
    open(R + f, "w").write(t)


put("tissue.py", [('''    "crown_way": 52056,  # and how a branch strays from step to step
''', '''    "crown_way": 52056,  # and how a branch strays from step to step
    # the drawn vessels of a field with side trees
    "eddy": 52057,  # the places about which they are turned, by how much and how far
''')])
put("bed_params.py", [('''    side_tree_away_mm=(2.0, 3.6),
''', '''    side_tree_away_mm=(2.0, 3.6),
    # radians: and they are turned about places of the tissue, one in every cell of a lattice,
    # whole at the place and less away from it: the standard deviation of that turn; 0: they
    # are not
    side_tree_eddy=0.72,
    # mm: the distance from such a place at which its turn has fallen to 0.61 of it, as a rule
    side_tree_eddy_mm=0.42,
    # mm: the spacing of the lattice, and how far from the fovea these places lie
    side_tree_eddy_every=0.9,
    side_tree_eddy_within=2.6,
'''), ('''    side_tree_leave_sd=9.0,
''', '''    side_tree_leave_sd=9.0,
    # mm: within so much of its place along the vessel a branch leaves where the vessel turns
    # most away from the side of the branch; 0: it leaves at that place
    side_tree_bend_within=0.08,
''')])
put("side_trees.py", [('''    leave_sd: float = 9.0  # spread of that angle
''', '''    leave_sd: float = 9.0  # spread of that angle
    bend_within: float = 0.08  # how far along a branch looks for a bend to leave from
'''), ('''_ONE = 1
''' if False else '''# Two branches at the two sides of a drawn vessel face each other below this share of
''', '''# mm: the turn of a vessel at a place is that between the way to it over so much and the way
# on; and what a place loses as a place to leave from by lying as far off as it may (radians).
_A_BEND = 0.06
_OFF_ITS_PLACE = 0.03
_PLACES_ASKED = 9  # places along a vessel among which a branch chooses its bend
# Two branches at the two sides of a drawn vessel face each other below this share of
'''), ('''        self._by, tops, self._begin, self._end = vessels.paths()
''', '''        self._by, tops, self._begin, self._end = vessels.paths()
        self._xy = vessels.xy
'''), ('''            )
        return self._by[low]


class _Raster:''', '''            )
        return self._by[low]

    def at_a_bend(
        self, path: np.ndarray, way: np.ndarray, side: int, within: float
    ) -> np.ndarray:
        """The node of a path at which a branch on a side (1 left, -1 right) leaves whose
        place lies ``way`` mm from the top: of the places within ``within`` mm of that the
        one at which the path turns most away from the side. With 0 it is that place."""
        if not within or not len(path):
            return self.node_at(path, way)

        def place(to: np.ndarray) -> np.ndarray:
            return self._xy[self.node_at(path, np.clip(to, 0.0, self.length[path]))]

        best, most = way, np.full(len(way), -np.inf)
        for share in np.linspace(-1.0, 1.0, _PLACES_ASKED):
            to = np.clip(way + share * within, 0.0, self.length[path])
            here = place(to)
            came, goes = here - place(to - _A_BEND), place(to + _A_BEND) - here
            turn = _turn(came, goes)
            merit = -side * turn - _OFF_ITS_PLACE * abs(share)
            better = merit > most
            best, most = np.where(better, to, best), np.where(better, merit, most)
        return self.node_at(path, best)


class _Raster:'''), ('''def _signed(size: float, least: float, most: float) -> float:
''', '''def _turn(came: np.ndarray, goes: np.ndarray) -> np.ndarray:
    """By how much a way (n, 2) turns from another, radians, to the left above 0; 0 where one
    of the two has no length."""
    across = came[:, 0] * goes[:, 1] - came[:, 1] * goes[:, 0]
    return np.arctan2(across, (came * goes).sum(axis=1))


def _signed(size: float, least: float, most: float) -> float:
'''), ('''                if len(live):
                    node = paths.node_at(live, way[live])
''', '''                if len(live):
                    node = paths.at_a_bend(live, way[live], side, r.bend_within)
'''), ('''            path, stretch, way = path[on], stretch[on], way[on]
            node = paths.node_at(path, way)
''', '''            path, stretch, way = path[on], stretch[on], way[on]
            node = paths.at_a_bend(path, way, side, r.bend_within)
'''), ('''            of, stretch, step = of[on], stretch[on], step[on]
            node = nodes[begin[of] + step]
''', '''            of, stretch, step = of[on], stretch[on], step[on]
            step = self._at_a_bend(nodes, begin[of], steps[of], step, side)
            node = nodes[begin[of] + step]
'''), ('''    def _run_filling(
        self,
        begun: _Filling,
''', '''    def _at_a_bend(
        self,
        nodes: np.ndarray,
        begin: np.ndarray,
        steps: np.ndarray,
        step: np.ndarray,
        side: int,
    ) -> np.ndarray:
        """For branches of a side that leave branches of the filling at a ``step``, the step
        within ``bend_within`` of it at which the host turns most away from the side, as
        :meth:`_Paths.at_a_bend` has it for a drawn vessel. ``nodes`` are the nodes of the
        hosts one after the other, and a host has ``steps`` of them from ``begin`` on."""
        r = self.rule
        most_off = int(round(r.bend_within / r.step))
        if not most_off or not len(step):
            return step
        over = max(1, int(round(_A_BEND / r.step)))
        heading = self.nodes["heading"]
        best, most = step, np.full(len(step), -np.inf)
        for off in np.unique(np.round(np.linspace(-most_off, most_off, _PLACES_ASKED))):
            to = np.clip(step + int(off), 4, steps - 1)
            after = heading[nodes[begin + np.minimum(to + over, steps - 1)]]
            turn = _wrapped(after - heading[nodes[begin + np.maximum(to - over, 0)]])
            merit = -side * turn - _OFF_ITS_PLACE * abs(off) / most_off
            better = merit > most
            best, most = np.where(better, to, best), np.where(better, merit, most)
        return best

    def _run_filling(
        self,
        begun: _Filling,
''')])
put("wiring.py", [('''        away: float = 0.0,
        away_mm: tuple[float, float] = (0.0, math.inf),
    ) -> None:
''', '''        away: float = 0.0,
        away_mm: tuple[float, float] = (0.0, math.inf),
        eddy: float = 0.0,
        eddy_mm: float = 0.42,
        eddy_every: float = 0.9,
        eddy_within: float = 2.6,
    ) -> None:
'''), ('''            for stream in ("warp_x", "warp_y")
        )

    def _room(''', '''            for stream in ("warp_x", "warp_y")
        )
        self.eddies = np.zeros((0, 4))
        if eddy:
            self.eddies = self._drawn_eddies(key, eddy, eddy_mm, eddy_every, eddy_within)

    def _drawn_eddies(
        self, key: np.uint64, turn: float, width: float, every: float, within: float
    ) -> np.ndarray:
        """The eddies of the tissue, one a row: the place (mm) about which one turns, its turn
        (radians) and its width (mm)."""
        stream = tissue.STREAMS["eddy"]
        box = (-within, within, -within, within)
        at, i, j = tissue.lattice(key, stream, every, box, _EDDY_JITTER)
        room, _ = self._room(at[:, 0], at[:, 1])
        of_turn, of_width = (
            np.clip(tissue.hash_normal(key, stream, i, j, draw), -_EDDY_MOST, _EDDY_MOST)
            for draw in (1, 2)
        )
        width = width * np.exp(_EDDY_UNEVEN * of_width)
        width = np.minimum(width, room / _EDDY_FROM_WHAT_STAYS)
        there = (np.hypot(at[:, 0], at[:, 1]) <= within) & (width > _EDDY_LEAST)
        return np.column_stack([at, turn * of_turn, width])[there]

    def _room('''), ('''        angle = angle + self.away * (1.0 - t * t * (3.0 - 2.0 * t)) * np.sin(2.0 * angle)
        return far * np.cos(angle), far * np.sin(angle)

    def moved(''', '''        angle = angle + self.away * (1.0 - t * t * (3.0 - 2.0 * t)) * np.sin(2.0 * angle)
        return far * np.cos(angle), far * np.sin(angle)

    def eddied(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Where the places ``x``, ``y`` (mm, one-dimensional arrays) lie when they are turned
        by the eddies too, one after the other, before they are displaced."""
        x, y = self.turned(x, y)
        for at_x, at_y, turn, width in self.eddies.tolist():
            from_x, from_y = x - at_x, y - at_y
            off = (from_x * from_x + from_y * from_y) / (2.0 * width * width)
            near = np.flatnonzero(off < _EDDY_ENDS)
            by = turn * np.exp(-off[near])
            along, across = np.cos(by), np.sin(by)
            from_x, from_y = from_x[near], from_y[near]
            x[near] = at_x + along * from_x - across * from_y
            y[near] = at_y + across * from_x + along * from_y
        return x, y

    def moved('''), ('''        """Where the places ``x``, ``y`` (mm, one-dimensional arrays) come to lie."""
        x, y = self.turned(x, y)
''', '''        """Where the places ``x``, ``y`` (mm, one-dimensional arrays) come to lie."""
        x, y = self.eddied(x, y)
'''), ('''        """How much the displacement changes at the places to which the turn brings ``x`` and
        ``y`` (mm, one-dimensional arrays), in mm a mm over a small step in the direction in
''', '''        """How much the displacement changes at the places to which the turns bring ``x`` and
        ``y`` (mm, one-dimensional arrays), in mm a mm over a small step in the direction in
'''), ('''        The turn is no part of it: it is one-to-one by itself."""
        x, y = self.turned(x, y)
''', '''        The turns are no part of it: each of them is one-to-one by itself."""
        x, y = self.eddied(x, y)
'''), ('''        p["side_tree_away"],
        p["side_tree_away_mm"],
    )
''', '''        p["side_tree_away"],
        p["side_tree_away_mm"],
        p["side_tree_eddy"],
        p["side_tree_eddy_mm"],
        p["side_tree_eddy_every"],
        p["side_tree_eddy_within"],
    )
'''), ('''# mm: farther from the fovea than this no place lies inside an avascular zone''', '''# Of an eddy of the drawn vessels: how far its place strays in its lattice (spacings); the
# spread of the logarithm of its width, and how many standard deviations its turn and its
# width are off at the most; what the avascular zone and the nerve head lie away from its
# place at the least, in widths, and the narrowest that there is (mm); and how far off it
# ends, the square of the distance over twice that of the width.
_EDDY_JITTER = 0.3
_EDDY_UNEVEN = 0.2
_EDDY_MOST = 2.0
_EDDY_FROM_WHAT_STAYS = 3.0
_EDDY_LEAST = 0.12
_EDDY_ENDS = 32.0
# mm: farther from the fovea than this no place lies inside an avascular zone''')])
