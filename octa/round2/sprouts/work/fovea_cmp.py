"""The judge's measurements about the fovea (m24) on one network: python fovea_cmp.py PREFIX [design]"""
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging/anatomy_code")
import netlib as nl
import m24_fovea as m24


def fovea(prefix, design="sprouts"):
    net = nl.load(design, "x", prefix=Path(prefix))
    out = m24.measure(net)
    z = out.get("zone_all_vessels", {})
    bands = out.get("bands_from_the_outline", {})
    rings = out.get("rings_about_the_centre", {})
    res = {"zone_area_mm2": z.get("area_mm2"), "acircularity": (z.get("outline_10um") or {}).get("acircularity"), "axis_ratio": z.get("axis_ratio"),
           "declared": out.get("declared_outline", {}), "by_bed": {k: v.get("largest_inscribed_circle_um") for k, v in out.get("zones_by_bed", {}).items()},
           "ring": out.get("terminal_ring", {}), "bands": bands, "rings": rings, "raw": out}
    return res


def b12(d):
    return d.get("capillaries_superficial", 0.0) + d.get("capillaries_intermediate", 0.0)


def show(res, label):
    bands, rings = res["bands"], res["rings"]
    print(label, "zone area", None if res["zone_area_mm2"] is None else round(res["zone_area_mm2"], 3), "declared", round(res["declared"].get("area_mm2", float("nan")), 3),
          "| measured over declared", res["declared"].get("measured_over_declared_area"), "| deepest vessel inside declared um", round(res["declared"].get("deepest_vessel_inside_um", float("nan")), 1))
    print("   acircularity (10 um)", res["acircularity"], "axis ratio", res["axis_ratio"], "| largest circle by bed:", {k[:12]: (None if v is None else round(v)) for k, v in res["by_bed"].items()})
    if bands:
        keys = list(bands.keys())
        def g(k, name): return bands[k].get(name, float("nan")) if k in bands else float("nan")
        print("   bands from the outline (um):", {k: {"svp caps": round(g(k, "capillaries_superficial"), 1), "beds 1+2": round(b12(bands[k]), 1), "sup slab all": round(g(k, "superficial_slab_all_vessels (beds 0, 1 and drawn)"), 1)} for k in keys[:4]})
        plateau = np.mean([b12(bands[k]) for k in keys if k.startswith(("400", "600", "800"))])
        first = b12(bands[[k for k in keys if k.startswith("0") and "200" in k][0]])
        print("   B1 svp capillaries in the first 45 um:", round(g(keys[0], "capillaries_superficial"), 1), "[30.3 to 34.0]   B2 beds 1+2 first 200 um over plateau 400-1000:", round(first / plateau, 2), "[0.78]")
    if rings:
        print("   B3 beds 1+2 in rings 300-400 and 400-800 um:", {k: round(b12(v), 1) for k, v in rings.items() if k.startswith(("300", "400"))}, "[35; 46]")
    r = res["ring"]
    if r:
        print("   ring: length mm", round(r["length_mm"], 2), "share by bed", {k[:5]: round(v, 2) for k, v in r["share_by_bed"].items()}, "drawn share", round(r["share_drawn_vessels"], 2))


if __name__ == "__main__":
    res = fovea(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "sprouts")
    show(res, sys.argv[1].split("/")[-1])
