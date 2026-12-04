"""The same eye through Vivarium and through the engine alone: the node tables that the package's report kept
(work/reports/NAME/networks/seedS.parquet: grown through Vivarium with the model specification specs/NAME.yaml)
against the node tables of code/grow.py (the engine alone), seeds 101 to 108, column by column.
-> work/vivarium_same.md
"""
import gzip
import pickle

import numpy as np
import pandas as pd

from common import WORK

lines = ["# The same eye through Vivarium (the report's node tables) and through the engine alone", ""]
for name in ("U", "S", "Bm", "B0", "Bs"):
    equal, total, worst = 0, 0, []
    for seed in range(101, 109):
        path = WORK / "reports" / name / "networks" / f"seed{seed}.parquet"
        if not path.exists():
            continue
        a = pd.read_parquet(path)
        with gzip.open(WORK / "nodes" / f"{seed}__{name}.pkl.gz", "rb") as handle:
            b = pickle.load(handle)
        total += 1
        same = len(a) == len(b) and all(np.array_equal(a[c].to_numpy(), b[c].to_numpy(), equal_nan=True) for c in b.columns if c in a.columns)
        equal += same
        if not same:
            worst.append(seed)
    columns = [c for c in b.columns if c in a.columns]
    lines.append(f"- {name}: {equal} of {total} node tables equal in every row of the columns {', '.join(columns)}" + (f"; DIFFER: {worst}" if worst else ""))
(WORK / "vivarium_same.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
