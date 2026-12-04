"""Assemble the blind panel: tiles, manifest and key.  (python -I: it reads downloaded files)

    python -I assemble_panel.py

Reads ../plan.json, ../renders/ and ../renders_saturated/, the real slabs named by the plan,
and writes

    JUDGING/tiles/tile_NNN.png, JUDGING/tiles/manifest.json      the panel
    JUDGING/key/key.json                                         the key, and nothing else there
    ../alternatives/<name>/tile_NNN.png                          the same tiles with one thing
                                                                 changed (same numbers, same key)
    ../display_fit.json, ../assemble_record.json                 what was done

Order of the tiles: one shuffle with a fixed seed.  Tiles are written in the order of their
numbers, so the time stamps of the files say nothing either.

Grey levels.  Real slabs are not touched.  A simulated slab is exported from the decorrelation
picture that the instrument made, by the instrument's own export step, with the preset's
display scale multiplied by one factor per device and kind of slab, the same for every design
and for the stand-in: the factor that brings the median 99th percentile of the six design
slabs to that of the eight real slabs.  (As rendered, simulated Topcon deep slabs are much
darker than real ones; see display_fit.json.)  The alternative `as_rendered` has factor 1.
"""

from __future__ import annotations

import hashlib
import json
import sys
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "instrument"))
sys.path.insert(0, str(HERE))

import numpy as np

import octa_instrument as oi
import panel_common as pc

SHUFFLE_SEED = 20261203
VARIANTS = {
    # name: (render name of the superficial slab, of the deep slab, display fitted, folder of the design renders)
    "panel": ("superficial", "deep_complex", True, "renders"),
    "as_rendered": ("superficial", "deep_complex", False, "renders"),
    "intermediate_in_superficial": ("superficial_with_intermediate", "deep_bed_alone", True, "renders"),
    "speeds_ignored": ("superficial", "deep_complex", True, "renders_saturated"),
    "red_cell_speed": ("superficial", "deep_complex", True, "renders_redcell"),
}


def export_slab(network: str, preset_name: str, render_name: str, factor: float, renders: str = "renders") -> np.ndarray:
    """The instrument's export of a saved slab with the display scale times `factor`.
    The stand-in carries no speeds, so its renders are the same with the speeds ignored."""
    folder = pc.WORK / ("renders" if network.startswith("standin") else renders) / f"{network}__{preset_name}"
    preset = oi.PRESETS[preset_name]
    decorrelation = np.load(folder / f"{render_name}_decorrelation.npy")
    if factor == 1.0:
        picture = oi.export(decorrelation, preset)
        if not np.array_equal(picture, pc.read_grey(folder / f"{render_name}.png")):
            raise ValueError(f"{network} {preset_name} {render_name}: the export does not reproduce the rendered picture")
        return picture
    hi = preset.display_lo + (preset.display_hi - preset.display_lo) / factor
    return oi.export(decorrelation, replace(preset, display_hi=hi))


def p99_inside(native: np.ndarray) -> float:
    return float(np.percentile(native[pc.CROP : -pc.CROP, pc.CROP : -pc.CROP], 99))


def real_items(plan: dict) -> list[dict]:
    items = []
    for record in plan["octagon"]:
        for slab in pc.SLABS:
            items.append({
                "real_or_simulated": "real", "source": "OCTAGON (healthy, 3 x 3 mm)", "design": None,
                "eye": f"OCTAGON health_labeled/{record['age_group']}/{record['subject']}/right eye",
                "instrument": "Topcon DRI OCT Triton", "preset": None, "device": "Topcon", "slab": slab,
                "path": pc.octagon_path(record, slab), "fovea_in_picture_mm": [round(record["dx_mm"], 3), round(record["dy_mm"], 3)],
            })
    for record in plan["aroma"]:
        for slab in pc.SLABS:
            items.append({
                "real_or_simulated": "real", "source": "AROMA (3 x 3 mm, graded Good)", "design": None,
                "eye": f"AROMA {record['part']}, scan folder with SHA-256 {record['id']}..., right eye",
                "instrument": "Zeiss PLEX Elite 9000 (ARI export)", "preset": None, "device": "Zeiss", "slab": slab,
                "path": pc.aroma_path(record, slab), "fovea_in_picture_mm": [round(record["dx_mm"], 3), round(record["dy_mm"], 3)],
            })
    return items


def simulated_items(plan: dict) -> list[dict]:
    items = []
    for network, (design, eye) in pc.NETWORKS.items():
        for preset_name, device in pc.DEVICES.items():
            field = plan["simulated_fields"][f"{eye}|{preset_name}"]
            for slab in pc.SLABS:
                items.append({
                    "real_or_simulated": "simulated",
                    "source": "stand-in network (control)" if design == "standin" else "network of a design",
                    "design": design, "eye": f"seed {eye}", "instrument": "instrument prototype physics/proto/octa_instrument.py (copy in judging/instrument)",
                    "preset": preset_name, "device": device, "slab": slab, "network": network,
                    "instrument_seed": field["instrument_seed"], "field_centre_mm": field["centre_mm"], "fovea_in_picture_mm": field["fovea_in_picture_mm"],
                })
    return items


