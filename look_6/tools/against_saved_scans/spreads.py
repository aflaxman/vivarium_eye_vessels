"""spreads.py REAL.json MEASURED.json NAME [NAME ...] : how far scans lie apart: of every measure of shape.py the robust standard deviation between the real scans, that between the drawn scans of each family over it, and the distance of the medians in units of the real one. A family measured with several scans of an eye: the spread is over all its scans; `within` is the part between scans of one eye (keys EYE_SCAN), over the real one."""
import json, sys
import numpy as np
real = json.load(open(sys.argv[1]))["real"]; got = json.load(open(sys.argv[2])); fam = sys.argv[3:]
names = list(next(iter(real.values()))); rsd = lambda v: (np.percentile(v, 84.13) - np.percentile(v, 15.87)) / 2
print(f"{'':26s}{'real median':>12s}{'real sd':>9s}   " + "".join(f"{k + ' ' + str(len(got[k])):>30s}" for k in fam)); every = {k: [] for k in fam}; inside = {k: [] for k in fam}
for n in names:
    r = np.array([v[n] for v in real.values()]); r = r[np.isfinite(r)]; m, s = np.median(r), max(rsd(r), 1e-9); row = []
    for k in fam:
        v = np.array([q[n] for q in got[k].values()]); ok = np.isfinite(v); eyes = np.array([e.split("_")[0] for e in got[k]])[ok]; v = v[ok]
        if len(v) < 3: row.append(f"{'':30s}"); continue
        w = [np.std(v[eyes == e], ddof=1) ** 2 for e in np.unique(eyes) if np.sum(eyes == e) > 1]; w = np.sqrt(np.mean(w)) / s if w else np.nan
        every[k].append(rsd(v) / s); inside[k].append(w); row.append(f"{(np.median(v) - m) / s:+9.1f}{rsd(v) / s:10.2f}{w:10.2f} ")
    print(f"{n:26s}{m:12.3f}{s:9.3f}   " + "".join(row))
print("columns of a family: distance of the medians, spread over the real one, spread between scans of one eye over the real one")
for k in fam: print(k, "middle of the spreads", round(float(np.median(every[k])), 2), "tenths", np.round(np.percentile(every[k], [10, 90]), 2), "within an eye", round(float(np.nanmedian(inside[k])), 2))
