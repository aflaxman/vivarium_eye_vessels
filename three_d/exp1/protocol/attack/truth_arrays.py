"""Scratch (reader of the protocol): the voxel arrays of the counting probe, kept for attacks.

Usage: truth_arrays.py PREFIX OUT_NPZ

The sampling is that of protocol/probes/count_positive_class.py (tubes with flat ends, a disc of
48 points for every um of length); here the arrays are kept: the lumen share of every voxel, the
kind and calibre of its holder (holder by kind, as the probe takes it), the axis length in it.
Simulated networks only. Not the truth raster of the experiment.
"""

import sys

import numpy as np

sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0] + "/probes")
import count_positive_class as probe  # noqa: E402


def arrays(prefix: str) -> dict[str, np.ndarray]:
    made = probe.read_scene(prefix)
    grid, pieces = made.grid, made.pieces
    fine, margin = grid.fine_um, grid.margin_px
    pitch = grid.pitch_um
    a3 = np.c_[(pieces.start - margin) * fine, pieces.depth_um[:, 0]]
    b3 = np.c_[(pieces.end - margin) * fine, pieces.depth_um[:, 1]]
    radius, kind = pieces.radius_um, pieces.kind.astype(np.int64)
    n_voxels = probe.SAMPLES * probe.A_SCANS * probe.A_SCANS
    voxel_um3 = pitch * pitch * probe.SAMPLE_UM
    piece, within, centre, step = probe.strata(a3, b3)
    axis_voxel, axis_inside = probe.voxel_of(centre, pitch)
    volume = np.zeros((4, n_voxels))
    widest = np.zeros((4, n_voxels))
    axis_um = np.bincount(axis_voxel[axis_inside], step[axis_inside], minlength=n_voxels)
    axis_dir = (b3 - a3) / np.maximum(np.linalg.norm(b3 - a3, axis=1), 1e-12)[:, None]
    level = np.hypot(axis_dir[:, 0], axis_dir[:, 1]) > 1e-6
    e1 = np.where(
        level[:, None], np.c_[axis_dir[:, 1], -axis_dir[:, 0], np.zeros(len(a3))], [1.0, 0, 0]
    )
    e1 /= np.linalg.norm(e1, axis=1)[:, None]
    e2 = np.cross(axis_dir, e1)
    m = np.arange(probe.DISC)
    rho = np.sqrt((m + 0.5) / probe.DISC)
    for lo in range(0, len(piece), probe.CHUNK):
        pc, wn = piece[lo : lo + probe.CHUNK], within[lo : lo + probe.CHUNK]
        phi = m[None, :] * probe.GOLDEN + (0.7 * wn + 1.3 * pc)[:, None]
        r = radius[pc][:, None] * rho[None, :]
        p = (
            centre[lo : lo + probe.CHUNK, None, :]
            + (r * np.cos(phi))[:, :, None] * e1[pc][:, None, :]
            + (r * np.sin(phi))[:, :, None] * e2[pc][:, None, :]
        ).reshape(-1, 3)
        voxel, inside = probe.voxel_of(p, pitch)
        weight = np.repeat(
            np.pi * radius[pc] ** 2 * step[lo : lo + probe.CHUNK] / probe.DISC, probe.DISC
        )
        kd_p, diameter = np.repeat(kind[pc], probe.DISC), np.repeat(2.0 * radius[pc], probe.DISC)
        for kd in (1, 2, 3):
            chosen = inside & (kd_p == kd)
            if chosen.any():
                volume[kd] += np.bincount(voxel[chosen], weight[chosen], minlength=n_voxels)
                probe.largest_per_voxel(widest[kd], voxel[chosen], diameter[chosen])
    share = np.minimum(volume.sum(axis=0) / voxel_um3, 1.0)
    holder_kind = np.argmax(volume, axis=0)
    holder_kind[volume.sum(axis=0) <= 0] = 0
    holder_um = np.take_along_axis(widest, holder_kind[None, :], axis=0)[0]
    shape = (probe.SAMPLES, probe.A_SCANS, probe.A_SCANS)
    return {
        "share": share.reshape(shape).astype(np.float32),
        "holder_kind": holder_kind.reshape(shape).astype(np.int8),
        "holder_um": holder_um.reshape(shape).astype(np.float32),
        "axis_um": axis_um.reshape(shape).astype(np.float32),
    }


if __name__ == "__main__":
    np.savez_compressed(sys.argv[2], **arrays(sys.argv[1]))
