"""The rows of the deep table in docs/validation.md, 7.9: python deep79.py NAME:PATTERN:EYES ...   lowest, highest and middle of the four published pictures and of every family"""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/dev/shm/look2", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from haze_get import get, C
import size_now, rim_runs, turns_now, stars_now, faint_now


def rows(d):
    s, r, t, h = size_now.row(d), rim_runs.row(d), turns_now.row(d), stars_now.row(d); r = np.array(r).reshape(len(rim_runs.Z), 6); a = h["along"]
    return {"dark middle: width, mm": s[0], "height, mm": s[1], "area, mm2": s[2], "ridges 80-0 um inside the rim, mm a mm2": r[1, 0], "ridges 0-60 um outside": r[2, 0], "ridges 60-150": r[3, 0], "ridges 150-300": r[4, 0], "ridges 500-900": r[6, 0], "runs of 100 um and more 500-900, a mm2": r[6, 2], "brightness of ridges 0-60 um outside": r[2, 3], "brightness 150-300": r[4, 3], "brightness 500-900": r[6, 3], "along the rim 0-60": r[2, 5], "along the rim 500-900": r[6, 5], "turn over 60 um near the rim, deg": t[2], "turn over 60 um farther out, deg": t[12], "gathering points a mm2": h["a"], "strong ones a mm2": h["strong"], "lines towards the point 20-50": a[0], "50-80": a[1], "80-120": a[2], "120-160": a[3], "160-200": a[4]}


if __name__ == "__main__":
    kinds = {"published": [rows(get(C + f"/controls_deep/{q}.png")) for q in ("sacconi", "singer", "terheyden", "zheng")]}
    for a in sys.argv[1:]: q, p, e = a.split(":"); kinds[q] = [rows(get(p.replace("*", x))) for x in e.split(",")]
    names = list(kinds["published"][0]); print(f"{'':42s}" + "".join(f"{k + ' (' + str(len(v)) + ')':>27s}" for k, v in kinds.items()))
    for r in names: print(f"{r:42s}" + "".join(f"{np.nanmin([q[r] for q in v]):9.3f}{np.nanmax([q[r] for q in v]):9.3f}{np.nanmean([q[r] for q in v]):9.3f}" for v in kinds.values()))
