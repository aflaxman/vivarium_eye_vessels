"""The checker's own look at the two simulated sets (U and the null set): are they the same eyes and trees, and what
differs? No PyTorch. Reads the PNG files of the two sets (simulated pictures only) and writes numbers.

    python -I -B v_sets.py  ->  verify/work/v_sets.json
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[3]
TREES = OCTA / "macula" / "transfer_by_trees"
U = TREES / "build" / "sets" / "U" / "g1lumen_units_inner"
N = TREES / "verify" / "work" / "null2" / "sets" / "U" / "g1lumen_units_inner"
E = OCTA / "eval" / "simsets"


def grey(p: Path) -> np.ndarray:
    im = Image.open(p)
    if im.mode == "I;16":
        return np.asarray(im).astype(np.float64) / 65535.0
    if im.mode != "L":
        im = im.convert("L")
    return np.asarray(im).astype(np.float64) / 255.0


def mask(p: Path) -> np.ndarray:
    im = Image.open(p)
    a = np.asarray(im if im.mode in ("L", "1") else im.convert("L"))
    return a != 0 if a.dtype == bool else a > 127


def dice(a: np.ndarray, b: np.ndarray) -> float:
    den = int(a.sum()) + int(b.sum())
    return 2.0 * int((a & b).sum()) / den if den else 1.0


def main() -> int:
    ids_u = sorted(p.stem for p in (U / "images").glob("*.png"))
    ids_n = sorted(p.stem for p in (N / "images").glob("*.png"))
    out: dict = {"U": str(U), "null": str(N), "n_U": len(ids_u), "n_null": len(ids_n)}
    # the same eyes and acquisitions, eye number + 1000 in the null set, in the same order
    mapped = [f"e{int(i[1:5]) + 1000}{i[5:]}" for i in ids_u]
    out["null_ids_are_U_ids_plus_1000_in_the_same_order"] = mapped == ids_n
    out["first_87_train_last_9_threshold"] = {"U_last_train": ids_u[86], "U_threshold": ids_u[87:], "null_last_train": ids_n[86], "null_threshold": ids_n[87:]}
    rows = []
    for iu, i_n in zip(ids_u, ids_n):
        lu, ln = mask(U / "labels" / "large" / f"{iu}.png"), mask(N / "labels" / "large" / f"{i_n}.png")
        pu, pn = grey(U / "images" / f"{iu}.png"), grey(N / "images" / f"{i_n}.png")
        rows.append({"U": iu, "null": i_n, "shape_same": lu.shape == ln.shape == pu.shape == pn.shape, "label_dice": dice(lu, ln), "label_fraction_U": float(lu.mean()),
                     "label_fraction_null": float(ln.mean()), "label_pixels_only_in_U": int((lu & ~ln).sum()), "label_pixels_only_in_null": int((ln & ~lu).sum()),
                     "label_dice_with_the_null_label_flipped": dice(lu, ln[:, ::-1]), "picture_correlation": float(np.corrcoef(pu.ravel(), pn.ravel())[0, 1]),
                     "mean_grey_U": float(pu.mean()), "mean_grey_null": float(pn.mean()), "sd_grey_U": float(pu.std()), "sd_grey_null": float(pn.std()),
                     "picture_bytes_same": (U / "images" / f"{iu}.png").read_bytes() == (N / "images" / f"{i_n}.png").read_bytes()})
    out["pairs"] = rows
    # a yardstick for the label agreement: the label of an eye against the label of ANOTHER eye of the same set
    other = []
    eyes = sorted({i[:5] for i in ids_u})
    first = {e: next(i for i in ids_u if i.startswith(e)) for e in eyes}
    for a, b in zip(eyes, eyes[1:] + eyes[:1]):
        other.append(dice(mask(U / "labels" / "large" / f"{first[a]}.png"), mask(U / "labels" / "large" / f"{first[b]}.png")))
    out["label_dice_between_two_different_eyes_of_U"] = {"mean": float(np.mean(other)), "max": float(np.max(other))}
    # within an eye: do the acquisitions share one label, and how do two acquisitions of one bed correlate?
    same_label, corr_acq = [], []
    for e in eyes:
        mine = [i for i in ids_u if i.startswith(e)]
        la = [mask(U / "labels" / "large" / f"{i}.png") for i in mine]
        same_label.append(all(np.array_equal(la[0], x) for x in la[1:]))
        pa = [grey(U / "images" / f"{i}.png") for i in mine]
        corr_acq.append(float(np.corrcoef(pa[0].ravel(), pa[1].ravel())[0, 1]))
    out["U_one_label_per_eye"] = all(same_label)
    out["U_correlation_of_two_acquisitions_of_one_eye"] = float(np.mean(corr_acq))
    train = rows[:87]
    out["summary"] = {
        "label_dice_mean": float(np.mean([r["label_dice"] for r in rows])), "label_dice_min": float(np.min([r["label_dice"] for r in rows])), "label_dice_max": float(np.max([r["label_dice"] for r in rows])),
        "label_dice_flipped_mean": float(np.mean([r["label_dice_with_the_null_label_flipped"] for r in rows])),
        "picture_correlation_mean": float(np.mean([r["picture_correlation"] for r in rows])), "picture_correlation_min": float(np.min([r["picture_correlation"] for r in rows])),
        "picture_correlation_max": float(np.max([r["picture_correlation"] for r in rows])),
        "label_fraction_train_U": float(np.mean([r["label_fraction_U"] for r in train])), "label_fraction_train_null": float(np.mean([r["label_fraction_null"] for r in train])),
        "label_fraction_threshold_pictures_U": float(np.mean([r["label_fraction_U"] for r in rows[87:]])), "label_fraction_threshold_pictures_null": float(np.mean([r["label_fraction_null"] for r in rows[87:]])),
        "mean_grey_U": float(np.mean([r["mean_grey_U"] for r in rows])), "mean_grey_null": float(np.mean([r["mean_grey_null"] for r in rows])),
        "sd_grey_U": float(np.mean([r["sd_grey_U"] for r in rows])), "sd_grey_null": float(np.mean([r["sd_grey_null"] for r in rows])),
        "pictures_byte_identical": int(sum(r["picture_bytes_same"] for r in rows)), "all_shapes_same": all(r["shape_same"] for r in rows),
        "label_pixels_only_in_U_mean": float(np.mean([r["label_pixels_only_in_U"] for r in rows])), "label_pixels_only_in_null_mean": float(np.mean([r["label_pixels_only_in_null"] for r in rows])),
    }
    # the fingerprints that the harness takes (simset.fingerprint for the policy 'large'), to hold against the records
    def fingerprint(folder: Path) -> str:
        meta = json.loads((folder / "meta.json").read_text())
        h = hashlib.md5(json.dumps([meta["pixel_size_um"], meta["device"], meta["slab"], meta.get("role", "simulator")]).encode())
        for sub in ("images", "labels/large"):
            for p in sorted((folder / sub).glob("*.png")):
                h.update(f"{sub}/{p.name}".encode())
                h.update(p.read_bytes())
        return h.hexdigest()

    out["fingerprint_U"] = fingerprint(U)
    out["fingerprint_null"] = fingerprint(N)
    (HERE.parent / "work" / "v_sets.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "pairs"}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
