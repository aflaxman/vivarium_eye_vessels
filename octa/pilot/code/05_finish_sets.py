"""Stage 5: meta.json of every set, and the table of label fractions.

    /opt/vev/bin/python -I -B 05_finish_sets.py

For every set folder under sets/: checks that all 128 samples are there with every label, writes
meta.json in the layout of the harness (protocol section 6), and measures the labels as the harness
will use them (labels over 127 are vessel; ROSE-1 superficial: thick or thin; ROSE-1 deep: thin grown
by one pixel). Writes work/fractions.json and work/fractions.md (the table that sets.md quotes).
A set that is not complete is reported and gets no meta.json.

It also tests, on the files as they are stored, that every label lies on its picture: the mean grey
value under a label must be higher where the label is than where it would be after a shift of one pixel
up, down, left or right. Counted per set and label: images that pass, of the images whose label is not
empty (mirrored eyes are half of them, so a label that was not flipped with its picture would fail).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from scipy import ndimage  # noqa: E402
from skimage.morphology import skeletonize  # noqa: E402

import common as c  # noqa: E402
import label_rules as lr  # noqa: E402

# labelled fraction of the real set that each policy imitates: test part (results.md) and training part (protocol section 5)
REAL = {
    "all": dict(test=0.389, train=0.434, name="Giarratano"),
    "large": dict(test=0.068, train=0.066, name="OCTA-500 3 mm"),
    "thick_or_thin": dict(test=0.185, train=0.197, name="ROSE-1 superficial (gt)"),
    "deep_thin_grown": dict(test=0.033, train=0.036, name="ROSE-1 deep, lines grown by one pixel"),
}

NETWORK_TEXT = {
    "mesh": "capillary design 'mesh' (prototype with its default parameters)",
    "units": "capillary design 'units' (prototype with its default parameters, margin 0.6 mm)",
    "growth": "capillary design 'growth' (prototype with its default parameters)",
    "trees": "ablation: the drawn arterioles and venules alone, no capillary (tree segments of the mesh network with its depths)",
    "meshnotwigs": "ablation: capillary design 'mesh' on a node table without the twigs thinner than 12 um",
}
INSTRUMENT_TEXT = {
    "physics": "instrument prototype 'physics' (thin volume), preset angiovue_3mm, acquisitions drawn with octa_instrument.randomise",
    "export": "instrument prototype 'export' (picture plane), preset angiovue_3mm, acquisitions drawn with randomise.draw (amount 1, population clinic)",
}
LABEL_TEXT = {
    ("physics", "all"): "The prototype's policy giarratano_all, its own code: every segment of the superficial slab whose peak signal is at least 0.08 of the plateau, "
                        "drawn as wide as the instrument shows it at half height (at least 1.6 px); a pixel is vessel when half of it is covered.",
    ("export", "all"): "The prototype's policy_giarratano (visible_superficial), its own code: every vessel of the superficial slab whose noise-free ridge is above the "
                       "visibility threshold of the scan, as wide as its noise-free cross-section at half height, in the geometry of the first volume.",
    ("physics", "thick"): "The prototype's policy rose_thick, its own code: visible segments of the superficial slab with a lumen of 15 um or more, drawn as wide as the "
                          "instrument shows them (at least 2 px).",
    ("export", "thick"): "The prototype's policy_rose_thick, its own code: arterioles and venules of the superficial slab with a lumen of 9 um or more as strokes of 2.6 px "
                         "joined with their footprint at half height.",
    ("physics", "thin"): "One-pixel centre lines of the vessels that the prototype's policies choose: rose_thin (visible, lumen under 15 um, peak signal 0.35 or more) and, "
                         "as the real thin_gt holds them, the wide vessels of rose_thick. Drawn by the pilot (label_rules.draw_lines).",
    ("export", "thin"): "One-pixel centre lines of the vessels that the prototype's policies choose: policy_rose_thin (the widest capillaries of the superficial slab up to "
                        "10 mm per mm2) and, as the real thin_gt holds them, the wide vessels of policy_rose_thick. Drawn by the pilot (label_rules.draw_lines) in the "
                        "geometry of the first volume.",
    "large": "Rule of the pilot, the same for both instruments (label_rules.large_vessels): every vessel of the superficial slab with a lumen of 19.8 um or more, "
             "as a stroke 2.3 px wide along its centre line; a pixel is vessel when half of it is covered.",
    "deep_thin": "Rule of the pilot, the same for both instruments (label_rules.deep_ring): one-pixel centre lines of every vessel of the deep slab that lies no more "
                 "than 245 um beyond the innermost deep-slab vessel of its direction from the fovea (36 directions): the vessels that border the avascular zone.",
}


def is_mask(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("L")) > 127


def on_its_picture(picture: np.ndarray, label: np.ndarray) -> bool | None:
    """Whether the mean grey under the label is highest without a shift (None: empty label)."""
    if not label.any():
        return None
    here = picture[label].mean()
    return bool(all(here > picture[np.roll(label, shift, axis=axis)].mean() for axis in (0, 1) for shift in (-1, 1)))


def strokes(label: np.ndarray) -> tuple[float, float]:
    """Length of the label's skeleton (mm per mm2 of picture) and the label's area over that length (px):
    how much vessel a pixel label holds and how wide it is drawn, as measure_real_labels.py measures the real ones."""
    per_area = lr.line_length_mm_per_mm2(skeletonize(label))
    length_px = per_area * label.size * lr.PITCH_MM
    return per_area, float(label.sum() / length_px) if length_px > 0 else 0.0


def ring_of_record(network: str, instrument: str, sample: str) -> dict:
    """What the render stage recorded about the deep ring of a sample: radius of the zone's edge, traced length."""
    record = json.loads((c.RECORDS / f"render_{instrument}_{network}_{sample}.json").read_text())
    info = record["info"]
    radius = info["ring"].get("edge_radius_mm_median")
    out = dict(deep_ring_vessels_mm_per_mm2_of_image=float(info["ring_vessels_mm_per_mm2_of_image"]))
    if radius:
        ring_area = np.pi * ((radius + lr.RING_REACH_MM) ** 2 - radius**2)
        out.update(deep_zone_edge_radius_um=1000.0 * radius, deep_ring_vessels_mm_per_mm2_of_ring=float(info["ring_vessels_mm_per_mm2_of_image"] * c.SIDE_MM**2 / ring_area))
    return out


