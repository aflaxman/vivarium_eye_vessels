"""Score the blind panel of the instrument from the three rating files and the key.

Run:  /opt/vev/bin/python -I score_panel.py JUDGING_DIR OUT_JSON
Reads key/key.json and ratings/rater_*.json only. Writes one JSON with every table.
"""
import json
import math
import sys
from collections import defaultdict
from itertools import product
from pathlib import Path

J = Path(sys.argv[1])
OUT = Path(sys.argv[2])

key = {k["tile"]: k for k in json.loads((J / "key" / "key.json").read_text())}
raters = {}
for p in sorted((J / "ratings").glob("rater_*.json")):
    raters[p.stem] = {r["tile"]: r for r in json.loads(p.read_text())}

rows = []
for rname, rr in raters.items():
    assert set(rr) == set(key), (rname, set(key) ^ set(rr))
    for tile, r in rr.items():
        k = key[tile]
        src = "real" if k["real_or_rendered"] == "real" else k["source_or_instrument"]
        rows.append(
            dict(
                tile=tile,
                rater=rname,
                source=src,
                real=k["real_or_rendered"] == "real",
                preset=k["preset"],
                device=k.get("device"),
                design=k.get("capillary_design"),
                eye=k.get("eye"),
                slab=k["slab"],
                p=float(r["p_real"]),
                anatomy=float(r["anatomy"]),
                instrument=float(r["instrument"]),
                why=r["why"],
                raw_source=k["source_or_instrument"],
            )
        )


def stats(sel):
    n = len(sel)
    if n == 0:
        return None
    ps = [s["p"] for s in sel]
    mean = sum(ps) / n
    sd = math.sqrt(sum((p - mean) ** 2 for p in ps) / (n - 1)) if n > 1 else float("nan")
    return dict(
        n=n,
        tiles=len({s["tile"] for s in sel}),
        mean_p=round(mean, 1),
        sd_p=round(sd, 1) if n > 1 else None,
        min_p=min(ps),
        max_p=max(ps),
        share_above_50=round(sum(p > 50 for p in ps) / n, 3),
        n_above_50=sum(p > 50 for p in ps),
        mean_anatomy=round(sum(s["anatomy"] for s in sel) / n, 2),
        mean_instrument=round(sum(s["instrument"] for s in sel) / n, 2),
    )


def table(keys):
    groups = defaultdict(list)
    for r in rows:
        groups[tuple(r[k] for k in keys)].append(r)
    out = []
    for g in sorted(groups, key=lambda t: tuple(str(x) for x in t)):
        d = dict(zip(keys, g))
        d.update(stats(groups[g]))
        out.append(d)
    return out


res = {}
res["scales"] = {
    "p_real": [min(r["p"] for r in rows), max(r["p"] for r in rows)],
    "anatomy": sorted({r["anatomy"] for r in rows}),
    "instrument": sorted({r["instrument"] for r in rows}),
}
res["by_source"] = table(["source"])
res["by_source_slab"] = table(["source", "slab"])
res["by_source_preset"] = table(["source", "preset"])
res["by_source_preset_slab"] = table(["source", "preset", "slab"])
res["by_source_design"] = table(["source", "design"])
res["by_source_design_slab"] = table(["source", "design", "slab"])
res["by_source_rater"] = table(["source", "rater"])
res["by_source_rater_slab"] = table(["source", "rater", "slab"])
res["by_source_eye"] = table(["source", "eye"])
res["by_source_preset_slab_design"] = table(["source", "preset", "slab", "design"])
res["by_real_source_device"] = table(["raw_source", "slab"])

# per tile, mean over raters
pt = defaultdict(list)
for r in rows:
    pt[r["tile"]].append(r)
