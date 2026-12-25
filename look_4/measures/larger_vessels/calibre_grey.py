"""The grey that the removal leaves goes by the calibre law of the tails: acquire.py, compose.py, labels.py, presets.py"""
from pathlib import Path
O = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src/vivarium_eye_vessels/octa")
def edit(name, pairs):
    F = O / name; s = F.read_text()
    for old, new in pairs:
        assert s.count(old) == 1, (name, s.count(old), old[:90])
        s = s.replace(old, new)
    F.write_text(s)
edit("acquire.py", [
('''    vessels_above: dict[str, list[np.ndarray]] = {name: [] for name in acted_on}
''', '''    vessels_above: dict[str, list[np.ndarray]] = {name: [] for name in acted_on}
    # what is left of them as a grey, where the tail of a vessel goes by its calibre
    by_calibre = preset.removal_grey > 0 and preset.tail_by_calibre_um > 0
    copies: dict[str, list[np.ndarray]] = {name: [] for name in acted_on if by_calibre}
'''),
('''            for name in acted_on:
                vessels_above[name].append(_dimmed(above.flow[name] * of_flow, left))
''', '''            for name in acted_on:
                vessels_above[name].append(_dimmed(above.flow[name] * of_flow, left))
            for name in copies:
                share = weights[name][volume] / preset.tail_weight
                copies[name].append(share * vessels_above[name][-1])
'''),
('''        if preset.removal_grey > 0:
            grey_left[name] = compose.grey_of_removal(shown_above, preset.removal_grey, unit)
''', '''        if preset.removal_grey > 0:
            if name in copies:
                shown_above = merged(copies[name], preset.smooth_px)
            grey_left[name] = compose.grey_of_removal(shown_above, preset.removal_grey, unit)
'''),
])
edit("labels.py", [
('''            if preset.removal_grey > 0 and np.any(weight > 0):
                grey = compose.grey_of_removal(above, preset.removal_grey, 1.0)
            if isinstance(weight, np.ndarray):
                weight = _per_fine_pixel(weight)
''', '''            grey_is_left = preset.removal_grey > 0 and np.any(weight > 0)
            if isinstance(weight, np.ndarray):
                weight = _per_fine_pixel(weight)
            if grey_is_left:
                copied = above * (weight / preset.tail_weight)
                grey = compose.grey_of_removal(copied, preset.removal_grey, 1.0)
'''),
])
print("done")
