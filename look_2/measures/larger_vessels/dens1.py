import pickle, sys, glob
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
import numpy as np
for p in sorted(sys.argv[1:]):
    nd, sg, meta, grid = pickle.load(open(p, "rb")); x, y = nd["x"].to_numpy(float), nd["y"].to_numpy(float); a, b = sg["a"].to_numpy(), sg["b"].to_numpy(); r = np.hypot((x[a] + x[b]) / 2, (y[a] + y[b]) / 2); long = np.hypot(x[a] - x[b], y[a] - y[b]); q = (r > 0.7) & (r < 1.4); area = np.pi * (1.4**2 - 0.7**2); role, bed = sg["role"].to_numpy(), sg["bed"].to_numpy()
    t = meta["traits"]; print(p.split("/")[-1][:-4], "bed 1 lines %.1f" % (long[q & (bed == 1) & (role == 7)].sum() / area), "with its small vessels %.1f" % (long[q & (bed == 1)].sum() / area), "| bed 2 %.1f" % (long[q & (bed == 2)].sum() / area), "| bed 3 %.1f" % (long[q & (bed == 3)].sum() / area), {k: (round(v, 3) if isinstance(v, float) else v) for k, v in t.items() if any(s in k for s in ("dens", "length", "svp", "bed", "cap"))})
