E = [
(
'''theirs: so whoever composes a picture lays it on when the background is taken. The gaps
between the capillaries are brighter there, and as rough as the noise is.
''',
'''theirs: so whoever composes a picture lays it on when the background is taken. The gaps
between the capillaries are brighter there, and as rough as the noise is.

**The grey ground in patches** (:func:`grey_in_patches`, :func:`grain_of_scan`). Under a
preset with a ``veil`` such a slab has a faint grey between its vessels as under them, more in
one place than in the next: at every A-scan

    V x level x c x h x g

with c a number of the tissue that is 0 over part of it and changes smoothly from place to
place, h how many vessels the slab holds about the place, 0 at the edge of a dark middle and
in it, and g the grain of the scan (:class:`~vivarium_eye_vessels.octa.presets.Veil` has the
three). Published deep pictures are grey in some patches of the ground between their
capillaries and black in others. What it is that is seen there is not known: capillaries that
no line of the picture resolves would look so, and so would what a removal leaves. It is laid
on where the grey about the feet is, and is in no label and in no truth of a vessel.
''',
),
(
'''from vivarium_eye_vessels.octa import raster
from vivarium_eye_vessels.octa.presets import _MOST_SIGMA_PX, Noise, SlabRule
''',
'''from vivarium_eye_vessels.octa import raster, uneven
from vivarium_eye_vessels.octa.presets import _MOST_SIGMA_PX, Noise, SlabRule
''',
),
(
'''# Flow that the removal of projections took away is marked where it was above this level,
''',
'''# The grain of a grey ground in patches is alike over this many A-scans (a sigma).
_GRAIN_PX = 0.6
# Flow that the removal of projections took away is marked where it was above this level,
''',
),
(
'''def composed(
    flow: np.ndarray,
    tail: np.ndarray | None,
''',
'''def grey_in_patches(
    scene: Scene, slab: str, shifts: np.ndarray | None = None
) -> np.ndarray:
    """The faint grey ground of a slab under the ``veil`` of the preset, at every A-scan, in
    units of V and without the grain of a scan (:func:`grain_of_scan`): the level x c x h of
    :class:`~vivarium_eye_vessels.octa.presets.Veil`, and 0 for a preset without one.

    ``shifts`` gives, for a volume whose B-scans are displaced, the place at which every A-scan
    reads, as for :func:`tail_weights`. Whoever composes a picture lays the grey on where that
    of :func:`grey_at_feet` is laid on, and gives it to nothing else. ``ValueError`` is raised
    for a slab that the preset does not have and for a reach over more than 256 A-scans.
    """
    grid, held, veil = scene.grid, _slab(scene, slab), scene.preset.veil
    if veil is None:
        return np.zeros((grid.a_scans, grid.a_scans))

    def own_vessels() -> np.ndarray:
        lumen = grid.blocks(held.lumen) / raster.COVER_FULL
        about = _own_flow_about(lumen, veil.reach_um, grid.pitch_um, "veil.reach_um")
        return np.clip(2.0 * about / veil.lumen - 1.0, 0.0, 1.0)

    share = scene.kept(("the share of a veil by the vessels about a place", slab), own_vessels)
    x_mm, y_mm = np.meshgrid(grid.x_mm(), grid.y_mm())
    if shifts is not None:
        x_mm = x_mm + shifts[..., 0] * grid.fine_um / 1000.0
        y_mm = y_mm + shifts[..., 1] * grid.fine_um / 1000.0
        row, column = np.indices(share.shape, dtype=np.float64)
        places = [row - shifts[..., 1] / FINE_PER_A_SCAN, column + shifts[..., 0] / FINE_PER_A_SCAN]
        share = ndimage.map_coordinates(share, places, order=1, mode="nearest")
    patch = uneven.smooth_number(scene.meta["seed"], "veil", x_mm, y_mm, veil.patches_um)
    with np.errstate(under="ignore"):
        patch = np.maximum(patch - veil.begins, 0.0) / (1.0 - veil.begins)
        return veil.level * patch * share


def grain_of_scan(scene: Scene, seed: int) -> np.ndarray:
    """The grain with which the scan of a seed shows a grey ground in patches, at every
    A-scan, 0 or more: max(1 + the ``grain`` of the ``veil`` x n, 0), with n the standard
    normal numbers of the generator of the seed and the stream ``grain`` under a Gaussian of
    0.6 A-scans, wrapped at the edges, of unit variance again. All volumes of the scan have
    the one grain. The preset of the scene has a ``veil``."""
    shape = (scene.grid.a_scans, scene.grid.a_scans)
    normals = generator(seed, "grain").standard_normal(shape)
    return np.maximum(1.0 + scene.preset.veil.grain * _correlated(normals, _GRAIN_PX), 0.0)


def composed(
    flow: np.ndarray,
    tail: np.ndarray | None,
''',
),
]
