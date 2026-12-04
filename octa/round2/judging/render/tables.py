"""Markdown tables of out/calibration_DEVICE.json and the other result files.

    python -I tables.py calibration DEVICE [KEY ...]     real beside rendered (both forms), one row per statistic
    python -I tables.py numbers                          the numbers that each device holds, start and found
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROWS = [
    ("superficial.V", "plateau of wide vessels V (grey)"), ("superficial.grey_p99", "99th percentile (grey)"),
    ("superficial.share_at_255", "share of pixels at grey 255"), ("superficial.share_above_241", "share above grey 241"),
    ("superficial.grey_black_share", "share of black pixels, picture"), ("superficial.ridge_gap_rel", "grey beside a ridge / V"),
    ("superficial.zone_mean_rel", "zone core: mean / V"), ("superficial.zone_sd_rel", "zone core: SD / V"), ("superficial.zone_black_share", "zone core: share of black pixels"),
    ("superficial.zone_p95_rel", "zone core: 95th percentile / V"), ("superficial.zone_skewness", "zone core: skewness"), ("superficial.zone_acf_x1", "zone core: autocorrelation at 1 px along rows"), ("superficial.zone_acf_y1", "the same across rows"),
    ("superficial.zone_bright_share_at_0.15", "zone core: share of pixels from 0.15 V"), ("superficial.zone_hot_per_1000_at_0.15", "zone core: single hot pixels from 0.15 V, per 1000"),
    ("superficial.zone_hot_per_1000_at_0.1", "the same from 0.10 V"), ("superficial.zone_hot_per_1000_at_0.25", "the same from 0.25 V"),
    ("superficial.ring_mean_rel", "zone ring: mean / V"), ("superficial.ring_sd_rel", "zone ring: SD / V"), ("superficial.ring_black_share", "zone ring: share of black pixels"),
    ("superficial.wide_grain_cv", "grain of wide vessels, CV"), ("superficial.ridge_beading_cv", "beading of capillary ridges, CV"),
    ("superficial.ridge_brightness_rel", "capillary ridges / V"), ("superficial.ridge_brightness_p10_rel", "dimmest tenth of ridges / V"),
    ("superficial.wide_fwhm_um", "wide vessels: width at half height (um)"), ("superficial.wide_edge_10_90_um", "wide vessels: edge 10 to 90 % (um)"), ("superficial.ridge_fwhm_um", "capillary ridges: width at half height (um)"),
    ("superficial.grey_p50_rel", "median grey / V"), ("superficial.density", "vessel density, fixed rule"), ("superficial.skeleton_mm_per_mm2", "skeleton (mm/mm2)"), ("superficial.zone_area_mm2", "zone area (mm2)"),
    ("superficial.lines_rows_events", "line events along rows, per picture"), ("superficial.lines_cols_events", "line events along columns, per picture"), ("superficial.rows_variance_share", "share of the variance in whole rows"),
    ("deep.grey_p99", "deep: 99th percentile (grey)"), ("deep.grey_black_share", "deep: share of black pixels, picture"), ("deep.ridge_gap_rel", "deep: grey beside a ridge / V"),
    ("deep.zone_mean_rel", "deep: zone core mean / V"), ("deep.zone_sd_rel", "deep: zone core SD / V"), ("deep.zone_black_share", "deep: zone core share of black pixels"), ("deep.zone_p95_rel", "deep: zone core 95th percentile / V"), ("deep.zone_acf_x1", "deep: zone core autocorrelation at 1 px"),
    ("deep.ring_mean_rel", "deep: zone ring mean / V"), ("deep.ring_sd_rel", "deep: zone ring SD / V"),
    ("deep.pair_copy_of_wide_vessels", "deep: copy of wide superficial vessels"), ("deep.pair_deep_on_wide", "deep: grey on wide superficial vessels"), ("deep.pair_deep_beside_wide", "deep: grey beside them"), ("deep.pair_correlation", "deep: correlation with the superficial slab"),
    ("deep.ridge_brightness_rel", "deep: capillary ridges / V"), ("deep.ridge_beading_cv", "deep: beading of ridges, CV"), ("deep.grey_p50_rel", "deep: median grey / V"), ("deep.density", "deep: vessel density"), ("deep.skeleton_mm_per_mm2", "deep: skeleton (mm/mm2)"), ("deep.zone_area_mm2", "deep: zone area (mm2)"),
    ("all.zone_mean_rel", "both: zone core mean / V"), ("all.ridge_brightness_rel", "both: capillary ridges / V"), ("all.grey_p50_rel", "both: median grey / V"), ("all.density", "both: vessel density"), ("all.skeleton_mm_per_mm2", "both: skeleton (mm/mm2)"),
]  # fmt: skip


def number(x) -> str:
    if x is None:
        return "-"
    return f"{x:.0f}" if abs(x) >= 100 else (f"{x:.1f}" if abs(x) >= 10 else (f"{x:.3f}" if abs(x) >= 0.01 else f"{x:.4f}"))


def calibration(device: str, keys: list[str]) -> None:
    data = json.loads((HERE / "out" / f"calibration_{device}.json").read_text())["final"]
    print("| statistic | real: median [quartiles] (n) | rendered, every capillary: median [quartiles] | miss in real SD | rendered, after the loss | miss in real SD |")
    print("|---|---|---|---|---|---|")
    for key, title in ROWS:
        if keys and key not in keys:
            continue
        cells = [title]
        entry = data["forms"]["all"].get(key)
        if entry is None:
            continue
        real = entry.get("real")
        cells.append(f"{number(real['median'])} [{number(real['q25'])}, {number(real['q75'])}] ({real['n']})" if real else "-")
        for form in ("all", "loss"):
            e = data["forms"][form][key]
            r = e["rendered"]
            cells.append(f"{number(r['median'])} [{number(r['q25'])}, {number(r['q75'])}]" if r.get("n") else "-")
            cells.append(f"{e['miss_in_real_sd']:+.1f}" if "miss_in_real_sd" in e and abs(e["miss_in_real_sd"]) < 1e6 else "-")
        print("| " + " | ".join(cells) + " |")


def numbers() -> None:
    for path in sorted((HERE / "out").glob("calibration_*.json")):
        data = json.loads(path.read_text())
        print(f"\n{data['device']}: loss {data.get('loss', {}).get('loss_number')}")
        if "floor" in data:
            start, found = data["floor"]["start"], data["floor"]["found"]
            for key in found:
                if start.get(key) != found[key]:
                    print(f"  {key}: {start.get(key)} -> {found[key]}")


REPRODUCE_ROWS = [
    ("superficial.V", "plateau V (grey)"), ("superficial.ridge_brightness_rel", "capillary ridges / V"), ("superficial.ridge_brightness_p10_rel", "dimmest tenth of ridges / V"),
    ("superficial.ridge_beading_cv", "beading, CV"), ("superficial.wide_grain_cv", "grain of wide vessels, CV"), ("superficial.grey_p50_rel", "median grey / V"),
    ("superficial.density", "density"), ("superficial.skeleton_mm_per_mm2", "skeleton (mm/mm2)"), ("superficial.ridge_gap_rel", "grey beside a ridge / V"),
    ("superficial.wide_fwhm_um", "wide vessels at half height (um)"), ("superficial.ridge_fwhm_um", "ridge at half height (um)"),
    ("deep.grey_p99", "deep: 99th percentile (grey)"), ("deep.ridge_brightness_rel", "deep: capillary ridges / V"), ("deep.density", "deep: density"), ("deep.skeleton_mm_per_mm2", "deep: skeleton (mm/mm2)"),
    ("deep.pair_deep_on_wide", "deep: grey on wide superficial vessels"), ("deep.pair_deep_beside_wide", "deep: grey beside them"),
]  # fmt: skip


def reproduce(devices: list[str]) -> None:
    data = json.loads((HERE / "out" / "reproduce_experiments.json").read_text())
    for key, entry in data.items():
        device, net = key.split("/")
        if devices and device not in devices:
            continue
        raw = "judging_raw_all" in entry
        print(f"\n**{device}, {net}** (stored: `{entry['stored_label']}`; pixels that differ from the stored pictures of seeds 1 and 2: {entry['experiment_pixels_that_differ_from_the_stored_pictures']} of {entry.get('experiment_pixels_compared', '-')})\n")
        head = ["statistic", "experiment, stored (seeds 1, 2)", "this renderer, mode experiment (seeds 1, 2)", "SD between seeds (4 seeds)", "difference in SD", "mode judging, every capillary: mean (SD)"]
        if raw:
            head += ["judging, network as written, every capillary", f"after the loss ({entry['judging_raw_loss_number']:.3g})"]
        print("| " + " | ".join(head) + " |")
        print("|" + "---|" * len(head))
        for stat, title in REPRODUCE_ROWS:
            if stat not in entry["experiment"]:
                continue
            stored = entry["stored"].get(stat)
            mine = entry["experiment"][stat]["mean"]
            sd = entry["seeds"][stat]["sd"]
            cells = [title, number(stored), number(mine), number(sd), (f"{(mine - stored) / sd:+.2f}" if stored is not None and sd else "-"), f"{number(entry['judging_all'][stat]['mean'])} ({number(entry['judging_all'][stat]['sd'])})" if stat in entry["judging_all"] else "-"]
            if raw:
                cells += [number(entry["judging_raw_all"][stat]["mean"]) if stat in entry["judging_raw_all"] else "-", number(entry["judging_raw_loss"][stat]["mean"]) if stat in entry["judging_raw_loss"] else "-"]
            print("| " + " | ".join(cells) + " |")


def regions() -> None:
    data = json.loads((HERE / "out" / "angiovue_regions.json").read_text())
    keys = [("skeleton_mm_per_mm2", "skeleton (mm/mm2)"), ("density", "density"), ("grey_p50", "median grey"), ("ridge_gap_rel", "grey beside a ridge / V"), ("ridge_brightness_rel", "ridges / V"), ("grey_black_share", "black share")]
    print("| set | regions | " + " | ".join(t for _, t in keys) + " |")
    print("|---|---|" + "---|" * len(keys))
    for title, groups in data.items():
        for group, t in groups.items():
            print(f"| {title} | {group} (n = {t['skeleton_mm_per_mm2']['n']}) | " + " | ".join(f"{number(t[k]['median'])} [{number(t[k]['q25'])}, {number(t[k]['q75'])}]" if t[k].get("n") else "-" for k, _ in keys) + " |")


if __name__ == "__main__":
    if sys.argv[1] == "calibration":
        calibration(sys.argv[2], sys.argv[3:])
    elif sys.argv[1] == "reproduce":
        reproduce(sys.argv[2:])
    elif sys.argv[1] == "regions":
        regions()
    else:
        numbers()
