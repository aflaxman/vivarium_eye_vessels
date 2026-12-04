"""Assemble measured.json and the tables of design.md from the measurements of the build.

    python build_measured.py BUILD_DIR REAL_MEASURES.json ROSE_LABELS.json AROMA_GRADES.json OUT.json TABLE.md

A verdict compares a rendered value with the real one: "meets" within the tolerance of the
row (relative to the real value, or an absolute floor), "near" within twice that, else "misses".
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

MATCH = {
    "angiovue_3mm": {"superficial": "angiovue_3mm_superficial_rose", "deep_complex": "angiovue_3mm_deep_rose", "all": "angiovue_3mm_both_rose", "pair": "angiovue_3mm_rose_deep_vs_superficial", "real": "ROSE-1 (39 eyes; device's removal)"},
    "angiovue_6mm_hd": {"superficial": "angiovue_6mm_superficial_edmond", "deep_complex": "angiovue_6mm_deep_edmond", "pair": "angiovue_6mm_edmond_deep_vs_superficial", "real": "controls of Yildiz 2025 (80 eyes; no removal)"},
    "triton_3mm": {"superficial": "triton_3mm_superficial_octagon", "deep_complex": "triton_3mm_deep_octagon", "pair": "triton_3mm_octagon_deep_vs_superficial", "real": "OCTAGON healthy (36 eyes)"},
    "triton_6mm": {"superficial": "triton_6mm_superficial_octagon", "deep_complex": "triton_6mm_deep_octagon", "pair": "triton_6mm_octagon_deep_vs_superficial", "real": "OCTAGON healthy (36 eyes)"},
    "plex_3mm": {"superficial": "plex_3mm_superficial_aroma", "deep_complex": "plex_3mm_deep_aroma", "retina": "plex_3mm_retina_aroma", "pair": "plex_3mm_aroma_deep_vs_superficial", "real": "AROMA (137 scans, ARI export)"},
    "plex_6mm": {"superficial": "plex_6mm_superficial_aroma", "deep_complex": "plex_6mm_deep_aroma", "pair": "plex_6mm_aroma_deep_vs_superficial", "real": "AROMA (144 scans, ARI export)"},
}
NAMES = {"angiovue_3mm": "AngioVue 3 mm", "angiovue_6mm_hd": "AngioVue HD 6 mm", "triton_3mm": "Triton 3 mm", "triton_6mm": "Triton 6 mm", "plex_3mm": "PLEX 3 mm", "plex_6mm": "PLEX 6 mm"}
SLAB_NAMES = {"superficial": "superficial", "deep_complex": "deep", "all": "all beds", "retina": "retina"}
QUANTITIES = [
    ("plateau.plateau", "grey of wide vessels (plateau)"),
    ("plateau.spread", "spread of grey inside wide vessels"),
    ("background.mean", "background in the avascular zone, mean grey"),
    ("background.sd", "background in the avascular zone, SD grey"),
    ("background_rel.mean", "background mean / plateau"),
    ("background_rel.sd", "background SD / plateau"),
    ("background.zero_share", "share of black pixels in the zone"),
    ("background.acf_x1", "grain of the background: autocorrelation at 1 px along rows"),
    ("background.acf_y1", "autocorrelation at 1 px along columns"),
    ("background.acf_x2", "autocorrelation at 2 px along rows"),
    ("background.row_share", "share of background variance carried by whole rows"),
    ("grey.p05", "grey level, 5th percentile"),
    ("grey.p25", "25th percentile"),
    ("grey.p50", "median"),
    ("grey.p75", "75th percentile"),
    ("grey.p95", "95th percentile"),
    ("grey.p99", "99th percentile"),
    ("grey.zero_share", "share of black pixels"),
    ("grey.white_share", "share of white pixels"),
    ("ridges.thin_fwhm_median", "width at half height of thin vessels, median (um)"),
    ("ridges.thin_fwhm_p10", "width at half height of thin vessels, 10th percentile (um)"),
    ("ridges.fwhm_min", "smallest width at half height in a picture (um)"),
    ("ridges.thin_derivative_median", "width of thin vessels by the derivative rule (um)"),
    ("ridges.thin_peak_rel_median", "peak of thin vessels / plateau"),
    ("ridges.wide_edge_20_80_median", "edge of wide vessels, 20 to 80 % (um)"),
    ("lines.rows.events", "line events along rows per picture (mean)"),
    ("lines.cols.events", "line events along columns per picture (mean)"),
    ("spectrum.high_over_low", "radial spectrum: power above 0.3 over power 0.05 to 0.2 cycles per px"),
    ("spectrum.anisotropy", "spectrum: rows against columns at high frequency"),
]
SYMBOL = {"meets": "=", "near": "~", "misses": "x", "not measured": "?"}


def pick(summary: dict, key: str, mean: bool = False) -> float | None:
    entry = summary.get(key)
    if entry is None:
        return None
    return round(entry["mean" if mean else "median"], 4)


def verdict(real: float | None, sim: float | None, tolerance: float, absolute: float = 0.0) -> str:
    if real is None or sim is None or real != real or sim != sim:
        return "not measured"
    gap = abs(real - sim)
    if gap <= max(tolerance * abs(real), absolute):
        return "meets"
    if gap <= 2.0 * max(tolerance * abs(real), absolute):
        return "near"
    return "misses"


def fmt(value: float | None, digits: int = 3) -> str:
    if value is None or value != value:
        return "-"
    if float(value).is_integer():
        return f"{value:.0f}"
    if abs(value) >= 100:
        return f"{value:.0f}"
    if abs(value) >= 10:
        return f"{value:.1f}"
    if abs(value) >= 1:
        return f"{value:.2f}" if digits >= 3 else f"{value:.1f}"
    return f"{value:.{digits}f}".rstrip("0").rstrip(".") if value else "0"


def main() -> None:
    build = Path(sys.argv[1])
    real = json.loads(Path(sys.argv[2]).read_text())
    rose = json.loads(Path(sys.argv[3]).read_text())
    grades = json.loads(Path(sys.argv[4]).read_text())
    load = lambda name: json.loads((build / name).read_text()) if (build / name).exists() else {}
    sim, tests, peaks, grain = load("sim_measures.json"), load("tests.json"), load("peak_by_width.json"), load("vessel_grain.json")
    motion, label_stats, lumen = load("motion_lines.json"), load("label_stats.json"), load("lumen_experiment.json")
    raw_widening = load("widening_raw.json")  # the widening test with the smoothing of the export off

    rows: list[dict] = []

    def add(quantity: str, device: str, r, s, tol: float, absolute: float = 0.0, note: str = "") -> dict:
        row = {"quantity": quantity, "device": device, "real": r, "rendered": s, "tolerance": {"relative": tol, "absolute": absolute}, "verdict": verdict(r, s, tol, absolute)}
        if note:
            row["note"] = note
        rows.append(row)
        return row

    out = {
        "how": "the same code (proto/measure.py) on real exports of a device and on renderings of the stand-in networks with its preset; medians over pictures unless said",
        "verdict_rule": "meets: within the tolerance of the row (relative to the real value, or the absolute floor); near: within twice that; misses: beyond",
        "devices": {},
    }
    for preset, match in MATCH.items():
        block = {"real_pictures": match["real"], "slabs": {}}
        for slab in ("superficial", "deep_complex", "all", "retina"):
            if slab not in match or slab not in sim[preset]["sets"]:
                continue
            r, s = real["sets"][match[slab]]["summary"], sim[preset]["sets"][slab]["summary"]
            entries = {}
            for key, label in QUANTITIES:
                use_mean = key.startswith("lines.")
                entries[key] = {"what": label, "real": pick(r, key, use_mean), "rendered": pick(s, key, use_mean)}
                if not use_mean and key in r:
                    entries[key]["real_quartiles"] = [round(r[key]["q25"], 4), round(r[key]["q75"], 4)]
            block["slabs"][slab] = entries
        pair = real["pairs"][match["pair"]]["summary"]
        relation = {"real": {k: {"median": round(v["median"], 3), "quartiles": [round(v["q25"], 3), round(v["q75"], 3)]} for k, v in pair.items() if k != "under_pixels"}}
        for key in ("deep_complex", "deep_complex_no_removal"):
            if key in sim[preset]["pairs"] and sim[preset]["pairs"][key]["pairs"]:
                relation["rendered_" + ("device_removal" if key == "deep_complex" else "no_removal")] = {k: round(v["median"], 3) for k, v in sim[preset]["pairs"][key]["summary"].items() if k != "under_pixels"}
        block["deep_against_superficial"] = relation
        block["width_against_known_lumen_rendered"] = sim[preset]["width_table"]
        block["brightness_against_apparent_width"] = peaks.get(preset)
        block["grain_of_wide_vessels"] = grain.get(preset)
        block["seconds_per_render"] = sim[preset]["seconds_per_render"]
        block["preset"] = sim[preset].get("preset")
        out["devices"][preset] = block

    def slab_value(preset: str, slab: str, key: str, side: str):
        slabs = out["devices"][preset]["slabs"]
        get = lambda where, what: slabs.get(where, {}).get(what, {}).get(side)
        if key in ("zone.mean", "zone.sd"):
            # relative to the brightness of large vessels: the plateau of the superficial slab
            value, plateau = get(slab, "background." + key[5:]), get("superficial", "plateau.plateau")
            return None if value is None or not plateau else round(value / plateau, 4)
        if key == "zone.acf1":
            x, y = get(slab, "background.acf_x1"), get(slab, "background.acf_y1")
            return None if x is None or y is None else round(0.5 * (x + y), 4)
        return get(slab, key)

    # ---------------------------------------------------------------- rows with verdicts
    specs = [
        ("grey of wide vessels (set by the display curve)", "superficial", "plateau.plateau", 0.07, 0.0),
        ("background of the avascular zone / grey of wide superficial vessels, mean", "superficial", "zone.mean", 0.3, 0.01),
        ("background of the avascular zone / grey of wide superficial vessels, mean", "deep_complex", "zone.mean", 0.3, 0.01),
        ("background of the avascular zone / grey of wide superficial vessels, SD", "superficial", "zone.sd", 0.3, 0.01),
        ("background of the avascular zone / grey of wide superficial vessels, SD", "deep_complex", "zone.sd", 0.3, 0.01),
        ("share of black pixels in the zone", "superficial", "background.zero_share", 0.0, 0.1),
        ("share of black pixels in the zone", "deep_complex", "background.zero_share", 0.0, 0.05),
        ("grain of the background: autocorrelation at 1 px (rows and columns)", "deep_complex", "zone.acf1", 0.0, 0.07),
        ("share of background variance in whole rows", "deep_complex", "background.row_share", 0.0, 0.04),
        ("grey level, 5th percentile (pattern-dependent)", "superficial", "grey.p05", 0.0, 8.0),
        ("grey level, median (pattern-dependent)", "superficial", "grey.p50", 0.0, 10.0),
        ("grey level, 95th percentile", "superficial", "grey.p95", 0.0, 12.0),
        ("grey level, 99th percentile", "superficial", "grey.p99", 0.0, 12.0),
        ("width at half height across capillaries, median (um)", "superficial", "ridges.thin_fwhm_median", 0.07, 0.0),
        ("width at half height across capillaries, 10th percentile (um)", "superficial", "ridges.thin_fwhm_p10", 0.07, 0.0),
        ("smallest width at half height in a picture (um)", "superficial", "ridges.fwhm_min", 0.1, 0.0),
        ("width of capillaries by the derivative rule (um)", "superficial", "ridges.thin_derivative_median", 0.1, 0.0),
        ("edge of wide vessels, 20 to 80 % (um)", "superficial", "ridges.wide_edge_20_80_median", 0.12, 0.0),
        ("peak of thin vessels / plateau", "superficial", "ridges.thin_peak_rel_median", 0.12, 0.0),
        ("radial spectrum, high over low frequencies (pattern-dependent)", "superficial", "spectrum.high_over_low", 0.4, 0.0),
        ("spectrum, rows against columns at high frequency", "superficial", "spectrum.anisotropy", 0.25, 0.0),
    ]
    for preset in MATCH:
        for what, slab, key, tol, absolute in specs:
            add(what, f"{NAMES[preset]}, {SLAB_NAMES[slab]}", slab_value(preset, slab, key, "real"), slab_value(preset, slab, key, "rendered"), tol, absolute)
        for cls in ("15-22", "22-30", "30-45", "45-70"):
            entry = peaks.get(preset, {})
            r = (entry.get("real", {}).get(cls) or {}).get("median")
            s = (entry.get("rendered", {}).get(cls) or {}).get("median")
            add(f"brightness / plateau of vessels of apparent width {cls} um", f"{NAMES[preset]}, superficial", None if r is None else round(r, 3), None if s is None else round(s, 3), 0.12)
        g = grain.get(preset, {})
        if g:
            add("grain of wide vessels: SD of grey / plateau", f"{NAMES[preset]}, superficial", round(g["real"]["spread_rel"], 3), round(g["rendered"]["spread_rel"], 3), 0.25)
            add("grain of wide vessels: autocorrelation at 1 px", f"{NAMES[preset]}, superficial", round(g["real"]["lag1"], 3), round(g["rendered"]["lag1"], 3), 0.0, 0.07)
            add("grain of wide vessels: autocorrelation at 2 px", f"{NAMES[preset]}, superficial", round(g["real"]["lag2"], 3), round(g["rendered"]["lag2"], 3), 0.0, 0.07)
        relation = out["devices"][preset]["deep_against_superficial"]
        device = relation.get("rendered_device_removal", {})
        how = "no removal" if preset == "angiovue_6mm_hd" else "device's removal"
        add(f"copy of wide superficial vessels in the deep slab / their own contrast ({how})", NAMES[preset], relation["real"].get("copy_share", {}).get("median"), device.get("copy_share"), 0.2, 0.05)
        add(f"correlation of the deep slab with the superficial outside the zone ({how}; pattern-dependent)", NAMES[preset], relation["real"]["r_outside"]["median"], device.get("r_outside"), 0.0, 0.08, note="depends on what the deep slab holds of its own")
    for preset, entry in motion.items():
        add("line events along rows per picture (16 rendered scans)", f"{NAMES[preset]}, superficial", round(entry["real_row_events_per_picture"], 2), round(entry["rendered_row_events_per_picture"], 2), 0.5, 0.3)
        add("share of pictures with a line event along rows", f"{NAMES[preset]}, superficial", round(entry["real_share_of_pictures_with_row_event"], 2), round(entry["rendered_share_of_pictures_with_row_event"], 2), 0.0, 0.15)
        looks = entry["real_row_event_looks"].get("rows.bright") or {}
        add("bright line events: excess / (plateau - background), median", f"{NAMES[preset]}, superficial", None if not looks else round(looks["excess_rel_median"], 3), None if entry["rendered_row_event_excess_median"] is None else round(entry["rendered_row_event_excess_median"], 3), 0.5, 0.03)

    # ---------------------------------------------------------------- bench tests
    bench: list[dict] = []

    def test(quantity: str, device: str, r, s, tol: float, absolute: float = 0.0, source: str = "") -> None:
        row = add(quantity, device, r, s, tol, absolute, note=source)
        bench.append(row)

    if tests:
        su = tests["su_phantom"]
        for width in ("8", "12", "24", "32"):
            test(f"saturated signal of a channel {width} um wide / 64 um wide", "bench of Su 2016 (AngioVue engine)", round(su["published"][width], 3), round(su["as the device (mean of the two)"][width], 3), 0.0, 0.03, "Su 2016")
        for step in ("17.4", "23.0"):
            test(f"plateau at a sampling step of {step} um / at 11.5 um", "bench of Su 2016", round(su["plateau_by_step_published"][step], 3), round(su["plateau_by_step"][step], 3), 0.0, 0.04, "Su 2016")
        wide = tests["widening"]
        test("apparent minus true width, derivative rule on the picture, lumens 3.6 to 38.7 um: mean (um)", "AngioVue 3 mm, straight vessels", 5.7, round(wide["with noise"]["derivative_rule_mean"], 2), 0.0, 1.0, "Mo 2016")
        test("the same: SD (um)", "AngioVue 3 mm, straight vessels", 3.2, round(wide["with noise"]["derivative_rule_sd"], 2), 0.0, 1.0, "Mo 2016")
        test("the same without noise: mean (um)", "AngioVue 3 mm, straight vessels", 5.7, round(wide["without noise"]["derivative_rule_mean"], 2), 0.0, 1.0, "Mo 2016")
        test("smallest apparent width, derivative rule (um)", "AngioVue 3 mm, straight vessels", 11.0, round(wide["with noise"]["smallest_apparent_derivative_um"], 1), 0.1, 0.0, "Mo 2016")
        if raw_widening:
            raw = raw_widening["no export smoothing, with noise"]
            test("apparent minus true width with the smoothing of the export off: mean (um)", "AngioVue 3 mm, straight vessels", 5.7, round(raw["derivative_rule_mean"], 2), 0.0, 1.0, "Mo 2016")
            test("apparent minus true width with the smoothing of the export off: SD (um)", "AngioVue 3 mm, straight vessels", 3.2, round(raw["derivative_rule_sd"], 2), 0.0, 1.0, "Mo 2016")
            test("smallest apparent width with the smoothing of the export off (um)", "AngioVue 3 mm, straight vessels", 11.0, round(raw["smallest_apparent_derivative_um"], 1), 0.1, 0.0, "Mo 2016")
        test("smallest width at half height (um)", "AngioVue 3 mm, straight vessels", 11.0, round(wide["with noise"]["smallest_apparent_half_height_um"], 1), 0.1, 0.0, "Mo 2016 (their rule is the derivative)")
        test("Otsu width minus lumen, vessels of 40 to 70 um (um)", "PLEX 3 mm (10 um sampling)", 4.7, round(wide["plex_3mm_otsu_minus_lumen"]["mean"], 2), 0.0, 1.0, "Yao 2021")
        test("Otsu width minus lumen, vessels of 40 to 70 um (um)", "PLEX 6 mm (12 um sampling; published at 18 um)", 4.2, round(wide["plex_6mm_otsu_minus_lumen"]["mean"], 2), 0.0, 1.0, "Yao 2021")
        for row in tests["background_law"]["rows"]:
            if row["S"] != 1067.0:
                test(f"background of the zone at S = {row['S']:.0f} / at 1067", "AngioVue, retina slab", round(row["gao_mean_rel"], 3), round(row["mean_rel"], 3), 0.0, 0.08, "Gao 2016")
        for row in tests["background_law"]["rows"]:
            if row["S"] in (917.0, 1067.0, 1217.0):
                test(f"SD / mean of that background at S = {row['S']:.0f}", "AngioVue, retina slab", round(row["gao_sd_over_mean"], 3), round(row["sd_over_mean"], 3), 0.0, 0.08, "Gao 2016")
    out["rows"] = rows
    out["bench_tests"] = tests
    out["motion_lines"] = motion
    out["motion_grades_aroma"] = grades
    out["label_policies_real"] = rose
    out["labels_on_standin"] = label_stats
    out["lumen_experiment"] = lumen
    out["widening_without_export_smoothing"] = raw_widening
    Path(sys.argv[5]).write_text(json.dumps(out, indent=1, default=float))

    # ---------------------------------------------------------------- tables for design.md
    by = {(r["quantity"], r["device"]): r for r in rows}

    def cell(quantity: str, device: str) -> str:
        r = by.get((quantity, device))
        if r is None or (r["real"] is None and r["rendered"] is None):
            return "-"
        return f"{fmt(r['real'])} / {fmt(r['rendered'])} {SYMBOL[r['verdict']]}"

    zone_mean, zone_sd = "background of the avascular zone / grey of wide superficial vessels, mean", "background of the avascular zone / grey of wide superficial vessels, SD"
    how_removed = lambda p: "no removal" if p == "angiovue_6mm_hd" else "device's removal"
    copy = lambda p: f"copy of wide superficial vessels in the deep slab / their own contrast ({how_removed(p)})"
    corr = lambda p: f"correlation of the deep slab with the superficial outside the zone ({how_removed(p)}; pattern-dependent)"
    width = "brightness / plateau of vessels of apparent width {} um"
    table_rows = [
        ("grey of wide vessels (fitted by the display)", "grey of wide vessels (set by the display curve)", "superficial"),
        ("zone background / grey of wide vessels: mean, superficial", zone_mean, "superficial"),
        ("the same, deep slab", zone_mean, "deep"),
        ("zone background / grey of wide vessels: SD, superficial", zone_sd, "superficial"),
        ("the same, deep slab", zone_sd, "deep"),
        ("background grain: autocorrelation at 1 px, deep", "grain of the background: autocorrelation at 1 px (rows and columns)", "deep"),
        ("grey level, median (pattern)", "grey level, median (pattern-dependent)", "superficial"),
        ("capillary width at half height, median (um)", "width at half height across capillaries, median (um)", "superficial"),
        ("edge of wide vessels, 20 to 80 % (um)", "edge of wide vessels, 20 to 80 % (um)", "superficial"),
        ("peak of thin vessels / plateau", "peak of thin vessels / plateau", "superficial"),
        ("brightness / plateau at apparent width 22-30 um", width.format("22-30"), "superficial"),
        ("vessel grain: SD / plateau", "grain of wide vessels: SD of grey / plateau", "superficial"),
        ("vessel grain: autocorrelation at 1 px", "grain of wide vessels: autocorrelation at 1 px", "superficial"),
        ("copy of wide superficial vessels in the deep slab / own contrast", copy, None),
        ("deep with superficial: correlation outside the zone (pattern)", corr, None),
        ("line events along rows per picture (16 scans)", "line events along rows per picture (16 rendered scans)", "superficial"),
        ("spectrum: rows against columns, high frequency", "spectrum, rows against columns at high frequency", "superficial"),
    ]
    six_only = {0, 2, 4, 7, 8, 10, 11, 13}

    def table(presets: tuple[str, ...], keep: set[int] | None) -> list[str]:
        out_lines = ["| Quantity | " + " | ".join(NAMES[p] for p in presets) + " |", "|---|" + "---|" * len(presets)]
        last = ""
        for index, (label, quantity, slab) in enumerate(table_rows):
            full = label if not label.startswith("the same") else None
            if keep is not None and index not in keep:
                if full:
                    last = label
                continue
            if full is None and keep is not None and (index - 1) not in keep:
                label = last.rsplit(",", 1)[0] + label[len("the same"):]  # the row it refers to is not in this table
            if full:
                last = label
            cells = [cell(quantity(p) if callable(quantity) else quantity, NAMES[p] + (f", {slab}" if slab else "")) for p in presets]
            if not all(c == "-" for c in cells):
                out_lines.append(f"| {label} | " + " | ".join(cells) + " |")
        return out_lines

    lines = ["**3 mm.** Real / rendered; = meets, ~ near, x misses (tolerances in `measured.json`).", ""] + table(("angiovue_3mm", "triton_3mm", "plex_3mm"), None)
    lines += ["", "**6 mm** (predicted: only the scan pattern and the items of section 3 differ from 3 mm).", ""] + table(("angiovue_6mm_hd", "triton_6mm", "plex_6mm"), six_only)

    def worst(items: list[dict]) -> str:
        order = ["meets", "near", "misses", "not measured"]
        return max((r["verdict"] for r in items), key=order.index)

    def joined(items: list[dict], side: str) -> str:
        return " / ".join(fmt(r[side]) for r in items)

    lines += ["", "**Bench tests against published numbers.**", "", "| Test | Published | Rendered | Verdict |", "|---|---|---|---|"]
    if tests:
        su_rows = [r for r in bench if r["quantity"].startswith("saturated signal")]
        step_rows = [r for r in bench if r["quantity"].startswith("plateau at a sampling step")]
        gao_mean = [r for r in bench if r["quantity"].startswith("background of the zone at S")]
        gao_sd = [r for r in bench if r["quantity"].startswith("SD / mean of that background")]
        find = lambda text: next(r for r in bench if r["quantity"].startswith(text))
        yao = [r for r in bench if r["quantity"].startswith("Otsu width")]
        mo_mean, mo_sd = find("apparent minus true width"), find("the same: SD")
        lines.append(f"| Su 2016: channels 8 / 12 / 24 / 32 um wide relative to 64 um | {joined(su_rows, 'real')} | {joined(su_rows, 'rendered')} | {worst(su_rows)} |")
        lines.append(f"| Su 2016: plateau at steps of 17.4 / 23 um relative to 11.5 um | {joined(step_rows, 'real')} | {joined(step_rows, 'rendered')} | {worst(step_rows)} |")
        lines.append(f"| Mo 2016: apparent minus true width, mean (SD), um | {fmt(mo_mean['real'])} ({fmt(mo_sd['real'])}) | {fmt(mo_mean['rendered'])} ({fmt(mo_sd['rendered'])}) | {worst([mo_mean, mo_sd])} |")
        small = find("smallest apparent width, derivative rule")
        lines.append(f"| Mo 2016: smallest apparent width (um) | {fmt(small['real'])} | {fmt(small['rendered'])} | {small['verdict']} |")
        if raw_widening:
            a, b, c = find("apparent minus true width with the smoothing of the export off: mean"), find("apparent minus true width with the smoothing of the export off: SD"), find("smallest apparent width with the smoothing")
            lines.append(f"| the same two with the smoothing of the export off | {fmt(a['real'])} ({fmt(b['real'])}); {fmt(c['real'])} | {fmt(a['rendered'])} ({fmt(b['rendered'])}); {fmt(c['rendered'])} | {worst([a, b, c])} |")
        lines.append(f"| Yao 2021: Otsu width minus lumen, PLEX 3 mm / 6 mm (um) | {joined(yao, 'real')} | {joined(yao, 'rendered')} | {worst(yao)} |")
        lines.append(f"| Gao 2016: zone background at S = {' / '.join(r['quantity'].split('S = ')[1].split(' ')[0] for r in gao_mean)} relative to 1067 | {joined(gao_mean, 'real')} | {joined(gao_mean, 'rendered')} | {worst(gao_mean)} |")
        lines.append(f"| Gao 2016: SD / mean of that background at S = 917 / 1067 / 1217 | {joined(gao_sd, 'real')} | {joined(gao_sd, 'rendered')} | {worst(gao_sd)} |")
        empty = tests["empty_slab"]
        quiet = all(e["signal_max"] == 0 and e["line_events"] == 0 for device in empty.values() for e in device.values())
        greys = " / ".join(f"{empty[n]['superficial']['grey_mean']:.0f}" for n in ("angiovue_3mm", "triton_3mm", "plex_3mm"))
        lines.append(f"| Slab without vessels: signal and line events; mean grey of three presets | none | {'none' if quiet else 'some'}; {greys} | {'meets' if quiet else 'misses'} |")
        clean = tests["clean_field"]
        same = all(e["picture_equals_noise_free_signal"] and not (e["label_replica_pixels"] or e["label_motion_pixels"] or e["label_blink_pixels"] or e["events"]) for device in clean.values() for e in device.values())
        lines.append(f"| Field without artifacts: picture equals the noise-free signal, artifact labels empty | yes | {'yes' if same else 'no'} | {'meets' if same else 'misses'} |")
        det = tests["determinism"]
        ok = det["same_seed_same_pictures"] and det["other_seed_other_pictures"] and det["network_unchanged"]
        lines.append(f"| Same seed, same pictures; other seed, others; network untouched | yes | {'yes' if ok else 'no'} | {'meets' if ok else 'misses'} |")
        if label_stats:
            lines.append(f"| Label \"visible\" against the noise-free signal (Dice) | 1 | {label_stats['visible_dice_with_signal_above_threshold']:.2f} | - |")
    Path(sys.argv[6]).write_text("\n".join(lines) + "\n")
    counts = {v: sum(r["verdict"] == v for r in rows) for v in ("meets", "near", "misses", "not measured")}
    print(len(rows), "rows", counts)


if __name__ == "__main__":
    main()
