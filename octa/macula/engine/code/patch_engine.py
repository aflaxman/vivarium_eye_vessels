"""Apply the code changes of the engine study to the COPY of plexus.py (engine/src). Each replacement must
match exactly once; run once on a fresh copy that already has the new parameters in PARAMS."""
from pathlib import Path

path = Path(__file__).resolve().parent.parent / "src/vivarium_eye_vessels/retina/plexus.py"
s = path.read_text()


def sub(old: str, new: str) -> None:
    global s
    assert s.count(old) == 1, (s.count(old), old[:80])
    s = s.replace(old, new)


sub('ANY_LENGTH = ("carry_levels",)', 'ANY_LENGTH = ("carry_levels", "refine_carry")')

# --- the foveal part of the template, per edge, kept in the mesh ---------------------------------------
sub(
    '''def _late_field(pts: np.ndarray, anat: dict[str, Any], p: dict[str, Any]) -> np.ndarray:''',
    '''def _foveal_log(a: np.ndarray, b: np.ndarray, length: np.ndarray, p: dict[str, Any]) -> np.ndarray:
    """ENGINE STUDY: the logarithm of the foveal part of :func:`_direction_field` alone, for
    every edge: negative for an edge towards the fovea, positive for one round it."""
    middle = 0.5 * (a + b)
    along_edge = (b - a) / np.maximum(length, 1e-12)[:, None]
    distance = np.hypot(middle[:, 0], middle[:, 1])
    radial = (along_edge * middle).sum(axis=1) / np.maximum(distance, 1e-9)
    lo, hi = p["foveal_reach"]
    t = np.clip((distance - lo) / (hi - lo), 0.0, 1.0)
    return p["foveal_gain"] * (1.0 - t * t * (3 - 2 * t)) * (1.0 - 2.0 * radial**2)


def _late_field(pts: np.ndarray, anat: dict[str, Any], p: dict[str, Any]) -> np.ndarray:''',
)
sub(
    '''    hydraulic = hydraulic * _direction_field(a, b, length, anat, p)
''',
    '''    hydraulic = hydraulic * _direction_field(a, b, length, anat, p)
    foveal = _foveal_log(a, b, length, p)
''',
)
sub(
    '''    glen[src, column] = np.r_[length, length][order]
''',
    '''    glen[src, column] = np.r_[length, length][order]
    foveal_log = np.zeros(shape)
    foveal_log[src, column] = np.r_[foveal, foveal][order]
''',
)
sub(
    '''        glen=glen,
        raphe_sys=raphe_sys,''',
    '''        glen=glen,
        foveal_log=foveal_log,
        raphe_sys=raphe_sys,''',
)

