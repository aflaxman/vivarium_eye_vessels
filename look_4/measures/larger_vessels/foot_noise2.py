from pathlib import Path
O = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src/vivarium_eye_vessels/octa")
def edit(name, pairs):
    F = O / name; s = F.read_text()
    for old, new in pairs:
        assert s.count(old) == 1, (name, s.count(old), old[:100])
        s = s.replace(old, new)
    F.write_text(s)
edit("compose.py", [('''from scipy import ndimage
from scipy.special import ndtr, ndtri
''', '''from scipy import ndimage
from scipy.spatial import cKDTree
from scipy.special import ndtr, ndtri
''')])
edit("acquire.py", [('''such a slab under a preset with ``removal_grey``, and is empty in any other. The grey
    about the feet of rising venules is laid on after the backgrounds of the display: it is
    in ``images`` and in no other map of a shot.
''', '''such a slab under a preset with ``removal_grey``, and is empty in any other.
''')])
edit("labels.py", [
('''The fifth form is ``foot_grey``, the soft grey of such a slab about the feet of the venules
that rise from it (:func:`~vivarium_eye_vessels.octa.compose.grey_at_feet`). To a label it is
a grey like that of the removal, and the two are added.

''', '''The fifth form is ``foot_noise``, by which the static noise of such a slab is stronger about
the feet of the venules that rise from it
(:func:`~vivarium_eye_vessels.octa.compose.haze_at_feet`). The level of the noise, which hides
a vessel (below), is stronger there by the same.

'''),
('''        "left of it; a grey that it leaves there (removal_grey), and one about the feet "
        "of the venules that rise from the slab (foot_grey), lie under a vessel and "
''', '''@@'''),
('''    in the place of its random fields''', '''    in the place of its random fields''') if False else ('''def _expected_at_feet(scan: _Scan, slab: str) -> np.ndarray:
''', '''@@F'''),
])
s = (O / "labels.py").read_text()
i = s.index("@@F"); j = s.index("def _nearest_line(", i); s = s[:i] + s[j:]
s = s.replace('''            at_feet = _expected_at_feet(scan, name)
''', '''@@G''')
(O / "labels.py").write_text(s)
print(s[s.index("@@") - 900 : s.index("@@") + 700])
print("-----"); k = s.index("@@G"); print(s[k - 300 : k + 300])
