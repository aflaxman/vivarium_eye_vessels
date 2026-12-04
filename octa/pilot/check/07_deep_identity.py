"""Check 1, second part: does a deep label belong to the deep picture of the same acquisition?

    /opt/vev/bin/python -I -B 07_deep_identity.py

For every deep set (the two trees-only sets have no label to test) and every sample:

  label on pictures   how much brighter the picture is under the deep label than under the label moved
                      by 3 px (mean over the 24 moves of that size), in units of the picture's standard
                      deviation: on the deep picture of the same name; on the superficial picture of the
                      same name (the sibling set); on the deep picture of the next eye. A deep label
                      that had been stored with a superficial picture, or with another eye, would show.
  same acquisition    a deep picture and the superficial picture of the same name come from one
                      acquisition, so they share what the acquisition did to whole scan lines (gain,
                      offsets, motion, blinks). Row profile = mean of each row minus its running median
                      over 9 rows (the same for columns); correlation of the profiles of the two slabs
                      for the same name, and for another acquisition of the same eye.
  what the deep       mean grey of the deep picture under labels/large of the sibling superficial set
  picture holds       against the same label moved by 3 px, in units of the standard deviation:
                      positive = the wide superficial vessels are in the deep picture (replicas),
                      negative = they leave shadows.

Writes out/deep_identity.json.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
from scipy import ndimage  # noqa: E402

import checklib as cl  # noqa: E402

M = 4
MOVES3 = [(dr, dc) for dr in range(-3, 4) for dc in range(-3, 4) if max(abs(dr), abs(dc)) == 3]


def contrast(picture: np.ndarray, lab: np.ndarray) -> float:
    """Mean grey under the label minus mean grey under the label moved by 3 px, over the picture's sd."""
    n = picture.shape[0]
    inner = lab[M:n - M, M:n - M]
    if inner.sum() < 50:
        return float("nan")
    here = picture[M:n - M, M:n - M][inner].mean()
    moved = np.mean([picture[M + dr:n - M + dr, M + dc:n - M + dc][inner].mean() for dr, dc in MOVES3])
    return float((here - moved) / (picture.std() or 1.0))


def profiles(picture: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    rows, columns = picture.mean(axis=1), picture.mean(axis=0)
    return rows - ndimage.median_filter(rows, 9, mode="nearest"), columns - ndimage.median_filter(columns, 9, mode="nearest")


def corr(a: np.ndarray, b: np.ndarray) -> float:
    if a.std() < 1e-9 or b.std() < 1e-9:
        return float("nan")
    return float(np.corrcoef(a, b)[0, 1])


def median(values: list[float]) -> float:
    values = [v for v in values if v == v]
    return float(np.median(values)) if values else float("nan")


def main() -> None:
    result = {}
    for name in cl.set_names():
        if not name.endswith("_dvc"):
            continue
        network, instrument, _ = cl.parts(name)
        sibling = f"{network}_{instrument}_svc"
        rows = []
        for seed in cl.SEEDS:
            deep = {a: cl.image(name, f"e{seed}_a{a}") for a in range(cl.ACQUISITIONS)}
            superficial = {a: cl.image(sibling, f"e{seed}_a{a}") for a in range(cl.ACQUISITIONS)}
            other_seed = cl.SEEDS[(cl.SEEDS.index(seed) + 1) % len(cl.SEEDS)]
            deep_profiles = {a: profiles(deep[a]) for a in deep}
            for a in range(cl.ACQUISITIONS):
                sample = f"e{seed}_a{a}"
                lab = cl.label(name, "thin", sample)
                large = cl.label(sibling, "large", sample)
                sup_rows, sup_columns = profiles(superficial[a])
                b = (a + 1) % cl.ACQUISITIONS
                rows.append(dict(
                    sample=sample,
                    on_own_deep=contrast(deep[a], lab), on_superficial=contrast(superficial[a], lab),
                    on_deep_of_next_eye=contrast(cl.image(name, f"e{other_seed}_a{a}"), lab),
                    large_vessels_in_deep=contrast(deep[a], large), large_vessels_in_superficial=contrast(superficial[a], large),
                    rows_same=corr(sup_rows, deep_profiles[a][0]), rows_other=corr(sup_rows, deep_profiles[b][0]),
                    columns_same=corr(sup_columns, deep_profiles[a][1]), columns_other=corr(sup_columns, deep_profiles[b][1]),
                    pixel_corr_deep_with_superficial=corr(deep[a].ravel(), superficial[a].ravel()),
                    deep_equals_superficial=bool(np.array_equal(deep[a], superficial[a])),
                ))
        keys = [k for k in rows[0] if k not in ("sample", "deep_equals_superficial")]
        summary = {k: median([r[k] for r in rows]) for k in keys}
        summary["own_deep_beats_superficial"] = sum(1 for r in rows if r["on_own_deep"] == r["on_own_deep"] and r["on_own_deep"] > r["on_superficial"])
        summary["own_deep_beats_next_eye"] = sum(1 for r in rows if r["on_own_deep"] == r["on_own_deep"] and r["on_own_deep"] > r["on_deep_of_next_eye"])
        summary["with_label"] = sum(1 for r in rows if r["on_own_deep"] == r["on_own_deep"])
        summary["same_acquisition_wins_rows_or_columns"] = sum(
            1 for r in rows if np.nanmax([r["rows_same"], r["columns_same"]]) > np.nanmax([r["rows_other"], r["columns_other"]]))
        summary["deep_picture_identical_to_superficial"] = sum(r["deep_equals_superficial"] for r in rows)
        summary["replicas_plain"] = sum(1 for r in rows if r["large_vessels_in_deep"] > 0.5)
        summary["shadows_plain"] = sum(1 for r in rows if r["large_vessels_in_deep"] < -0.3)
        result[name] = dict(summary=summary, rows=rows)
        s = summary
        print(f"{name:26s} label on own deep picture {s['on_own_deep']:+.2f} sd | on the superficial picture {s['on_superficial']:+.2f} | on the next eye's deep picture "
              f"{s['on_deep_of_next_eye']:+.2f} | own deep wins over superficial in {s['own_deep_beats_superficial']}/{s['with_label']}, over the next eye in "
              f"{s['own_deep_beats_next_eye']}/{s['with_label']} | line profiles of the two slabs: rows same {s['rows_same']:+.2f} other {s['rows_other']:+.2f}, columns same "
              f"{s['columns_same']:+.2f} other {s['columns_other']:+.2f} (same acquisition wins in {s['same_acquisition_wins_rows_or_columns']}/128) | wide superficial vessels in the "
              f"deep picture {s['large_vessels_in_deep']:+.2f} sd (in the superficial {s['large_vessels_in_superficial']:+.2f}); replicas plain in {s['replicas_plain']}, shadows in "
              f"{s['shadows_plain']} | pixel correlation of the two slabs {s['pixel_corr_deep_with_superficial']:+.2f}", flush=True)
    cl.write_json(cl.OUT / "deep_identity.json", result)


if __name__ == "__main__":
    main()
