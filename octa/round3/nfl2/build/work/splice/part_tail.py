def _links(q: dict[str, Any], key: np.uint64, net: Any, standing: dict[str, Any], usable: np.ndarray, bed1_tree: cKDTree | None, walls: Walls, own: Lumens,
           own_cap: Lumens, along: Any, widest: float, gap: float, nx_: np.ndarray, ny_: np.ndarray, nz_: np.ndarray, lp: np.ndarray, part_n: np.ndarray,
           cap: dict[str, np.ndarray], n_cap: np.ndarray) -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
    """Item 7, off the nerve head: for every link point ``lp`` (in the order of the names) a link to a node of the superficial bed
    that may take one, within ``link_reach`` in the plane: the nearest that can be reached without passing a lumen (with
    ``link_sides``: of those the one that lies farthest to the side that the point wants, by its lean). Then, in ONE step: of two
    such links whose lumens would touch (two that land on one node touch there) the one whose point comes later by name is not
    made. Returns the points, their landings (numbers among the usable nodes) and the record."""
    bx, by, bz, bid, blean = (standing[k][usable] for k in ("x", "y", "z", "id", "lean"))
    none = np.zeros(0, np.int64)
    linked: dict[str, Any] = dict(points=int(len(lp)), no_edge_in_reach=0, every_edge_in_reach_behind_a_lumen=0, behind_a_join_alone=0, candidates=0, later_of_two_that_touch=0, of_these_on_one_landing=0)
    if len(lp) == 0 or len(usable) == 0 or bed1_tree is None:
        linked["no_edge_in_reach"] = int(len(lp))
        return none, none, linked
    k = min(int(q["link_tries"]), len(usable))
    dist, idx = bed1_tree.query(np.column_stack([nx_[lp], ny_[lp]]), k=k, distance_upper_bound=q["link_reach"] * (1 + 1e-12))
    dist, idx = dist.reshape(len(lp), -1), idx.reshape(len(lp), -1)
    found = np.isfinite(dist)
    linked["no_edge_in_reach"] = int((~found.any(axis=1)).sum())
    safe = np.where(found, idx, 0)
    # in the order of distance (to 1 nm), of two equal ones the landing with the smaller coordinates
    near_first = np.where(found, np.round(dist, 6), np.inf)
    if q["link_sides"]:
        # the link points of a part want the two sides of the superficial bed in turn: the first by a hash of the capillary
        pn = part_n[lp]
        rank = np.arange(len(lp)) - np.maximum.accumulate(np.where(np.r_[True, pn[1:] != pn[:-1]], np.arange(len(lp)), 0))
        turn = (H.hash01(key, H.STREAMS["rpc_side"], cap["sheet"], cap["ci"], cap["cj"]) < 0.5)[n_cap[lp]]
        want = np.where((rank % 2 == 0) == turn, 1.0, -1.0)  # +1: towards the arterioles (the largest lean), -1: towards the venules
        lean_first = np.where(found, -want[:, None] * np.round(blean[safe], 6), np.inf)
        order_k = np.lexsort((by[safe], bx[safe], near_first, lean_first), axis=1)
    else:
        order_k = np.lexsort((by[safe], bx[safe], near_first), axis=1)
    rows_ = np.arange(len(lp))[:, None]
    found, safe = found[rows_, order_k], safe[rows_, order_k]
    # A link is steep: the lumens in its way are asked piece by piece in space (drawn vessels; the superficial bed and the
    # vessels between beds; the capillaries of this bed). The pieces that meet the link at its two ends do not count, and
    # those next to them only when the link crosses them en face at one depth (Lumens.hit).
    first_clear = np.full(len(lp), -1, np.int64)
    join_alone = np.zeros(len(lp), bool)
    for c_ in range(found.shape[1]):
        r_ = np.flatnonzero((first_clear < 0) & found[:, c_])
        if len(r_) == 0:
            break
        node, land = lp[r_], safe[r_, c_]
        a3, b3, v = pieces_of(nx_[node], ny_[node], nz_[node], bx[land], by[land], bz[land])
        bad = walls.hit3(a3, b3)
        bad |= standing["lumens"].hit(a3, b3, widest, bid[land][v][:, None], _neighbours(net, bid[land])[v])
        beside = np.column_stack([along(node, -1), along(node, 1)])[v]
        bad |= own_cap.hit(a3, b3, widest, node[v][:, None], beside)
        blocked = np.bincount(v, bad, minlength=len(node)) > 0
        by_join = np.bincount(v, own.hit(a3, b3, widest, node[v][:, None], beside), minlength=len(node)) > 0
        join_alone[r_[by_join & ~blocked]] = True
        if q["link_reads_joins"]:
            blocked |= by_join
        first_clear[r_[~blocked]] = c_
    any_clear = first_clear >= 0
    linked["every_edge_in_reach_behind_a_lumen"] = int((found.any(axis=1) & ~any_clear).sum())
    linked["behind_a_join_alone"] = int(join_alone.sum())
    link_from = lp[any_clear]
    link_to = safe[np.arange(len(lp)), np.maximum(first_clear, 0)][any_clear]  # index into the usable nodes of the superficial bed
    linked["candidates"] = int(len(link_from))
    if len(link_from) > 1:
        a3, b3, v = pieces_of(nx_[link_from], ny_[link_from], nz_[link_from], bx[link_to], by[link_to], bz[link_to])
        pairs = cKDTree(0.5 * (a3 + b3)).query_pairs(2 * widest + gap + PIECE + 1e-9, output_type="ndarray")
        if len(pairs):
            i, j = pairs[:, 0], pairs[:, 1]
            other = v[i] != v[j]
            i, j = i[other], j[other]
            touch = seg_seg(a3[i], b3[i], a3[j], b3[j])[0] < 2 * widest + gap
            i, j = v[i[touch]], v[j[touch]]
            later = np.unique(np.maximum(i, j))  # (the candidates stand in the order of the names of their points)
            keep_l = np.ones(len(link_from), bool)
            keep_l[later] = False
            linked["later_of_two_that_touch"] = int(len(later))
            linked["of_these_on_one_landing"] = int(len(np.unique(np.maximum(i, j)[link_to[i] == link_to[j]])))
            link_from, link_to = link_from[keep_l], link_to[keep_l]
    linked["links_laid_before_the_ears"] = int(len(link_from))
    return link_from, link_to, linked


