def standing_interface(net: Any, seed: int, p: dict[str, Any], keep: float, gap: float, bed1: dict[str, Any] | None = None) -> dict[str, Any]:
    """THE SUPERFICIAL BED AND THE VESSELS BETWEEN BEDS AS THE BED READS THEM, when the prototype's own removal has run.

    ``id, x, y, z, ok``: the nodes that lie on a capillary of the superficial bed (two pieces of it meet there and
    nothing else), as they are written (assemble.courses displaces a node by the waviness of the tissue), with their
    depth, and ``ok``: a link may land here, because the node lies at least ``keep`` (a fifth) of the length of its
    vessel from both junctions of the vessel. ``dead``: the vessel of the node is one that the removal of the other beds left
    standing on no way (a landing there is no way to anything until an ear brings the vessel back onto one). ``lean``: what
    the bed hands on for the node (``bed1``: the nodes of the superficial bed with their lean, specification 3.1, step 9j: the
    way to a draining place less the way from a feeding place, by places and ways and no solve; 0 where it has none).
    ``lumens``: the pieces of the superficial bed and of the vessels between beds as lumens that a link must not pass
    through (ends in space, radius, the two nodes)."""
    links = net.links
    a, b, role, bed, kind = links["a"], links["b"], links["role"], links["bed"], links["kind"]
    n = net.count
    degree = np.bincount(np.r_[a, b], minlength=n)
    about = np.flatnonzero((role != TREE) & np.isin(bed, (SUPERFICIAL, CONNECTING)))
    nodes, inverse = np.unique(np.r_[a[about], b[about]], return_inverse=True)
    warp = T.Noise(seed, STREAMS["warp"], p["warp_lengths"], components=2)
    amplitude = 1e-3 * p["warp_um"] * net.warp[nodes]
    wx = net.x[nodes] + amplitude * warp(net.x[nodes], net.y[nodes], 0)
    wy = net.y[nodes] + amplitude * warp(net.x[nodes], net.y[nodes], 1)
    xyz = np.column_stack([wx, wy, net.z[nodes]])
    a3, b3 = xyz[inverse[: len(about)]], xyz[inverse[len(about) :]]
    radius = links["radius"][about]
    # a piece that assemble.courses cuts into several is written with a swing or a bow of up to 0.16 of its length: its lumen
    # is taken that much wider here, and it is cut into parts of at most 12.5 um so that no part is long
    span = np.linalg.norm(b3 - a3, axis=1)
    parts = np.maximum(1, np.ceil(span / p["piece"]).astype(np.int64))
    radius = radius + np.where(parts > 1, 0.16 * np.hypot(*(b3 - a3)[:, :2].T), 0.0)
    owner = np.repeat(np.arange(len(about)), parts)
    i = np.arange(len(owner)) - (np.cumsum(parts) - parts)[owner]
    t0, t1 = (i / parts[owner])[:, None], ((i + 1) / parts[owner])[:, None]
    lumens = Lumens(a3[owner] + t0 * (b3 - a3)[owner], a3[owner] + t1 * (b3 - a3)[owner], radius[owner], a[about][owner], b[about][owner], gap)
    # the nodes of capillaries of the superficial bed
    own = np.flatnonzero((bed == SUPERFICIAL) & (role != TREE))
    none = np.zeros(0)
    empty = dict(id=np.zeros(0, np.int64), x=none, y=none, z=none, ok=np.zeros(0, bool), dead=np.zeros(0, bool), lean=none, lumens=lumens)
    if len(own) == 0:
        return empty
    ea, eb = a[own], b[own]
    seg = np.hypot(net.x[ea] - net.x[eb], net.y[ea] - net.y[eb])
    chain, count, _, _, _ = SP.chains(n, ea, eb, degree != 2)
    length = np.bincount(chain, seg, minlength=count)
    junction = np.zeros(n, bool)
    junction[ea] = True
    junction[eb] = True
    junction &= degree != 2
    sources = np.flatnonzero(junction)
    near = np.full(n, np.inf)
    if len(sources):
        graph = coo_matrix((np.r_[seg, seg], (np.r_[ea, eb], np.r_[eb, ea])), shape=(n, n)).tocsr()
        near = dijkstra(graph, directed=True, indices=sources, min_only=True)
    vessel = np.zeros(n)
    vessel[ea] = length[chain]
    vessel[eb] = length[chain]
    plain = (kind[own] == CAPILLARY) & (role[own] == MESH)
    left = getattr(net, "left_on_no_way", None)
    flagged = left[own] if left is not None else np.zeros(len(own), bool)
    pieces_plain = np.bincount(np.r_[ea[plain], eb[plain]], minlength=n)
    on_capillary = (degree == 2) & (pieces_plain == 2)
    dead = np.bincount(np.r_[ea[flagged], eb[flagged]], minlength=n) > 0
    ok = on_capillary & (near >= keep * vessel - 1e-9)
    ids = np.flatnonzero(on_capillary)
    lean = np.zeros(n)
    if bed1 is not None and len(bed1["id"]):
        lean[np.asarray(bed1["id"], np.int64)] = np.asarray(bed1["lean"], float)
    pos = np.searchsorted(nodes, ids)
    return dict(id=ids, x=wx[pos], y=wy[pos], z=net.z[ids], ok=ok[ids], dead=dead[ids], lean=lean[ids], lumens=lumens)


def left_standing(net: Any) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """WHAT THE REMOVAL OF THE OTHER BEDS LEFT STANDING ON NO WAY, as the bed reads it: the two nodes of every such piece (a
    dead branch wider than the bound of that removal, which the prototype leaves and counts), and for every node of the
    graph whether a vessel that is not drawn and lies on a way stands on it."""
    links = net.links
    other = links["role"] != TREE
    left = getattr(net, "left_on_no_way", None)
    left = np.zeros(len(other), bool) if left is None else left
    k = np.flatnonzero(other & left)
    on_a_way = np.zeros(net.count, bool)
    live = other & ~left
    on_a_way[links["a"][live]] = True
    on_a_way[links["b"][live]] = True
    return links["a"][k], links["b"][k], on_a_way
