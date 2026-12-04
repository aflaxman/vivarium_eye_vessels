"""The forms on a part that was not fitted on, by the statistics that were kept out of the cost.

    run.sh choose.py SET KIND [target=real|A|B] [tag=TAG] [labels=...]
        -> out/choose__SET__KIND__TARGET.md, .json   (means over the pictures; nothing per picture)

For every statistic by itself: the mean over the pictures of (rendered - target of the same picture), over
the SD of the statistic between the real pictures of the fit part ("SD") and over the standard error of that
mean over the pictures ("SE"). target=real: the real pictures of the part against the fitted forms
(labels "fit:FORM", "spec", "vl"). target=A or B: the planted truth rendered on the same layouts (label
"truth:A") against every form's fit to it (labels "A:FORM"): the test of whether the choice returns a planted
form. Between two forms the paired difference of their renderings is given in its own SE.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitlib as fl  # noqa: E402
import surface as sf  # noqa: E402

HELD = ("closed_share", "ridge_fwhm_um", "ends_per_mm", "bead_cv", "bead_r1", "gaps_per_run", "gap_depth", "cut_15", "length_0.4", "ridge_p10_over_V", "ridge_p10_over_W", "ridge_beading_r1", "wide_grain_r1", "wide_fwhm_um", "run_weighted_um", "largest_piece")
FLOOR = ("floor_level", "floor_grain", "black_share")


def per_key(rows: list, label: str, stat: str) -> dict:
    by: dict = {}
    for r in rows:
        if r["label"] == label and r.get(stat) is not None and np.isfinite(r[stat]):
            by.setdefault(r["key"], []).append(float(r[stat]))
    return {k: float(np.mean(v)) for k, v in by.items()}


def main() -> None:
    name, kind = sys.argv[1], sys.argv[2]
    opts = dict(a.split("=") for a in sys.argv[3:])
    target = opts.get("target", "real")
    whole = name != "giarratano"
    path = fl.out_dir(name) / (f"check__{name}__{kind}" + (f"__{opts['tag']}" if "tag" in opts else "") + ".jsonl")
    rows = fl.load_rows(path)
    labels = opts["labels"].split(",") if "labels" in opts else ([l for l in dict.fromkeys(r["label"] for r in rows) if (l.startswith(("fit:", "fit8:", "ne:", "d14:")) or l in ("spec", "vl"))] if target == "real" else [l for l in dict.fromkeys(r["label"] for r in rows) if l.startswith(f"{target}:")])
    keys = sorted({r["key"] for r in rows})
    if target == "real":
        real = sf.real_rows(name)
        goal = lambda stat: {k: float(real[k][stat]) for k in keys if real[k].get(stat) is not None and np.isfinite(real[k][stat])}  # noqa: E731
    else:
        goal = lambda stat: per_key(rows, f"truth:{target}", stat)  # noqa: E731
    groups = (("in the cost", sf.COST[whole]), ("kept out of the cost", tuple(s for s in HELD if s not in sf.COST[whole])), ("floor", FLOOR))
    data: dict = {"set": name, "kind": kind, "target": target, "pictures": len(keys), "labels": labels, "statistics": {}}
    text = [f"# {name} {kind}: {len(keys)} pictures of the part, target {target}", ""]
    for title, names in groups:
        text += [f"## Statistics {title}", "", "| statistic | target (mean) | SD between real fit pictures | " + " | ".join(f"{l}: miss, in SD, in SE" for l in labels) + " |", "|---|---|---|" + "---|" * len(labels)]
        for stat in names:
            t = goal(stat)
            if len(t) < 3:
                continue
            sd = sf.real_sd(name, stat)
            cells, entry = [], {"target_mean": float(np.mean(list(t.values()))), "sd_real": sd, "forms": {}}
            for label in labels:
                r = per_key(rows, label, stat)
                both = [k for k in t if k in r]
                if len(both) < 3:
                    cells.append("-")
                    continue
                d = np.array([r[k] - t[k] for k in both])
                se = float(d.std(ddof=1) / np.sqrt(len(d)))
                entry["forms"][label] = {"n": len(both), "rendered_mean": float(np.mean([r[k] for k in both])), "miss": float(d.mean()), "in_sd": float(d.mean() / sd) if sd > 0 else None, "in_se": float(d.mean() / se) if se > 0 else None}
                cells.append(f"{d.mean():+.3g}, {d.mean() / sd:+.2f}, {d.mean() / se:+.1f}" if sd > 0 and se > 0 else f"{d.mean():+.3g}")
            data["statistics"][stat] = entry
            text.append(f"| {stat} | {entry['target_mean']:.4g} | {sd:.3g} | " + " | ".join(cells) + " |")
        text.append("")
    # pairs of forms: the paired difference of their renderings, per statistic, in its own SE
    pairs = [(a, b) for i, a in enumerate(labels) for b in labels[i + 1 :] if not {a, b} & {"spec", "vl"}]
    text += ["## Between two forms (first - second, mean over the pictures, in the SE of the paired difference)", "", "| statistic | " + " | ".join(f"{a} - {b}" for a, b in pairs) + " |", "|---|" + "---|" * len(pairs)]
    data["between"] = {}
    for stat in tuple(sf.COST[whole]) + tuple(s for s in HELD if s not in sf.COST[whole]):
        cells = []
        for a, b in pairs:
            ra, rb = per_key(rows, a, stat), per_key(rows, b, stat)
            both = [k for k in ra if k in rb]
            if len(both) < 3:
                cells.append("-")
                continue
            d = np.array([ra[k] - rb[k] for k in both])
            se = float(d.std(ddof=1) / np.sqrt(len(d)))
            data["between"].setdefault(stat, {})[f"{a} - {b}"] = {"difference": float(d.mean()), "in_se": float(d.mean() / se) if se > 0 else None}
            cells.append(f"{d.mean():+.3g} ({d.mean() / se:+.1f})" if se > 0 else f"{d.mean():+.3g}")
        text.append(f"| {stat} | " + " | ".join(cells) + " |")
    stem = f"choose__{name}__{kind}__{target}" + (f"__{opts['tag']}" if "tag" in opts else "")
    (fl.OUT / f"{stem}.md").write_text("\n".join(text) + "\n")
    (fl.OUT / f"{stem}.json").write_text(json.dumps(data, indent=1) + "\n")
    print("\n".join(text))


if __name__ == "__main__":
    main()
