"""Evidence for the randomisation: how much the matched measurements differ between real pictures of
one device, and how they differ with the artifact grades of AROMA.

    python -I evidence.py OUT.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import realdata as rd
import summarise

WORK = Path(__file__).resolve().parent.parent / "work"
LABELS = ["V", "zone.mean_over_V", "zone.sd_over_V", "zone.share_0", "vessel.cv", "width.thin_median", "width.wide_edge", "grey.p50", "rows.jitter", "rows.bright", "rows.pairs_below_0.4", "surround.far_mean_over_V"]


def spread(values: list[float]) -> dict:
    a = np.array([v for v in values if np.isfinite(v)])
    if a.size < 5:
        return {"n": int(a.size)}
    p = np.percentile(a, [5, 25, 50, 75, 95])
    return {"n": int(a.size), "p05": float(p[0]), "q25": float(p[1]), "median": float(p[2]), "q75": float(p[3]), "p95": float(p[4]), "sd_log": float(np.std(np.log(a[a > 0]))) if (a > 0).sum() > 4 else float("nan"), "mean": float(a.mean()), "var": float(a.var())}


def main() -> None:
    records = []
    for part in ("real_part0.json", "real_part1.json"):
        records += json.loads((WORK / part).read_text())["images"]
    out: dict = {"between_pictures": {}, "aroma_grades": {}}
    groups: dict[str, list[dict]] = {}
    for r in records:
        groups.setdefault(f"{r['device']}/{r['field']}/{r['slab']}/{r['dataset']}", []).append(r)
    for name in ("angiovue/3.0/superficial/rose1", "angiovue/3.0/superficial/ut_fsocta", "triton/3.0/superficial/octagon", "plex/3.0/superficial/aroma", "plex/6.0/superficial/aroma", "angiovue/6.0/superficial/edmond", "triton/6.0/superficial/octagon"):
        if name in groups:
            out["between_pictures"][name] = {label: spread([summarise.dig(r, summarise.SCALARS[label]) for r in groups[name]]) for label in LABELS}
    grades = rd.aroma_grades()
    for field in (3.0, 6.0):
        members = groups.get(f"plex/{field}/superficial/aroma", [])
        table = {}
        for grade_name in rd.AROMA_GRADES.values():
            for level, test in (("0", lambda g: g == 0), (">0", lambda g: g > 0)):
                chosen = [r for r in members if r["key"] in grades and test(grades[r["key"]][grade_name])]
                table[f"{grade_name} {level}"] = {"n": len(chosen), **{label: (lambda s: s.get("median", float("nan")))(spread([summarise.dig(r, summarise.SCALARS[label]) for r in chosen])) for label in LABELS}}
        out["aroma_grades"][str(field)] = table
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
    for name, entry in out["between_pictures"].items():
        print(name)
        for label, s in entry.items():
            if s["n"] >= 5:
                print(f"   {label:26s} n {s['n']:3d}  p05 {s['p05']:8.3f} q25 {s['q25']:8.3f} med {s['median']:8.3f} q75 {s['q75']:8.3f} p95 {s['p95']:8.3f}  sd(log) {s['sd_log']:.3f} mean {s['mean']:.3f} var {s['var']:.3f}")
    for field, table in out["aroma_grades"].items():
        print("AROMA", field, "mm: medians by grade")
        print(f"   {'':34s}" + "".join(f"{l[-14:]:>15s}" for l in LABELS))
        for name, entry in table.items():
            print(f"   {name:30s} {entry['n']:3d}" + "".join(f"{entry[l]:15.3f}" for l in LABELS))


if __name__ == "__main__":
    main()
