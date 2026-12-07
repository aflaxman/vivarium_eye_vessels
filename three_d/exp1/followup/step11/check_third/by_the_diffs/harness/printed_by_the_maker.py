"""What the gate prints from the volume maker beside its checks, with no rule reading it.

    printed_by_the_maker.py OUT_JSON [strong] [checks] [drawn]

Run with the instrument's Python; it loads no PyTorch. Three parts, all three unless some
are named. None opens a file of a test eye:

- ``strong``: for each field with a truth file in the cache, how many voxels have a
  noise-free cell signal of half of free flow or more, and how many of them are class
  voxels (protocol, 2.7, last paragraph; its 3.3 has this count for the eight eyes).
- ``checks``: C1 to C4 by the maker's own checks for every formed scan (fixed, random,
  held) of the training eyes 6001 to 6005 and for every scan of a tube field that the
  cache holds, with the least room of each bound over them and every scan that lies
  outside a bound. They are printed and not asked: the gate's verdict is that of the
  scans of its own eye and of the two scans with r = 0 (amendment A20, point 4). In a
  tube field part (c) of C2 can lie outside its bound by geometry: the lower border of
  the outer zone is one plane a little way into the last sample, and the zone's largest
  part often lies in that sample, whose centre is outside (amendment A19, point 8).
- ``drawn``: the numbers that a scan draws from stream 0 and uses (W, G, m, c, D, f, the
  composition, r and p), for the 222 scans of the experiment. No file of an eye is opened
  for it. C1 has little room where G is long and the fade short, and the gate's eye
  draws no such scan: here such a scan is seen before the trainings. On a cache of a few
  volumes the rows of the test eyes are left to the gate on the whole cache.

Every number is of simulated prototype networks or of tube fields, scanned with the
preset of the maker's table; the seeds are the protocol's (instrument seed 100 e + q,
``numpy.random.default_rng([e, q, family number, stream])``).
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import places  # noqa: E402

if str(places.VOLUMES_CODE) not in sys.path:
    sys.path.insert(0, str(places.VOLUMES_CODE))
import checks  # noqa: E402
import run_checks  # noqa: E402
import volumes  # noqa: E402

# Protocol, 2.7 and 3.3: "a noise-free cell signal of half of free flow or more".
HALF_OF_FREE_FLOW = 0.5
PARTS = ("strong", "checks", "drawn")
FORMED = ("fixed", "random", "held")
LONGEST_GRAINS_LISTED = 10
NUMBERS_OF_A_SCAN = ("W_um", "G_um", "m", "c_um", "D_um", "f", "composition")
NUMBERS_OF_A_SCAN += ("noise_r", "noise_p")


def not_a_test_eye(field: int) -> int:
    if int(field) in places.EYES_TEST:
        raise ValueError(
            f"Field {field} is a test eye: nothing of it is opened or drawn here "
            "(amendment A14)."
        )
    return int(field)


def strongest_cell_signal(eye: Any) -> np.ndarray:
    """For every voxel of the grid the largest noise-free signal of a cell that overlaps
    its depths and is read (signal above 0, looks seen above 0) in one of the volumes of
    a scan, in the unit in which free flow reads 1; 0 where no cell is read."""
    grid = eye.table["grid"]
    step, cell = grid["sample_um"], grid["cell_um"]
    strongest: np.ndarray | None = None
    for volume in range(eye.scene.preset.volumes):
        sampled, seen = volumes.cells(eye, volume)
        if strongest is None:
            strongest = np.zeros((grid["samples"], *sampled.signal.shape[1:]), np.float32)
        for number, k in enumerate(sampled.cells):
            read = (sampled.signal[number] > 0) & (seen[number] > 0)
            value = np.where(read, sampled.signal[number], 0.0).astype(np.float32)
            for sample in range(grid["samples"]):
                if cell * k < step * (sample + 1) and cell * k + cell > step * sample:
                    np.maximum(strongest[sample], value, out=strongest[sample])
    if strongest is None:
        raise ValueError("The preset has no volume in a scan.")
    return strongest


def strong_signal(strongest: np.ndarray, klass: np.ndarray) -> dict[str, int]:
    """How many voxels have a noise-free cell signal of half of free flow or more, and
    how many of them are class voxels (``klass`` above 0)."""
    strong = strongest >= HALF_OF_FREE_FLOW
    of_class = np.asarray(klass) > 0
    return {
        "voxels_with_half_of_free_flow_or_more": int(strong.sum()),
        "of_them_class_voxels": int((strong & of_class).sum()),
        "class_voxels": int(of_class.sum()),
    }


def fields_with_truth(root: Path) -> list[int]:
    """The fields with a truth file in the cache that are no test eye."""
    fields = sorted(int(path.stem[5:]) for path in (root / "truth").glob("field*.npz"))
    return [field for field in fields if field not in places.EYES_TEST]


def scans_printed(root: Path) -> list[tuple[int, str, int]]:
    """Every scan whose checks are printed: the formed scans of the training eyes and the
    scans of the tube fields that the cache holds, as (field, family, q)."""
    found = []
    for family in FORMED:
        for path in sorted((root / "volumes" / family).glob("field*_q*.npz")):
            field, q = (int(part) for part in path.stem[5:].split("_q"))
            if field in places.EYES_TRAIN or places.is_tube_field(field):
                found.append((field, family, q))
    return sorted(found)


def checks_of_a_scan(eye: Any, family: str, q: int, klass: np.ndarray) -> dict[str, Any]:
    """C1 to C4 on scan ``q`` of an opened field by the maker's own checks, as the maker's
    ``run_checks.py`` writes them: the numbers of the checks and no L of a threshold."""
    made = volumes.scan(eye, family, q)
    found = checks.run(made, klass)
    short = run_checks.short(found)
    c1, c2, c3, c4 = (short[name] for name in ("C1", "C2", "C3", "C4"))
    return {
        "field": eye.field,
        "family": family,
        "q": int(q),
        "instrument_seed": made.physics["instrument_seed"],
        "generator_seed": made.physics["generator_seed"],
        **{name: made.physics.get(name) for name in NUMBERS_OF_A_SCAN},
        "passes": {name: bool(passed) for name, passed in found["passes"].items()},
        "passes_by_part": {
            "C2a": bool(c2["passes_a"]),
            "C2b": bool(c2["passes_b"]),
            "C2c": bool(c2["passes_c"]),
            "C3i": bool(c3["passes_i"]),
            "C3ii": bool(c3["passes_ii"]),
        },
        "pairs_of_samples_read": {
            "C1": c1["pairs_read"],
            "C2a": c2["pairs_of_neighbours_read"],
            "C2b": c2["pairs_three_apart_read"],
        },
        "C1": c1["largest_correlation_of_grain"],
        "C2a": c2["largest_rank_correlation_of_neighbours"],
        "C2b": c2["largest_rank_correlation_three_apart"],
        "C2c": [
            [volumes.zone_name(row["zone"]), row["mean_over_chain"], row["sd_over_chain"]]
            for row in c2["zone_noise"]
        ],
        "C2c_asked": bool(c2["zone_noise_asked"]),
        "C2c_within_its_bound": bool(c2["zone_noise_within_limit"]),
        "C3i": [c3["least_share_found"], c3["least_share_asked"]],
        "C3ii": c3["below_the_zones_share_with_noise_exactly_0"],
        "C4_dice_on_the_tail_label": c4["dice_of_the_rule_on_the_tail_label"],
        "C4_lift": c4["lift_of_l"],
        "volume_sha256": volumes.digests(made)["volume"],
    }


def room_of(row: dict[str, Any], bounds: dict[str, Any]) -> dict[str, float | None]:
    """How far a scan lies inside each bound of C1 to C4 (below 0: outside); None where a
    check read nothing or, for part (c) of C2, is not asked of the scan's noise."""

    def under(most: float, value: float | None) -> float | None:
        return None if value is None else most - value

    c2, c3, c4 = bounds["C2"], bounds["C3"], bounds["C4"]
    apart = [abs(value - 1.0) for zone in row["C2c"] for value in zone[1:]]
    return {
        "C1": under(bounds["C1"]["most_correlation_of_grain"], row["C1"]),
        "C2a": under(c2["most_rank_correlation"], row["C2a"]),
        "C2b": under(c2["most_rank_correlation_three_apart"], row["C2b"]),
        "C2c": (
            under(c2["zone_noise_within"], max(apart)) if row["C2c_asked"] and apart else None
        ),
        "C3i": row["C3i"][0] - row["C3i"][1],
        "C3ii": under(c3["most_share_below_the_zones_with_noise_exactly_0"], row["C3ii"]),
        "C4_dice": under(c4["most_dice_on_tail"], row["C4_dice_on_the_tail_label"]),
        "C4_lift": under(c4["most_lift_of_l"], row["C4_lift"]),
    }


