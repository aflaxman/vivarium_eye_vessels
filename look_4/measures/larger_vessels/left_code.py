"""composed() takes what the removal leaves of a flow, as a factor: the loss and the grain in one"""
from pathlib import Path
O = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src/vivarium_eye_vessels/octa")
def edit(name, pairs):
    F = O / name; s = F.read_text()
    for old, new in pairs:
        assert s.count(old) == 1, (name, s.count(old), old[:100])
        s = s.replace(old, new)
    F.write_text(s)
edit("compose.py", [
('''    residue: float,
    unit: float,
    lost: np.ndarray | None = None,
) -> Composition:
''', '''    residue: float,
    unit: float,
    left: np.ndarray | None = None,
) -> Composition:
'''),
('''    ``lost`` is the share of its own flow that the slab loses to the removal at every
    A-scan (:func:`lost_to_removal`), None for a preset without such a loss. There are
    three cases:
''', '''    ``left`` is what the removal leaves of the flow of the slab at every A-scan, as a factor:
    1 less the share that is lost (:func:`lost_to_removal`), times the grain that the removal
    gives it (:func:`grain_of_removal`), None for a preset with neither. There are three
    cases:
'''),
('''    - where it removes projections, the flow first loses its share, and is 1 - lost of
      itself. What is left of it is kept where it is above residue x tail and is nothing
      elsewhere, and the slab is the largest of gain x kept, residue x tail and noise.
      Before the removal it was the slab of the case above, which has lost nothing.

    ``lost`` is read in the third case alone: nothing is lost where nothing is removed.
''', '''    - where it removes projections, the flow is first left x itself. What that is, is kept
      where it is above residue x tail and is nothing elsewhere, and the slab is the largest
      of gain x kept, residue x tail and noise. Before the removal it was the slab of the
      case above, which has its whole flow.

    ``left`` is read in the third case alone: nothing is lost where nothing is removed.
'''),
('''    share of itself and is kept is in no mask: ``lost`` says where that is, and how much.
''', '''    share of itself and is kept is in no mask: the map of what is lost says where that is,
    and how much.
'''),
('''    left = residue * tail
    own_flow = flow if lost is None else (1.0 - lost) * flow
    stands_out = own_flow > left
    of_kept = np.where(stands_out, rule.gain * own_flow, 0.0)
    shown = np.maximum(np.maximum(of_kept, left), noise)
    replica_left = (left > np.maximum(of_kept, noise)) & (tail > 0)
''', '''    of_tail = residue * tail
    own_flow = flow if left is None else left * flow
    stands_out = own_flow > of_tail
    of_kept = np.where(stands_out, rule.gain * own_flow, 0.0)
    shown = np.maximum(np.maximum(of_kept, of_tail), noise)
    replica_left = (of_tail > np.maximum(of_kept, noise)) & (tail > 0)
'''),
('''    """What the grain that the removal of projections leaves makes of the flow of a slab at
    every A-scan: a factor, 1 in the mean and not below 0.
''', '''    """What the grain that the removal of projections gives a slab makes of its flow at every
    A-scan: a factor, 1 in the mean and not below 0.
'''),
('''    picture and of the third across them, and of unit variance again. Whoever composes a
    picture multiplies the merged flow of the slab by it. ``ValueError`` is raised for a slab
    that the preset does not have.
''', '''    picture and of the third across them, and of unit variance again. ``ValueError`` is raised
    for a slab that the preset does not have.
'''),
])
edit("acquire.py", [
('''        flow = merged(flows[name], preset.smooth_px)
        if preset.removal_grain[0] > 0 and preset.slabs[name].removal:
            flow *= compose.grain_of_removal(scene, name, seed, acquisition.speckle)
''', '''        flow = merged(flows[name], preset.smooth_px)
'''),
('''            preset.removal_residue,
            unit,
            lost.get(name),
        )
''', '''            preset.removal_residue,
            unit,
            left_of_flow.get(name),
        )
'''),
('''    laid_on = {
''', '''    # what the removal leaves of the flow of a slab: less by what is lost, and rougher
    left_of_flow = {name: 1.0 - share for name, share in lost.items()}
    if preset.removal_grain[0] > 0:
        for name in with_tail:
            if preset.slabs[name].removal:
                grain = compose.grain_of_removal(scene, name, seed, acquisition.speckle)
                left_of_flow[name] = left_of_flow.get(name, 1.0) * grain

    laid_on = {
'''),
])
print("done")
