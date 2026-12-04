"""meta.json of every set, in the layout of the harness (eval/protocol.md, section 6).

    /opt/vev/bin/python -I -B finish_sets.py [NAME ...]        every set folder r2_*, or the named ones

A set gets its meta.json only when it is complete: every sample of common.all_samples() with its picture
and every label of its slab (a set of the second rule: the picture and labels/large). The form of a set is
read from its name and described by FORM_TEXT; a form that is added later needs one line there. The measures
of the labels are taken from work/set_labels.json (measure_labels.py sets) when it has the set; the real
ones from work/real_labels.json (training parts only; no number of a validation or test part is quoted).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common as c  # noqa: E402

FORM_TEXT = {
    "loss": "form 'loss' of the renderer: after its stand-in loss of capillaries (rule 'graded', number 0.6525 for angiovue_3mm: each capillary strand keeps a share of its signal that a hash of its place gives; arteries and veins keep theirs)",
    "all": "form 'all' of the renderer: every capillary at full signal",
}
DESIGN_TEXT = {
    "units": "capillary design 'units' of round 1 (octa/design/units/proto, default parameters, its own margin of 0.6 mm), as delivered",
    "lobules": "capillary design 'lobules' of round 2 (octa/round2/lobules/proto, default parameters, margin 0.4 mm), as delivered",
    "sprouts": "capillary design 'sprouts' of round 2 (octa/round2/sprouts/proto, default parameters, margin 0.4 mm), as delivered",
    "fitted": "capillary design 'fitted' of round 2 (octa/round2/fitted/proto, default parameters, margin 0.6 mm; the field proper is used), as delivered",
}
SLAB_TEXT = {
    "svc": "the superficial slab of the renderer's AngioVue: bed-coded depths above 100 um (nerve fibre layer and superficial bed)",
    "inner": "the slab of both of the renderer's AngioVue (its 'all'): bed-coded depths to 190 um, superficial and deep slab in one maximum projection, as the images of OCTA-500 are (ILM to OPL)",
    "dvc": "the deep slab of the renderer's AngioVue: bed-coded depths from 100 to 190 um (intermediate and deep bed), after its removal of projections",
}
TESTS = {"svc": ["giarratano", "rose1_svc"], "inner": ["octa500_3m"], "dvc": ["rose1_dvc"]}
SLAB_OF_VESSEL = "A vessel belongs to the slab that holds the middle of its axis by the renderer's bed-coded depth."
LABEL_TEXT = {
    ("svc", "all"): "The renderer's own label traced_superficial, as it gives it: every vessel of the superficial slab whose expected ridge in this form stands above the static noise there "
                    "(97.5th percentile, at least one grey level), as a stroke 1.60 px wide along it, or its lumen where that is wider.",
    ("svc", "large"): "Rule of the pilot, as it stands (pilot/code/label_rules.py: large_vessels, draw_strokes): every vessel of the superficial slab with a lumen of 19.8 um or more, as a stroke "
                      "2.3 px wide along its centre line; a pixel is vessel when half of it is covered. " + SLAB_OF_VESSEL,
    ("svc", "thick"): "Policy of the pilot's picture-plane instrument (policy_rose_thick), carried to the renderer: arteries and veins of the superficial slab with a lumen of 9 um or more as "
                      "strokes 2.6 px wide, joined with their footprint (noise-free signal of the slab at half of the plateau or more, within the lumen and one pixel beyond it).",
    ("svc", "thin"): "One-pixel centre lines (the pilot's draw_lines, thinned) of the vessels of labels/thick and of the widest capillaries of the superficial slab that this form shows, up to "
                     "9.9 mm per mm2 (the pilot's picture-plane policy_rose_thin with the length of the thin lines of the 25 ROSE-1 training labels).",
    ("inner", "large"): "Rule of the pilot, as it stands (pilot/code/label_rules.py: large_vessels, draw_strokes), on the slab that the picture shows: every vessel of the superficial or the deep "
                        "slab with a lumen of 19.8 um or more, as a stroke 2.3 px wide along its centre line; a pixel is vessel when half of it is covered. " + SLAB_OF_VESSEL,
    ("dvc", "thin"): "Rule of the pilot, as it stands (pilot/code/label_rules.py: deep_ring, draw_lines): one-pixel centre lines of every vessel of the deep slab that this form shows and that lies "
                     "no more than 245 um beyond the innermost deep-slab vessel of its direction from the fovea (36 directions). " + SLAB_OF_VESSEL,
}


def large2_text() -> str:
    rule = json.loads((c.WORK / "large2" / "rule.json").read_text())
    r = rule["rendered"]
    return (f"Second rule (sets/code/large2_rule.py): arteries and veins of the superficial or the deep slab from the lumen at which the rendered pictures show a ridge as bright as the "
            f"vessels of which the graders of OCTA-500 marked half ({rule['Z_STAR']} SDs of the picture above its mean; training part, eyes 10301 to 10440): {r['D_STAR_UM']} um in these "
            f"pictures; each drawn as wide as the pictures show a vessel of its lumen at half height, less the graders' margin of {rule['STROKE_MARGIN_PX']} px (same training part), "
            f"with the pilot's draw_strokes.")


def parse(name: str) -> tuple[str, str, str, bool]:
    parts = name.split("_")
    second = parts[-1] == "large2"
    if second:
        parts = parts[:-1]
    if len(parts) != 4 or parts[0] != "r2" or parts[1] not in c.DESIGNS or parts[3] not in c.SLABS:
        raise ValueError(f"{name}: not a set of this task (r2_<design>_<form>_<slab>[_large2])")
    return parts[1], parts[2], parts[3], second


def complete(folder: Path, labels: tuple[str, ...]) -> list[str]:
    missing = []
    for sample in c.all_samples():
        for path in [folder / "images" / f"{sample}.png"] + [folder / "labels" / n / f"{sample}.png" for n in labels]:
            if not path.exists():
                missing.append(str(path.relative_to(folder)))
    extra = sorted({p.stem for p in (folder / "images").glob("*.png")} - set(c.all_samples()))
    return missing + [f"images/{e}.png: not a sample of the list" for e in extra]


def code_sha() -> dict:
    out = {"render/octa_render.py": c.sha256_file(c.RENDER / "octa_render.py"), "pilot/code/label_rules.py": c.sha256_file(c.PILOT_CODE / "label_rules.py")}
    for name in ("policies.py", "forms.py", "render_sets.py", "common.py", "large2_rule.py", "apparent.py"):
        out[f"sets/code/{name}"] = c.sha256_file(HERE / name)
    return out


def meta_of(name: str, measured: dict, real: dict) -> dict:
    design, form, slab, second = parse(name)
    labels = ("large",) if second else c.SLABS[slab]["labels"]
    samples = c.all_samples()
    validation = samples[-(len(samples) // 10):]
    meta = {
        "layout": "octa-simset-1",
        "name": name,
        "pixel_size_um": c.PIXEL_UM,
        "device": c.HARNESS_DEVICE,
        "slab": c.SLABS[slab]["harness"],
        "labels": {n: (large2_text() if second else LABEL_TEXT[(slab, n)]) for n in labels},
        "field_mm": c.SIDE_MM,
        "source": "training sets of round 2 for the main test (octa/round2/judging/sets/README.md): prototypes of the capillary designs through the renderer of round 2, not the package",
        "capillaries": DESIGN_TEXT[design],
        "instrument": f"renderer of round 2 (octa/round2/judging/render/octa_render.py, used as it is), device {c.DEVICE}: 304 px at 9.87 um, no motion; {FORM_TEXT.get(form, 'form ' + repr(form))}",
        "form": form,
        "images_show": SLAB_TEXT[slab],
        "meant_for_tests": TESTS[slab],
        "eyes": f"seeds {c.SEEDS[0]} to {c.SEEDS[-1]} on the pinned engine ({len(c.SEEDS)} eyes), field 3 x 3 mm at the fovea; the same eyes in every design",
        "samples": "e<seed>_a<acquisition>: four acquisitions per eye, three of eye 6322 and five of eye 6324; noise seed = 10 * seed + acquisition, the same in every design, form and slab. "
                   "The labels do not depend on the acquisition: one label per eye and form.",
        "mirrored": "eyes with an even seed are flipped left to right (picture and labels)",
        "validation": f"the last tenth of the sorted names ({len(validation)} pictures) are the eyes " + " and ".join(sorted({"e" + v[1:5] for v in validation})) + ", whole; no eye is on both sides",
        "images": len(samples),
        "real_labels_measured_on": "training parts only (Giarratano regions 1 to 21, ROSE-1 train folder 01 to 25, OCTA-500 eyes 10301 to 10440)",
        "code_sha256": code_sha(),
    }
    if second:
        meta["pictures_of"] = name[: -len("_large2")] + " (the same files; only labels/large differs)"
    entry = measured.get(name)
    if entry:
        meta["label_measures_mean"] = {label: {k: round(v["mean"], 4) for k, v in entry[label].items() if isinstance(v, dict)} for label in labels if label in entry}
    wanted = {"all": "giarratano_all", "large": "octa500_large", "thick": "rose1_svc_thick", "thin": "rose1_dvc_thin" if slab == "dvc" else "rose1_svc_thin"}
    real_part = {}
    for label in labels:
        e = real.get(wanted[label])
        if e is None:
            continue
        e = e if "n" in e else e["all_regions"]
        real_part[label] = dict(real_set=wanted[label], **{k: round(v["mean"], 4) for k, v in e.items() if isinstance(v, dict)})
    if slab == "svc" and "rose1_svc_thick_or_thin" in real:
        real_part["thick_or_thin"] = dict(real_set="rose1_svc (gt)", fraction=round(real["rose1_svc_thick_or_thin"]["fraction"]["mean"], 4))
    meta["real_training_labels_mean"] = real_part
    return meta


def main() -> int:
    names = sys.argv[1:] or sorted(p.name for p in c.HOME.glob("r2_*") if p.is_dir())
    measured_path, real_path = c.WORK / "set_labels.json", c.WORK / "real_labels.json"
    measured = json.loads(measured_path.read_text()) if measured_path.exists() else {}
    real = json.loads(real_path.read_text()) if real_path.exists() else {}
    incomplete = 0
    for name in names:
        design, form, slab, second = parse(name)
        folder = c.HOME / name
        missing = complete(folder, ("large",) if second else c.SLABS[slab]["labels"])
        if missing:
            incomplete += 1
            c.say(f"{name}: NOT complete, no meta.json: {len(missing)} files missing or foreign, e.g. {missing[:3]}")
            continue
        c.write_json(folder / "meta.json", meta_of(name, measured, real))
        c.say(f"{name}: meta.json written ({len(c.all_samples())} samples)")
    return incomplete


if __name__ == "__main__":
    sys.exit(main())