per_tile = []
for tile, rs in sorted(pt.items()):
    k = key[tile]
    per_tile.append(
        dict(
            tile=tile,
            source=rs[0]["source"],
            preset=k["preset"],
            design=k.get("capillary_design"),
            eye=k.get("eye"),
            slab=k["slab"],
            p=[r["p"] for r in sorted(rs, key=lambda x: x["rater"])],
            mean_p=round(sum(r["p"] for r in rs) / len(rs), 1),
            anatomy=[r["anatomy"] for r in sorted(rs, key=lambda x: x["rater"])],
            instrument=[r["instrument"] for r in sorted(rs, key=lambda x: x["rater"])],
            mean_anatomy=round(sum(r["anatomy"] for r in rs) / len(rs), 2),
            mean_instrument=round(sum(r["instrument"] for r in rs) / len(rs), 2),
        )
    )
res["per_tile"] = per_tile

# separation: best rendered tile against worst real tile, per rater and on the mean
sep = {}
for rname in list(raters) + ["mean"]:
    if rname == "mean":
        real = [t["mean_p"] for t in per_tile if t["source"] == "real"]
        rend = [t["mean_p"] for t in per_tile if t["source"] != "real"]
    else:
        real = [r["p"] for r in rows if r["rater"] == rname and r["real"]]
        rend = [r["p"] for r in rows if r["rater"] == rname and not r["real"]]
    # area under the ROC curve (probability that a real tile is scored above a rendered tile)
    wins = sum((a > b) + 0.5 * (a == b) for a in real for b in rend)
    sep[rname] = dict(
        min_real=min(real),
        max_rendered=max(rend),
        auc=round(wins / (len(real) * len(rend)), 4),
        n_real=len(real),
        n_rendered=len(rend),
    )
res["separation"] = sep

# paired comparison of the two instruments on the same network, preset, slab
pairs = defaultdict(dict)
for t in per_tile:
    if t["source"] == "real":
        continue
    pairs[(t["design"], t["eye"], t["preset"], t["slab"])][t["source"]] = t
paired = []
for g, d in sorted(pairs.items(), key=lambda kv: tuple(str(x) for x in kv[0])):
    if len(d) == 2:
        paired.append(
            dict(
                design=g[0],
                eye=g[1],
                preset=g[2],
                slab=g[3],
                physics=d["physics"]["mean_p"],
                export=d["export"]["mean_p"],
                diff_physics_minus_export=round(d["physics"]["mean_p"] - d["export"]["mean_p"], 1),
                physics_tile=d["physics"]["tile"],
                export_tile=d["export"]["tile"],
                physics_anatomy=d["physics"]["mean_anatomy"],
                export_anatomy=d["export"]["mean_anatomy"],
                physics_instrument=d["physics"]["mean_instrument"],
                export_instrument=d["export"]["mean_instrument"],
            )
        )
res["paired"] = paired


def paired_summary(sel, field="diff_physics_minus_export"):
    d = [x[field] for x in sel]
    n = len(d)
    if not n:
        return None
    m = sum(d) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1)) if n > 1 else float("nan")
    pos = sum(x > 0 for x in d)
    neg = sum(x < 0 for x in d)
    # two-sided sign test
    k = min(pos, neg)
    nn = pos + neg
    pval = min(1.0, 2 * sum(math.comb(nn, i) for i in range(0, k + 1)) / 2**nn) if nn else 1.0
    return dict(
        n=n,
        mean_diff=round(m, 2),
        sd_diff=round(sd, 2),
        se=round(sd / math.sqrt(n), 2) if n > 1 else None,
        physics_higher=pos,
        export_higher=neg,
        ties=n - pos - neg,
        sign_test_p=round(pval, 4),
    )


ps = {"all": paired_summary(paired)}
for slab in ("superficial", "deep"):
    ps[slab] = paired_summary([x for x in paired if x["slab"] == slab])
for preset in sorted({x["preset"] for x in paired}):
    ps[preset] = paired_summary([x for x in paired if x["preset"] == preset])
    for slab in ("superficial", "deep"):
        ps[preset + " " + slab] = paired_summary(
            [x for x in paired if x["preset"] == preset and x["slab"] == slab]
        )
