from pathlib import Path
O = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src/vivarium_eye_vessels/octa")
def edit(name, pairs):
    F = O / name; s = F.read_text()
    for old, new in pairs:
        assert s.count(old) == 1, (name, s.count(old), old[:100])
        s = s.replace(old, new)
    F.write_text(s)
edit("presets.py", [
('''- ``foot_grey``, a level in V and a length in um: where the venules that drain a bed rise
  from a slab from which the device removes projections, that slab has a soft grey;
''', '''- ``foot_noise``, a strength and a length in um: where the venules that drain a bed rise
  from a slab from which the device removes projections, the static noise of that slab is
  so many times stronger;
'''),
('''- ``removal_grey``, a level in V: at the same places the removal leaves a grey, a faint
  copy of what lies above, under the vessels of the slab and between them alike;
''', '''- ``removal_grey``, a level in V: at the same places the removal leaves a grey, a faint
  copy of what lies above, under the vessels of the slab and between them alike, by the
  calibre of the vessel above where the weight of a tail goes by it;
'''),
('''        "is the level in V of a grey that the removal of projections leaves in a slab where "
        "the scan shows a wide vessel above it, a faint copy of what lies above, under the "
        "vessels of the slab and between them alike",
''', '''        "is the level in V of a grey that the removal of projections leaves in a slab where "
        "the scan shows a wide vessel above it, a faint copy of what lies above, under the "
        "vessels of the slab and between them alike, and fainter for a thinner vessel where "
        "the weight of a tail goes by the calibre",
'''),
('''``removal_grey`` is the level, in V, of the grey that the removal
    leaves in such a slab under the plateau of a wide vessel, and elsewhere in proportion
    to what the scan shows of the vessels above (0, the default: none).''', '''``removal_grey`` is the level, in V, of the grey that the removal
    leaves in such a slab under the plateau of a wide vessel, and elsewhere in proportion
    to what the scan shows of the vessels above, each times the weight of its tail over
    that of a vessel of 35 um where ``tail_by_calibre_um`` is above 0 (0, the default:
    none).'''),
])
edit("__init__.py", [
('''a soft grey of such a slab about the
  feet of the venules that rise from it (``foot_grey``), a local background of the
  picture''', '''a static noise of such a slab that
  is stronger about the feet of the venules that rise from it (``foot_noise``), a local
  background of the picture'''),
('''  displays and exports the pictures (``processed``, which lays the grey of a
  ``foot_grey`` on, ``white_of_shot``, ``grey_levels``, ``exported``). It returns a
''', '''  displays and exports the pictures (``processed``, ``white_of_shot``, ``grey_levels``,
  ``exported``). It returns a
'''),
('''  ``removal_grey``, by the same. ``grey_at_feet`` is the soft grey of a preset with
  ``foot_grey`` about the places at which venules rise from the slab (``Slab.feet``).
''', '''  ``removal_grey``, by the same. ``haze_at_feet`` is by how much the static noise is
  stronger, under a preset with ``foot_noise``, about the places at which venules rise from
  the slab (``Slab.feet``).
'''),
])
edit("dataset.py", [
('''    level, sigma_um = forms["foot_grey"]
    if level > 0:
        on.append(f"`foot_grey` = {_shown(level)} V over {_shown(sigma_um)} um")
''', '''    times, sigma_um = forms["foot_noise"]
    if times > 0:
        on.append(f"`foot_noise` = {_shown(times)} over {_shown(sigma_um)} um")
'''),
('''        for form in ("removal_loss", "removal_grey", "foot_grey")
''', '''        for form in ("removal_loss", "removal_grey", "foot_noise")
'''),
('''                "The soft grey of a slab without its projections about the feet of its "
                f"venules (`foot_grey` of {_joined(with_feet)}) lies where the venules that "
                "drain a bed rise from it, under its vessels and between them alike. It "
                "stands for the haze that published pictures show where deep capillaries "
                "gather, and says nothing of its cause. It is no vessel, and no label marks "
                "it. The picture before the removal (`raw/<slab>/`) has none."
''', '''                "The static noise of a slab without its projections is stronger about the "
                f"feet of its venules (`foot_noise` of {_joined(with_feet)}), where the "
                "venules that drain a bed rise from it, and so it is in the picture before "
                "the removal (`raw/<slab>/`). It stands for the haze that published pictures "
                "show where deep capillaries gather, and says nothing of its cause. It is no "
                "vessel, and no label marks it; a vessel that stands above the noise "
                "elsewhere can lie below it there, and is then not in `visible_<slab>`."
'''),
('''                f"of {_joined(with_a_grey)}) lies where the scan shows a wide vessel above "
                "it, under the vessels of the slab and between them alike, so that the gaps "
                "between them are not dark there. It is no vessel,''', '''                f"of {_joined(with_a_grey)}) lies where the scan shows a wide vessel above "
                "it, and fainter under a thinner one, under the vessels of the slab and "
                "between them alike, so that the gaps between them are not dark there. It is "
                "no vessel,'''),
])
F = O / "presets.py"; s = F.read_text(); a = s.index('''    "foot_grey": (
'''); b = s.index('''    ),
}
_CHOSEN_BY_THE_PAIRS''', a); print(s[a:b]); s = s[:a] + '''    "foot_noise": (
        "How many times its own strength the static noise of the deep slab gains at the foot "
        "of a venule that rises from it, and the sigma, um, within which it does: a haze that "
        "stands for the capillaries that gather there and are finer than an A-scan. What asks "
        "for it is the grey between the vessels at the ten places of a deep picture at which "
        "lines gather most, over that of the field: 1.57, 1.36 and 1.11 within 40 um, at 40 to "
        "80 and at 80 to 120 um in the mean of the four pairs, 1.44, 1.32 and 1.16 in that of "
        "five eyes of the model, and 1.35, 1.23 and 1.10 without it. A smooth grey in its "
        "place gave the numbers as well, and readers of three blind tests named a smooth glow "
        "about gathering places as a mark of the simulated pictures. "
''' + s[b:]; F.write_text(s)
print("done")
