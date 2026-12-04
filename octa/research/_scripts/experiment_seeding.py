"""Point 6: how an eye is seeded, and random fields that do not depend on the field of view.

Checks, on the cached eyes and on fresh states:
- the generator of an eye and what consumes it;
- the key that the geometry makes of an eye (geometry._eye_key) and its streams;
- a smooth random field made the way the geometry makes the noise of its couples
  (geometry._waves, geometry._noise): its value at a point does not depend on the grid
  or the field that asks for it;
- a point process drawn tile by tile from [key, stream, tile]: the points inside a field
  do not depend on the field that asks for them.

Usage: experiment_seeding.py; writes cache/experiment_seeding.json
"""

from __future__ import annotations

import json
import time

import numpy as np

import common as c
from vivarium_eye_vessels.retina import geometry, network, plexus

CAPILLARY_STREAM = 2  # any number but geometry.COUPLE_STREAM (1)
TILE_MM = 0.5
OFFSET = 1 << 20  # tile numbers are made non-negative: a seed sequence takes no negative entry


def tile_points(key: int, stream: int, ix: int, iy: int, per_mm2: float) -> np.ndarray:
    """Points of a Poisson process in the tile (ix, iy): the same whoever asks."""
    rng = np.random.default_rng([key, stream, ix + OFFSET, iy + OFFSET])
    count = rng.poisson(per_mm2 * TILE_MM**2)
    return (np.array([ix, iy]) + rng.random((count, 2))) * TILE_MM


def points_in(field: tuple[float, float, float], key: int, stream: int, per_mm2: float) -> np.ndarray:
    cx, cy, half = field
    tiles_x = range(int(np.floor((cx - half) / TILE_MM)), int(np.floor((cx + half) / TILE_MM)) + 1)
    tiles_y = range(int(np.floor((cy - half) / TILE_MM)), int(np.floor((cy + half) / TILE_MM)) + 1)
    pts = np.vstack([tile_points(key, stream, ix, iy, per_mm2) for ix in tiles_x for iy in tiles_y])
    return pts[c.in_field(pts, field)]


