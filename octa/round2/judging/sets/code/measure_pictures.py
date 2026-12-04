"""The pictures of the sets beside the real training pictures of the test each is for, by one
measurement: the measuring judge's measures.py (design/judging_instrument/measure_code), unchanged.

    /opt/vev/bin/python -I -B measure_pictures.py real              -> work/real_pictures.json
    /opt/vev/bin/python -I -B measure_pictures.py sets [NAME ...]   -> work/set_pictures.json

Which real pictures a slab is set beside (TRAINING parts only; no validation or test picture is opened):
  inner slab          OCTA-500 3 mm, eyes 10301 to 10440 (maximum projection ILM to OPL); each picture by itself
  superficial slab    ROSE-1 superficial, train folder 01 to 25 (restricted: statistics of the set only)
  deep slab           ROSE-1 deep, the same 25 scans; plateau V and zone of the superficial picture of the
                      scan, as the measuring judge measures a deeper slab
  superficial slab,   Giarratano's regions 1 to 21 (91 x 91 px) against the five regions cut the same way
  regions             from every simulated superficial picture (measure_run.region_tiles)
Of a set one acquisition of every eye is measured (a0): 24 pictures.

Per picture, from measures.measure_picture: median grey (and over the plateau V of wide vessels), the
ends of the grey histogram (1st, 5th, 95th, 99th percentile, share of black and of saturated pixels,
grey levels used), vessel density by the fixed rule (smoothed picture above 0.35 V), length of the
skeleton of that mask, and the thin bright lines ("ridges") by their apparent width.

How vessels that look 15 to 30 um wide stand out from the bed: of the ridges whose width at half height
(between the ridge and the gap beside it) is 15 to 30 um, the share of all measured ridge length, the grey
on the ridge over V, and the height of the ridge above the gap beside it in units of V (contrast x grey
on the ridge / V), each as the median and the 90th percentile over the ridges of a picture, weighted by
their length; the 90th percentile over the median (how far the brightest tenth stands above the typical
ridge); the grey on the ridge in SDs of the picture above its mean; and the length of such ridges that are
as bright as a vessel that the graders of OCTA-500 mark as large (1.61 SDs above the mean of the picture;
large2_rule.py), per area and as a share. The same for all ridges and for those of 15 to 20 and 20 to 30 um.
A ridge is a thin bright line away from the wide vessels (apparent width of 35 um and more, at least
250 um long), from the avascular zone and from the border, at least 60 um long (measures.py).
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import common as c  # noqa: E402

sys.path.insert(0, str(c.MEASURE_CODE))
import measure_run as mr  # noqa: E402  (the measuring judge's)
import measures as ms  # noqa: E402
import realdata as rd  # noqa: E402

UM = 3000.0 / 304.0
BASIC = ("V", "grey_p50", "grey_p50_rel", "grey_p01", "grey_p05", "grey_p95", "grey_p99", "grey_black_share", "grey_saturated_share", "grey_levels_used", "grey_mean",
         "density", "skeleton_mm_per_mm2", "ridge_mm_per_mm2", "ridge_brightness_rel", "ridge_fwhm_um", "ridge_contrast", "ridge_gap_rel", "zone_area_mm2", "zone_ok",
         "wide_fwhm_um", "wide_core_pixels")
CLASSES = {"w15_30": (15.0, 30.0), "all_widths": (0.0, 1e9), "w15_20": (15.0, 20.0), "w20_30": (20.0, 30.0)}


def weighted_quantile(values: np.ndarray, weights: np.ndarray, q: float) -> float:
    order = np.argsort(values)
    v, w = values[order], weights[order]
    cum = np.cumsum(w) - 0.5 * w
    return float(np.interp(q * w.sum(), cum, v))


STAND_OUT_Z = 1.61  # grey on the ridge, in SDs of the picture above its mean, from which the graders of OCTA-500 marked a vessel as large (training part; large2_rule.py)


def ridge_classes(result: dict, mean: float, sd: float) -> dict:
    """Per class of apparent width: its share of the ridge length, the grey on the ridge over V, the height
    of the ridge above the gap beside it in units of V, the grey on the ridge in SDs of the picture above
    its mean (as a network sees it, which is given the picture standardised), how far the brightest tenth
    stands above the typical ridge of the class, and the length that stands out as a large vessel does."""
    detail = result["_aux"]["ridge_detail"]
    v = result["V"]
    out: dict = {}
    if not detail or not np.isfinite(v) or v <= 0:
        return out
    width = np.array([d["fwhm_um"] for d in detail], dtype=float)
    length = np.array([d["length_px"] for d in detail], dtype=float)
    raw = np.array([d["brightness"] for d in detail], dtype=float)
    grey = raw / v
    z = (raw - mean) / sd if sd > 0 else np.full(raw.shape, np.nan)
    height = np.array([d["contrast"] for d in detail], dtype=float) * grey
    total = length.sum()
    per_area = result.get("ridge_mm_per_mm2", float("nan"))
    for name, (low, high) in CLASSES.items():
        pick = (width >= low) & (width < high)
        if pick.sum() < 5:
            continue
        w = length[pick]
        out[f"ridges_{name}_share_of_length"] = float(w.sum() / total)
        if np.isfinite(per_area):
            out[f"ridges_{name}_mm_per_mm2"] = float(w.sum() / total * per_area)
            out[f"ridges_{name}_standing_out_mm_per_mm2"] = float(w[z[pick] >= STAND_OUT_Z].sum() / total * per_area)
        out[f"ridges_{name}_standing_out_share"] = float(w[z[pick] >= STAND_OUT_Z].sum() / w.sum())
        out[f"ridges_{name}_grey_rel_p50"] = weighted_quantile(grey[pick], w, 0.5)
        out[f"ridges_{name}_grey_rel_p90"] = weighted_quantile(grey[pick], w, 0.9)
        out[f"ridges_{name}_grey_p90_over_p50"] = out[f"ridges_{name}_grey_rel_p90"] / out[f"ridges_{name}_grey_rel_p50"]
        out[f"ridges_{name}_height_rel_p50"] = weighted_quantile(height[pick], w, 0.5)
        out[f"ridges_{name}_height_rel_p90"] = weighted_quantile(height[pick], w, 0.9)
        out[f"ridges_{name}_z_p50"] = weighted_quantile(z[pick], w, 0.5)
        out[f"ridges_{name}_z_p90"] = weighted_quantile(z[pick], w, 0.9)
    return out


def stats(img: np.ndarray, valid: np.ndarray | None = None, reference: dict | None = None, region_only: bool = False) -> tuple[dict, dict]:
    """(flat measurements of one picture, what a deeper slab of the same scan needs of it)."""
    result = ms.measure_picture(np.asarray(img, dtype=np.float32), UM, valid, reference=reference, region_only=region_only)
    out = {}
    for k in BASIC:
        if k in result and result[k] is not None:
            value = result[k]
            out[k] = float(value) if not isinstance(value, (bool, np.bool_)) else float(bool(value))
    picture = np.asarray(img, dtype=float)
    inside = picture if valid is None else picture[valid]
    out["picture_mean"], out["picture_sd"] = float(inside.mean()), float(inside.std())
    if np.isfinite(result["V"]) and result["V"] > 0:
        out["plateau_in_z"] = float((result["V"] - out["picture_mean"]) / out["picture_sd"])
    out.update(ridge_classes(result, out["picture_mean"], out["picture_sd"]))
    return out, {"V": result["V"], "zone": result["_aux"]["zone"]}


def summary(rows: list[dict]) -> dict:
    out: dict = {"n": len(rows)}
    for k in sorted({k for r in rows for k in r}):
        x = np.array([r[k] for r in rows if k in r and r[k] is not None and np.isfinite(r[k])], dtype=float)
        if x.size:
            out[k] = dict(n=int(x.size), median=float(np.median(x)), q25=float(np.percentile(x, 25)), q75=float(np.percentile(x, 75)), mean=float(x.mean()), sd=float(x.std()))
    return out


def harness_loaders():
    sys.path.insert(0, str(c.EVAL / "code"))
    import datasets

    return datasets


def real() -> dict:
    datasets = harness_loaders()
    out: dict = {"note": "training parts only; statistics of sets of pictures, no entry per picture; pixel 9.868 um; measured with measures.measure_picture"}
    start = time.time()
    rows = [stats(255.0 * s.image)[0] for s in datasets.load("octa500_3m", "train")]
    out["octa500_3m training part (140 eyes), ILM-OPL projection"] = summary(rows)
    c.say(f"OCTA-500: {len(rows)} pictures, {time.time() - start:.0f} s")
    start = time.time()
    sup_rows, deep_rows, region_rows, region_beside = [], [], [], []
    sup_valid = rd.valid_mask("angiovue_3mm", (304, 304))
    svc = datasets.load("rose1_svc", "train")
    dvc = {s.sid: s for s in datasets.load("rose1_dvc", "train")}
    for s in svc:
        sup = 255.0 * s.image
        first, reference = stats(sup, sup_valid)
        sup_rows.append(first)
        deep_rows.append(stats(255.0 * dvc[s.sid].image, sup_valid, reference=reference)[0])
        zone = reference["zone"]
        for name, tile in mr.region_tiles(sup, zone["row"], zone["col"]).items():
            row = stats(tile, None, region_only=True)[0]
            region_rows.append(row)
            if name != "fovea":
                region_beside.append(row)
    out["rose1_svc training part (25 scans), superficial"] = summary(sup_rows)
    out["rose1_dvc training part (25 scans), deep; V and zone of the superficial picture"] = summary(deep_rows)
    out["rose1_svc training part, regions of 91 px cut as Giarratano's"] = summary(region_rows)
    out["rose1_svc training part, regions of 91 px beside the zone"] = summary(region_beside)
    c.say(f"ROSE-1: {len(sup_rows)} scans, {time.time() - start:.0f} s")
    start = time.time()
    rows, with_zone, beside = [], [], []
    for s in datasets.load("giarratano", "train"):
        row = stats(255.0 * s.image, None, region_only=True)[0]
        rows.append(row)
        free = float(__import__("scipy.ndimage", fromlist=["ndimage"]).distance_transform_edt(~np.pad(s.target, 1, constant_values=True)).max())
        (with_zone if free > 15.0 else beside).append(row)
    out["giarratano regions 1 to 21, superficial"] = summary(rows)
    out["giarratano regions 1 to 21 with the zone"] = summary(with_zone)
    out["giarratano regions 1 to 21 beside the zone"] = summary(beside)
    c.say(f"Giarratano: {len(rows)} regions, {time.time() - start:.0f} s")
    return out


def read(path: Path) -> np.ndarray:
    return c.read_png(path).astype(np.float32)


REFERENCES: dict = {}  # (set name without its slab, sample) -> plateau V and zone of the superficial picture, kept within a run


def one_set(name: str, acquisition: int = 0) -> dict:
    """The pictures of one set (one acquisition per eye). A deep set is measured with V and zone of the
    superficial picture of the same eye, form and acquisition; a superficial set also in regions."""
    folder = c.HOME / name
    slab = name.rsplit("_", 1)[-1] if not name.endswith("_large2") else "inner"
    rows, regions, regions_beside = [], [], []
    valid = rd.valid_mask("angiovue_3mm", (304, 304)) if slab in ("svc", "dvc") else None  # as on the real ROSE-1 side
    for seed in c.SEEDS:
        sample = c.sample_id(seed, acquisition)
        path = folder / "images" / f"{sample}.png"
        if not path.exists():
            continue
        if slab == "dvc":
            reference = REFERENCES.get((name[: -len("dvc")], sample))
            if reference is None:
                sup = read(c.HOME / (name[: -len("dvc")] + "svc") / "images" / f"{sample}.png")
                _, reference = stats(sup, valid)
            rows.append(stats(read(path), valid, reference=reference)[0])
        else:
            first, reference = stats(read(path), valid)
            rows.append(first)
            if slab == "svc":
                REFERENCES[(name[: -len("svc")], sample)] = reference  # V and zone of the superficial picture, for the deep picture of the same eye
                zone = reference["zone"]
                for where, tile in mr.region_tiles(read(path), zone["row"], zone["col"]).items():
                    row = stats(tile, None, region_only=True)[0]
                    regions.append(row)
                    if where != "fovea":
                        regions_beside.append(row)
    out = {"pictures": summary(rows)}
    if regions:
        out["regions"] = summary(regions)
        out["regions_beside_the_zone"] = summary(regions_beside)
    return out


def sets(names: list[str]) -> None:
    path = c.WORK / "set_pictures.json"
    out = json.loads(path.read_text()) if path.exists() else {}
    names = names or sorted(p.name for p in c.HOME.glob("r2_*") if p.is_dir() and not p.name.endswith("_large2"))
    names = sorted(names, key=lambda n: (n.rsplit("_", 1)[0], {"svc": 0, "dvc": 1, "inner": 2}.get(n.rsplit("_", 1)[-1], 3)))  # the superficial set of a design and form before its deep set
    for name in names:
        if name in out and out[name]["pictures"]["n"] == len(c.SEEDS):
            continue
        start = time.time()
        out[name] = one_set(name)
        c.write_json(path, out)
        c.say("measured the pictures of", name, out[name]["pictures"]["n"], f"pictures, {time.time() - start:.0f} s")


def main() -> None:
    mode = sys.argv[1]
    if mode == "real":
        c.write_json(c.WORK / "real_pictures.json", real())
    elif mode == "sets":
        sets(sys.argv[2:])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
