"""presets.py: the two powers out, the new numbers of the deep slab in, their evidence written anew"""
import re
from pathlib import Path
F = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src/vivarium_eye_vessels/octa/presets.py")
s = F.read_text()

def put(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:80])
    s = s.replace(old, new)

put('    "removal_residue": 0.112,\n    "removal_loss": 0.5,\n    "removal_loss_power": 1.0,\n    "removal_grey": 0.1,\n    "removal_grey_power": 5.77,\n    "removal_background": (0.831, 14.0),\n',
    '    "removal_residue": 0.0,\n    "removal_loss": 0.62,\n    "removal_grey": 0.088,\n    "removal_background": (0.831, 14.0),\n    "foot_grey": (0.021, 90.0),\n')
put('    "noise.1.scale": 0.015,\n    "noise.1.offset": 0.00492,\n', '    "noise.1.scale": 0.0105,\n    "noise.1.offset": 0.00344,\n')
a = s.index("# What was read on the pairs before what the removal of projections takes from a deep slab\n")
b = s.index("# The cut of the superficial slab, the top of the deep one, and the bounds of the noise zones\n")
(Path("/dev/shm/look2/presets_removal_was.txt")).write_text(s[a:b])
new = Path("/dev/shm/look2/presets_removal_new.txt").read_text()
s = s[:a] + new + s[b:]
F.write_text(s)
print("done")
