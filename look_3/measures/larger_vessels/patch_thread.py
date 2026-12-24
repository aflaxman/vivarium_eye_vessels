"""python patch_thread.py SRC : threads whose strands have like lumens, and thinner ties, into a trial copy."""
import sys, re
from pathlib import Path
R = Path(sys.argv[1]) / "vivarium_eye_vessels/retina"
def put(name, old, new, count=1):
    p = R / name; t = p.read_text(); assert t.count(old) == count, (name, old[:60], t.count(old)); p.write_text(t.replace(old, new))
put("lines.py", "    lumen_held: tuple[float, float] = (0.75, 1.35)  # that factor is held between these\n", "    lumen_held: tuple[float, float] = (0.75, 1.35)  # that factor is held between these\n    lumen_along: float = 0.0  # mm along a thread over which that factor stays alike\n    lumen_tie: float = 1.0  # the lumen of a strand that ties two threads, over that of a thread\n")
put("lines.py", "    strand, strands, _, _, _ = beds.chains(len(whole.x), a, b, held)\n    x, y = 0.5 *", "    strand, strands, _, end_a, end_b = beds.chains(len(whole.x), a, b, held)\n    x, y = 0.5 *")
put("lines.py", """    own = np.exp(rule.lumen_sd * tissue.normal_of(tissue.rehash(least))[strand])
""", """    of_strand = tissue.normal_of(tissue.rehash(least))
    tie = np.zeros(strands, dtype=bool)
    if rule.lumen_along > 0.0 or rule.lumen_tie != 1.0:
        of_strand, tie = _of_the_threads(
            whole, held, strand, end_a, end_b, of_strand, rule.lumen_along
        )
    own = np.exp(rule.lumen_sd * of_strand[strand])
""")
put("lines.py", "        radius=0.5 * lumen * rule.lumen * own * wide,\n", "        radius=0.5 * lumen * rule.lumen * own * wide * np.where(tie[strand], rule.lumen_tie, 1.0),\n")
put("lines.py", "def _pieces(\n    key: np.uint64,\n    whole: _Whole,", '''_THREAD_LOOK, _THREAD_TURN = 0.03, math.cos(math.radians(40.0))


def _of_the_threads(
    whole: _Whole,
    held: np.ndarray,
    strand: np.ndarray,
    end_a: np.ndarray,
    end_b: np.ndarray,
    of_strand: np.ndarray,
    along: float,
) -> tuple[np.ndarray, np.ndarray]:
    """The number of every strand with those of the strands of its thread, and which strands
    are ties. At a junction the two strands that go on straightest are one thread."""
    a, b, n, m = whole.a, whole.b, len(whole.x), len(end_a)
    long = np.bincount(strand, np.hypot(whole.x[a] - whole.x[b], whole.y[a] - whole.y[b]), m)
    at = np.bincount(np.r_[a, b], minlength=n)
    through = (at == 2) & ~held
    order = np.argsort(np.r_[a, b], kind="stable")
    of_piece = np.r_[np.arange(len(a)), np.arange(len(a))][order]
    first = np.r_[0, np.cumsum(at)]
    # every end of a strand: its junction, its first piece, and the way it takes from there
    node, piece = np.r_[a, b], np.r_[np.arange(len(a)), np.arange(len(a))]
    ends = np.flatnonzero(~through[node])
    node, piece = node[ends], piece[ends]
    here, by = np.where(a[piece] == node, b[piece], a[piece]), piece.copy()
    for _ in range(8):
        go = through[here] & (np.hypot(whole.x[here] - whole.x[node], whole.y[here] - whole.y[node]) < _THREAD_LOOK)
        if not go.any():
            break
        one, two = of_piece[first[here[go]]], of_piece[first[here[go]] + 1]
        by[go] = np.where(one == by[go], two, one)
        here[go] = np.where(a[by[go]] == here[go], b[by[go]], a[by[go]])
    ux, uy = whole.x[here] - whole.x[node], whole.y[here] - whole.y[node]
    size = np.maximum(np.hypot(ux, uy), 1e-12)
    ux, uy = ux / size, uy / size
    by_node = np.argsort(node, kind="stable")
    borders = np.flatnonzero(np.r_[True, node[by_node][1:] != node[by_node][:-1], True])
    partner = np.full(len(node), -1, np.int64)
    for low, high in zip(borders[:-1], borders[1:]):
        here_ends = by_node[low:high]
        if len(here_ends) < 2 or held[node[here_ends[0]]]:
            continue
        pairs = sorted(
            (ux[i] * ux[j] + uy[i] * uy[j], i, j)
            for k, i in enumerate(here_ends)
            for j in here_ends[k + 1 :]
        )
        for turned, i, j in pairs:
            if turned > -_THREAD_TURN:
                break
            if partner[i] < 0 and partner[j] < 0:
                partner[i], partner[j] = j, i
    # the two ends of every strand
    of_end = strand[piece]
    by_strand = np.argsort(of_end, kind="stable")
    count = np.bincount(of_end, minlength=m)
    start = np.r_[0, np.cumsum(count)]
    two_ends = np.full((m, 2), -1, np.int64)
    has = count >= 1
    two_ends[has, 0] = by_strand[start[:-1][has]]
    has = count >= 2
    two_ends[has, 1] = by_strand[start[:-1][has] + 1]
    other = np.full(len(node), -1, np.int64)
    whole_ones = count == 2
    other[two_ends[whole_ones, 0]] = two_ends[whole_ones, 1]
    other[two_ends[whole_ones, 1]] = two_ends[whole_ones, 0]
    loose = np.zeros((m, 2), dtype=bool)
    for side in (0, 1):
        end = two_ends[:, side]
        there = end >= 0
        loose[there, side] = (partner[end[there]] < 0) & ~held[node[end[there]]]
    tie = loose.all(axis=1)
    if along <= 0.0:
        return of_strand, tie
    weight = np.maximum(long, 1e-6)
    total, squares = weight * of_strand, weight**2
    for side in (0, 1):
        end, gone = two_ends[:, side].copy(), 0.5 * long
        for _ in range(60):
            go = np.flatnonzero((end >= 0) & (gone < 3.0 * along))
            if not len(go):
                break
            beside = partner[end[go]]
            end[go[beside < 0]] = -1
            go, beside = go[beside >= 0], beside[beside >= 0]
            that = of_end[beside]
            w = np.maximum(long[that], 1e-6) * np.exp(-(gone[go] + 0.5 * long[that]) / along)
            total[go] += w * of_strand[that]
            squares[go] += w**2
            gone[go] += long[that]
            end[go] = other[beside]
    return total / np.sqrt(squares), tie


def _pieces(
    key: np.uint64,
    whole: _Whole,''')
put("bed_params.py", "    line_lumen_sd=0.0435,\n", "    line_lumen_sd=0.0435,\n    line_lumen_along=0.0,\n    line_lumen_tie=1.0,\n")
t = (R / "bed_params.py").read_text(); print([l for l in t.splitlines() if "deep_line_lumen" in l or "middle_line_lumen" in l])
