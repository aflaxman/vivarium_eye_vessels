"""Tables of the final specification, written from stored numbers so that text and files agree.

Real side: the measuring judge's per-picture measurements (work/measured/real__<device>.jsonl; numbers
only, no picture is opened here). For AngioVue 3 mm (ROSE-1) the DEVELOPMENT PART ONLY is used: the keys
train_01 to train_30 (the harness's training and validation parts); the test folder is left out.
Rendered side: the runs of a4_compose.py with the start values of the final specification (`start`).

    python -I -B tables.py      -> answer_work/spec_parts/gen/*.md and out/real_development.json
"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
J = HERE.parent.parent
GEN = HERE.parent / "spec_parts" / "gen"
GEN.mkdir(parents=True, exist_ok=True)
A4 = HERE.parent / "out" / "a4"
DEVICES = ["angiovue_3mm", "angiovue_6mm_hd", "triton_3mm", "triton_6mm", "plex_3mm", "plex_6mm"]
SHORT = {"angiovue_3mm": "A3", "angiovue_6mm_hd": "A6", "triton_3mm": "T3", "triton_6mm": "T6", "plex_3mm": "P3", "plex_6mm": "P6"}
SETS = {"angiovue_3mm": "ROSE-1, training folder", "angiovue_6mm_hd": "Edmond", "triton_3mm": "OCTAGON", "triton_6mm": "OCTAGON", "plex_3mm": "AROMA", "plex_6mm": "AROMA"}
RUNS = {"angiovue_3mm": ["units_2001_3", "units_57_3"], "triton_3mm": ["units_2001_3", "units_57_3"], "plex_3mm": ["units_2001_3", "units_57_3"],
        "angiovue_6mm_hd": ["units_2001_6"], "triton_6mm": ["units_2001_6"], "plex_6mm": ["units_2001_6"]}


def real(device):
    rows = [json.loads(line) for line in (J / "work" / "measured" / f"real__{device}.jsonl").read_text().splitlines() if line.strip()]
    if device == "angiovue_3mm":
        rows = [r for r in rows if r["key"].startswith("train_")]
    if device.startswith("plex"):
        rows = [r for r in rows if r.get("quality", "Good") == "Good"]  # AROMA: the scans graded Good, as the judge's tables
    out = {}
    for slab in sorted({r["slab"] for r in rows}):
        part = [r for r in rows if r["slab"] == slab and "/" not in r["key"]]
        keys = sorted({k for r in part for k, v in r.items() if isinstance(v, (int, float)) and not isinstance(v, bool)})
        entry = {"n": len(part)}
        for k in keys:
            v = np.array([r[k] for r in part if r.get(k) is not None and isinstance(r.get(k), (int, float)) and np.isfinite(r[k])], float)
            if len(v) >= 3:
                entry[k] = {"median": float(np.median(v)), "q1": float(np.percentile(v, 25)), "q3": float(np.percentile(v, 75)), "mean": float(v.mean()), "n": int(len(v))}
        out[slab] = entry
    return out


REAL = {d: real(d) for d in DEVICES}
(HERE.parent / "out" / "real_development.json").write_text(json.dumps(REAL, indent=1) + "\n")


def chain(device, net):
    f = A4 / f"a4_{device}__{net}__sat__start.json"
    return json.loads(f.read_text()) if f.exists() else None


def near(value, e):
    """The judge's rule: within two robust SDs (quartile range / 1.349, at least 5 % of the median) or 10 % of the median."""
    if value is None or e is None or not np.isfinite(value):
        return None
    sd = max((e["q3"] - e["q1"]) / 1.349, 0.05 * abs(e["median"]))
    return abs(value - e["median"]) <= max(2.0 * sd, 0.10 * abs(e["median"]))


def fmt(v, digits):
    return "-" if v is None or not np.isfinite(v) else f"{v:.{digits}f}"


def cell(device, slab, key, digits, real_slab=None):
    """'real median | chain values' for one preset; a chain value that is not near by the rule carries a *."""
    e = REAL[device].get(real_slab or slab, {}).get(key)
    values = []
    for net in RUNS[device]:
        d = chain(device, net)
        v = d["mean"].get(slab, {}).get(key) if d else None
        mark = "" if near(v, e) in (True, None) else "*"
        values.append(fmt(v, digits) + mark)
    return (fmt(e["median"], digits) if e else "-"), " / ".join(values)


def table(name, title_rows, slab, real_slab=None, devices=DEVICES):
    lines = ["| Quantity | " + " | ".join(f"{SHORT[d]} real | {SHORT[d]} chain" for d in devices) + " |", "|---|" + "---|---|" * len(devices)]
    for title, key, digits in title_rows:
        cells = []
        for d in devices:
            rs = real_slab(d) if callable(real_slab) else real_slab
            sl = slab(d) if callable(slab) else slab
            r, c = cell(d, sl, key, digits, rs)
            cells += [r, c]
        lines.append(f"| {title} | " + " | ".join(cells) + " |")
    (GEN / f"{name}.md").write_text("\n".join(lines) + "\n")
    print(name)
    print("\n".join(lines))


