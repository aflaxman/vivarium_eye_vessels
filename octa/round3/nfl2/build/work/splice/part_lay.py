def _back_from_walls(exists: np.ndarray, wall_piece: np.ndarray, key: np.uint64, cap: dict[str, np.ndarray], most: int, pieces: int) -> tuple[np.ndarray, int]:
    """(``wall_end`` = "shift") A part of a capillary that a drawn wall ends stops a hashed number of pieces, 0 to ``pieces``,
    before the wall: the number is a hash of the capillary and of the number of the end point. Returns what is left and the
    number of ends moved."""
    m, w = exists.shape
    padded = np.zeros((m, w + 2), np.int8)
    padded[:, 1:-1] = exists
    change = np.diff(padded, axis=1)
    start, end = np.argwhere(change == 1), np.argwhere(change == -1)
    r, s, e = start[:, 0], start[:, 1], end[:, 1]  # the run of row r holds the pieces s to e - 1
    out = exists.copy()
    moved = 0
    for at_wall, point, side in (((s > 0) & wall_piece[r, np.maximum(s - 1, 0)], s, 1), ((e < w) & wall_piece[r, np.minimum(e, w - 1)], e, -1)):
        cut = np.floor((pieces + 1) * H.hash01(key, H.STREAMS["rpc_link"], cap["sheet"][r], cap["ci"][r], cap["cj"][r], point - 2 * most, 0)).astype(np.int64)
        cut = np.where(at_wall, np.minimum(cut, e - s), 0)
        moved += int((cut > 0).sum())
        rows = np.repeat(r, cut)
        i = np.arange(len(rows)) - np.repeat(np.cumsum(cut) - cut, cut)
        cols = np.repeat(point, cut) + (i if side == 1 else -1 - i)
        out[rows, cols] = False
    return out, moved


