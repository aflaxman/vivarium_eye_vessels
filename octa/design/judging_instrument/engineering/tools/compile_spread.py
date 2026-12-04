"""Spread of the picture statistics over randomised acquisitions against the spread between
real pictures of the same device (markdown on stdout).

    python -I -B compile_spread.py REAL.json RANDOMISE_DIR OUT.json

For every statistic: real median and SD over pictures; for each prototype the median and the SD
over its 60 randomised acquisitions (30 on each of two networks), the SD inside one network
(mean of the two: acquisition alone), and the ratio of the rendered SD to the real SD. Verdict on
the ratio: below 0.67 too narrow, above 1.5 too wide, else about right. Line events are counts:
their mean per picture and the share of pictures with at least one are given beside the SD.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REAL = {"angiovue_3mm": "angiovue_3mm (ROSE-1 superficial, restricted)", "triton_3mm": "triton_3mm (OCTAGON healthy)", "plex_3mm": "plex_3mm (AROMA, all grades)"}
STATS = ("median_grey", "p99_grey", "zone_mean", "zone_share_black", "sharpness", "high_frequency", "banding_grey", "spike_rows", "spike_columns")


def verdict(ratio: float) -> str:
    if not np.isfinite(ratio):
        return "-"
    return "too narrow" if ratio < 0.67 else "too wide" if ratio > 1.5 else "about right"


def main() -> None:
    real = json.load(open(sys.argv[1]))
    folder = Path(sys.argv[2])
    out: dict = {}
    for preset, real_name in REAL.items():
        runs = {p.stem: json.load(open(p)) for p in sorted(folder.glob(f"*_{preset}*.json"))}
        if not runs:
            continue
        r = real[real_name]
        print(f"\n**{preset}** (real: {real_name}, n = {r['n']}; rendered: " + ", ".join(f"{k} n = {len(v['records'])}" for k, v in runs.items()) + ")\n")
        head = "| statistic | real: median (SD) |" + "".join(f" {k}: median (SD; SD inside a network) | SD rendered / SD real |" for k in runs)
        print(head)
        print("|---|---|" + "---|---|" * len(runs))
        out[preset] = {}
        for stat in STATS:
            line = f"| {stat} | {r[stat]['median']:.3g} ({r[stat]['sd']:.3g}) |"
            out[preset][stat] = {"real_median": r[stat]["median"], "real_sd": r[stat]["sd"], "real_mean": r[stat]["mean"]}
            for name, run in runs.items():
                a = run["all"][stat]
                inside = float(np.mean([run["per_network"][n][stat]["sd"] for n in run["networks"]]))
                ratio = a["sd"] / r[stat]["sd"] if r[stat]["sd"] > 0 else float("nan")
                line += f" {a['median']:.3g} ({a['sd']:.3g}; {inside:.3g}) | {ratio:.2f} {verdict(ratio)} |"
                out[preset][stat][name] = {"median": a["median"], "sd": a["sd"], "sd_inside_network": inside, "ratio": ratio, "verdict": verdict(ratio), "mean": a["mean"]}
            print(line)
        # line events as counts
        for stat in ("spike_rows", "spike_columns"):
            parts = [f"real mean {r[stat]['mean']:.2f}"]
            for name, run in runs.items():
                values = np.array([rec["stats"][stat] for rec in run["records"]])
                parts.append(f"{name} mean {values.mean():.2f}, pictures with at least one {np.mean(values > 0):.2f}")
            print(f"\n{stat} per picture: " + "; ".join(parts))
        for name, run in runs.items():
            rec = run["records"]
            print(f"\n{name}: CPU s per acquisition {run['cpu_seconds_per_acquisition_median']:.1f}; memory of the process after the first and the last acquisition {run['rss_mb_first_and_last'][0]:.0f} and {run['rss_mb_first_and_last'][1]:.0f} MB (peak {run['peak_mb']:.0f} MB)")
            out[preset][name + "_memory"] = {"first": run["rss_mb_first_and_last"][0], "last": run["rss_mb_first_and_last"][1], "peak": run["peak_mb"], "cpu_s": run["cpu_seconds_per_acquisition_median"]}
            if "signal_cache_entries" in rec[0]["drawn"]:
                per_network = {}
                for one in rec:
                    per_network.setdefault(one["network"], []).append((one["drawn"]["signal_cache_entries"], one["rss_mb"], one["drawn"]["defocus_um"]))
                for network, rows in per_network.items():
                    print(f"   {network}: cache entries {rows[0][0]} -> {rows[-1][0]}, memory {rows[0][1]:.0f} -> {rows[-1][1]:.0f} MB, acquisitions with defocus {sum(1 for x in rows if x[2] > 0)} of {len(rows)}")
    Path(sys.argv[3]).write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
