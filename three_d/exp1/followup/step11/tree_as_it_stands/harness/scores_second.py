"""The second scorer of experiment 3D-1: every score that a test of the protocol's section
5 reads, computed again by code that shares nothing with ``scores.py`` (protocol,
section 6: "twice by separate code").

It reads only saved answers and truth files, imports nothing of the harness, and uses
numpy alone. It makes the mask "under another vessel" (3.4) itself from ``klass`` and
``calibre_um``. With ``--cells`` (under the instrument's Python) it also makes "the
scan could show" (3.3) itself from the instrument's cells; without it that mask is
read from the truth file, and the output says which.

    scores_second.py --truth DIR --answers DIR [DIR ...] --out FILE [--cells NETWORKS]
                     [--volumes DIR] [--tubes DIR]

With ``--tubes`` (the cache's folder of tube fields) a field that is no eye of
``--cells`` is read from there: the answers of arm N on its threshold field.

With ``--volumes`` (the cache's folder of scans) it reads the tail label of every scan
and gives the rate e of the reading S3 as addendum 2 rules it (6.3: sample by sample,
over the voxels away from every vessel), and beside it the rate pooled over the volume
and the rate as addendum 1 worded it. U is also given in the three bands of addendum 1,
A.13. K2 without the largest vessel is the first form less the pixels under the largest
run of either kind (addendum 2, 1.5).

An answers directory holds ``{family}_field{e}_q{q}.npz`` with packed bits (protocol,
12.7). Distances for the rows are whole squared numbers of voxels, found by shifting the
class by every offset within 2 voxels; runs of K are found by joining touching voxels.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

SHAPE = (16, 304, 304)
THICK_UM = 10.0
LEAST_RUN = 200
LEAST_IN_A_SAMPLE = 500
NAN = float("nan")


def over(a: float, b: float) -> float:
    return float(a) / float(b) if b else NAN


def moved(array: np.ndarray, dz: int, dy: int, dx: int) -> np.ndarray:
    """``array`` moved by an offset, False where nothing moves in: ``moved(a)[z, y, x]``
    is ``a[z - dz, y - dy, x - dx]``."""
    out = np.zeros_like(array)
    nz, ny, nx = array.shape

    def cut(n: int, d: int) -> tuple[slice, slice]:
        return slice(max(d, 0), n + min(d, 0)), slice(max(-d, 0), n + min(-d, 0))

    (tz, sz), (ty, sy), (tx, sx) = cut(nz, dz), cut(ny, dy), cut(nx, dx)
    out[tz, ty, tx] = array[sz, sy, sx]
    return out


def nearest_squared(of_class: np.ndarray) -> np.ndarray:
    """For every voxel the squared distance (1, 2, 3 or 4) to the nearest voxel of the
    class within 2 voxels, the voxel itself not counted; 99 where there is none."""
    nearest = np.full(of_class.shape, 99, dtype=np.int8)
    reach = range(-2, 3)
    by_distance: dict[int, list[tuple[int, int, int]]] = {}
    for dz in reach:
        for dy in reach:
            for dx in reach:
                squared = dz * dz + dy * dy + dx * dx
                if 0 < squared <= 4:
                    by_distance.setdefault(squared, []).append((dz, dy, dx))
    for squared in sorted(by_distance, reverse=True):
        for offset in by_distance[squared]:
            nearest[moved(of_class, *offset)] = squared
    return nearest


def rows_of_false_marks(klass: np.ndarray) -> np.ndarray:
    """1 where a false mark belongs to the wide row, 2 to the capillary row, 3 to both."""
    to_wide = nearest_squared((klass == 1) | (klass == 2))
    to_capillary = nearest_squared(klass == 3)
    rows = np.full(klass.shape, 3, dtype=np.uint8)
    within = np.minimum(to_wide, to_capillary) <= 4
    rows[within & (to_wide < to_capillary)] = 1
    rows[within & (to_capillary < to_wide)] = 2
    rows[to_wide <= 3] = 1
    return rows


def start_of_run(klass: np.ndarray, calibre: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Which voxels are thick, and for every voxel the sample at which its own run
    begins: the first of the unbroken thick voxels of its kind that end in it, or the
    voxel's own sample where it is in no run."""
    thick = (klass > 0) & (calibre >= THICK_UM)
    start = np.zeros(klass.shape, dtype=np.int64)
    for s in range(klass.shape[0]):
        start[s] = s
        if s:
            goes_on = thick[s] & thick[s - 1] & (klass[s] == klass[s - 1])
            start[s] = np.where(goes_on, start[s - 1], s)
    return thick, start


