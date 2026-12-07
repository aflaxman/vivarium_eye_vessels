"""Scratch probe for the protocol of experiment 3D-1: which voxels a definition of 'lumen voxel'
keeps, counted on one simulated field. Nothing real is read. Nothing is written but one small
JSON file of numbers. It is not the truth raster of the experiment: tubes are sampled, not drawn.

Usage: count_positive_class.py PREFIX OUT_JSON

The grid is the experiment's: 304 x 304 A-scans over 3 mm and 16 depth samples of 12.5 um from the
inner surface. Every piece of the network is taken as a tube with flat ends about its axis in space
and filled with sample points (one disc of DISC points for every STEP_UM of its length), so the
share of a voxel that is lumen is a sum of sample volumes, cut at 1 where tubes overlap.

Counted for each candidate definition of a lumen voxel: the voxels it keeps, by the kind of their
holder; the share of the axis length of the capillaries, of each bed and of the arteries and veins
that lies in a kept voxel; how thin the kept voxels are; how many of them lie under another vessel
of 10 um or more (the mask of score U); the voxels that count for score K; the pixels of the
projection. The holder of a voxel is taken by kind here: the kind with the largest part of the
voxel's volume, and of that kind its widest piece in the voxel. The count under the other rule
(the widest piece of any kind has the voxel) stands beside it.
"""

import json
import sys
import time

import numpy as np
import pandas as pd

from vivarium_eye_vessels.octa import presets, scene

A_SCANS, SAMPLES, SAMPLE_UM = 304, 16, 12.5
STEP_UM, DISC = 1.0, 48
CHUNK = 150_000
GOLDEN = 2.399963229728653
UNDER_UM, WIDE_UM = 10.0, 15.0


def read_scene(prefix: str) -> scene.Scene:
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    segments = pd.read_parquet(prefix + "_segments.parquet")
    meta = json.load(open(prefix + ".json"))
    layer_grid = dict(np.load(prefix + "_layers.npz"))
    nodes, segments, meta, surf = scene.legacy_network(
        nodes, segments, meta, layer_grid=layer_grid
    )
    return scene.build_scene(nodes, segments, meta, surf, presets.PRESETS["angiovue_3mm"])


