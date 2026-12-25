exec(open("/dev/shm/look2/feet_code1.py").read().split('edit("scene.py",[')[0])
edit("scene.py",[
('''    a node at which a venule between beds ends and from which it rises, and it is in the slab
    where its depth lies at or below the top and above the bottom at its place.
''','''    a node at which a venule between beds ends and from which it rises, and it is in the slab
    where its depth lies at or below the top and above the bottom at its place, or at the
    nearest place of the fine grid.
'''),
('''            feet=_locked(in_the_plane[_between(surfaces, preset.slabs[name], feet)]),
''','''            feet=_locked(in_the_plane[_between(surfaces, preset.slabs[name], plane, feet)]),
'''),
('''def _between(surfaces: Surfaces, rule: SlabRule, at: pd.DataFrame) -> np.ndarray:
    """Which nodes lie in a slab: at or below its top and above its bottom at their place.
    A place at which the surfaces have no depth lies in none."""
    top_um, bottom_um = slab_bounds(
        surfaces, rule, at["x"].to_numpy(dtype=float), at["y"].to_numpy(dtype=float)
    )
    depth_um = at["depth"].to_numpy(dtype=np.float64) * 1000.0
    return (top_um <= depth_um) & (depth_um < bottom_um)
''','''def _between(
    surfaces: Surfaces, rule: SlabRule, plane: Grid, nodes: pd.DataFrame
) -> np.ndarray:
    """Which nodes lie in a slab: at or below its top and above its bottom at their place,
    or for a node beside the A-scans of field and margin at the nearest of these."""
    x, y = plane.x_mm(A_SCANS_BEYOND), plane.y_mm(A_SCANS_BEYOND)
    top_um, bottom_um = slab_bounds(
        surfaces,
        rule,
        np.clip(nodes["x"].to_numpy(dtype=np.float64), x[0], x[-1]),
        np.clip(nodes["y"].to_numpy(dtype=np.float64), y[-1], y[0]),
    )
    depth_um = nodes["depth"].to_numpy(dtype=np.float64) * 1000.0
    return (top_um <= depth_um) & (depth_um < bottom_um)
'''),
])
O2=O
edit("compose.py",[
('''The two rules say what a picture shows, and not why. A device that subtracts a share of
''','''**The grey about the feet of rising venules** (:func:`grey_at_feet`). Under a preset with a
``foot_grey`` such a slab has a soft grey where the venules that drain the bed rise from it
(``Slab.feet`` of a scene): with a level g and a reach s, at every A-scan

    V x g x sum of exp(-d^2 / (2 s^2))

over the feet in the slab, with d the distance in the plane from the foot to the place that
the A-scan reads. A local background would take most of it away again, and what published
pictures show at the places where their capillaries gather lies on slabs that have lost
theirs: so whoever composes a picture lays it on when the background is taken. The gaps
between the capillaries are brighter there, and as rough as the noise is.

These rules say what a picture shows, and not why. A device that subtracts a share of
'''),
('''def composed(
    flow: np.ndarray,
''','''def grey_at_feet(scene: Scene, slab: str, shifts: np.ndarray | None = None) -> np.ndarray:
    """The soft grey of a slab about the feet of the venules that rise from it, at every
    A-scan, in units of V: the level of ``foot_grey`` of the preset times the sum, over the
    feet of the slab, of a Gaussian of the distance from the foot, with the second number of
    ``foot_grey`` for its sigma (um).

    A foot beside the field counts as one in it does. ``shifts`` gives, for a volume whose
    B-scans are displaced, the place at which every A-scan reads, as for
    :func:`tail_weights`. Whoever composes a picture adds the grey, times the unit, to a slab
    without its projections once the display has taken its backgrounds, and gives it to
    nothing else: the slab before the removal has none. ``ValueError`` is raised for a slab
    that the preset does not have.
    """
    level, sigma_um = scene.preset.foot_grey
    grid, feet = scene.grid, _slab(scene, slab).feet
    grey = np.zeros((grid.a_scans, grid.a_scans))
    if level == 0:
        return grey
    centres = grid.margin_px + FINE_PER_A_SCAN * (np.arange(grid.a_scans) + 0.5)
    column, row = np.meshgrid(centres, centres)
    if shifts is not None:
        column, row = column + shifts[..., 0], row - shifts[..., 1]
    twice = 2.0 * (sigma_um / grid.fine_um) ** 2
    with np.errstate(under="ignore"):
        for foot_column, foot_row in feet:
            grey += np.exp(-((column - foot_column) ** 2 + (row - foot_row) ** 2) / twice)
    return level * grey


def composed(
    flow: np.ndarray,
'''),
])