def under_another(klass: np.ndarray, calibre: np.ndarray) -> np.ndarray:
    """Protocol, 3.4, from its words: a thick voxel lies above in the A-scan and is not
    of the voxel's own run."""
    thick, start = start_of_run(klass, calibre)
    above = np.zeros((klass.shape[0] + 1,) + klass.shape[1:], dtype=np.int32)
    above[1:] = np.cumsum(thick, axis=0)
    return np.take_along_axis(above, start, axis=0) > 0


def widest_thick_above(klass: np.ndarray, calibre: np.ndarray) -> np.ndarray:
    """The calibre of the widest thick voxel above a voxel that is not of its own run
    (addendum 1, A.13); 0 where there is none."""
    thick, start = start_of_run(klass, calibre)
    widest = np.zeros((klass.shape[0] + 1,) + klass.shape[1:], dtype=np.float32)
    for s in range(klass.shape[0]):
        widest[s + 1] = np.maximum(widest[s], np.where(thick[s], calibre[s], 0.0))
    return np.take_along_axis(widest, start, axis=0)


def joined_runs(k: np.ndarray, kind: int) -> tuple[np.ndarray, np.ndarray]:
    """The runs of the voxels of one kind of K: for each such voxel (in the order of the
    array) the first voxel of its run, and the places of the voxels."""
    places = np.flatnonzero(k.ravel() == kind)
    if not len(places):
        return places, places
    nz, ny, nx = k.shape
    z, y, x = np.unravel_index(places, k.shape)
    parent = list(range(len(places)))

    def root(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for dz in (0, 1):
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if (dz, dy, dx) <= (0, 0, 0):
                    continue
                z2, y2, x2 = z + dz, y + dy, x + dx
                fits = (z2 < nz) & (y2 >= 0) & (y2 < ny) & (x2 >= 0) & (x2 < nx)
                other = (z2 * ny + y2) * nx + x2
                at = np.searchsorted(places, other[fits])
                at = np.minimum(at, len(places) - 1)
                found = places[at] == other[fits]
                for i, j in zip(np.flatnonzero(fits)[found].tolist(), at[found].tolist()):
                    a, b = root(i), root(j)
                    if a != b:
                        parent[max(a, b)] = min(a, b)
    return np.array([root(i) for i in range(len(places))]), places


def two_dice(called_artery: np.ndarray, artery: np.ndarray, vein: np.ndarray) -> float:
    """Mean of the two Dice of a forced choice at the places of ``artery`` and ``vein``."""
    n_artery, n_vein = int(artery.sum()), int(vein.sum())
    said_artery = int((called_artery & (artery | vein)).sum())
    said_vein = n_artery + n_vein - said_artery
    right_artery = int((called_artery & artery).sum())
    right_vein = n_vein - int((called_artery & vein).sum())
    values = [
        value
        for value in (
            over(2 * right_artery, said_artery + n_artery),
            over(2 * right_vein, said_vein + n_vein),
        )
        if not math.isnan(value)
    ]
    return sum(values) / len(values) if values else NAN


def one_kind_pixels(artery: np.ndarray, vein: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    has_artery, has_vein = artery.any(axis=0), vein.any(axis=0)
    return has_artery & ~has_vein, has_vein & ~has_artery


BANDS = {"10_15": (10.0, 15.0), "15_25": (15.0, 25.0), "25_up": (25.0, float("inf"))}


def rates_of_the_tail(
    marks: np.ndarray,
    tail: np.ndarray,
    away: np.ndarray,
    lumen_class: np.ndarray,
    region: np.ndarray | None,
) -> dict[str, float]:
    """The rate e of S3 in its three forms, each from counts of voxels.

    ``rule`` (addendum 2, 6.3): the voxels with the tail label that are away from every
    vessel (inside ``region`` where one is given) against the voxels without the label
    that are away from every vessel (in the whole volume), sample by sample over the
    samples with 500 voxels or more of each, each sample weighted by its voxels of the
    first kind. ``pooled``: the same voxels counted over the whole volume at once.
    ``as_addendum_1``: the voxels with tail and no class voxel against those with
    neither, both inside ``region`` where one is given."""
    with_tail = away & tail if region is None else away & tail & region
    without = away & ~tail
    weighted, weights = 0.0, 0
    marked = [0, 0]
    held = [0, 0]
    for sample in range(marks.shape[0]):
        n_tail = int(with_tail[sample].sum())
        n_none = int(without[sample].sum())
        m_tail = int((marks[sample] & with_tail[sample]).sum())
        m_none = int((marks[sample] & without[sample]).sum())
        held[0] += n_tail
        held[1] += n_none
        marked[0] += m_tail
        marked[1] += m_none
        if n_tail >= LEAST_IN_A_SAMPLE and n_none >= LEAST_IN_A_SAMPLE:
            weighted += n_tail * (m_tail / n_tail - m_none / n_none)
            weights += n_tail
    free = ~lumen_class if region is None else ~lumen_class & region
    in_tail = int((free & tail).sum())
    elsewhere = int(free.sum()) - in_tail
    marked_in_tail = int((marks & free & tail).sum())
    marked_elsewhere = int((marks & free).sum()) - marked_in_tail
    return {
        "rule": over(weighted, weights),
        "pooled": over(marked[0], held[0]) - over(marked[1], held[1]),
        "as_addendum_1": over(marked_in_tail, in_tail) - over(marked_elsewhere, elsewhere),
    }


def score(
    answer: dict[str, np.ndarray],
    truth: dict[str, np.ndarray],
    tail: np.ndarray | None = None,
) -> dict[str, float]:
    """The scores of one volume. ``truth`` is what ``derive`` made; ``answer`` the
    unpacked marks; ``tail`` the tail label of the scan, for the rate e of S3."""
    klass, shown = truth["klass"], truth["shown"]
    found: dict[str, float] = {}
    lumen_class = klass != 0
    not_shown = lumen_class & ~shown
    rows = truth["rows"]
    for name, key, region in (("L", "lumen_l", None), ("U", "lumen_u", truth["under"])):
        if key not in answer:
            continue
        marks = answer[key] & ~not_shown
        positive = lumen_class & shown
        if region is not None:
            marks, positive = marks & region, positive & region
        for row, members, codes in (
            ("all", lumen_class, (1, 2, 3)),
            ("wide", (klass == 1) | (klass == 2), (1, 3)),
            ("capillary", klass == 3, (2, 3)),
        ):
            of_row = positive & members
            hit = int((marks & of_row).sum())
            missed = int(of_row.sum()) - hit
            false = int((marks & ~lumen_class & np.isin(rows, codes)).sum())
            found[f"{name}.{row}"] = over(2 * hit, 2 * hit + false + missed)
            found[f"{name}.{row}.recall"] = over(hit, hit + missed)
        if tail is not None:
            rates = rates_of_the_tail(answer[key], tail, truth["away"], lumen_class, region)
            found[f"e.{name}"] = rates["rule"]
            found[f"e_pooled.{name}"] = rates["pooled"]
            found[f"e_as_addendum_1.{name}"] = rates["as_addendum_1"]
    if "lumen_u" in answer:
        for band, (low, high) in BANDS.items():
            region = (truth["widest"] >= low) & (truth["widest"] < high)
            of_band = lumen_class & shown & region
            marks = answer["lumen_u"] & ~not_shown & region
            hit = int((marks & of_band).sum())
            found[f"U.{band}.positives"] = int(of_band.sum())
            found[f"U.{band}"] = over(2 * hit, int(marks.sum()) + int(of_band.sum()))
    if "artery_2d" in answer:
        k = truth["k"]
        artery, vein = k == 1, k == 2
        fewer = {}
        for kind, of_kind, name in ((1, artery, "artery"), (2, vein, "vein")):
            first, places = truth["runs"][kind]
            keep = of_kind.copy()
            if len(places):
                starts, sizes = np.unique(first, return_counts=True)
                largest = starts[int(np.argmax(sizes))]
                keep.ravel()[places[first == largest]] = False
                found[f"largest_run_share.{name}"] = over(int(sizes.max()), int(sizes.sum()))
                found[f"runs.{name}"] = int((sizes >= LEAST_RUN).sum())
            else:
                found[f"largest_run_share.{name}"] = NAN
                found[f"runs.{name}"] = 0
            fewer[kind] = keep
        choice_2d = answer["artery_2d"]
        only_artery, only_vein = one_kind_pixels(artery, vein)
        found["K2"] = two_dice(choice_2d, only_artery, only_vein)
        # addendum 2, 1.5: the pixels of the first form, less those whose A-scan holds a
        # voxel of the largest run of either kind; no pixel is added
        of_the_largest = ((artery & ~fewer[1]) | (vein & ~fewer[2])).any(axis=0)
        found["K2.without_largest"] = two_dice(
            choice_2d, only_artery & ~of_the_largest, only_vein & ~of_the_largest
        )
        if "artery" in answer:
            choice = answer["artery"]
            found["K3"] = two_dice(choice, artery, vein)
            found["K3.without_largest"] = two_dice(choice, fewer[1], fewer[2])
            shares = []
            for kind in (1, 2):
                first, places = truth["runs"][kind]
                if not len(places):
                    continue
                said = choice.ravel()[places]
                starts, index, sizes = np.unique(
                    first, return_inverse=True, return_counts=True
                )
                votes = np.bincount(index, weights=said, minlength=len(starts))
                long = sizes >= LEAST_RUN
                if long.any():
                    called_artery = 2 * votes[long] >= sizes[long]
                    right = called_artery if kind == 1 else ~called_artery
                    shares.append(float(right.mean()))
            found["Kv"] = sum(shares) / len(shares) if shares else NAN
    for name in ("lumen", "large", "capillary"):
        if f"p_{name}" in answer:
            marks, label = answer[f"p_{name}"], truth[f"label_{name}"]
            found[f"P.{name}"] = over(
                2 * int((marks & label).sum()), int(marks.sum()) + int(label.sum())
            )
    return found


def shown_by_the_cells(prefix: str) -> np.ndarray:
    """Protocol, 3.3, from the instrument's cells: a voxel is one that a scan could show
    when, in one of the two volumes, a cell that overlaps its depths has signal above 0
    and looks seen above 0. Needs the instrument's Python."""
    import pandas as pd
    from vivarium_eye_vessels.octa import acquire, presets, randomise, scene

    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    segments = pd.read_parquet(prefix + "_segments.parquet")
    with open(prefix + ".json") as handle:
        meta = json.load(handle)
    with np.load(prefix + "_layers.npz") as held:
        layer_grid = {name: held[name] for name in held.files}
    nodes, segments, meta, surface = scene.legacy_network(
        nodes, segments, meta, layer_grid=layer_grid
    )
    preset = presets.PRESETS["angiovue_3mm"]
    built = scene.build_scene(nodes, segments, meta, surface, preset)
    still = randomise.Acquisition(motion=0.0)
    beam = acquire.beam_um(preset, still)
    could = np.zeros(SHAPE, dtype=bool)
    for volume in range(preset.volumes):
        sampled = acquire.cells_at_a_scans(built, beam, volume)
        looks_above = np.zeros(SHAPE[1:])
        for number, cell in enumerate(sampled.cells):
            lumen = sampled.lumen[number].astype(np.float64)
            seen = acquire.looks_seen(
                lumen, sampled.looks[number], looks_above, preset.looks_max
            )
            looks_above = looks_above + lumen * sampled.looks[number]
            read = (sampled.signal[number] > 0) & (seen > 0)
            top_um, bottom_um = 5.0 * cell, 5.0 * cell + 5.0
            for sample in range(SHAPE[0]):
                if top_um < 12.5 * (sample + 1) and bottom_um > 12.5 * sample:
                    could[sample] |= read
    return could


def derive(
    klass: np.ndarray, calibre: np.ndarray, both: np.ndarray, shown: np.ndarray
) -> dict[str, np.ndarray]:
    """Everything the scores need of a field, made here from four arrays of its truth:
    the mask "under another vessel", the voxels of K, the three 2D labels, the rows of
    false marks and the runs of K."""
    could = shown.astype(bool)
    made: dict = {"klass": klass, "shown": could}
    made["under"] = under_another(klass, calibre)
    made["widest"] = widest_thick_above(klass, calibre)
    wide = (klass == 1) | (klass == 2)
    large = wide & (calibre >= 15.0) & could
    k = np.where(large & ~both.astype(bool), klass, 0).astype(np.uint8)
    made["k"] = k
    made["label_lumen"] = ((klass > 0) & could).any(axis=0)
    made["label_large"] = large.any(axis=0)
    made["label_capillary"] = ((klass == 3) & could).any(axis=0) & ~made["label_large"]
    made["rows"] = rows_of_false_marks(klass)
    made["runs"] = {kind: joined_runs(k, kind) for kind in (1, 2)}
    # addendum 2, 6.3: no class voxel, shown or not, within 2 voxels (the voxel itself
    # is no class voxel either)
    made["away"] = (nearest_squared(klass != 0) == 99) & (klass == 0)
    return made


def read_truth(path: Path, shown: np.ndarray | None = None) -> dict[str, np.ndarray]:
    with np.load(path, allow_pickle=False) as held:
        truth = {name: held[name] for name in held.files}
    made = derive(
        truth["klass"],
        truth["calibre_um"],
        truth["both"],
        truth["shown"] if shown is None else shown,
    )
    made["agrees_with_the_file"] = {
        name: bool(np.array_equal(made[name], truth[name].astype(made[name].dtype)))
        for name in ("under", "k", "label_lumen", "label_large", "label_capillary", "shown")
    }
    return made


def read_answer(path: Path) -> dict[str, np.ndarray]:
    plane = SHAPE[1] * SHAPE[2]
    found = {}
    with np.load(path, allow_pickle=False) as held:
        for name in held.files:
            bits = np.unpackbits(held[name])
            if name in ("lumen_l", "lumen_u", "artery", "tail"):
                found[name] = bits[: SHAPE[0] * plane].reshape(SHAPE).astype(bool)
            else:
                found[name] = bits[:plane].reshape(SHAPE[1:]).astype(bool)
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--truth", required=True)
    parser.add_argument("--answers", nargs="+", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--cells", default=None, help="the directory of the networks")
    parser.add_argument(
        "--volumes", default=None, help="the cache's volumes, for the tail labels"
    )
    parser.add_argument("--tubes", default=None, help="the cache's tube fields")
    args = parser.parse_args()
    truths: dict[int, dict[str, np.ndarray]] = {}
    out: dict[str, dict] = {
        "shown": {},
        "masks_agree_with_the_truth_files": {},
        "answers": {},
    }
    for directory in args.answers:
        per_volume = {}
        for path in sorted(Path(directory).glob("*_field*_q*.npz")):
            field = int(re.search(r"field(\d+)_q", path.name).group(1))  # type: ignore[union-attr]
            if field not in truths:
                shown = None
                if args.cells:
                    prefix = Path(args.cells) / f"eye{field}_3mm_fovea"
                    if args.tubes and not Path(str(prefix) + ".json").exists():
                        prefix = Path(args.tubes) / f"field{field}"
                    shown = shown_by_the_cells(str(prefix))
                truths[field] = read_truth(Path(args.truth) / f"field{field}.npz", shown)
                out["shown"][str(field)] = (
                    "made here from the instrument's cells"
                    if args.cells
                    else "read from the truth file"
                )
                out["masks_agree_with_the_truth_files"][str(field)] = truths[field][
                    "agrees_with_the_file"
                ]
            tail = None
            family = path.stem.split("_field")[0]
            if args.volumes and family != "picture":
                scan = Path(args.volumes) / family / (path.stem[len(family) + 1 :] + ".npz")
                with np.load(scan, allow_pickle=False) as held:
                    count = SHAPE[0] * SHAPE[1] * SHAPE[2]
                    tail = (
                        np.unpackbits(held["tail_bits"])[:count].reshape(SHAPE).astype(bool)
                    )
            per_volume[path.stem] = score(read_answer(path), truths[field], tail)
        out["answers"][str(directory)] = per_volume
    Path(args.out).write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
