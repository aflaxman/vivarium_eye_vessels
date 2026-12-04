"""Hand layouts against the tracer's layouts of the same pictures, at the same fitted numbers and seeds: by how
much does the kind of layout move each statistic, and what would that do to the fitted numbers?

    run.sh kind_bias.py SET KIND_A KIND_B [tag=kind]     (rows: check__SET__KIND__TAG.jsonl of run_check.py, part=fit)
        -> out/kind_bias__SET.md, .json    (means over the pictures)

Per form label and statistic: the mean over the pictures of (rendered on KIND_B - rendered on KIND_A), over the
SD between real pictures and in its own SE; beside it the miss of each kind against the real pictures. For the
statistics of the cost the difference is turned into a shift of the fitted numbers with the surface of
KIND_A (least squares over the numbers that the set's cost can move): the bias a fit on KIND_B would carry.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitlib as fl  # noqa: E402
import surface as sf  # noqa: E402
from choose import HELD, per_key  # noqa: E402

name, kind_a, kind_b = sys.argv[1], sys.argv[2], sys.argv[3]
opts = dict(a.split("=") for a in sys.argv[4:])
tag = opts.get("tag", "kind")
whole = name != "giarratano"
device = fl.DEVICE[name]
rows = {k: fl.load_rows(fl.out_dir(name) / f"check__{name}__{k}__{tag}.jsonl") for k in (kind_a, kind_b)}
real = sf.real_rows(name)
labels = [l for l in dict.fromkeys(r["label"] for r in rows[kind_a]) if any(r["label"] == l for r in rows[kind_b])]
if "suffix" in opts:  # the same kind twice: label L against label L + suffix (e.g. "+1um"); B is then the suffixed label
    suffix = opts["suffix"]
    labels = [l for l in labels if not l.endswith(suffix) and any(r["label"] == l + suffix for r in rows[kind_a])]
    both = rows[kind_a]
    kind_b = kind_a + suffix
    rows = {kind_a: [r for r in both if not r["label"].endswith(suffix)], kind_b: [dict(r, label=r["label"][: -len(suffix)]) for r in both if r["label"].endswith(suffix)]}
stats = tuple(sf.COST[whole]) + tuple(s for s in HELD if s not in sf.COST[whole]) + ("floor_level", "floor_grain")
design = fl.load_rows(fl.out_dir(name) / f"design__{name}__{kind_a}.jsonl")
data, text = {"set": name, "kinds": [kind_a, kind_b], "labels": {}}, [f"# {name}: layouts of the kind {kind_b} against {kind_a}, same pictures, numbers and seeds", ""]
for label in labels:
    text += [f"## {label}", "", f"| statistic | real | {kind_a}: rendered - real (SD) | {kind_b}: rendered - real (SD) | {kind_b} - {kind_a} | in SD | in SE |", "|---|---|---|---|---|---|---|"]
    entry = {}
    for stat in stats:
        a, b = per_key(rows[kind_a], label, stat), per_key(rows[kind_b], label, stat)
        both = [k for k in a if k in b and real.get(k, {}).get(stat) is not None]
        if len(both) < 3:
            continue
        sd = sf.real_sd(name, stat)
        d = np.array([b[k] - a[k] for k in both])
        ra, rb, rr = np.mean([a[k] for k in both]), np.mean([b[k] for k in both]), np.mean([real[k][stat] for k in both])
        se = d.std(ddof=1) / np.sqrt(len(d))
        entry[stat] = {"n": len(both), "real": float(rr), "miss_a_sd": float((ra - rr) / sd), "miss_b_sd": float((rb - rr) / sd), "difference": float(d.mean()), "in_sd": float(d.mean() / sd), "in_se": float(d.mean() / se) if se > 0 else None}
        text.append(f"| {stat} | {rr:.4g} | {(ra - rr) / sd:+.2f} | {(rb - rr) / sd:+.2f} | {d.mean():+.3g} | {d.mean() / sd:+.2f} | {d.mean() / se:+.1f} |")
    # the shift of the fitted numbers that the difference in the cost statistics would cause
    form = rows[kind_a][[r["label"] for r in rows[kind_a]].index(label)]["form"]
    theta = rows[kind_a][[r["label"] for r in rows[kind_a]].index(label)]["theta"]
    shift = None
    if any(r["form"] == form for r in design):
        surface = sf.Surface(name, kind_a, form, "real", rows=design)
        coef = surface.coefficients()
        full = {**fl.DEFAULT, "pairs": float(fl.START_PAIRS[device]), **theta}
        base = {d: full[d] for d in surface.dims}
        free = [d for d in surface.dims if d not in ("pairs", "dlum")] if whole else ["cv", "lnb"]  # a region's two cost statistics move the CV and the constant; the rest is held
        jac = []
        for d in free:
            step = 0.02 * (surface.box[d][1] - surface.box[d][0])
            hi, lo = dict(base), dict(base)
            hi[d], lo[d] = base[d] + step, base[d] - step
            jac.append((surface.miss(coef, hi)[0] - surface.miss(coef, lo)[0]) / (2 * step))
        jac = np.array(jac).T  # statistics x numbers, in SD per unit
        delta = np.array([entry[s]["in_sd"] if s in entry else 0.0 for s in surface.stats])
        sol = np.linalg.lstsq(jac, delta, rcond=None)[0]  # a fit on kind B would move by -sol to undo the difference... it moves the numbers by -sol
        shift = {("B (factor)" if d == "lnb" else d): (float(np.exp(-v)) if d == "lnb" else float(-v)) for d, v in zip(free, sol)}
        text += ["", f"Shift of the fitted numbers that would undo the difference in the cost statistics (least squares on the surface of {kind_a}; {len(surface.stats)} statistics, {len(free)} numbers: least norm where they do not pin all): " + ", ".join(f"{k} {v:+.3g}" if "factor" not in k else f"{k} x {v:.3g}" for k, v in shift.items()), ""]
    data["labels"][label] = {"form": form, "statistics": entry, "shift_of_fitted_numbers": shift}
    text.append("")
(fl.OUT / f"kind_bias__{name}__{kind_b}.md").write_text("\n".join(text) + "\n")
(fl.OUT / f"kind_bias__{name}__{kind_b}.json").write_text(json.dumps(data, indent=1) + "\n")
print("\n".join(text))
