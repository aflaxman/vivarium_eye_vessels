"""python patch_threads.py PACKAGE: the lumens of whole threads and of ties (``line_lumen_along``, ``line_lumen_tie``) into retina/lines.py and retina/bed_params.py; PACKAGE is .../src/vivarium_eye_vessels"""
import sys
from pathlib import Path
R = Path(sys.argv[1]) / "retina"


def put(name, old, new):
    p = R / name; t = p.read_text(); assert t.count(old) == 1, (name, old[:70], t.count(old)); p.write_text(t.replace(old, new))


put("lines.py", """    lumen_held: tuple[float, float] = (0.75, 1.35)  # that factor is held between these
""", """    lumen_held: tuple[float, float] = (0.75, 1.35)  # that factor is held between these
    lumen_along: float = 0.0  # mm along a line over which its strands share that factor
    lumen_tie: float = 1.0  # so much of it has a strand that ties two lines, relative
""")
put("lines.py", """    strand, strands, _, _, _ = beds.chains(len(whole.x), a, b, held)
    x, y = 0.5 *""", """    strand, strands = beds.chains(len(whole.x), a, b, held)[:2]
    x, y = 0.5 *""")
put("lines.py", """    own = np.exp(rule.lumen_sd * tissue.normal_of(tissue.rehash(least))[strand])
    own = np.clip(own, *rule.lumen_held)
""", """    of_strand, ties = tissue.normal_of(tissue.rehash(least)), np.zeros(strands, dtype=bool)
    if rule.lumen_along > 0.0 or rule.lumen_tie != 1.0:
        going_on = _GoingOn.of(whole, held, strand, strands)
        of_strand, ties = going_on.shared(of_strand, rule.lumen_along), going_on.ties()
    own = np.exp(rule.lumen_sd * of_strand[strand])
    own = np.clip(own, *rule.lumen_held) * np.where(ties[strand], rule.lumen_tie, 1.0)
""")
put("lines.py", """def _pieces(
    key: np.uint64,
    whole: _Whole,""", '''# At a junction a line goes on by the strand that leaves the straightest, if it turns by less
# than the first of these; the way of a strand is that from the junction to its first node at
# least so far (mm) away, or to its end. And a strand shares the number of the strands of its
# line within so many times ``lumen_along`` of it.
_TURNS_LESS_THAN, _WAY_IS_READ, _SHARED_WITHIN = math.radians(40.0), 0.03, 3.0
_LEAST_LONG = 1e-6  # mm, of a strand as a weight


@dataclass(frozen=True, eq=False)
class _GoingOn:
    """How the strands of a bed go on in each other. Strand s has the ends 2 s and 2 s + 1.
    For every strand its length (mm), for every end that of the strand in which it goes on
    (-1 for none), and whether it ends on a line without going on."""

    long: np.ndarray
    on: np.ndarray
    ends_there: np.ndarray

    @classmethod
    def of(
        cls, whole: _Whole, held: np.ndarray, strand: np.ndarray, strands: int
    ) -> "_GoingOn":
        """The strands of ``beds.chains``, ``strand`` of every piece, between the junctions of
        the lines and the places, which are ``held``."""
        a, b, x, y, pieces = whole.a, whole.b, whole.x, whole.y, len(whole.a)
        nodes, count = np.r_[a, b], np.bincount(np.r_[a, b], minlength=len(x))
        through = (count == 2) & ~held
        # the pieces that stand on a node are side by side, those of a node from its ``first``
        standing = np.tile(np.arange(pieces), 2)[np.argsort(nodes, kind="stable")]
        first = np.r_[0, np.cumsum(count)]
        # the ends of the strands: a junction, the piece that leaves it and the node to which
        # the way of the strand is read
        at_end = np.flatnonzero(~through[nodes])
        node, piece = nodes[at_end], at_end % pieces
        order = np.lexsort((at_end, strand[piece]))
        node, piece = node[order], piece[order]
        second = np.r_[False, strand[piece][1:] == strand[piece][:-1]]
        end = 2 * strand[piece] + second
        to = np.where(a[piece] == node, b[piece], a[piece])
        going = np.flatnonzero(through[to])
        while len(going):
            far = np.hypot(x[to[going]] - x[node[going]], y[to[going]] - y[node[going]])
            going = going[far < _WAY_IS_READ]
            one, other = standing[first[to[going]]], standing[first[to[going]] + 1]
            piece[going] = np.where(one == piece[going], other, one)
            into = piece[going]
            to[going] = np.where(a[into] == to[going], b[into], a[into])
            going = going[through[to[going]]]
        way = np.arctan2(y[to] - y[node], x[to] - x[node])
        on = _straight_on(node, end // 2, way, ~held[node])
        of_end = np.full(2 * strands, -1, np.int64)
        of_end[end] = np.where(on >= 0, end[on], -1)
        ends_there = np.zeros(2 * strands, dtype=bool)
        ends_there[end] = (on < 0) & ~held[node] & (count[node] > 1)
        long = np.bincount(strand, np.hypot(x[a] - x[b], y[a] - y[b]), strands)
        return cls(long, of_end, ends_there)

    def ties(self) -> np.ndarray:
        """Which strands end on a line at both ends: those that tie two lines."""
        return self.ends_there[0::2] & self.ends_there[1::2]

    def shared(self, number: np.ndarray, along: float) -> np.ndarray:
        """A standard normal ``number`` of every strand, shared along the lines: the sum of
        those of the strands before and behind it, by their lengths and by the less the
        farther off (``along``, mm), as a standard normal number again."""
        if along <= 0.0:
            return number
        weight = np.maximum(self.long, _LEAST_LONG)
        total, squares = weight * number, weight**2
        for side in (0, 1):
            strand = np.arange(len(number))
            end, gone = 2 * strand + side, 0.5 * self.long
            while True:
                going = (self.on[end] >= 0) & (gone < _SHARED_WITHIN * along)
                strand, end, gone = strand[going], self.on[end[going]], gone[going]
                if not len(strand):
                    break
                here = end // 2
                weight = np.maximum(self.long[here], _LEAST_LONG)
                weight = weight * np.exp(-(gone + 0.5 * self.long[here]) / along)
                total[strand] += weight * number[here]
                squares[strand] += weight**2
                gone, end = gone + np.maximum(self.long[here], _LEAST_LONG), end ^ 1
        return total / np.sqrt(squares)


def _straight_on(
    node: np.ndarray, strand: np.ndarray, way: np.ndarray, may: np.ndarray
) -> np.ndarray:
    """For every end of a ``strand`` the one in which it goes on at its ``node``, or -1. Of
    all pairs of ends at a node that ``may`` go on, of two strands, the straightest is taken
    first; ``way`` is the direction in which an end leaves."""
    on = np.full(len(node), -1, np.int64)
    order = np.flatnonzero(may)
    order = order[np.argsort(node[order], kind="stable")]
    one, other = [], []
    for apart in range(1, int(np.bincount(node[order]).max(initial=0))):
        same = node[order[apart:]] == node[order[:-apart]]
        one.append(order[:-apart][same])
        other.append(order[apart:][same])
    if not one:
        return on
    i, j = np.concatenate(one), np.concatenate(other)
    turn = np.abs((way[i] - way[j]) % (2.0 * math.pi) - math.pi)
    small = (turn < _TURNS_LESS_THAN) & (strand[i] != strand[j])
    i, j = i[small], j[small]
    for k in np.argsort(turn[small], kind="stable"):
        if on[i[k]] < 0 and on[j[k]] < 0:
            on[i[k]], on[j[k]] = j[k], i[k]
    return on


def _pieces(
    key: np.uint64,
    whole: _Whole,''')
put("bed_params.py", "    line_lumen_sd=0.0435,\n", "    line_lumen_sd=0.0435,\n    line_lumen_along=0.0,\n    line_lumen_tie=1.0,\n")
put("bed_params.py", "    deep_line_lumen_sd=0.28,\n", "    deep_line_lumen_sd=0.28,\n    deep_line_lumen_along=0.0,\n    deep_line_lumen_tie=1.0,\n")