def lay(*, net: Any, seed: int, key: np.uint64, eye: dict[str, Any], p: dict[str, Any], box: tuple[float, float, float, float],
        save_box: tuple[float, float, float, float], tree_nodes: int, tip_node: np.ndarray, bed1: dict[str, Any] | None = None) -> dict[str, Any]:
    """Lay the bed of the nerve fibre layer into ``net`` (after net.finish, wire.prune_dead and wire.tie_bare_tips).
    ``bed1``: the nodes of the superficial bed as that bed hands them on (``id`` and ``lean``; read only when ``link_sides``).
    Returns the record of what was made (the description of the field carries it under growth.nfl)."""
    start, cpu = time.time(), time.process_time()
    q = p["nfl"]
    stats: dict[str, Any] = dict(rule="rule 3.6 as amended in round 3, fourth stage: nfl2/build/spec_3_6_amended.md")
    model = Model(eye, q)
    lumen = 1e-3 * eye["lumen_um"]
    widest = 0.5 * lumen * 1.45  # the widest lumen a capillary can be given (the clip of its hashed number)
    gap = 1e-3 * q["depth_gap_um"]
    step, half_step = q["step"], 0.5 * q["step"]
    longest_half = 0.5 * q["length_range"][1]
    disc = model.disc
    edge = q["disc_edge"] * eye["disc_radius"]

    # ---- items 1 to 3 on the built box padded by what the clash rule reads: nothing of the field enters
    pad = (2 * q["passes"] - 1) * q["clash"] + longest_half
    cand = starting_places(key, model, (box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad))
    stays = no_two_side_by_side(cand, model)
    reach_in = stays & (cand["x"] >= box[0] - longest_half) & (cand["x"] <= box[2] + longest_half) & (cand["y"] >= box[1] - longest_half) & (cand["y"] <= box[3] + longest_half)
    stats["starting_places"] = dict(candidates_in_the_padded_box=int(len(stays)), stay_after_the_clash_rule=int(stays.sum()), of_these_within_reach_of_the_built_box=int(reach_in.sum()), padded_by_mm=round(pad, 3))
    order = np.flatnonzero(reach_in)
    order = order[np.lexsort((cand["cj"][order], cand["ci"][order], cand["sheet"][order]))]  # in the order of their names
    cap = {k: v[order] for k, v in cand.items()}
    m = len(order)
    if m == 0:
        stats["seconds"] = round(time.time() - start, 2)
        return stats

    # ---- item 4: tracing both ways along the fibre axis; every step of 20 um is two pieces of 10 um
    n_steps = np.floor(0.5 * cap["length"] / step + 1e-9).astype(np.int64)
    most = int(n_steps.max())
    width = 4 * most + 1
    px, py = np.full((m, width), np.nan), np.full((m, width), np.nan)
    px[:, 2 * most], py[:, 2 * most] = cap["x"], cap["y"]
    for sign in (1, -1):
        x, y = cap["x"].copy(), cap["y"].copy()
        for k in range(1, most + 1):
            ux, uy = model.fibre(x, y)
            px[:, 2 * most + sign * (2 * k - 1)], py[:, 2 * most + sign * (2 * k - 1)] = x + sign * half_step * ux, y + sign * half_step * uy
            x, y = x + sign * step * ux, y + sign * step * uy
            px[:, 2 * most + sign * 2 * k], py[:, 2 * most + sign * 2 * k] = x, y
    h_of = np.arange(width) - 2 * most  # the number of a point along its capillary, in half steps from the starting place
    inside = np.abs(h_of)[None, :] <= 2 * n_steps[:, None]
    rows, cols = np.nonzero(inside)
    if q["wander_um"] > 0:
        # (fourth stage) the course wanders about the fibre axis: every point is moved to the left of the axis by a smooth noise
        # of the tissue. Neighbours move together (the noise is a function of the place), and every test below (walls, the
        # least gap to a capillary of higher priority, depth in the layer) is made on the moved points.
        wave = H.Noise(key, H.STREAMS["rpc_wander"], tuple(q["wander_lengths"]))
        ux, uy = model.fibre(px[rows, cols], py[rows, cols])
        aside = 1e-3 * q["wander_um"] * wave(px[rows, cols], py[rows, cols])
        px[rows, cols], py[rows, cols] = px[rows, cols] - aside * uy, py[rows, cols] + aside * ux
    nfl = np.full((m, width), np.nan)
    nfl[rows, cols] = model.nfl_um(px[rows, cols], py[rows, cols])
    ok = np.zeros((m, width), bool)
    ok[rows, cols] = model.allowed(px[rows, cols], py[rows, cols]) & (nfl[rows, cols] >= np.asarray(q["sheets_um"])[cap["sheet"][rows]])
    pz = np.full((m, width), np.nan)
    pz[rows, cols] = model.depth(nfl[rows, cols], cap["sheet"][rows])
    # it ends where the sheet is not present: it reaches from its starting place as far as every point on the way is in the sheet
    sheet_ok = ok.copy()
    sheet_ok[:, 2 * most :] = np.logical_and.accumulate(ok[:, 2 * most :], axis=1)
    sheet_ok[:, : 2 * most + 1] = np.logical_and.accumulate(ok[:, 2 * most :: -1], axis=1)[:, ::-1]
    ended_absent = int((inside & ~sheet_ok).any(axis=1).sum())
    with np.errstate(invalid="ignore"):
        seg_len = np.hypot(np.diff(px, axis=1), np.diff(py, axis=1))

    def in_saved(x_: np.ndarray, y_: np.ndarray) -> np.ndarray:
        return (x_ >= save_box[0]) & (x_ <= save_box[2]) & (y_ >= save_box[1]) & (y_ <= save_box[3])

    def on_the_head(x_: np.ndarray, y_: np.ndarray) -> np.ndarray:
        return np.hypot(x_ - disc[0], y_ - disc[1]) <= edge

    def lengths(pieces: np.ndarray) -> tuple[float, float]:
        """Length (mm) of the capillary pieces ``pieces`` (m, width - 1) whose middle lies in what is saved, and of those on the nerve head."""
        r_, c_ = np.nonzero(pieces)
        mx_, my_ = 0.5 * (px[r_, c_] + px[r_, c_ + 1]), 0.5 * (py[r_, c_] + py[r_, c_ + 1])
        return float(seg_len[r_, c_][in_saved(mx_, my_)].sum()), float(seg_len[r_, c_][on_the_head(mx_, my_)].sum())

    # what rule 2.2 asks for in what is saved (the target on a grid of 20 um), to hold beside what each step leaves
    gx_, gy_ = np.meshgrid(np.arange(save_box[0] + 0.01, save_box[2], 0.02), np.arange(save_box[1] + 0.01, save_box[3], 0.02))
    asked_grid = model.target(gx_.ravel(), gy_.ravel())[1].sum(axis=0)
    asked = float(asked_grid.sum() * 0.02 * 0.02)
    asked_head = float(asked_grid[on_the_head(gx_.ravel(), gy_.ravel())].sum() * 0.02 * 0.02)
    piece_sheet = sheet_ok[:, :-1] & sheet_ok[:, 1:]
    stages = dict(asked_by_rule_2_2_mm=round(asked, 2), capillaries_as_traced_where_the_sheet_is_mm=round(lengths(piece_sheet)[0], 2))
    head_stages = dict(asked_by_rule_2_2_in_what_is_saved_mm=round(asked_head, 2))

    # ... not where a drawn lumen is in its way (item 4; the wall is asked in the plane and in space), nor where it would come nearer
    # than the least gap to a capillary of its sheet with a higher priority
    drawn = drawn_interface(net, tip_node)
    walls = Walls(drawn, 1e-3 * q["wall_um"], widest, gap, in_space=q["wall_in_space"])
    rows, cols = np.nonzero(piece_sheet)
    p0, p1 = np.column_stack([px[rows, cols], py[rows, cols]]), np.column_stack([px[rows, cols + 1], py[rows, cols + 1]])
    at_wall = walls.hit(p0, p1, pz[rows, cols], pz[rows, cols + 1])
    wall_piece = np.zeros((m, width - 1), bool)
    wall_piece[rows, cols] = at_wall
    exists = np.zeros((m, width - 1), bool)
    after_walls = np.zeros((m, width - 1), bool)
    after_walls[rows, cols] = ~at_wall
    clear = np.flatnonzero(~at_wall)
    near_own = np.zeros(len(rows), bool)
    near_own[clear] = _near_a_higher_capillary(p0[clear], p1[clear], rows[clear], cap["sheet"], cap["priority"], q["gap_limits"][0])
    exists[rows, cols] = ~at_wall & ~near_own
    stages["capillaries_clear_of_drawn_walls_mm"] = round(lengths(after_walls)[0], 2)
    stages["capillaries_clear_of_a_capillary_of_higher_priority_too_mm"] = round(lengths(exists)[0], 2)
    standing = standing_interface(net, seed, p, q["link_keep"], gap, bed1)
    usable = np.flatnonzero(standing["ok"] if q["revive"] else standing["ok"] & ~standing["dead"])
    bx, by, bz, bid, bdead, blean = (standing[k][usable] for k in ("x", "y", "z", "id", "dead", "lean"))
    bed1_tree = cKDTree(np.column_stack([bx, by])) if len(usable) else None
    if q["need_bed1"]:
        # (the first rebuild's departure 3, kept as a switch for a probe: with the ears below it is not needed) off the nerve
        # head a piece is made only where the superficial bed is within the reach of a link
        r_, c_ = np.nonzero(exists)
        mid_x, mid_y = 0.5 * (px[r_, c_] + px[r_, c_ + 1]), 0.5 * (py[r_, c_] + py[r_, c_ + 1])
        off_head = ~on_the_head(mid_x, mid_y)
        held = ~off_head
        if bed1_tree is not None and off_head.any():
            held[off_head] = np.isfinite(bed1_tree.query(np.column_stack([mid_x[off_head], mid_y[off_head]]), distance_upper_bound=q["link_reach"])[0])
        exists[r_[~held], c_[~held]] = False
        stages["capillaries_where_the_superficial_bed_is_within_the_reach_of_a_link_mm"] = round(lengths(exists)[0], 2)
    moved_back = 0
    if q["wall_end"] == "shift":
        exists, moved_back = _back_from_walls(exists, wall_piece, key, cap, most, int(round(q["wall_end_back"] / half_step)))
        stages["capillaries_that_stop_a_hashed_length_before_a_wall_mm"] = round(lengths(exists)[0], 2)
    exists, parts = _without_short_runs(exists, int(round(q["least_part"] / half_step)))
    stages["capillaries_without_parts_under_the_least_length_mm"], head_stages["capillaries_before_the_ears_mm"] = (round(v, 2) for v in lengths(exists))
    stats["capillaries"] = dict(traced=int(m), end_where_the_sheet_is_not_present=ended_absent, with_a_piece_at_a_drawn_wall=int(len(np.unique(rows[at_wall]))),
                                with_a_piece_nearer_than_the_least_gap_to_a_capillary_of_higher_priority=int(len(np.unique(rows[near_own]))),
                                parts=parts, without_any_length=int((~exists.any(axis=1)).sum()), ends_moved_back_from_a_wall=moved_back)
    stats["length_in_what_is_saved_step_by_step"] = stages

    # ---- the points of the capillaries, in the order of their names (capillary, then the number of the point)
    node_exists = np.zeros((m, width), bool)
    node_exists[:, :-1] |= exists
    node_exists[:, 1:] |= exists
    n_cap, n_col = np.nonzero(node_exists)
    n0 = len(n_cap)
    if n0 == 0:
        stats["seconds"] = round(time.time() - start, 2)
        return stats
    nid = np.full((m, width), -1, np.int64)
    nid[n_cap, n_col] = np.arange(n0)
    n_h = n_col - 2 * most
    nx_, ny_, nz_ = px[n_cap, n_col], py[n_cap, n_col], pz[n_cap, n_col]
    sheet_n = cap["sheet"][n_cap]
    name_n = (sheet_n, cap["ci"][n_cap], cap["cj"][n_cap], n_h)  # the name of a point: sheet, lattice cell of its capillary, its number
    pieces_at = np.zeros((m, width), np.int8)
    pieces_at[:, :-1] += exists
    pieces_at[:, 1:] += exists
    at_end = pieces_at[n_cap, n_col] == 1
    r_, c_ = np.nonzero(exists)
    cap_a, cap_b = nid[r_, c_], nid[r_, c_ + 1]
    cap_len = seg_len[r_, c_]
    # the parts of the capillaries (a part: pieces in a row without a gap), numbered in the order of the points
    first_piece = exists.copy()
    first_piece[:, 1:] &= ~exists[:, :-1]
    part_of_piece = np.cumsum(first_piece.ravel()).reshape(m, width - 1) - 1
    n_parts = int(first_piece.sum())
    part_pt = np.full((m, width), -1, np.int64)
    part_pt[r_, c_] = part_of_piece[r_, c_]
    part_pt[r_, c_ + 1] = part_of_piece[r_, c_]
    part_n = part_pt[n_cap, n_col]
    # an end that a drawn wall made: the piece beyond it is one that a wall took out
    right = (n_col < width - 1) & exists[n_cap, np.minimum(n_col, width - 2)]
    beyond = np.where(right, n_col - 1, n_col)
    wall_made = at_end & (beyond >= 0) & (beyond < width - 1) & wall_piece[n_cap, np.clip(beyond, 0, width - 2)]

    def along(node: np.ndarray, d: int | np.ndarray) -> np.ndarray:
        """The point ``d`` points on along the capillary of ``node`` (-1 where there is none)."""
        col = n_col[node] + d
        return np.where((col >= 0) & (col < width), nid[n_cap[node], np.clip(col, 0, width - 1)], -1)

    every_link = int(round(q["link_every"] / half_step))  # in half steps
    every_join = int(round(q["join_every"] / step))  # in steps
    link_point = (at_end & ~wall_made if q["wall_end"] == "none" else at_end) | (n_h % every_link == 0)
    # item 6: the places of the joins; where a link leaves the point the join leaves the next point
    if q["join_spacing"] == "hashed":
        # (fourth stage) every step of 20 um is the place of a join with the probability step / join_every: a hash of the point
        join_step = (n_h % 2 == 0) & (H.hash01(key, H.STREAMS["rpc_join"], *name_n[:3], n_h // 2, 3) < step / q["join_every"])
    else:
        offset = np.floor(every_join * H.hash01(key, H.STREAMS["rpc_join"], cap["sheet"], cap["ci"], cap["cj"])).astype(np.int64)
        join_step = (n_h % 2 == 0) & (((n_h // 2) - offset[n_cap]) % every_join == 0)
    origin = join_step & (at_end | ~link_point)
    moved = np.flatnonzero(join_step & link_point & ~at_end)
    origin[along(moved, 1)] = True  # (the next point exists: the point is not an end)
    reserved = origin | link_point  # a join that arrives does not land on such a point

    # ---- item 6: joins
    join_a, join_b = np.zeros(0, np.int64), np.zeros(0, np.int64)
    made = dict(places=int(origin.sum()), no_neighbour_in_reach=0, landing_taken_by_a_join_or_link=0, through_a_drawn_lumen=0, through_a_capillary_of_the_bed=0, one_of_two_within_40um=0, same_landing=0)
    shift_lo, shift_hi = (int(round(v / half_step)) for v in q["join_shift"])
    for sheet in np.unique(sheet_n):
        members = np.flatnonzero(sheet_n == sheet)
        src = members[origin[members]]
        if len(src) == 0 or len(members) < 2:
            continue
        k = min(40, len(members))
        dist, idx = cKDTree(np.column_stack([nx_[members], ny_[members]])).query(np.column_stack([nx_[src], ny_[src]]), k=k, distance_upper_bound=q["join_reach"] * (1 + 1e-12))
        dist, idx = dist.reshape(len(src), -1), idx.reshape(len(src), -1)
        found = np.isfinite(dist)
        target = members[np.where(found, idx, 0)]
        foreign = found & (n_cap[target] != n_cap[src][:, None])
        # the nearest point of another capillary: distances to 1 nm, of two equal ones the point whose name comes first
        rank = np.where(foreign, np.round(dist, 6), np.inf)
        best = rank.min(axis=1)
        pick = np.where(foreign & (rank <= best[:, None]), target, np.iinfo(np.int64).max).min(axis=1)
        has = np.isfinite(best)
        made["no_neighbour_in_reach"] += int((~has).sum())
        src, land = src[has], pick[has]
        if shift_hi > 0 and len(src):
            # (fourth stage) the join does not stand square: its landing is moved along the capillary it lands on by a hashed
            # number of points to a hashed side, as far as that part of the capillary goes
            names = tuple(v[src] for v in name_n)
            want = shift_lo + np.floor((shift_hi - shift_lo + 1) * H.hash01(key, H.STREAMS["rpc_join"], *names, 1)).astype(np.int64)
            side = np.where(H.hash01(key, H.STREAMS["rpc_join"], *names, 2) < 0.5, 1, -1)
            at, going = land.copy(), np.ones(len(land), bool)
            for d in range(1, shift_hi + 1):
                nxt = along(land, side * d)
                going &= (d <= want) & (nxt >= 0) & (part_n[np.maximum(nxt, 0)] == part_n[land])
                at = np.where(going, nxt, at)
            land = at
        # a point from which a join or a link of that capillary leaves is not landed on: the neighbouring point nearer to the origin
        taken = reserved[land]
        if taken.any():
            beside = np.stack([along(land, -1), along(land, 1)], axis=1)
            safe = np.maximum(beside, 0)
            valid = (beside >= 0) & ~reserved[safe]
            d = np.where(valid, np.round(np.hypot(nx_[safe] - nx_[src][:, None], ny_[safe] - ny_[src][:, None]), 6), np.inf)
            choice = np.where(d[:, 0] <= d[:, 1], safe[:, 0], safe[:, 1])
            drop = taken & ~np.isfinite(d.min(axis=1))
            made["landing_taken_by_a_join_or_link"] += int(drop.sum())
            land = np.where(taken, choice, land)
            src, land = src[~drop], land[~drop]
        join_a, join_b = np.r_[join_a, src], np.r_[join_b, land]
    # a join lies in its sheet like a capillary: it keeps as clear of the wall of a drawn vessel
    if len(join_a):
        hit = walls.hit(np.column_stack([nx_[join_a], ny_[join_a]]), np.column_stack([nx_[join_b], ny_[join_b]]), nz_[join_a], nz_[join_b])
        made["through_a_drawn_lumen"] = int(hit.sum())
        join_a, join_b = join_a[~hit], join_b[~hit]
    # ... and it does not run through a capillary of the bed (the nearest point of another capillary can lie beyond the end of
    # its own, on the same fibre line: the join would then run along its own capillary)
    own_cap = _own_lumens(nx_, ny_, nz_, cap_a, cap_b, join_a[:0], join_b[:0], widest, gap)
    if len(join_a):
        a3, b3, v = pieces_of(nx_[join_a], ny_[join_a], nz_[join_a], nx_[join_b], ny_[join_b], nz_[join_b])
        ends = np.column_stack([join_a, join_b])
        beside = np.column_stack([along(join_a, -1), along(join_a, 1), along(join_b, -1), along(join_b, 1)])
        hit = np.bincount(v, own_cap.hit(a3, b3, widest, ends[v], beside[v]), minlength=len(join_a)) > 0
        made["through_a_capillary_of_the_bed"] = int(hit.sum())
        join_a, join_b = join_a[~hit], join_b[~hit]
    # two joins between the same two capillaries less than 40 um apart are one: the one that leaves the capillary whose name comes first
    if len(join_a):
        ca, cb = n_cap[join_a], n_cap[join_b]
        first_c, second_c = np.minimum(ca, cb), np.maximum(ca, cb)
        h_first = np.where(ca < cb, n_h[join_a], n_h[join_b])
        h_second = np.where(ca < cb, n_h[join_b], n_h[join_a])
        order_j = np.lexsort((join_a, ~(ca < cb), second_c, first_c))
        keep_j = np.ones(len(join_a), bool)
        same = int(round(q["join_same"] / half_step))
        start_of = np.flatnonzero(np.r_[True, (first_c[order_j][1:] != first_c[order_j][:-1]) | (second_c[order_j][1:] != second_c[order_j][:-1]), True])
        for g in np.flatnonzero(np.diff(start_of) > 1):
            kept: list[int] = []
            for j in order_j[start_of[g] : start_of[g + 1]]:
                if any(abs(h_first[j] - h_first[i]) < same or abs(h_second[j] - h_second[i]) < same for i in kept):
                    keep_j[j] = False
                else:
                    kept.append(int(j))
        made["one_of_two_within_40um"] = int((~keep_j).sum())
        join_a, join_b = join_a[keep_j], join_b[keep_j]
        # of two joins that land on one point the one whose origin comes first by name
        order_j = np.lexsort((join_a, join_b))
        firsts = np.r_[True, join_b[order_j][1:] != join_b[order_j][:-1]]
        keep_j = np.zeros(len(join_a), bool)
        keep_j[order_j[firsts]] = True
        made["same_landing"] = int((~keep_j).sum())
        join_a, join_b = join_a[keep_j], join_b[keep_j]
    made["joins_laid_before_the_ears"] = int(len(join_a))
    own = _own_lumens(nx_, ny_, nz_, cap_a, cap_b, join_a, join_b, widest, gap)
    in_use = reserved.copy()
    in_use[join_b] = True

    # ---- item 7: where the bed hangs on what stands. Off the nerve head links to the superficial bed, on it ties to drawn vessels
    head_pt = on_the_head(nx_, ny_)
    link_from, link_to, linked = _links(q, key, net, standing, usable, bed1_tree, walls, own, own_cap, along, widest, gap, nx_, ny_, nz_,
                                        np.flatnonzero(link_point & ~head_pt), part_n, cap, n_cap)
    stats["links"] = linked
    first_pt, last_pt = np.r_[True, part_n[1:] != part_n[:-1]], np.r_[part_n[1:] != part_n[:-1], True]
    part_lo, part_hi = np.flatnonzero(first_pt), np.flatnonzero(last_pt)  # the two end points of every part, in the order of the parts
    head = _head_ties(q, model, drawn, walls, own, along, net, widest, nx_, ny_, nz_, part_lo, part_hi, head_pt, box)
    stats["nerve_head"] = head["stats"]

    # ---- the graph of the bed. Its own points first, then the inner points of joins, links and ties; a node of the field
    # that it touches (a landing on the superficial bed, the root of a tie, a node of a piece left standing) is NET + its number
    jx, jy, jz, j_owner, _ = straight(nx_[join_a], ny_[join_a], nz_[join_a], nx_[join_b], ny_[join_b], nz_[join_b])
    lx, ly, lz, l_owner, _ = straight(nx_[link_from], ny_[link_from], nz_[link_from], bx[link_to], by[link_to], bz[link_to])
    tx, ty, tz, t_owner, _ = straight(net.x[head["root"]], net.y[head["root"]], net.z[head["root"]], nx_[head["place"]], ny_[head["place"]], nz_[head["place"]], True)
    all_x, all_y, all_z = np.r_[nx_, jx, lx, tx], np.r_[ny_, jy, ly, ty], np.r_[nz_, jz, lz, tz]
    off_j, off_l, off_t = n0, n0 + len(jx), n0 + len(jx) + len(lx)

    def chain_pieces(first_node: np.ndarray, last_node: np.ndarray, owner: np.ndarray, offset_: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Pieces of straight vessels: from first_node through the inner points (numbered from ``offset_`` on) to last_node."""
        per = np.bincount(owner, minlength=len(first_node))  # inner points of every vessel
        begin = offset_ + np.cumsum(per) - per
        v = np.repeat(np.arange(len(first_node)), per + 1)
        i = np.arange(len(v)) - (np.cumsum(per + 1) - (per + 1))[v]
        return np.where(i == 0, first_node[v], begin[v] + i - 1), np.where(i == per[v], last_node[v], begin[v] + i), v, i

    landing = NET + bid[link_to]
    ja, jb, jv, ji = chain_pieces(join_a, join_b, j_owner, off_j)
    la, lb, lv, li = chain_pieces(link_from, landing, l_owner, off_l)
    ta, tb, tv, ti = chain_pieces(NET + head["root"], head["place"], t_owner, off_t)
    sa, sb, on_a_way = left_standing(net)
    if not q["revive"]:
        sa, sb = sa[:0], sb[:0]
    n_c, n_j, n_l, n_t, n_s = len(cap_a), len(ja), len(la), len(ta), len(sa)
    ea, eb = np.r_[cap_a, ja, la, ta, NET + sa], np.r_[cap_b, jb, lb, tb, NET + sb]
    what = np.r_[np.zeros(n_c, np.int64), np.full(n_j, JOIN), np.full(n_l, TO_BED1), np.full(n_t, TIE), np.full(n_s, STANDING)]

    def place_of(code: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        own_ = code < NET
        return (np.where(own_, all_x[np.where(own_, code, 0)], net.x[np.where(own_, 0, code - NET)]),
                np.where(own_, all_y[np.where(own_, code, 0)], net.y[np.where(own_, 0, code - NET)]))

    (ax_, ay_), (bx_, by_) = place_of(ea), place_of(eb)
    flat = np.hypot(ax_ - bx_, ay_ - by_)
    mx, my = 0.5 * (ax_ + bx_), 0.5 * (ay_ + by_)
    saved, on_head_piece = in_saved(mx, my), on_the_head(mx, my)
    bed_piece = what <= JOIN

    # ---- the ears (the rule that takes the place of the removal): what the bed hangs on, and which pieces lie on an ear
    kind_of_drawn = np.zeros(max(tree_nodes, 1), np.int64)
    kind_of_drawn[drawn["a"]] = drawn["kind"]
    kind_of_drawn[drawn["b"]] = drawn["kind"]
    s_nodes = np.unique(np.r_[sa, sb]).astype(np.int64)
    s_drawn = s_nodes[s_nodes < tree_nodes]
    s_live = s_nodes[(s_nodes >= tree_nodes) & on_a_way[s_nodes]]
    foot_code = np.r_[landing[~bdead[link_to]], NET + head["root"], NET + s_drawn, NET + s_live]
    foot_kind = np.r_[np.zeros(int((~bdead[link_to]).sum()), np.int64), head["kind"], kind_of_drawn[s_drawn], np.zeros(len(s_live), np.int64)]
    foot_code, first_ = np.unique(foot_code, return_index=True)
    foot_kind = foot_kind[first_]
    foot_node = foot_code - NET
    fcx, fcy = H.cell_names(net.x[foot_node], net.y[foot_node])
    foot_delta = 1e-9 * (0.1 + H.hash01(key, H.STREAMS["rpc_ear"], fcx, fcy, np.floor(net.z[foot_node] / 1e-4).astype(np.int64)))
    weight = np.where(bed_piece, flat, LIGHT * (flat + 1e-3))
    codes, inverse = np.unique(np.r_[ea, eb], return_inverse=True)
    ca_, cb_ = inverse[: len(ea)], inverse[len(ea) :]
    feet = np.searchsorted(codes, foot_code)
    present = (feet < len(codes)) & (codes[np.minimum(feet, len(codes) - 1)] == foot_code) if len(codes) else np.zeros(0, bool)
    alive, on_ear, ear_stats = _ears(len(codes), ca_, cb_, weight, feet[present], foot_kind[present], foot_delta[present], q["ear"])
    is_foot = np.zeros(len(codes), bool)
    is_foot[feet[present]] = True
    stands = is_foot | on_ear  # a node that stands on a way: a foot, or a node of an ear
    # a link or a tie that leaves a point of an ear and ends on something that stands on a way is an ear by itself
    keep = alive.copy()
    link_ok = on_ear[np.searchsorted(codes, link_from)] & stands[np.searchsorted(codes, landing)] if n_l else np.zeros(0, bool)
    tie_ok = on_ear[np.searchsorted(codes, head["place"])] & stands[np.searchsorted(codes, NET + head["root"])] if n_t else np.zeros(0, bool)
    keep[n_c + n_j : n_c + n_j + n_l] |= link_ok[lv]
    keep[n_c + n_j + n_l : n_c + n_j + n_l + n_t] |= tie_ok[tv]
    join_ok = np.zeros(len(join_a), bool)
    if q["join_between_ears"] and n_j:
        # (a switch) a join between two points of ears is an ear by itself
        join_ok = on_ear[np.searchsorted(codes, join_a)] & on_ear[np.searchsorted(codes, join_b)]
        keep[n_c : n_c + n_j] |= join_ok[jv]
    point_stands = np.zeros(n0, bool)
    own_codes = codes < n0
    point_stands[codes[own_codes]] = on_ear[own_codes]
    # (a piece of a capillary beside a kept join that is itself on no ear cannot be: a kept join ends on two points of ears)
    ear_stats.update(
        links_laid=int(len(link_from)), links_on_an_ear=int(len(np.unique(lv[alive[n_c + n_j : n_c + n_j + n_l]]))), links_made=int(len(np.unique(lv[keep[n_c + n_j : n_c + n_j + n_l]]))),
        ties_laid=int(len(head["root"])), ties_made=int(len(np.unique(tv[keep[n_c + n_j + n_l : n_c + n_j + n_l + n_t]]))),
        joins_laid=int(len(join_a)), joins_made=int(len(np.unique(jv[keep[n_c : n_c + n_j]]))),
        pieces_left_standing_by_the_other_beds=int(n_s), of_these_brought_onto_an_ear=int(alive[n_c + n_j + n_l + n_t :].sum()),
        their_length_mm=float(flat[n_c + n_j + n_l + n_t :][alive[n_c + n_j + n_l + n_t :]].sum()),
    )
    before_saved, after_saved = float(flat[bed_piece & saved].sum()), float(flat[bed_piece & saved & keep].sum())
    before_head, after_head = float(flat[bed_piece & on_head_piece].sum()), float(flat[bed_piece & on_head_piece & keep].sum())
    ear_stats.update(
        bed_before_the_ears_in_what_is_saved_mm=before_saved, on_no_ear_in_what_is_saved_mm=before_saved - after_saved,
        share_of_the_bed_on_no_ear_in_what_is_saved=(before_saved - after_saved) / max(before_saved, 1e-12),
        on_the_nerve_head=dict(bed_before_the_ears_mm=before_head, on_no_ear_mm=before_head - after_head, share_on_no_ear=(before_head - after_head) / max(before_head, 1e-12)),
    )
    stats["ears"] = ear_stats
    made["joins"] = ear_stats["joins_made"]
    stats["joins"] = made
    linked["links"] = ear_stats["links_made"]

    # ---- a tip of a drawn vessel at which nothing stands takes the nearest free point of the bed that stands on an ear
    tie_place_made = np.unique(head["place"][np.unique(tv[keep[n_c + n_j + n_l : n_c + n_j + n_l + n_t]])]) if n_t else np.zeros(0, np.int64)
    tie_root_made = np.unique(head["root"][np.unique(tv[keep[n_c + n_j + n_l : n_c + n_j + n_l + n_t]])]) if n_t else np.zeros(0, np.int64)
    free_point = point_stands & ~in_use
    free_point[tie_place_made] = False
    tips = _tip_ties(q, drawn, walls, own, along, net, widest, nx_, ny_, nz_, free_point, tie_root_made, disc, edge)
    stats["tips"] = tips["stats"]
    ux_, uy_, uz_, u_owner, _ = straight(net.x[tips["root"]], net.y[tips["root"]], net.z[tips["root"]], nx_[tips["place"]], ny_[tips["place"]], nz_[tips["place"]], True)
    off_u = len(all_x)
    all_x, all_y, all_z = np.r_[all_x, ux_], np.r_[all_y, uy_], np.r_[all_z, uz_]
    ua, ub, uv, ui = chain_pieces(NET + tips["root"], tips["place"], u_owner, off_u)
    n_u = len(ua)

    # ---- what is made: the pieces on ears, the links and ties that hang on them, the ties of the tips (never a piece left standing)
    mine = keep & (what != STANDING)
    fa_code, fb_code = np.r_[ea[mine], ua], np.r_[eb[mine], ub]
    what_f = np.r_[what[mine], np.full(n_u, TIP_TIE)]
    # the name of every piece (for the lumen of its vessel): sheet, lattice cell, point, what it is, its number along a join, link or tie
    src_all = np.r_[cap_a, join_a[jv], link_from[lv], head["place"][tv], np.zeros(n_s, np.int64)]
    sub_all = np.r_[np.zeros(n_c, np.int64), ji, li, ti, np.zeros(n_s, np.int64)]
    kind_all = np.r_[np.zeros(n_c + n_j + n_l, np.int64), head["kind"][tv], np.zeros(n_s, np.int64)]
    src_node = np.r_[src_all[mine], tips["place"][uv]]
    sub = np.r_[sub_all[mine], ui]
    tie_kind = np.r_[kind_all[mine], tips["kind"][uv]]
    piece_name = H.hash_u64(key, H.STREAMS["rpc_lumen"], cap["sheet"][n_cap[src_node]], cap["ci"][n_cap[src_node]], cap["cj"][n_cap[src_node]], n_h[src_node], what_f, sub)
    sheet_piece = cap["sheet"][n_cap[src_node]]
    (fax, fay), (fbx, fby) = place_of(fa_code), place_of(fb_code)
    seg_f = np.hypot(fax - fbx, fay - fby)
    fmx, fmy = 0.5 * (fax + fbx), 0.5 * (fay + fby)
    in_save, head_f = in_saved(fmx, fmy), on_the_head(fmx, fmy)

    # ---- the check (no rule: nothing is taken out by it): by the rule of the prototype's removal, with no bound, is every
    # piece that was made on a way from a drawn artery to a drawn vein? And which pieces left standing by the other beds are now?
    if q["check_ways"]:
        left_a, left_b, _ = left_standing(net)
        (qx, qy), (rx, ry) = place_of(NET + left_a), place_of(NET + left_b)
        stats["check_of_ways"] = _check_ways(fa_code, fb_code, what_f, seg_f, in_save, NET + left_a, NET + left_b, np.hypot(qx - rx, qy - ry),
                                             in_saved(0.5 * (qx + rx), 0.5 * (qy + ry)), tree_nodes, kind_of_drawn, on_a_way)

    # ---- the vessels between junctions, their lumens (one hashed number per vessel: the least name of its pieces)
    codes_f, inverse_f = np.unique(np.r_[fa_code, fb_code], return_inverse=True)
    fa_, fb_ = inverse_f[: len(fa_code)], inverse_f[len(fa_code) :]
    total = len(codes_f)
    degree = np.bincount(np.r_[fa_, fb_], minlength=total)
    hold = (degree != 2) | (codes_f >= NET)
    chain, n_chain, _, _, _ = SP.chains(total, fa_, fb_, hold)
    chain_name = np.full(n_chain, np.iinfo(np.uint64).max, np.uint64)
    np.minimum.at(chain_name, chain, piece_name)
    z = H.normal(H.mix(chain_name))[chain]
    is_tie = what_f >= TIE
    radius = 0.5 * lumen * np.clip(np.exp(q["lumen_sd"] * z), 0.62, 1.45)
    radius = np.where(is_tie, 0.5 * lumen * np.where(tie_kind == ARTERY, p["a2"], p["v1"]) * np.exp(0.10 * z), radius)
    kind = np.where(is_tie, tie_kind, CAPILLARY)
    bed = np.where(what_f <= JOIN, NFL_BED, CONNECTING)
    role = np.where(what_f <= JOIN, RPC, np.where(what_f == TO_BED1, LINK, np.where(tie_kind == ARTERY, A1, V1)))

    # ---- into the graph of the field (a point of this bed is written where it stands: it takes none of the waviness)
    local = codes_f < NET
    new_local = codes_f[local]
    number = np.where(local, 0, codes_f - NET)
    number[local] = net.count + np.arange(len(new_local))
    net.x = np.r_[net.x, all_x[new_local]]
    net.y = np.r_[net.y, all_y[new_local]]
    net.z = np.r_[net.z, all_z[new_local]]
    net.warp = np.r_[net.warp, np.zeros(len(new_local))]
    net.count += len(new_local)
    fa, fb = number[fa_], number[fb_]
    # blood runs from an arterial tie into the bed and out of it through a venous one (the direction of a piece is a label only)
    flip = is_tie & (tie_kind == VEIN)
    fa, fb = np.where(flip, fb, fa), np.where(flip, fa, fb)
    # ``before`` names the piece's own first node: assemble.courses then writes a piece that it has to cut in two (the last
    # piece of a link, whose far node takes the waviness of the tissue) on its straight line, without a bow
    add = dict(a=fa, b=fb, radius=radius, kind=kind, bed=bed, role=role, unit=np.full(len(fa), -1), before=fa, after=np.full(len(fa), -1),
               side=np.zeros(len(fa)), strand=net.strands + chain)
    net.links = {k: np.r_[v, np.asarray(add[k]).astype(v.dtype)] for k, v in net.links.items()}
    net.strands += n_chain
    if getattr(net, "left_on_no_way", None) is not None:
        net.left_on_no_way = np.r_[net.left_on_no_way, np.zeros(len(fa), bool)]
    by_what = {name: float(seg_f[in_save & (what_f == w_)].sum()) for name, w_ in (("capillaries", 0), ("joins", JOIN), ("links", TO_BED1), ("ties", TIE), ("ties_of_tips", TIP_TIE))}
    stats["made"] = dict(
        nodes=int(len(new_local)), pieces=int(len(fa)), vessels_between_junctions=int(n_chain), length_in_what_is_saved_mm=by_what,
        by_sheet_in_what_is_saved_mm={str(s): float(seg_f[in_save & (what_f <= JOIN) & (sheet_piece == s)].sum()) for s in range(3)},
    )
    stages["capillaries_on_ears_mm"] = round(by_what["capillaries"], 2)
    stages["joins_on_ears_mm"] = round(by_what["joins"], 2)
    stages["bed_made_over_asked"] = round((by_what["capillaries"] + by_what["joins"]) / max(asked, 1e-9), 3)
    head_stages.update(capillaries_on_ears_mm=round(float(seg_f[head_f & (what_f == 0)].sum()), 2), joins_on_ears_mm=round(float(seg_f[head_f & (what_f == JOIN)].sum()), 2),
                       ties_mm=round(float(seg_f[head_f & (what_f >= TIE)].sum()), 2))
    stats["nerve_head"]["length_step_by_step"] = head_stages
    stats["walls"] = dict(asked_in_space=bool(walls.in_space), pieces_of_capillaries_and_joins_stopped_by_the_test_in_space_alone=int(walls.stopped_in_space_alone))
    stats["seconds"] = round(time.time() - start, 2)
    stats["processor_seconds"] = round(time.process_time() - cpu, 2)
    return stats
