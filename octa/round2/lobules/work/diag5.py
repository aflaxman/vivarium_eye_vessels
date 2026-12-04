"""Where do the strands of two fields of one eye differ? python diag5.py SEED"""
import sys
import numpy as np
import field as F
seed = int(sys.argv[1])
small = F.build(seed, (0.0, 0.0), 3.0)
large = F.build(seed, (0.0, 0.0), 6.0)
def rounded(xy): return np.round(xy * 1e7).astype(np.int64)
def as_set(a): return set(map(tuple, a.tolist()))
for name in ("svp", "icp", "dcp"):
    bs, bl = small["beds"][name], large["beds"][name]
    out = {}
    for tag, b in (("s", bs), ("l", bl)):
        kept = np.flatnonzero(b.keep)
        inside = (np.abs(b.xy[:, 0]) < 1.5) & (np.abs(b.xy[:, 1]) < 1.5)
        pts = as_set(rounded(b.xy[kept][inside[kept]]))
        la, lb = (b.links[:, 0], b.links[:, 1]) if len(b.links) else (np.zeros(0, int), np.zeros(0, int))
        ok = inside[la] & inside[lb]
        links = as_set(np.hstack([rounded(b.xy[la[ok]]), rounded(b.xy[lb[ok]])]))
        laid = np.flatnonzero(b.hi >= b.lo)
        ties = set()
        kinds = {}
        for side in (0, 1):
            end = b.first[laid] + (b.lo[laid] if side == 0 else b.hi[laid])
            k = b.end_kind[laid, side]
            at = b.end_at[laid, side]
            for e, kk, a in zip(end, k, at):
                if inside[e]:
                    key = tuple(rounded(b.xy[e]).tolist())
                    kinds[key] = (int(kk), tuple(rounded(b.xy[a]).tolist()) if kk == 2 else None)
        out[tag] = (pts, links, kinds)
    ps, ls, ks = out["s"]; pl, ll, kl = out["l"]
    print(name, "kept points", len(ps), len(pl), "only small", len(ps - pl), "only large", len(pl - ps))
    print("   cross-links", len(ls), len(ll), "only small", len(ls - ll), "only large", len(ll - ls))
    diff = [(k, ks[k], kl.get(k)) for k in ks if kl.get(k) != ks[k]]
    print("   ends", len(ks), len(kl), "different", len(diff))
    for row in list(ls - ll)[:4]: print("   link only small", np.array(row) / 1e7)
    for row in list(ll - ls)[:4]: print("   link only large", np.array(row) / 1e7)
    for row in diff[:4]: print("   end", np.array(row[0]) / 1e7, row[1], row[2])
    only = np.array(sorted(ps - pl)[:6]) / 1e7 if ps - pl else None
    print("   points only small", None if only is None else only.tolist())
print("---- candidates of cross-links")
for name in ("svp", "icp", "dcp"):
    res = {}
    for tag, b in (("s", small["beds"][name]), ("l", large["beds"][name])):
        inside = (np.abs(b.xy[:, 0]) < 1.5) & (np.abs(b.xy[:, 1]) < 1.5)
        for stage in ("candidates", "first"):
            la, lb = b.debug[stage][:, 0], b.debug[stage][:, 1]
            ok = inside[la] & inside[lb]
            res[tag, stage] = as_set(np.hstack([rounded(b.xy[la[ok]]), rounded(b.xy[lb[ok]])]))
        la, lb = b.debug["candidates"][:, 0], b.debug["candidates"][:, 1]
        ok = inside[la] & inside[lb]
        res[tag, "marks"] = dict(zip(map(tuple, np.hstack([rounded(b.xy[la[ok]]), rounded(b.xy[lb[ok]])]).tolist()), zip(b.debug["marks"][ok].tolist(), b.debug["gap"][ok].tolist())))
    for stage in ("candidates", "first"):
        print(name, stage, len(res["s", stage]), len(res["l", stage]), "only small", len(res["s", stage] - res["l", stage]), "only large", len(res["l", stage] - res["s", stage]))
    common = set(res["s", "marks"]) & set(res["l", "marks"])
    worst = max((abs(res["s", "marks"][k][0] - res["l", "marks"][k][0]), abs(res["s", "marks"][k][1] - res["l", "marks"][k][1])) for k in common)
    print("   largest difference of mark, gap among common candidates", worst)
print("---- one case")
target = np.array([0.9677022, 0.4612525])
for tag, b in (("small", small["beds"]["dcp"]), ("large", large["beds"]["dcp"])):
    first = b.debug["first"]
    d = np.hypot(*(b.xy[first[:, 0]] - target).T)
    k = int(np.argmin(d))
    sa, sb = b.strand[first[k, 0]], b.strand[first[k, 1]]
    same = np.flatnonzero(((b.strand[first[:, 0]] == sa) & (b.strand[first[:, 1]] == sb)) | ((b.strand[first[:, 0]] == sb) & (b.strand[first[:, 1]] == sa)))
    final = as_set(np.hstack([rounded(b.xy[b.links[:, 0]]), rounded(b.xy[b.links[:, 1]])]))
    print(tag, "nearest candidate", d[k], "pair of strands", sa, sb, "links of the pair after stage 1:", len(same))
    for r in same:
        la, lb = first[r]
        mid = 0.5 * (b.xy[la] + b.xy[lb])
        key = tuple(np.hstack([rounded(b.xy[la]), rounded(b.xy[lb])]).tolist())
        print("    mid", mid.round(4), "gap", float(b.lat.interp(b.spacing, mid[:1], mid[1:])[0]), "kept" if key in final else "gone")
