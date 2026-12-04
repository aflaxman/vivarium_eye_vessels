"""Check of the port: the common renderer as it is and with the patch of this folder (looks by height, the
estimate's law of a look), form "all" without the stand-in loss, measured by the colleague's and the judge's
measures exactly as run_models.py measures the chain of this part.

    python port_check.py DEVICE NET asis|vl|vlprobe [seed]   -> a row per slab in out/port__DEVICE.jsonl, pictures
                                                                under work/renders/DEVICE/renderer_<asis|vl|vlprobe>/

vlprobe: the patched renderer with a form that leaves out the bed of the nerve fibre layer and the drawn
vessels under 15 um (weights of 0), as the last section of the report gives it.

DEVICE: angiovue_3mm, triton_3mm, plex_3mm. NET: a prefix under work/nets (e.g. lobules_6001_3).
A row that exists is not made again."""
from __future__ import annotations

import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[2]
OCTA = HERE.parents[1]
sys.path.insert(0, str(HERE / "code"))
import run_models as rmod  # noqa: E402  (its paths, its measures)

RENDERERS = {"asis": OCTA / "round3" / "render_v1" / "octa_render.py", "vl": Path(__file__).resolve().parent / "octa_render.py"}


def load(which: str):
    spec = importlib.util.spec_from_file_location(f"octa_render_{which}", RENDERERS[which])
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def main() -> None:
    device, net, which = sys.argv[1], sys.argv[2], sys.argv[3]
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    variant = f"renderer_{which}"
    rows_path = rmod.OUT / f"port__{device}.jsonl"
    if rmod.done(rows_path, (variant, net)):
        print(f"{device} {net} {variant}: nothing to do")
        return
    R = load("vl" if which == "vlprobe" else which)
    t0 = time.time()
    network = R.load_network(rmod.NETS / net)
    if which == "vlprobe":  # the stand-in of the report's last section: no bed of the nerve fibre layer, no drawn vessel under 15 um
        seg = network.segments
        out = ((seg["role"] == 0) & (2000 * seg["radius"] < 15)) | ((seg["bed"] == 0) & (seg["role"] != 0))
        scene = R.build_scene(network, device, weights={"probe": 1.0 - out.to_numpy(float)})
    else:
        scene = R.build_scene(network, device, loss_number=0)
    t_scene = time.time() - t0
    t0 = time.time()
    shot = R.render(scene, seed=seed, form="probe" if which == "vlprobe" else "all")
    t_render = time.time() - t0
    folder = rmod.RENDERS / device / variant
    folder.mkdir(parents=True, exist_ok=True)
    pictures = {slab: np.asarray(shot.images[slab]) for slab in ("superficial", "deep", "all")}
    for slab, img in pictures.items():
        Image.fromarray(img).save(folder / f"{net}__s{seed}__{slab}.png")
    um = rmod.pc.rd.UM[device]
    results, reg = rmod.rm.measure_scan(pictures, um, device)
    try:
        m = rmod.mr.measure_scan({k: v.astype(np.float32) for k, v in pictures.items()}, R.DEVICES[device].pitch_um, device)
        judged = {slab: {f"judge_{k}": (float(v[k]) if v.get(k) is not None else None) for k in rmod.JUDGE_KEYS if k in v} for slab, v in m.items()}
    except Exception as error:
        judged = {slab: {"judge_failed": repr(error)} for slab in pictures}
    t0 = time.time()
    lab = R.labels(scene, shot)
    t_labels = time.time() - t0
    visible = {slab: float(lab[f"visible_{slab}"].sum() / max(lab[f"centreline_{slab}"].sum(), 1)) for slab in ("superficial", "deep")}
    visible_capillary = {}
    for slab in ("superficial", "deep"):  # the same on the centre lines of capillaries alone
        lines = np.zeros_like(lab[f"centreline_{slab}"])
        for key, value in lab.items():
            if key.startswith(f"centreline_{slab}_capillary_bed"):
                lines |= value
        visible_capillary[slab] = float((lab[f"visible_{slab}"] & lines).sum() / max(lines.sum(), 1))
    base = {"variant": variant, "net": net, "design": net.split("_")[0], "eye": net.split("_")[1], "device": device, "seed": seed,
            "scene_seconds": round(t_scene, 1), "render_seconds": round(t_render, 1), "label_seconds": round(t_labels, 1), "plateau_gain": shot.record.get("plateau_gain"), "white_v": shot.record.get("white_v"),
            "visible_share": visible, "visible_share_capillary": visible_capillary}
    with rows_path.open("a") as handle:
        for i, (slab, mm) in enumerate(results.items()):
            more = rmod.rb.spread_of(pictures[slab], um, reg["ring"])
            handle.write(json.dumps({**base, "slab": slab, **mm, **{k: v for k, v in more.items() if k.startswith(("spread_", "strand_"))}, **judged.get(slab, {}), "last": i == len(results) - 1}, default=float) + "\n")
    sup = results["superficial"]
    print(f"{device} {net} {variant}: scene {t_scene:.0f} s, render {t_render:.0f} s, labels {t_labels:.0f} s, visible {visible['superficial']:.3f} / {visible['deep']:.3f} (capillary centre lines {visible_capillary['superficial']:.3f} / {visible_capillary['deep']:.3f}) | sup: cut for 15 mm {sup.get('cut_for_15mm')}, rater {sup['cc_rater_rule']:.3f}, bead {sup.get('bead_cv', float('nan')):.3f}, judge ridges {judged['superficial'].get('judge_ridge_brightness_rel')}, grain {judged['superficial'].get('judge_wide_grain_cv')}", flush=True)


if __name__ == "__main__":
    main()
