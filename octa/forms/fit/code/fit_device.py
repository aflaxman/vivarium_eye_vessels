"""The joint fit of every candidate form on the sets of a device, against the real pictures or a planted truth.

    run.sh fit_device.py DEVICE [target=real|A|B] [boot=200] [forms=W-D17,W-I1,W-light,LN-D17] [tag=TAG]
                         [sets=rose1:self_w,giarratano:hand_w] [fixed=smooth:0.2,depth:8]
        -> out/fit__DEVICE__TAG.json and a table on the screen (TAG: the target, unless given)

Numbers over the pictures of a set only (means, fitted numbers): nothing per picture is written.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitlib as fl  # noqa: E402
import surface as sf  # noqa: E402
from run_design import TRUTHS  # noqa: E402

SETS = {"angiovue_3mm": [("rose1", "self_w"), ("giarratano", "hand_w")], "triton_3mm": [("octagon", "self_w")], "plex_3mm": [("aroma", "self_w")]}
ORDER = ("cv", "B", "depth", "smooth", "lmax", "wcap", "twide", "pairs")


def line(rep: dict) -> str:
    cells = []
    for d in ORDER:
        if d in rep["theta"]:
            iv = rep.get("interval", {}).get(d)
            cells.append(f"{d} {rep['theta'][d]:.3g}" + (f" [{iv[0]:.3g}, {iv[1]:.3g}]" if iv else ""))
    return f"{rep['form']:8s} cost {rep['cost']:.2f} | " + "; ".join(cells)


def main() -> None:
    device = sys.argv[1]
    opts = dict(a.split("=") for a in sys.argv[2:])
    target = opts.get("target", "real")
    boot = int(opts.get("boot", 200))
    forms = opts.get("forms", "W-D17,W-I1,W-light,LN-D17").split(",")
    sets = [tuple(s.split(":")) for s in opts["sets"].split(",")] if "sets" in opts else SETS[device]
    fixed = {k: float(v) for k, v in (kv.split(":") for kv in opts["fixed"].split(","))} if "fixed" in opts else {}
    tag = opts.get("tag", target)
    # fixfrom=TAG:dim+dim: per form, hold these numbers at what the fit out/fit__DEVICE__TAG.json gave that form
    from_fit, from_dims = {}, ()
    if "fixfrom" in opts:
        import json

        from_tag, names = opts["fixfrom"].split(":")
        from_dims = tuple(names.split("+"))
        from_fit = json.loads((fl.OUT / f"fit__{device}__{from_tag}.json").read_text())["forms"]
    out = {"device": device, "target": target, "sets": sets, "fixed": fixed, "cost_statistics": {"scan": sf.COST[True], "region": sf.COST[False]}, "dropped_from_the_cost": opts.get("drop"), "forms": {}}
    if target != "real":
        f, theta = TRUTHS[device][target]
        out["planted"] = {"form": f, **{("B" if k == "lnb" else k): (float(np.exp(v)) if k == "lnb" else v) for k, v in theta.items()}}
        print("planted:", out["planted"], flush=True)
    rows = {s: fl.load_rows(fl.out_dir(s[0]) / f"design__{s[0]}__{s[1]}.jsonl") for s in sets}
    start = time.time()
    for form in forms:
        drop = set(opts["drop"].split("+")) if "drop" in opts else set()  # statistics left out of the cost (a variant; said so wherever it is used)
        surfaces = [sf.Surface(name, kind, form, target, rows=rows[(name, kind)], stats=tuple(s for s in sf.COST[name != "giarratano"] if s not in drop)) for name, kind in sets]
        use_fixed = {k: v for k, v in fixed.items() if any(k in s.dims for s in surfaces)}
        for d in from_dims:
            got = from_fit.get(form, {}).get("theta", {})
            value = float(np.log(got["B"])) if d == "lnb" and "B" in got else got.get(d)
            if value is not None and any(d in s.dims for s in surfaces):
                use_fixed[d] = float(value)
        fit = sf.Fit(surfaces, use_fixed)
        rep = fit.report(boot=boot)
        if target != "real":
            f, theta = TRUTHS[device][target]
            if f == form:
                rep["misses_at_the_planted_point"] = fit.miss_at(theta)
        rep["sd_between_real_pictures"] = {f"{s.name}:{st}": float(v) for s in surfaces for st, v in zip(s.stats, s.sd)}
        rep["rows"] = {s.name: int(s.rows_used.max()) for s in surfaces}
        out["forms"][form] = rep
        print(line(rep), f"({time.time() - start:.0f} s)", flush=True)
        print("    misses (SD):", rep["misses_in_sd"], flush=True)
        print("    surface residual (SD):", rep["surface_residual_sd"], flush=True)
        if rep.get("cost_by_pairs"):
            print("    cost by P:", {k: round(v, 2) for k, v in rep["cost_by_pairs"].items()}, " lowest in bootstrap:", rep.get("pairs_lowest_cost_share"), flush=True)
        if "misses_at_the_planted_point" in rep:
            print("    misses at the planted point (SD):", {k: round(v, 2) for k, v in rep["misses_at_the_planted_point"].items()}, flush=True)
        if boot:
            print("    share of bootstrap minima at the box:", {k: round(v, 2) for k, v in rep["at_the_box"].items()}, flush=True)
    sf.dump(out, fl.OUT / f"fit__{device}__{tag}.json")


if __name__ == "__main__":
    main()
