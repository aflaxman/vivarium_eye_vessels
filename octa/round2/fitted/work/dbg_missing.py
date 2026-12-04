import sys
import numpy as np
import same_place as SP
ks, ms, ls, ss, metas = SP.pieces(sys.argv[1]); kl, ml, ll, sl, metal = SP.pieces(sys.argv[2])
void = np.dtype((np.void, ks.dtype.itemsize * 6))
vs = np.ascontiguousarray(ks).view(void).ravel(); vl = np.ascontiguousarray(kl).view(void).ravel()
ins = (np.abs(ms[:, 0]) < 1.5) & (np.abs(ms[:, 1]) < 1.5)
inl = (np.abs(ml[:, 0]) < 1.5) & (np.abs(ml[:, 1]) < 1.5)
miss_s = ins & ~np.isin(vs, vl); miss_l = inl & ~np.isin(vl, vs)
for name, miss, m, s in (("in small, not in large", miss_s, ms, ss), ("in large, not in small", miss_l, ml, sl)):
    print(name, int(miss.sum()))
    df = s[miss].assign(x=m[miss, 0].round(3), y=m[miss, 1].round(3))
    print(df.groupby(["bed", "role", "link"]).agg(n=("x", "size"), x=("x", "mean"), y=("y", "mean")).round(3).to_string())
