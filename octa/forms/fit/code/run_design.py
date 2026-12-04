"""Render fit pictures of a set at the points of the design and measure the statistics of the cost.

    run.sh run_design.py SET KIND [n=10] [m=8] [mln=5] [forms=W-D17,W-I1,W-light,LN-D17] [truths=1] [part=fit]
        -> design__SET__KIND.jsonl in fitlib.out_dir(SET)   (ROSE-1: octa/restricted/forms/fit/)

n pictures spread over the fit part; every picture is rendered at m points of each form's master design
(mln for the log-normal form, which has fewer free numbers); a point is shared by two or three pictures.
With truths=1 every picture is also rendered under the two planted truths of the device (TRUTHS), with the
whole of stats.measure: these stand in for real pictures when the fit is tested. Finished rows are skipped.
Nothing but numbers is written.
"""
from __future__ import annotations

import json
import sys
import time

import numpy as np

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitlib as fl  # noqa: E402
from fitlib import C, F, L, stats

LN = float(np.log(1.0))
TRUTHS = {
    "angiovue_3mm": {"A": ("W-D17", {"cv": 0.55, "lnb": float(np.log(0.27)), "depth": 8.0, "smooth": 0.15, "lmax": 8.0, "pairs": 1.0}),
                     "B": ("W-I1", {"cv": 0.62, "lnb": float(np.log(0.17)), "depth": 13.0, "smooth": 0.25, "lmax": 8.0, "pairs": 1.0})},
    "triton_3mm": {"A": ("W-D17", {"cv": 0.36, "lnb": float(np.log(0.45)), "depth": 6.0, "smooth": 0.15, "lmax": 8.0, "pairs": 3.0}),
                   "B": ("W-I1", {"cv": 0.40, "lnb": float(np.log(0.36)), "depth": 10.0, "smooth": 0.22, "lmax": 8.0, "pairs": 3.0})},
    "plex_3mm": {"A": ("W-D17", {"cv": 0.36, "lnb": float(np.log(0.45)), "depth": 6.0, "smooth": 0.15, "lmax": 8.0, "pairs": 3.0}),
                 "B": ("W-I1", {"cv": 0.40, "lnb": float(np.log(0.36)), "depth": 10.0, "smooth": 0.22, "lmax": 8.0, "pairs": 3.0})},
}  # fmt: skip


def design_sizes(n: int, m: int, mln: int) -> dict:
    """Points of the master design of each form: every point is shared by two pictures (three on regions)."""
    share = 3 if n > 12 else 2
    return {"W": int(np.ceil(n * m / share)), "LN": int(np.ceil(n * mln / share))}


def main() -> None:
    name, kind = sys.argv[1], sys.argv[2]
    opts = dict(a.split("=") for a in sys.argv[3:])
    n, m, mln = int(opts.get("n", 10)), int(opts.get("m", 8)), int(opts.get("mln", 5))
    forms = opts.get("forms", "W-D17,W-I1,W-light,LN-D17").split(",")
    truths = opts.get("truths", "1") == "1"
    part = opts.get("part", "fit")
    device = fl.DEVICE[name]
    whole = name != "giarratano"
    display = C.display_of(name)
    items = fl.subset(L.items(name, part), n)
    sizes = design_sizes(len(items), m, mln)
    batch = int(opts.get("batch", 0))  # a further batch of points: another Latin hypercube, points numbered from batch x 10000
    designs = {f: fl.master_design(device, f, whole, sizes["LN" if f == "LN-D17" else "W"], seed=batch) for f in forms}
    path = fl.out_dir(name) / f"design__{name}__{kind}.jsonl"
    done = {(r["key"], r["form"], str(r["point"]), r["seed"]) for r in fl.load_rows(path)}
    rules = (F.Looks("d17"), F.Looks("i1"), fl.LIGHT[device])
    start = time.time()
    with path.open("a") as handle:
        for i, item in enumerate(items):
            key, um = item["key"], item["um"]
            jobs = []
            for f in forms:
                per = mln if f == "LN-D17" else m
                for j in range(per):
                    p = (i * per + j) % len(designs[f])
                    jobs.append((f, f, batch * 10000 + p, designs[f][p], 1000 + batch * 10000 + p, False))
            if truths:
                for label, (f, theta) in TRUTHS[device].items():
                    for seed in (11,) if whole else (11, 12):
                        jobs.append((f"truth:{label}", f, -1, theta, seed, True))
            jobs = [j for j in jobs if (key, j[0], str(j[2]), j[4]) not in done]
            if not jobs:
                continue
            layout = L.load_layout(L.layout_path(name, key, kind))
            for shift in sorted({float(j[3].get("dlum", 0.0)) for j in jobs}):
                lay = layout if shift == 0.0 else L.shift_capillary(layout, shift)
                scene = F.layout_scene(lay, device, rules=rules, keep_cover=False, name=key)
                for label, f, p, theta, seed, full in jobs:
                    if float(theta.get("dlum", 0.0)) != shift:
                        continue
                    form, shown, _ = fl.form_of(device, f, theta, display, scene.device.smooth_px)
                    gain = fl.gain_of(form, scene.slab[1])
                    shot = F.acquire(scene, form, seed, shown, gain_v=gain)
                    measured = stats.measure(shot["image"], um, device, whole) if full else fl.cost_measure(shot["image"], um, device, whole)
                    row = {"set": name, "kind": kind, "key": key, "form": label, "of_form": f, "point": p, "seed": seed, "theta": theta, "gain_v": gain, **measured}
                    handle.write(json.dumps(row, default=float) + "\n")
                    for k in [k for k in scene.cache if k[0] == "seen" and k[2] not in (8.0, None)]:
                        scene.cache.pop(k)
                del scene
            handle.flush()
            print(f"{name} {kind} {i + 1}/{len(items)}: {time.time() - start:.0f} s", flush=True)


if __name__ == "__main__":
    main()
