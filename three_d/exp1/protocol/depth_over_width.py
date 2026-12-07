"""Gate (iii) of reading R2 of experiment 3D-1: the depth of marked wide vessels over their
width. One function, for a truth, a network's marks and a rule's marks alike.

The marks of lumen of one volume, (samples, rows, columns), are read at the A-scans of a 2D
label of large vessels. A place is a pixel of the marked label that lies on the middle line of
a band three A-scans wide or more: its distance to the nearest pixel outside is 2 pixels or
more and no neighbour of its eight lies farther in. The width of the band there is twice
that distance less one pixel (exact for a band of an odd number of pixels, one pixel short
for an even number). The depth there is the longest unbroken run of marked samples down the
A-scan. The number of a volume is the sum of the depths over the sum of the widths.
"""

from __future__ import annotations

import numpy as np
from scipy import ndimage

LEAST_DISTANCE_PX = 2.0


def longest_run(marks: np.ndarray) -> np.ndarray:
    """The longest unbroken run of marks along the first axis, as a count."""
    best = np.zeros(marks.shape[1:], dtype=np.int32)
    now = np.zeros(marks.shape[1:], dtype=np.int32)
    for plane in marks:
        now = np.where(plane, now + 1, 0)
        np.maximum(best, now, out=best)
    return best


def depth_over_width(
    marks: np.ndarray, large: np.ndarray, pitch_um: float, sample_um: float = 12.5
) -> dict[str, float | int]:
    """``marks``: lumen marks, (samples, rows, columns), truth values. ``large``: the 2D
    label of large vessels, (rows, columns). Returns the number of places, the sum of
    depths over the sum of widths (nan without a place) and the median of depth over
    width, which sits on few values and is printed for comparison only."""
    marks = np.asarray(marks, dtype=bool)
    band = marks.any(axis=0) & np.asarray(large, dtype=bool)
    distance = ndimage.distance_transform_edt(band)
    middle = band & (distance >= LEAST_DISTANCE_PX)
    middle &= distance >= ndimage.maximum_filter(distance, size=3, mode="constant")
    width_um = (2.0 * distance[middle] - 1.0) * pitch_um
    depth_um = longest_run(marks)[middle] * sample_um
    places = int(middle.sum())
    if not places:
        return {"places": 0, "depth_over_width": float("nan"), "median": float("nan")}
    return {
        "places": places,
        "depth_over_width": float(depth_um.sum() / width_um.sum()),
        "median": float(np.median(depth_um / width_um)),
    }


def _self_test() -> None:
    marks = np.zeros((16, 40, 40), dtype=bool)
    marks[2:5, 10:13, :] = True  # a band 3 A-scans wide and 3 samples deep
    large = marks.any(axis=0)
    found = depth_over_width(marks, large, 10.0, 12.5)
    assert abs(found["depth_over_width"] - 37.5 / 30.0) < 1e-12, found
    marks[2:12, 10:13, :] = True  # the same band with a tail of 10 samples
    found = depth_over_width(marks, large, 10.0, 12.5)
    assert abs(found["depth_over_width"] - 125.0 / 30.0) < 1e-12, found
    marks[:] = False
    marks[3, 20:25, :] = True  # 5 wide, one sample deep
    found = depth_over_width(marks, marks.any(axis=0), 10.0, 12.5)
    assert abs(found["depth_over_width"] - 12.5 / 50.0) < 1e-12, found
    assert depth_over_width(marks, np.zeros((40, 40), bool), 10.0)["places"] == 0


if __name__ == "__main__":
    _self_test()
    print("depth_over_width: self-test passed")
