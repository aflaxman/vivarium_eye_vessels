"""Group summaries (median and quartiles over images) of the matched measurements.

    python -I summarise.py IN.json [IN2.json ...] --out SUMMARY.json [--print]
Used for the real images and, unchanged, for rendered images.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

SCALARS = {
    "grey.mean": ("grey", "mean"),
    "grey.p01": ("grey", "p01"),
    "grey.p05": ("grey", "p05"),
    "grey.p25": ("grey", "p25"),
    "grey.p50": ("grey", "p50"),
    "grey.p75": ("grey", "p75"),
    "grey.p95": ("grey", "p95"),
    "grey.p99": ("grey", "p99"),
    "grey.share_0": ("grey", "share_0"),
    "grey.share_255": ("grey", "share_255"),
    "V": ("background", "V"),
    "zone.mean": ("background", "mean"),
    "zone.sd": ("background", "sd"),
    "zone.p99": ("background", "p99"),
    "zone.share_0": ("background", "share_0"),
    "zone.skew": ("background", "skew"),
    "zone.mean_over_V": ("background", "mean_over_V"),
    "zone.sd_over_V": ("background", "sd_over_V"),
    "zone.area_mm2": ("background", "zone_area_mm2"),
    "zone.acf_x1": ("grain", "zone_acf", "0,1"),
    "zone.acf_x2": ("grain", "zone_acf", "0,2"),
    "zone.acf_y1": ("grain", "zone_acf", "1,0"),
    "zone.acf_y2": ("grain", "zone_acf", "2,0"),
    "zone.acf_d1": ("grain", "zone_acf", "1,1"),
    "zone.length_x_px": ("grain", "zone_length_x_px"),
    "zone.length_y_px": ("grain", "zone_length_y_px"),
    "vessel.cv": ("grain", "vessel_cv"),
    "vessel.acf_x1": ("grain", "vessel_acf", "0,1"),
    "vessel.acf_y1": ("grain", "vessel_acf", "1,0"),
    "vessel.share_255": ("grain", "vessel_share_255"),
    "vessel.mean_over_V": ("grain", "vessel_mean_over_V"),
    "spectrum.share_above_0.25": ("spectrum", "share_above_0.25"),
    "spectrum.slow_over_fast_high": ("spectrum", "slow_over_fast_high"),
    "rows.jitter": ("lines", "rows", "jitter"),
    "columns.jitter": ("lines", "columns", "jitter"),
    "rows.bright": ("lines", "rows", "bright"),
    "rows.dark": ("lines", "rows", "dark"),
    "columns.bright": ("lines", "columns", "bright"),
    "columns.dark": ("lines", "columns", "dark"),
    "rows.neighbour_corr": ("lines", "rows", "neighbour_corr_median"),
    "columns.neighbour_corr": ("lines", "columns", "neighbour_corr_median"),
    "rows.lines_below_0.4": ("lines", "rows", "lines_below_0.4"),
    "columns.lines_below_0.4": ("lines", "columns", "lines_below_0.4"),
    "rows.pairs_below_0.4": ("lines", "rows", "pairs_below_0.4"),
    "rows.bright_step": ("lines", "rows", "bright_step"),
    "rows.dependence": ("row_dependence", "rows"),
    "columns.dependence": ("row_dependence", "columns"),
    "surround.near_mean_over_V": ("surround", "near_mean_over_V"),
    "surround.far_mean_over_V": ("surround", "far_mean_over_V"),
    "surround.far_p10_over_V": ("surround", "far_p10_over_V"),
    "surround.far_p50_over_V": ("surround", "far_p50_over_V"),
    "surround.far_p90_over_V": ("surround", "far_p90_over_V"),
    "surround.far_share_0": ("surround", "far_share_0"),
    "surround.dip": ("surround", "dip"),
    "peak.14-18": ("widths", "peak_by_width", "14-18", "median"),
    "peak.18-22": ("widths", "peak_by_width", "18-22", "median"),
    "peak.22-26": ("widths", "peak_by_width", "22-26", "median"),
    "peak.26-32": ("widths", "peak_by_width", "26-32", "median"),
    "peak.32-40": ("widths", "peak_by_width", "32-40", "median"),
    "peak.40-50": ("widths", "peak_by_width", "40-50", "median"),
    "peak.50-65": ("widths", "peak_by_width", "50-65", "median"),
    "peak.65-90": ("widths", "peak_by_width", "65-90", "median"),
    "peak.90-140": ("widths", "peak_by_width", "90-140", "median"),
    "width.all_p10": ("widths", "all_fwhm", "p10"),
    "width.all_p25": ("widths", "all_fwhm", "p25"),
    "width.all_median": ("widths", "all_fwhm", "median"),
    "width.thin_median": ("widths", "thin_fwhm", "median"),
    "width.thin_p10": ("widths", "thin_fwhm", "p10"),
    "width.thin_steepest": ("widths", "thin_steepest", "median"),
    "width.thin_peak_over_V": ("widths", "thin_peak_over_V", "median"),
    "width.thin_peak_p10": ("widths", "thin_peak_over_V", "p10"),
    "width.thin_peak_p90": ("widths", "thin_peak_over_V", "p90"),
    "width.thin_p90": ("widths", "thin_fwhm", "p90"),
    "width.thin_contrast_over_V": ("widths", "thin_contrast_over_V", "median"),
    "width.wide_edge": ("widths", "wide_edge", "median"),
    "width.wide_peak_over_V": ("widths", "wide_peak_over_V", "median"),
}

PAIR_SCALARS = ("pearson", "contrast", "on_vessels", "beside", "on_over_superficial_V")


def dig(record: dict, path: tuple) -> float:
    value = record
    for key in path:
        if not isinstance(value, dict) or key not in value:
            return float("nan")
        value = value[key]
    return float(value) if value is not None else float("nan")


def three(values: list[float]) -> dict:
    a = np.array([v for v in values if np.isfinite(v)], dtype=float)
    if a.size == 0:
        return {"n": 0}
    q = np.percentile(a, [25, 50, 75])
    return {"n": int(a.size), "median": float(q[1]), "q25": float(q[0]), "q75": float(q[2]), "mean": float(a.mean()), "sd": float(a.std())}


def summarise(data: dict, group_keys: tuple[str, ...] = ("device", "field", "slab", "dataset")) -> dict:
    groups: dict[str, list[dict]] = {}
    for record in data["images"]:
        groups.setdefault("/".join(str(record[k]) for k in group_keys), []).append(record)
    out: dict = {"images": {}, "pairs": {}}
    for name, records in sorted(groups.items()):
        entry = {"n_images": len(records), "pixels": sorted({r["pixels"] for r in records}), "um": float(np.median([r["um"] for r in records]))}
        for label, path in SCALARS.items():
            entry[label] = three([dig(r, path) for r in records])
        for hist in ("hist", "zone_hist", "core_hist"):
            stack = [r[hist] for r in records if hist in r]
            if stack:
                entry[hist] = [round(float(v), 6) for v in np.mean(stack, axis=0)]
        entry["zone_ok_share"] = float(np.mean([bool(r.get("background", {}).get("ok", False)) for r in records]))
        out["images"][name] = entry
    pair_groups: dict[str, list[dict]] = {}
    for record in data.get("pairs", []):
        pair_groups.setdefault("/".join(str(record[k]) for k in group_keys), []).append(record)
    for name, records in sorted(pair_groups.items()):
        out["pairs"][name] = {"n_pairs": len(records), **{label: three([float(r.get(label, float("nan"))) for r in records]) for label in PAIR_SCALARS}}
    return out


COUNTS = ("rows.bright", "rows.dark", "columns.bright", "columns.dark", "rows.lines_below_0.4", "columns.lines_below_0.4", "rows.pairs_below_0.4")


def show(summary: dict, labels: list[str]) -> None:
    for name, entry in summary["images"].items():
        print(f"{name}  (n {entry['n_images']}, {entry['pixels']} px, {entry['um']:.2f} um, zone ok {entry['zone_ok_share']:.2f})")
        for label in labels:
            t = entry.get(label, {"n": 0})
            if t["n"]:
                print(f"    {label:30s} {t['median']:9.3f}  [{t['q25']:.3f}, {t['q75']:.3f}]  n {t['n']}")
    for name, entry in summary["pairs"].items():
        text = "; ".join(f"{label} {entry[label]['median']:.3f} [{entry[label]['q25']:.3f}, {entry[label]['q75']:.3f}]" for label in PAIR_SCALARS if entry[label]["n"])
        print(f"PAIR {name} (n {entry['n_pairs']}): {text}")


def main() -> None:
    args = sys.argv[1:]
    out = Path(args[args.index("--out") + 1]) if "--out" in args else None
    inputs = [a for a in args if a.endswith(".json") and (out is None or Path(a) != out)]
    data = {"images": [], "pairs": []}
    for name in inputs:
        part = json.loads(Path(name).read_text())
        data["images"] += part["images"]
        data["pairs"] += part.get("pairs", [])
    summary = summarise(data)
    if out:
        out.write_text(json.dumps(summary, indent=1))
    if "--print" in args:
        show(summary, list(SCALARS))


if __name__ == "__main__":
    main()
