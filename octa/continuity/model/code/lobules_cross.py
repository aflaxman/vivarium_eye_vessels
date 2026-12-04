"""Which pieces of a lobules network are cross-links: the vessels that the prototype lays between two
strands of a bed (`bed.links` in its `field.py`), as against the pieces of the strands themselves. The
exchange tables do not carry this, and the prototype's link table does not either; so its `Net.add_links`
is wrapped (the prototype's files are not touched) to note which line of `field.py` added each link, and the
links of the line that adds `bed.links` are the cross-links. The flag is written per row of the segment table.

    python lobules_cross.py SEED ...     -> work/nets/lobules_<seed>_3_cross.npy
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parents[1]
sys.path.insert(0, str(OCTA / "round2" / "lobules" / "proto"))
import grow  # noqa: E402

grow.CACHE = HERE / "work" / "eyes"
import assemble  # noqa: E402
import beds  # noqa: E402
import field  # noqa: E402
import inspect  # noqa: E402

FIELD_LINES = Path(field.__file__).read_text().splitlines()
CROSS_LINES = [i + 1 for i, line in enumerate(FIELD_LINES) if "net.add_links(ids[la], ids[lb], 0.5 * lumen" in line]
assert len(CROSS_LINES) == 1 and "bed.links" in "".join(FIELD_LINES[CROSS_LINES[0] - 5 : CROSS_LINES[0]]), CROSS_LINES
_original = beds.Net.add_links


def _noting(self, a, *args, **kwargs):
    count = len(np.atleast_1d(np.asarray(a)))
    if count:
        frame = inspect.stack()[1]
        self.__dict__.setdefault("added_by", []).append(np.full(count, frame.lineno if frame.filename == field.__file__ else -1))
    return _original(self, a, *args, **kwargs)


beds.Net.add_links = _noting

for seed in map(int, sys.argv[1:]):
    made = assemble.make(seed, (0.0, 0.0), 3.0, flow=False)
    out, geometry, alive = made["out"], made["geometry"], made["pruned"]["alive"]
    links = out["net"].links
    added_by = np.concatenate(out["net"].added_by)
    assert len(added_by) == len(links["a"])
    free = added_by == CROSS_LINES[0]
    link, pa, pb = geometry["link"], geometry["a"], geometry["b"]
    x, y = geometry["x"], geometry["y"]
    (cx, cy), half = out["centre"], out["side"] / 2 + out["margin"]
    mx, my = 0.5 * (x[pa] + x[pb]), 0.5 * (y[pa] + y[pb])
    keep = alive[link] & (np.abs(mx - cx) <= half) & (np.abs(my - cy) <= half)
    flag = free[link[keep]]
    stored = pd.read_parquet(HERE / "work" / "nets" / f"lobules_{seed}_3_segments.parquet")
    assert len(flag) == len(stored) and np.array_equal(links["role"][link[keep]], stored["role"].to_numpy()), "rows do not match the stored table"
    cross = flag & (stored["role"].to_numpy() == 3)
    np.save(HERE / "work" / "nets" / f"lobules_{seed}_3_cross.npy", cross)
    print(seed, "capillary pieces", int((stored["role"] == 3).sum()), "of them cross-links", int(cross.sum()), flush=True)
