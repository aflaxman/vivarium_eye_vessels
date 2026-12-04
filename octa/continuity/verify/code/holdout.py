"""The effect of the two instrument changes (the patch I1 + I2 of the model part) on an eye that the model part
never rendered (6006), on three devices, measured by the verifier's code and by the colleague's.

    python holdout.py [DESIGN ...]   -> out/holdout.jsonl (a line per renderer, network, device, form and slab),
                                        pictures under work/holdout/

Renderer as it is: a copy of octa/round2/judging/render/octa_render.py (same bytes as the snapshot the patch was
made against). Patched: that copy with the model part's octa_render_vl.patch applied (identical to the patched
copy the model part delivers). Both under work/patch_check/. Form "all", no stand-in loss, seed 1; for the
patched renderer also the stand-in form of the report's section 13.7 (weights 0 for the bed of the nerve fibre
layer and for drawn vessels under 15 um), called "probe".
Networks: the stored 3 mm fields of round 2 (lobules, sprouts), eye 6006, read only.
"""
from __future__ import annotations

import gc
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code"))
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
import vm  # noqa: E402

import measure_run as mr  # noqa: E402  (the judge)
import pictures as pc  # noqa: E402
import run_measure as rm  # noqa: E402  (the colleague)

WORK = HERE.parent / "work"
OUT = HERE.parent / "out"
PREFIX = {"lobules": OCTA / "round2" / "lobules" / "networks" / "{eye}_fovea3mm", "sprouts": OCTA / "round2" / "sprouts" / "networks" / "eye{eye}_3mm_fovea"}
JUDGE_KEYS = ("V", "ridge_brightness_rel", "ridge_brightness_p10_rel", "ridge_beading_cv", "wide_grain_cv", "grey_p50_rel", "density", "skeleton_mm_per_mm2", "ridge_fwhm_um", "wide_fwhm_um")
CUTS = [0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7]