def fit_display(real: list[dict], simulated: list[dict], names: tuple[str, str], renders: str) -> dict:
    """Per device and kind of slab: the factor on the display scale of the simulated slabs."""
    fit = {}
    for preset_name, device in pc.DEVICES.items():
        for slab, render_name in zip(pc.SLABS, names):
            real_p99 = [p99_inside(pc.read_grey(i["path"])) for i in real if i["device"] == device and i["slab"] == slab]
            designs = [i for i in simulated if i["preset"] == preset_name and i["slab"] == slab and i["design"] != "standin"]
            sim_p99 = [p99_inside(export_slab(i["network"], preset_name, render_name, 1.0, renders)) for i in designs]
            fit[f"{preset_name}|{slab}"] = {
                "real_p99_median": float(np.median(real_p99)), "real_p99": real_p99,
                "simulated_p99_median_as_rendered": float(np.median(sim_p99)), "simulated_p99_as_rendered": sim_p99,
                "factor": float(np.median(real_p99) / np.median(sim_p99)),
            }
    return fit


def how(plan: dict, fit: dict) -> dict:
    """What a reader of the key needs to know about the making of the tiles."""
    return {
        "tiles": f"{pc.TILE} x {pc.TILE} pixels, 8-bit grey PNG stored without compression (every file has the same size), no text, no border, no metadata. "
                 f"Chain for every tile: device grid (Topcon 320 x 320, Zeiss 300 x 300) -> {pc.CROP} pixels cut from every side -> bicubic resampling. "
                 "A tile shows the middle 2.85 mm (Topcon) or 2.84 mm (Zeiss) of a 3 x 3 mm scan.",
        "order": f"one shuffle of the 64 tiles, numpy default_rng({SHUFFLE_SEED}).permutation; files written in the order of their numbers",
        "simulated": "Networks of the three designs (seed 2001 and seed 57, 3 mm fields at the fovea) and the two stand-in networks, through the copy of the instrument prototype "
                     "in judging/instrument (md5 in panel_work/renders/*/render.json) with its presets triton_3mm and plex_3mm, default strengths (Strengths()), "
                     "one instrument seed and one field centre per eye and preset for every design. Speeds of the networks are used as given.",
        "slabs": "By bed label, one rule for every network (the designs give their layers in three forms, the stand-in gives none): superficial slab = beds 0 and 1, "
                 "deep slab = beds 2 and 3, projections removed as the preset does (residual share). Tissue voxels belong to the slab that the preset's own rule gives them in the "
                 "instrument's own layer model (flat layers, a pit inside the avascular zone of the network), so the background of a slab is the one the preset was fitted with; "
                 "a voxel in which beam and gate see 1 % of lumen or more belongs to the slab of the beds seen most in it, wherever it lies; a piece with label 4 counts with the beds "
                 "above or below the surface midway between the beds (panel_work/scripts/panel_render.py).",
        "field_centre": "A real scan is not centred on the fovea. Each simulated eye has, per device, the displacement of one real candidate scan drawn at random "
                        f"(seed {plan['seed']}); see fovea_in_picture_mm. Real scans were taken only if their fovea lies within {plan['rule']['reach_mm']} mm of the centre on both axes.",
        "real": f"OCTAGON health_labeled, 3 x 3 mm, right eyes: {plan['octagon_candidates']} candidates of 18, 8 drawn. AROMA 3 x 3 mm, graded Good, right eyes, one scan per person: "
                f"{plan['aroma_candidates']} candidates of {plan['aroma_good_right']}, 8 drawn. Candidates: fovea within reach (above), sharpness at least "
                f"{plan['rule']['sharpness_share_of_median']} of the median of the set. Real grey levels are not changed.",
        "jpeg": "Every OCTAGON file has been through JPEG of quality 75 (the TIFF files too). Simulated Topcon slabs pass the same step at the device grid; Zeiss slabs, real or simulated, pass none.",
        "display_factor": {
            "what": "Simulated slabs are exported by the instrument's own export step with the preset's display scale times one factor per device and kind of slab, the same for "
                    "every design and the stand-in: median 99th percentile of the eight real slabs over that of the six design slabs as rendered.",
            "factors": {k: round(v["factor"], 4) for k, v in fit.items()},
            "p99_real_median": {k: v["real_p99_median"] for k, v in fit.items()},
            "p99_simulated_median_as_rendered": {k: v["simulated_p99_median_as_rendered"] for k, v in fit.items()},
        },
        "alternatives": "panel_work/alternatives/: as_rendered (display factor 1); intermediate_in_superficial (beds 0-2 in the superficial slab, bed 3 alone in the deep slab, "
                        "as the presets' own depth rules would cut in the designs' own layers); speeds_ignored (every lumen saturated: the networks without their flow); "
                        "red_cell_speed (the speed of the red cells, speed x radius^2 / (radius - 0.9 um)^2, in place of the mean over the lumen: the instrument's reference "
                        "speed is one of red cells). Same tile numbers and same real tiles; this key applies but for the display factors, which are in panel_work/assemble_record.json.",
        "records": "panel_work/LOG.md (running log), plan.json, display_fit.json, assemble_record.json, trivial_check.json, renders/*/render.json",
    }


