"""The tables of the full runs: real beside T0 and each kept rule, per device.

    run.sh code/closing.py RULE [RULE ...]

Pictures: eyes 6001 to 6004 of lobules and of fitted (8 per device and rule). Per circle: mean ± SD between
pictures; and the difference of each rule from T0 on the same eye and design (mean ± standard error of the
8 pairs), because the noise of a picture is that of its eye under every rule.
"""
from __future__ import annotations

import json
import sys

import numpy as np

import screen
import sources
import twigtables as tables

EYES = {6001, 6002, 6003, 6004}
RADII = ("0.60", "0.80", "1.00", "1.20")
REAL = {"triton_3mm": ("real Triton (OCTAGON, 36)", "triton_3mm"), "angiovue_3mm": ("real AngioVue (ROSE-1 training, 30)", "angiovue_3mm")}


def pooled(device: str, rule: str) -> dict:
    out = {}
    for design in ("lobules", "fitted"):
        out.update(tables.records(f"work/renders/{design}__{device}.jsonl", rule, eyes=EYES))
    return out


def thin_count(block: dict, radius: str) -> np.ndarray:
    out = []
    for item in block.values():
        circle = item["circles"][radius]
        if not circle["counted"]:
            out.append(np.nan)
            continue
        out.append(sum(1 for c in item["crossings"] if c.get("stands_out") and abs(c["radius_mm"] - float(radius)) < 1e-6 and c["width_um"] < 26.0) / circle["share_of_circle"])
    return np.array(out)


def main() -> None:
    rules = sys.argv[1:]
    real = json.load(open("work/real_spokes.json"))
    for device in ("triton_3mm", "angiovue_3mm"):
        sets = {REAL[device][0]: real[REAL[device][1]], "T0": pooled(device, "T0")}
        for rule in rules:
            block = pooled(device, rule)
            if block:
                sets[rule] = block
        print(f"\n### {device}: pictures per set", {k: len(v) for k, v in sets.items()})
        print("\n| quantity | set | " + " | ".join(f"{r} mm" for r in RADII) + " |\n|---|---|" + "---|" * len(RADII))
        for key, label, fmt in (("stand_out", "vessels that stand out", "{:.1f}"), ("thin", "of them under 26 um wide", "{:.1f}"), ("spokes_all_crossings", "spokes among all crossings", "{:.1f}"), ("stand_out_share_straight", "vessels that stand out: share straight", "{:.2f}"), ("stand_out_length_over_chord_median", "their length over chord", "{:.3f}"), ("stand_out_width_um_median", "their apparent width (um)", "{:.1f}"), ("stand_out_share_within_20deg", "share within 20 degrees of the radius", "{:.2f}")):
            for name, block in sets.items():
                cells = []
                for r in RADII:
                    v = thin_count(block, r) if key == "thin" else tables.values(block, key, r)
                    v = v[np.isfinite(v)]
                    cells.append(f"{fmt.format(v.mean())} ± {fmt.format(v.std(ddof=1))}" if len(v) > 1 else "-")
                print(f"| {label} | {name} | " + " | ".join(cells) + " |")
        print("\nDifference from T0 on the same eye and design (mean ± standard error of the pairs):\n\n| quantity | rule | " + " | ".join(f"{r} mm" for r in RADII) + " | mean of the four circles |\n|---|---|" + "---|" * (len(RADII) + 1))
        t0 = sets["T0"]
        for key, label in (("stand_out", "vessels that stand out"), ("thin", "of them under 26 um wide"), ("spokes_all_crossings", "spokes among all crossings")):
            for rule in rules:
                if rule not in sets:
                    continue
                block = sets[rule]
                keys = [k for k in t0 if k in block]
                cells, per_picture = [], np.zeros(len(keys))
                for r in RADII:
                    a = (thin_count({k: block[k] for k in keys}, r) if key == "thin" else tables.values({k: block[k] for k in keys}, key, r))
                    b = (thin_count({k: t0[k] for k in keys}, r) if key == "thin" else tables.values({k: t0[k] for k in keys}, key, r))
                    d = a - b
                    per_picture += np.nan_to_num(d) / len(RADII)
                    cells.append(f"{np.nanmean(d):+.1f} ± {np.nanstd(d, ddof=1) / np.sqrt(np.isfinite(d).sum()):.1f}")
                print(f"| {label} | {rule} | " + " | ".join(cells) + f" | {per_picture.mean():+.2f} ± {per_picture.std(ddof=1) / np.sqrt(len(keys)):.2f} ({len(keys)} pairs) |")
    print("\n### by where the crossing lies in the network (both devices, both designs, eyes 6001 to 6004; per circle, circles 0.6 to 1.2 mm)\n")
    lines = None
    rows = []
    for rule in ["T0"] + rules:
        items = []
        for device in ("triton_3mm", "angiovue_3mm"):
            for design in ("lobules", "fitted"):
                items += sources.load(f"work/renders/{design}__{device}.jsonl", rule, eyes=EYES)
        if items:
            r = screen.row(items)
            rows.append(f"| {rule} | {r['pictures']} | {r['stand_out']:.1f} | " + " / ".join(f"{r['stand_out ' + n]:.1f}" for n in screen.NAMES) + f" | {r['spokes']:.1f} | " + " / ".join(f"{r['spokes ' + n]:.1f}" for n in screen.NAMES) + f" | {r['brightness 15 to 20']:.2f} / {r['brightness below 15']:.2f} | {r['straight 20 and more']:.2f} / {r['straight 15 to 20']:.2f} / {r['straight below 15']:.2f} | {r['crossings 15 to 20']:.1f} / {r['crossings below 15']:.1f} |")
    print("| rule | pictures | stand out | on 20+ / 15 to 20 / below 15 / bed | spokes | on 20+ / 15 to 20 / below 15 / bed | brightness on 15 to 20 / below 15 (V) | straight on 20+ / 15 to 20 / below 15 | crossings found on 15 to 20 / below 15 |\n|---|---|---|---|---|---|---|---|---|")
    print("\n".join(rows))


if __name__ == "__main__":
    main()
