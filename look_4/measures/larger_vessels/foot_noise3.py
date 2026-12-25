from pathlib import Path
O = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src/vivarium_eye_vessels/octa")
F = O / "labels.py"; s = F.read_text()
def put(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:90]); s = s.replace(old, new)
put('''        "the slab itself (removal_loss of a preset), a vessel is expected with what is "
@@        "beside it alike and are not counted. It is not what''', '''        "the slab itself (removal_loss of a preset), a vessel is expected with what is "
        "left of it; a grey that it leaves there (removal_grey) lies under a vessel and "
        "beside it alike and is not counted. It is not what''')
put('''        if rule.removal and preset.foot_grey[0] > 0:
@@G            grey = at_feet if grey is None else grey + at_feet
''', '')
put('''    fields = [np.full(shape, _NOISE_SHARE) for _ in scene.zones]
    gain = compose.noise_gain(record["reflectance_log10"])
''', '''    fields = [np.full(shape, _NOISE_SHARE) for _ in scene.zones]
    gain = compose.noise_gain(record["reflectance_log10"])
    if scene.preset.foot_noise[0] > 0 and scene.preset.slabs[slab].removal:
        gain = gain * compose.haze_at_feet(scene, slab, (None,) if scan.still else scan.shifts)
''')
F.write_text(s)
