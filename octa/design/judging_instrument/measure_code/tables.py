"""From the measured pictures (work/measured/*.jsonl) to the tables: real against both prototypes.

    python -I tables.py            -> work/tables/main.json, work/tables/*.md

For every device and slab that has real pictures, and every quantity: the real median with quartiles
and the number of pictures; for each prototype the median over the pictures of each family of
networks (stand-in, mesh, units, growth: nominal acquisition, all seeds), and over the three
capillary designs together (median of the three family medians).

Scale of a difference: the robust SD of the real pictures (IQR / 1.349). A rendered value is "near"
if it lies within 2 of these SDs of the real median or within 10 % of it.
Which is nearer: the prototype with the smaller distance (in real SDs) on the designs' networks;
"tie" if the two distances differ by less than half an SD or both values are near and within 5 %
of the real median of each other; "neither is near" if neither is near.
Rates of line events are means per picture; their scale is the standard error of the difference of
the two means, and a miss of a rate is the instrument's (the network plants no lines).
Cause of a miss, per prototype, from the four families of networks: "network" if the family nearest
to the real value is near (this instrument can show it, given another network); "instrument" if the
families differ among themselves by less than half the miss (no network helps); "both" otherwise.
The texts are a first reading; measure.md adds what the lumen series and the phantoms say.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WORK = HERE.parent / "work"
MEASURED = WORK / "measured"
OUT = WORK / "tables"
FAMILIES = ("standin", "mesh", "units", "growth")
DESIGNS = ("mesh", "units", "growth")

# key, label, unit, digits, item of the task, slabs it is shown for (None: all), depends on the network by construction
Q = [
    ("V", "plateau of wide vessels V", "grey", 0, 2, ("superficial",), False),
    ("grey_p50", "median grey level", "grey", 0, 1, None, True),
    ("grey_p50_rel", "median grey / V", "", 3, 1, None, True),
    ("grey_p05_rel", "5th percentile / V", "", 3, 1, None, True),
    ("grey_p25_rel", "25th percentile / V", "", 3, 1, None, True),
    ("grey_p75_rel", "75th percentile / V", "", 3, 1, None, True),
    ("grey_p95_rel", "95th percentile / V", "", 3, 1, None, True),
    ("grey_p99", "99th percentile", "grey", 0, 1, None, True),
    ("grey_black_share", "share of black pixels (grey 0)", "", 3, 1, None, True),
    ("grey_saturated_share", "share of saturated pixels (grey 255)", "", 4, 1, None, False),
    ("zone_mean_rel", "avascular zone: mean / V", "", 3, 1, None, False),
    ("zone_sd_rel", "avascular zone: SD / V", "", 3, 1, None, False),
    ("zone_black_share", "avascular zone: share of black pixels", "", 3, 1, None, False),
    ("wide_fwhm_um", "wide vessels: apparent width at half height (median of pieces)", "um", 1, 2, ("superficial",), True),
    ("wide_edge_10_90_um", "wide vessels: edge, 10 to 90 %", "um", 1, 2, ("superficial",), False),
    ("wide_grain_cv", "wide vessels: grain along the centre line, CV", "", 3, 2, ("superficial",), False),
    ("wide_grain_r1", "wide vessels: grain, autocorrelation at 1 px along the vessel", "", 2, 2, ("superficial",), False),
    ("wide_grain_r2", "wide vessels: grain, autocorrelation at 2 px", "", 2, 2, ("superficial",), False),
    ("ridge_brightness_rel", "capillary ridges: brightness / V (median)", "", 3, 3, None, True),
    ("ridge_brightness_p10_rel", "capillary ridges: brightness / V, dimmest tenth", "", 3, 3, None, True),
    ("ridge_brightness_p90_rel", "capillary ridges: brightness / V, brightest tenth", "", 3, 3, None, True),
    ("ridge_fwhm_um", "capillary ridges: width at half height", "um", 1, 3, None, False),
    ("ridge_fwhm_p10_um", "capillary ridges: width, narrowest tenth", "um", 1, 3, None, False),
    ("ridge_derivative_um", "capillary ridges: width between steepest points", "um", 1, 3, None, False),
    ("ridge_mo_width_um", "capillary ridges: width read as Mo 2016 (enlarged picture, derivative rule), median", "um", 1, 3, None, False),
    ("ridge_mo_width_p05_um", "capillary ridges: width read as Mo 2016, 5th percentile of a picture", "um", 1, 3, None, False),
    ("ridge_mo_width_min_um", "capillary ridges: width read as Mo 2016, smallest of a picture", "um", 1, 3, None, False),
    ("ridge_contrast", "capillary ridges: (ridge - gap) / ridge", "", 3, 3, None, True),
    ("ridge_gap_rel", "gap beside a ridge / V", "", 3, 3, None, True),
    ("ridge_beading_cv", "capillary ridges: beading, CV along the course", "", 3, 3, None, False),
    ("ridge_beading_r1", "capillary ridges: beading, autocorrelation at 1 px", "", 2, 3, None, False),
    ("acf_x1", "whole picture: autocorrelation at 1 px along rows", "", 3, 4, None, True),
    ("acf_x2", "whole picture: autocorrelation at 2 px along rows", "", 3, 4, None, True),
    ("acf_x3", "whole picture: autocorrelation at 3 px along rows", "", 3, 4, None, True),
    ("acf_y1", "whole picture: autocorrelation at 1 px along columns", "", 3, 4, None, True),
    ("acf_y2", "whole picture: autocorrelation at 2 px along columns", "", 3, 4, None, True),
    ("acf_y3", "whole picture: autocorrelation at 3 px along columns", "", 3, 4, None, True),
    ("zone_acf_x1", "background (zone): autocorrelation at 1 px along rows", "", 2, 4, None, False),
    ("zone_acf_x2", "background (zone): autocorrelation at 2 px along rows", "", 2, 4, None, False),
    ("zone_acf_x3", "background (zone): autocorrelation at 3 px along rows", "", 2, 4, None, False),
    ("zone_acf_y1", "background (zone): autocorrelation at 1 px along columns", "", 2, 4, None, False),
    ("zone_acf_y2", "background (zone): autocorrelation at 2 px along columns", "", 2, 4, None, False),
    ("zone_acf_y3", "background (zone): autocorrelation at 3 px along columns", "", 2, 4, None, False),
    ("spectrum_low", "power spectrum: share below 10 cycles/mm", "", 3, 4, None, True),
    ("spectrum_mid", "power spectrum: share from 10 to 25 cycles/mm", "", 3, 4, None, True),
    ("spectrum_high", "power spectrum: share above 25 cycles/mm", "", 3, 4, None, True),
    ("spectrum_centroid_cyc_per_mm", "power spectrum: centroid", "cycles/mm", 1, 4, None, True),
    ("spectrum_rows_over_columns_high", "power at high frequency: across rows / along rows", "", 2, 4, None, False),
    ("rows_variance_share", "share of variance in whole rows", "", 4, 4, None, False),
    ("cols_variance_share", "share of variance in whole columns", "", 4, 4, None, False),
    ("pair_correlation", "correlation with the superficial slab (outside the zone)", "", 3, 5, ("deep", "deep_raw", "all", "retina"), True),
    ("pair_copy_of_wide_vessels", "copy of wide superficial vessels / their own contrast", "", 3, 5, ("deep", "deep_raw"), False),
    ("lines_rows_events", "line events along rows per picture (mean)", "", 2, 6, None, False),
    ("lines_cols_events", "line events along columns per picture (mean)", "", 2, 6, None, False),
    ("lines_rows_bright", "bright lines along rows per picture (mean)", "", 2, 6, None, False),
    ("lines_rows_breaks", "breaks between rows per picture (mean)", "", 2, 6, None, False),
    ("density", "vessel density (fixed rule)", "", 3, 7, None, True),
    ("skeleton_mm_per_mm2", "skeleton length per area (fixed rule)", "mm/mm2", 1, 7, None, True),
    ("gap_distance_mean_um", "distance of background pixels to the nearest vessel, mean", "um", 1, 7, None, True),
    ("gap_distance_p90_um", "the same, 90th percentile", "um", 1, 7, None, True),
    ("zone_area_mm2", "area of the avascular zone (fixed rule)", "mm2", 3, 7, None, True),
    ("zone_inscribed_radius_um", "inscribed radius of the avascular zone", "um", 0, 7, None, True),
    ("ridge_mm_per_mm2", "length of capillary ridges per area", "mm/mm2", 1, 7, None, True),
]
MEANS = {"lines_rows_events", "lines_cols_events", "lines_rows_bright", "lines_rows_breaks"}  # rates: mean over pictures, not median

# device -> slab of the real pictures -> (slab of the physics renderings, slab of the export renderings)
PAIRS = {
    "angiovue_3mm": {"superficial": ("superficial", "superficial"), "deep": ("deep", "deep"), "all": ("all", "all"), "superficial_region": ("superficial_region", "superficial_region")},
    "angiovue_regions": {"superficial": ("superficial_region", "superficial_region")},
    "angiovue_6mm_hd": {"superficial": ("superficial", "superficial"), "deep_raw": ("deep_raw", "deep_raw")},
    "triton_3mm": {"superficial": ("superficial", "superficial"), "deep": ("deep", "deep")},
    "triton_6mm": {"superficial": ("superficial", "superficial"), "deep": ("deep", "deep")},
    "plex_3mm": {"superficial": ("superficial", "superficial"), "deep": ("deep", "deep"), "retina": ("retina", "all")},
    "plex_6mm": {"superficial": ("superficial", "superficial"), "deep": ("deep", "deep"), "retina": ("all", "all")},
}
RENDERED_DEVICE = {"angiovue_regions": "angiovue_3mm"}  # real cut-outs are compared with cut-outs of the 3 mm renderings
NAMES = {
    "angiovue_3mm": "Optovue AngioVue 3 mm (real: ROSE-1)", "angiovue_regions": "Optovue AngioVue 3 mm, cut-outs of 91 x 91 px (real: Giarratano et al.)", "angiovue_6mm_hd": "Optovue AngioVue HD 6 mm (real: Edmond controls)",
    "triton_3mm": "Topcon Triton 3 mm (real: OCTAGON)", "triton_6mm": "Topcon Triton 6 mm (real: OCTAGON)",
    "plex_3mm": "Zeiss PLEX Elite 3 mm (real: AROMA, scans graded Good)", "plex_6mm": "Zeiss PLEX Elite 6 mm (real: AROMA, scans graded Good)",
}  # fmt: skip
SLAB_NAMES = {"superficial": "superficial", "deep": "deep, with the device's removal of projections", "deep_raw": "deep, projections not removed", "all": "both complexes", "retina": "whole retina", "superficial_region": "superficial, cut-outs of 91 x 91 px of the same pictures"}


def load(path: Path) -> list[dict]:
    rows = []
    if path.exists():
        for line in path.read_text().splitlines():
            r = json.loads(line)
            low = sum(r.get(k, 0.0) for k in r if k.startswith("spectrum_band_") and float(k.split("_")[3]) <= 10.0)
            mid = sum(r.get(k, 0.0) for k in r if k.startswith("spectrum_band_") and 10.0 < float(k.split("_")[3]) <= 25.0)
            high = sum(r.get(k, 0.0) for k in r if k.startswith("spectrum_band_") and float(k.split("_")[3]) > 25.0)
            r.update({"spectrum_low": low, "spectrum_mid": mid, "spectrum_high": high})
            rows.append(r)
    return rows


def values(rows: list[dict], key: str) -> np.ndarray:
    out = []
    for r in rows:
        v = r.get(key)
        if isinstance(v, bool):
            v = float(v)
        if v is not None and isinstance(v, (int, float)) and np.isfinite(v):
            out.append(float(v))
    return np.array(out)


def centre(v: np.ndarray, key: str) -> float:
    if v.size == 0:
        return float("nan")
    return float(v.mean()) if key in MEANS else float(np.median(v))


def summary(rows: list[dict], key: str) -> dict:
    v = values(rows, key)
    if v.size == 0:
        return {"n": 0}
    q25, q75 = np.percentile(v, [25, 75])
    spread = float((q75 - q25) / 1.349)
    if key in MEANS or spread == 0:
        spread = float(v.std())
    return {"n": int(v.size), "median": centre(v, key), "q25": float(q25), "q75": float(q75), "sd": spread, "min": float(v.min()), "max": float(v.max())}


def real_rows(device: str) -> list[dict]:
    rows = load(MEASURED / f"real__{device}.jsonl")
    if device.startswith("plex"):
        rows = [r for r in rows if r.get("quality") == "Good"]
    return rows


def near(value: float, real: dict) -> bool:
    if not np.isfinite(value) or real.get("n", 0) == 0:
        return False
    diff = abs(value - real["median"])
    return bool(diff <= 2.0 * real["sd"] or diff <= 0.10 * abs(real["median"]))


def distance(value: float, real: dict) -> float:
    if not np.isfinite(value) or real.get("n", 0) == 0:
        return float("nan")
    scale = max(real["sd"], 0.05 * abs(real["median"]), 1e-9)
    return float((value - real["median"]) / scale)


def rate_entry(rows: list[dict], key: str, real: dict, by_family: dict) -> dict:
    """A rate per picture (line events): mean over all pictures of the three designs; the scale of a
    difference is the standard error of the difference of the two means (real: SD / sqrt(n); rendered:
    as a count, sqrt(mean / n)), not the spread between pictures."""
    v = values([r for r in rows if r.get("design") in DESIGNS], key)
    if v.size == 0 or real.get("n", 0) == 0:
        return {"designs": float("nan"), "by_family": by_family, "distance_in_real_sd": float("nan"), "near": False, "cause": "not measured"}
    mean = float(v.mean())
    se = float(np.sqrt((max(mean, 1.0 / v.size) / v.size) + real["sd"] ** 2 / real["n"]))
    z = (mean - real["median"]) / se
    entry = {"designs": mean, "by_family": by_family, "distance_in_real_sd": float(z), "near": bool(abs(z) <= 2.0), "pictures": int(v.size), "standard_error_of_the_difference": se}
    entry["cause"] = "no miss" if entry["near"] else "instrument"
    entry["spread_between_families"] = float(max(f["value"] for f in by_family.values() if f["n"]) - min(f["value"] for f in by_family.values() if f["n"]))
    return entry


def prototype_entry(rows: list[dict], key: str, real: dict) -> dict:
    by_family = {}
    for family in FAMILIES:
        chosen = [r for r in rows if r.get("design") == family]
        v = values(chosen, key)
        by_family[family] = {"value": centre(v, key), "n": int(v.size)}
    if key in MEANS:
        return rate_entry(rows, key, real, by_family)
    designs = [by_family[f]["value"] for f in DESIGNS if by_family[f]["n"]]
    pooled = float(np.median(designs)) if designs else float("nan")
    entry = {"designs": pooled, "by_family": by_family, "distance_in_real_sd": distance(pooled, real), "near": near(pooled, real)}
    have = [by_family[f]["value"] for f in FAMILIES if by_family[f]["n"]]
    if have and real.get("n", 0) and np.isfinite(pooled):
        miss = abs(pooled - real["median"])
        best = min(have, key=lambda x: abs(x - real["median"]))
        spread = max(have) - min(have)
        if entry["near"]:
            entry["cause"] = "no miss"
        elif near(best, real):
            entry["cause"] = "network"
        elif spread < 0.5 * miss:
            entry["cause"] = "instrument"
        else:
            entry["cause"] = "both"
        entry["spread_between_families"] = float(spread)
    else:
        entry["cause"] = "not measured"
    return entry


def build() -> dict:
    rendered = {proto: [r for r in load(MEASURED / f"nominal__{proto}.jsonl") if r.get("variant") == "asis"] for proto in ("physics", "export")}
    out = {}
    for device, slabs in PAIRS.items():
        real_all = real_rows(device)
        out[device] = {"name": NAMES[device], "slabs": {}}
        for slab, (physics_slab, export_slab) in slabs.items():
            real = [r for r in real_all if r["slab"] == slab]
            if not real:
                continue
            shown = RENDERED_DEVICE.get(device, device)
            chosen = {"physics": [r for r in rendered["physics"] if r["device"] == shown and r["slab"] == physics_slab], "export": [r for r in rendered["export"] if r["device"] == shown and r["slab"] == export_slab]}
            table = []
            for key, label, unit, digits, item, only, by_network in Q:
                if only is not None and slab not in only:
                    continue
                real_summary = summary(real, key)
                if real_summary["n"] == 0:
                    continue
                row = {"key": key, "quantity": label, "unit": unit, "digits": digits, "item": item, "depends_on_network_by_construction": by_network, "real": real_summary}
                for proto in ("physics", "export"):
                    row[proto] = prototype_entry(chosen[proto], key, real_summary)
                dp, de = row["physics"]["distance_in_real_sd"], row["export"]["distance_in_real_sd"]
                vp, ve = row["physics"]["designs"], row["export"]["designs"]
                if not np.isfinite(dp) and not np.isfinite(de):
                    row["nearer"] = "not measured"
                elif not np.isfinite(dp) or not np.isfinite(de):
                    only_one = "export" if np.isfinite(de) else "physics"
                    row["nearer"] = only_one if row[only_one]["near"] else "neither is near"
                elif not row["physics"]["near"] and not row["export"]["near"]:
                    row["nearer"] = "neither is near"
                elif abs(abs(dp) - abs(de)) < 0.5 or (row["physics"]["near"] and row["export"]["near"] and abs(vp - ve) <= 0.05 * abs(real_summary["median"])):
                    row["nearer"] = "tie"
                else:
                    row["nearer"] = "physics" if abs(dp) < abs(de) else "export"
                table.append(row)
            out[device]["slabs"][slab] = {"name": SLAB_NAMES[slab], "real_pictures": len(real), "physics_slab": physics_slab, "export_slab": export_slab, "physics_pictures": len(chosen["physics"]), "export_pictures": len(chosen["export"]), "rows": table}
    return out


def fmt(value: float, digits: int) -> str:
    if value is None or not np.isfinite(value):
        return "-"
    return f"{value:.{digits}f}"


# rows of the printed tables: (label, unit, keys); several keys are printed in one row, separated by " / "
PRINTED = [
    (1, "median grey level", "grey", ["grey_p50"]),
    (1, "median grey / V", "", ["grey_p50_rel"]),
    (1, "grey / V at the 5th / 25th / 75th / 95th percentile", "", ["grey_p05_rel", "grey_p25_rel", "grey_p75_rel", "grey_p95_rel"]),
    (1, "99th percentile", "grey", ["grey_p99"]),
    (1, "share of black pixels / of saturated pixels", "", ["grey_black_share", "grey_saturated_share"]),
    (1, "avascular zone: mean / SD over V", "", ["zone_mean_rel", "zone_sd_rel"]),
    (1, "avascular zone: share of black pixels", "", ["zone_black_share"]),
    (2, "wide vessels: plateau V", "grey", ["V"]),
    (2, "wide vessels: apparent width at half height", "um", ["wide_fwhm_um"]),
    (2, "wide vessels: edge, 10 to 90 %", "um", ["wide_edge_10_90_um"]),
    (2, "wide vessels: grain along the centre line, CV", "", ["wide_grain_cv"]),
    (2, "wide vessels: grain, autocorrelation at 1 / 2 px along the vessel", "", ["wide_grain_r1", "wide_grain_r2"]),
    (3, "capillary ridges: brightness / V", "", ["ridge_brightness_rel"]),
    (3, "capillary ridges: brightness / V, dimmest / brightest tenth", "", ["ridge_brightness_p10_rel", "ridge_brightness_p90_rel"]),
    (3, "capillary ridges: width at half height, median / narrowest tenth", "um", ["ridge_fwhm_um", "ridge_fwhm_p10_um"]),
    (3, "capillary ridges: width between steepest points; read as Mo 2016: median / 5th percentile / smallest", "um", ["ridge_derivative_um", "ridge_mo_width_um", "ridge_mo_width_p05_um", "ridge_mo_width_min_um"]),
    (3, "capillary ridges: (ridge - gap) / ridge", "", ["ridge_contrast"]),
    (3, "gap beside a ridge / V", "", ["ridge_gap_rel"]),
    (3, "capillary ridges: beading, CV along the course / autocorrelation at 1 px", "", ["ridge_beading_cv", "ridge_beading_r1"]),
    (4, "whole picture: autocorrelation along rows at 1 / 2 / 3 px", "", ["acf_x1", "acf_x2", "acf_x3"]),
    (4, "whole picture: autocorrelation along columns at 1 / 2 / 3 px", "", ["acf_y1", "acf_y2", "acf_y3"]),
    (4, "background (zone): autocorrelation along rows at 1 / 2 / 3 px", "", ["zone_acf_x1", "zone_acf_x2", "zone_acf_x3"]),
    (4, "background (zone): autocorrelation along columns at 1 / 2 / 3 px", "", ["zone_acf_y1", "zone_acf_y2", "zone_acf_y3"]),
    (4, "power spectrum: share below 10 / 10 to 25 / above 25 cycles/mm", "", ["spectrum_low", "spectrum_mid", "spectrum_high"]),
    (4, "power spectrum: centroid", "cycles/mm", ["spectrum_centroid_cyc_per_mm"]),
    (4, "power at high frequency: across rows / along rows", "", ["spectrum_rows_over_columns_high"]),
    (4, "share of variance in whole rows / whole columns", "", ["rows_variance_share", "cols_variance_share"]),
    (5, "correlation with the superficial slab (outside the zone)", "", ["pair_correlation"]),
    (5, "copy of wide superficial vessels / their own contrast", "", ["pair_copy_of_wide_vessels"]),
    (6, "line events per picture along rows / along columns", "", ["lines_rows_events", "lines_cols_events"]),
    (6, "along rows: bright lines / breaks per picture", "", ["lines_rows_bright", "lines_rows_breaks"]),
    (7, "vessel density (fixed rule)", "", ["density"]),
    (7, "skeleton length per area (fixed rule)", "mm/mm2", ["skeleton_mm_per_mm2"]),
    (7, "distance of background pixels to the nearest vessel: mean / 90th percentile", "um", ["gap_distance_mean_um", "gap_distance_p90_um"]),
    (7, "avascular zone: area (fixed rule)", "mm2", ["zone_area_mm2"]),
    (7, "avascular zone: inscribed radius", "um", ["zone_inscribed_radius_um"]),
    (7, "length of capillary ridges per area", "mm/mm2", ["ridge_mm_per_mm2"]),
]


def joined(values: list[float], digits: list[int]) -> str:
    return " / ".join(fmt(v, d) for v, d in zip(values, digits))


def printed_row(rows: dict, label: str, unit: str, keys: list[str]) -> list[str] | None:
    """One line of a printed table from the measured rows of its keys."""
    have = [k for k in keys if k in rows]
    if not have:
        return None
    digits = [rows[k]["digits"] for k in have]
    real = [rows[k]["real"] for k in have]
    cells = [label + (f" ({unit})" if unit else "")]
    if len(have) == 1:
        r = real[0]
        cells.append(f"{fmt(r['median'], digits[0])} ({fmt(r['q25'], digits[0])} to {fmt(r['q75'], digits[0])}), {r['n']}")
    else:
        cells.append(joined([r["median"] for r in real], digits) + f", {real[0]['n']}")
    causes, distances, nears = [], {}, {}
    for proto in ("physics", "export"):
        entries = [rows[k][proto] for k in have]
        if len(have) == 1:
            fam = entries[0]["by_family"]
            cells.append(f"{fmt(entries[0]['designs'], digits[0])} [{fmt(fam['mesh']['value'], digits[0])}, {fmt(fam['units']['value'], digits[0])}, {fmt(fam['growth']['value'], digits[0])}]; {fmt(fam['standin']['value'], digits[0])}")
        else:
            cells.append(joined([e["designs"] for e in entries], digits) + "; " + joined([e["by_family"]["standin"]["value"] for e in entries], digits))
        d = [abs(e["distance_in_real_sd"]) for e in entries if np.isfinite(e["distance_in_real_sd"])]
        distances[proto] = float(np.mean(d)) if d else float("nan")
        nears[proto] = bool(d) and all(e["near"] for e in entries if np.isfinite(e["distance_in_real_sd"]))
        worst = max(entries, key=lambda e: abs(e["distance_in_real_sd"]) if np.isfinite(e["distance_in_real_sd"]) else -1.0)
        if not d:
            causes.append(f"{proto}: not measured")
        elif not nears[proto]:
            causes.append(f"{proto}: {worst['cause']} ({worst['distance_in_real_sd']:+.1f} SD)")
    dp, de = distances["physics"], distances["export"]
    if not np.isfinite(dp) and not np.isfinite(de):
        nearer = "not measured"
    elif not np.isfinite(dp) or not np.isfinite(de):
        one = "export" if np.isfinite(de) else "physics"
        nearer = one if nears[one] else "neither is near"
    elif not nears["physics"] and not nears["export"]:
        nearer = "neither is near"
    elif abs(dp - de) < 0.5 or (nears["physics"] and nears["export"] and abs(dp - de) < 1.0):
        nearer = "tie"
    else:
        nearer = "physics" if dp < de else "export"
    cells.append(nearer)
    cells.append("; ".join(causes) if causes else "-")
    return cells


def markdown(tables: dict) -> str:
    lines = []
    for device, entry in tables.items():
        for slab, t in entry["slabs"].items():
            lines.append(f"\n### {entry['name']}: {t['name']}\n")
            note = ""
            if t["physics_slab"] != slab or t["export_slab"] != slab:
                note = f" Rendered slabs: physics `{t['physics_slab']}`, export `{t['export_slab']}`."
            lines.append(f"Real pictures: {t['real_pictures']}. Rendered pictures: physics {t['physics_pictures']}, export {t['export_pictures']}.{note}\n")
            lines.append("| item | quantity | real: median (quartiles), n | physics: designs [mesh, units, growth]; stand-in | export: designs [mesh, units, growth]; stand-in | nearer | miss: instrument or network (distance of the designs' value in real SDs) |")
            lines.append("|---|---|---|---|---|---|---|")
            rows = {r["key"]: r for r in t["rows"]}
            for item, label, unit, keys in PRINTED:
                cells = printed_row(rows, label, unit, keys)
                if cells is not None:
                    lines.append(f"| {item} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def verdict_rows(tables: dict) -> list[dict]:
    """The printed rows as records (for the summary that is handed back)."""
    out = []
    for device, entry in tables.items():
        for slab, t in entry["slabs"].items():
            rows = {r["key"]: r for r in t["rows"]}
            for item, label, unit, keys in PRINTED:
                cells = printed_row(rows, label, unit, keys)
                if cells is not None:
                    out.append({"item": item, "device_and_slab": f"{entry['name']}: {t['name']}", "quantity": cells[0], "real": cells[1], "physics": cells[2], "export": cells[3], "nearer": cells[4], "cause_of_miss": cells[5], "keys": keys, "device": device, "slab": slab})
    return out


def network_against_instrument(tables: dict) -> dict:
    """Item 7: for the quantities that depend on network and instrument together, how far the choice of
    prototype and the choice of network move the value, in SDs of the real pictures."""
    out = {}
    keys = ("density", "skeleton_mm_per_mm2", "gap_distance_mean_um", "zone_area_mm2", "ridge_mm_per_mm2", "grey_p50_rel", "ridge_brightness_rel")
    for device, entry in tables.items():
        for slab, t in entry["slabs"].items():
            for row in t["rows"]:
                if row["key"] not in keys:
                    continue
                real = row["real"]
                scale = max(real["sd"], 1e-9)
                p = {f: row["physics"]["by_family"][f]["value"] for f in DESIGNS}
                e = {f: row["export"]["by_family"][f]["value"] for f in DESIGNS}
                if not all(np.isfinite(list(p.values()) + list(e.values()))):
                    continue
                by_instrument = float(np.mean([abs(p[f] - e[f]) for f in DESIGNS]) / scale)
                by_network = float(0.5 * ((max(p.values()) - min(p.values())) + (max(e.values()) - min(e.values()))) / scale)
                out.setdefault(device, {}).setdefault(slab, {})[row["key"]] = {
                    "quantity": row["quantity"], "real_median": real["median"], "real_sd": real["sd"], "real_n": real["n"],
                    "physics": p, "export": e, "moved_by_instrument_in_real_sd": by_instrument, "moved_by_network_in_real_sd": by_network,
                    "moves_more": "instrument" if by_instrument > 1.25 * by_network else "network" if by_network > 1.25 * by_instrument else "about equal",
                }  # fmt: skip
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    tables = build()
    (OUT / "main.json").write_text(json.dumps(tables, indent=1, default=float) + "\n")
    (OUT / "main.md").write_text(markdown(tables))
    (OUT / "verdict_rows.json").write_text(json.dumps(verdict_rows(tables), indent=1, default=float) + "\n")
    both = network_against_instrument(tables)
    (OUT / "network_against_instrument.json").write_text(json.dumps(both, indent=1, default=float) + "\n")
    counts = {}
    for device, entry in tables.items():
        for slab, t in entry["slabs"].items():
            for row in t["rows"]:
                counts.setdefault(row["nearer"], 0)
                counts[row["nearer"]] += 1
    print("rows by verdict:", counts)
