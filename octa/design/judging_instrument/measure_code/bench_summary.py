"""The bench results of both prototypes beside the published numbers.

    python -I bench_summary.py   -> work/tables/bench.json, work/tables/bench.md

Mo 2016 measured 273 vessel segments whose lumens (adaptive optics) ran from 3.6 to 38.7 um with a
mean of 14.2 um and an SD of 6.3 um. A model whose widening depends on the lumen has to be averaged
over lumens like these before its mean is compared with Mo's +5.7 um: here over a gamma distribution
with that mean and SD, cut at 3.6 and 38.7 um. The slope of the widening on the lumen is the
regression slope under the same weights; with 273 segments and an SD of 3.2 um Mo would have seen a
slope beyond about 0.06 um per um (two standard errors: 2 x 3.2 / (6.3 x sqrt(273))).
"""
from __future__ import annotations

import json
from math import gamma as gamma_function
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WORK = HERE.parent / "work"
OUT = WORK / "tables"
MO_MEAN, MO_SD, MO_LO, MO_HI = 14.2, 6.3, 3.6, 38.7
NAMES = {"physics": "thin volume", "export": "export"}


def mo_weights(lumens: np.ndarray) -> np.ndarray:
    k = (MO_MEAN / MO_SD) ** 2
    theta = MO_SD**2 / MO_MEAN
    w = lumens ** (k - 1) * np.exp(-lumens / theta) / (gamma_function(k) * theta**k)
    w[(lumens < MO_LO) | (lumens > MO_HI)] = 0.0
    return w / w.sum()


def as_mo_sample(rows: list[dict], key: str = "widening_derivative_um") -> dict:
    """Mean, slope and spread of the widening over lumens distributed as in Mo's sample."""
    lumen = np.array([r["lumen_um"] for r in rows], dtype=float)
    widening = np.array([r[key] for r in rows], dtype=float)
    grid = np.arange(MO_LO, MO_HI + 1e-9, 0.1)
    w = mo_weights(grid)
    y = np.interp(grid, lumen, widening)
    mean = float(np.sum(w * y))
    mean_lumen = float(np.sum(w * grid))
    var_lumen = float(np.sum(w * (grid - mean_lumen) ** 2))
    slope = float(np.sum(w * (grid - mean_lumen) * (y - mean)) / var_lumen)
    sd_between = float(np.sqrt(np.sum(w * (y - mean) ** 2)))
    out = {"widening_mean_um": mean, "widening_slope_um_per_um": slope, "widening_sd_from_lumen_um": sd_between, "apparent_mean_um": mean_lumen + mean, "apparent_at_3p6_um": float(MO_LO + y[0]), "widening_at_3p6_um": float(y[0]), "widening_at_14p2_um": float(np.interp(14.2, lumen, widening)), "widening_at_38p7_um": float(y[-1])}
    if "derivative_um_sd" in rows[0]:
        within = np.interp(grid, lumen, np.array([r["derivative_um_sd"] for r in rows], dtype=float))
        out["widening_sd_um"] = float(np.sqrt(sd_between**2 + np.sum(w * within**2)))
        out["smallest_piece_um"] = float(min(r["derivative_um_min"] for r in rows))
    return out


def build() -> dict:
    out: dict = {"mo_2016": {"published": {"widening_mean_um": 5.7, "widening_sd_um": 3.2, "lumen_mean_um": MO_MEAN, "lumen_sd_um": MO_SD, "lumen_range_um": [MO_LO, MO_HI], "apparent_mean_um": 19.9, "apparent_sd_um": 5.9, "apparent_range_um": [11, 42], "segments": 273, "slope_that_273_segments_would_show_um_per_um": 0.06}}}
    bench = {p: json.loads((WORK / f"bench_{p}.json").read_text()) for p in ("physics", "export") if (WORK / f"bench_{p}.json").exists()}
    for proto, data in bench.items():
        if "mo" in data:
            entry = {}
            for name, part in data["mo"].items():
                if isinstance(part, dict) and "rows" in part:
                    entry[name] = as_mo_sample(part["rows"])
                    entry[name]["by_lumen"] = {str(r["lumen_um"]): round(r["widening_derivative_um"], 2) for r in part["rows"]}
                    entry[name]["fwhm_by_lumen"] = {str(r["lumen_um"]): round(r["fwhm_um"], 2) for r in part["rows"]}
            out["mo_2016"][proto] = entry
        for test in ("su", "yao", "gao", "flow", "lumen"):
            if test in data:
                out.setdefault(test, {})[proto] = data[test]
        if "grid" in data:
            rows = []
            for r in data["grid"]["rows"]:
                row = {"beam_fwhm_um": r["beam_fwhm_um"], "overlap_b": r["overlap_b"], "axial_fwhm_um": r.get("axial_fwhm_um"), "capillary_reading_over_plateau": r["capillary_reading_over_plateau"], "capillary_fwhm_um": r["capillary_fwhm_um"]}
                for reading in ("picture", "enlarged"):
                    row[f"clean_{reading}"] = r[reading]
                if "noisy_pieces_enlarged" in r:
                    noisy = r["noisy_pieces_enlarged"]
                    lum = np.array([float(k) for k in noisy["widening_by_lumen_um"]])
                    wid = np.array(list(noisy["widening_by_lumen_um"].values()))
                    pseudo = [{"lumen_um": a, "widening_derivative_um": b} for a, b in zip(lum, wid)]
                    row["noisy_as_mo"] = {**as_mo_sample(pseudo), "sd_within_a_lumen_um": noisy["sd_within_a_lumen_um"], "smallest_piece_width_um": noisy["smallest_piece_width_um"]}
                rows.append(row)
            out.setdefault("grid", {})[proto] = rows
    return out


