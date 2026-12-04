"""Profiles along depth through wide vessels, aligned on my top of the lumen: structure (signal over noise), the
un-normalised moving power (mean squared amplitude difference of a pair, in noise powers) and its ratio to the
structure, by the colleague's calibre bin. For the height of a lumen in depth and the 'no limit in blood' claim.
    python -I vq2h.py OUTDIR OUT.json
"""
import json, sys
import numpy as np
import vlib as v
out, out_json = sys.argv[1], sys.argv[2]
idx = np.load(out + "/ascans_index.npz"); sel = np.load(out + "/sel.npz"); A = np.load(out + "/ascans_wc.npy", mmap_mode="r")
ys, xs, kind = idx["y"], idx["x"], idx["kind"]
c1 = np.ascontiguousarray(A[:, 1]); amp = np.abs(c1); nz = idx["noise"][ys, 1][:, None]
snr = (amp ** 2).mean(axis=1) / nz - 1.0
P3 = ((0, 1), (1, 2), (2, 3))
pd = np.mean([(amp[:, a] - amp[:, b]) ** 2 for a, b in P3], axis=0) / nz
foot = sel["foot"][ys, xs]; top = sel["top_n"][ys, xs].astype(int); ln = sel["len_n"][ys, xs].astype(int)
ccal, cridge = sel["col_calibre"][ys, xs], sel["col_ridge"][ys, xs]
wn = np.nonzero((kind == 1) & foot & (top >= 14) & (ln >= 10) & (top + 140 < v.NZ))[0]
offs = np.arange(-8, 72, 4)
res = {"offsets_rows": offs.tolist(), "offsets_um": (offs * v.UM_Z).round(1).tolist()}
print("rows under the top:", offs.tolist()); print("um:", (offs * v.UM_Z).round(0).astype(int).tolist())
for lo, hi in ((15, 25), (25, 35), (35, 45), (45, 60)):
    ii = wn[cridge[wn] & (ccal[wn] >= lo) & (ccal[wn] < hi)]
    take = lambda x: np.array([x[ii, top[ii] + o: top[ii][0] * 0 + 1].mean() if False else np.mean([x[k, top[k] + o:top[k] + o + 4].mean() for k in ii]) for o in offs])
    s_, p_ = take(snr), take(pd)
    # static tissue with noise gives a moving power of about 1 noise power x (1 - pi/4) x 2 ... ; blood gives (1 - pi/4) x 2 x signal: ratio p / (snr + 1)
    ratio = p_ / (s_ + 1.0)
    res[f"{lo}-{hi}um"] = {"a_scans": int(len(ii)), "structure_snr": s_.round(1).tolist(), "moving_power": p_.round(1).tolist(), "moving_power_over_structure": ratio.round(3).tolist()}
    print(f"bin {lo}-{hi} um ({len(ii)} A-scans)\n   structure      {s_.round(0).astype(int).tolist()}\n   moving power   {p_.round(0).astype(int).tolist()}\n   power / struct {ratio.round(2).tolist()}")
print("for fully decorrelated speckle the ratio is 2 (1 - pi/4) = %.3f; for static tissue far above the noise it tends to 0" % (2 * (1 - np.pi / 4)))
json.dump(res, open(out_json, "w"), indent=1)
