from pathlib import Path
O = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src/vivarium_eye_vessels/octa")
def edit(name, pairs):
    F = O / name; s = F.read_text()
    for old, new in pairs:
        assert s.count(old) == 1, (name, s.count(old), old[:100])
        s = s.replace(old, new)
    F.write_text(s)
edit("compose.py", [
('''    unit: float,
    gain: np.ndarray | float,
    background: float,
) -> np.ndarray:
    """The static noise of a slab of a scene at every A-scan.
''', '''    unit: float,
    gain: np.ndarray | float,
    background: float,
    haze: np.ndarray | float = 1.0,
) -> np.ndarray:
    """The static noise of a slab of a scene at every A-scan.
'''),
('''    what the reflectance of the scan makes of the noise (:func:`noise_gain`) and
    ``background`` the background setting of the scan. From each zone the slab takes
''', '''    what the reflectance of the scan makes of the noise (:func:`noise_gain`),
    ``background`` the background setting of the scan and ``haze`` by how much the noise of
    the outer zone is stronger (:func:`haze_at_feet`). From each zone the slab takes
'''),
('''    by ``scale_per_um`` for every um of the zone that the slab holds, times unit, gain
    and background, and not below 0. The slab has the largest value of its zones, and 0
    where it holds nothing of either.
''', '''    by ``scale_per_um`` for every um of the zone that the slab holds, times unit, gain and
    background, in the outer zone times ``haze``, and not below 0. The slab has the largest
    value of its zones, and 0 where it holds nothing of either.
'''),
('''        np.maximum(level, of_zone * unit * gain * background, out=level)
''', '''        if rule is rules[-1]:
            of_zone = of_zone * haze
        np.maximum(level, of_zone * unit * gain * background, out=level)
'''),
('''    """By how much the static noise of a slab is stronger about the feet of the venules that
    rise from it, as a factor at every A-scan: 1 + k x exp(-d^2 / (2 s^2)), with k and s (um)
    the two numbers of ``foot_noise`` of the preset and d the distance in the plane from the
    place that the A-scan reads to the nearest foot; 1 everywhere in a slab without a foot.
''', '''    """By how much the static noise of the outer zone is stronger in a slab about the feet of
    the venules that rise from it, as a factor at every A-scan: 1 + k x exp(-d^2 / (2 s^2)),
    with k and s (um) the two numbers of ``foot_noise`` of the preset and d the distance in
    the plane from the place that the A-scan reads to the nearest foot; 1 everywhere in a
    slab without a foot.
'''),
('''    mean over the volumes, for the noise of a scan is drawn once. Whoever asks for a
    :func:`static_noise` multiplies its ``gain`` by it. ``ValueError`` is raised for a slab
    that the preset does not have.
''', '''    mean over the volumes, for the noise of a scan is drawn once. ``ValueError`` is raised
    for a slab that the preset does not have.
'''),
('''``foot_noise`` the static noise of such a slab is stronger where the venules that drain the
bed rise from it (``Slab.feet`` of a scene): with a strength k and a reach s it is at every
A-scan
''', '''``foot_noise`` the static noise that such a slab has of the outer zone is stronger where the
venules that drain the bed rise from it (``Slab.feet`` of a scene): with a strength k and a
reach s it is at every A-scan
'''),
])
edit("acquire.py", [
('''        of_noise = dict.fromkeys(computed, compose.noise_gain(log_reflectance))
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
''', '''        of_noise = compose.noise_gain(log_reflectance)
        haze = {
            name: compose.haze_at_feet(scene, name, moved.shifts)
            for name in computed
            if preset.foot_noise[0] > 0 and preset.slabs[name].removal
        }
        noise = {
            name: compose.static_noise(
                scene,
                fields,
                name,
                unit,
                of_noise,
                acquisition.background,
                haze.get(name, 1.0),
            )
            for name in computed
        }
'''),
])
F = O / "labels.py"; s = F.read_text()
a = s.index('''    gain = compose.noise_gain(record["reflectance_log10"])
    if scene.preset.foot_noise'''); b = s.index('''    return level if scan.blink is None else np.where(scan.blink, 0.0, level)
''', a)
s = s[:a] + '''    gain, haze = compose.noise_gain(record["reflectance_log10"]), 1.0
    if scene.preset.foot_noise[0] > 0 and scene.preset.slabs[slab].removal:
        haze = compose.haze_at_feet(scene, slab, (None,) if scan.still else scan.shifts)
    background = scan.acquisition.background
    level = compose.static_noise(scene, fields, slab, 1.0, gain, background, haze)
''' + s[b:]
F.write_text(s); print("done")
