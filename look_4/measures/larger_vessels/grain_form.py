"""The form removal_grain: the flow of a slab without its projections is rougher"""
from pathlib import Path
WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
O = WT / "src/vivarium_eye_vessels/octa"
def edit(name, pairs):
    F = O / name; s = F.read_text()
    for old, new in pairs:
        assert s.count(old) == 1, (name, s.count(old), old[:100])
        s = s.replace(old, new)
    F.write_text(s)
edit("randomise.py", [('''    "gaps": 7010,
}''', '''    "gaps": 7010,
    "grain": 7011,
}''')])
edit("compose.py", [('''def grey_at_feet(scene: Scene, slab: str, shifts: np.ndarray | None = None) -> np.ndarray:
''', '''def grain_of_removal(scene: Scene, slab: str, seed: int, speckle: float) -> np.ndarray:
    """What the grain that the removal of projections leaves makes of the flow of a slab at
    every A-scan: a factor, 1 in the mean and not below 0.

    It is 1 + g x ``speckle`` x z, with g the first number of ``removal_grain`` of the preset
    and ``speckle`` the setting of the scan of that name. z are the standard normal numbers of
    the generator of the seed, the stream ``grain`` and the key (0, the number of the slab
    among those of the preset), under a Gaussian of the second number along the rows of the
    picture and of the third across them, and of unit variance again. Whoever composes a
    picture multiplies the merged flow of the slab by it. ``ValueError`` is raised for a slab
    that the preset does not have.
    """
    _slab(scene, slab)
    share, along_px, across_px = scene.preset.removal_grain
    number = list(scene.preset.slabs).index(slab)
    normals = generator(seed, "grain", 0, number).standard_normal((scene.grid.a_scans,) * 2)
    grain = _correlated(normals, (across_px, along_px))
    return np.maximum(1.0 + share * speckle * grain, 0.0)


def grey_at_feet(scene: Scene, slab: str, shifts: np.ndarray | None = None) -> np.ndarray:
''')])
edit("acquire.py", [('''        flow = merged(flows[name], preset.smooth_px)
''', '''        flow = merged(flows[name], preset.smooth_px)
        if preset.removal_grain[0] > 0 and preset.slabs[name].removal:
            flow *= compose.grain_of_removal(scene, name, seed, acquisition.speckle)
''')])
edit("presets.py", [
('''    foot_grey: tuple[float, float] = (0.0, 0.0)
''', '''    foot_grey: tuple[float, float] = (0.0, 0.0)
    removal_grain: tuple[float, float, float] = (0.0, 0.0, 0.0)
'''),
('''        "device removes projections has about the foot of every venule that rises from it",
        (0.0, 0.0),
    ),
''', '''        "device removes projections has about the foot of every venule that rises from it",
        (0.0, 0.0),
    ),
    "removal_grain": Form(
        "removal_grain",
        "is how much rougher the flow of a slab is from which the device removes "
        "projections: a coefficient of variation, and the length in pixels over which that "
        "grain is alike along the rows and across them",
        (0.0, 0.0, 0.0),
    ),
'''),
])
print("done")
