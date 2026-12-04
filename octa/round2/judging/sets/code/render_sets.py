"""Networks through the renderer of round 2 (render/octa_render.py, used as it is), device angiovue_3mm:
pictures of the three slabs in every form asked for, the labels, and the files of the sets.

    /opt/vev/bin/python -I -B render_sets.py DESIGN SEED [SEED ...] [--forms loss,all]

For every eye: one scene (geometry, once per network; it serves every form), then for every acquisition
of the eye (common.acquisitions_of; noise seed 10 x seed + acquisition, the same for every design and
form) and every form the three pictures. The labels do not depend on the noise seed (tests.py), so they
are made once per network and form and written beside every acquisition. Even seeds are mirrored left to
right, picture and labels together.

Writes, per form:
  r2_DESIGN_FORM_svc/images, labels/{all,large,thick,thin}     the superficial slab
  r2_DESIGN_FORM_inner/images, labels/large                    the slab of both ("all" of the renderer)
  r2_DESIGN_FORM_dvc/images, labels/thin                       the deep slab
  work/kept/DESIGN/e<seed>__geometry.npz, e<seed>__FORM.npz    the wide vessels' pieces and the noise-free
                                                               pictures, for label rules that are set later
  work/records/render_DESIGN_FORM_e<seed>.json                 written last: an eye and form whose record
                                                               and files exist is skipped
A form that is added later (forms.py) is rendered alone by naming it with --forms.
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # python -I leaves the folder of the script out

import numpy as np  # noqa: E402

import common as c  # noqa: E402
import forms as forms_of  # noqa: E402
import policies as P  # noqa: E402

R = P.R
CODE_SHA = None


def code_sha() -> dict:
    global CODE_SHA
    if CODE_SHA is None:
        CODE_SHA = {
            "render/octa_render.py": c.sha256_file(c.RENDER / "octa_render.py"),
            "pilot/code/label_rules.py": c.sha256_file(c.PILOT_CODE / "label_rules.py"),
            "sets/code/policies.py": c.sha256_file(HERE / "policies.py"),
            "sets/code/forms.py": c.sha256_file(HERE / "forms.py"),
        }
    return CODE_SHA


def files_of(design: str, form: str, sample: str) -> list[Path]:
    out = []
    for slab, spec in c.SLABS.items():
        folder = c.set_dir(design, form, slab)
        out.append(folder / "images" / f"{sample}.png")
        out += [folder / "labels" / name / f"{sample}.png" for name in spec["labels"]]
    return out


def record_path(design: str, form: str, seed: int) -> Path:
    return c.RECORDS / f"render_{design}_{form}_e{seed}.json"


def done(design: str, form: str, seed: int) -> bool:
    if not record_path(design, form, seed).exists():
        return False
    return all(p.exists() for a in c.acquisitions_of(seed) for p in files_of(design, form, c.sample_id(seed, a)))


def kept_geometry(scene, mine, rendered: dict) -> dict:
    """What a later label rule needs of the network without the network: the pieces of every artery and
    vein and of every capillary with a lumen of 9 um or more (picture coordinates as rendered, not
    mirrored), and the geometry labels of the renderer that concern wide vessels."""
    p = scene.pieces
    pick = (p["kind"] != P.CAPILLARY) | (p["radius_um"] >= 4.5)
    out = {
        "row": p["row"][pick].astype(np.int32),
        "ax": p["ax"][pick].astype(np.float32), "ay": p["ay"][pick].astype(np.float32), "bx": p["bx"][pick].astype(np.float32), "by": p["by"][pick].astype(np.float32),
        "radius_um": p["radius_um"][pick].astype(np.float32), "kind": p["kind"][pick].astype(np.int8), "bed": p["bed"][pick].astype(np.int8),
        "slab": mine.slab[pick].astype(np.int8), "depth_um": (1000.0 * mine.depth[pick]).astype(np.float32),
        "in_superficial": p["in_superficial"][pick], "in_deep": p["in_deep"][pick],
        "picked": pick,
    }  # fmt: skip
    for slab in ("superficial", "deep"):
        out[f"calibre_{slab}_half_um"] = np.clip(np.round(2.0 * rendered[f"calibre_{slab}"]), 0, 255).astype(np.uint8)
        large = np.zeros((scene.device.pixels, scene.device.pixels), dtype=np.float32)
        for bed in R.BEDS:
            layer = rendered.get(f"lumen_{slab}_large_bed{bed}")
            if layer is not None:
                large = np.maximum(large, layer)
        out[f"lumen_large_{slab}_255"] = np.round(255.0 * large).astype(np.uint8)
    out["zone_outline"] = np.asarray(rendered["zone_outline"], dtype=bool)
    return out


def kept_form(scene, form: str, rendered: dict, geometry_pick: np.ndarray) -> dict:
    out = {f"noise_free_{slab}": rendered[f"noise_free_{slab}"].astype(np.float16) for slab in R.SLABS}
    for slab in R.SLABS:
        out[f"visible_{slab}"] = np.asarray(rendered[f"visible_{slab}"], dtype=bool)
    out["weight"] = scene.pieces["weight"][form][geometry_pick].astype(np.float16)
    return out


def save_npz(path: Path, arrays: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.stem + ".tmp.npz")
    np.savez_compressed(tmp, **arrays)
    os.replace(tmp, path)


def render_eye(design: str, seed: int, forms: tuple[str, ...]) -> None:
    todo = tuple(f for f in forms if not done(design, f, seed))
    if not todo:
        return
    wall0, cpu0, load0 = time.time(), c.cpu_s(), os.getloadavg()[0]
    prefix = c.network_prefix(design, seed)
    net = R.load_network(prefix)
    scene = forms_of.scene_for(R, net, c.DEVICE, todo)
    t_scene = time.time() - wall0
    mine = P.pieces_as_net(net, scene)
    flip = c.mirrored(seed)
    orient = (lambda array: np.ascontiguousarray(array[:, ::-1])) if flip else (lambda array: array)
    made: dict = {}
    grey: dict = {f: {} for f in todo}
    shots: dict = {f: [] for f in todo}
    t_render = t_labels = 0.0
    for a in c.acquisitions_of(seed):
        sample, nseed = c.sample_id(seed, a), c.noise_seed(seed, a)
        for form in todo:
            start = time.time()
            shot = R.render(scene, nseed, form)
            t_render += time.time() - start
            if form not in made:
                start = time.time()
                rendered = R.labels(scene, shot)
                labels, info = P.make(net, scene, form, rendered, mine)
                made[form] = dict(labels=labels, info=info, fractions=P.fractions(labels), rendered=rendered)
                t_labels += time.time() - start
            labels = made[form]["labels"]
            for slab, spec in c.SLABS.items():
                folder = c.set_dir(design, form, slab)
                picture = shot.images[spec["render"]]
                c.save_png(folder / "images" / f"{sample}.png", orient(picture))
                for name in spec["labels"]:
                    c.save_png(folder / "labels" / name / f"{sample}.png", orient(labels[slab][name]))
                grey[form].setdefault(slab, []).append(dict(sample=sample, mean=float(picture.mean()), median=float(np.median(picture)), p99=float(np.percentile(picture, 99)),
                                                            black_share=float(np.mean(picture == 0)), levels=int(len(np.unique(picture)))))
            shots[form].append(dict(sample=sample, acquisition=a, noise_seed=nseed, renderer_record=shot.record))
    geometry = kept_geometry(scene, mine, made[todo[0]]["rendered"])
    geometry_path = c.KEPT / design / f"e{seed}__geometry.npz"
    if not geometry_path.exists():
        save_npz(geometry_path, geometry)
    counts = {k: v for k, v in scene.counts.items() if k != "bed_coding"}
    for form in todo:
        save_npz(c.KEPT / design / f"e{seed}__{form}.npz", kept_form(scene, form, made[form]["rendered"], geometry["picked"]))
        record = dict(
            design=design, form=form, seed=seed, device=c.DEVICE, mirrored=flip, samples=[s["sample"] for s in shots[form]], acquisitions=shots[form],
            forms_of_the_scene=list(scene.signals), fractions=made[form]["fractions"], info=made[form]["info"], grey=grey[form],
            scene_counts=counts, scene_seconds=scene.seconds, code_sha256=code_sha(),
            seconds=dict(scene_with_reading=round(t_scene, 1), renders_all_forms=round(t_render, 1), labels_all_forms=round(t_labels, 1), all=round(time.time() - wall0, 1)),
            cpu_s=round(c.cpu_s() - cpu0, 1), peak_mb=round(c.peak_mb()), load_start=round(load0, 1),
        )
        c.write_json(record_path(design, form, seed), record)
    f = made[todo[0]]["fractions"]
    c.say("rendered", design, seed, list(todo), f"scene {t_scene:.0f} s renders {t_render:.0f} s labels {t_labels:.0f} s all {time.time() - wall0:.0f} s cpu {c.cpu_s() - cpu0:.0f} s peak {c.peak_mb():.0f} MB load {load0:.1f};",
          f"{todo[0]}: all {f['all']:.3f} large {f['large']:.3f} thick|thin {f['thick_or_thin']:.3f} deep grown {f['deep_thin_grown']:.3f}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("design", choices=sorted(c.DESIGNS))
    parser.add_argument("seeds", type=int, nargs="+")
    parser.add_argument("--forms", default=",".join(c.FORMS))
    args = parser.parse_args()
    for seed in args.seeds:
        render_eye(args.design, seed, tuple(args.forms.split(",")))


if __name__ == "__main__":
    main()
