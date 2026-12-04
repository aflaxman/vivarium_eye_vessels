"""The matched measurements on the real pictures of every device on disk.

    python -I measure_real.py OUT.json [--no-rose]

Writes per picture and per set (median and quartiles over pictures). Pictures of the restricted
ROSE set are read and measured; nothing of them is written but numbers.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import measure
import realdata

THIN_UM = 30.0


def flatten(result: dict) -> dict:
    """The scalar measurements of one picture under dotted names."""
    flat = {}
    for group in ("core", "plateau", "background", "background_rel", "grey", "ridges"):
        for name, value in result.get(group, {}).items():
            if isinstance(value, (int, float, bool)):
                flat[f"{group}.{name}"] = float(value)
    for axis in ("rows", "cols"):
        for name in ("bright", "dark", "breaks", "low_correlation_lines", "median_correlation", "line_noise"):
            flat[f"lines.{axis}.{name}"] = float(result["lines"][axis][name])
    flat["spectrum.high_over_low"] = result["spectrum"]["high_over_low"]
    flat["spectrum.anisotropy"] = result["spectrum"]["anisotropy"]
    return flat


def thin_profile(ridges: list[dict]) -> np.ndarray | None:
    """Median cross-section of the thin isolated ridges, peak at 0, floor 0, peak 1."""
    rows = []
    for ridge in ridges:
        if not ridge.get("isolated", True) or ridge["fwhm_um"] >= THIN_UM:
            continue
        shift = int(round(ridge["offset_um"] / measure.PROFILE_STEP_UM))
        profile = np.roll(ridge["profile"], -shift)
        base = min(ridge["base_left"], ridge["base_right"])
        rows.append((profile - base) / max(ridge["peak"] - base, 1e-9))
    return np.median(rows, axis=0) if len(rows) >= 5 else None


def summarise(rows: list[dict]) -> dict:
    names = sorted({name for row in rows for name in row})
    out = {}
    for name in names:
        values = np.array([row[name] for row in rows if name in row and np.isfinite(row[name])])
        if values.size:
            out[name] = {
                "median": float(np.median(values)),
                "q25": float(np.percentile(values, 25)),
                "q75": float(np.percentile(values, 75)),
                "mean": float(values.mean()),
                "n": int(values.size),
            }
    return out


def measure_set(records: list[dict], profiles: bool = True) -> dict:
    per_picture, thin, spectra = {}, [], []
    for record in records:
        img, valid = realdata.picture(record)
        result = measure.measure_picture(img, record["um"], valid, profiles=profiles)
        flat = flatten(result)
        flat["lines.rows.events"] = flat["lines.rows.bright"] + flat["lines.rows.dark"] + flat["lines.rows.breaks"]
        flat["lines.cols.events"] = flat["lines.cols.bright"] + flat["lines.cols.dark"] + flat["lines.cols.breaks"]
        scale = max(result["plateau"]["plateau"] - result["background"].get("mean", 0.0), 1.0)
        for axis in ("rows", "cols"):
            for kind in ("bright", "dark"):
                for width, excess in zip(result["lines"][axis][f"{kind}_widths"], result["lines"][axis][f"{kind}_excess"]):
                    flat.setdefault(f"lines.{axis}.{kind}_width_list", [])
                    flat[f"lines.{axis}.{kind}_width_list"].append([width, excess / scale])
        per_picture[record["key"]] = flat
        if profiles:
            profile = thin_profile(result["_ridge_list"])
            if profile is not None:
                thin.append(profile)
        spectra.append(result["spectrum"]["power"])
    scalar_rows = [{k: v for k, v in row.items() if not isinstance(v, list)} for row in per_picture.values()]
    line_looks = {}
    for axis in ("rows", "cols"):
        for kind in ("bright", "dark"):
            items = [item for row in per_picture.values() for item in row.get(f"lines.{axis}.{kind}_width_list", [])]
            if items:
                arr = np.array(items)
                line_looks[f"{axis}.{kind}"] = {
                    "events": len(items),
                    "width_median": float(np.median(arr[:, 0])),
                    "width_p90": float(np.percentile(arr[:, 0], 90)),
                    "excess_rel_median": float(np.median(arr[:, 1])),
                }
    out = {
        "pictures": len(records),
        "um_per_pixel": records[0]["um"],
        "summary": summarise(scalar_rows),
        "line_looks": line_looks,
        "share_with_row_event": float(np.mean([row["lines.rows.events"] > 0 for row in scalar_rows])),
        "share_with_col_event": float(np.mean([row["lines.cols.events"] > 0 for row in scalar_rows])),
        "spectrum_median": np.median(np.array(spectra), axis=0).tolist(),
        "per_picture": {key: {k: v for k, v in row.items() if not isinstance(v, list)} for key, row in per_picture.items()},
    }
    if thin:
        out["thin_profile_median"] = np.median(np.array(thin), axis=0).tolist()
    return out


def relate(shallow: list[dict], deeper: list[dict]) -> dict:
    by_key = {record["key"]: record for record in deeper}
    rows = []
    for record in shallow:
        if record["key"] not in by_key:
            continue
        a, valid_a = realdata.picture(record)
        b, valid_b = realdata.picture(by_key[record["key"]])
        if a.shape != b.shape:
            continue
        valid = valid_a & valid_b
        core = measure.avascular_core(a, record["um"], valid)
        rows.append(measure.slab_relation(a, b, record["um"], valid, core))
    return {"pairs": len(rows), "summary": summarise(rows)}


def main() -> None:
    out_path = Path(sys.argv[1])
    with_rose = "--no-rose" not in sys.argv
    sets = {
        "triton_3mm_superficial_octagon": realdata.octagon(3, "superf"),
        "triton_3mm_deep_octagon": realdata.octagon(3, "prof"),
        "triton_6mm_superficial_octagon": realdata.octagon(6, "superf"),
        "triton_6mm_deep_octagon": realdata.octagon(6, "prof"),
        "triton_3mm_superficial_cardiff": realdata.cardiff(),
        "plex_3mm_superficial_aroma": realdata.aroma(3, "superficial"),
        "plex_3mm_deep_aroma": realdata.aroma(3, "deep"),
        "plex_3mm_retina_aroma": realdata.aroma(3, "retina"),
        "plex_6mm_superficial_aroma": realdata.aroma(6, "superficial"),
        "plex_6mm_deep_aroma": realdata.aroma(6, "deep"),
        "angiovue_6mm_superficial_edmond": realdata.edmond("Superficial"),
        "angiovue_6mm_deep_edmond": realdata.edmond("Deep"),
    }
    pairs = {
        "triton_3mm_octagon_deep_vs_superficial": ("triton_3mm_superficial_octagon", "triton_3mm_deep_octagon"),
        "triton_6mm_octagon_deep_vs_superficial": ("triton_6mm_superficial_octagon", "triton_6mm_deep_octagon"),
        "plex_3mm_aroma_deep_vs_superficial": ("plex_3mm_superficial_aroma", "plex_3mm_deep_aroma"),
        "plex_6mm_aroma_deep_vs_superficial": ("plex_6mm_superficial_aroma", "plex_6mm_deep_aroma"),
        "angiovue_6mm_edmond_deep_vs_superficial": ("angiovue_6mm_superficial_edmond", "angiovue_6mm_deep_edmond"),
    }
    if with_rose:
        sets.update(
            angiovue_3mm_superficial_rose=realdata.rose1("SVC"),
            angiovue_3mm_deep_rose=realdata.rose1("DVC"),
            angiovue_3mm_both_rose=realdata.rose1("SVC_DVC"),
        )
        pairs["angiovue_3mm_rose_deep_vs_superficial"] = ("angiovue_3mm_superficial_rose", "angiovue_3mm_deep_rose")
    results = {"sets": {}, "pairs": {}}
    if "--pairs-only" in sys.argv:
        results = json.loads(out_path.read_text())
        sets_to_measure = {}
    else:
        sets_to_measure = sets
    for name, records in sets_to_measure.items():
        start = time.time()
        results["sets"][name] = measure_set(records)
        print(f"{name}: {len(records)} pictures in {time.time() - start:.0f} s", flush=True)
        out_path.write_text(json.dumps(results, indent=1))
    for name, (shallow, deeper) in pairs.items():
        results["pairs"][name] = relate(sets[shallow], sets[deeper])
        print(f"{name}: {results['pairs'][name]['pairs']} pairs", flush=True)
    out_path.write_text(json.dumps(results, indent=1))


if __name__ == "__main__":
    main()
