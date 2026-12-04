"""Does a label mark what its picture shows? The measure of the check of the pilot (pilot/check/08_visibility.py;
its functions `fields`, `auc` and `measure` are copied below unchanged), on the real training pairs and on the
sets, by one code.

    /opt/vev/bin/python -I -B visibility.py real             -> work/visibility_real.json  (training parts only; numbers only)
    /opt/vev/bin/python -I -B visibility.py sets [NAME ...]  -> work/visibility_sets.json  (acquisition 0 of every eye)

For a picture and a label, from the files alone:
  S       the picture standardised (mean 0, sd 1, as the harness does) and smoothed with a Gaussian of 0.7 px
  B       the local level of S: its median over about 22 x 22 px
  centre  the centre line of the label: the label itself for line labels, its skeleton for masks
  dark centre line   share of the centre-line pixels at which S is not above B. A line laid at random gives
                     about one half; a line on vessels that the picture shows a few per cent.
  contrast           median of S - B on the centre line (in SDs of the picture)
  bright outside     of the pixels more than 2 px from the label, the share whose S is above the median S of
                     the centre line: what looks like a labelled vessel and is not labelled
  separability       for mask labels: the probability that a marked pixel is brighter than an unmarked one
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402
from scipy.stats import rankdata  # noqa: E402
from skimage.morphology import skeletonize  # noqa: E402

import common as c  # noqa: E402

# ----------------------------------------------------------------------------- copied from pilot/check/08_visibility.py, unchanged


def fields(picture: np.ndarray, valid: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
    values = picture[valid] if valid is not None else picture
    s = ndi.gaussian_filter((picture - values.mean()) / (values.std() or 1.0), 0.7)
    small = s[::2, ::2]
    level = ndi.median_filter(small, size=11, mode="nearest")
    b = np.repeat(np.repeat(level, 2, axis=0), 2, axis=1)[: s.shape[0], : s.shape[1]]
    return s, b


def auc(s: np.ndarray, mask: np.ndarray, valid: np.ndarray) -> float:
    values, marked = s[valid], mask[valid]
    n1, n0 = int(marked.sum()), int((~marked).sum())
    if n1 == 0 or n0 == 0:
        return float("nan")
    ranks = rankdata(values)
    return float((ranks[marked].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def measure(picture: np.ndarray, label: np.ndarray, lines: bool, valid: np.ndarray | None = None) -> dict:
    valid = np.ones(picture.shape, bool) if valid is None else valid
    if label.sum() < 30:
        return {}
    s, b = fields(picture, valid)
    centre = (label if lines else skeletonize(label)) & valid
    if centre.sum() < 30:
        return {}
    away = (ndi.distance_transform_edt(~label) > 2.0) & valid
    out = dict(
        dark_centre_line=float((s[centre] <= b[centre]).mean()),
        contrast=float(np.median(s[centre] - b[centre])),
        bright_outside=float((s[away] > np.median(s[centre])).mean()) if away.any() else float("nan"),
        outside_share_of_picture=float(away.sum() / valid.sum()),
    )
    if not lines:
        out["separability"] = auc(s, label, valid)
    return out


# ----------------------------------------------------------------------------- this task's use of it


def mean_of(rows: list[dict]) -> dict:
    rows = [r for r in rows if r]
    out: dict = {"n": len(rows)}
    for k in sorted({k for r in rows for k in r}):
        values = np.array([r[k] for r in rows if k in r and np.isfinite(r[k])], float)
        if values.size:
            out[k] = dict(mean=float(values.mean()), sd=float(values.std()), max=float(values.max()), min=float(values.min()))
            if k == "dark_centre_line":
                out[k].update(pictures_over_0p20=int((values > 0.20).sum()), pictures_over_0p30=int((values > 0.30).sum()))
    return out


def real() -> None:
    sys.path.insert(0, str(c.EVAL / "code"))
    import datasets

    out: dict = {"note": "training parts only (Giarratano 1-21, OCTA-500 10301-10440, ROSE-1 train folder 01-25); numbers only"}
    out["all"] = mean_of([measure(s.image * 255.0, s.target, False) for s in datasets.load("giarratano", "train")])
    out["large"] = mean_of([measure(s.image * 255.0, s.target, False) for s in datasets.load("octa500_3m", "train")])
    folder = datasets.paths.ROSE1 / "SVC" / "train"
    thick_rows, thin_rows, off_rows = [], [], []
    for s in datasets.load("rose1_svc", "train"):
        sid = s.sid.split("_")[-1]
        thick = datasets._mask(folder / "thick_gt" / f"{sid}.tif")
        thick_rows.append(measure(s.image * 255.0, thick, False, s.valid))
        thin_rows.append(measure(s.image * 255.0, s.centre, True, s.valid))
        off_rows.append(measure(s.image * 255.0, s.centre & ~ndi.binary_dilation(thick, structure=np.ones((3, 3), bool)), True, s.valid))
    out["thick"], out["thin"], out["thin off thick"] = mean_of(thick_rows), mean_of(thin_rows), mean_of(off_rows)
    out["deep thin"] = mean_of([measure(s.image * 255.0, s.centre, True, s.valid) for s in datasets.load("rose1_dvc", "train")])
    c.write_json(c.WORK / "visibility_real.json", out)
    for k, v in out.items():
        if k != "note":
            print(f"REAL {k:15s} n {v['n']:3d}  dark centre line {v['dark_centre_line']['mean']:.3f} (worst {v['dark_centre_line']['max']:.2f})  contrast {v['contrast']['mean']:.2f} sd  "
                  f"bright outside {v['bright_outside']['mean']:.3f}" + (f"  separability {v['separability']['mean']:.3f}" if "separability" in v else ""))


def one_set(folder: Path, acquisition: int = 0) -> dict:
    names = sorted(p.name for p in (folder / "labels").iterdir() if p.is_dir())
    rows: dict[str, list] = {}
    for seed in c.SEEDS:
        sample = c.sample_id(seed, acquisition)
        path = folder / "images" / f"{sample}.png"
        if not path.exists():
            continue
        picture = c.read_png(path).astype(float)
        labels = {n: c.read_png(folder / "labels" / n / f"{sample}.png") > 127 for n in names}
        for n, label in labels.items():
            key = "deep thin" if (n == "thin" and folder.name.endswith("_dvc")) else n
            rows.setdefault(key, []).append(measure(picture, label, n == "thin"))
        if "thin" in labels and "thick" in labels:
            rows.setdefault("thin off thick", []).append(measure(picture, labels["thin"] & ~ndi.binary_dilation(labels["thick"], structure=np.ones((3, 3), bool)), True))
    return {k: mean_of(v) for k, v in rows.items()}


def sets(names: list[str]) -> None:
    path = c.WORK / "visibility_sets.json"
    out = json.loads(path.read_text()) if path.exists() else {}
    for name in names or sorted(p.name for p in c.HOME.glob("r2_*") if p.is_dir()):
        out[name] = one_set(c.HOME / name)
        c.write_json(path, out)
        c.say(name, {k: (round(v["dark_centre_line"]["mean"], 3), round(v["contrast"]["mean"], 2)) for k, v in out[name].items() if "dark_centre_line" in v})


def main() -> None:
    if sys.argv[1] == "real":
        real()
    elif sys.argv[1] == "sets":
        sets(sys.argv[2:])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