def main() -> None:
    plan = json.loads((pc.WORK / "plan.json").read_text())
    real, simulated = real_items(plan), simulated_items(plan)
    items = real + simulated
    order = np.random.default_rng(SHUFFLE_SEED).permutation(len(items))
    tiles_dir, key_dir = pc.JUDGING / "tiles", pc.JUDGING / "key"
    for folder in (tiles_dir, key_dir):
        folder.mkdir(parents=True, exist_ok=True)
        if any(folder.iterdir()):
            raise SystemExit(f"{folder} is not empty: move its content away first")
    fits, record = {}, {"shuffle_seed": SHUFFLE_SEED, "tile_px": pc.TILE, "crop_px": pc.CROP, "variants": {}}
    for variant, (superficial, deep, fitted, renders) in VARIANTS.items():
        names = (superficial, deep)
        missing = [n for n in pc.NETWORKS if not n.startswith("standin") for q in pc.DEVICES if not (pc.WORK / renders / f"{n}__{q}" / "render.json").exists()]
        if missing:
            print(f"variant {variant} left out: {len(missing)} renders missing in {renders}")
            continue
        fit = fit_display(real, simulated, names, renders)
        fits[variant] = fit
        out_dir = tiles_dir if variant == "panel" else pc.WORK / "alternatives" / variant
        out_dir.mkdir(parents=True, exist_ok=True)
        rows = []
        for number, index in enumerate(order, start=1):
            item = items[index]
            name = f"tile_{number:03d}.png"
            if item["real_or_simulated"] == "real":
                native = pc.read_grey(item["path"])
                factor, jpeg = None, False
            else:
                render_name = names[list(pc.SLABS).index(item["slab"])]
                factor = fit[f"{item['preset']}|{item['slab']}"]["factor"] if fitted else 1.0
                native = export_slab(item["network"], item["preset"], render_name, factor, renders)
                jpeg = item["device"] == "Topcon"
                if jpeg:
                    native = pc.jpeg_step(native)
            expected = 320 if item["device"] == "Topcon" else 300
            if native.shape != (expected, expected):
                raise ValueError(f"{name}: {native.shape}")
            pc.save_tile(pc.tile_from_native(native), out_dir / name)
            row = {k: v for k, v in item.items() if k != "path"}
            row.update({"tile": name, "display_factor": factor, "jpeg_step_applied_here": jpeg, "native_px": expected, "jpeg_trace_native": round(pc.jpeg_trace(native), 4),
                        "native_mean": float(native.mean()), "native_p99": float(np.percentile(native, 99))})
            rows.append(row)
        record["variants"][variant] = {"folder": str(out_dir), "slabs_of_the_render": {"superficial": superficial, "deep": deep}, "display_fitted": fitted, "renders": renders,
                                       "display_factors": {k: (v["factor"] if fitted else 1.0) for k, v in fit.items()}, "tiles": rows}
        if variant == "panel":
            manifest = [{"file": row["tile"], "slab": row["slab"], "field": "3 x 3 mm"} for row in rows]
            (tiles_dir / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
            panel_rows = rows
    (pc.WORK / "display_fit.json").write_text(json.dumps(fits, indent=1))
    (pc.WORK / "assemble_record.json").write_text(json.dumps(record, indent=1))
    key = {
        "what": "Key of the blind panel of the capillary designs. Raters must not see this file or anything else outside the tiles folder.",
        "tiles": [
            {
                "tile": row["tile"], "real_or_simulated": row["real_or_simulated"], "source": row["source"], "design": row["design"], "eye": row["eye"],
                "instrument": row["instrument"], "preset": row["preset"], "slab": row["slab"], "device": row["device"],
                "instrument_seed": row.get("instrument_seed"), "field_centre_mm": row.get("field_centre_mm"), "fovea_in_picture_mm": row["fovea_in_picture_mm"],
                "display_factor": row["display_factor"], "jpeg_step_applied_here": row["jpeg_step_applied_here"],
            }
            for row in panel_rows
        ],
        "how": how(plan, fits["panel"]),
    }
    (key_dir / "key.json").write_text(json.dumps(key, indent=1) + "\n")
    counts = {}
    for row in panel_rows:
        label = (row["real_or_simulated"], row["design"] or row["source"].split(" ")[0], row["device"], row["slab"])
        counts[label] = counts.get(label, 0) + 1
    print(len(panel_rows), "tiles")
    for label, n in sorted(counts.items()):
        print("  ", label, n)
    for variant, fit in fits.items():
        print(variant, {k: (round(v["real_p99_median"], 1), round(v["simulated_p99_median_as_rendered"], 1), round(v["factor"], 3)) for k, v in fit.items()})
    digest = hashlib.sha256(b"".join((tiles_dir / row["tile"]).read_bytes() for row in panel_rows)).hexdigest()
    print("sha256 of the tiles in order:", digest)


if __name__ == "__main__":
    main()
