"""takes the form removal_grain out of the state of 17:27"""
from pathlib import Path
O = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src/vivarium_eye_vessels/octa")
def edit(name, pairs):
    F = O / name; s = F.read_text()
    for old, new in pairs:
        assert s.count(old) == 1, (name, s.count(old), old[:100])
        s = s.replace(old, new)
    F.write_text(s)
edit("randomise.py", [('''    "gaps": 7010,
    "grain": 7011,
}''', '''    "gaps": 7010,
}''')])
edit("presets.py", [
('''    "removal_grain": (0.0, _MOST_SIGMA_PX),
''', ''),
('''    removal_grain: tuple[float, float, float] = (0.0, 0.0, 0.0)
''', ''),
('''        if self.removal_grain[0] > 1:
            raise ValueError(
                "Field 'removal_grain' of a Preset takes a coefficient of variation from 0 to "
                f"1 before its two lengths in pixels; got {self.removal_grain!r}."
            )
''', ''),
('''    "removal_grain": Form(
        "removal_grain",
        "is how much rougher the flow of a slab is from which the device removes "
        "projections: a coefficient of variation, and the length in pixels over which that "
        "grain is alike along the rows and across them",
        (0.0, 0.0, 0.0),
    ),
''', ''),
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
F = O / "compose.py"; s = F.read_text(); a = s.index("def grain_of_removal("); b = s.index("def grey_at_feet("); s = s[:a] + s[b:]
old = '''    1 less the share that is lost (:func:`lost_to_removal`), times the grain that the removal
    gives it (:func:`grain_of_removal`), None for a preset with neither. There are three
    cases:
'''; assert s.count(old) == 1; s = s.replace(old, '''    1 less the share that is lost (:func:`lost_to_removal`), None for a preset without such a
    loss. There are three cases:
'''); F.write_text(s)
edit("acquire.py", [
('''    # what the removal leaves of the flow of a slab: less by what is lost, and rougher
    left_of_flow = {name: 1.0 - share for name, share in lost.items()}
    if preset.removal_grain[0] > 0:
        for name in with_tail:
            if preset.slabs[name].removal:
                grain = compose.grain_of_removal(scene, name, seed, acquisition.speckle)
                left_of_flow[name] = left_of_flow.get(name, 1.0) * grain

''', ''),
('''            left_of_flow.get(name),
''', '''            1.0 - lost[name] if name in lost else None,
'''),
])
edit("dataset.py", [
('''                f"of {_joined(with_a_grey)}) lies where the scan shows a wide vessel above "
                "it, under the vessels of the slab and between them alike, so that the gaps "
                "between them are not dark there. It is no vessel, and no label marks it: a "
                "vessel is in `visible_<slab>` by how far it is expected to stand above what "
                "lies beside it, on a grey as elsewhere. Where the grey of one scan lies is "
                "in no file of this data set, and the picture before the removal "
                "(`raw/<slab>/`) has none."
''', '''                f"of {_joined(with_a_grey)}) lies where the scan shows a wide vessel above "
                "it, and fainter under a thinner one, under the vessels of the slab and "
                "between them alike, so that the gaps between them are not dark there. It is "
                "no vessel, and no label marks it: a vessel is in `visible_<slab>` by how far "
                "it is expected to stand above what lies beside it, on a grey as elsewhere. "
                "Where the grey of one scan lies is in no file of this data set, and the "
                "picture before the removal (`raw/<slab>/`) has none."
'''),
])
print("done")
