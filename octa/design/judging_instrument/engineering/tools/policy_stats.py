"""The policy labels of a prototype measured like the public labels, and written as a training
set in the folder layout of the evaluation harness (protocol, section 6).

    python [-I -B] policy_stats.py PROTOTYPE OUT_DIR

Six scenes: the two foveal 3 mm fields of each capillary design, AngioVue 3 mm, nominal
acquisition, seed 1. Numbers go to OUT_DIR/policy_PROTOTYPE.json, the sets to
OUT_DIR/simset_PROTOTYPE_{svc,inner,dvc}/, and all labels of the first scene, compressed, to
OUT_DIR/all_labels_PROTOTYPE.npz (to weigh them).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for extra in (str(HERE), "/home/user/vivarium_eye_vessels/src"):
    if extra not in sys.path:
        sys.path.insert(0, extra)

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import eng_lib as el  # noqa: E402
import label_measures as lm  # noqa: E402

SCENES = ("mesh_fovea3", "mesh_fovea3b", "units_fovea3", "units_fovea3b", "growth_fovea3", "growth_fovea3b")
PRESET = "angiovue_3mm"
UM = 3000.0 / 304.0
WINDOWS = [(106, 106), (16, 106), (196, 106), (106, 16), (106, 196)]  # the foveal 91 px tile and its four neighbours


def giarratano_windows(mask: np.ndarray) -> list[dict]:
    return [lm.measure(mask[r : r + 91, c : c + 91], UM) for r, c in WINDOWS]


def ring(lines: np.ndarray) -> dict:
    yy, xx = np.nonzero(lines)
    if len(yy) == 0:
        return {}
    r = np.hypot(yy - 151.5, xx - 151.5)
    return {"radius_px_p5": float(np.percentile(r, 5)), "radius_px_p50": float(np.percentile(r, 50)), "radius_px_p95": float(np.percentile(r, 95)), "pixels": float(lines.sum())}


def save(folder: Path, sub: str, name: str, array: np.ndarray) -> None:
    target = folder / sub
    target.mkdir(parents=True, exist_ok=True)
    if array.dtype == bool:
        array = array.astype(np.uint8) * 255
    Image.fromarray(array).save(target / f"{name}.png")


def flat(prefix: str, value, out: dict) -> None:
    if isinstance(value, np.ndarray):
        out[prefix] = value
    elif isinstance(value, dict):
        for k, v in value.items():
            flat(f"{prefix}.{k}", v, out)


def main() -> None:
    prototype, out_dir = sys.argv[1], Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    rows: dict = {k: [] for k in ("giarratano", "giarratano_whole_image", "octa500_large", "rose_thick", "rose_thin", "rose_thin_with_wide_centre_lines", "rose_gt", "rose_thin_against_thick", "rose_deep", "rose_deep_ring")}
    sets = {slab: out_dir / f"simset_{prototype}_{slab}" for slab in ("svc", "inner", "dvc")}
    clock = el.Clock()
    for index, network in enumerate(SCENES):
        nodes, segments, meta = el.load(network)
        centre = tuple(meta["field"]["centre"])
        layers = el.design_layers(network, meta)
        if prototype == "physics":
            oi, lb = el.physics_modules()
            preset = oi.PRESETS[PRESET]
            table = lb.response(preset, cache=el.PHYSICS_PROTO / f"response_{preset.name}.json")
            out = oi.render(nodes, segments, layers, preset, centre=centre, seed=1)
            lab = {slab: lb.make(out, layers, preset, slab, meta=meta, centre=centre, table=table) for slab in out["slabs"]}
            pictures = {"svc": out["slabs"]["superficial"]["picture"], "inner": out["slabs"]["all"]["picture"], "dvc": out["slabs"]["deep_complex"]["picture"]}
            everything = lab["superficial"]["giarratano_all"]
            large = lab["all"]["octa500_large"]
            thick, thin = lab["superficial"]["rose_thick"], lab["superficial"]["rose_thin"]
            centre_lines = lab["superficial"]["centreline"]["line"]
            deep = lab["deep_complex"]["rose_thin"]
            how = {
                "all": "thin-volume prototype, policy giarratano_all on the superficial slab",
                "large": "thin-volume prototype, policy octa500_large on the slab of all beds",
                "thick": "thin-volume prototype, policy rose_thick on the superficial slab",
                "thin": "thin-volume prototype, policy rose_thin (capillary centre lines) joined with its centre lines inside rose_thick, because the layout asks for the wide vessels' centre lines too; for the deep set: rose_thin on the deep complex (the prototype has no policy for the ROSE-1 deep label)",
            }
            all_labels: dict = {}
            flat("", lab, all_labels)
        else:
            oi, lb, rz = el.export_modules()
            preset = oi.PRESETS[PRESET]
            scene = oi.Scene(el.flat_depth_nodes(nodes, layers, "ANGIOVUE"), segments, meta, preset)
            shot = oi.render(scene, seed=1)
            full = lb.labels(scene, shot, fine=(index == 0))
            pictures = {"svc": shot.images["superficial"], "inner": shot.images["all"], "dvc": shot.images["deep"]}
            everything = full["policy_giarratano"]
            large = full["policy_octa500_large"]
            thick, thin = full["policy_rose_thick"], full["policy_rose_thin"]
            centre_lines = full["centreline_superficial"] > 0
            deep = full["policy_rose_deep"]
            how = {
                "all": "export prototype, policy_giarratano (the visible vessels of the superficial slab)",
                "large": "export prototype, policy_octa500_large on the slab of all beds",
                "thick": "export prototype, policy_rose_thick",
                "thin": "export prototype, policy_rose_thin (capillary centre lines) joined with its centre lines inside policy_rose_thick, because the layout asks for the wide vessels' centre lines too; for the deep set: policy_rose_deep",
            }
            all_labels = {k: v for k, v in full.items() if isinstance(v, np.ndarray)}
        thin_with_wide = thin | (centre_lines & thick)
        rows["giarratano"] += giarratano_windows(everything)
        rows["giarratano_whole_image"].append(lm.measure(everything, UM))
        rows["octa500_large"].append(lm.measure(large, UM))
        rows["rose_thick"].append(lm.measure(thick, UM))
        rows["rose_thin"].append(lm.measure(thin, UM, lines=True))
        rows["rose_thin_with_wide_centre_lines"].append(lm.measure(thin_with_wide, UM, lines=True))
        rows["rose_gt"].append(lm.measure(thick | thin, UM))
        rows["rose_thin_against_thick"].append({"share_of_thin_inside_thick": float((thin & thick).sum() / max(thin.sum(), 1)), "share_of_joined_thin_inside_thick": float((thin_with_wide & thick).sum() / max(thin_with_wide.sum(), 1))})
        rows["rose_deep"].append(lm.measure(deep, UM, lines=True))
        rows["rose_deep_ring"].append(ring(deep))
        name = f"{network}_s1"
        for slab, picture in pictures.items():
            save(sets[slab], "images", name, picture)
        save(sets["svc"], "labels/all", name, everything)
        save(sets["svc"], "labels/thick", name, thick)
        save(sets["svc"], "labels/thin", name, thin_with_wide)
        save(sets["inner"], "labels/large", name, large)
        save(sets["dvc"], "labels/thin", name, deep)
        if index == 0:
            np.savez_compressed(out_dir / f"all_labels_{prototype}.npz", **{k.strip(".").replace("/", "_"): v for k, v in all_labels.items()})
            raw_bytes, array_count = int(sum(v.nbytes for v in all_labels.values())), len(all_labels)
        print(network, "done", round(clock.lap()[0], 1), "s", flush=True)
    for slab, folder in sets.items():
        used = {"svc": ("all", "thick", "thin"), "inner": ("large",), "dvc": ("thin",)}[slab]
        meta_out = {
            "layout": "octa-simset-1",
            "name": f"eng_{prototype}_{slab}",
            "pixel_size_um": UM,
            "device": "optovue_rtvue_xr",
            "slab": {"svc": "svc", "inner": "inner_retina", "dvc": "dvc"}[slab],
            "labels": {k: how[k] for k in used},
            "field_mm": 3.0,
            "source": f"engineering trial of the {prototype} instrument prototype on the six foveal 3 mm networks of the capillary designs, preset {PRESET}, seed 1",
        }
        (folder / "meta.json").write_text(json.dumps(meta_out, indent=1) + "\n")
    summary = {k: lm.summary(v) for k, v in rows.items()}
    summary["bytes"] = {
        "all_labels_first_scene_npz_compressed": (out_dir / f"all_labels_{prototype}.npz").stat().st_size,
        "all_labels_first_scene_raw": raw_bytes,
        "all_labels_first_scene_arrays": array_count,
        "pictures_png": {slab: int(np.mean([p.stat().st_size for p in (sets[slab] / "images").glob("*.png")])) for slab in sets},
        "policy_labels_png": {f"{slab}/{sub.name}": int(np.mean([p.stat().st_size for p in sub.glob("*.png")])) for slab in sets for sub in (sets[slab] / "labels").iterdir()},
    }
    (out_dir / f"policy_{prototype}.json").write_text(json.dumps(summary, indent=1, default=float))
    for name, s in summary.items():
        if name != "bytes":
            print(name, "n", s["n"], {k: (round(v["median"], 3), round(v["q1"], 3), round(v["q3"], 3)) for k, v in s.items() if isinstance(v, dict)})
    print(summary["bytes"])


if __name__ == "__main__":
    main()
