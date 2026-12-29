"""The score of experiment 3D-2: how well marks find the vessels of a region of a volume.

A mark is a voxel whose answer is at or above a threshold. Marks and vessels may lie one voxel
apart in any direction (the 26 neighbours). In a region:

* a mark is RIGHT where a vessel of the region that the scan shows lies within one voxel,
  LEFT OUT where another vessel does (one outside the region, or one that this scan could not
  show), and otherwise WRONG; the precision is right over right and wrong marks;
* a vessel voxel of the region that the scan shows is FOUND where a mark of the region lies
  within one voxel; the recall is the share that is found;
* the score is 2 x precision x recall / (precision + recall), from 0 to 1.

The main region is "under": the voxels below another vessel of their A-scan with at least one
sample free of vessels between. "all" is the whole volume. Answers are bytes, and all 255
thresholds are counted at once."""

from __future__ import annotations

import numpy as np
from scipy import ndimage

BOX = np.ones((3, 3, 3), dtype=bool)


def near(mask: np.ndarray) -> np.ndarray:
    """The voxels within one voxel of the mask, itself among them."""
    return ndimage.maximum_filter(mask.astype(np.uint8), size=3, mode="constant") > 0


class Region:
    """What a region of one scan counts: made once, asked for every method."""

    def __init__(self, vessel: np.ndarray, shown: np.ndarray, region: np.ndarray) -> None:
        self.region = region
        self.wanted = vessel & shown & region
        self.right = region & near(self.wanted)
        self.wrong = region & ~near(vessel)
        self.of_overlap = region & (self.wanted | ~vessel)

    def counts(self, answer: np.ndarray) -> dict[str, np.ndarray]:
        """For the thresholds 1 to 255 of an answer in bytes: right and wrong marks and found
        vessel voxels, and the number of vessel voxels that are wanted. Two more for the plain
        overlap (Dice), voxel on voxel: marks on wanted voxels ("on"), and marks on wanted voxels
        and on voxels without a vessel ("marked")."""
        inside = np.where(self.region, answer, 0).astype(np.uint8)
        best = ndimage.maximum_filter(inside, size=3, mode="constant")

        def at_or_above(values: np.ndarray) -> np.ndarray:
            return np.bincount(values, minlength=256)[::-1].cumsum()[::-1][1:]

        return {
            "right": at_or_above(answer[self.right]),
            "wrong": at_or_above(answer[self.wrong]),
            "found": at_or_above(best[self.wanted]),
            "wanted": np.full(255, self.wanted.sum()),
            "on": at_or_above(answer[self.wanted]),
            "marked": at_or_above(answer[self.of_overlap]),
        }


def over(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return np.divide(a, b, out=np.zeros(np.shape(a), dtype=float), where=np.asarray(b) > 0)


def score(c: dict[str, np.ndarray]) -> np.ndarray:
    """The score at the thresholds 1 to 255; 0 where nothing is marked or found."""
    precision, recall = over(c["right"], c["right"] + c["wrong"]), over(c["found"], c["wanted"])
    return over(2 * precision * recall, precision + recall)


def slowly(
    vessel: np.ndarray, shown: np.ndarray, region: np.ndarray, answer: np.ndarray, least: int
) -> float:
    """The same score at one threshold, voxel by voxel: written from the text above alone, to
    hold the fast one against. For small volumes."""
    marks, shape = answer >= least, vessel.shape

    def about(z: int, y: int, x: int) -> tuple[slice, ...]:
        return tuple(slice(max(i - 1, 0), min(i + 2, n)) for i, n in zip((z, y, x), shape))

    right = wrong = found = wanted = 0
    for z, y, x in np.ndindex(shape):
        if not region[z, y, x]:
            continue
        box = about(z, y, x)
        if marks[z, y, x]:
            if (vessel & shown & region)[box].any():
                right += 1
            elif not vessel[box].any():
                wrong += 1
        if vessel[z, y, x] and shown[z, y, x]:
            wanted += 1
            found += bool((marks & region)[box].any())
    precision = right / (right + wrong) if right + wrong else 0.0
    recall = found / wanted if wanted else 0.0
    return 2 * precision * recall / (precision + recall) if precision + recall else 0.0


if __name__ == "__main__":
    g = np.random.default_rng(0)
    worst = 0.0
    for trial in range(60):
        shape = tuple(g.integers(3, 9, 3))
        vessel = g.random(shape) < g.uniform(0.02, 0.3)
        shown = g.random(shape) < 0.8
        region = np.cumsum(g.random(shape) < 0.3, axis=0) > 0
        answer = g.integers(0, 256, shape).astype(np.uint8)
        got = score(Region(vessel, shown, region).counts(answer))
        for least in (1, 60, 200, 255):
            worst = max(worst, abs(got[least - 1] - slowly(vessel, shown, region, answer, least)))
    print("largest difference between the two ways:", worst)
    assert worst < 1e-12
