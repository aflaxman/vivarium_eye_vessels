"""Score the blind panel of the capillary designs from the three ratings files and the key.

Usage: python score_panel.py JUDGING_DIR OUT_JSON
Reads JUDGING_DIR/key/key.json and JUDGING_DIR/ratings/rater_{1,2,3}.json; writes numbers only.
"""

import itertools
import json
import statistics as st
import sys

J, OUT = sys.argv[1], sys.argv[2]
key = {t["tile"]: t for t in json.load(open(f"{J}/key/key.json"))["tiles"]}
raters = [1, 2, 3]
R = {r: {x["tile"]: x for x in json.load(open(f"{J}/ratings/rater_{r}.json"))} for r in raters}
for r in raters:
    assert set(R[r]) == set(key), r


def group(t: dict) -> str:
    return "real" if t["real_or_simulated"] == "real" else t["design"]


def stats(tiles: list, rs: list) -> dict:
    p = [R[r][t]["p_real"] for t in tiles for r in rs]
    a = [R[r][t]["anatomy"] for t in tiles for r in rs]
    i = [R[r][t]["instrument"] for t in tiles for r in rs]
    if not p:
        return {}
    return {
        "n_tiles": len(tiles),
        "n_scores": len(p),
        "p_real_mean": round(st.mean(p), 1),
        "p_real_min": min(p),
        "p_real_max": max(p),
        "share_above_50": round(sum(x > 50 for x in p) / len(p), 3),
        "anatomy_mean": round(st.mean(a), 2),
        "instrument_mean": round(st.mean(i), 2),
    }


groups = ["real", "mesh", "units", "growth", "standin"]
slabs = ["superficial", "deep"]
devices = ["Topcon", "Zeiss"]
out = {"by_group_slab": {}, "by_group_slab_device": {}, "by_group_slab_rater": {}, "by_group": {}}
for g in groups:
    tg = [t for t in key if group(key[t]) == g]
    out["by_group"][g] = stats(tg, raters)
    for s in slabs:
        ts = [t for t in tg if key[t]["slab"] == s]
        out["by_group_slab"][f"{g}|{s}"] = stats(ts, raters)
        for r in raters:
            out["by_group_slab_rater"][f"{g}|{s}|rater_{r}"] = stats(ts, [r])
        for d in devices:
            td = [t for t in ts if key[t]["device"] == d]
            out["by_group_slab_device"][f"{g}|{s}|{d}"] = stats(td, raters)
            for r in raters:
                out["by_group_slab_rater"][f"{g}|{s}|{d}|rater_{r}"] = stats(td, [r])

# separation: is every real tile above every simulated tile, per rater
out["separation"] = {}
for r in raters:
    real = [R[r][t]["p_real"] for t in key if group(key[t]) == "real"]
    sim = [R[r][t]["p_real"] for t in key if group(key[t]) != "real"]
    out["separation"][f"rater_{r}"] = {
        "lowest_real": min(real),
        "highest_simulated": max(sim),
        "auc": sum((a > b) + 0.5 * (a == b) for a in real for b in sim) / (len(real) * len(sim)),
    }

# matched comparison of the three designs: same eye, preset, slab (8 triples), per rater
designs = ["mesh", "units", "growth"]
triples = {}
for t, k in key.items():
    if k["design"] in designs:
        triples.setdefault((k["eye"], k["preset"], k["slab"]), {})[k["design"]] = t
out["matched"] = {"n_triples": len(triples), "pairs": {}, "rows": []}
for (eye, preset, slab), d in sorted(triples.items()):
    row = {"eye": eye, "preset": preset, "slab": slab}
    for g in designs:
        row[g] = {"tile": d[g], "p_real": [R[r][d[g]]["p_real"] for r in raters]}
    out["matched"]["rows"].append(row)
for a, b in itertools.combinations(designs, 2):
    for s in slabs + ["both"]:
        w = l = e = 0
        diff = []
        for (eye, preset, slab), d in triples.items():
            if s != "both" and slab != s:
                continue
            for r in raters:
                x, y = R[r][d[a]]["p_real"], R[r][d[b]]["p_real"]
                diff.append(x - y)
                w += x > y
                l += x < y
                e += x == y
        out["matched"]["pairs"][f"{a}_minus_{b}|{s}"] = {
            "higher": w,
            "lower": l,
            "equal": e,
            "mean_difference": round(st.mean(diff), 2),
        }

# mean rank among the 32 simulated tiles, per rater (1 = judged most real)
out["rank_among_simulated"] = {}
sim = [t for t in key if group(key[t]) != "real"]
for s in slabs:
    ts = [t for t in sim if key[t]["slab"] == s]
    for r in raters:
        vals = sorted(((R[r][t]["p_real"], t) for t in ts), reverse=True)
        ranks = {}
        i = 0
        while i < len(vals):
            j = i
            while j < len(vals) and vals[j][0] == vals[i][0]:
                j += 1
            for q in range(i, j):
                ranks[vals[q][1]] = (i + j + 1) / 2
            i = j
        for g in designs + ["standin"]:
            m = [ranks[t] for t in ts if group(key[t]) == g]
            out["rank_among_simulated"][f"{g}|{s}|rater_{r}"] = round(st.mean(m), 2)

# agreement between raters on the simulated tiles and on the real tiles (Spearman)
def spearman(x: list, y: list) -> float:
    def rk(v: list) -> list:
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(o):
            j = i
            while j < len(o) and v[o[j]] == v[o[i]]:
                j += 1
            for q in range(i, j):
                r[o[q]] = (i + j + 1) / 2
            i = j
        return r

    a, b = rk(x), rk(y)
    ma, mb = st.mean(a), st.mean(b)
    num = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    den = (sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b)) ** 0.5
    return round(num / den, 2) if den else float("nan")


out["agreement_spearman"] = {}
for name, ts in (("simulated", sim), ("real", [t for t in key if group(key[t]) == "real"])):
    for a, b in itertools.combinations(raters, 2):
        out["agreement_spearman"][f"{name}|rater_{a}_vs_{b}"] = spearman(
            [R[a][t]["p_real"] for t in ts], [R[b][t]["p_real"] for t in ts]
        )

# the reasons, tile by tile, for the record
out["tiles"] = [
    {
        "tile": t,
        "group": group(key[t]),
        "device": key[t]["device"],
        "slab": key[t]["slab"],
        "eye": key[t]["eye"],
        "p_real": [R[r][t]["p_real"] for r in raters],
        "anatomy": [R[r][t]["anatomy"] for r in raters],
        "instrument": [R[r][t]["instrument"] for r in raters],
        "why": [R[r][t]["why"] for r in raters],
    }
    for t in sorted(key)
]
json.dump(out, open(OUT, "w"), indent=1)
for name in ("by_group", "by_group_slab", "by_group_slab_device", "separation"):
    print("==", name)
    for k, v in out[name].items():
        print(f"{k:32s}", v)
print("== matched pairs")
for k, v in out["matched"]["pairs"].items():
    print(f"{k:32s}", v)
print("== by rater")
for k, v in out["by_group_slab_rater"].items():
    if k.count("|") == 2:
        print(f"{k:32s}", v)
print("== mean rank among simulated (1 = most real of 16)")
for k, v in out["rank_among_simulated"].items():
    print(f"{k:32s}", v)
print("== agreement", out["agreement_spearman"])
