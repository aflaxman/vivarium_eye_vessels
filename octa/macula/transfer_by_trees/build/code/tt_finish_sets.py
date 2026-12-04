"""meta.json of the twelve sets (and of the source pictures in round 2's layout), and the statistics of their labels.

    /opt/vev/bin/python -I -B code/tt_finish_sets.py            every root that is complete

A set gets its meta.json only when it is complete: 96 pictures of the 24 eyes with every label of its recipe and a
label record of every eye. The meta.json has the keys of the set it copies (octa/grader/sets/<name>/meta.json: the
entries of round 2's meta and the grader stage's), written by the same code where that code can be called
(round 2's `finish_sets.meta_of`, the grader stage's `make_sets.describe`), and beside them what is this experiment's:
the kind of trees, the variant file and its parameters, the eyes, the renderer by checksum, the name
`tbt_<ROOT>_<set it copies>`.

Also written: work/set_statistics.json: per root and set the mean and SD between pictures of every label measure (from
the label records), beside the same measures of the copied sets (octa/grader/out/sets/<name>.json).
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tt_paths as tp  # noqa: E402

import numpy as np  # noqa: E402

TREES = {
    "U": "U: the engine as it is (every parameter at its default; the patched copy with its option off, which is the pinned engine to the last bit)",
    "S": "S: the studied closing stage of the engine study (variants/S.json)",
    "Bs": "B*: the bounded closing stage with a slack of 0.3 (variants/Bs.json), stopped at 40 rounds exactly; under the slack the eye depends on the round at which the stage is stopped",
}


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def flatten(row: dict, prefix: str = "") -> dict:
    out = {}
    for key, value in row.items():
        if isinstance(value, dict):
            out.update(flatten(value, f"{prefix}{key}."))
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            out[f"{prefix}{key}"] = float(value)
    return out


def stats(rows: list[dict]) -> dict:
    keys = sorted({k for r in rows for k in r})
    out = {}
    for k in keys:
        v = np.array([r[k] for r in rows if k in r and np.isfinite(r[k])], float)
        if v.size:
            out[k] = {"mean": float(v.mean()), "sd": float(v.std(ddof=1)) if v.size > 1 else 0.0, "n": int(v.size)}
    return out


def finish(root: str, statistics: dict) -> bool:
    variant = tp.VARIANT_OF[root]
    c = tp.patch_round2_common(root)
    samples = tp.all_samples()
    records = {}
    for seed in tp.SEEDS:
        path = c.RECORDS / f"labels_e{seed}.json"
        if not path.exists():
            print(f"{root}: eye {seed} has no label record; the root is not complete")
            return False
        records[seed] = json.loads(path.read_text())
    import finish_sets as FS  # round 2's

    variant_file = tp.BOUNDED / "variants" / f"{variant}.json"
    eyes_text = (f"seeds {tp.SEEDS[0]} to {tp.SEEDS[-1]} ({len(tp.SEEDS)} eyes that no stage had used), grown once each by the patched copy of the engine (octa/macula/bounded/build/src) and closed "
                 f"under variants/{variant}.json; field 3 x 3 mm at the fovea; the same eyes for U, S and B*")
    instrument = (f"renderer of round 2 in its first version, the one the copied sets were made with (octa/round3/render_v1/octa_render.py, SHA-256 {tp.RENDER_SHA256}), used as it is, "
                  f"device angiovue_3mm: 304 px at 9.87 um, no motion; form 'all' of the renderer: every capillary at full signal")
    source_meta = {}
    for slab in ("svc", "inner", "dvc"):
        name = c.set_name(tp.DESIGN, tp.FORM, slab)
        folder = c.HOME / name
        missing = FS.complete(folder, c.SLABS[slab]["labels"])
        if missing:
            print(f"{root}: {name} is not complete: {missing[:3]}")
            return False
        meta = FS.meta_of(name, {}, {})
        meta.update(eyes=eyes_text, instrument=instrument, trees=TREES[variant], source="octa/macula/transfer_by_trees: the source pictures of one kind of trees, in round 2's layout "
                    "(its own labels are round 2's and are used by no set of this experiment)")
        meta["samples"] = meta["samples"].replace("6322", str(tp.SEEDS[21])).replace("6324", str(tp.SEEDS[23]))
        c.write_json(folder / "meta.json", meta)
        source_meta[slab] = meta
    sys.path.insert(0, str(tp.GRADER / "code"))
    import make_sets as M  # the grader stage's (describe, variants_for)
    import rules as GR

    doc = json.loads(GR.RULES_JSON.read_text())
    lumen = records[tp.SEEDS[0]]["lumen_rule"]
    code = records[tp.SEEDS[0]]["code_sha256"]
    same_code = all(r["code_sha256"] == code for r in records.values())
    for set_name, spec in tp.SETS_OF.items():
        folder = tp.SETS / root / set_name
        for sub in ("images",) + tuple(f"labels/{n}" for n in spec["labels"]):
            have = sorted(p.stem for p in (folder / sub).glob("*.png"))
            if have != sorted(samples):
                print(f"{root}: {set_name}/{sub} holds {len(have)} files, not the 96 samples")
                return False
        src = source_meta[spec["slab"]]
        meta = {k: src[k] for k in ("layout", "pixel_size_um", "device", "slab", "field_mm", "capillaries", "instrument", "form", "images_show", "eyes", "samples", "mirrored", "validation") if k in src}
        if set_name == "g1lumen_units_inner":
            meta.update(
                labels={"large": (f"NOT a rule of the picture: the large-vessel label CUT BY LUMEN from the truth, by round 2's large2_rule.label_of with round 2's rule file: arteries and veins of both slabs "
                                  f"with a lumen of {lumen['D_STAR_UM']:g} um or more, each drawn sqrt({lumen['WIDTH_W0_UM']:g}^2 + ({lumen['WIDTH_A']:g} x lumen)^2) um less {lumen['STROKE_MARGIN_PX']:g} px wide. "
                                  "The label is made from the network and is the same for every acquisition of an eye.")},
                variant="lumen", labels_differ_between_acquisitions="no: one label per eye", renderer_numbers_in_this_label=lumen,
                variant_reason="the recipe of octa/grader/sets/g1lumen_units_inner: the label cut by lumen on the pictures of the form 'all'")
        else:
            suffix = "s" if set_name.startswith("g1s_") else ""
            p = M.variants_for(spec["slab"], doc)[suffix]
            assert all(records[s]["grader_parameters"][set_name] == p for s in tp.SEEDS), f"{set_name}: the label records were not made with the parameters of the rule file"
            meta["samples"] = meta["samples"].replace("The labels do not depend on the acquisition: one label per eye and form.", "Every acquisition has a label of its own, made from its own picture.")
            variant_doc = doc.get("variants", {}).get(suffix)
            meta.update(labels=M.describe(spec["slab"], p, doc), label_rule_parameters={k: p[k] for k in sorted(p)}, variant=(suffix or "the fitted rule"),
                        variant_reason=(variant_doc["reason"] if variant_doc else "parameters as fitted on the training parts"), rules_fitted_on=doc.get("fitted_on"),
                        labels_differ_between_acquisitions="yes: a label is made from its own picture, noise included")
        meta.update(
            name=tp.tag(root, set_name), images=len(samples), pictures_from=c.set_name(tp.DESIGN, tp.FORM, spec["slab"]), copies_the_recipe_of=f"octa/grader/sets/{set_name}",
            source=f"octa/macula/transfer_by_trees (does the sunburst matter for pre-training?): the recipe of the set {set_name} of the grader stage (bed generator 'units', renderer, device, form, "
                   f"label rule, 96 pictures of 24 eyes, file layout) on eyes whose trees are {TREES[variant]}",
            trees=TREES[variant], trees_root=root, trees_variant_file=str(variant_file), trees_variant_file_sha256=sha(variant_file), trees_parameters=json.loads(variant_file.read_text())["plexus"],
            meant_for_test=spec["test"], code_sha256=code, the_same_code_for_every_eye=same_code,
        )
        c.write_json(folder / "meta.json", meta)
        rows = [flatten(records[int(sid[1:5])]["pictures"][set_name][sid]) for sid in samples]
        statistics.setdefault(set_name, {})[root] = stats(rows)
        (tp.WORK / "out" / root / "sets").mkdir(parents=True, exist_ok=True)
        c.write_json(tp.WORK / "out" / root / "sets" / f"{set_name}.json", dict(set=tp.tag(root, set_name), pictures={sid: records[int(sid[1:5])]["pictures"][set_name][sid] for sid in samples}))
    lumen_rows = [flatten(records[s]["lumen_label"]) for s in tp.SEEDS]
    statistics.setdefault("lumen_label_per_eye", {})[root] = stats(lumen_rows)
    print(f"{root}: meta.json of the four sets written; the same code for every eye: {same_code}")
    return True


def main() -> int:
    statistics: dict = {}
    done = [root for root in tp.ROOTS if finish(root, statistics)]
    for set_name in tp.SETS_OF:  # the copied sets, by the same measures
        path = tp.GRADER / "out" / "sets" / f"{set_name}.json"
        if path.exists():
            pictures = json.loads(path.read_text())["pictures"]
            statistics.setdefault(set_name, {})["copied set (eyes 6301 to 6324)"] = stats([flatten(row) for row in pictures.values()])
    (tp.WORK / "set_statistics.json").write_text(json.dumps(statistics, indent=1))
    print("complete roots:", done)
    return 0 if len(done) == len(tp.ROOTS) else 1


if __name__ == "__main__":
    sys.exit(main())
