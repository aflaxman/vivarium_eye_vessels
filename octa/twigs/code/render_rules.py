"""Render networks under rules through the renderer of round 2 and measure the pictures with spokes.py.

    run.sh code/render_rules.py DESIGN DEVICE --eyes 6001,6002 --rules T0,T1,T1+T6 [--form loss] [--out work/renders]

DESIGN: lobules or fitted (networks of round 2: eyes 6001 to 6008 at 3 mm), or a prefix pattern with {eye}.
DEVICE: triton_3mm or angiovue_3mm. The renderer is the frozen copy under work/renderer/ (see its
SNAPSHOT.txt); mode "judging", no motion; the form "loss" is the renderer's own stand-in loss of
capillaries with the device's calibrated number, the same for every picture. The noise seed of a picture
is its eye, so the pictures of one eye under different rules differ in the rule and in nothing else.

Writes OUT/DESIGN/DEVICE/eye{eye}__{rule}__{form}.png (superficial slab; for rules with T3 also the deep
slab) and one line per picture in OUT/DESIGN__DEVICE.jsonl: the result of spokes.measure with every
crossing put on the vessel of the network it lies on (kept or pathway, lumen class), so that a count can
be split by where it comes from. A picture that is there is not rendered again.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
WORK = HERE.parent / "work"
sys.path.insert(0, str(WORK / "renderer"))
import calibrated  # noqa: E402
import octa_render as R  # noqa: E402

import eyes  # noqa: E402
import spokes  # noqa: E402
import twigs as T  # noqa: E402

sys.path.insert(0, str(spokes.JUDGE))
import realdata as rd  # noqa: E402

ROUND2 = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2")
PREFIX = {"lobules": str(ROUND2 / "lobules/networks/{eye}_fovea3mm"), "fitted": str(ROUND2 / "fitted/networks/{eye}_fovea3mm"), "sprouts": str(ROUND2 / "sprouts/networks/eye{eye}_3mm_fovea")}
CLASSES = ((0.0, 12.0), (12.0, 15.0), (15.0, 18.0), (18.0, 20.0), (20.0, 25.0), (25.0, 1e9))


def attribute(result: dict, net: T.Network, drawn15: T.Drawn, field_mm: float, pixels: int) -> None:
    """Put every crossing on the drawn piece nearest to it (within 25 um): its lumen class in an eye of
    average calibre and whether it is below the cut of 15 um; "bed" if no drawn piece is near."""
    seg, nodes = net.segments, net.nodes
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    a, b = seg["a"].to_numpy()[drawn15.index], seg["b"].to_numpy()[drawn15.index]
    mid = np.c_[0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])]
    finder = cKDTree(mid)
    pitch = field_mm / pixels
    average = drawn15.tree.average_um[drawn15.row]
    lumen = 2000.0 * seg["radius"].to_numpy()[drawn15.index]
    bed = seg["bed"].to_numpy()[drawn15.index]
    for c in result["crossings"]:
        px, py = -field_mm / 2 + (c["col"] + 0.5) * pitch, field_mm / 2 - (c["row"] + 0.5) * pitch
        d, k = finder.query([px, py])
        if d <= 0.025:
            c["on"] = "pathway" if drawn15.pathway[k] else "kept"
            c["average_lumen_um"] = float(average[k])
            c["lumen_um"] = float(lumen[k])
            c["piece_bed"] = int(bed[k])
        else:
            c["on"] = "bed"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("design")
    ap.add_argument("device")
    ap.add_argument("--eyes", default="6001")
    ap.add_argument("--rules", default="T0")
    ap.add_argument("--form", default="loss")
    ap.add_argument("--out", default=str(WORK / "renders"))
    ap.add_argument("--prefix", default=None, help="pattern with {eye} instead of the design's networks")
    ap.add_argument("--options", default="{}", help="JSON of options for twigs.apply")
    ap.add_argument("--tag", default="", help="suffix of the rule name in file names and records (with --options)")
    args = ap.parse_args()
    dev = calibrated.device(args.device)
    out_dir = Path(args.out) / args.design / args.device
    out_dir.mkdir(parents=True, exist_ok=True)
    record_path = Path(args.out) / f"{args.design}__{args.device}.jsonl"
    done = set()
    if record_path.exists():
        for line in record_path.read_text().splitlines():
            item = json.loads(line)
            done.add((item["eye"], item["rule"], item["form"]))
    options = json.loads(args.options)
    if "wavelengths_um" in options:
        options["wavelengths_um"] = tuple(options["wavelengths_um"])
    pattern = args.prefix or PREFIX[args.design]
    for eye_id in [int(e) for e in args.eyes.split(",")]:
        net = None
        for rule in args.rules.split(","):
            name = rule + args.tag
            if (eye_id, name, args.form) in done:
                continue
            start = time.time()
            if net is None:
                net = T.load(pattern.format(eye=eye_id))
                eye = eyes.node_table(eye_id)
                drawn15 = T.drawn_of(net, eye, 15.0)
            changed = T.apply(net, rule, eye, **options)
            rnet = R.Network(changed.nodes, changed.segments, changed.meta, changed.layers or None, f"{args.design}_{eye_id}_{name}", coded=False)
            R.check_network(rnet)
            scene = R.build_scene(rnet, dev, label_layers=False)
            shot = R.render(scene, seed=eye_id, form=args.form)
            img = np.asarray(shot.images["superficial"])
            stem = f"eye{eye_id}__{name}__{args.form}"
            Image.fromarray(img).save(out_dir / f"{stem}.png")
            if "T3" in rule or rule == "T0":
                Image.fromarray(np.asarray(shot.images["deep"])).save(out_dir / f"{stem}__deep.png")
            valid = rd.valid_mask(args.device, img.shape)
            result = spokes.measure(img.astype(float), dev.pitch_um, valid)
            attribute(result, changed, drawn15, dev.field_mm, dev.pixels)
            plain = spokes.plain(result)
            for c, full in zip(plain["crossings"], result["crossings"]):
                for key in ("on", "average_lumen_um", "lumen_um", "piece_bed"):
                    if key in full:
                        c[key] = full[key]
            line = {"design": args.design, "device": args.device, "eye": eye_id, "rule": name, "form": args.form, "seconds": round(time.time() - start, 1), "loss_number": dev.loss_number, **plain}
            with open(record_path, "a") as handle:
                handle.write(json.dumps(line, default=float) + "\n")
            c8 = plain["circles"]["0.80"]
            print(f"{args.design} {args.device} eye {eye_id} {name:16s} {line['seconds']:5.1f} s | on 0.8 mm: stand out {c8['stand_out']:.0f}, spokes {c8['spokes_all_crossings']:.0f}, crossings {c8['crossings']:.0f}", flush=True)
            del scene, shot


if __name__ == "__main__":
    main()