def _drawn_ends(drawn: dict[str, np.ndarray], net: Any, keep: np.ndarray) -> dict[str, np.ndarray]:
    """The ends of the drawn pieces ``keep`` (a choice among all ends, the a ends first), one row per node: the node, its place,
    artery or vein, the radius of the lumen, and whether it is a tip at which no vessel that is not drawn stands."""
    node = np.r_[drawn["a"], drawn["b"]]
    cols = dict(x=np.r_[drawn["ax"], drawn["bx"]], y=np.r_[drawn["ay"], drawn["by"]], z=np.r_[drawn["az"], drawn["bz"]], kind=np.r_[drawn["kind"], drawn["kind"]],
                tip=np.r_[drawn["tip_a"], drawn["tip_b"]], radius=np.r_[drawn["radius"], drawn["radius"]])
    _, first = np.unique(node[keep], return_index=True)
    sel = np.flatnonzero(keep)[first]
    out = {k: v[sel] for k, v in cols.items()}
    out["node"] = node[sel]
    links = net.links
    other = links["role"] != TREE
    touched = np.zeros(net.count, bool)
    touched[links["a"][other]] = True
    touched[links["b"][other]] = True
    out["free_tip"] = out["tip"] & ~touched[out["node"]]
    return out


def _clear_tie(ends: dict[str, np.ndarray], e: np.ndarray, node: np.ndarray, walls: Walls, own: Lumens, along: Any, widest: float,
               nx_: np.ndarray, ny_: np.ndarray, nz_: np.ndarray) -> np.ndarray:
    """Whether the straight tie from the end ``e`` of a drawn piece to the point ``node`` of the bed passes no other drawn lumen
    and no capillary or join of the bed. The tie leaves from the axis of its own vessel: the pieces of that vessel whose middle
    lies within 1.5 lumen radii + 20 um of the place where it hangs do not count."""
    if len(e) == 0:
        return np.zeros(0, bool)
    a3, b3, v = pieces_of(ends["x"][e], ends["y"][e], ends["z"][e], nx_[node], ny_[node], nz_[node], True)
    root = np.column_stack([ends["x"][e], ends["y"][e], ends["z"][e]])
    bad = walls.hit3(a3, b3, own=(root[v], (1.5 * ends["radius"][e] + 0.02)[v], ends["kind"][e][v]))
    bad |= own.hit(a3, b3, widest, node[v][:, None], np.column_stack([along(node, -1), along(node, 1)])[v])
    return np.bincount(v, bad, minlength=len(e)) == 0


