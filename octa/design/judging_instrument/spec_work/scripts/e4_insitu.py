"""Experiment E4: Mo's study inside the rendered eye, for the pictures of experiment E3.

Uses the measuring judge's insitu.py (Lookup, summarise) and measures.py unchanged: every ridge and every
piece of a wide vessel found in an E3 picture is given the lumen of the vessel under it; width by the rule
of the steepest points on the enlarged picture minus the true lumen, weighted to Mo's lumens.

    python e4_insitu.py E3_DIR OUT.json LABEL [LABEL ...]
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CODE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging_instrument/measure_code")
sys.path.insert(0, str(CODE))
import insitu  # noqa: E402
import measures as ms  # noqa: E402
import realdata as rd  # noqa: E402
import render_lib as rl  # noqa: E402

E3, OUT = Path(sys.argv[1]), Path(sys.argv[2])
BEDS = {"superficial": (0, 1), "all": (0, 1, 2, 3, 4)}
UM = 3000.0 / 304
result = {}
for label in sys.argv[3:]:
    for slab, beds in BEDS.items():
        rows = []
        for net in ("mesh_2001_3", "units_2001_3", "growth_2001_3"):
            nodes, segments, meta = rl.network(net)
            lookup = insitu.Lookup(nodes, segments, beds)
            side = meta["field"]["side"]
            cx, cy = meta["field"]["centre"]
            for seed in (1, 2):
                path = E3 / f"{net}__{label}__s{seed}__{slab}.png"
                if not path.exists():
                    continue
                img = np.asarray(Image.open(path)).astype(np.float32)
                res = ms.measure_picture(img, UM, rd.valid_mask("angiovue_3mm", img.shape))
                v = res["V"]
                for what, items in (("ridge", res["_aux"]["ridge_detail"]), ("wide", res["_aux"]["wide_detail"])):
                    for item in items:
                        x = cx - side / 2 + (item["col"] + 0.5) * UM / 1000.0
                        y = cy + side / 2 - (item["row"] + 0.5) * UM / 1000.0
                        truth = lookup.under(x, y)
                        if truth is None:
                            continue
                        rows.append({"what": what, "net": net, "seed": seed, **truth, "fwhm_um": item["fwhm_um"], "mo_width_um": item.get("mo_width_um", float("nan")), "brightness_rel": (item["brightness"] if what == "ridge" else item["plateau"]) / v})
        if not rows:
            continue
        s = insitu.summarise(rows)
        result[f"{label}/{slab}"] = s
        OUT.write_text(json.dumps(result, indent=1, default=float) + "\n")
        mo, weighted = s.get("as_mo_2016"), s.get("as_mo_2016_with_mo_lumens")
        print(label, slab, "vessels", len(rows))
        print("  as Mo:", {k: round(v, 2) for k, v in mo.items()})
        print("  with Mo's lumens:", {k: round(v, 2) for k, v in weighted.items()})
        print("  wide 14 to 38.7 um:", s.get("lumens_14_to_38p7_um"), " thin:", s.get("lumens_3p6_to_14_um"))
        for b in s["by_lumen"]:
            print(f"   lumen {b['lumen_from_um']:>5} to {b['lumen_to_um']:>5} um: n {b['n']:5d}, brightness/V {b['brightness_rel_median']:.2f} ({b['brightness_rel_p10']:.2f} to {b['brightness_rel_p90']:.2f}), width as Mo {b['mo_width_median_um']:.1f}, widening {b['widening_mo_mean_um']:.1f}")