for design in sorted({x["design"] for x in paired}):
    ps[design] = paired_summary([x for x in paired if x["design"] == design])
res["paired_summary_p"] = ps

# the same for the 1-to-10 scores (anatomy, instrument)
for fld in ("anatomy", "instrument"):
    for x in paired:
        x["d_" + fld] = round(x["physics_" + fld] - x["export_" + fld], 2)
    out = {"all": paired_summary(paired, "d_" + fld)}
    for slab in ("superficial", "deep"):
        out[slab] = paired_summary([x for x in paired if x["slab"] == slab], "d_" + fld)
    for preset in sorted({x["preset"] for x in paired}):
        for slab in ("superficial", "deep"):
            out[preset + " " + slab] = paired_summary(
                [x for x in paired if x["preset"] == preset and x["slab"] == slab], "d_" + fld
            )
    res["paired_summary_" + fld] = out

# per rater paired difference
pr = {}
for rname, rr in raters.items():
    d = []
    for x in paired:
        d.append(dict(diff_physics_minus_export=rr[x["physics_tile"]]["p_real"] - rr[x["export_tile"]]["p_real"]))
    pr[rname] = paired_summary(d)
res["paired_by_rater"] = pr

# agreement between raters: Spearman correlation of p over all tiles, and over rendered tiles only
def rank(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def corr(a, b):
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((x - mb) ** 2 for x in b))
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb) if sa and sb else float("nan")


agree = {}
names = list(raters)
tiles_all = sorted(key)
tiles_rend = [t for t in tiles_all if key[t]["real_or_rendered"] != "real"]
tiles_real = [t for t in tiles_all if key[t]["real_or_rendered"] == "real"]
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        for label, ts in (("all", tiles_all), ("rendered", tiles_rend), ("real", tiles_real)):
            for fld in ("p_real", "anatomy", "instrument"):
                a = [raters[names[i]][t][fld] for t in ts]
                b = [raters[names[j]][t][fld] for t in ts]
                agree[f"{names[i]} x {names[j]} | {label} | {fld}"] = round(corr(rank(a), rank(b)), 3)
res["agreement_spearman"] = agree

# ranking of the eight rendered cells per slab (instrument x preset), each averaged over 6 networks x 3 raters
res["rows"] = rows
OUT.write_text(json.dumps(res, indent=1))


def show(name, cols):
    print("\n##", name)
    for d in res[name]:
        print("  " + " | ".join(f"{c}={d.get(c)}" for c in cols))


base = ["n", "tiles", "mean_p", "sd_p", "min_p", "max_p", "n_above_50", "share_above_50", "mean_anatomy", "mean_instrument"]
print("scales", res["scales"])
show("by_source", ["source"] + base)
show("by_source_slab", ["source", "slab"] + base)
show("by_source_preset", ["source", "preset"] + base)
show("by_source_preset_slab", ["source", "preset", "slab"] + base)
show("by_source_design", ["source", "design"] + base)
show("by_source_design_slab", ["source", "design", "slab"] + base)
show("by_source_rater", ["source", "rater"] + base)
show("by_source_rater_slab", ["source", "rater", "slab"] + base)
show("by_source_eye", ["source", "eye"] + base)
show("by_real_source_device", ["raw_source", "slab"] + base)
print("\n## separation")
for k, v in res["separation"].items():
    print("  ", k, v)
print("\n## paired summary p (physics minus export)")
for k, v in res["paired_summary_p"].items():
    print("  ", k, v)
for fld in ("anatomy", "instrument"):
    print("\n## paired summary", fld)
    for k, v in res["paired_summary_" + fld].items():
        print("  ", k, v)
print("\n## paired by rater")
for k, v in res["paired_by_rater"].items():
    print("  ", k, v)
print("\n## agreement (Spearman)")
for k, v in res["agreement_spearman"].items():
    print("  ", k, v)