def least_room(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """For each bound of C1 to C4 the scan that lies nearest to it, and how far inside."""
    bounds = checks.limits()
    rooms = [(room_of(row, bounds), row) for row in rows]
    found: dict[str, Any] = {}
    for name in ("C1", "C2a", "C2b", "C2c", "C3i", "C3ii", "C4_dice", "C4_lift"):
        read = [(room[name], row) for room, row in rooms if room[name] is not None]
        if not read:
            found[name] = None
            continue
        least, row = min(read, key=lambda pair: pair[0])
        found[name] = {
            "room": round(float(least), 4),
            "scan": [row["field"], row["family"], row["q"]],
            "scans_read": len(read),
        }
    return found


def outside_a_bound(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Every scan that lies outside a bound, with the checks and parts that say so. Part
    (c) of C2 where it is not asked (another law of the noise) is not among them."""
    found = []
    for row in rows:
        failed = [name for name, passed in row["passes"].items() if not passed]
        parts = [name for name, passed in row["passes_by_part"].items() if not passed]
        if failed or parts:
            found.append(
                {
                    "scan": [row["field"], row["family"], row["q"]],
                    "instrument_seed": row["instrument_seed"],
                    "checks": failed,
                    "parts": parts,
                }
            )
    return found


def drawn_numbers(with_test_eyes: bool) -> dict[str, Any]:
    """The numbers of every scan of the experiment, in the order of the cache's making,
    and the scans with the longest grain beside their fade. They come from stream 0 and
    from the table; no file of an eye is opened. Without ``with_test_eyes`` the rows of
    the test eyes are left out (a cache of a few volumes)."""
    rows, left_out = [], 0
    for row in places.needed_volumes():
        if row["field"] in places.EYES_TEST and not with_test_eyes:
            left_out += 1
            continue
        numbers = volumes.scan_numbers(row["field"], row["q"], row["family"])
        rows.append(
            {
                "set": row["set"],
                "family": row["family"],
                "field": row["field"],
                "q": row["q"],
                "instrument_seed": numbers["instrument_seed"],
                "generator_seed": numbers["generator_seed"],
                **{
                    name: (round(value, 4) if isinstance(value, float) else value)
                    for name, value in numbers.items()
                    if name in NUMBERS_OF_A_SCAN
                },
            }
        )
    with_grain = [row for row in rows if isinstance(row.get("G_um"), float)]
    longest = sorted(with_grain, key=lambda row: -row["G_um"])[:LONGEST_GRAINS_LISTED]
    return {
        "scans": len(rows),
        "scans_of_the_test_eyes_left_to_the_gate_on_the_whole_cache": left_out,
        "the_scans_with_the_longest_grain": [
            {
                name: row[name]
                for name in ("family", "field", "q", "G_um", "D_um", "W_um", "m")
            }
            for row in longest
        ],
        "rows": rows,
    }


def few_volumes_only(root: Path) -> bool:
    listed = root / "digests.json"
    return bool(listed.exists() and json.loads(listed.read_text()).get("few_volumes_only"))


def main(out: str, parts: tuple[str, ...]) -> int:
    places.guard("train")
    root = places.cache_root()
    found: dict[str, Any] = {
        "script": "harness/printed_by_the_maker.py",
        "cache": str(root),
        "preset": volumes.numbers()["preset"],
        "written": places.utc(),
    }
    opened: dict[int, Any] = {}

    def eye_of(field: int) -> Any:
        if field not in opened:
            opened.clear()
            opened[field] = volumes.open_eye(
                places.network_prefix(not_a_test_eye(field), root), field
            )
        return opened[field]

    if "strong" in parts:
        began = time.time()
        counts = {}
        for field in fields_with_truth(root):
            with np.load(places.truth_path(field, root), allow_pickle=False) as held:
                klass = held["klass"]
            counts[str(field)] = strong_signal(strongest_cell_signal(eye_of(field)), klass)
        found["noise_free_cell_signal_of_half_of_free_flow_or_more"] = {
            "fields": counts,
            "not_counted": "the test eyes: the gate opens none (amendment A14)",
            "seconds": round(time.time() - began, 1),
        }
        print(f"strong: {len(counts)} fields", flush=True)
    if "checks" in parts:
        began = time.time()
        rows = []
        for field, family, q in scans_printed(root):
            with np.load(places.truth_path(field, root), allow_pickle=False) as held:
                klass = held["klass"]
            rows.append(checks_of_a_scan(eye_of(field), family, q, klass))
        found["C1_to_C4_of_the_training_scans_printed_and_not_asked"] = {
            "scans": len(rows),
            "least_room_of_each_bound": least_room(rows),
            "scans_outside_a_bound": outside_a_bound(rows),
            "rows": rows,
            "seconds": round(time.time() - began, 1),
        }
        print(f"checks: {len(rows)} scans of training eyes and tube fields", flush=True)
    if "drawn" in parts:
        found["numbers_drawn_from_stream_0"] = drawn_numbers(not few_volumes_only(root))
        print(f"drawn: {found['numbers_drawn_from_stream_0']['scans']} scans", flush=True)
    Path(out).write_text(json.dumps(found, indent=1))
    return 0


if __name__ == "__main__":
    asked = tuple(sys.argv[2:]) or PARTS
    unknown = [part for part in asked if part not in PARTS]
    if len(sys.argv) < 2 or unknown:
        print(__doc__.split("\n\n")[1])
        sys.exit(2)
    sys.exit(main(sys.argv[1], asked))
