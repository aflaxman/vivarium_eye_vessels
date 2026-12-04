"""Are two saved networks the same tables? python same_bytes.py PREFIX_A PREFIX_B  (columns that only one has are named and left out)"""
import sys, numpy as np, pandas as pd
a, b = sys.argv[1:3]
ok = True
for part in ("nodes", "segments"):
    ta, tb = pd.read_parquet(f"{a}_{part}.parquet"), pd.read_parquet(f"{b}_{part}.parquet")
    only = sorted(set(ta.columns) ^ set(tb.columns))
    cols = [c for c in ta.columns if c in tb.columns]
    same_len = len(ta) == len(tb)
    same = same_len and all(np.array_equal(ta[c].to_numpy(), tb[c].to_numpy(), equal_nan=True) for c in cols)
    ok &= same
    print(part, "rows", len(ta), len(tb), "same in every shared column:", same, "| columns of one only:", only)
print("SAME" if ok else "DIFFERENT")
