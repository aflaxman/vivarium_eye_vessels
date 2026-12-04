"""Independent statistics of the public synthetic vessel graphs of the OCTA-seg repository.

Usage: python3 -I kreitner_graphs.py GRAPH_DIR [FIELD_MM]

Each CSV row: node1 "[x y z]", node2 "[x y z]", radius; all in units of the simulation cube
(largest side = 1 = FIELD_MM millimetres, default 3).
"""
import csv
import os
import re
import sys

import numpy as np

NUM = re.compile(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?")


def read_graph(path: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    starts, ends, radii = [], [], []
    with open(path, newline="") as handle:
        reader = csv.reader(handle)
        next(reader)
        for row in reader:
            a = [float(v) for v in NUM.findall(row[0])]
            b = [float(v) for v in NUM.findall(row[1])]
            if len(a) != 3 or len(b) != 3:
                raise ValueError(f"bad row in {path}: {row}")
            starts.append(a)
            ends.append(b)
            radii.append(float(row[2]))
    return np.array(starts), np.array(ends), np.array(radii)


def main() -> None:
    graph_dir = sys.argv[1]
    field_mm = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0
    names = sorted(n for n in os.listdir(graph_dir) if n.endswith(".csv"))
    rows = []
    for name in names:
        p0, p1, rad = read_graph(os.path.join(graph_dir, name))
        d = (p1 - p0) * field_mm
        len_xy = np.hypot(d[:, 0], d[:, 1])
        len_3d = np.sqrt((d**2).sum(axis=1))
        r_um = rad * field_mm * 1000.0
        z_um = np.concatenate([p0[:, 2], p1[:, 2]]) * field_mm * 1000.0
        xy = np.concatenate([p0[:, :2], p1[:, :2]])
        area = field_mm**2
        total = len_xy.sum()
        rows.append(
            dict(
                edges=len(rad),
                len_xy_per_mm2=total / area,
                len_3d_per_mm2=len_3d.sum() / area,
                lumen_frac_no_overlap=(2 * r_um / 1000.0 * len_xy).sum() / area,
                share_lt4=len_xy[r_um < 4].sum() / total,
                share_4_6=len_xy[(r_um >= 4) & (r_um < 6)].sum() / total,
                share_6_10=len_xy[(r_um >= 6) & (r_um < 10)].sum() / total,
                share_ge10=len_xy[r_um >= 10].sum() / total,
                share_terminal=len_xy[r_um < 2.5001].sum() / total,
                share_gt9p9=len_xy[r_um > 9.9].sum() / total,
                share_gt4p5=len_xy[r_um > 4.5].sum() / total,
                lumen_frac_gt9p9=(2 * r_um / 1000.0 * len_xy)[r_um > 9.9].sum() / area,
                r_min=r_um.min(),
                r_median=float(np.median(r_um)),
                r_p95=float(np.percentile(r_um, 95)),
                r_p99=float(np.percentile(r_um, 99)),
                r_max=r_um.max(),
                z_extent=z_um.max() - z_um.min(),
                z_min=z_um.min(),
                z_max=z_um.max(),
                xy_min=xy.min(),
                xy_max=xy.max(),
                seg_len_median_um=float(np.median(len_3d)) * 1000.0,
            )
        )
    print("graphs:", len(rows))
    for key in rows[0]:
        vals = np.array([r[key] for r in rows], dtype=float)
        print(
            f"{key:24s} mean {vals.mean():.5g}  sd {vals.std(ddof=1):.3g}  "
            f"min {vals.min():.5g}  max {vals.max():.5g}"
        )


if __name__ == "__main__":
    main()
