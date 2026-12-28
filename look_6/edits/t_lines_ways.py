NEW = '''##############################################
# The ways to the feet of the veins          #
##############################################

# A crown of a collecting venule, two straight branches on one foot, and the numbers of ways
# with which a line begins where 0.0009 mm^2 of the bed have come together and what lies more
# than half a mm from both branches drains nowhere. The box holds much of both.
FOOT: Point = (0.4, 0.4)
CROWN = (
    Vessel(VEIN, 0.006, FOOT, (0.52, 0.46)),
    Vessel(VEIN, 0.006, FOOT, (0.30, 0.31)),
)
WAYS = downhill.Rule(
    from_mm2=0.0009, road=0.7, reach=0.5, weak=0.0, weak_mm=(0.3, 1.2), edge_mm=0.1
)
A_LONG_BOX: Box = (0.0, 2.4, 0.0, 0.8)


def test_where_no_vein_is_near_a_line_is_a_ridge_whatever_ways_are_told() -> None:
    """A bed is that of the ridges, bit for bit, where it is told of no ways, or of ways of which
    none is a line (``from_mm2`` 0), or where the branches are those of an artery. With ways it
    is another one about the crown of a vein, and from 1.0 mm beyond the branches of that crown
    on, twice as far as it reaches, it is that of the ridges again, piece for piece."""
    banks, rule = banks_of(*CROWN), numbers()
    given = dict(rule=rule, box=A_LONG_BOX)
    on_ridges = laid(banks, **given)
    none_is_a_line = dataclasses.replace(WAYS, from_mm2=0.0)
    assert digest(laid(banks, **given, ways=none_is_a_line)) == digest(on_ridges)
    of_an_artery = banks_of(*(dataclasses.replace(one, kind=ARTERY) for one in CROWN))
    with_ways, without = (laid(of_an_artery, **given, ways=ways) for ways in (WAYS, None))
    assert digest(with_ways) == digest(without) != digest(on_ridges)

    def beyond(bed: beds.Bed, x: float) -> Pieces:
        return {(one, other) for one, other in as_pieces(bed) if min(one[0], other[0]) > x}

    drained = laid(banks, **given, ways=WAYS)
    near, far = ((beyond(drained, x), beyond(on_ridges, x)) for x in (0.0, 1.52))
    assert len(near[0] & near[1]) < 0.7 * len(near[1])
    assert far[0] == far[1] and len(far[0]) > 100


def test_the_lines_of_a_bed_that_drains_run_to_the_foot_and_join() -> None:
    """Between 0.15 and 0.38 mm from a foot the lines that are ways run towards it, where those
    that are ridges run anywhere. They join on the way: the nearer to the foot, the fewer they
    are, and what is found about it is a few small trees and not many pieces. Each of these
    stands on a branch, by one node, and holds no ring but where two ways ran so near to each
    other that they were taken for one."""
    rule = numbers(**AS_FOUND, wander_deg=0.0, wiggle_deg=0.0, beyond_uneven=0.0)
    towards, parts, junctions, rings, open_ends = [], [], [], [], []
    for ways in (None, WAYS):
        bed = laid(banks_of(*CROWN), rule, ways=ways)
        found = lines_of(bed)
        x, y = found.x - FOOT[0], found.y - FOOT[1]
        away = np.hypot(x, y)
        some = (away > 0.15) & (away < 0.38)
        cosine = np.abs(x * found.way_x + y * found.way_y)[some] / away[some]
        towards.append(cosine.sum() / found.long[some].sum())
        at, a, b, stands = graph_of(bed)
        off = np.hypot(*(at - FOOT).T)
        within = (off[a] < 0.38) & (off[b] < 0.38)
        a, b = a[within], b[within]
        pieces = np.bincount(np.r_[a, b], minlength=len(at))
        part = parts_of(len(at), a, b)
        held = np.unique(part[pieces > 0])
        parts.append(len(held))
        junctions.append(int((pieces > 2).sum()))
        rings.append(len(a) - int((pieces > 0).sum()) + len(held))
        open_ends.append(int(((pieces == 1) & ~stands & (off < 0.37)).sum()))
        across = [
            int(((off[a] < far) != (off[b] < far)).sum()) for far in (0.10, 0.20, 0.30, 0.37)
        ]
        if ways is not None:
            assert across == sorted(across) and across[-1] > 2 * across[0] > 20
            on_a_branch = np.bincount(part[stands & (pieces > 0)], minlength=len(at))[held]
            assert (on_a_branch >= 1).mean() > 0.8
    assert towards[0] < 0.7 and towards[1] > 0.85
    assert parts[1] < 0.2 * parts[0] and junctions[1] > 5 * junctions[0]
    assert rings[1] <= 3 and open_ends[1] < 0.3 * open_ends[0]


def test_a_crown_beyond_the_box_draws_lines_as_one_inside_it() -> None:
    """A foot whose branches the box does not hold can be told beside the banks: its lines are
    those that the same branches give as banks, piece for piece, and others than without it. Of
    what is told so an artery says nothing of a way."""
    beside = banks_of(Vessel(ARTERY, 0.012, (0.2, -0.1), (0.2, 0.9)))
    crown = (Vessel(VEIN, 0.006, (0.90, 0.40), (0.99, 0.52)),)
    given = dict(rule=numbers(), box=(0.0, 0.8, 0.0, 0.8), ways=WAYS)
    nothing = as_pieces(laid(beside, **given))
    told = as_pieces(laid(beside, **given, beyond=banks_of(*crown)))
    assert told == as_pieces(laid(beside.and_those(banks_of(*crown)), **given))
    assert len(told - nothing) > 0.3 * len(told)
    of_an_artery = banks_of(*(dataclasses.replace(one, kind=ARTERY) for one in crown))
    assert as_pieces(laid(beside, **given, beyond=of_an_artery)) == nothing


def test_what_a_bed_that_drains_asks_of_its_ways(monkeypatch: pytest.MonkeyPatch) -> None:
    """The steps of a bed with ways, held at what each hands to the next. The flow is asked for
    the cells of the lattice, with the nodes of the veins of the bed and those beyond it, each
    with its parent, with the inner edge and with the numbers of the ways. Where the bed has a
    direction in which it drains, the lines have that and what they stray from it; there the
    noise is filtered along it by ``steer`` itself, beside a wall and the inner edge as well.
    Elsewhere both are those of a bed without ways. A way is asked for with that direction and
    that noise and may run where a line may stand outside the inner edge; and where a branch
    lies within reach the lines are cells of a way, and elsewhere of a ridge."""
    asked: dict[str, tuple[Any, ...]] = {}

    def heard(module: Any, name: str) -> None:
        of_the_module = getattr(module, name)

        def step(*given: Any) -> Any:
            asked[name] = (*given, of_the_module(*given))
            return asked[name][-1]

        monkeypatch.setattr(module, name, step)

    heard(downhill, "towards_the_feet")
    heard(downhill, "streams")
    heard(lines, "_heights")

    def outside(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.hypot(x - 1.1, y - 0.4) - 0.2

    def left_of_a_line(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return x < 1.5

    artery = Vessel(ARTERY, 0.012, (-0.3, 0.7), (1.9, 0.7))
    inside = banks_of(CROWN[0], artery, CROWN[1])
    far = banks_of(artery, Vessel(VEIN, 0.006, (0.1, 1.0), (0.2, 0.9)))
    rule = numbers(**AS_FOUND, beyond_uneven=0.0)
    given = dict(outside=outside, stands=left_of_a_line, beyond=far)
    laid(inside, rule, **given)
    without = {name: value for name, value in asked.items()}
    assert set(without) == {"_heights"}
    bed = laid(inside, rule, **given, ways=WAYS)

    side, first, shape, x, y, parent, edge, ways, flow = asked["towards_the_feet"]
    assert (side, first, shape) == (CELL, (0, 0), (320, 160)) and ways is WAYS
    veins = [banks_of(CROWN[0]), banks_of(CROWN[1]), banks_of(Vessel(VEIN, *far_vein(far)))]
    assert np.array_equal(x, np.concatenate([one.x for one in veins]))
    assert np.array_equal(y, np.concatenate([one.y for one in veins]))
    before = np.cumsum([0] + [len(one.x) for one in veins])
    due = [np.where(one.parent < 0, -1, one.parent + k) for one, k in zip(veins, before)]
    assert np.array_equal(parent, np.concatenate(due))
    at = np.array([0.3, 1.1]), np.array([0.2, 0.4])
    assert np.array_equal(edge(*at), outside(*at))

    grid_x, grid_y = np.meshgrid(
        CELL * (np.arange(320) + 0.5), CELL * (np.arange(160) + 0.5), indexing="ij"
    )
    strays = math.radians(9.14) * noise_there("line_wander", (0.50, 1.10), grid_x, grid_y)
    strays += math.radians(6.87) * noise_there("line_wiggle", (0.10, 0.22), grid_x, grid_y)
    _, _, angle, between, steer, _, height = asked["_heights"]
    _, _, other_angle, other_between, other_steer, _, _ = without["_heights"]
    assert flow.runs.any() and not flow.runs.all() and flow.drains.any()
    np.testing.assert_allclose(
        (angle - strays)[flow.runs], flow.angle[flow.runs], rtol=0, atol=1e-12
    )
    assert np.array_equal(angle[~flow.runs], other_angle[~flow.runs])
    assert (steer[flow.runs] == rule.steer).all()
    assert np.array_equal(steer[~flow.runs], other_steer[~flow.runs])
    assert not np.allclose(other_steer[flow.runs], rule.steer)
    assert np.array_equal(between, other_between)

    of_flow, of_angle, of_height, allowed, of_side, of_ways, way = asked["streams"]
    assert of_flow is flow and of_ways is WAYS and of_side == CELL
    assert np.array_equal(of_angle, angle) and np.array_equal(of_height, height)
    may = left_of_a_line(grid_x, grid_y) & (outside(grid_x, grid_y) > 0.0)
    assert np.array_equal(allowed, may)
    ridge = (height > rule.level) & may
    line = skeletonize(np.where(flow.drains, way, ridge))
    nodes = ~bed.of_place
    i, j = (np.rint(v[nodes] / CELL - 0.5).astype(int) for v in (bed.x, bed.y))
    assert line[i, j].all() and nodes.sum() > 0.85 * line.sum()
    # and neither the ways alone nor the ridges alone are these lines
    assert not skeletonize(way)[i, j].all() and not skeletonize(ridge)[i, j].all()


def far_vein(banks: lines.Banks) -> tuple[float, Point, Point]:
    """The radius, the root and the tip of the last vessel of some banks."""
    root = int(np.flatnonzero(banks.parent < 0)[-1])
    ends = [(float(banks.x[k]), float(banks.y[k])) for k in (root, -1)]
    return float(banks.radius[root]), ends[0], ends[1]


'''
MARK = '''##############################################
# The lines as they are found                #
##############################################
'''
