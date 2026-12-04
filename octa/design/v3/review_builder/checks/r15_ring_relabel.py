"""Step 9h in the superficial bed: how many pieces does it give the role of the ring that had the role of a
capillary of the bed (grown pieces, or pieces that step 9b or 9d made of them)? If none in the reference eyes, a port
that does not run 9h in the superficial bed leaves every label of the reference networks as it is.

The prototype is run from its own folder; one file of it, `bedgrow.py`, is a copy in `checks/tmp_proto` with one line
added that records, where the role of the ring is given: the innermost pieces, those of them that are fixed vessels,
and those that had the role of a capillary of the bed (with their lengths and middles). Nothing is written; the eye
is read through a link in the review's own cache. Arguments: the cache folder, the seed, optionally the side.

The copy is not kept. It is the prototype's `bedgrow.py` with these two lines before its line 321 (the line that gives
the role) and `REPORT: list = []` as its last line, in a folder that stands first on PYTHONPATH:

        _m = ring_piece & (role == roles["MESH"])
        REPORT.append((name, int(ring_piece.sum()), int((ring_piece & is_link).sum()), int(_m.sum()),
                       [round(float(v) * 1e3, 2) for v in np.hypot(x[ea[_m]] - x[eb[_m]], y[ea[_m]] - y[eb[_m]])][:40],
                       [(round(float(u), 4), round(float(w), 4))
                        for u, w in zip(0.5 * (x[ea[_m]] + x[eb[_m]]), 0.5 * (y[ea[_m]] + y[eb[_m]]))][:40]))

Result on 3 December (3 mm at the fovea): eyes 6001 / 6002 / 6003: 211 / 261 / 234 innermost pieces in the superficial
bed, all of them fixed vessels of the chain, none relabelled. Eye 6006: 196 innermost pieces, 169 fixed, 27 grown
capillaries given the role of the ring (28 in the delivered file: one of them, 15.4 um long, is cut by its course)."""
import sys
from pathlib import Path

import grow

grow.CACHE = Path(sys.argv[1])
import bedgrow  # noqa: E402  (the copy)
import field  # noqa: E402

assert "tmp_proto" in bedgrow.__file__, bedgrow.__file__
seed = int(sys.argv[2])
side = float(sys.argv[3]) if len(sys.argv) > 3 else 3.0
out = field.build(seed, (0.0, 0.0), side, 0.4, None, None, None)
for name, innermost, fixed, relabelled, lengths, middles in bedgrow.REPORT:
    print(f"eye {seed}, field {side} mm, bed {name}: innermost pieces {innermost}, fixed vessels among them {fixed}, "
          f"pieces with the role of a capillary of the bed among them {relabelled}; their lengths um {lengths}; their middles mm {middles}")
