"""Experiment: the label of "every visible vessel" like for like. The Giarratano labels are regions of
91 x 91 px, some centred on the avascular zone and some beside it; the fraction of a simulated set is a mean
over whole pictures of 304 x 304 px. Here both are measured by region: the real regions sorted by whether
they hold the zone, the simulated pictures cut into the tile at the fovea and its four neighbours (above,
below, left, right: where the real regions beside the fovea lie).

    /opt/vev/bin/python -I -B all_by_region.py > ../work/logs/all_by_region.log

A region "holds the zone" when the largest disc without label in it has a radius of at least ZONE_PX; the
printed list of that radius for the 55 real regions shows the gap that the cut lies in. Giarratano et al.
2020 is public (CC BY 4.0); nothing of ROSE is read. Writes work/all_by_region.json.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from scipy import ndimage  # noqa: E402
from skimage.morphology import skeletonize  # noqa: E402

import common as c  # noqa: E402
import label_rules as lr  # noqa: E402

GIARRATANO = c.OCTA / "data" / "giarratano_edinburgh" / "unpacked"
REGION = 91
ZONE_PX = 12.0


def measures(label: np.ndarray) -> dict:
    """Fraction, length of the skeleton (mm per mm2) and area over that length (px) of a label."""
    per_area = lr.line_length_mm_per_mm2(skeletonize(label))
    length_px = per_area * label.size * lr.PITCH_MM
    return dict(fraction=float(label.mean()), skeleton_mm_per_mm2=float(per_area), width_px=float(label.sum() / length_px) if length_px > 0 else 0.0,
                free_disc_px=float(ndimage.distance_transform_edt(~label).max()))


def mean_of(rows: list[dict]) -> dict:
    return {k: round(float(np.mean([r[k] for r in rows])), 4) for k in rows[0]} | {"n": len(rows), "fraction_sd": round(float(np.std([r["fraction"] for r in rows])), 4)}


def tile(label: np.ndarray, row: int, column: int) -> np.ndarray:
    half = REGION // 2
    return label[row - half : row - half + REGION, column - half : column - half + REGION]


def main() -> None:
    out: dict = {}
    real = {int(p.stem): measures(np.asarray(Image.open(p).convert("L")) > 127) for p in sorted((GIARRATANO / "segmented_images").glob("*.png"))}
    discs = sorted(round(v["free_disc_px"], 1) for v in real.values())
    print(f"real regions: {len(real)}; radius of the largest disc without label, px, sorted: {discs}")
    with_zone = [v for v in real.values() if v["free_disc_px"] >= ZONE_PX]
    beside = [v for v in real.values() if v["free_disc_px"] < ZONE_PX]
    out["real"] = dict(all=mean_of(list(real.values())), with_zone=mean_of(with_zone), beside=mean_of(beside), free_disc_px_sorted=discs,
                       files_with_zone=sorted(n for n, v in real.items() if v["free_disc_px"] >= ZONE_PX))
    for name in ("all", "with_zone", "beside"):
        print(f"real, {name}: {out['real'][name]}")
    print(f"real regions with the zone: files {out['real']['files_with_zone']}")
    centre = c.PIXELS // 2
    for network, instrument in c.COMBINATIONS:
        folder = c.SETS / c.set_name(network, instrument, "svc")
        at_fovea, neighbours, whole = [], [], []
        for path in sorted((folder / "labels" / "all").glob("*.png")):
            label = np.asarray(Image.open(path)) > 127
            whole.append(dict(fraction=float(label.mean())))
            at_fovea.append(measures(tile(label, centre, centre)))
            for d_row, d_column in ((-REGION, 0), (REGION, 0), (0, -REGION), (0, REGION)):
                neighbours.append(measures(tile(label, centre + d_row, centre + d_column)))
        entry = dict(whole_picture_fraction=round(float(np.mean([w["fraction"] for w in whole])), 4), tile_at_fovea=mean_of(at_fovea), four_neighbours=mean_of(neighbours),
                     tiles_at_fovea_with_zone=int(sum(v["free_disc_px"] >= ZONE_PX for v in at_fovea)), neighbours_with_zone=int(sum(v["free_disc_px"] >= ZONE_PX for v in neighbours)))
        out[folder.name] = entry
        print(f"{folder.name}: whole picture {entry['whole_picture_fraction']}; tile at the fovea {entry['tile_at_fovea']} ({entry['tiles_at_fovea_with_zone']} of {len(at_fovea)} hold the zone); "
              f"four neighbours {entry['four_neighbours']} ({entry['neighbours_with_zone']} of {len(neighbours)} hold a disc of {ZONE_PX:.0f} px without label)")
    c.write_json(c.WORK / "all_by_region.json", out)


if __name__ == "__main__":
    main()