def _head_ties(q: dict[str, Any], model: Model, drawn: dict[str, np.ndarray], walls: Walls, own: Lumens, along: Any, net: Any, widest: float,
               nx_: np.ndarray, ny_: np.ndarray, nz_: np.ndarray, part_lo: np.ndarray, part_hi: np.ndarray, head_pt: np.ndarray,
               box: tuple[float, float, float, float]) -> dict[str, Any]:
    """Item 7, on the nerve head (within ``disc_edge`` disc radii of the centre of the disc, where no other bed is): THE PLACES OF
    THE BED ARE THE ENDS OF THE PARTS OF ITS CAPILLARIES THAT LIE ON THE HEAD. The end of a part nearer to the centre of the disc
    is its feeding end and wants an artery, the other its draining end and wants a vein. For an end and a kind, the root of
    the tie is the first end of a drawn piece of that kind whose straight way is clear: the free tips within ``tip_reach``
    first, then every end within ``tie_reach``, each in the order of distance. Two ends of one part on the head take the
    kinds they want when both find a root; else the kinds the other way round when both find one; else each what it finds,
    the kind it wants first. An end of a part whose other end lies off the head takes the kind it wants, else the other.
    Returns for every tie the node of the drawn vessel it hangs on (``root``), the point of the bed it ends on (``place``)
    and artery or vein (``kind``). Nothing here reads another bed, and no tie depends on another tie."""
    eye = model.eye
    disc, edge, reach = model.disc, q["disc_edge"] * eye["disc_radius"], q["tie_reach"]
    none = np.zeros(0, np.int64)
    empty = dict(root=none, place=none, kind=none, stats=dict(ends_of_parts_on_the_head=0, ties=0))
    if len(part_lo) == 0 or not (box[0] <= disc[0] + edge and box[2] >= disc[0] - edge and box[1] <= disc[1] + edge and box[3] >= disc[1] - edge):
        return empty
    lo_on, hi_on = head_pt[part_lo], head_pt[part_hi]
    if not (lo_on.any() or hi_on.any()):
        return empty
    lo_inner = np.hypot(nx_[part_lo] - disc[0], ny_[part_lo] - disc[1]) <= np.hypot(nx_[part_hi] - disc[0], ny_[part_hi] - disc[1])
    pos_lo, pos_hi = np.cumsum(lo_on) - 1, int(lo_on.sum()) + np.cumsum(hi_on) - 1  # where the two ends of a part stand among the ends on the head
    place = np.r_[part_lo[lo_on], part_hi[hi_on]]
    inner = np.r_[lo_inner[lo_on], ~lo_inner[hi_on]]
    partner = np.r_[np.where(hi_on, pos_hi, -1)[lo_on], np.where(lo_on, pos_lo, -1)[hi_on]]
    ends = _drawn_ends(drawn, net, np.hypot(np.r_[drawn["ax"], drawn["bx"]] - disc[0], np.r_[drawn["ay"], drawn["by"]] - disc[1]) <= edge + reach)
    here = np.column_stack([nx_[place], ny_[place]])

    def first_clear(vessel: int) -> np.ndarray:
        """For every end on the head: the first end of a drawn piece of the kind ``vessel`` whose way is clear (-1: none)."""
        out = np.full(len(place), -1, np.int64)
        of_kind = np.flatnonzero(ends["kind"] == vessel)
        if len(of_kind) == 0:
            return out
        k = min(int(q["tie_tries"]), len(of_kind))
        d, idx = cKDTree(np.column_stack([ends["x"][of_kind], ends["y"][of_kind]])).query(here, k=k, distance_upper_bound=reach * (1 + 1e-12))
        d, idx = d.reshape(len(place), -1), idx.reshape(len(place), -1)
        found = np.isfinite(d)
        cand = of_kind[np.where(found, idx, 0)]
        later = np.where(found, ~(ends["free_tip"][cand] & (d <= q["tip_reach"])), True)  # free tips within tip_reach come first
        order = np.lexsort((ends["y"][cand], ends["x"][cand], np.where(found, np.round(d, 6), np.inf), later), axis=1)
        rows_ = np.arange(len(place))[:, None]
        found, cand = found[rows_, order], cand[rows_, order]
        for c in range(found.shape[1]):
            r = np.flatnonzero((out < 0) & found[:, c])
            if len(r) == 0:
                break
            way = _clear_tie(ends, cand[r, c], place[r], walls, own, along, widest, nx_, ny_, nz_)
            out[r[way]] = cand[r[way], c]
        return out

    root_a, root_v = first_clear(ARTERY), first_clear(VEIN)
    can_want, can_other = np.where(inner, root_a, root_v) >= 0, np.where(inner, root_v, root_a) >= 0
    paired = partner >= 0
    mate = np.maximum(partner, 0)
    both_want = paired & can_want & can_want[mate]
    both_other = paired & ~both_want & can_other & can_other[mate]
    as_wanted = np.where(paired, both_want | (~both_other & can_want), can_want)
    other_way = ~as_wanted & np.where(paired, both_other | (~both_want & can_other), can_other)
    feeding = (as_wanted & inner) | (other_way & ~inner)
    root = np.where(as_wanted | other_way, np.where(feeding, root_a, root_v), -1)
    tied = root >= 0
    kind = np.where(feeding, ARTERY, VEIN)[tied]
    both = paired & tied & tied[mate]
    stats = dict(
        ends_of_parts_on_the_head=int(len(place)), parts_with_both_ends_on_the_head=int(paired.sum() // 2), ends_that_find_an_artery=int((root_a >= 0).sum()),
        ends_that_find_a_vein=int((root_v >= 0).sum()), ends_without_a_root=int((~tied).sum()), ties=int(tied.sum()), feeding=int((kind == ARTERY).sum()),
        ties_as_wanted=int((tied & as_wanted).sum()), ties_from_a_free_tip=int(ends["free_tip"][root[tied]].sum()),
        parts_on_the_head_with_a_feeding_and_a_draining_tie=int((both & (feeding != feeding[mate])).sum() // 2),
        parts_on_the_head_with_two_ties_of_one_kind=int((both & (feeding == feeding[mate])).sum() // 2),
        free_tips_within_reach_of_the_head=int(ends["free_tip"].sum()),
    )
    return dict(root=ends["node"][root[tied]], place=place[tied], kind=kind, stats=stats)


def _tip_ties(q: dict[str, Any], drawn: dict[str, np.ndarray], walls: Walls, own: Lumens, along: Any, net: Any, widest: float, nx_: np.ndarray,
              ny_: np.ndarray, nz_: np.ndarray, free_point: np.ndarray, roots_used: np.ndarray, disc: np.ndarray, edge: float) -> dict[str, Any]:
    """A TIP OF A DRAWN VESSEL AT WHICH NOTHING STANDS (no vessel that is not drawn, no tie of this bed) takes the nearest free
    point of the bed that stands on an ear: within ``tie_reach`` in the plane, the first in the order of distance whose
    straight way is clear, among the ``tip_tries`` nearest. The tie has the kind of the tip. Of two tips that take one point
    the one with the smaller coordinates keeps it and the other stays bare. ``tip_ties``: "all" tips of the built box, those
    on the nerve "head" only, or "none". Such a tie lies on a way because the point it ends on does; nothing depends on it."""
    none = np.zeros(0, np.int64)
    ends = _drawn_ends(drawn, net, np.ones(2 * len(drawn["a"]), bool))
    bare = ends["free_tip"] & ~np.isin(ends["node"], roots_used)
    on_head = np.hypot(ends["x"] - disc[0], ends["y"] - disc[1]) <= edge
    stats: dict[str, Any] = dict(rule=q["tip_ties"], bare_tips_in_the_built_box=int(bare.sum()), of_these_on_the_nerve_head=int((bare & on_head).sum()))
    tips = np.flatnonzero(bare if q["tip_ties"] == "all" else bare & on_head if q["tip_ties"] == "head" else np.zeros(len(bare), bool))
    points = np.flatnonzero(free_point)
    root, place = np.full(len(tips), -1, np.int64), np.full(len(tips), -1, np.int64)
    if len(tips) and len(points):
        tips = tips[np.lexsort((np.round(ends["y"][tips], 6), np.round(ends["x"][tips], 6)))]
        k = min(int(q["tip_tries"]), len(points))
        d, idx = cKDTree(np.column_stack([nx_[points], ny_[points]])).query(np.column_stack([ends["x"][tips], ends["y"][tips]]), k=k, distance_upper_bound=q["tie_reach"] * (1 + 1e-12))
        d, idx = d.reshape(len(tips), -1), idx.reshape(len(tips), -1)
        found = np.isfinite(d)
        cand = points[np.where(found, idx, 0)]
        order = np.lexsort((cand, np.where(found, np.round(d, 6), np.inf)), axis=1)  # by distance, then by the name of the point
        rows_ = np.arange(len(tips))[:, None]
        found, cand = found[rows_, order], cand[rows_, order]
        for c in range(found.shape[1]):
            r = np.flatnonzero((place < 0) & found[:, c])
            if len(r) == 0:
                break
            way = _clear_tie(ends, tips[r], cand[r, c], walls, own, along, widest, nx_, ny_, nz_)
            place[r[way]] = cand[r[way], c]
        # of two tips on one point the first (the tips stand in the order of their coordinates)
        taken = place >= 0
        _, first = np.unique(place[taken], return_index=True)
        keep = np.zeros(len(tips), bool)
        keep[np.flatnonzero(taken)[first]] = True
        stats["tips_that_lost_their_point_to_another_tip"] = int((taken & ~keep).sum())
        tips, place = tips[keep], place[keep]
    else:
        tips, place = none, none
    stats.update(tips_given_a_tie=int(len(tips)), tips_left_bare_in_the_built_box=int(bare.sum() - len(tips)),
                 left_bare_on_the_nerve_head=int((bare & on_head).sum() - on_head[tips].sum()) if len(tips) else int((bare & on_head).sum()))
    return dict(root=ends["node"][tips] if len(tips) else none, place=place, kind=ends["kind"][tips] if len(tips) else none, stats=stats)


def _ears(n: int, ea: np.ndarray, eb: np.ndarray, weight: np.ndarray, feet: np.ndarray, foot_kind: np.ndarray, foot_delta: np.ndarray,
          bound: float) -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
    """WHICH PIECES LIE ON AN EAR. The graph: ``n`` nodes, pieces ``ea``-``eb`` with a length ``weight`` (a piece of a capillary or
    a join: its length in the plane; a link, a tie, a piece left standing: next to nothing). ``feet``: the nodes where the bed
    hangs on what stands, each with its kind (0: a node of a bed that lies on a way; ARTERY or VEIN: a node of a drawn vessel)
    and a number ``foot_delta`` under a thousandth of a nanometre (a hash of its place) that is added to every way from it,
    so that no node is equally far from two feet.

    Every node within ``bound`` of a foot belongs to the foot it is nearest to along the pieces. A piece whose two ends belong
    to two different feet that are not both arteries and not both veins is the middle of an ear, if the way from the one foot
    through the piece to the other foot is at most ``bound`` long: the two shortest ways back to the two feet share no node
    (every node of a shortest way to a foot belongs to that foot), so the ear is a way without a repeated node between two
    places that stand on a way, and so is every piece of it. Every piece on any shortest way from the middle of an ear to
    its foot (lengths equal within a millionth of a micrometre) is on an ear. Nothing else is made.

    The rule is a rule on sets: it has no order, and what it says of a piece follows from the pieces within ``bound`` of it
    along the bed and from the feet at their ends. Returns for every piece whether it is on an ear, for every node whether a
    piece of an ear ends on it, and counts."""
    alive, on_ear = np.zeros(len(ea), bool), np.zeros(n, bool)
    stats: dict[str, Any] = dict(bound_mm=float(bound), feet=int(len(feet)), middles_of_ears=0, longest_ear_mm=0.0)
    if len(ea) == 0 or len(feet) == 0:
        return alive, on_ear, stats
    source = n
    graph = csr_matrix((np.r_[weight, weight, foot_delta], (np.r_[ea, eb, np.full(len(feet), source)], np.r_[eb, ea, feet])), shape=(n + 1, n + 1))
    dist, before = dijkstra(graph, directed=True, indices=source, return_predecessors=True, limit=bound + 1e-6)
    dist, before = dist[:n], before[:n]
    reached = np.isfinite(dist)
    # the foot of every node that is reached: follow the way back until it stands on a foot
    foot = np.where(reached, before, -1)
    foot[feet] = feet
    foot[foot == source] = -1  # (cannot be: a node whose way begins at the source is a foot)
    for _ in range(64):
        nxt = np.where(foot >= 0, foot[np.maximum(foot, 0)], -1)
        if np.array_equal(nxt, foot):
            break
        foot = nxt
    kind_at, delta_at = np.zeros(n, np.int64), np.zeros(n)
    kind_at[feet], delta_at[feet] = foot_kind, foot_delta
    fu, fv = foot[ea], foot[eb]
    both = (fu >= 0) & (fv >= 0)
    su, sv = np.maximum(fu, 0), np.maximum(fv, 0)
    two = both & (fu != fv) & ~((kind_at[su] == kind_at[sv]) & (kind_at[su] != 0))
    with np.errstate(invalid="ignore"):
        length = (dist[ea] - delta_at[su]) + weight + (dist[eb] - delta_at[sv])
        middle = two & (length <= bound + 1e-9)
        same = both & (fu == fv)
        forth = same & (np.abs(dist[ea] + weight - dist[eb]) <= 1e-9)  # the way back from eb may pass ea
        back = same & (np.abs(dist[eb] + weight - dist[ea]) <= 1e-9)
    alive |= middle
    on_ear[ea[middle]] = True
    on_ear[eb[middle]] = True
    while True:
        take_f, take_b = forth & on_ear[eb] & ~alive, back & on_ear[ea] & ~alive
        if not (take_f.any() or take_b.any()):
            break
        alive |= take_f | take_b
        on_ear[ea[take_f]] = True
        on_ear[eb[take_b]] = True
    stats.update(middles_of_ears=int(middle.sum()), longest_ear_mm=float(length[middle].max()) if middle.any() else 0.0,
                 pieces_between_two_arteries_or_two_veins=int((both & (fu != fv) & ~two).sum()))
    return alive, on_ear, stats


def _check_ways(fa: np.ndarray, fb: np.ndarray, what: np.ndarray, seg: np.ndarray, saved: np.ndarray, sa: np.ndarray, sb: np.ndarray, s_len: np.ndarray,
                s_saved: np.ndarray, tree_nodes: int, kind_of_drawn: np.ndarray, on_a_way: np.ndarray) -> dict[str, Any]:
    """THE CHECK OF THE EARS, by another rule (no piece is made or taken out by it): the rule of the prototype's removal
    (wire._no_blood: the block of the graph that holds the tie between all arteries and all veins) with no bound, on the
    bed as it was made together with the pieces that the other beds left standing on no way. A node of a drawn artery or
    vein is that side; a node of the field on which a vessel on a way stands counts as joined to both sides. Counted: the
    pieces of the bed, of its links and of its ties that this rule finds on no way (the ears say: none), and the pieces
    left standing that are on a way now."""
    codes, inverse = np.unique(np.r_[fa, fb, sa, sb], return_inverse=True)
    m, ms = len(fa), len(sa)
    a, b = np.r_[inverse[:m], inverse[2 * m : 2 * m + ms]] + 2, np.r_[inverse[m : 2 * m], inverse[2 * m + ms :]] + 2
    outer = np.flatnonzero(codes >= NET)
    node = codes[outer] - NET
    is_drawn = node < tree_nodes
    kind = np.where(is_drawn, kind_of_drawn[np.minimum(node, len(kind_of_drawn) - 1)], 0)
    both = ~is_drawn & on_a_way[node]
    art = outer[(is_drawn & (kind == ARTERY)) | both] + 2
    ven = outer[(is_drawn & (kind == VEIN)) | both] + 2
    a_all = np.r_[a, np.zeros(len(art), np.int64), np.ones(len(ven), np.int64)]
    b_all = np.r_[b, art, ven]
    cand = np.r_[np.ones(len(a), bool), np.zeros(len(art) + len(ven), bool)]
    place = np.zeros(len(codes) + 2)
    dead, _ = _no_blood_small(len(codes) + 2, a_all, b_all, cand, place, place, np.inf)
    dead_mine, dead_standing = dead[:m], dead[m : m + ms]
    bed, anchor = what <= JOIN, what > JOIN
    return dict(
        rule="the block that holds the tie between arteries and veins, no bound (the prototype's wire._no_blood)",
        pieces_of_the_bed_on_no_way=int((dead_mine & bed).sum()), their_length_mm=float(seg[dead_mine & bed].sum()), of_these_in_what_is_saved=int((dead_mine & bed & saved).sum()),
        pieces_of_links_and_ties_on_no_way=int((dead_mine & anchor).sum()), of_these_in_what_is_saved_too=int((dead_mine & anchor & saved).sum()),
        pieces_left_standing_by_the_other_beds=int(ms), their_length_in_the_built_box_mm=float(s_len.sum()), in_what_is_saved_mm=float(s_len[s_saved].sum()),
        of_these_on_a_way_now_mm=float(s_len[~dead_standing].sum()), on_a_way_now_in_what_is_saved_mm=float(s_len[~dead_standing & s_saved].sum()),
        still_on_no_way_in_what_is_saved=dict(pieces=int((dead_standing & s_saved).sum()), mm=float(s_len[dead_standing & s_saved].sum())),
    )
