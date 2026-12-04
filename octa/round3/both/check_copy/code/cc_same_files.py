"""check_copy, point 2: are two saved networks the same? My own comparison: bytes (md5) of the three data files, and where the bytes
differ, every column of both tables and every array of the layer file, value by value (NaN equal to NaN, dtype compared too).

    cc_same_files.py PREFIX_MINE PREFIX_THEIRS"""
import hashlib, json, sys
import numpy as np
import pandas as pd

mine, theirs = sys.argv[1], sys.argv[2]
out = dict(mine=mine, theirs=theirs, files={})


def md5(path):
    with open(path, "rb") as handle:
        return hashlib.md5(handle.read()).hexdigest()


def same_values(u, v):
    u, v = np.asarray(u), np.asarray(v)
    if u.shape != v.shape:
        return False
    if u.dtype.kind == "f" or v.dtype.kind == "f":
        return bool(np.array_equal(u, v, equal_nan=True))
    return bool(np.array_equal(u, v))


for tail in ("_nodes.parquet", "_segments.parquet"):
    rec = dict(same_bytes=md5(mine + tail) == md5(theirs + tail))
    a, b = pd.read_parquet(mine + tail), pd.read_parquet(theirs + tail)
    rec.update(rows=[len(a), len(b)], only_mine=sorted(set(a.columns) - set(b.columns)), only_theirs=sorted(set(b.columns) - set(a.columns)),
               order_of_shared_columns_equal=[c for c in a.columns if c in b.columns] == [c for c in b.columns if c in a.columns],
               index_equal=bool(a.index.equals(b.index)))
    shared = [c for c in a.columns if c in b.columns]
    rec["columns_equal"] = {c: (len(a) == len(b) and same_values(a[c].to_numpy(), b[c].to_numpy()) and a[c].dtype == b[c].dtype) for c in shared}
    rec["all_shared_columns_equal"] = all(rec["columns_equal"].values())
    for c in rec["only_mine"]:
        col = a[c].to_numpy()
        rec.setdefault("values_of_only_mine", {})[c] = {str(k): int(v) for k, v in zip(*np.unique(col, return_counts=True))} if col.dtype.kind in "iub" else "float"
    out["files"][tail] = rec
tail = "_layers.npz"
rec = dict(same_bytes=md5(mine + tail) == md5(theirs + tail))
with np.load(mine + tail, allow_pickle=False) as a, np.load(theirs + tail, allow_pickle=False) as b:
    rec.update(only_mine=sorted(set(a.files) - set(b.files)), only_theirs=sorted(set(b.files) - set(a.files)),
               arrays_equal={k: bool(a[k].dtype == b[k].dtype and same_values(a[k], b[k])) for k in a.files if k in b.files})
rec["all_shared_arrays_equal"] = all(rec["arrays_equal"].values())
out["files"][tail] = rec
print(json.dumps(out, indent=1))
