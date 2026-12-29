E = [
('''def _laid_flat(x: np.ndarray, y: np.ndarray, around: float, turns: int = 0) -> np.ndarray:
    """Where places lie, (n, 2), once the plane is a cone about the origin, on which a way round
    it is ``around`` times as long, and that cone is cut open and laid flat: as far from the
    origin as before, at ``around`` times their angle, ``turns`` times round it added. A place
    that comes to lie more than half round has none and is NaN."""
    far, angle = np.hypot(x, y), around * (np.arctan2(y, x) + 2.0 * math.pi * turns)
    far = np.where(np.abs(angle) <= math.pi, far, np.nan)
    return np.column_stack([far * np.cos(angle), far * np.sin(angle)])


''', '''def _laid_flat(far: np.ndarray, angle: np.ndarray, around: float) -> np.ndarray:
    """Where places, given by how ``far`` they lie from the origin and at which ``angle``, come to
    lie, (n, 2), once the plane is a cone about the origin, on which a way round it is ``around``
    times as long, and that cone is cut open and laid flat: as far from the origin as before, at
    ``around`` times their angle."""
    return np.column_stack([far * np.cos(around * angle), far * np.sin(around * angle)])


def _least(
    nodes: np.ndarray, of_node: np.ndarray, places: np.ndarray, rule: Rule
) -> tuple[np.ndarray, np.ndarray]:
    """What it costs to drain from every one of some ``places`` to that of the ``nodes``, both
    (n, 2), which costs it the least, where ``of_node`` is what a node costs from the place at
    which it lies, and whether one lies within reach."""
    most = 2.0 * rule.reach + rule.weak
    cost, near = np.full(len(places), most), np.zeros(len(places), dtype=bool)
    if len(nodes):
        of_node = np.r_[of_node, 0.0]  # one more, for a node that is none
        tree = cKDTree(nodes)
        nearest = np.arange(1, min(_NEAREST, len(nodes)) + 1)
        for k in range(0, len(places), _AT_ONCE):
            some = slice(k, k + _AT_ONCE)
            away, node = tree.query(places[some], k=nearest, distance_upper_bound=rule.reach)
            near[some] = np.isfinite(away[:, 0])
            cost[some] = np.minimum((away + of_node[node]).min(axis=1), most)
    return cost, near


'''),
('''    weak = np.clip((high - crown) / max(high - low, 1e-9), 0.0, 1.0)
    # what a node costs from the place at which it lies; one more for a node that is none
    of_node = np.r_[rule.road * along + rule.weak * weak, 0.0]
    most = 2.0 * rule.reach + rule.weak
    cost, near = np.full(len(places), most), np.zeros(len(places), dtype=bool)
    nodes = np.column_stack([x, y])
    if around < 1.0:
        # a node is there once for each way round the origin on which a place can come to it
        nodes = np.vstack([_laid_flat(x, y, around, turns) for turns in (0, -1, 1)])
        there = ~np.isnan(nodes[:, 0])
        nodes, of_node = nodes[there], np.r_[np.tile(of_node[:-1], 3)[there], 0.0]
        places = _laid_flat(*places.T, around)
    if len(nodes):
        tree = cKDTree(nodes)
        nearest = np.arange(1, min(_NEAREST, len(nodes)) + 1)
        for k in range(0, len(places), _AT_ONCE):
            some = slice(k, k + _AT_ONCE)
            away, node = tree.query(places[some], k=nearest, distance_upper_bound=rule.reach)
            near[some] = np.isfinite(away[:, 0])
            cost[some] = np.minimum((away + of_node[node]).min(axis=1), most)
    return cost, near
''', '''    weak = np.clip((high - crown) / max(high - low, 1e-9), 0.0, 1.0)
    of_node = rule.road * along + rule.weak * weak
    if around == 1.0:
        return _least(np.column_stack([x, y]), of_node, places, rule)
    cost, near = np.empty(len(places)), np.empty(len(places), dtype=bool)
    right = places[:, 0] >= 0.0
    # the places on either side of the origin, each with the cone cut open on the other side: so
    # none lies more than a quarter round from the middle of what is laid flat, and a node is
    # there on every way round that is no more than half round from one of them
    for ours, turned in ((right, 1.0), (~right, -1.0)):
        far, angle = np.hypot(x, y), np.arctan2(turned * y, turned * x)
        angle = np.concatenate([angle, angle - 2.0 * math.pi, angle + 2.0 * math.pi])
        there = np.abs(angle) <= 1.5 * math.pi
        nodes = _laid_flat(np.tile(far, 3)[there], angle[there], around)
        px, py = turned * places[ours].T
        flat = _laid_flat(np.hypot(px, py), np.arctan2(py, px), around)
        cost[ours], near[ours] = _least(nodes, np.tile(of_node, 3)[there], flat, rule)
    return cost, near
'''),
]