def load(which: str):
    spec = importlib.util.spec_from_file_location(f"octa_render_{which}", WORK / "patch_check" / which / "octa_render.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def mine(img: np.ndarray, um: float, ring: np.ndarray) -> dict:
    img = np.asarray(img, float)
    w = vm.white(img)
    ridge, bright = vm.ridges(img, um)
    inner = vm.erode(ring)
    cut15, lengths = vm.cut_for_length(ridge, bright, w, um, ring, inner, 15.0, CUTS)
    s04 = vm.ends_and_length(vm.line_set(ridge, bright, 0.4 * w, ring), um, inner)
    t = vm.ends_and_length(vm.line_set(ridge, bright, 0.25 * w, None), um, inner)
    return {"vm_rater": vm.rater_share(img, um), "vm_cut15": cut15, "vm_closed_at_cut15": vm.closed_share(img, um, cut15, w) if np.isfinite(cut15) else None,
            "vm_ends_per_mm_0.4": s04["ends_per_mm"], "vm_length_0.4": s04["length_mm_per_mm2"], "vm_tracer_ends_per_mm": t["ends_per_mm"], "vm_tracer_length": t["length_mm_per_mm2"],
            "vm_bead_cv": vm.bead_cv(bright, ridge & ring, w)["bead_cv"]}


def label_step(lab: dict, img: np.ndarray, slab: str) -> dict:
    """How far a picture and its labels are in step: of the centre-line pixels that the label calls visible, the share
    at which the picture (smoothed with half a pixel, best of the pixel and its 8 neighbours) stays under 0.25 W and
    under 0.4 W; and of the tracer-like lines of the picture (my centre lines at 0.25 W) the share further than 2 px
    from any lumen of the slab."""
    w = vm.white(img)
    bright = ndi.maximum_filter(ndi.gaussian_filter(np.asarray(img, float), 0.5), size=3)
    vis = lab[f"visible_{slab}"]
    cap = np.zeros_like(vis)
    for key, value in lab.items():
        if key.startswith(f"centreline_{slab}_capillary_bed"):
            cap |= value
    out = {"visible_pixels": int(vis.sum()), "visible_share_of_centre_lines": float(vis.sum() / max(lab[f"centreline_{slab}"].sum(), 1))}
    for cut in (0.25, 0.4):
        out[f"visible_under_{cut}W"] = float(np.mean(bright[vis] < cut * w)) if vis.any() else None
        vc = vis & cap
        out[f"visible_capillary_under_{cut}W"] = float(np.mean(bright[vc] < cut * w)) if vc.any() else None
    return out


def main() -> None:
    designs = sys.argv[1:] or ["lobules", "sprouts"]
    eye = "6006"
    OUT.mkdir(exist_ok=True)
    path = OUT / "holdout.jsonl"
    done = set()
    if path.exists():
        done = {(r["renderer"], r["net"], r["device"]) for r in map(json.loads, path.read_text().splitlines()) if r.get("last")}
    for design in designs:
        net_name = f"{design}_{eye}"
        for device in ("triton_3mm", "angiovue_3mm", "plex_3mm"):
            for which in ("asis", "patched"):
                if (which, net_name, device) in done:
                    continue
                R = load(which)
                t0 = time.time()
                network = R.load_network(str(PREFIX[design]).format(eye=eye))
                kwargs = {}
                if which == "patched" and design == "lobules":
                    seg = network.segments
                    out_mask = ((seg["role"] == 0) & (2000 * seg["radius"] < 15)) | ((seg["bed"] == 0) & (seg["role"] != 0))
                    kwargs["weights"] = {"probe": 1.0 - out_mask.to_numpy(float)}
                scene = R.build_scene(network, device, loss_number=0, **kwargs)
                t_scene = time.time() - t0
                um = pc.rd.UM[device]
                rows = []
                for form in ["all"] + list(kwargs.get("weights", {})):
                    t0 = time.time()
                    shot = R.render(scene, seed=1, form=form)
                    t_render = time.time() - t0
                    pictures = {slab: np.asarray(shot.images[slab]) for slab in ("superficial", "deep")}
                    folder = WORK / "holdout" / device
                    folder.mkdir(parents=True, exist_ok=True)
                    for slab, img in pictures.items():
                        Image.fromarray(img).save(folder / f"{net_name}__{which}__{form}__{slab}.png")
                    results, reg = rm.measure_scan(pictures, um, device)
                    try:
                        m = mr.measure_scan({k: v.astype(np.float32) for k, v in pictures.items()}, um, device)
                        judged = {slab: {f"judge_{k}": (float(v[k]) if v.get(k) is not None else None) for k in JUDGE_KEYS if k in v} for slab, v in m.items()}
                    except Exception as error:
                        judged = {slab: {"judge_failed": repr(error)} for slab in pictures}
                    t0 = time.time()
                    lab = R.labels(scene, shot)
                    t_labels = time.time() - t0
                    for slab in ("superficial", "deep"):
                        rows.append({"renderer": which, "net": net_name, "design": design, "eye": eye, "device": device, "form": form, "slab": slab, "scene_seconds": round(t_scene, 1), "render_seconds": round(t_render, 2), "label_seconds": round(t_labels, 2),
                                     "plateau_gain": shot.record.get("plateau_gain"), "white_v": shot.record.get("white_v"), **results[slab], **judged.get(slab, {}), **mine(pictures[slab], um, reg["ring"]),
                                     **{f"label_{k}": v for k, v in label_step(lab, pictures[slab], slab).items()}})
                    del lab, shot
                rows[-1]["last"] = True
                with path.open("a") as handle:
                    for row in rows:
                        handle.write(json.dumps(row, default=float) + "\n")
                sup = rows[0]
                print(f"{net_name} {device} {which}: scene {t_scene:.0f} s, render {rows[0]['render_seconds']} s | sup: cut15 {sup.get('cut_for_15mm')}, rater {sup['cc_rater_rule']:.3f}, tracer ends/mm {sup.get('tr_ends_per_mm'):.2f}, mine {sup['vm_tracer_ends_per_mm']:.2f}", flush=True)
                del scene, network
                gc.collect()


if __name__ == "__main__":
    main()
