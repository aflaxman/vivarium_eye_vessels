"""What the pictures can tell apart: the planted cases against each other, statistic by statistic.

    run.sh tell_apart.py SET KIND      -> out/tell_apart__SET__KIND.md, .json

For every statistic, on the layouts that were rendered (N pictures):
  base              median over the pictures of the base case (mean of its seeds per picture)
  SD acquisitions   between the seeds of one picture under the base case (pooled over the pictures)
  SD pictures       between the pictures, rendered (base case) and real
  SD (real - base)  between the pictures, of the difference of a real picture and the rendering of its layout:
                    what a comparison with real pictures has to live with; its standard error over N pictures
                    is the unit "SE" below
  per case          the mean over the pictures of (case - base), each picture its own pair, and the same in SE.
                    3 SE and more is called seen.

Then, case against case: the cosine between their vectors of differences (in SE, over the statistics that both
have), and for every case the other case that looks most like it, with what is left of it (the largest
difference in SE) once that look-alike has been given the best amount. A case that leaves less than 3 SE in
every statistic cannot be told from its look-alike on these pictures.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cases as C  # noqa: E402

STATS = ("cut_15", "length_0.3", "length_0.4", "ridge_over_W", "ridge_p10_over_W", "ridge_over_V", "ridge_p10_over_V", "V_over_W", "bead_cv", "bead_r1", "ridge_beading_cv", "ridge_beading_r1", "ridge_fwhm_um", "ridge_mm",
         "wide_grain_cv", "wide_grain_r1", "wide_fwhm_um", "ends_per_mm", "run_median_um", "run_weighted_um", "gap_median_um", "gaps_per_run", "gap_depth", "largest_piece", "closed_share", "floor_level", "floor_grain")  # fmt: skip
SEEN = 3.0


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def by_key(rows: list[dict], stat: str) -> dict:
    out: dict = {}
    for r in rows:
        v = r.get(stat)
        if v is not None and np.isfinite(v):
            out.setdefault(r["key"], []).append(float(v))
    return out


def main() -> None:
    name, kind = sys.argv[1], sys.argv[2]
    rows = load(C.OUT / f"planted__{name}__{kind}.jsonl")
    real = {r["key"]: r for r in load(C.OUT / f"real__{name}.jsonl")}
    cases = [c for c in dict.fromkeys(r["case"] for r in rows) if c != "base"]
    base_rows = [r for r in rows if r["case"] == "base"]
    keys = sorted({r["key"] for r in base_rows})
    n = len(keys)
    data: dict = {"set": name, "kind": kind, "pictures": n, "statistics": {}, "cases": cases}
    z: dict = {c: {} for c in cases}
    lines = [f"## Planted cases on the {kind} layouts of {name} ({n} pictures of the fit part)", "",
             "Unit SE: the standard error over these pictures of (real - rendered base). In a cell: mean of (case - base) over the pictures, and the same in SE in brackets; **bold** from 3 SE on.", "",
             "| statistic | base | SD acq. | SD pictures (rendered; real) | SD (real - base) | SE | " + " | ".join(cases) + " |", "|---|---|---|---|---|---|" + "---|" * len(cases)]  # fmt: skip
    for stat in STATS:
        b = by_key(base_rows, stat)
        if len(b) < max(3, n // 2):
            continue
        b_mean = {k: float(np.mean(v)) for k, v in b.items()}
        acq = float(np.sqrt(np.mean([np.var(v, ddof=1) for v in b.values() if len(v) > 1]))) if any(len(v) > 1 for v in b.values()) else float("nan")
        rv = {k: real[k][stat] for k in b_mean if k in real and real[k].get(stat) is not None and np.isfinite(real[k][stat])}
        res = np.array([rv[k] - b_mean[k] for k in rv])
        sd_res = float(res.std(ddof=1)) if len(res) > 2 else float("nan")
        se = sd_res / np.sqrt(len(res)) if len(res) > 2 else float("nan")
        if not np.isfinite(se) or se <= 0:  # no real pictures for this statistic: the rendered spread stands in
            se = float(np.std(list(b_mean.values()), ddof=1) / np.sqrt(len(b_mean)))
        if not np.isfinite(se) or se <= 0:  # a statistic without any spread over these pictures has no unit: left out
            continue
        digits = 1 if stat.endswith("_um") or stat.startswith("length") or stat in ("ends_per_mm", "ridge_mm") else 3
        entry = {"base_median": float(np.median(list(b_mean.values()))), "sd_acquisitions": acq, "sd_pictures_rendered": float(np.std(list(b_mean.values()), ddof=1)),
                 "sd_pictures_real": float(np.std(list(rv.values()), ddof=1)) if len(rv) > 2 else None, "real_median": float(np.median(list(rv.values()))) if rv else None,
                 "real_minus_base_mean": float(res.mean()) if len(res) else None, "sd_real_minus_base": sd_res, "se": se, "cases": {}}  # fmt: skip
        cells = []
        for case in cases:
            c = by_key([r for r in rows if r["case"] == case], stat)
            both = [k for k in c if k in b_mean]
            if len(both) < max(3, n // 2):
                cells.append("-")
                continue
            d = np.array([np.mean(c[k]) - b_mean[k] for k in both])
            zc = float(d.mean() / se)
            z[case][stat] = zc
            entry["cases"][case] = {"mean_difference": float(d.mean()), "se_of_pairs": float(d.std(ddof=1) / np.sqrt(len(d))), "in_se": zc, "n": len(both)}
            cell = f"{d.mean():+.{digits}f} ({zc:+.1f})"
            cells.append(f"**{cell}**" if abs(zc) >= SEEN else cell)
        data["statistics"][stat] = entry
        real_sd = f"{entry['sd_pictures_real']:.{digits}f}" if entry["sd_pictures_real"] is not None else "-"
        lines.append(f"| {stat} | {entry['base_median']:.{digits}f} | {acq:.{digits}f} | {entry['sd_pictures_rendered']:.{digits}f}; {real_sd} | {sd_res:.{digits}f} | {se:.{digits + 1}f} | " + " | ".join(cells) + " |")
    # case against case
    lines += ["", "### Case against case", "",
              "| case | seen in (largest first) | look-alike | cosine | left once the look-alike has its best amount (largest, in SE) |", "|---|---|---|---|---|"]  # fmt: skip
    data["look_alikes"] = {}
    for case in cases:
        zc = z[case]
        seen = sorted(((abs(v), s, v) for s, v in zc.items() if abs(v) >= SEEN), reverse=True)
        best = None
        for other in cases:
            if other == case:
                continue
            common = [s for s in zc if s in z[other]]
            if len(common) < 3:
                continue
            a, o = np.array([zc[s] for s in common]), np.array([z[other][s] for s in common])
            if np.linalg.norm(o) < 1e-9 or np.linalg.norm(a) < 1e-9:
                continue
            amount = float(a @ o / (o @ o))
            left = a - amount * o
            cos = float(a @ o / (np.linalg.norm(a) * np.linalg.norm(o)))
            worst = int(np.argmax(np.abs(left)))
            cand = {"other": other, "cosine": cos, "amount": amount, "left_largest_se": float(left[worst]), "left_in": common[worst], "left_norm": float(np.linalg.norm(left))}
            if best is None or cand["left_norm"] < best["left_norm"]:
                best = cand
        data["look_alikes"][case] = {"seen": [{"statistic": s, "in_se": v} for _, s, v in seen], "look_alike": best}
        seen_text = ", ".join(f"{s} {v:+.1f}" for _, s, v in seen[:5]) or "nothing"
        if best:
            lines.append(f"| {case} | {seen_text} | {best['other']} x {best['amount']:+.2f} | {best['cosine']:+.2f} | {best['left_largest_se']:+.1f} in {best['left_in']} |")
        else:
            lines.append(f"| {case} | {seen_text} | - | - | - |")
    (C.OUT / f"tell_apart__{name}__{kind}.md").write_text("\n".join(lines) + "\n")
    (C.OUT / f"tell_apart__{name}__{kind}.json").write_text(json.dumps(data, indent=1) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
