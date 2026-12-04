"""Statistics of the synthetic vessel graphs shipped with a public repository (CSV: node1,node2,radius).

Coordinates and radii are in units of the simulation space (largest side = 1 = 3 mm).
Usage: graphstats.py DIR [MAXFILES]
"""
import csv
import math
import statistics
import sys
from pathlib import Path

SCALE_MM = 3.0


def parse(vec: str) -> tuple[float, float, float]:
    x, y, z = (float(v) for v in vec.strip("[] ").split())
    return x, y, z


def main() -> None:
    files = sorted(Path(sys.argv[1]).glob("*.csv"))
    if len(sys.argv) > 2:
        files = files[: int(sys.argv[2])]
    rows = []
    all_r = []
    for path in files:
        total_len = 0.0
        len_by_r = {"<4": 0.0, "4-6": 0.0, "6-10": 0.0, ">=10": 0.0}
        proj_area = 0.0
        n = 0
        zmin, zmax = 1e9, -1e9
        with open(path, newline="") as fh:
            for row in csv.DictReader(fh):
                a, b = parse(row["node1"]), parse(row["node2"])
                r_um = float(row["radius"]) * SCALE_MM * 1000.0
                length_mm = math.dist(a[:2], b[:2]) * SCALE_MM  # en face (projected) length
                total_len += length_mm
                proj_area += 2.0 * r_um / 1000.0 * length_mm
                key = "<4" if r_um < 4 else "4-6" if r_um < 6 else "6-10" if r_um < 10 else ">=10"
                len_by_r[key] += length_mm
                all_r.append(r_um)
                zmin, zmax = min(zmin, a[2], b[2]), max(zmax, a[2], b[2])
                n += 1
        area = SCALE_MM * SCALE_MM
        rows.append((n, total_len / area, proj_area / area, {k: v / total_len for k, v in len_by_r.items()},
                     (zmax - zmin) * SCALE_MM * 1000.0))
    def ms(vals: list[float]) -> str:
        return f"{statistics.mean(vals):.3f} +- {statistics.pstdev(vals):.3f} (min {min(vals):.3f}, max {max(vals):.3f})"
    print("graphs:", len(rows))
    print("edges per graph:", ms([float(r[0]) for r in rows]))
    print("projected vessel length density, mm per mm^2:", ms([r[1] for r in rows]))
    print("sum(2 r L) / area (projected lumen area fraction, overlaps counted twice):", ms([r[2] for r in rows]))
    for k in ("<4", "4-6", "6-10", ">=10"):
        print(f"fraction of length with radius {k} um:", ms([r[3][k] for r in rows]))
    print("z extent of nodes, um:", ms([r[4] for r in rows]))
    all_r.sort()
    q = lambda p: all_r[int(p * (len(all_r) - 1))]
    print(f"edge radius um: min {all_r[0]:.2f}, 5% {q(0.05):.2f}, median {q(0.5):.2f}, 95% {q(0.95):.2f}, 99% {q(0.99):.2f}, max {all_r[-1]:.2f}")


if __name__ == "__main__":
    main()
