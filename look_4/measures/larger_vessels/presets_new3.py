from pathlib import Path
F = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src/vivarium_eye_vessels/octa/presets.py"); s = F.read_text()
def put(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:90]); s = s.replace(old, new)
put('''    "removal_residue": 0.0,
    "removal_loss": 0.62,
    "removal_grey": 0.088,
    "removal_background": (0.831, 14.0),
''', '''    "tail_by_calibre_um": 51.0,
    "removal_residue": 0.0,
    "removal_loss": 0.52,
    "removal_grey": 0.063,
    "removal_background": (0.831, 13.5),
''')
put('''    "noise.1.scale": 0.0105,
    "noise.1.offset": 0.00344,
    "noise.1.corr_fast_px": 0.798,
    "noise.1.corr_slow_px": 0.603,
    "noise.1.scale_per_um": 0.02,
''', '''    "noise.1.scale": 0.018,
    "noise.1.offset": -0.002,
    "noise.1.corr_fast_px": 0.7,
    "noise.1.corr_slow_px": 0.58,
    "noise.1.scale_per_um": 0.0125,
''')
F.write_text(s)
