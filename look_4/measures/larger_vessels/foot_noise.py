"""foot_grey becomes foot_noise (a grainy haze: a stronger static noise about the feet), removal_grain goes"""
from pathlib import Path
O = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src/vivarium_eye_vessels/octa")
def edit(name, pairs):
    F = O / name; s = F.read_text()
    for old, new in pairs:
        assert s.count(old) == 1, (name, s.count(old), old[:100])
        s = s.replace(old, new)
    F.write_text(s)
def cut(name, begin, end, new=""):
    F = O / name; s = F.read_text(); assert s.count(begin) == 1 and s.count(end) >= 1, (name, begin[:60], s.count(begin), s.count(end))
    a = s.index(begin); b = s.index(end, a); F.write_text(s[:a] + new + s[b:])
edit("randomise.py", [('''    "gaps": 7010,
    "grain": 7011,
}''', '''    "gaps": 7010,
}''')])
# --- presets
edit("presets.py", [
('''    "removal_grain": (0.0, _MOST_SIGMA_PX),
''', ''),
('''    foot_grey: tuple[float, float] = (0.0, 0.0)
    removal_grain: tuple[float, float, float] = (0.0, 0.0, 0.0)
''', '''    foot_noise: tuple[float, float] = (0.0, 0.0)
'''),
('''        if self.foot_grey[0] > 0 and self.foot_grey[1] == 0:
            raise ValueError(
                "Field 'foot_grey' of a Preset takes a sigma above 0 beside a level above "
                f"0; got {self.foot_grey!r}."
            )
        if self.removal_grain[0] > 1:
            raise ValueError(
                "Field 'removal_grain' of a Preset takes a coefficient of variation from 0 to "
                f"1 before its two lengths in pixels; got {self.removal_grain!r}."
            )
''', '''        if self.foot_noise[0] > 0 and self.foot_noise[1] == 0:
            raise ValueError(
                "Field 'foot_noise' of a Preset takes a sigma above 0 beside a strength above "
                f"0; got {self.foot_noise!r}."
            )
'''),
('''    "foot_grey": Form(
        "foot_grey",
        "is the level in V, and the sigma in um, of a soft grey that a slab from which the "
        "device removes projections has about the foot of every venule that rises from it",
        (0.0, 0.0),
    ),
    "removal_grain": Form(
        "removal_grain",
        "is how much rougher the flow of a slab is from which the device removes "
        "projections: a coefficient of variation, and the length in pixels over which that "
        "grain is alike along the rows and across them",
        (0.0, 0.0, 0.0),
    ),
''', '''    "foot_noise": Form(
        "foot_noise",
        "is how many times its own strength the static noise of a slab from which the device "
        "removes projections gains at the foot of every venule that rises from it, and the "
        "sigma in um within which it does",
        (0.0, 0.0),
    ),
'''),
('''    """The values of a tuple of a record in words: what they are."""
    first, second, *more = get_args(kind)
    if first is str:
        return "the name of a surface and an offset in um"
    if dataclasses.is_dataclass(first):
        return f"the {first.__name__} of the inner and of the outer zone"
    if more:
        return "three numbers"
    return "two whole numbers" if second is int else "two numbers"
''', '''    """A pair of a record in words: what its two values are."""
    first, second = get_args(kind)
    if first is str:
        return "the name of a surface and an offset in um"
    if dataclasses.is_dataclass(first):
        return f"the {first.__name__} of the inner and of the outer zone"
    return "two whole numbers" if second is int else "two numbers"
'''),
('''    "removal_background",
    "foot_grey",
    "drift_um",
''', '''    "removal_background",
    "foot_noise",
    "drift_um",
'''),
('''``foot_grey`` is a level in V and a sigma in um:
    with a level above 0, which takes a sigma above 0, such a slab has a grey of that level
    about the foot of every venule that rises from it, under a Gaussian of that sigma (0 and
    0, the default: none).''', '''``foot_noise`` is a strength and a sigma in um:
    with a strength above 0, which takes a sigma above 0, the static noise of such a slab is
    stronger about the foot of every venule that rises from it, by so many times itself at
    the foot and by less away from it, under a Gaussian of that sigma (0 and 0, the default:
    nowhere).'''),
('''    "foot_grey": (0.021, 90.0),
''', '''    "foot_noise": (6.0, 75.0),
'''),
])
# --- compose
cut("compose.py", '''def grain_of_removal(scene: Scene, slab: str, seed: int, speckle: float) -> np.ndarray:
''', '''def grey_at_feet(scene: Scene, slab: str, shifts: np.ndarray | None = None) -> np.ndarray:
''')
cut("compose.py", '''def grey_at_feet(scene: Scene, slab: str, shifts: np.ndarray | None = None) -> np.ndarray:
''', '''def composed(
''', '''def haze_at_feet(
    scene: Scene, slab: str, shifts: Sequence[np.ndarray | None] = (None,)
) -> np.ndarray:
    """By how much the static noise of a slab is stronger about the feet of the venules that
    rise from it, as a factor at every A-scan: 1 + k x exp(-d^2 / (2 s^2)), with k and s (um)
    the two numbers of ``foot_noise`` of the preset and d the distance in the plane from the
    place that the A-scan reads to the nearest foot; 1 everywhere in a slab without a foot.

    A foot beside the field counts as one in it does. ``shifts`` has for every volume of a
    scan the place at which its A-scans read, as for :func:`tail_weights`; the factor is the
    mean over the volumes, for the noise of a scan is drawn once. Whoever asks for a
    :func:`static_noise` multiplies its ``gain`` by it. ``ValueError`` is raised for a slab
    that the preset does not have.
    """
    strength, sigma_um = scene.preset.foot_noise
    grid, feet = scene.grid, _slab(scene, slab).feet
    haze = np.ones((grid.a_scans, grid.a_scans))
    if strength == 0 or not len(feet):
        return haze
    centres = grid.margin_px + FINE_PER_A_SCAN * (np.arange(grid.a_scans) + 0.5)
    for of_volume in shifts:
        column, row = np.meshgrid(centres, centres)
        if of_volume is not None:
            column, row = column + of_volume[..., 0], row - of_volume[..., 1]
        away_px, _ = cKDTree(feet).query(np.stack([column, row], axis=-1))
        # in sigmas, so that no sigma is too small or too great for the square
        with np.errstate(under="ignore", over="ignore"):
            near = np.exp(-0.5 * (away_px * (grid.fine_um / sigma_um)) ** 2)
            haze += strength * near / len(shifts)
    return haze


''')
edit("compose.py", [
('''    1 less the share that is lost (:func:`lost_to_removal`), times the grain that the removal
    gives it (:func:`grain_of_removal`), None for a preset with neither. There are three
    cases:
''', '''    1 less the share that is lost (:func:`lost_to_removal`), None for a preset without such a
    loss. There are three cases:
'''),
])
cut("compose.py", '''**The grey about the feet of rising venules** (:func:`grey_at_feet`). Under a preset with a
''', '''These rules say what a picture shows, and not why. A device that subtracts a share of
''', '''**The haze about the feet of rising venules** (:func:`haze_at_feet`). Under a preset with a
``foot_noise`` the static noise of such a slab is stronger where the venules that drain the
bed rise from it (``Slab.feet`` of a scene): with a strength k and a reach s it is at every
A-scan

    1 + k x exp(-d^2 / (2 s^2))

times itself, with d the distance in the plane from the place that the A-scan reads to the
nearest foot in the slab. It stands for the capillaries that gather there and are finer than
an A-scan: the gaps between the vessels are brighter there, and as rough as a noise is. A
smooth grey in its place was tried, and readers of pictures took it for a mark of the
simulated ones.

''')
# --- acquire
edit("acquire.py", [
('''- *A soft grey about the feet of rising venules*, for a preset that has a ``foot_grey``. A
  slab from which the device removes projections has it where the venules that drain a bed
  rise from it (:func:`~vivarium_eye_vessels.octa.compose.grey_at_feet`), in every scan. A
  volume has it where its A-scans read, under the reflectance and the dark lines as a flow
  is, and it is merged and smoothed as a flow. It is laid on in the last step but one, when
  the display has taken its backgrounds, before what is left below 0 becomes 0.
''', '''- *A haze about the feet of rising venules*, for a preset that has a ``foot_noise``. The
  static noise of a slab from which the device removes projections is stronger where the
  venules that drain a bed rise from it
  (:func:`~vivarium_eye_vessels.octa.compose.haze_at_feet`), in every scan that has a static
  noise, and where the A-scans of its volumes read, in their mean.
'''),
('''``foot_grey``, and ``background_most`` and ``background_wide`` of the display.''', '''``foot_noise``, and ``background_most`` and ``background_wide`` of the display.'''),
('''``removal_background`` and ``foot_grey``)''', '''``removal_background`` and ``foot_noise``)'''),
('''    pitch_um: float,
    grey_v: np.ndarray | None = None,
) -> np.ndarray:
''', '''    pitch_um: float,
) -> np.ndarray:
'''),
('''    ``grey_v`` is a grey in units of V that is laid on when both are taken. Nothing falls
    below 0 then, so that where a grey lies more is left of the ground between vessels.
    ``pitch_um`` is the size of a pixel. A background over more than 256 pixels raises
    ``ValueError``.
''', '''    ``pitch_um`` is the size of a pixel. Nothing falls below 0. A background over more than
    256 pixels raises ``ValueError``.
'''),
('''    if grey_v is not None:
        picture = picture + grey_v
    if backgrounds:
        picture = np.maximum(picture, 0.0)
    return picture
''', '''        picture = np.maximum(picture, 0.0)
    return picture
'''),
('''    of_feet: dict[str, list[np.ndarray]] = {
        name: []
        for name in computed
        if preset.foot_grey[0] > 0 and preset.slabs[name].removal
    }
''', ''),
('''        for name, of_volumes in of_feet.items():
            at_feet = compose.grey_at_feet(scene, name, moved.shifts[volume])
            of_volumes.append(_dimmed(at_feet * of_flow, left))
''', ''),
('''        fields = compose.zone_fields(scene, seed)
        of_noise = compose.noise_gain(log_reflectance)
        noise = {
            name: compose.static_noise(
                scene, fields, name, unit, of_noise, acquisition.background
            )
            for name in computed
        }
''', '''        fields = compose.zone_fields(scene, seed)
        of_noise = dict.fromkeys(computed, compose.noise_gain(log_reflectance))
        for name in computed:
            if preset.foot_noise[0] > 0 and preset.slabs[name].removal:
                haze = compose.haze_at_feet(scene, name, moved.shifts)
                of_noise[name] = of_noise[name] * haze
        noise = {
            name: compose.static_noise(
                scene, fields, name, unit, of_noise[name], acquisition.background
            )
            for name in computed
        }
'''),
('''    # what the removal leaves of the flow of a slab: less by what is lost, and rougher
    left_of_flow = {name: 1.0 - share for name, share in lost.items()}
    if preset.removal_grain[0] > 0:
        for name in with_tail:
            if preset.slabs[name].removal:
                grain = compose.grain_of_removal(scene, name, seed, acquisition.speckle)
                left_of_flow[name] = left_of_flow.get(name, 1.0) * grain

    laid_on = {
        name: merged(of_volumes, preset.smooth_px) * acquisition.display_gain
        for name, of_volumes in of_feet.items()
    }

''', ''),
('''            left_of_flow.get(name),
''', '''            1.0 - lost[name] if name in lost else None,
'''),
('''            grid.pitch_um,
            laid_on.get(name),
        )
''', '''            grid.pitch_um,
        )
'''),
])
print("code done")