# --- the gradient ------------------------------------------------------------------------------------------
sub(
    '''def _edge_gradient(flow: np.ndarray, raphe: np.ndarray, p: dict[str, Any]) -> np.ndarray:
    """Pressure drop per unit hydraulic length of particular edges carrying ``flow``.

    An edge across the watershed of the system (``raphe``) is a capillary link between
    its superior and its inferior half. Its resistance rises steeply with the flow
    asked of it, so the capillary bed at the end of a twig may reach across and a
    vessel may not.
    """
    across = p["raphe_base"] + (flow / p["raphe_q"]) ** p["raphe_power"]
    return _gradient(flow, p) * np.where(raphe, across, 1.0)
''',
    '''def _edge_gradient(
    flow: np.ndarray,
    raphe: np.ndarray,
    p: dict[str, Any],
    gain: np.ndarray | None = None,
    foveal_log: np.ndarray | None = None,
) -> np.ndarray:
    """Pressure drop per unit hydraulic length of particular edges carrying ``flow``.

    An edge across the watershed of the system (``raphe``) is a capillary link between
    its superior and its inferior half. Its resistance rises steeply with the flow
    asked of it, so the capillary bed at the end of a twig may reach across and a
    vessel may not.

    ENGINE STUDY: ``gain`` (per site, ``fine_gain`` times how far the rule holds there)
    raises the gradient of channels of little flow round the fovea, and ``foveal_log``
    (per edge) takes a share of the foveal template from the channels below
    ``template_q``. With both None this is the function of the package.
    """
    across = p["raphe_base"] + (flow / p["raphe_q"]) ** p["raphe_power"]
    gradient = _gradient(flow, p) * np.where(raphe, across, 1.0)
    if gain is not None:
        gradient = gradient * (1.0 + gain / (1.0 + (flow / p["fine_q"]) ** p["fine_power"]))
    if foveal_log is not None:
        thin = 1.0 - np.clip(flow / p["template_q"], 0.0, 1.0)
        gradient = gradient * np.exp(-(1.0 - p["template_thin"]) * thin * foveal_log)
    return gradient


def _study_of(study: dict[str, Any] | None, rows: Any, column: Any = None, wide: bool = False):
    """ENGINE STUDY: the two arguments of :func:`_edge_gradient` for the sites ``rows``:
    for the supply channel of each (``column`` is its column among the neighbours) or,
    with ``wide``, for all the edges of each."""
    if study is None:
        return None, None
    gain, foveal_log = study["gain"], study["foveal_log"]
    if gain is not None:
        gain = gain[rows][:, None] if wide else gain[rows]
    if foveal_log is not None:
        foveal_log = foveal_log[rows] if wide else foveal_log[rows, column]
    return gain, foveal_log
''',
)
sub(
    '''    edge_unit: np.ndarray,
    raphe: np.ndarray,
    p: dict[str, Any],
) -> tuple[np.ndarray, np.ndarray]:''',
    '''    edge_unit: np.ndarray,
    raphe: np.ndarray,
    p: dict[str, Any],
    gain: np.ndarray | None = None,
    foveal_log: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray]:''',
)
sub(
    '''    cost[has_parent] = edge_unit[has_parent] * _edge_gradient(
        flow[has_parent], raphe[has_parent], p
    )''',
    '''    cost[has_parent] = edge_unit[has_parent] * _edge_gradient(
        flow[has_parent],
        raphe[has_parent],
        p,
        None if gain is None else gain[has_parent],
        None if foveal_log is None else foveal_log[has_parent],
    )''',
)
sub(
    '''def _update(tree: Tree, mesh: dict[str, Any], pen: np.ndarray, p: dict[str, Any]) -> None:
    """Bring the flows and pressures of a system up to date with its channels."""
    rows = np.arange(len(tree.par))
    unit = mesh["nlen"][rows, tree.pk] * pen[rows, tree.pk]
    tree.flow, tree.pressure = _flows_and_pressures(
        tree.par, mesh["weight"], tree.attached, unit, tree.raphe[rows, tree.pk], p
    )''',
    '''def _update(
    tree: Tree,
    mesh: dict[str, Any],
    pen: np.ndarray,
    p: dict[str, Any],
    study: dict[str, Any] | None = None,
) -> None:
    """Bring the flows and pressures of a system up to date with its channels."""
    rows = np.arange(len(tree.par))
    unit = mesh["nlen"][rows, tree.pk] * pen[rows, tree.pk]
    gain, foveal_log = _study_of(study, rows, tree.pk)
    tree.flow, tree.pressure = _flows_and_pressures(
        tree.par,
        mesh["weight"],
        tree.attached,
        unit,
        tree.raphe[rows, tree.pk],
        p,
        gain,
        foveal_log,
    )''',
)

# --- attachment and remodelling ---------------------------------------------------------------------------
sub(
    '''def _attach(
    tree: Tree, vascular: np.ndarray, mesh: dict[str, Any], pen: np.ndarray, p: dict[str, Any]
) -> int:''',
    '''def _attach(
    tree: Tree,
    vascular: np.ndarray,
    mesh: dict[str, Any],
    pen: np.ndarray,
    p: dict[str, Any],
    study: dict[str, Any] | None = None,
) -> int:''',
)
sub(
    '''    gradient = _edge_gradient(mesh["weight"][new][:, None], tree.raphe[new], p)
''',
    '''    gradient = _edge_gradient(
        mesh["weight"][new][:, None], tree.raphe[new], p, *_study_of(study, new, wide=True)
    )
''',
)
sub(
    '''    plastic: np.ndarray,
    carry: float = 0.0,
) -> None:''',
    '''    plastic: np.ndarray,
    carry: float = 0.0,
    study: dict[str, Any] | None = None,
) -> None:''',
)
sub(
    '''        gradient = _edge_gradient(np.maximum(tree.flow, carry), tree.raphe[every, tree.pk], p)
''',
    '''        gradient = _edge_gradient(
            np.maximum(tree.flow, carry),
            tree.raphe[every, tree.pk],
            p,
            *_study_of(study, every, tree.pk),
        )
''',
)
sub(
    '''    candidate = neighbour + nlen[rows] * pen[rows] * _edge_gradient(
        tree.flow[rows][:, None], tree.raphe[rows], p
    )''',
    '''    candidate = neighbour + nlen[rows] * pen[rows] * _edge_gradient(
        tree.flow[rows][:, None], tree.raphe[rows], p, *_study_of(study, rows, wide=True)
    )''',
)

