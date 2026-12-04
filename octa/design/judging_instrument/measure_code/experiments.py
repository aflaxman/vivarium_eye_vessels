"""Summaries of the side experiments (flow response, grid of B and beam, thin gate, slab rules).

    python -I experiments.py  -> work/tables/experiments.json, work/tables/experiments.md

One row per render set (tag), prototype, preset, design, variant and slab: medians over its pictures,
beside the real median of that device and slab.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tables as tb

KEYS = [("grey_p50", 0), ("grey_p50_rel", 3), ("ridge_brightness_rel", 3), ("ridge_brightness_p10_rel", 3), ("ridge_fwhm_um", 1), ("ridge_beading_cv", 3), ("density", 3), ("skeleton_mm_per_mm2", 1), ("ridge_mm_per_mm2", 1),
        ("wide_edge_10_90_um", 1), ("wide_fwhm_um", 1), ("zone_area_mm2", 3), ("pair_correlation", 3), ("pair_copy_of_wide_vessels", 3)]  # fmt: skip
SKIP = ("real__", "nominal__", "dark__")


def build() -> dict:
    out = {"real": {}, "rows": []}
    for device in ("angiovue_3mm", "triton_3mm", "plex_3mm"):
        rows = tb.real_rows(device)
        for slab in ("superficial", "deep"):
            chosen = [r for r in rows if r["slab"] == slab]
            out["real"][f"{device}/{slab}"] = {key: tb.summary(chosen, key).get("median") for key, _ in KEYS}
    for path in sorted(tb.MEASURED.glob("*.jsonl")):
        if path.name.startswith(SKIP):
            continue
        tag, proto = path.stem.split("__")
        rows = tb.load(path)
        groups: dict = {}
        for r in rows:
            if r["slab"] in ("superficial", "deep"):
                groups.setdefault((r["device"], r["design"], r["variant"], r["slab"]), []).append(r)
        for (device, design, variant, slab), chosen in sorted(groups.items()):
            entry = {"set": tag, "prototype": proto, "device": device, "design": design, "variant": variant, "slab": slab, "pictures": len(chosen)}
            entry.update({key: tb.centre(tb.values(chosen, key), key) for key, _ in KEYS})
            out["rows"].append(entry)
    # the nominal counterparts of the experiments, per design, for reference
    for proto in ("physics", "export"):
        rows = [r for r in tb.load(tb.MEASURED / f"nominal__{proto}.jsonl") if r.get("variant") == "asis"]
        groups = {}
        for r in rows:
            if r["slab"] in ("superficial", "deep") and r["device"] in ("angiovue_3mm", "triton_3mm", "plex_3mm"):
                groups.setdefault((r["device"], r["design"], r["slab"]), []).append(r)
        for (device, design, slab), chosen in sorted(groups.items()):
            entry = {"set": "nominal", "prototype": proto, "device": device, "design": design, "variant": "asis", "slab": slab, "pictures": len(chosen)}
            entry.update({key: tb.centre(tb.values(chosen, key), key) for key, _ in KEYS})
            out["rows"].append(entry)
    return out


def markdown(data: dict) -> str:
    shown = [("grey_p50", 0), ("ridge_brightness_rel", 3), ("ridge_brightness_p10_rel", 3), ("ridge_beading_cv", 3), ("density", 3), ("ridge_mm_per_mm2", 1), ("ridge_fwhm_um", 1)]
    lines = ["| set | prototype | device | slab | design | variant | n | median grey | ridges / V | dimmest tenth / V | beading CV | density | ridge length | ridge width |", "|" + "---|" * 14]
    for key, real in data["real"].items():
        device, slab = key.split("/")
        lines.append(f"| real | | {device} | {slab} | | | | " + " | ".join(tb.fmt(real.get(k) if real.get(k) is not None else float("nan"), d) for k, d in shown) + " |")
    for r in sorted(data["rows"], key=lambda r: (r["device"], r["slab"], r["prototype"], r["set"], r["design"], r["variant"])):
        lines.append(f"| {r['set']} | {r['prototype']} | {r['device']} | {r['slab']} | {r['design']} | {r['variant']} | {r['pictures']} | " + " | ".join(tb.fmt(r.get(k, float("nan")), d) for k, d in shown) + " |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    tb.OUT.mkdir(parents=True, exist_ok=True)
    data = build()
    (tb.OUT / "experiments.json").write_text(json.dumps(data, indent=1, default=float) + "\n")
    (tb.OUT / "experiments.md").write_text(markdown(data))
    print("rows", len(data["rows"]))