def strata(
    a3: np.ndarray, b3: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Piece of every stratum, its place in the piece, its centre and its length (um)."""
    length = np.linalg.norm(b3 - a3, axis=1)
    count = np.maximum(1, np.ceil(length / STEP_UM)).astype(np.int64)
    count[length < 1e-6] = 0
    piece = np.repeat(np.arange(len(a3)), count)
    within = np.arange(len(piece)) - (np.cumsum(count) - count)[piece]
    t = (within + 0.5) / count[piece]
    centre = a3[piece] + t[:, None] * (b3 - a3)[piece]
    return piece, within, centre, (length / np.maximum(count, 1))[piece]


def voxel_of(p: np.ndarray, pitch: float) -> tuple[np.ndarray, np.ndarray]:
    ix = np.floor(p[:, 0] / pitch).astype(np.int64)
    iy = np.floor(p[:, 1] / pitch).astype(np.int64)
    iz = np.floor(p[:, 2] / SAMPLE_UM).astype(np.int64)
    inside = (
        (ix >= 0) & (ix < A_SCANS) & (iy >= 0) & (iy < A_SCANS) & (iz >= 0) & (iz < SAMPLES)
    )
    return (iz * A_SCANS + iy) * A_SCANS + ix, inside


def largest_per_voxel(target: np.ndarray, voxel: np.ndarray, value: np.ndarray) -> None:
    order = np.argsort(voxel, kind="stable")
    voxel, value = voxel[order], value[order]
    first = np.flatnonzero(np.r_[True, voxel[1:] != voxel[:-1]])
    target[voxel[first]] = np.maximum(target[voxel[first]], np.maximum.reduceat(value, first))


def under_another(wide: np.ndarray, kind: np.ndarray) -> np.ndarray:
    """Voxels with a wide-lumen voxel above them in their A-scan that is not of their own run:
    they are no wide lumen themselves, or of another kind, or a voxel that is no wide lumen lies
    between. Arrays are (samples, rows, columns)."""
    under = np.zeros(wide.shape, dtype=bool)
    run_kind = np.zeros(wide.shape[1:], dtype=np.int8)
    closed_above = np.zeros(wide.shape[1:], dtype=bool)
    for k in range(wide.shape[0]):
        w, kd = wide[k], kind[k]
        same_run = w & (run_kind == kd)
        under[k] = np.where(same_run, closed_above, closed_above | (run_kind != 0))
        closed_above |= (run_kind != 0) & ~same_run
        run_kind = np.where(w, kd, 0).astype(np.int8)
    return under


def main(prefix: str, out: str) -> None:
    t0 = time.time()
    made = read_scene(prefix)
    grid, pieces = made.grid, made.pieces
    fine, margin, side = grid.fine_um, grid.margin_px, grid.side_px
    pitch = grid.pitch_um
    assert grid.a_scans == A_SCANS and abs(pitch - 4 * fine) < 1e-9
    a3 = np.c_[(pieces.start - margin) * fine, pieces.depth_um[:, 0]]
    b3 = np.c_[(pieces.end - margin) * fine, pieces.depth_um[:, 1]]
    radius, kind, bed = (
        pieces.radius_um,
        pieces.kind.astype(np.int64),
        pieces.bed.astype(np.int64),
    )
    middle = (pieces.start + pieces.end) / 2.0
    in_field = ((middle >= margin) & (middle < side - margin)).all(axis=1)
    voxel_um3 = pitch * pitch * SAMPLE_UM
    n_voxels = SAMPLES * A_SCANS * A_SCANS

    piece, within, centre, step = strata(a3, b3)
    axis_voxel, axis_inside = voxel_of(centre, pitch)
    volume = np.zeros((4, n_voxels))
    axis_um = np.zeros((4, n_voxels))
    widest = np.zeros((4, n_voxels))
    for kd in (1, 2, 3):
        chosen = axis_inside & (kind[piece] == kd)
        axis_um[kd] = np.bincount(axis_voxel[chosen], step[chosen], minlength=n_voxels)

    axis_dir = (b3 - a3) / np.maximum(np.linalg.norm(b3 - a3, axis=1), 1e-12)[:, None]
    level = np.hypot(axis_dir[:, 0], axis_dir[:, 1]) > 1e-6
    e1 = np.where(
        level[:, None], np.c_[axis_dir[:, 1], -axis_dir[:, 0], np.zeros(len(a3))], [1.0, 0, 0]
    )
    e1 /= np.linalg.norm(e1, axis=1)[:, None]
    e2 = np.cross(axis_dir, e1)
    m = np.arange(DISC)
    rho = np.sqrt((m + 0.5) / DISC)
    for lo in range(0, len(piece), CHUNK):
        pc, wn = piece[lo : lo + CHUNK], within[lo : lo + CHUNK]
        phi = m[None, :] * GOLDEN + (0.7 * wn + 1.3 * pc)[:, None]
        r = radius[pc][:, None] * rho[None, :]
        p = (
            centre[lo : lo + CHUNK, None, :]
            + (r * np.cos(phi))[:, :, None] * e1[pc][:, None, :]
            + (r * np.sin(phi))[:, :, None] * e2[pc][:, None, :]
        ).reshape(-1, 3)
        voxel, inside = voxel_of(p, pitch)
        weight = np.repeat(np.pi * radius[pc] ** 2 * step[lo : lo + CHUNK] / DISC, DISC)
        kd_p, diameter = np.repeat(kind[pc], DISC), np.repeat(2.0 * radius[pc], DISC)
        for kd in (1, 2, 3):
            chosen = inside & (kd_p == kd)
            if chosen.any():
                volume[kd] += np.bincount(voxel[chosen], weight[chosen], minlength=n_voxels)
                largest_per_voxel(widest[kd], voxel[chosen], diameter[chosen])
        del p, voxel, inside, weight, kd_p, diameter, phi, r

    share_raw = volume.sum(axis=0) / voxel_um3
    share = np.minimum(share_raw, 1.0)
    widest_kind = np.argmax(widest, axis=0)  # the other rule: the widest piece has the voxel
    widest_kind[widest.max(axis=0) <= 0] = 0
    holder_kind = np.argmax(volume, axis=0)  # the kind with the largest part of the voxel
    holder_kind[volume.sum(axis=0) <= 0] = 0
    holder_um = np.take_along_axis(widest, holder_kind[None, :], axis=0)[0]
    any_axis = axis_um.sum(axis=0)

    found: dict = {
        "prefix": prefix.rsplit("/", 1)[-1],
        "read_as": "prototype network through scene.legacy_network; flow not solved",
        "script": "protocol/probes/count_positive_class.py",
        "grid": {
            "a_scans": A_SCANS,
            "pitch_um": round(pitch, 4),
            "samples": SAMPLES,
            "sample_um": SAMPLE_UM,
        },
        "sampling": {
            "step_um": STEP_UM,
            "points_per_disc": DISC,
            "tubes": "flat ends, summed, cut at 1",
        },
        "centred_lumen_share": {
            f"{d}um": round(float(np.pi * d * d / (4 * pitch * SAMPLE_UM)), 4)
            for d in (5, 6, 6.5, 8, 10, 15)
        },
        "pieces": int(len(a3)),
        "pieces_with_middle_in_field": int(in_field.sum()),
    }
    lumen_um3 = float(volume.sum())
    found["volume_check"] = {
        "lumen_in_grid_mm3": round(lumen_um3 * 1e-9, 5),
        "after_cut_at_1_mm3": round(float(share.sum()) * voxel_um3 * 1e-9, 5),
        "voxels_with_summed_share_above_1": int((share_raw > 1.0).sum()),
        "voxels_with_lumen_of_two_kinds": int(((widest > 0).sum(axis=0) >= 2).sum()),
        "voxels_with_any_lumen": int((holder_um > 0).sum()),
    }

    in_len = in_field[piece]
    length = {}
    groups = {"capillaries": kind[piece] == 3, "arteries_and_veins": kind[piece] != 3}
    for b in range(5):
        groups[f"capillaries_bed_{b}"] = (kind[piece] == 3) & (bed[piece] == b)
    for lo_um, hi_um in ((0, 10), (10, 15), (15, 25), (25, 1000)):
        groups[f"arteries_and_veins_{lo_um}_to_{hi_um}um"] = (
            (kind[piece] != 3) & (2 * radius[piece] >= lo_um) & (2 * radius[piece] < hi_um)
        )
    for name, chosen in groups.items():
        chosen = chosen & in_len
        total = float(step[chosen].sum())
        length[name] = {
            "axis_mm_in_field": round(total / 1000.0, 2),
            "share_outside_the_16_samples": round(
                float(step[chosen & ~axis_inside].sum()) / max(total, 1e-9), 5
            ),
        }
    cap_d = 2 * radius[in_field & (kind == 3)]
    found["capillary_lumen_um_percentiles_5_25_50_75_95"] = [
        round(float(v), 2) for v in np.percentile(cap_d, [5, 25, 50, 75, 95])
    ]

    definitions = {
        "half_by_volume (the plan)": share >= 0.5,
        "quarter_by_volume": share >= 0.25,
        "tenth_by_volume": share >= 0.10,
        "any_lumen_sampled": holder_um > 0,
        "half_or_axis": (share >= 0.5) | (any_axis > 0),
        "half_or_axis_2.5um": (share >= 0.5) | (any_axis >= 2.5),
        "half_or_axis_5um": (share >= 0.5) | (any_axis >= 5.0),
        "quarter_or_axis_5um": (share >= 0.25) | (any_axis >= 5.0),
    }
    by_definition = {}
    for name, positive in definitions.items():
        held_cap = positive & (holder_kind == 3)
        held_wide = positive & ((holder_kind == 1) | (holder_kind == 2))
        row: dict = {
            "voxels": int(positive.sum()),
            "share_of_all_voxels": round(float(positive.mean()), 5),
            "held_by_capillary": int(held_cap.sum()),
            "held_by_artery_or_vein": int(held_wide.sum()),
            "held_by_capillary_if_the_widest_piece_holds": int(
                (positive & (widest_kind == 3)).sum()
            ),
            "for_score_K_artery_15um_or_more": int(
                (positive & (holder_kind == 1) & (holder_um >= WIDE_UM)).sum()
            ),
            "for_score_K_vein_15um_or_more": int(
                (positive & (holder_kind == 2) & (holder_um >= WIDE_UM)).sum()
            ),
            "share_of_lumen_volume_in_kept_voxels": round(
                float((volume.sum(axis=0) * positive).sum()) / lumen_um3, 4
            ),
            "capillary_held_per_mm_of_capillary_axis": round(
                float(held_cap.sum()) / max(length["capillaries"]["axis_mm_in_field"], 1e-9),
                1,
            ),
            "capillary_held_lumen_share_percentiles_5_50_95": (
                [round(float(v), 3) for v in np.percentile(share[held_cap], [5, 50, 95])]
                if held_cap.any()
                else None
            ),
            "capillary_held_with_share_below_0.05": (
                round(float((share[held_cap] < 0.05).mean()), 4) if held_cap.any() else None
            ),
        }
        kept_axis = np.zeros(len(piece), dtype=bool)
        kept_axis[axis_inside] = positive[axis_voxel[axis_inside]]
        row["axis_length_share_in_kept_voxels"] = {
            group: round(
                float(step[chosen & in_len & kept_axis].sum())
                / max(float(step[chosen & in_len].sum()), 1e-9),
                4,
            )
            for group, chosen in groups.items()
        }
        cube = positive.reshape(SAMPLES, A_SCANS, A_SCANS)
        wide_lumen = cube & (holder_um.reshape(cube.shape) >= UNDER_UM)
        under = under_another(wide_lumen, holder_kind.reshape(cube.shape).astype(np.int8))
        row["under_another_vessel_of_10um_or_more"] = {
            "voxels_in_the_mask": int(under.sum()),
            "share_of_all_voxels": round(float(under.mean()), 5),
            "kept_voxels_in_the_mask": int((under & cube).sum()),
            "of_them_held_by_capillary": int(
                (under & cube & (holder_kind.reshape(cube.shape) == 3)).sum()
            ),
            "share_of_kept_voxels_in_the_mask": round(
                float((under & cube).sum()) / max(int(cube.sum()), 1), 4
            ),
        }
        hk = holder_kind.reshape(cube.shape)
        wide15 = cube & (holder_um.reshape(cube.shape) >= WIDE_UM)
        artery_px, vein_px = (wide15 & (hk == 1)).any(axis=0), (wide15 & (hk == 2)).any(
            axis=0
        )
        row["projection"] = {
            "pixels": A_SCANS * A_SCANS,
            "with_a_kept_voxel": int(cube.any(axis=0).sum()),
            "with_artery_or_vein_15um_or_more": int((artery_px | vein_px).sum()),
            "with_artery_and_vein_15um_or_more": int((artery_px & vein_px).sum()),
            "with_capillary_held_voxels_only": int(
                ((cube & (hk == 3)).any(axis=0) & ~(cube & (hk != 3)).any(axis=0)).sum()
            ),
        }
        row["kept_voxels_by_depth_sample"] = [int(v) for v in cube.sum(axis=(1, 2))]
        by_definition[name] = row
    found["length"] = length
    found["definitions"] = by_definition
    found["seconds"] = round(time.time() - t0, 1)
    json.dump(found, open(out, "w"), indent=1)
    print(json.dumps(found, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
