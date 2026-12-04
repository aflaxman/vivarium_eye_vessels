"""What the labels mark, real beside simulated, by one code (label_measures.py).

    /opt/vev/bin/python -I -B measure_labels.py real              -> work/real_labels.json
    /opt/vev/bin/python -I -B measure_labels.py sets [NAME ...]   -> work/set_labels.json  (every set, or the named ones)

real: the TRAINING parts only, read with the harness's loaders (Giarratano regions 1 to 21, OCTA-500 eyes
10301 to 10440, ROSE-1 train folder 01 to 25); no validation or test part is opened. Numbers only: nothing
of a ROSE label is written but means over the 25 labels.
sets: the stored label files of the sets, whole pictures; for labels/all also the regions of 91 x 91 px
that the real labels of that policy are (one on the fovea, four beside it).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import common as c  # noqa: E402
import label_measures as lm  # noqa: E402

ZONE_DISC_PX = 15.0  # a region whose largest label-free disc is larger holds the avascular zone (the real regions: 3.6 to 10 px beside it, 20 to 36 px on it)


def harness_loaders():
    sys.path.insert(0, str(c.EVAL / "code"))
    import datasets  # the harness's; importing it writes nothing (its folders exist)

    return datasets


def real() -> dict:
    datasets = harness_loaders()
    out: dict = {"note": "training parts only (Giarratano 1-21, OCTA-500 10301-10440, ROSE-1 train folder 01-25); numbers only; pixel 9.868 um"}

    rows = []
    for s in datasets.load("giarratano", "train"):
        m = lm.mask_measures(s.target)
        m["largest_free_disc_px"] = lm.largest_free_disc_px(s.target)
        m["with_zone"] = float(m["largest_free_disc_px"] > ZONE_DISC_PX)
        rows.append(m)
    out["giarratano_all"] = dict(all_regions=lm.summary(rows), regions_with_the_zone=lm.summary([r for r in rows if r["with_zone"]]),
                                 regions_beside_the_zone=lm.summary([r for r in rows if not r["with_zone"]]))

    rows = [lm.mask_measures(s.target) for s in datasets.load("octa500_3m", "train")]
    out["octa500_large"] = lm.summary(rows)

    folder = datasets.paths.ROSE1 / "SVC" / "train"
    thick_rows, thin_rows, both_rows = [], [], []
    for s in datasets.load("rose1_svc", "train"):
        sid = s.sid.split("_")[-1]
        thick = datasets._mask(folder / "thick_gt" / f"{sid}.tif")
        thin = s.centre
        thick_rows.append(lm.mask_measures(thick, s.valid))
        line = lm.line_measures(thin, s.valid)
        off = lm.line_measures(thin & ~thick, s.valid)
        line.update(off_thick_mm_per_mm2=off["length_mm_per_mm2"], off_thick_fraction=off["fraction"], share_of_line_pixels_on_thick=float((thin & thick & s.valid).sum() / max((thin & s.valid).sum(), 1)))
        thin_rows.append(line)
        both_rows.append(dict(fraction=float((s.target & s.valid).sum() / s.valid.sum())))
    out["rose1_svc_thick"] = lm.summary(thick_rows)
    out["rose1_svc_thin"] = lm.summary(thin_rows)
    out["rose1_svc_thick_or_thin"] = lm.summary(both_rows)

    rows = []
    for s in datasets.load("rose1_dvc", "train"):
        line = lm.line_measures(s.centre, s.valid)
        line["grown_fraction"] = float((s.target & s.valid).sum() / s.valid.sum())
        rows.append(line)
    out["rose1_dvc_thin"] = lm.summary(rows)
    return out


def read_label(path: Path) -> np.ndarray:
    return c.read_png(path) > 127


def one_set(folder: Path) -> dict:
    meta_path = folder / "meta.json"
    out: dict = {"folder": str(folder)}
    ids = sorted(p.stem for p in (folder / "images").glob("*.png"))
    out["pictures"] = len(ids)
    names = sorted(p.name for p in (folder / "labels").iterdir() if p.is_dir())
    if meta_path.exists():
        out["slab"] = json.loads(meta_path.read_text())["slab"]
    for name in names:
        rows, regions_zone, regions_beside = [], [], []
        for i in ids:
            label = read_label(folder / "labels" / name / f"{i}.png")
            if name == "thin":
                m = lm.line_measures(label)
                m["grown_fraction"] = float(lm.grown(label).mean())
                thick_path = folder / "labels" / "thick" / f"{i}.png"
                if thick_path.exists():
                    thick = read_label(thick_path)
                    off = lm.line_measures(label & ~thick)
                    m.update(off_thick_mm_per_mm2=off["length_mm_per_mm2"], off_thick_fraction=off["fraction"], share_of_line_pixels_on_thick=float((label & thick).sum() / max(label.sum(), 1)),
                             thick_or_thin_fraction=float((label | thick).mean()))
                m["empty"] = float(not label.any())
            else:
                m = lm.mask_measures(label)
                m["empty"] = float(not label.any())
                if name == "all":
                    for where, tile in lm.tiles_91(label).items():
                        t = lm.mask_measures(tile)
                        t["largest_free_disc_px"] = lm.largest_free_disc_px(tile)
                        (regions_zone if where == "fovea" else regions_beside).append(t)
            rows.append(m)
        out[name] = lm.summary(rows)
        if regions_zone:
            out["all_region_on_the_fovea"] = lm.summary(regions_zone)
            out["all_regions_beside_the_fovea"] = lm.summary(regions_beside)
    return out


def sets(names: list[str]) -> dict:
    path = c.WORK / "set_labels.json"
    out = json.loads(path.read_text()) if path.exists() else {}
    folders = [c.HOME / n for n in names] if names else sorted(p for p in c.HOME.glob("r2_*") if p.is_dir())
    for folder in folders:
        out[folder.name] = one_set(folder)
        c.write_json(path, out)
        c.say("measured the labels of", folder.name, out[folder.name]["pictures"], "pictures")
    return out


def main() -> None:
    mode = sys.argv[1]
    if mode == "real":
        result = real()
        c.write_json(c.WORK / "real_labels.json", result)
        for key, entry in result.items():
            if key == "note":
                continue
            groups = entry.items() if "n" not in entry else [("", entry)]
            for group, e in groups:
                print(key, group, f"n={e['n']}:", "; ".join(f"{k} {v['mean']:.4g} (sd {v['sd']:.3g})" for k, v in e.items() if isinstance(v, dict)))
    elif mode == "sets":
        sets(sys.argv[2:])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