# --- the state ---------------------------------------------------------------------------------------------
sub(
    '''        step=0,
        time_days=0.0,
        done=False,
        last_arrival=0.0,
    )
    for vessel_type in (ARTERY, VEIN):
        pen = _avoidance(
            trees[OTHER[vessel_type]].flow, mesh["nbr"], p, p["beta_share"], relief
        )
        _update(trees[vessel_type], mesh, pen, p)
    return state''',
    '''        step=0,
        time_days=0.0,
        done=False,
        last_arrival=0.0,
    )
    # ENGINE STUDY: where the law of the fine vessels holds, and what of it holds while
    # the eye develops. With the defaults both entries are None and nothing below acts.
    lo, hi = p["fine_reach"]
    t = np.clip((from_fovea - lo) / (hi - lo), 0.0, 1.0)
    fine_gain = p["fine_gain"] * (1.0 - t * t * (3 - 2 * t)) if p["fine_gain"] > 0 else None
    state["study_closing"] = (
        dict(gain=fine_gain, foveal_log=None, region=from_fovea < hi)
        if p["refine_rounds"] > 0
        else None
    )
    during = dict(
        gain=fine_gain if p["fine_during"] else None,
        foveal_log=mesh["foveal_log"] if p["template_thin"] != 1.0 else None,
    )
    state["study"] = during if any(v is not None for v in during.values()) else None
    for vessel_type in (ARTERY, VEIN):
        pen = _avoidance(
            trees[OTHER[vessel_type]].flow, mesh["nbr"], p, p["beta_share"], relief
        )
        _update(trees[vessel_type], mesh, pen, p, state["study"])
    return state''',
)
sub(
    '''            for _ in range(ATTACH_ROUNDS):
                if _attach(tree, state["vascular"], mesh, pen, p) == 0:
                    break
                _update(tree, mesh, pen, p)
            for _ in range(p["sweeps_per_step"]):
                _remodel(tree, mesh, pen, p, rng, plastic)
                _update(tree, mesh, pen, p)
            levels = p["carry_levels"]
            if len(levels):
                _remodel(
                    tree, mesh, pen, p, rng, plastic, levels[state["step"] % len(levels)]
                )
                _update(tree, mesh, pen, p)''',
    '''            study = state["study"]
            for _ in range(ATTACH_ROUNDS):
                if _attach(tree, state["vascular"], mesh, pen, p, study) == 0:
                    break
                _update(tree, mesh, pen, p, study)
            for _ in range(p["sweeps_per_step"]):
                _remodel(tree, mesh, pen, p, rng, plastic, study=study)
                _update(tree, mesh, pen, p, study)
            levels = p["carry_levels"]
            if len(levels):
                _remodel(
                    tree,
                    mesh,
                    pen,
                    p,
                    rng,
                    plastic,
                    levels[state["step"] % len(levels)],
                    study=study,
                )
                _update(tree, mesh, pen, p, study)''',
)

