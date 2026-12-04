"""The fit of circular.py's grid: do the planted numbers come back from the true layout, and from the layout
that the tracer drew on the rendering?

    python analyse_circular.py TRUTH   -> out/circular__TRUTH.md, .json

Miss of a statistic at a grid cell: mean over the regions of (rendered on the layout - the truth picture), over
the SD of the statistic between the truth pictures.  A polynomial of the second degree in (CV, ln B) is laid
through the 25 cells of every statistic; the fitted point is the least sum of squared misses on a fine grid in
the box.  Intervals: a bootstrap over the regions (400 draws).  Two costs: the two statistics that stand for
the fit's region cost (brightness of ridges over W, beading), and those two with the cut for 15 mm/mm2.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
COSTS = {"brightness + beading": ("ridge_over_W", "beading"), "brightness + beading + cut": ("ridge_over_W", "beading", "cut15_over_W")}
ALL = ("ridge_over_W", "beading", "cut15_over_W", "ridge_fwhm_um", "ends_per_mm", "closed_share", "bead_r1")


def design(cv: np.ndarray, lnb: np.ndarray) -> np.ndarray:
    return np.stack([np.ones_like(cv), cv, lnb, cv * cv, lnb * lnb, cv * lnb], axis=-1)


def fit_point(miss: dict, cells: list, stats: tuple, box: tuple) -> tuple[float, float, float]:
    cv = np.array([c[0] for c in cells])
    lnb = np.log(np.array([c[1] for c in cells]))
    x = design(cv, lnb)
    g_cv, g_lnb = np.meshgrid(np.linspace(box[0], box[1], 161), np.linspace(box[2], box[3], 161), indexing="ij")
    total = np.zeros_like(g_cv)
    for s in stats:
        coef, *_ = np.linalg.lstsq(x, np.array([miss[s][c] for c in cells]), rcond=None)
        total += (design(g_cv, g_lnb) @ coef) ** 2
    i = np.unravel_index(np.argmin(total), total.shape)
    return float(g_cv[i]), float(np.exp(g_lnb[i])), float(total[i])


def main() -> None:
    which = sys.argv[1]
    rows = [json.loads(line) for line in (OUT / f"circular__{which}.jsonl").read_text().splitlines()]
    truth = {r["key"]: r for r in rows if r["what"] == "truth"}
    keys = sorted(truth, key=int)
    grid = defaultdict(dict)
    for r in rows:
        if r["what"] == "grid":
            grid[(r["kind"], round(r["cv"], 4), round(r["b"], 5))][r["key"]] = r
    cells = sorted({(k[1], k[2]) for k in grid})
    cv0, b0 = truth[keys[0]]["cv"], truth[keys[0]]["b"]
    box = (min(c[0] for c in cells), max(c[0] for c in cells), float(np.log(min(c[1] for c in cells))), float(np.log(max(c[1] for c in cells))))
    sd = {s: float(np.std([truth[k][s] for k in keys if truth[k].get(s) is not None], ddof=1)) for s in ALL}
    diff = {}  # kind -> stat -> cell -> array over keys
    kinds = tuple(k for k in ("hand_w", "traced_w") if any(g[0] == k for g in grid))
    for kind in kinds:
        diff[kind] = {s: {c: np.array([(grid[(kind, c[0], c[1])][k].get(s) - truth[k][s]) / sd[s] if grid[(kind, c[0], c[1])][k].get(s) is not None and truth[k].get(s) is not None else np.nan for k in keys]) for c in cells} for s in ALL}
    rng = np.random.default_rng(20261204)
    result = {"truth": {"form": which, "cv": cv0, "b": b0}, "regions": len(keys), "sd_between_truth_pictures": sd}
    info = ("hand_mm_per_mm2", "traced_mm_per_mm2", "hand_mean_lumen_um", "traced_mean_lumen_um", "hand_share_over_9um", "traced_share_over_9um")
    result["layouts"] = {k: float(np.mean([truth[key][k] for key in keys])) for k in info}
    text = [f"# circular test, truth {which.upper()} at CV {cv0}, B {b0} ({len(keys)} Giarratano fit regions)", "", "Layouts (mean over the regions): " + ", ".join(f"{k} {v:.2f}" for k, v in result["layouts"].items()), ""]
    here = min(cells, key=lambda c: abs(c[0] - cv0) + abs(np.log(c[1] / b0)))
    text += ["## At the planted numbers: rendering of each layout minus the truth picture (paired over the regions)", "", "| statistic | truth mean | true layout (hand_w): miss, in SE | traced layout: miss, in SE | traced - true, in SE |", "|---|---|---|---|---|"]
    result["at_truth"] = {}
    for s in ALL:
        a = diff["hand_w"][s][here] * sd[s]
        b = diff["traced_w"][s][here] * sd[s] if "traced_w" in kinds else a
        d = b - a
        se = lambda v: float(np.nanstd(v, ddof=1) / np.sqrt(np.isfinite(v).sum()))  # noqa: E731
        result["at_truth"][s] = {"truth_mean": float(np.mean([truth[k][s] for k in keys if truth[k].get(s) is not None])), "hand": float(np.nanmean(a)), "hand_se": se(a), "traced": float(np.nanmean(b)), "traced_se": se(b), "traced_minus_hand": float(np.nanmean(d)), "diff_se": se(d)}
        e = result["at_truth"][s]
        text.append(f"| {s} | {e['truth_mean']:.3f} | {e['hand']:+.3f} ({e['hand'] / e['hand_se']:+.1f}) | {e['traced']:+.3f} ({e['traced'] / e['traced_se']:+.1f}) | {e['traced_minus_hand']:+.3f} ({(e['traced_minus_hand'] / e['diff_se']) if e['diff_se'] > 0 else 0.0:+.1f}) |")
    text += ["", "## The fit on the grid (planted: CV %.2f, B %.2f)" % (cv0, b0), "", "| cost | layout | CV returned [95 %] | B returned [95 %] | least cost |", "|---|---|---|---|---|"]
    result["fit"] = {}
    extra_lines = ["", "## Every statistic at the fitted point"]
    for cost_name, stats in COSTS.items():
        for kind in kinds:
            miss = {s: {c: float(np.nanmean(diff[kind][s][c])) for c in cells} for s in stats}
            point = fit_point(miss, cells, stats, box)
            boots = []
            for _ in range(400):
                index = rng.integers(0, len(keys), len(keys))
                m = {s: {c: float(np.nanmean(diff[kind][s][c][index])) for c in cells} for s in stats}
                boots.append(fit_point(m, cells, stats, box)[:2])
            boots = np.array(boots)
            lo, hi = np.percentile(boots, [2.5, 97.5], axis=0)
            result["fit"][f"{cost_name}|{kind}"] = {"cv": point[0], "b": point[1], "cost": point[2], "cv_interval": [float(lo[0]), float(hi[0])], "b_interval": [float(lo[1]), float(hi[1])], "box": box}
            # every statistic at the fitted point (by its own surface) and at the grid cell nearest to it (mean and SE of the pairs)
            cv_a = np.array([c[0] for c in cells])
            lnb_a = np.log(np.array([c[1] for c in cells]))
            near = min(cells, key=lambda c: abs(c[0] - point[0]) / 0.1 + abs(np.log(c[1] / point[1])) / 0.35)
            at = {}
            for st in ALL:
                coef, *_ = np.linalg.lstsq(design(cv_a, lnb_a), np.array([float(np.nanmean(diff[kind][st][c])) for c in cells]), rcond=None)
                d = diff[kind][st][near] * sd[st]
                at[st] = {"surface_miss": float((design(np.array([point[0]]), np.array([np.log(point[1])])) @ coef)[0] * sd[st]), "nearest_cell": [near[0], near[1]], "cell_miss": float(np.nanmean(d)), "cell_se": float(np.nanstd(d, ddof=1) / np.sqrt(np.isfinite(d).sum()))}
            result["fit"][f"{cost_name}|{kind}"]["statistics_at_the_fitted_point"] = at
            extra_lines.append(f"- {cost_name}, {kind}: at the fitted point (surface) " + "; ".join(f"{st} {at[st]['surface_miss']:+.3f}" for st in ALL) + f". At the nearest cell (CV {near[0]}, B {near[1]:.3f}): " + "; ".join(f"{st} {at[st]['cell_miss']:+.3f} ({at[st]['cell_miss'] / at[st]['cell_se']:+.1f} SE)" for st in ALL))
            text.append(f"| {cost_name} | {kind} | {point[0]:.2f} [{lo[0]:.2f}, {hi[0]:.2f}] | {point[1]:.3f} [{lo[1]:.3f}, {hi[1]:.3f}] | {point[2]:.3f} |")
    text += extra_lines
    text += ["", f"Box of the grid: CV {box[0]:.2f} to {box[1]:.2f}, B {np.exp(box[2]):.3f} to {np.exp(box[3]):.3f}.", ""]
    (OUT / f"circular__{which}.md").write_text("\n".join(text) + "\n")
    (OUT / f"circular__{which}.json").write_text(json.dumps(result, indent=1) + "\n")
    print("\n".join(text))


if __name__ == "__main__":
    main()