SUP = [("capillary ridges / V", "ridge_brightness_rel", 3), ("dimmest tenth of the ridges / V", "ridge_brightness_p10_rel", 3), ("beading, CV along a ridge", "ridge_beading_cv", 3),
       ("grain of wide vessels, CV", "wide_grain_cv", 3), ("gap beside a ridge / V", "ridge_gap_rel", 3), ("wide vessels at half height, um", "wide_fwhm_um", 1),
       ("ridge at half height, um", "ridge_fwhm_um", 1), ("plateau V, grey", "V", 0), ("99th percentile, grey", "grey_p99", 0), ("autocorrelation along rows at 1 px", "acf_x1", 3)]
JOINT = [("median grey / V", "grey_p50_rel", 3), ("density, fixed rule", "density", 3), ("skeleton, mm/mm2", "skeleton_mm_per_mm2", 1), ("area of the zone, mm2", "zone_area_mm2", 2)]
ZONE = [("zone: mean / V", "zone_mean_rel", 3), ("zone: SD / V", "zone_sd_rel", 3), ("zone: share of black pixels", "zone_black_share", 3), ("share of black pixels of the picture", "grey_black_share", 3)]
DEEP = [("capillary ridges / V", "ridge_brightness_rel", 3), ("99th percentile, grey", "grey_p99", 0), ("beading of the ridges, CV", "ridge_beading_cv", 3), ("zone: mean / V", "zone_mean_rel", 3),
        ("zone: SD / V", "zone_sd_rel", 3), ("correlation with the superficial slab", "pair_correlation", 3), ("copy of wide superficial vessels", "pair_copy_of_wide_vessels", 3),
        ("grey on wide superficial vessels", "pair_deep_on_wide", 0), ("grey beside them", "pair_deep_beside_wide", 0), ("density, fixed rule", "density", 3), ("skeleton, mm/mm2", "skeleton_mm_per_mm2", 1)]
deep_slab = lambda d: "deep_raw" if d == "angiovue_6mm_hd" else "deep"
print({d: {s: REAL[d][s]["n"] for s in REAL[d]} for d in DEVICES})
table("superficial", SUP, "superficial")
table("joint", JOINT, "superficial")
table("zone", ZONE, "superficial")
table("deep", DEEP, deep_slab, deep_slab)
table("all", [("median grey / V", "grey_p50_rel", 3), ("density, fixed rule", "density", 3), ("skeleton, mm/mm2", "skeleton_mm_per_mm2", 1)], "all", devices=["angiovue_3mm"])

# cost and the plateau against the width
lines = ["| Preset, network | Cells | Occupancy and looks (s) | Beam and law (s) | One acquisition of three slabs (s) | Peak of the process (GB) |", "|---|---|---|---|---|---|"]
slope = ["| Preset | Pieces | Plateau over V per 10 um of width |", "|---|---|---|"]
for d in DEVICES:
    for net in RUNS[d]:
        r = chain(d, net)
        if r is None:
            continue
        lines.append(f"| {SHORT[d]}, `{net}` | {r['cells']} | {r['occupancy_s']:.0f} | {r['beam_law_s']:.1f} | {r['acquisition_s']:.1f} | {r['peak_mb'] / 1024:.2f} |")
        pw = r.get("plateau_against_width")
        if pw:
            slope.append(f"| {SHORT[d]}, `{net}` | {pw['pieces']} | {pw['slope_per_10um']:+.4f} +- {pw['se']:.4f} |")
(GEN / "cost.md").write_text("\n".join(lines) + "\n")
(GEN / "slope.md").write_text("\n".join(slope) + "\n")
print("\n".join(lines))
print("\n".join(slope))

# line events of the real sets (per picture), for 3.5
ev = ["| Set | Pictures | Rows: all; bright; dark; breaks | Columns: all; bright; dark; breaks |", "|---|---|---|---|"]
for d in DEVICES:
    e = REAL[d]["superficial"]
    g = lambda k: e[k]["mean"] if k in e else float("nan")
    ev.append(f"| {SHORT[d]} ({SETS[d]}) | {e['n']} | {g('lines_rows_events'):.2f}; {g('lines_rows_bright'):.2f}; {g('lines_rows_dark'):.2f}; {g('lines_rows_breaks'):.2f} | {g('lines_cols_events'):.2f}; {g('lines_cols_bright'):.2f}; {g('lines_cols_dark'):.2f}; {g('lines_cols_breaks'):.2f} |")
(GEN / "events.md").write_text("\n".join(ev) + "\n")
print("\n".join(ev))
