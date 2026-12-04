"""Render every 3 mm network of a design: three devices, both forms, three slabs, with labels.

    python -B render_design.py DESIGN_FOLDER OUT_DIR [--devices angiovue_3mm,triton_3mm,plex_3mm] [--seeds 1]
                                                     [--eyes 6001,6002] [--no-labels] [--forms all,loss]
                                                     [--drawn-cut-um 15] [--no-nerve-fibre-bed] [--course-rule T6@20]
                                                     [--export NAME]

Version 2: --forms takes the new forms too (vl, vlb); the network switches are those of octa_render.apply_switches
and go into the file names (eye6001~no_nfl+drawnlt15__...) and into every record; without them, and with the
default forms, the files are those of version 1.

A design is a folder with networks/ (and proto/); a network is a prefix in the exchange format
(PREFIX_nodes.parquet, PREFIX_segments.parquet, PREFIX.json, PREFIX_layers.npz). Every prefix under
DESIGN_FOLDER/networks whose description gives a field of 3 mm about the fovea is rendered; the eye is the
`seed` of the description. Files: OUT_DIR/eye<seed>__<device>__<form>__s<noise seed>__<slab>.png, ...__labels.npz
and ...__record.json (octa_render.save), and OUT_DIR/renders.json with the cost of every scene and, per render,
where its labels sit on its pictures (octa_render.registration). A render whose record exists is skipped, so
the command can be run again after a stop. One process, one scene alive at a time.
"""
from __future__ import annotations

import argparse
import json
import resource
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import octa_render as R  # noqa: E402

CHECKED = (("lumen_superficial", "superficial"), ("centreline_superficial", "superficial"), ("visible_superficial", "superficial"), ("traced_superficial", "superficial"), ("lumen_deep", "deep"), ("centreline_deep", "deep"), ("visible_deep", "deep"))


def networks(folder: Path) -> dict[int, Path]:
    """eye -> prefix of its 3 mm network about the fovea."""
    found = {}
    for path in sorted((folder / "networks").glob("*_segments.parquet")):
        prefix = Path(str(path)[: -len("_segments.parquet")])
        description = Path(f"{prefix}.json")
        if not description.exists():
            continue
        meta = json.loads(description.read_text())
        field = meta.get("field", {})
        if abs(float(field.get("side", 0.0)) - 3.0) < 1e-6 and max(abs(float(c)) for c in field.get("centre", [9, 9])) < 1e-6:
            found[int(meta["seed"])] = prefix
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("design_folder")
    parser.add_argument("out_dir")
    parser.add_argument("--devices", default="angiovue_3mm,triton_3mm,plex_3mm")
    parser.add_argument("--seeds", default="1")
    parser.add_argument("--eyes", default="")
    parser.add_argument("--no-labels", action="store_true")
    parser.add_argument("--forms", default="all,loss")
    parser.add_argument("--drawn-cut-um", type=float, default=None)
    parser.add_argument("--no-nerve-fibre-bed", action="store_true")
    parser.add_argument("--course-rule", default=None)
    parser.add_argument("--export", default=None)
    args = parser.parse_args()
    forms = args.forms.split(",")
    switches = R.switch_record(args.drawn_cut_um, not args.no_nerve_fibre_bed, args.course_rule)
    export_of = lambda form: args.export if R.form_parts(form)[0] else None  # noqa: E731
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    found = networks(Path(args.design_folder))
    if args.eyes:
        found = {eye: prefix for eye, prefix in found.items() if eye in {int(e) for e in args.eyes.split(",")}}
    if not found:
        raise SystemExit(f"No 3 mm network at the fovea under {args.design_folder}/networks.")
    seeds = [int(s) for s in args.seeds.split(",")]
    log_path = out / "renders.json"
    log = json.loads(log_path.read_text()) if log_path.exists() else {}
    for eye, prefix in found.items():
        net = None
        for name in args.devices.split(","):
            todo = [(seed, form) for seed in seeds for form in forms if not (out / (R.file_stem(f"eye{eye}", name, form, seed, switches, export_of(form)) + "__record.json")).exists()]
            if not todo:
                continue
            start = time.time()
            net = net or R.apply_switches(R.load_network(prefix), args.drawn_cut_um, not args.no_nerve_fibre_bed, args.course_rule)
            scene = R.build_scene(net, name, label_layers=not args.no_labels, trains="vlb" in forms)
            seconds: dict = {"acquisition": [], "labels": []}
            offsets = {}
            for seed, form in todo:
                shot = R.render(scene, seed, form, export=export_of(form))
                seconds["acquisition"].append(shot.record["seconds"])
                t = time.time()
                arrays = None if args.no_labels else R.labels(scene, shot)
                seconds["labels"].append(round(time.time() - t, 2))
                if arrays is not None:
                    fits = [R.registration(arrays[label], shot.images[slab]) for label, slab in CHECKED]
                    offsets[f"{form}/s{seed}"] = {"largest_offset_px": max(max(abs(f["dx"]), abs(f["dy"])) for f in fits), "least_correlation": min(f["peak"] for f in fits)}
                R.save(shot, out, f"eye{eye}", arrays)
            log[f"eye{eye}{R.switch_tag(switches)}/{name}"] = {
                "prefix": str(prefix), "scene_seconds": scene.seconds, **seconds, "labels_on_pictures": offsets, "switches": scene.switches, "forms": forms,
                "segments_drawn": scene.counts["drawn"], "capillary_strands": scene.counts["capillary_strands"],
                "capillary_pieces_under_half_weight": scene.counts["capillary_pieces_under_half_weight"], "loss_rule": scene.counts["loss_rule"], "loss_number": scene.counts["loss_number"],
                "noise_thickness_from": scene.counts["noise_thickness_from"], "outside_depth_axis": scene.counts["outside_depth_axis"], "bed_coding": scene.counts["bed_coding"], "note": scene.counts.get("note"),
                "peak_memory_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0),
            }  # fmt: skip
            log_path.write_text(json.dumps(log, indent=1, default=float) + "\n")
            print(f"eye {eye}, {name}: {len(todo)} renders in {time.time() - start:.0f} s", flush=True)
            del scene


if __name__ == "__main__":
    main()