def f(value, digits=2) -> str:
    return "-" if value is None or not np.isfinite(value) else f"{value:.{digits}f}"


def markdown(data: dict) -> str:
    lines = ["### 5.2 Mo 2016: width between the steepest points minus the lumen (AngioVue 3 mm preset)\n"]
    lines.append("| prototype | picture and reading | mean over lumens like Mo's (um) | slope (um per um of lumen) | at 3.6 um | at 14.2 um | at 38.7 um | SD (um) | smallest piece (um) |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    lines.append("| published | 273 segments in 15 eyes, enlarged export, pieces of about 100 um | 5.7 | none found (under about 0.06 would pass) | | | | 3.2 | 11 |")
    for proto in ("physics", "export"):
        for name, e in data["mo_2016"].get(proto, {}).items():
            lines.append(f"| {NAMES[proto]} | {name.replace('_', ' ')} | {f(e['widening_mean_um'])} | {f(e['widening_slope_um_per_um'], 3)} | {f(e['widening_at_3p6_um'], 1)} | {f(e['widening_at_14p2_um'], 1)} | {f(e['widening_at_38p7_um'], 1)} | {f(e.get('widening_sd_um', e['widening_sd_from_lumen_um']))} | {f(e.get('smallest_piece_um', e['apparent_at_3p6_um']), 1)} |")
    if "su" in data:
        lines.append("\n### 5.3 Su 2016: channels 8, 12, 24, 32 um wide against 64 um; plateau against sampling step\n")
        lines.append("| prototype | variant | 8 um | 12 um | 24 um | 32 um | plateau at 17.4 um step | at 23.0 um step |")
        lines.append("|---|---|---|---|---|---|---|---|")
        lines.append("| published | chip, AngioVue | 0.768 | 0.837 | 0.934 | 0.945 | 0.892 | 0.838 |")
        for proto, su in data["su"].items():
            for name, e in su.items():
                if isinstance(e, dict) and "relative_to_64um_at_11.5" in e:
                    rel = e["relative_to_64um_at_11.5"]
                    plateau = e["plateau_64um_by_step_relative"]
                    lines.append(f"| {NAMES[proto]} | {name} | {f(rel['8'], 3)} | {f(rel['12'], 3)} | {f(rel['24'], 3)} | {f(rel['32'], 3)} | {f(plateau['17.4'], 3)} | {f(plateau['23.0'], 3)} |")
    if "yao" in data:
        lines.append("\n### 5.4 Yao 2021 (PLEX Elite preset): Otsu width minus lumen, lumens 30 to 75 um\n")
        lines.append("| prototype | sampling | picture | all (um) | below 45 um | 45 um and more | at half height (30 / 45 / 75 um) |")
        lines.append("|---|---|---|---|---|---|---|")
        lines.append("| published | 10 um | | 4.7 | 4.7 | 4.6 | |")
        lines.append("| published | 18 um | | 4.2 | 6.1 | 2.7 | |")
        for proto, yao in data["yao"].items():
            for label in ("10um_sampling_3mm", "18um_sampling_9mm"):
                for row in yao.get(label, []):
                    half = row["half_height_widening_um"]
                    lines.append(f"| {NAMES[proto]} | {label.split('_')[0]} | {row['picture']} | {f(row['otsu_widening_all_um'], 1)} | {f(row['otsu_widening_below_45_um'], 1)} | {f(row['otsu_widening_from_45_um'], 1)} | {f(half['30.0'], 1)} / {f(half['45.0'], 1)} / {f(half['75.0'], 1)} |")
    if "gao" in data:
        lines.append("\n### 5.5 Gao 2016: background of a slab without vessels against signal strength S (relative to S = 1067)\n")
        lines.append("| prototype | slab | mean at S = 767 / 917 / 992 / 1142 / 1217 | SD over mean at 917 / 1067 / 1217 | mean over plateau at 1067 |")
        lines.append("|---|---|---|---|---|")
        lines.append("| published | inner retina, raw decorrelation | 0.19 / 0.59 / 0.80 / 1.20 / 1.41 | 0.59 / 0.39 / 0.31 | 0.057 |")
        for proto, gao in data["gao"].items():
            for slab in ("all", "retina"):
                if slab not in gao:
                    continue
                e = gao[slab]
                rel, cv = e["zone_mean_relative"], e["zone_sd_over_mean"]
                lines.append(f"| {NAMES[proto]} | {slab}, in the pit | " + " / ".join(f(rel[s]) for s in ("767", "917", "992", "1142", "1217")) + " | " + " / ".join(f(cv[s]) for s in ("917", "1067", "1217")) + f" | {f(e['values']['1067']['zone_mean'], 3)} |")
                rel, cv = e["outside_mean_relative"], e["outside_sd_over_mean"]
                lines.append(f"| {NAMES[proto]} | {slab}, outside the pit | " + " / ".join(f(rel[s]) for s in ("767", "917", "992", "1142", "1217")) + " | " + " / ".join(f(cv[s]) for s in ("917", "1067", "1217")) + f" | {f(e['values']['1067']['outside_mean'], 3)} |")
    if "flow" in data:
        lines.append("\n### 5.6 Flow response: a straight vessel at several speeds, brightness over the same vessel without a speed\n")
        speeds = None
        for proto, flow in data["flow"].items():
            speeds = flow["speeds_mm_s"][1:]
        lines.append("| prototype | setting | preset, lumen | " + " | ".join(f"{s:g} mm/s" for s in speeds) + " |")
        lines.append("|---|---|---|" + "---|" * len(speeds))
        for proto, flow in data["flow"].items():
            for label, table in flow.items():
                if not isinstance(table, dict):
                    continue
                for name, e in table.items():
                    lines.append(f"| {NAMES[proto]} | {label.split(' (')[0]} | {name.replace('_lumen_', ', ').replace('um', ' um')} | " + " | ".join(f(v) for v in e["brightness_relative_to_no_speed"][1:]) + " |")
    if "lumen" in data:
        lines.append("\n### 5.7 Brightness of a lone straight vessel against its lumen (noise-free, ridge reading over plateau)\n")
        some = next(iter(data["lumen"].values()))
        lumens = some["lumens_um"]
        lines.append("| prototype | preset | bed | " + " | ".join(f"{d:g}" for d in lumens) + " | width at half height of 5 / 8 um |")
        lines.append("|---|---|---|" + "---|" * (len(lumens) + 1))
        for proto, lum in data["lumen"].items():
            for preset, beds in lum.items():
                if not isinstance(beds, dict):
                    continue
                for bed, e in beds.items():
                    width = e["picture_fwhm_um"]
                    lines.append(f"| {NAMES[proto]} | {preset} | {bed} | " + " | ".join(f(v) for v in e["picture_ridge_reading_over_plateau"]) + f" | {f(width[lumens.index(5.0)], 1)} / {f(width[lumens.index(8.0)], 1)} |")
    if "grid" in data:
        lines.append("\n### 5.8 Grid of the overlap constant B, the beam and the axial gate (AngioVue 3 mm preset otherwise unchanged)\n")
        lines.append("| prototype | beam FWHM (um) | axial gate (um) | B | lone capillary of 5 / 6 / 7 / 8 um over plateau | noisy pieces read as Mo: mean widening over Mo's lumens | slope | at 3.6 um | at 14.2 um | smallest piece |")
        lines.append("|---|---|---|---|---|---|---|---|---|---|")
        for proto, rows in data["grid"].items():
            for r in rows:
                cap = r["capillary_reading_over_plateau"]
                n = r.get("noisy_as_mo")
                tail = " | - | - | - | - | - |" if n is None else f" | {f(n['widening_mean_um'])} | {f(n['widening_slope_um_per_um'], 3)} | {f(n['widening_at_3p6_um'], 1)} | {f(n['widening_at_14p2_um'], 1)} | {f(n['smallest_piece_width_um'], 1)} |"
                gate = r.get("axial_fwhm_um")
                lines.append(f"| {NAMES[proto]} | {r['beam_fwhm_um']:g} | {'none' if gate is None else format(gate, 'g')} | {r['overlap_b']:g} | " + " / ".join(f(cap[k]) for k in ("5.0", "6.0", "7.0", "8.0")) + tail)
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    data = build()
    (OUT / "bench.json").write_text(json.dumps(data, indent=1, default=float) + "\n")
    (OUT / "bench.md").write_text(markdown(data))
    print((OUT / "bench.md").read_text())
