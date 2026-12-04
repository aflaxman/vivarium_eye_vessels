"""A blind return of planted forms: pictures rendered with a KNOWN form stand in for real ones, a grid of
forms is held against them with the statistics and the unit of tell_apart.py, and what comes back is the
set of grid cells that NO statistic rejects (every statistic stands by itself; nothing is summed).

    run.sh blind.py giarratano hand       -> out/blind__giarratano__hand.jsonl, out/blind__giarratano__hand.md, .json

Truths: T1 = the base (I2 0.60, D17, B 0.32) and T2 = I1 at the matched constant (out/matched_b.json), each
rendered on the fit layouts with seeds 11 and 12. Grid: looks (d17, i1) x overlap constant x CV, rendered with
seeds 1 and 2. A cell is rejected by a statistic if the mean over the pictures of (cell - truth) is 3 SE or
more, SE being the standard error of (real - rendered base) from out/tell_apart__SET__KIND.json: the
precision a comparison with REAL pictures has. The same with the planted pictures' own precision (the
standard error of the pairs) is given beside it: what the statistics could do if the model were the truth.
"""
from __future__ import annotations

import json
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cases as C  # noqa: E402
import forms as F  # noqa: E402
import layouts as L  # noqa: E402
import stats  # noqa: E402

STATS = ("cut_15", "length_0.3", "length_0.4", "ridge_over_W", "ridge_p10_over_W", "bead_cv", "bead_r1", "ridge_beading_cv", "ridge_fwhm_um", "ridge_mm", "ends_per_mm", "run_weighted_um", "gaps_per_run", "gap_depth", "closed_share", "floor_level", "floor_grain")
B_GRID = (0.10, 0.158, 0.24, 0.32, 0.45)
CV_GRID = (0.45, 0.60)  # the first run (kind "hand"); a third argument "wide" adds 0.75


def main() -> None:
    name, kind = sys.argv[1], sys.argv[2]
    cv_grid = CV_GRID + ((0.75,) if "wide" in sys.argv[3:] else ())
    device = C.EXPORT[name][0]
    base = C.BASE[device]
    b_i1 = C.matched_b(device)
    truths = {"T1: D17, B 0.32, CV 0.60": (base, (11, 12)), f"T2: I1, B {b_i1:g}, CV 0.60": (replace(base, looks=F.Looks("i1"), overlap_b=b_i1), (11, 12))}
    grid = {f"{looks}, B {b:g}, CV {cv:g}": (replace(base, looks=F.Looks(looks), overlap_b=b, cv=cv), (1, 2)) for looks in ("d17", "i1") for b in B_GRID for cv in cv_grid}
    path = C.OUT / f"blind__{name}__{kind}.jsonl"
    done = {(r["key"], r["case"], r["seed"]) for r in map(json.loads, path.read_text().splitlines())} if path.exists() else set()
    display = C.display_of(name)
    start = time.time()
    with path.open("a") as handle:
        for item in L.items(name, "fit"):
            key = item["key"]
            jobs = [(case, form, seed) for case, (form, seeds) in {**truths, **grid}.items() for seed in seeds if (key, case, seed) not in done]
            if not jobs:
                continue
            scene = F.layout_scene(L.load_layout(L.layout_path(name, key, kind)), device, rules=(F.Looks("d17"), F.Looks("i1")), name=key)
            for case, form, seed in jobs:
                shot = F.acquire(scene, form, seed, display)
                handle.write(json.dumps({"key": key, "case": case, "seed": seed, **stats.measure(shot["image"], item["um"], device, whole=name != "giarratano")}, default=float) + "\n")
            handle.flush()
            print(f"{key}: {time.time() - start:.0f} s", flush=True)
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    unit = json.loads((C.OUT / f"tell_apart__{name}__{kind}.json").read_text())["statistics"]

    def per_key(case: str, stat: str) -> dict:
        by: dict = {}
        for r in rows:
            if r["case"] == case and r.get(stat) is not None and np.isfinite(r[stat]):
                by.setdefault(r["key"], []).append(r[stat])
        return {k: float(np.mean(v)) for k, v in by.items()}

    text, data = [], {}
    for truth in truths:
        text += ["", f"### Planted: {truth}", "", "| grid cell | rejected at the precision of real pictures by (in SE) | rejected at the planted pictures' own precision by (number of statistics; the largest) |", "|---|---|---|"]
        data[truth] = {}
        for cell in grid:
            real_z, own_z = {}, {}
            for stat in STATS:
                t, c = per_key(truth, stat), per_key(cell, stat)
                both = [k for k in t if k in c]
                if len(both) < 5 or stat not in unit:
                    continue
                d = np.array([c[k] - t[k] for k in both])
                real_z[stat] = float(d.mean() / unit[stat]["se"])
                own = d.std(ddof=1) / np.sqrt(len(d))
                own_z[stat] = float(d.mean() / own) if own > 0 else 0.0
            hit = sorted(((abs(v), s, v) for s, v in real_z.items() if abs(v) >= 3.0), reverse=True)
            own_hit = sorted(((abs(v), s, v) for s, v in own_z.items() if abs(v) >= 3.0), reverse=True)
            data[truth][cell] = {"in_real_se": real_z, "in_own_se": own_z, "rejected_real": [s for _, s, _ in hit], "rejected_own": [s for _, s, _ in own_hit]}
            left = "**not rejected**" if not hit else ", ".join(f"{s} {v:+.1f}" for _, s, v in hit[:4]) + (f" and {len(hit) - 4} more" if len(hit) > 4 else "")
            own_text = "not rejected" if not own_hit else f"{len(own_hit)}; {own_hit[0][1]} {own_hit[0][2]:+.1f}"
            text.append(f"| {cell} | {left} | {own_text} |")
    (C.OUT / f"blind__{name}__{kind}.md").write_text("\n".join(text) + "\n")
    (C.OUT / f"blind__{name}__{kind}.json").write_text(json.dumps(data, indent=1) + "\n")
    print("\n".join(text))


if __name__ == "__main__":
    main()
