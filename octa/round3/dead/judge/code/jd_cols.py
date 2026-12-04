"""Are two networks the same tables? Every column that both have, row for row (bit for bit: NaN equals NaN), and the md5
of the files.   python jd_cols.py PREFIX_A PREFIX_B OUT.json"""
import hashlib, json, sys
from pathlib import Path
import numpy as np
import pandas as pd


def md5(path):
    p = Path(path)
    return hashlib.md5(p.read_bytes()).hexdigest() if p.exists() else None


a, b, out = sys.argv[1:4]
r = {"a": a, "b": b, "md5_equal": {}}
for name in ("_nodes.parquet", "_segments.parquet", "_layers.npz"):
    r["md5_equal"][name] = md5(a + name) == md5(b + name) and md5(a + name) is not None
for table in ("nodes", "segments"):
    ta, tb = pd.read_parquet(f"{a}_{table}.parquet"), pd.read_parquet(f"{b}_{table}.parquet")
    block = {"rows": [int(len(ta)), int(len(tb))], "columns_only_in_a": sorted(set(ta.columns) - set(tb.columns)), "columns_only_in_b": sorted(set(tb.columns) - set(ta.columns)), "columns": {}}
    if len(ta) == len(tb):
        for c in [c for c in ta.columns if c in tb.columns]:
            va, vb = ta[c].to_numpy(), tb[c].to_numpy()
            same = (va == vb) | (pd.isna(va) & pd.isna(vb)) if va.dtype.kind == "f" else (va == vb)
            block["columns"][c] = {"equal": bool(np.all(same)), "rows_that_differ": int((~same).sum()), "dtype": [str(va.dtype), str(vb.dtype)]}
        block["index_equal"] = bool(np.array_equal(ta.index.to_numpy(), tb.index.to_numpy()))
    block["every_shared_column_equal"] = bool(len(ta) == len(tb) and all(v["equal"] for v in block["columns"].values()))
    r[table] = block
la, lb = np.load(a + "_layers.npz"), np.load(b + "_layers.npz")
r["layers_equal"] = bool(sorted(la.files) == sorted(lb.files) and all(np.array_equal(la[k], lb[k]) for k in la.files))
Path(out).parent.mkdir(parents=True, exist_ok=True)
Path(out).write_text(json.dumps(r, indent=1) + "\n")
print(Path(out).stem, "| md5 equal", r["md5_equal"], "| nodes equal", r["nodes"]["every_shared_column_equal"], r["nodes"]["rows"], "| segments equal", r["segments"]["every_shared_column_equal"], r["segments"]["rows"],
      "only in a", r["segments"]["columns_only_in_a"], "only in b", r["segments"]["columns_only_in_b"], "| layers", r["layers_equal"])