def main() -> None:
    record: dict = {}

    # --- the generator of an eye -----------------------------------------------------
    first = plexus.init_state(2001)
    again = plexus.init_state(2001)
    record["init_state_twice_same_sites"] = bool(np.array_equal(first["pts"], again["pts"]))
    record["rng_type"] = type(first["rng"]).__name__ + " / " + type(first["rng"].bit_generator).__name__
    # draws that the growth takes from the generator of the eye: the state of the
    # generator after init_state differs from that of a fresh generator of the seed
    fresh = np.random.default_rng(2001)
    record["generator_consumed_by_init_state"] = bool(
        first["rng"].bit_generator.state["state"]["state"] != fresh.bit_generator.state["state"]["state"]
    )
    # one more draw from the generator of the eye before growth: another eye
    disturbed = plexus.init_state(2001)
    disturbed["rng"].random()
    for _ in range(40):
        plexus.step(first)
        plexus.step(disturbed)
    same = all(
        np.array_equal(first["trees"][vt].par, disturbed["trees"][vt].par) for vt in (1, 2)
    )
    record["one_extra_draw_before_growth_changes_the_trees_within_40_steps"] = not same
    moved = int(sum((first["trees"][vt].par != disturbed["trees"][vt].par).sum() for vt in (1, 2)))
    record["channels_that_differ_after_40_steps"] = moved

    # --- the key of an eye and its streams ---------------------------------------------
    keys = {}
    for seed in c.SEEDS:
        state, nodes = c.load(seed)
        keys[seed] = int(geometry._eye_key(state))
    record["eye_keys"] = keys
    record["eye_keys_distinct"] = len(set(keys.values())) == len(keys)
    state, nodes = c.load(2001)
    key = keys[2001]
    regrown = plexus.init_state(2001)
    record["eye_key_of_step_0_equals_key_of_finished_eye"] = int(geometry._eye_key(regrown)) == key
    record["node_table_has_what_the_key_needs"] = {
        "disc, fovea, disc_radius in attrs['anat']": all(k in nodes.attrs["anat"] for k in ("disc", "fovea", "disc_radius")),
        "first tissue sites (state['pts'][:32])": False,
        "seed in attrs['metadata']": nodes.attrs["metadata"].get("seed"),
    }
    # a big seed as an entry of a seed sequence
    big = 10**30
    record["default_rng_takes_a_list_with_a_30_digit_seed"] = float(np.random.default_rng([big, 3]).random())
    try:
        np.random.default_rng([key, 2, -1])
        record["negative_entry_refused"] = False
    except ValueError as error:
        record["negative_entry_refused"] = str(error)

    # --- a smooth field fixed in the tissue -----------------------------------------------
    waves = geometry._waves(key, CAPILLARY_STREAM, (0.03, 0.12))
    small, n_small = c.grid((0.0, 0.0, 1.5))
    large, n_large = c.grid((0.0, 0.0, 3.0))
    t0 = time.perf_counter()
    f_small = geometry._noise(small, waves).reshape(n_small, n_small)
    f_large = geometry._noise(large, waves).reshape(n_large, n_large)
    record["noise_seconds_for_450000_points_24_waves"] = time.perf_counter() - t0
    crop = f_large[150:450, 150:450]
    record["smooth_field"] = {
        "max_abs_difference_between_3mm_grid_and_crop_of_6mm_grid": float(np.abs(f_small - crop).max()),
        "bitwise_equal": bool(np.array_equal(f_small, crop)),
        "mean": float(f_large.mean()),
        "sd": float(f_large.std()),
        "another_stream_correlation": float(
            np.corrcoef(f_large.ravel(), geometry._noise(large, geometry._waves(key, 3, (0.03, 0.12))))[0, 1]
        ),
        "another_eye_correlation": float(
            np.corrcoef(f_large.ravel(), geometry._noise(large, geometry._waves(keys[2002], CAPILLARY_STREAM, (0.03, 0.12))))[0, 1]
        ),
    }
    # the same points asked for one at a time
    single = np.array([geometry._noise(small[k : k + 1], waves)[0] for k in range(0, len(small), 4999)])
    record["smooth_field"]["max_abs_difference_point_by_point"] = float(
        np.abs(single - f_small.ravel()[::4999]).max()
    )

    # --- a point process drawn by tiles --------------------------------------------------
    density = 400.0  # per mm^2
    in_small = points_in((0.0, 0.0, 1.5), key, CAPILLARY_STREAM, density)
    in_large = points_in((0.0, 0.0, 3.0), key, CAPILLARY_STREAM, density)
    in_large_cropped = in_large[c.in_field(in_large, (0.0, 0.0, 1.5))]
    off_centre = points_in((0.7, -0.4, 1.5), key, CAPILLARY_STREAM, density)
    both = c.in_field(off_centre, (0.0, 0.0, 1.5))
    again_both = in_small[c.in_field(in_small, (0.7, -0.4, 1.5))]

    def as_set(points: np.ndarray) -> set:
        return {(float(x), float(y)) for x, y in points}

    record["tile_points"] = {
        "points_in_3mm_field": int(len(in_small)),
        "same_points_from_the_6mm_field": as_set(in_small) == as_set(in_large_cropped),
        "same_points_from_a_shifted_field_in_the_overlap": as_set(off_centre[both]) == as_set(again_both),
        "per_mm2": float(len(in_large) / 36.0),
    }

    # --- one eye end to end, in this process ---------------------------------------------
    t0 = time.perf_counter()
    nodes_fresh = network.generate(2001)
    record["generate_seconds_in_process"] = time.perf_counter() - t0
    record["generate_gives_the_cached_table"] = bool(
        np.array_equal(nodes_fresh[["x", "y", "radius", "flow"]].to_numpy(), nodes[["x", "y", "radius", "flow"]].to_numpy())
    )
    with open(c.CACHE / "experiment_seeding.json", "w") as f:
        json.dump(record, f, indent=1, default=str)
    print(json.dumps(record, indent=1, default=str))


if __name__ == "__main__":
    main()
