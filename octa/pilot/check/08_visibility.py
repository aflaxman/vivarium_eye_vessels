"""Check 2, second part: does a label mark what its picture shows? One measure on simulated and real pairs.

    EVAL_PY -I -B 08_visibility.py        (the harness's interpreter: real pairs come through its loaders)

For a picture and a label, from the files alone (the real ones: TRAINING parts only, numbers only):

  S       the picture standardised (mean 0, sd 1, as the harness does) and smoothed with a Gaussian of
          0.7 px
  B       the local level of S: its median over about 22 x 22 px (median over 11 x 11 of S at half size)
  centre  the centre line of the label: the label itself for line labels, its skeleton for masks

  dark centre line   share of the centre-line pixels at which S is not above B. A line laid at random
                     gives about one half; a line on vessels that the picture shows gives a few per
                     cent. This is the share of the label that the picture does not show, times two.
  contrast           median of S - B on the centre line (in standard deviations of the picture)
  bright outside     of the pixels more than 2 px from the label, the share whose S is above the median
                     S of the centre line: what looks like a labelled vessel and is not labelled.
                     Meaningful for the label of every visible vessel; for the others the policy
                     leaves vessels out on purpose, and the number says how many look alike.
  separability       for mask labels: the probability that a marked pixel is brighter (S) than an
                     unmarked one (area under the ROC curve); 0.5 = the label says nothing about S

Writes out/visibility.json and prints one row per label of every set beside the real one.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402
from scipy.stats import rankdata  # noqa: E402
from skimage.morphology import skeletonize  # noqa: E402

import checklib as cl  # noqa: E402

sys.path.insert(0, str(cl.EVAL_CODE))
import datasets  # noqa: E402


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


def mean_of(rows: list[dict]) -> dict:
    rows = [r for r in rows if r]
    if not rows:
        return {"n": 0}
    out = {"n": len(rows)}
    for k in rows[0]:
        values = np.array([r[k] for r in rows if k in r and r[k] == r[k]], float)
        if values.size:
            out[k] = dict(mean=float(values.mean()), sd=float(values.std()), max=float(values.max()), min=float(values.min()))
            if k == "dark_centre_line":  # how many pictures have a label that the picture mostly does not show
                out[k].update(pictures_over_0p30=int((values > 0.30).sum()), pictures_over_0p20=int((values > 0.20).sum()), median=float(np.median(values)))
    return out


def real_pairs() -> dict:
    out = {}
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
    return out


def simulated(name: str) -> dict:
    rows: dict[str, list[dict]] = {}
    for sample in cl.ids(name):
        picture = cl.image(name, sample)
        if name.endswith("_svc"):
            labels = {k: cl.label(name, k, sample) for k in cl.SVC_LABELS}
            for k in ("all", "large", "thick"):
                rows.setdefault(k, []).append(measure(picture, labels[k], False))
            rows.setdefault("thin", []).append(measure(picture, labels["thin"], True))
            off = labels["thin"] & ~ndi.binary_dilation(labels["thick"], structure=np.ones((3, 3), bool))
            rows.setdefault("thin off thick", []).append(measure(picture, off, True))
        else:
            rows.setdefault("deep thin", []).append(measure(picture, cl.label(name, "thin", sample), True))
    return {k: mean_of(v) for k, v in rows.items()}


def main() -> None:
    path = cl.OUT / "visibility.json"
    result = json.loads(path.read_text()) if path.exists() else {"real": {}, "sets": {}}
    if not result["real"]:
        start = time.time()
        result["real"] = real_pairs()
        cl.write_json(path, result)
        print(f"real pairs measured in {time.time() - start:.0f} s", flush=True)
    for name in cl.set_names():
        if name in result["sets"]:
            continue
        start = time.time()
        result["sets"][name] = simulated(name)
        cl.write_json(path, result)
        print(f"{name} measured in {time.time() - start:.0f} s", flush=True)

    def row(title: str, e: dict) -> str:
        if not e or e.get("n", 0) == 0:
            return f"  {title:40s} no label"
        sep = f"{e['separability']['mean']:.3f}" if "separability" in e else "  -  "
        d = e["dark_centre_line"]
        return (f"  {title:40s} dark centre line {d['mean']:.3f} (worst picture {d['max']:.2f}; over 0.20 in {d['pictures_over_0p20']} of {e['n']}, over 0.30 in {d['pictures_over_0p30']}) | contrast {e['contrast']['mean']:+.2f} sd | "
                f"bright outside {e['bright_outside']['mean']:.3f} of the {e['outside_share_of_picture']['mean']:.2f} of the picture that is away from the label | separability {sep}")

    for kind, real_name in (("all", "Giarratano, train"), ("large", "OCTA-500, train"), ("thick", "ROSE-1 thick_gt, train"), ("thin", "ROSE-1 thin_gt, train"),
                            ("thin off thick", "ROSE-1 thin_gt off thick_gt, train"), ("deep thin", "ROSE-1 deep, train")):
        print(f"\n{kind}")
        print(row("REAL " + real_name, result["real"][kind]))
        for name, e in result["sets"].items():
            if kind in e:
                print(row(name, e[kind]))


if __name__ == "__main__":
    main()