# --- the closing stage --------------------------------------------------------------------------------------
sub(
    '''    p, mesh, trees, rng = state["params"], state["mesh"], state["trees"], state["rng"]
    artery, vein = trees[ARTERY], trees[VEIN]
    nbr = mesh["nbr"]
    unshared = False
    for _ in range(UNSHARING_ROUNDS):
        shared = shared_sites(trees, p)
        if len(shared) == 0:
            break
        pen = _avoidance(artery.flow, nbr, p, UNSHARING_PENALTY, state["relief"])
        _update(vein, mesh, pen, p)
        only = np.zeros(len(vein.par), bool)
        only[shared] = True
        only &= ~vein.fixed
        _remodel(vein, mesh, pen, dict(p, p_switch=1.0), rng, only)
        _update(vein, mesh, pen, p)
        unshared = True
    state["shared_edges_left"] = int(len(shared_sites(trees, p)))
    if unshared:
        # the venous pressures are those under the resistance of the rounds: back to
        # the pressures that the rules of development give
        pen = _avoidance(artery.flow, nbr, p, p["beta_share"], state["relief"])
        pen = pen * _couple_lanes(artery.flow, vein.flow, nbr, p, state["couple"])
        _update(vein, mesh, pen, p)
''',
    '''    p, mesh, trees, rng = state["params"], state["mesh"], state["trees"], state["rng"]
    artery, vein = trees[ARTERY], trees[VEIN]
    nbr = mesh["nbr"]
    study = state["study"]
    refined = _refine(state)
    unshared = False
    for _ in range(UNSHARING_ROUNDS):
        shared = shared_sites(trees, p)
        if len(shared) == 0:
            break
        pen = _avoidance(artery.flow, nbr, p, UNSHARING_PENALTY, state["relief"])
        _update(vein, mesh, pen, p, study)
        only = np.zeros(len(vein.par), bool)
        only[shared] = True
        only &= ~vein.fixed
        _remodel(vein, mesh, pen, dict(p, p_switch=1.0), rng, only, study=study)
        _update(vein, mesh, pen, p, study)
        unshared = True
    state["shared_edges_left"] = int(len(shared_sites(trees, p)))
    if unshared or refined:
        # the venous pressures are those under the resistance of the rounds: back to
        # the pressures that the rules of development give
        pen = _avoidance(artery.flow, nbr, p, p["beta_share"], state["relief"])
        pen = pen * _couple_lanes(artery.flow, vein.flow, nbr, p, state["couple"])
        _update(vein, mesh, pen, p, study)
    if refined:
        pen = _avoidance(vein.flow, nbr, p, p["beta_share"], state["relief"])
        pen = pen * _couple_lanes(vein.flow, artery.flow, nbr, p, state["couple"])
        _update(artery, mesh, pen, p, study)


def _refine(state: dict[str, Any]) -> bool:
    """ENGINE STUDY: a closing stage in which the thin channels round the fovea select again.

    For ``refine_rounds`` rounds, each system in turn: the sites within the reach of the
    law of the fine vessels whose channel carries less than ``refine_below`` select
    their channel again, whatever their age, under that law (``fine_gain``) and with
    the share ``refine_template`` of the foveal template; then one look-ahead sweep at
    a level of ``refine_carry``. A channel that carries ``refine_below`` or more at
    that moment keeps its course; its flow is the demand that hangs on it, as always.
    The prescribed vessels of the nerve head never move. Returns whether the stage ran.
    """
    p, mesh, trees, rng = state["params"], state["mesh"], state["trees"], state["rng"]
    closing = state.get("study_closing")
    if closing is None:
        return False
    nbr = mesh["nbr"]
    stage = dict(gain=closing["gain"], foveal_log=None)
    if p["refine_template"] != 1.0:
        mesh = dict(
            mesh, nlen=mesh["nlen"] * np.exp(-(1.0 - p["refine_template"]) * mesh["foveal_log"])
        )
    moved = {ARTERY: [], VEIN: []}
    for round_ in range(p["refine_rounds"]):
        for vessel_type in (ARTERY, VEIN) if round_ % 2 else (VEIN, ARTERY):
            tree, other = trees[vessel_type], trees[OTHER[vessel_type]]
            pen = _avoidance(other.flow, nbr, p, p["beta_share"], state["relief"])
            pen = pen * _couple_lanes(other.flow, tree.flow, nbr, p, state["couple"])
            _update(tree, mesh, pen, p, stage)
            before = tree.par.copy()
            for _ in range(p["sweeps_per_step"]):
                movable = closing["region"] & (tree.flow < p["refine_below"]) & ~tree.fixed
                _remodel(tree, mesh, pen, p, rng, movable, study=stage)
                _update(tree, mesh, pen, p, stage)
            levels = p["refine_carry"]
            if len(levels):
                movable = closing["region"] & (tree.flow < p["refine_below"]) & ~tree.fixed
                _remodel(
                    tree, mesh, pen, p, rng, movable, levels[round_ % len(levels)], study=stage
                )
                _update(tree, mesh, pen, p, stage)
            moved[vessel_type].append(int((tree.par != before).sum()))
    state["refine_moved"] = moved
    return True
''',
)
path.write_text(s)
print("patched", path)
