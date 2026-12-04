"""Pictures and labels of ONE eye on the trees of one root, by the recipe of the four copied sets.

    /opt/vev/bin/python -I -B code/tt_render.py ROOT SEED

Nothing of the recipe is written a second time here: the functions of the stages that made the copied sets are
imported from where they lie, unchanged, and called in their order.

  pictures   round 2's `render_sets.render_eye("units", SEED, ("all",))` (octa/round2/judging/sets/code): one scene of
             the network, device angiovue_3mm, form "all", per acquisition the superficial slab, the deep slab and the
             slab of both; noise seed 10 x SEED + acquisition; even seeds mirrored. The renderer is the one the copied
             sets were made with BY CHECKSUM (octa/round3/render_v1/octa_render.py, 07332c43...), see tt_paths.py.
             It writes the pictures (and round 2's own labels, which no set of this experiment uses) in round 2's
             layout under work/r2/ROOT/r2_units_all_{svc,inner,dvc}, what it keeps of the scene under work/kept/ROOT
             and its record under work/records/ROOT.
  labels     g1lumen_units_inner  `large2_rule.label_of(geometry, weight of the form "loss", rule)` of round 2 with the
                                  rule file of round 2 (work/large2/rule.json: lumen cut 18.2 um, width model, margin),
                                  as `large2_rule.make_sets` calls it; one label per eye; the truth decides it
             g1_units_svc         the grader stage's `make_sets.label_one(picture, "svc", fitted parameters, truth)`:
                                  all, thick, thin, each from its own picture, then the one use of the truth
             g1s_units_svc        the same with the stricter variant "s" of octa/grader/out/rules.json
             g1_units_dvc         `make_sets.label_one(picture, "dvc", fitted parameters, truth)`: thin
             written with the same two functions that wrote the copied sets (common.save_png, make_sets.save_mask)
             into sets/ROOT/<set>/labels/..., the pictures copied byte for byte into sets/ROOT/<set>/images.

The only things that are this experiment's: the folders (tt_paths.patch_round2_common and the three paths of the
grader's gpaths below), the loop over the acquisitions of one eye instead of over a whole set, and that the scene
that render_eye builds is looked at once more for the weights of the form "loss" (round 2 had them from rendering
that form; here only "all" is rendered, and the scene carries both).

work/records/ROOT/labels_e<SEED>.json is written last: an eye that has it is done.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tt_paths as tp  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main() -> None:
    root, seed = sys.argv[1], int(sys.argv[2])
    wall0 = time.time()
    c = tp.patch_round2_common(root)
    done_path = c.RECORDS / f"labels_e{seed}.json"
    if done_path.exists():
        print(root, seed, "has its record; nothing to do")
        return
    import numpy as np
    from PIL import Image

    import forms as forms_of  # round 2's
    import policies as P  # round 2's; loads the renderer from common.RENDER

    assert Path(P.R.__file__).resolve() == (tp.RENDER_V1 / "octa_render.py").resolve(), P.R.__file__
    assert sha(P.R.__file__) == tp.RENDER_SHA256, "the renderer is not the file the copied sets were made with"
    import render_sets as RS  # round 2's

    assert Path(RS.__file__).resolve().parent == tp.R2CODE.resolve()
    box: dict = {}
    scene_for = forms_of.scene_for

    def watched(R, net, device_name, forms):  # noqa: ANN001, ANN202
        box["scene"] = scene_for(R, net, device_name, forms)
        return box["scene"]

    forms_of.scene_for = watched
    try:
        RS.render_eye(tp.DESIGN, seed, (tp.FORM,))
    finally:
        forms_of.scene_for = scene_for
    t_render = time.time() - wall0
    samples = [c.sample_id(seed, a) for a in c.acquisitions_of(seed)]
    kept_dir = c.KEPT / tp.DESIGN
    weight_path = kept_dir / f"e{seed}__lossweight.npz"
    with np.load(kept_dir / f"e{seed}__geometry.npz") as geometry_file:
        picked = geometry_file["picked"]
    if "scene" in box:
        scene = box["scene"]
        assert set(scene.pieces["weight"]) >= {"all", "loss"}, sorted(scene.pieces["weight"])
        assert len(picked) == len(scene.pieces["weight"]["loss"])
        RS.save_npz(weight_path, {"weight_loss": scene.pieces["weight"]["loss"][picked].astype(np.float16), "weight_all": scene.pieces["weight"]["all"][picked].astype(np.float16)})
        del scene
        box.clear()
    assert weight_path.exists(), f"{weight_path} is missing: remove the render record of this eye and render it again"

    # ---- the large-vessel label cut by lumen (g1lumen_units_inner): round 2's large2_rule.label_of, as its make_sets calls it
    import large2_measure as l2m  # round 2's
    import large2_rule as l2  # round 2's

    rule_path = tp.R2 / "work" / "large2" / "rule.json"  # the rule file of round 2 itself, not a copy
    rule = json.loads(rule_path.read_text())
    geometry = l2m.read_geometry(tp.DESIGN, seed)
    with np.load(weight_path) as w:
        weight = w["weight_loss"].astype(float)
    label, lumen_info = l2.label_of(geometry, weight, rule)
    lumen_info.update(fraction=float(label.mean()), capillary_pieces_shown_or_not=int(((2.0 * geometry["radius_um"].astype(float) >= rule["rendered"]["D_STAR_UM"]) & (geometry["kind"] == 3)).sum()))
    flipped = np.ascontiguousarray(label[:, ::-1]) if c.mirrored(seed) else label
    source = c.set_dir(tp.DESIGN, tp.FORM, "inner")
    target = tp.SETS / root / "g1lumen_units_inner"
    (target / "images").mkdir(parents=True, exist_ok=True)
    for sample in samples:
        shutil.copyfile(source / "images" / f"{sample}.png", target / "images" / f"{sample}.png")
        c.save_png(target / "labels" / "large" / f"{sample}.png", flipped)
    t_lumen = time.time() - wall0 - t_render

    # ---- the labels of the grader model (g1_units_svc, g1s_units_svc, g1_units_dvc): the grader stage's make_sets.label_one
    sys.path.insert(0, str(tp.GRADER / "code"))
    import gpaths as g  # the grader stage's

    assert Path(g.__file__).resolve().parent == (tp.GRADER / "code").resolve()
    import make_sets as M  # the grader stage's; with it grader.py and rules.py, whose RULES_JSON is octa/grader/out/rules.json
    import rules as GR

    assert GR.RULES_JSON.resolve() == (tp.GRADER / "out" / "rules.json").resolve()
    g.KEPT = c.KEPT  # make_sets.truth_of reads the kept arrays of THIS root
    g.R2SETS, g.SETS, g.OUT = c.HOME, tp.SETS / root, tp.WORK / "out" / root  # nothing below writes through these; set so that nothing can land in the grader's folder
    doc = json.loads(GR.RULES_JSON.read_text())
    lm = M.lm
    wanted = {"svc": {"": "g1_units_svc", "s": "g1s_units_svc"}, "dvc": {"": "g1_units_dvc"}}
    records: dict = {name: {} for names in wanted.values() for name in names.values()}
    parameters: dict = {}
    t_rules = {}
    for slab, names in wanted.items():
        t0 = time.time()
        sets = M.variants_for(slab, doc)
        source = c.set_dir(tp.DESIGN, tp.FORM, slab)
        truth = M.truth_of(tp.DESIGN, seed, slab)
        for sid in samples:
            picture_path = source / "images" / f"{sid}.png"
            img = np.asarray(Image.open(picture_path)).astype(float)
            cache: dict = {}
            for suffix, name in names.items():
                p = sets[suffix]
                parameters[name] = p
                labels, removed = M.label_one(img, slab, p, truth, cache)
                folder = tp.SETS / root / name
                (folder / "images").mkdir(parents=True, exist_ok=True)
                shutil.copyfile(picture_path, folder / "images" / f"{sid}.png")
                row = dict(removed_by_the_truth=removed)
                for label_name, mask in labels.items():
                    M.save_mask(folder / "labels" / label_name / f"{sid}.png", mask)
                    row[label_name] = M.measures(label_name, mask)
                if slab == "svc":  # as make_sets.main measures a superficial set
                    tiles = lm.tiles_91(labels["all"])
                    beside = [lm.mask_measures(tile) for where, tile in tiles.items() if where != "fovea"]
                    on_fovea = lm.mask_measures(tiles["fovea"])
                    row["all_regions_beside"] = {key: float(np.mean([b[key] for b in beside])) for key in ("fraction", "skeleton_mm_per_mm2", "width_px")}
                    row["all_region_on_fovea"] = {key: float(on_fovea.get(key, np.nan)) for key in ("fraction", "skeleton_mm_per_mm2", "width_px")}
                    row["thick_or_thin_fraction"] = float((labels["thick"] | labels["thin"]).mean())
                    row["thin"]["share_of_line_pixels_on_thick"] = float((labels["thin"] & labels["thick"]).sum() / max(labels["thin"].sum(), 1))
                    off = lm.line_measures(labels["thin"] & ~labels["thick"])
                    row["thin"]["off_thick_mm_per_mm2"] = off["length_mm_per_mm2"]
                records[name][sid] = row
        t_rules[slab] = round(time.time() - t0, 1)
    lumen_mask = flipped
    records["g1lumen_units_inner"] = {sid: dict(large=lm.mask_measures(lumen_mask), removed_by_the_truth={}) for sid in samples}
    code = {
        "round3/render_v1/octa_render.py": sha(P.R.__file__),
        "pilot/code/label_rules.py": sha(c.PILOT_CODE / "label_rules.py"),
        **{f"round2/judging/sets/code/{n}": sha(tp.R2CODE / n) for n in ("common.py", "policies.py", "forms.py", "render_sets.py", "large2_rule.py", "large2_measure.py", "label_measures.py", "apparent.py")},
        "round2/judging/sets/work/large2/rule.json": sha(rule_path),
        **{f"grader/code/{n}": sha(tp.GRADER / "code" / n) for n in ("grader.py", "rules.py", "make_sets.py", "gpaths.py")},
        "grader/out/rules.json": sha(GR.RULES_JSON),
        "design/judging_instrument/measure_code/measures.py": sha(tp.OCTA / "design" / "judging_instrument" / "measure_code" / "measures.py"),
        **{f"transfer_by_trees/build/code/{n}": sha(HERE / n) for n in ("tt_paths.py", "tt_render.py")},
    }
    record = dict(
        root=root, variant=tp.VARIANT_OF[root], seed=seed, samples=samples, mirrored=bool(c.mirrored(seed)), noise_seeds=[c.noise_seed(seed, a) for a in c.acquisitions_of(seed)],
        lumen_label=lumen_info, lumen_rule={"D_STAR_UM": rule["rendered"]["D_STAR_UM"], "WIDTH_W0_UM": rule["rendered"]["WIDTH_W0_UM"], "WIDTH_A": rule["rendered"]["WIDTH_A"],
                                            "STROKE_MARGIN_PX": rule["STROKE_MARGIN_PX"], "MIN_STROKE_PX": rule["MIN_STROKE_PX"]},
        grader_parameters=parameters, pictures=records, code_sha256=code,
        seconds=dict(render_stage=round(t_render, 1), lumen_label=round(t_lumen, 1), grader_rules=t_rules, all=round(time.time() - wall0, 1)), cpu_s=round(c.cpu_s(), 1), peak_mb=round(c.peak_mb()),
        load_average=round(os.getloadavg()[0], 2),
    )
    c.write_json(done_path, record)
    c.say("labelled", root, seed, f"render stage {t_render:.0f} s, lumen label {t_lumen:.1f} s, grader rules {t_rules}, all {time.time() - wall0:.0f} s wall, {c.cpu_s():.0f} s CPU, peak {c.peak_mb():.0f} MB;",
          f"large {lumen_info['fraction']:.4f} of the picture, {lumen_info['mm_per_mm2']:.2f} mm/mm2, capillary pieces {lumen_info['capillary_pieces']}")


if __name__ == "__main__":
    main()
