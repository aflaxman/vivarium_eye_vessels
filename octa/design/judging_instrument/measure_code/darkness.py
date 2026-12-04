"""Item 8: the lumen series. Medians, ridge brightness and densities of renderings with the
capillary lumens as built, scaled, and all equal, beside the real pictures.

    python -I darkness.py   -> work/tables/darkness.json, work/tables/darkness.md

Variants: asis; x1.2, x1.35, x1.5 (capillary lumens scaled); d5 to d8 (every capillary that many um);
"sat" in front: the speeds of the network taken away, so that every lumen is saturated (matters for
the thin-volume prototype only; the export prototype does not read speeds at its nominal settings).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tables as tb

KEYS = [
    ("grey_p50", "median grey", 0), ("grey_p50_rel", "median grey / V", 3), ("grey_p25_rel", "25th percentile / V", 3), ("ridge_brightness_rel", "ridge brightness / V", 3),
    ("ridge_brightness_p10_rel", "ridge brightness / V, dimmest tenth", 3), ("ridge_gap_rel", "gap beside a ridge / V", 3), ("ridge_fwhm_um", "ridge width (um)", 1),
    ("density", "vessel density", 3), ("skeleton_mm_per_mm2", "skeleton (mm/mm2)", 1), ("gap_distance_mean_um", "distance to the nearest vessel (um)", 1), ("ridge_mm_per_mm2", "ridge length (mm/mm2)", 1),
    ("ridge_beading_cv", "beading CV", 3), ("zone_mean_rel", "zone mean / V", 3), ("V", "V (grey)", 0),
]  # fmt: skip
ORDER = ["asis", "x1.2", "x1.35", "x1.5", "d5", "d6", "d7", "d8"]
DESIGNS = ("mesh", "units", "growth")


def lumen_that_gives(series: dict, target: float) -> float | None:
    """Uniform lumen (um) at which a quantity that grows with the lumen reaches the target,
    by linear interpolation between the four rendered lumens (extrapolated by at most 1.5 um)."""
    pairs = [(d, series.get(f"d{d}")) for d in (5, 6, 7, 8)]
    pairs = [(d, v) for d, v in pairs if v is not None and np.isfinite(v)]
    if len(pairs) < 2:
        return None
    d, v = np.array([p[0] for p in pairs], float), np.array([p[1] for p in pairs], float)
    slope, intercept = np.polyfit(d, v, 1)
    if slope == 0:
        return None
    for i in range(len(d) - 1):
        if (v[i] - target) * (v[i + 1] - target) <= 0 and v[i] != v[i + 1]:
            return float(d[i] + (target - v[i]) * (d[i + 1] - d[i]) / (v[i + 1] - v[i]))
    guess = float((target - intercept) / slope)
    return guess if 3.5 <= guess <= 9.5 else None


def build() -> dict:
    out = {}
    rows = {}
    for proto in ("physics", "export"):
        rows[proto] = [r for r in tb.load(tb.MEASURED / f"nominal__{proto}.jsonl") if r.get("variant") == "asis" and r.get("design") in DESIGNS]
        rows[proto] += tb.load(tb.MEASURED / f"dark__{proto}.jsonl")
    for device in ("angiovue_3mm", "triton_3mm", "plex_3mm"):
        real_all = tb.real_rows(device)
        out[device] = {}
        for slab in ("superficial", "deep"):
            real = [r for r in real_all if r["slab"] == slab]
            entry = {"real": {key: tb.summary(real, key) for key, _, _ in KEYS}, "rendered": {}, "lumen_that_matches_real": {}}
            for proto in ("physics", "export"):
                for design in DESIGNS:
                    chosen = [r for r in rows[proto] if r["device"] == device and r["slab"] == slab and r["design"] == design]
                    variants = sorted({r["variant"] for r in chosen}, key=lambda v: (v.startswith("sat"), ORDER.index(v.replace("sat+", "")) if v.replace("sat+", "") in ORDER else (0 if v == "sat" else 99)))
                    table = {}
                    for variant in variants:
                        picked = [r for r in chosen if r["variant"] == variant]
                        table[variant] = {"pictures": len(picked), **{key: tb.centre(tb.values(picked, key), key) for key, _, _ in KEYS}}
                    if table:
                        entry["rendered"][f"{proto}/{design}"] = table
                        for prefix, label in (("", "with the network's speeds"), ("sat+", "every lumen saturated")):
                            match = {}
                            for key in ("ridge_brightness_rel", "grey_p50_rel", "density", "skeleton_mm_per_mm2"):
                                series = {v.replace(prefix, "", 1) if prefix else v: t[key] for v, t in table.items() if (v.startswith("sat+d") if prefix else v.startswith("d"))}
                                target = entry["real"][key].get("median")
                                if series and target is not None:
                                    match[key] = lumen_that_gives(series, target)
                            if match:
                                entry["lumen_that_matches_real"][f"{proto}/{design}/{label}"] = match
            out[device][slab] = entry
    return out


def markdown(data: dict) -> str:
    lines = []
    for device, slabs in data.items():
        for slab, entry in slabs.items():
            if not entry["rendered"]:
                continue
            lines.append(f"\n### Lumen series: {device}, {slab}\n")
            real = entry["real"]
            shown = [("grey_p50_rel", 3), ("ridge_brightness_rel", 3), ("ridge_gap_rel", 3), ("density", 3), ("skeleton_mm_per_mm2", 1), ("ridge_fwhm_um", 1)]
            head = "| prototype / design | variant | pictures | " + " | ".join(dict((k, l) for k, l, _ in KEYS)[k] for k, _ in shown) + " |"
            lines.append(head)
            lines.append("|" + "---|" * (3 + len(shown)))
            lines.append("| real | | " + str(real["grey_p50_rel"].get("n", 0)) + " | " + " | ".join(f"{tb.fmt(real[k].get('median', float('nan')), d)} (SD {tb.fmt(real[k].get('sd', float('nan')), d)})" for k, d in shown) + " |")
            for name, table in entry["rendered"].items():
                for variant, t in table.items():
                    lines.append(f"| {name} | {variant} | {t['pictures']} | " + " | ".join(tb.fmt(t[k], d) for k, d in shown) + " |")
            lines.append("")
            lines.append("Uniform lumen (um) at which the rendering reaches the real median (interpolated between 5, 6, 7 and 8 um; '-' : not reached between 3.5 and 9.5 um):\n")
            lines.append("| prototype / design / flow | ridge brightness / V | median grey / V | vessel density | skeleton length |")
            lines.append("|---|---|---|---|---|")
            for name, match in entry["lumen_that_matches_real"].items():
                lines.append(f"| {name} | " + " | ".join("-" if match.get(k) is None else f"{match[k]:.1f}" for k in ("ridge_brightness_rel", "grey_p50_rel", "density", "skeleton_mm_per_mm2")) + " |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    tb.OUT.mkdir(parents=True, exist_ok=True)
    data = build()
    (tb.OUT / "darkness.json").write_text(json.dumps(data, indent=1, default=float) + "\n")
    (tb.OUT / "darkness.md").write_text(markdown(data))
    print("written")