def measure_set(folder: Path, slab: str, network: str = "", instrument: str = "") -> dict | None:
    ids = sorted(p.stem for p in (folder / "images").glob("*.png"))
    expected = sorted(c.sample_id(seed, a) for seed in c.SEEDS for a in range(c.ACQUISITIONS))
    names = c.SVC_LABELS if slab == "svc" else c.DVC_LABELS
    missing = [i for i in expected if i not in ids or any(not (folder / "labels" / n / f"{i}.png").exists() for n in names)]
    if ids != expected or missing:
        return dict(complete=False, images=len(ids), missing=len(missing))
    per_image: dict[str, list[float]] = {}
    grey_mean, sizes = [], set()
    registered = {n: [0, 0] for n in names}  # images whose label lies on the picture, images with a label
    for i in ids:
        image = Image.open(folder / "images" / f"{i}.png")
        sizes.add((image.size, image.mode))
        picture = np.asarray(image).astype(float)
        grey_mean.append(float(picture.mean()))
        labels = {n: is_mask(folder / "labels" / n / f"{i}.png") for n in names}
        for n in names:
            verdict = on_its_picture(picture, labels[n])
            if verdict is not None:
                registered[n][0] += int(verdict)
                registered[n][1] += 1
        if slab == "svc":
            values = dict(all=labels["all"].mean(), large=labels["large"].mean(), thick=labels["thick"].mean(), thin=labels["thin"].mean(),
                          thick_or_thin=(labels["thick"] | labels["thin"]).mean(), thin_off_thick=(labels["thin"] & ~labels["thick"]).mean(),
                          thin_mm_per_mm2=lr.line_length_mm_per_mm2(labels["thin"]), thin_off_thick_mm_per_mm2=lr.line_length_mm_per_mm2(labels["thin"] & ~labels["thick"]))
            for n in ("all", "large", "thick"):
                values[f"{n}_skeleton_mm_per_mm2"], values[f"{n}_width_px"] = strokes(labels[n])
        else:
            grown = ndimage.binary_dilation(labels["thin"], structure=np.ones((3, 3), bool))
            values = dict(deep_thin=labels["thin"].mean(), deep_thin_grown=grown.mean(), deep_thin_mm_per_mm2=lr.line_length_mm_per_mm2(labels["thin"]),
                          empty_label=float(not labels["thin"].any()))
            ring = ring_of_record(network, instrument, i)
            for key, value in ring.items():
                per_image.setdefault(key, []).append(float(value))
        for key, value in values.items():
            per_image.setdefault(key, []).append(float(value))
    validation = ids[-max(1, len(ids) // 10):]
    return dict(
        complete=True, images=len(ids), sizes=sorted(str(s) for s in sizes), validation_ids=validation,
        validation_eyes=sorted({i.split("_")[0] for i in validation}), grey_mean=float(np.mean(grey_mean)), grey_mean_sd_between_images=float(np.std(grey_mean)),
        megabytes=round(sum(p.stat().st_size for p in folder.rglob("*.png")) / 1e6, 1),
        label_on_picture={n: f"{a} of {b}" for n, (a, b) in registered.items()},
        fractions={k: dict(mean=float(np.mean(v)), sd=float(np.std(v)), min=float(np.min(v)), max=float(np.max(v))) for k, v in per_image.items()},
    )


def meta_of(network: str, instrument: str, slab: str, measured: dict) -> dict:
    if slab == "svc":
        labels = {"all": LABEL_TEXT[(instrument, "all")], "large": LABEL_TEXT["large"], "thick": LABEL_TEXT[(instrument, "thick")], "thin": LABEL_TEXT[(instrument, "thin")]}
        shows = "the superficial slab of the AngioVue rule: inner limiting membrane to 9 um above the IPL/INL border"
        tests = ["giarratano", "rose1_svc", "octa500_3m"]
    else:
        labels = {"thin": LABEL_TEXT["deep_thin"]}
        shows = "the deep complex of the AngioVue rule: 9 um above the IPL/INL border to 9 um below the OPL/ONL border, after the projection removal that the acquisition drew"
        tests = ["rose1_dvc"]
    return {
        "layout": "octa-simset-1",
        "name": c.set_name(network, instrument, slab),
        "pixel_size_um": c.PIXEL_UM,
        "device": "optovue_rtvue_xr",
        "slab": slab,
        "labels": labels,
        "field_mm": c.SIDE_MM,
        "source": "pilot of the pre-training test: prototypes of the capillary and instrument designs, not the package (pilot/sets.md)",
        "capillaries": NETWORK_TEXT[network],
        "instrument": INSTRUMENT_TEXT[instrument],
        "images_show": shows,
        "meant_for_tests": tests,
        "eyes": f"seeds {c.SEEDS[0]} to {c.SEEDS[-1]} of vivarium_eye_vessels.retina (32 eyes), field 3 x 3 mm at the fovea",
        "samples": "e<seed>_a<acquisition>: four randomised acquisitions per eye; acquisition seed = 10 * seed + acquisition, the same in every set",
        "mirrored": "eyes with an even seed are flipped left to right (picture and labels)",
        "validation": f"the last tenth of the sorted names are the eyes {', '.join(measured['validation_eyes'])}",
        "images": measured["images"],
        "label_fraction_mean": {k: round(v["mean"], 4) for k, v in measured["fractions"].items()},
        "real_label_fraction": {k: v for k, v in REAL.items() if k in measured["fractions"]},
    }


def main() -> None:
    table = {}
    for network, instrument in c.COMBINATIONS:
        for slab in c.SLABS:
            name = c.set_name(network, instrument, slab)
            folder = c.SETS / name
            if not (folder / "images").is_dir():
                print(f"{name}: not made")
                continue
            measured = measure_set(folder, slab, network, instrument)
            if not measured["complete"]:
                print(f"{name}: NOT COMPLETE, {measured['images']} images, {measured['missing']} samples lack a file; no meta.json written")
                table[name] = measured
                continue
            c.write_json(folder / "meta.json", meta_of(network, instrument, slab, measured))
            table[name] = dict(network=network, instrument=instrument, slab=slab, **measured)
            print(f"{name}: {measured['images']} images {measured['sizes']}, {measured['megabytes']} MB, grey {measured['grey_mean']:.1f};",
                  ", ".join(f"{k} {v['mean']:.4f}" for k, v in measured["fractions"].items()), "; label on its picture:", measured["label_on_picture"])
    c.write_json(c.WORK / "fractions.json", dict(real=REAL, sets=table))

    lines = ["| set | all (Giarratano 0.39; training part 0.43) | large (OCTA-500 0.068) | thick | thin | thick or thin (ROSE-1 superficial 0.185; training part 0.197) | "
             "thin lines, mm/mm2 (ROSE-1 9.9; off the wide vessels 4.5) |", "|---|---|---|---|---|---|---|"]
    for name, row in table.items():
        if row.get("complete") and row["slab"] == "svc":
            f = row["fractions"]
            lines.append(f"| {name} | {f['all']['mean']:.3f} +- {f['all']['sd']:.3f} | {f['large']['mean']:.3f} +- {f['large']['sd']:.3f} | {f['thick']['mean']:.3f} | "
                         f"{f['thin']['mean']:.3f} | {f['thick_or_thin']['mean']:.3f} +- {f['thick_or_thin']['sd']:.3f} | {f['thin_mm_per_mm2']['mean']:.1f}; "
                         f"{f['thin_off_thick_mm_per_mm2']['mean']:.1f} |")
    lines += ["", "| set | deep lines grown by one pixel (ROSE-1 deep 0.033; training part 0.036) | deep lines (0.0087; 0.0094) | deep lines, mm per mm2 of image (1.0; 1.1) | "
              "images with an empty label |", "|---|---|---|---|---|"]
    for name, row in table.items():
        if row.get("complete") and row["slab"] == "dvc":
            f = row["fractions"]
            lines.append(f"| {name} | {f['deep_thin_grown']['mean']:.3f} +- {f['deep_thin_grown']['sd']:.3f} | {f['deep_thin']['mean']:.4f} | "
                         f"{f['deep_thin_mm_per_mm2']['mean']:.2f} | {int(round(f['empty_label']['mean'] * row['images']))} of {row['images']} |")
    (c.WORK / "fractions.md").write_text("\n".join(lines) + "\n")
    print((c.WORK / "fractions.md").read_text())
    done = [r for r in table.values() if r.get("complete")]
    print(f"{len(done)} complete sets, {sum(r['megabytes'] for r in done):.0f} MB of PNG files")


if __name__ == "__main__":
    main()
