"""star_table.py NAME ... : medians of the star, agreement and shape measures of /dev/shm/d/fit/all_NAME.npz beside the saved scans (68), with the spread of the saved ones."""
import sys, numpy as np
F = {n: np.load(f"/dev/shm/d/fit/all_{n}.npz", allow_pickle=True) for n in ["saved"] + sys.argv[1:]}; skip = {"good062", "good074", "good077", "good053", "good068"}; names = [str(n) for n in F["saved"]["names"]]; V = {n: z["v"].astype(float) for n, z in F.items()}; keep = np.array([not any(s in str(f) for s in skip) for f in F["saved"]["files"]]); V["saved"] = V["saved"][keep]
want = [f"stars point8_{r}" for r in (60, 120, 180, 250, 330)] + [f"stars point3_{r}" for r in (60, 120, 180, 250, 330)] + [f"stars side8_{r}" for r in (60, 120, 180)] + [f"stars agree_{r}" for r in (100, 150, 250, 400)] + ["stars strength_fall", "stars next_mean", "stars next_spread"] + [n for n in names if n.startswith("shape ")]
print(f"{'':26s}" + "".join(f"{n[:9]:>10s}" for n in F) + "    spread of the saved")
for w in want:
    i = names.index(w); print(f"{w:26s}" + "".join(f"{np.nanmedian(V[n][:, i]):10.3f}" for n in F) + f"{np.nanstd(V['saved'][:, i]):12.3f}")
