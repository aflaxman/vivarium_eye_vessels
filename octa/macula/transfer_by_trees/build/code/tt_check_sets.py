"""Checks of the twelve sets.

    /opt/vev/bin/python -I -B code/tt_check_sets.py grader ROOT     the grader stage's own check_sets.main(), unchanged, on the
                                                                   four sets of one root -> work/out/ROOT/check_sets.json
    /opt/vev/bin/python -I -B code/tt_check_sets.py same            do the three sets of a test differ in the trees and in
                                                                   nothing else? -> work/same_but_for_trees.json
    /opt/vev/bin/python -I -B code/tt_check_sets.py twice SEED ...  eyes of root U2 (U built a second time) against root U,
                                                                   file by file, byte for byte -> work/built_twice.json

grader: octa/grader/code/check_sets.py is imported from where it lies; its four folders (the sets, the source pictures,
the kept truth, its output) are pointed at this experiment's folders of ONE root after its modules are loaded (the rule
file it reads stays the grader stage's). It checks, per set: 96 pictures; every picture is its source file byte for
byte; every label decodes, has the size of its picture and holds 0 and 255 only; every label lies on ITS picture and
not on the mirrored one; no marked pixel of `all` more than 2 px from the truth and no marked line pixel off it.

same: from the records of the build (work/records/ROOT/*.json) and the files:
  - the noise seed of every picture is 10 x seed + acquisition in every root (the renderer makes every generator from
    it; the bed generator makes every generator from the seed of the eye; the label rules draw nothing: read in the code);
  - one checksum of every file of the code in every record of every root (renderer, round 2's code, the pilot's
    drawers, the rule files, the grader stage's code, the measuring judge's measures, the bed prototype's files);
  - the same eyes, samples, mirroring, device, form, margin and call of the bed generator in every root;
  - and that the roots DO differ: per eye, are the pictures of two roots different files, and how far apart are the
    labels (Dice of the large-vessel label of S and of B* with U's).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tt_paths as tp  # noqa: E402


def grader(root: str) -> int:
    sys.path.insert(0, str(tp.GRADER / "code"))
    import gpaths as g

    assert Path(g.__file__).resolve().parent == (tp.GRADER / "code").resolve()
    import check_sets as CS  # the grader stage's, with grader.py, make_sets.py, rules.py (RULES_JSON = octa/grader/out/rules.json)
    import rules as GR

    assert GR.RULES_JSON.resolve() == (tp.GRADER / "out" / "rules.json").resolve()
    g.SETS, g.R2SETS, g.KEPT, g.OUT = tp.SETS / root, tp.WORK / "r2" / root, tp.WORK / "kept" / root, tp.WORK / "out" / root
    g.OUT.mkdir(parents=True, exist_ok=True)
    sys.argv = ["check_sets.py"]
    return CS.main()


def same() -> int:
    import numpy as np
    from PIL import Image

    out: dict = {"roots": list(tp.ROOTS), "eyes": list(tp.SEEDS), "checks": []}

    def add(what: str, holds: bool, detail: str = "") -> None:
        out["checks"].append({"check": what, "holds": bool(holds), "detail": detail})
        print(f"[{'ok' if holds else 'FAILS'}] {what}" + (f" ({detail})" if detail else ""))

    render = {r: {s: json.loads((tp.WORK / "records" / r / f"render_{tp.DESIGN}_{tp.FORM}_e{s}.json").read_text()) for s in tp.SEEDS} for r in tp.ROOTS}
    labels = {r: {s: json.loads((tp.WORK / "records" / r / f"labels_e{s}.json").read_text()) for s in tp.SEEDS} for r in tp.ROOTS}
    nets = {r: {s: json.loads((tp.WORK / "records" / r / f"net_{tp.DESIGN}_{s}.json").read_text()) for s in tp.SEEDS} for r in tp.ROOTS}
    eyes = {r: {s: json.loads((tp.WORK / "digests" / f"{s}__{r}.json").read_text()) for s in tp.SEEDS} for r in tp.ROOTS}
    seeds_ok = all([a["noise_seed"] for a in render[r][s]["acquisitions"]] == [10 * s + a for a in tp.acquisitions_of(s)]
                   and [a["renderer_record"]["seed"] for a in render[r][s]["acquisitions"]] == [10 * s + a for a in tp.acquisitions_of(s)] for r in tp.ROOTS for s in tp.SEEDS)
    add("the noise seed of every picture is 10 x seed + acquisition in every root", seeds_ok, f"{sum(len(tp.acquisitions_of(s)) for s in tp.SEEDS)} pictures per root and slab")
    samples_ok = all(render[r][s]["samples"] == [tp.sample_id(s, a) for a in tp.acquisitions_of(s)] and render[r][s]["mirrored"] == (s % 2 == 0) and render[r][s]["device"] == "angiovue_3mm"
                     and render[r][s]["form"] == tp.FORM for r in tp.ROOTS for s in tp.SEEDS)
    add("the same samples, mirroring (even seeds), device and form in every root", samples_ok)
    settings = {json.dumps({k: v for k, v in a["renderer_record"].items() if k not in ("seconds", "replica_left_share", "scene")}, sort_keys=True) for r in tp.ROOTS for s in tp.SEEDS
                for a in render[r][s]["acquisitions"][:1]}
    by_acq = all(json.dumps({k: v for k, v in render[r][s]["acquisitions"][i]["renderer_record"].items() if k not in ("seconds", "replica_left_share")}, sort_keys=True)
                 == json.dumps({k: v for k, v in render["U"][s]["acquisitions"][i]["renderer_record"].items() if k not in ("seconds", "replica_left_share")}, sort_keys=True)
                 for r in tp.ROOTS for s in tp.SEEDS for i in range(len(tp.acquisitions_of(s))))
    add("the renderer's own record of every picture (device, form, seed, mode, plateau gain, white, floor, tails, removal, loss) is the same in every root", by_acq,
        f"{len(settings)} different settings of the first acquisition over all eyes and roots but for the seed")
    code_render = {json.dumps(render[r][s]["code_sha256"], sort_keys=True) for r in tp.ROOTS for s in tp.SEEDS}
    code_labels = {json.dumps(labels[r][s]["code_sha256"], sort_keys=True) for r in tp.ROOTS for s in tp.SEEDS}
    code_proto = {json.dumps(nets[r][s]["prototype_files_sha256"], sort_keys=True) for r in tp.ROOTS for s in tp.SEEDS}
    add("one checksum of every file of the code in every record of every eye and root", len(code_render) == 1 and len(code_labels) == 1 and len(code_proto) == 1,
        f"renderer and round 2's code: {len(code_render)} version; label code and rule files: {len(code_labels)}; bed prototype: {len(code_proto)}")
    stored = json.loads((tp.R2 / "work" / "records" / "net_units_6301.json").read_text())["prototype_files_sha256"]
    add("the bed prototype's files are those of the copied sets' record", json.loads(next(iter(code_proto))) == stored)
    add("the renderer is the file of the copied sets by checksum", json.loads(next(iter(code_render)))["render/octa_render.py"] == tp.RENDER_SHA256 and json.loads(next(iter(code_labels)))["round3/render_v1/octa_render.py"] == tp.RENDER_SHA256)
    calls = {(nets[r][s]["call"].replace(str(s), "SEED"), nets[r][s]["margin_mm"], nets[r][s]["side_mm"], nets[r][s]["eye_from_cache"]) for r in tp.ROOTS for s in tp.SEEDS}
    add("one call of the bed generator in every root, every eye read from this experiment's cache", len(calls) == 1 and next(iter(calls))[3] is True, str(next(iter(calls))))
    rules = {json.dumps([labels[r][s]["lumen_rule"], labels[r][s]["grader_parameters"]], sort_keys=True) for r in tp.ROOTS for s in tp.SEEDS}
    add("one lumen rule and one set of grader parameters in every root", len(rules) == 1)
    variant_ok = all(eyes[r][s]["variant"] == tp.VARIANT_OF[r] and eyes[r][s]["params"] == json.loads((tp.BOUNDED / "variants" / f"{tp.VARIANT_OF[r]}.json").read_text())["plexus"] for r in tp.ROOTS for s in tp.SEEDS)
    add("every eye of a root was closed under the parameters of that root's variant file", variant_ok)
    develop = all(eyes[r][s]["steps"] == eyes["U"][s]["steps"] and eyes[r][s]["sites"] == eyes["U"][s]["sites"] and eyes[r][s]["state"].get("/pts") == eyes["U"][s]["state"].get("/pts")
                  and eyes[r][s]["state"].get("/anat/eye/caliber") == eyes["U"][s]["state"].get("/anat/eye/caliber") for r in tp.ROOTS for s in tp.SEEDS)
    add("in every root an eye has the tissue sites, the steps of development and the caliber trait of the U eye (one development, three closings)", develop)
    # where the roots differ
    differ = {}
    for r in ("S", "Bs"):
        rows = []
        for s in tp.SEEDS:
            sid = tp.sample_id(s, 0)
            row = {}
            for set_name, spec in (("g1lumen_units_inner", "large"), ("g1_units_svc", "all"), ("g1_units_dvc", "thin")):
                a = np.asarray(Image.open(tp.SETS / "U" / set_name / "images" / f"{sid}.png")).astype(int)
                b = np.asarray(Image.open(tp.SETS / r / set_name / "images" / f"{sid}.png")).astype(int)
                la = np.asarray(Image.open(tp.SETS / "U" / set_name / "labels" / spec / f"{sid}.png")) > 127
                lb = np.asarray(Image.open(tp.SETS / r / set_name / "labels" / spec / f"{sid}.png")) > 127
                row[set_name] = {"pixels_of_the_picture_that_differ": float((a != b).mean()), "mean_absolute_grey_difference": float(np.abs(a - b).mean()),
                                 "dice_of_the_label_with_U": float(2 * (la & lb).sum() / max(la.sum() + lb.sum(), 1)), "label_fraction_U": float(la.mean()), "label_fraction": float(lb.mean())}
            rows.append(row)
        differ[r] = {set_name: {k: {"mean": float(np.mean([row[set_name][k] for row in rows])), "min": float(np.min([row[set_name][k] for row in rows])), "max": float(np.max([row[set_name][k] for row in rows]))}
                                for k in rows[0][set_name]} for set_name in rows[0]}
    out["how_far_the_roots_are_from_U_first_acquisition_of_each_eye"] = differ
    add("the pictures of S and of B* are other pictures than U's in every eye", all(differ[r][n]["pixels_of_the_picture_that_differ"]["min"] > 0 for r in differ for n in differ[r]),
        "; ".join(f"{r}: large-vessel label Dice with U {differ[r]['g1lumen_units_inner']['dice_of_the_label_with_U']['mean']:.3f} "
                  f"({differ[r]['g1lumen_units_inner']['dice_of_the_label_with_U']['min']:.3f} to {differ[r]['g1lumen_units_inner']['dice_of_the_label_with_U']['max']:.3f})" for r in differ))
    (tp.WORK / "same_but_for_trees.json").write_text(json.dumps(out, indent=1))
    bad = sum(not c["holds"] for c in out["checks"])
    print("checks that do not hold:", bad)
    return bad


def twice(seeds: list[int]) -> int:
    out, bad = {}, 0
    for seed in seeds:
        rows = {}
        for title, a, b in [(f"work/r2/{n}", tp.WORK / "r2" / "U2" / n, tp.WORK / "r2" / "U" / n) for n in ("r2_units_all_svc", "r2_units_all_inner", "r2_units_all_dvc")] + \
                           [(f"sets/{n}", tp.SETS / "U2" / n, tp.SETS / "U" / n) for n in tp.SETS_OF]:
            files = sorted(p.relative_to(a) for p in a.rglob(f"e{seed}_a*.png"))
            differ = [str(f) for f in files if not (b / f).exists() or (a / f).read_bytes() != (b / f).read_bytes()]
            rows[title] = {"files": len(files), "differ": differ[:5], "same": bool(files) and not differ}
            bad += 0 if rows[title]["same"] else 1
        na = json.loads((tp.WORK / "records" / "U2" / f"net_{tp.DESIGN}_{seed}.json").read_text())["content_sha256"]
        nb = json.loads((tp.WORK / "records" / "U" / f"net_{tp.DESIGN}_{seed}.json").read_text())["content_sha256"]
        rows["network: checksum of what the renderer reads"] = {"same": na == nb}
        bad += 0 if na == nb else 1
        out[str(seed)] = rows
        print(f"eye {seed} built twice: " + "; ".join(f"{k}: {'the same' if v['same'] else 'DIFFERENT'}" + (f" ({v['files']} files)" if "files" in v else "") for k, v in rows.items()))
    (tp.WORK / "built_twice.json").write_text(json.dumps(out, indent=1))
    print("comparisons that differ:", bad)
    return bad


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "grader":
        sys.exit(grader(sys.argv[2]))
    if mode == "same":
        sys.exit(same())
    if mode == "twice":
        sys.exit(twice([int(s) for s in sys.argv[2:]]))
    raise SystemExit("grader ROOT | same | twice SEED ...")
