import re, sys
from pathlib import Path
WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
def change(path, pairs):
    p = WT / path
    t = p.read_text()
    for old, new in pairs:
        n = t.count(old)
        assert n == 1, (path, n, old[:70])
        t = t.replace(old, new)
    p.write_text(t)
change("src/vivarium_eye_vessels/octa/compose.py", [
    ("made = composed(flow, tail, noise, rule, residue, unit, 1.0 - lost)", "made = composed(flow, tail, noise, rule, residue, unit, lost)"),
    ("    left: np.ndarray | None = None,\n) -> Composition:", "    lost: np.ndarray | None = None,\n) -> Composition:"),
    ("""    ``left`` is what the removal leaves of the flow of the slab at every A-scan, as a factor:
    1 less the share that is lost (:func:`lost_to_removal`), None for a preset without such a
    loss. There are three cases:
""", """    ``lost`` is the share of its own flow that the slab loses to the removal at every A-scan
    (:func:`lost_to_removal`), None for a preset without such a loss. There are three cases:
"""),
    ("""    - where it removes projections, the flow is first left x itself. What that is, is kept
      where it is above residue x tail and is nothing elsewhere, and the slab is the largest
      of gain x kept, residue x tail and noise. Before the removal it was the slab of the
      case above, which has its whole flow.

    ``left`` is read in the third case alone: nothing is lost where nothing is removed.
""", """    - where it removes projections, the flow first loses its share, and is 1 - lost of
      itself. What is left of it is kept where it is above residue x tail and is nothing
      elsewhere, and the slab is the largest of gain x kept, residue x tail and noise.
      Before the removal it was the slab of the case above, which has lost nothing.

    ``lost`` is read in the third case alone: nothing is lost where nothing is removed.
"""),
    ("""    removal gain x flow was above the noise and the flow above 0.2 V. Flow that lost a
    share of itself and is kept is in no mask: the map of what is lost says where that is,
    and how much.
""", """    removal gain x flow was above the noise and the flow above 0.2 V. Flow that lost a
    share of itself and is kept is in no mask: ``lost`` says where that is, and how much.
"""),
    ("""    of_tail = residue * tail
    own_flow = flow if left is None else left * flow
    stands_out = own_flow > of_tail
    of_kept = np.where(stands_out, rule.gain * own_flow, 0.0)
    shown = np.maximum(np.maximum(of_kept, of_tail), noise)
    replica_left = (of_tail > np.maximum(of_kept, noise)) & (tail > 0)
""", """    left = residue * tail
    own_flow = flow if lost is None else (1.0 - lost) * flow
    stands_out = own_flow > left
    of_kept = np.where(stands_out, rule.gain * own_flow, 0.0)
    shown = np.maximum(np.maximum(of_kept, left), noise)
    replica_left = (left > np.maximum(of_kept, noise)) & (tail > 0)
"""),
])
change("src/vivarium_eye_vessels/octa/acquire.py", [
    ("            1.0 - lost[name] if name in lost else None,\n", "            lost.get(name),\n"),
])
