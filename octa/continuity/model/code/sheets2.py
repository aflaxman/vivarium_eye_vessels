"""Sheets of the closing: a real picture beside the chain as specified, the instrument changed, and the
instrument changed on a slab without its thin drawn vessels; and the same pictures drawn by the common tracer.

    python sheets2.py [EYE] [VARIANT VARIANT]      -> sheets/*.png      (default 6001, VLB and D20_VLB)

No ROSE picture is read or drawn. Real pictures: OCTAGON (Topcon Triton 3 mm, healthy) and, for the AngioVue
geometry, regions of the development part of Giarratano et al. (regions 1 to 30; superficial slab only,
0.9 mm). There is no open real deep slab of an AngioVue 3 mm scan on disk: that panel shows renderings only.
Functions of the first agent's sheets_m.py are used as they are.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sheets_m as S  # noqa: E402

rd, pc, rm = S.rd, S.pc, S.rm
NAMES = {"A0": "chain as specified (A0)", "VLB": "instrument changed (VLB)", "VL": "instrument changed (VL)", "D20_VLB": "VLB, no drawn vessel under 20 um (probe)", "D20_VL": "VL, no drawn vessel under 20 um (probe)",
         "FD15_VLB": "VLB, no nerve-fibre bed, no drawn vessel under 15 um (probe)"}


def main() -> None:
    eye = sys.argv[1] if len(sys.argv) > 1 else "6001"
    variants = ["A0"] + (sys.argv[2:] or ["VLB", "D20_VLB"])
    item = rd.scans("triton_3mm")[7]
    um_t = item["um"]
    real = {slab: rd.read_grey(p) for slab, p in item["slabs"].items()}
    for design in ("lobules", "sprouts", "units"):
        net = f"{design}_{eye}_3"
        have = [v for v in variants if (S.RENDERS / "triton_3mm" / v / f"{net}__s1__superficial.png").exists()]
        cols = ["real: OCTAGON, one healthy eye"] + [NAMES.get(v, v) for v in have]
        cells, cells_tr = {}, {}
        for slab in ("superficial", "deep"):
            pics = [real.get(slab)] + [S.grey(S.RENDERS / "triton_3mm" / v / f"{net}__s1__{slab}.png") for v in have]
            for c, p in zip(cols, pics):
                cells[(slab, c)] = None if p is None else S.crop(np.asarray(p), p.shape[0] // 2 + 40, p.shape[1] // 2 + 40, 200)
                cells_tr[(slab, c)] = None if p is None else S.crop(S.traced(p, um_t, "triton_3mm"), p.shape[0] // 2 + 40, p.shape[1] // 2 + 40, 200)
        S.sheet(cols, ["superficial", "deep"], cells, 2, f"triton_{design}_{eye}.png", f"Topcon Triton 3 mm geometry, 1.9 mm of the field, one acquisition each. Rendered: design '{design}', eye {eye}. Rows: superficial, deep slab. The probe leaves segments out: a wide vessel ends where its thin continuation was taken. Read by an AI vision model.")
        S.sheet(cols, ["superficial", "deep"], cells_tr, 2, f"tracings_triton_{design}_{eye}.png", "The same pictures drawn by the common tracer (centre lines at 0.25 of the white level, nothing removed); free ends in red. Rows: superficial, deep slab.")
    regions = [it for it in pc.giarratano() if it["key"] in ("7", "12")]
    um_a, um_r = regions[0]["um"], rd.UM["angiovue_3mm"]
    for design in ("lobules", "sprouts", "units"):
        net = f"{design}_{eye}_3"
        have = [v for v in variants if (S.RENDERS / "angiovue_3mm" / v / f"{net}__s1__superficial.png").exists()]
        cols = ["real: Giarratano region (development part)"] + [NAMES.get(v, v) for v in have]
        sup = {v: S.grey(S.RENDERS / "angiovue_3mm" / v / f"{net}__s1__superficial.png") for v in have}
        deep = {v: S.grey(S.RENDERS / "angiovue_3mm" / v / f"{net}__s1__deep.png") for v in have}
        reg = pc.regions(sup["A0"], um_r, "angiovue_3mm")
        tiles = {v: rm.region_tiles(np.asarray(img), reg["zone_row"], reg["zone_col"]) for v, img in sup.items()}
        tiles_deep = {v: rm.region_tiles(np.asarray(img), reg["zone_row"], reg["zone_col"]) for v, img in deep.items()}
        cells, cells_tr = {}, {}
        rows = ["superficial, beside the fovea (1)", "superficial, beside the fovea (2)", "deep, beside the fovea"]
        for row_name, region, tile in ((rows[0], regions[0], "left"), (rows[1], regions[1], "up")):
            pics = [rd.read_grey(region["slabs"]["superficial"])] + [tiles[v][tile] for v in have]
            for c, p in zip(cols, pics):
                cells[(row_name, c)] = np.asarray(p)[:91, :91]
                cells_tr[(row_name, c)] = S.traced(np.asarray(p)[:91, :91], um_a if c.startswith("real") else um_r, None)
        for c, p in zip(cols, [None] + [tiles_deep[v]["left"] for v in have]):
            cells[(rows[2], c)] = None if p is None else np.asarray(p)[:91, :91]
            cells_tr[(rows[2], c)] = None if p is None else S.traced(np.asarray(p)[:91, :91], um_r, None)
        S.sheet(cols, rows, cells, 4, f"angiovue_{design}_{eye}.png", f"Optovue AngioVue 3 mm geometry, regions of 0.9 mm beside the fovea, one acquisition each. Rendered: design '{design}', eye {eye}. Rows: two superficial regions, one deep region (no open real deep slab on disk; no ROSE picture is shown).")
        S.sheet(cols, rows, cells_tr, 4, f"tracings_angiovue_{design}_{eye}.png", "The same regions drawn by the common tracer (centre lines at 0.25 of the white level); free ends in red.")


if __name__ == "__main__":
    main()
