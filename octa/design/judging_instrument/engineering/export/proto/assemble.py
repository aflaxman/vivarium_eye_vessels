"""measured.json and the table of design.md: real pictures beside renderings, quantity by quantity.

    python -I assemble.py OUT_JSON OUT_TABLE_MD

Verdict of a quantity (median over the renderings against the real pictures of the device):
  meets   inside the quartiles of the real pictures
  near    outside them, but within 1.5 interquartile ranges of a quartile (where single real pictures
          still lie) or within a tenth of the real median
  misses  otherwise;   not measured: one side is missing
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fit_show

WORK = Path(__file__).resolve().parent.parent / "work"

# label: (description, depends on the pattern of the network)
ROWS = [
    ("V", "brightness of large vessels V (grey levels)", False),
    ("zone.mean", "background in the avascular zone: mean (grey levels)", False),
    ("zone.sd", "background in the avascular zone: SD (grey levels)", False),
    ("zone.mean_over_V", "background in the avascular zone: mean over V", False),
    ("zone.sd_over_V", "background in the avascular zone: SD over V", False),
    ("zone.share_0", "background: share of pixels at grey level 0", False),
    ("zone.p99", "background: 99th percentile (grey levels)", False),
    ("zone.skew", "background: skewness", False),
    ("grey.p05", "grey levels of the picture: 5th percentile", True),
    ("grey.p25", "grey levels: 25th percentile", True),
    ("grey.p50", "grey levels: median", True),
    ("grey.p75", "grey levels: 75th percentile", True),
    ("grey.p95", "grey levels: 95th percentile", True),
    ("grey.p99", "grey levels: 99th percentile", True),
    ("grey.share_0", "grey levels: share at 0", True),
    ("grey.share_255", "grey levels: share at 255", False),
    ("vessel.share_255", "large vessels: share of pixels at 255", False),
    ("width.thin_p10", "width at half height, thin vessels: 10th percentile (um)", False),
    ("width.thin_median", "width at half height, thin vessels (capillaries): median (um)", False),
    ("width.thin_steepest", "width between steepest points, thin vessels: median (um)", False),
    ("width.wide_edge", "edge of wide vessels: rise from 20 to 80 % (um)", False),
    ("width.thin_p90", "width at half height, thin vessels: 90th percentile (um)", True),
    ("width.thin_peak_p10", "brightness over V among thin vessels: 10th percentile", False),
    ("width.thin_peak_p90", "brightness over V among thin vessels: 90th percentile", True),
    ("peak.14-18", "brightness over V of vessels 14 to 18 um wide in the picture", False),
    ("peak.18-22", "brightness over V, apparent width 18 to 22 um", True),
    ("peak.22-26", "brightness over V, apparent width 22 to 26 um", True),
    ("peak.26-32", "brightness over V, apparent width 26 to 32 um", True),
    ("peak.32-40", "brightness over V, apparent width 32 to 40 um", False),
    ("peak.40-50", "brightness over V, apparent width 40 to 50 um", False),
    ("zone.acf_x1", "grain of the background: autocorrelation at 1 pixel along x", False),
    ("zone.acf_y1", "grain of the background: autocorrelation at 1 pixel along y", False),
    ("zone.acf_x2", "grain of the background: autocorrelation at 2 pixels along x", False),
    ("zone.acf_y2", "grain of the background: autocorrelation at 2 pixels along y", False),
    ("zone.acf_d1", "grain of the background: autocorrelation at 1 pixel diagonally", False),
    ("vessel.cv", "grain on large vessels: coefficient of variation", False),
    ("vessel.acf_x1", "grain on large vessels: autocorrelation at 1 pixel along x", False),
    ("vessel.acf_y1", "grain on large vessels: autocorrelation at 1 pixel along y", False),
    ("spectrum.share_above_0.25", "radial spectrum: share of power above 0.25 cycles per pixel", True),
    ("rows.jitter", "line to line: spread of row means over mean grey level", True),
    ("columns.jitter", "line to line: spread of column means over mean grey level", True),
    ("rows.dependence", "rows: slope of row offset removal (0: none, -0.5: PLEX)", False),
    ("rows.neighbour_corr", "correlation of neighbouring rows: median", True),
    ("surround.far_mean_over_V", "between vessels, far from large ones: mean over V", True),
    ("surround.far_p10_over_V", "between vessels: 10th percentile over V", True),
    ("surround.far_share_0", "between vessels: share of pixels at 0", True),
]
PAIR_ROWS = [
    ("pearson", "correlation of the slab with the superficial slab (Pearson)", True),
    ("contrast", "replica of large superficial vessels: (on - beside) / beside", False),
    ("on_over_superficial_V", "replica: grey level on large superficial vessels over their V", False),
]
SLAB_NAMES = {"superficial": "superficial", "deep": "deep, after the device's removal", "deep_raw": "deep, no removal", "all": "all beds"}


def verdict(real: dict | None, rendered: dict | None) -> str:
    if not real or not rendered or not real.get("n") or not rendered.get("n"):
        return "not measured"
    m, q1, q3, r = real["median"], real["q25"], real["q75"], rendered["median"]
    if q1 <= r <= q3:
        return "meets"
    tolerance = max(1.5 * (q3 - q1), 0.10 * abs(m))
    return "near" if q1 - tolerance <= r <= q3 + tolerance else "misses"


def short(entry: dict | None, digits: int = 3) -> dict | None:
    if not entry or not entry.get("n"):
        return None
    return {k: (round(entry[k], digits + 1) if k != "n" else entry[k]) for k in ("n", "median", "q25", "q75")}


def fmt(x: float) -> str:
    if abs(x) >= 100:
        return f"{x:.0f}"
    if abs(x) >= 10:
        return f"{x:.1f}"
    if abs(x) >= 1:
        return f"{x:.2f}"
    return f"{x:.3f}"


def main() -> None:
    real = json.loads((WORK / "real_summary.json").read_text())
    out = {
        "what": "Matched measurements: the same analysis (proto/analysis.py) on real exported pictures of a device and on renderings of the stand-in networks with its preset",
        "verdict_rule": __doc__.split("Verdict of a quantity")[1].strip(),
        "depends_on_network": "true where the quantity follows the pattern or density of the capillaries: on the stand-in networks it says nothing about the instrument",
        "presets": {},
    }
    table: dict = {}
    for name in fit_show.REAL:
        path = WORK / f"render_{name}.json"
        if not path.exists():
            continue
        rendered = json.loads(path.read_text())
        by_slab = {key.split("/")[2]: entry for key, entry in rendered["summary"]["images"].items()}
        pairs = {key.split("/")[2]: entry for key, entry in rendered["summary"]["pairs"].items()}
        entry = {"real_groups": fit_show.REAL[name], "pictures_rendered": rendered["seeds"] * len(rendered["eyes"]), "rows": []}
        for slab, group in fit_show.REAL[name].items():
            target = real["images"].get(group, {})
            for label, text, pattern in ROWS:
                a, b = target.get(label), by_slab.get(slab, {}).get(label)
                if not (a and a.get("n")) and not (b and b.get("n")):
                    continue
                # a slab without large vessels: what the analysis takes for them are clusters of capillaries;
                # where three beds lie over each other the thin vessels of the picture are merged capillaries
                if slab in ("deep", "deep_raw") and (label.split(".")[0] in ("V", "peak", "width", "vessel", "grey") or label.endswith("_over_V")):
                    pattern = True
                if slab == "all" and label.split(".")[0] in ("peak", "width"):
                    pattern = True
                row = {"slab": slab, "quantity": text, "key": label, "real": short(a), "rendered": short(b), "verdict": verdict(a, b), "depends_on_network": pattern, "real_group": group}
                entry["rows"].append(row)
                table.setdefault((slab, label, text, pattern), {})[name] = row
        for slab, group in fit_show.PAIRS[name].items():
            for label, text, pattern in PAIR_ROWS:
                a, b = real["pairs"].get(group, {}).get(label), pairs.get(slab, {}).get(label)
                row = {"slab": slab, "quantity": text, "key": "pair." + label, "real": short(a), "rendered": short(b), "verdict": verdict(a, b), "depends_on_network": pattern, "real_group": group}
                entry["rows"].append(row)
                table.setdefault((slab, "pair." + label, text, pattern), {})[name] = row
        lines_path = WORK / f"lines_{name}.json"
        entry["lines"] = {"real": rendered["lines_real"], **(json.loads(lines_path.read_text()) if lines_path.exists() else {"with_motion": rendered["lines_rendered"]})}
        entry["vessels_of_known_lumen_rendered"] = rendered["known_lumen"]
        counts = {v: sum(1 for r in entry["rows"] if r["verdict"] == v and not r["depends_on_network"]) for v in ("meets", "near", "misses", "not measured")}
        entry["verdicts_of_quantities_that_do_not_depend_on_the_network"] = counts
        out["presets"][name] = entry
    for extra in ("channels", "timing", "evidence"):
        path = WORK / f"{extra}.json"
        if path.exists():
            out[{"channels": "tests_against_published_numbers", "timing": "cost", "evidence": "differences_between_real_pictures"}[extra]] = json.loads(path.read_text())
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1))

    # the tables of design.md
    letter = {"meets": "m", "near": "n", "misses": "x", "not measured": "-"}

    def cell(name: str, slab: str, key: str) -> str:
        rows = [r for r in out["presets"].get(name, {}).get("rows", []) if r["slab"] == slab and r["key"] == key]
        if not rows or (rows[0]["real"] is None and rows[0]["rendered"] is None):
            return "-"
        r = rows[0]
        a = fmt(r["real"]["median"]) if r["real"] else "-"
        b = fmt(r["rendered"]["median"]) if r["rendered"] else "-"
        return f"{a} / {b} {letter[r['verdict']]}"

    def line_cell(name: str, field: str, step: str | None = None) -> str:
        lines = out["presets"].get(name, {}).get("lines", {})
        if "superficial" not in lines.get("real", {}) or "with_motion" not in lines:
            return "-"
        pick = (lambda e: e["rows"]["steps_above"][step]) if step else (lambda e: e["rows"][field])
        a, b = pick(lines["real"]["superficial"]), pick(lines["with_motion"]["superficial"])
        c = pick(lines["without_motion"]["superficial"]) if "without_motion" in lines else float("nan")
        return f"{fmt(a)} / {fmt(b)} ({fmt(c)})"

    superficial = [
        ("V", "brightness of large vessels V (grey levels)"),
        ("zone.mean_over_V", "avascular zone: mean / V"),
        ("zone.sd_over_V", "avascular zone: SD / V"),
        ("zone.share_0", "avascular zone: share of pixels at 0"),
        ("zone.p99", "avascular zone: 99th percentile (grey levels)"),
        ("zone.skew", "avascular zone: skewness"),
        ("zone.acf_x1", "grain of the zone: autocorrelation at 1 pixel, x"),
        ("zone.acf_y1", "the same, y"),
        ("zone.acf_x2", "the same at 2 pixels, x"),
        ("vessel.cv", "grain on large vessels: CV"),
        ("vessel.acf_x1", "grain on large vessels: autocorrelation at 1 pixel, x"),
        ("vessel.acf_y1", "the same, y"),
        ("width.thin_p10", "width at half height, thin vessels: 10th percentile (um)"),
        ("width.thin_median", "the same: median (um)"),
        ("width.thin_steepest", "thin vessels: between steepest points (um)"),
        ("width.wide_edge", "edge of wide vessels, 20 to 80 % (um)"),
        ("peak.14-18", "brightness / V of the thinnest vessels (14 to 18 um wide)"),
        ("width.thin_peak_p10", "brightness / V among thin vessels: 10th percentile"),
        ("width.thin_peak_p90", "the same: 90th percentile (n)"),
        ("peak.32-40", "brightness / V at 32 to 40 um"),
        ("grey.p50", "grey levels: median (n)"),
        ("grey.p95", "grey levels: 95th percentile (n)"),
        ("surround.far_mean_over_V", "between vessels: mean / V (n)"),
        ("rows.dependence", "slope of the B-scan offset removal"),
        ("rows.jitter", "row means: spread / mean (n)"),
        ("columns.jitter", "column means: spread / mean (n)"),
    ]
    lines = ["| superficial slab, 3 mm | AngioVue (ROSE-1) | Triton (OCTAGON) | PLEX (AROMA) |", "|---|---|---|---|"]
    for key, text in superficial:
        lines.append(f"| {text} | " + " | ".join(cell(n, "superficial", key) for n in ("angiovue_3mm", "triton_3mm", "plex_3mm")) + " |")
    lines.append("| bright rows per picture, with motion (without) | " + " | ".join(line_cell(n, "bright_per_picture") for n in ("angiovue_3mm", "triton_3mm", "plex_3mm")) + " |")
    lines.append("| rows stepping up by more than 20 grey levels, per picture | " + " | ".join(line_cell(n, "", "20") for n in ("angiovue_3mm", "triton_3mm", "plex_3mm")) + " |")
    lines.append("| the same, more than 60 | " + " | ".join(line_cell(n, "", "60") for n in ("angiovue_3mm", "triton_3mm", "plex_3mm")) + " |")
    lines.append("| pairs of rows correlated below 0.4 (Li 2018), per picture (n) | " + " | ".join(line_cell(n, "pairs_below_0.4") for n in ("angiovue_3mm", "triton_3mm", "plex_3mm")) + " |")
    deeper = [
        ("deep", "zone.mean", "deep: avascular zone, mean (grey levels)"),
        ("deep", "zone.sd", "deep: avascular zone, SD (grey levels)"),
        ("deep", "zone.share_0", "deep: share of pixels at 0 in the zone"),
        ("deep", "V", "deep: brightest structures V (grey levels) (n)"),
        ("deep", "pair.contrast", "deep after removal: replica contrast (on - beside) / beside"),
        ("deep", "pair.on_over_superficial_V", "deep after removal: grey level on large superficial vessels / their V"),
        ("deep", "pair.pearson", "deep after removal: Pearson with the superficial slab (n)"),
        ("all", "zone.mean_over_V", "all beds: avascular zone, mean / V"),
        ("all", "zone.sd_over_V", "all beds: avascular zone, SD / V"),
        ("all", "pair.pearson", "all beds: Pearson with the superficial slab (n)"),
    ]
    lines += ["", "| deeper slabs, 3 mm | AngioVue | Triton | PLEX |", "|---|---|---|---|"]
    for slab, key, text in deeper:
        lines.append(f"| {text} | " + " | ".join(cell(n, slab, key) for n in ("angiovue_3mm", "triton_3mm", "plex_3mm")) + " |")
    wide = [
        ("superficial", "V", "V (grey levels)"),
        ("superficial", "zone.mean_over_V", "avascular zone: mean / V"),
        ("superficial", "zone.sd_over_V", "avascular zone: SD / V"),
        ("superficial", "zone.share_0", "avascular zone: share at 0"),
        ("superficial", "zone.acf_x1", "grain of the zone, 1 pixel, x"),
        ("superficial", "vessel.cv", "grain on large vessels: CV"),
        ("superficial", "width.thin_median", "thin vessels: width at half height (um)"),
        ("superficial", "width.wide_edge", "edge of wide vessels (um)"),
        ("superficial", "peak.14-18", "brightness / V of the thinnest vessels"),
    ]
    lines += ["", "| superficial slab, 6 mm | AngioVue HD (Edmond) | Triton (OCTAGON) | PLEX (AROMA) |", "|---|---|---|---|"]
    for slab, key, text in wide:
        lines.append(f"| {text} | " + " | ".join(cell(n, slab, key) for n in ("angiovue_6mm", "triton_6mm", "plex_6mm")) + " |")
    lines.append("| deep without removal: replica / V of the vessel | " + cell("angiovue_6mm", "deep_raw", "pair.on_over_superficial_V") + " | - | - |")
    lines.append("| deep after removal: replica contrast | - | " + cell("triton_6mm", "deep", "pair.contrast") + " | " + cell("plex_6mm", "deep", "pair.contrast") + " |")
    Path(sys.argv[2]).write_text("\n".join(lines) + "\n")
    for name, entry in out["presets"].items():
        print(name, entry["verdicts_of_quantities_that_do_not_depend_on_the_network"])


if __name__ == "__main__":
    main()
