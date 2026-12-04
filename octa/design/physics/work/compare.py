"""Side by side: real medians of a device against renderings of its preset."""
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "proto"))
import numpy as np
import measure_render, octa_instrument as oi

KEYS = ["plateau.plateau", "plateau.spread", "background.mean", "background.sd", "background_rel.mean", "background_rel.sd", "background.zero_share",
        "background.acf_x1", "background.acf_y1", "background.acf_x2", "background.acf_y2", "background.row_share", "background.col_share",
        "grey.p05", "grey.p25", "grey.p50", "grey.p75", "grey.p95", "grey.p99", "grey.zero_share", "grey.white_share",
        "ridges.thin_fwhm_median", "ridges.thin_fwhm_p10", "ridges.fwhm_min", "ridges.thin_derivative_median", "ridges.thin_peak_rel_median",
        "ridges.wide_edge_20_80_median", "lines.rows.events", "lines.cols.events", "lines.rows.median_correlation", "spectrum.high_over_low", "spectrum.anisotropy"]
MATCH = {
    "angiovue_3mm": {"superficial": "angiovue_3mm_superficial_rose", "deep_complex": "angiovue_3mm_deep_rose", "all": "angiovue_3mm_both_rose"},
    "angiovue_6mm_hd": {"superficial": "angiovue_6mm_superficial_edmond", "deep_complex": "angiovue_6mm_deep_edmond"},
    "triton_3mm": {"superficial": "triton_3mm_superficial_octagon", "deep_complex": "triton_3mm_deep_octagon"},
    "triton_6mm": {"superficial": "triton_6mm_superficial_octagon", "deep_complex": "triton_6mm_deep_octagon"},
    "plex_3mm": {"superficial": "plex_3mm_superficial_aroma", "deep_complex": "plex_3mm_deep_aroma", "retina": "plex_3mm_retina_aroma"},
    "plex_6mm": {"superficial": "plex_6mm_superficial_aroma", "deep_complex": "plex_6mm_deep_aroma"},
}
PAIRS = {"angiovue_3mm": "angiovue_3mm_rose_deep_vs_superficial", "angiovue_6mm_hd": "angiovue_6mm_edmond_deep_vs_superficial", "triton_3mm": "triton_3mm_octagon_deep_vs_superficial",
         "triton_6mm": "triton_6mm_octagon_deep_vs_superficial", "plex_3mm": "plex_3mm_aroma_deep_vs_superficial", "plex_6mm": "plex_6mm_aroma_deep_vs_superficial"}

def show(preset, real, eyes=None, seeds=(1,), slabs=None):
    eyes = (("eye2001_3mm", "eye2003_3mm") if preset.field_mm < 4 else ("eye2001_6mm",)) if eyes is None else eyes
    match = MATCH[preset.name.split("+")[0]]
    slabs = tuple(match) if slabs is None else slabs
    t = time.time()
    res = measure_render.measure_preset(preset, eyes=eyes, seeds=seeds, slabs=tuple(s for s in slabs))
    print("preset %s: %.1f s per render, total %.0f s" % (preset.name, res["seconds_per_render"], time.time() - t))
    head = "%-30s" % "quantity"
    for slab in slabs:
        head += "%20s" % (slab[:12] + " real|sim")
    print(head)
    for key in KEYS:
        line = "%-30s" % key
        for slab in slabs:
            r = real["sets"][match[slab]]["summary"].get(key)
            s = res["sets"][slab]["summary"].get(key)
            line += "%10s%10s" % ("-" if r is None else "%.3g" % r["median"], "-" if s is None else "%.3g" % s["median"])
        print(line)
    pair = real["pairs"].get(PAIRS[preset.name.split("+")[0]])
    for key in ("r_all", "r_outside", "replica", "copy_share"):
        line = "%-30s" % ("deep vs superficial " + key)
        line += "  real %s" % ("-" if pair is None else "%.3f (%.3f..%.3f)" % (pair["summary"][key]["median"], pair["summary"][key]["q25"], pair["summary"][key]["q75"]))
        for name in ("deep_complex", "deep_complex_no_removal"):
            if name in res["pairs"] and res["pairs"][name]["pairs"]:
                line += "  sim %s %.3f" % (name[12:] or "removal", res["pairs"][name]["summary"][key]["median"])
        print(line)
    for name, row in measure_render.width_table(res["widths"]).items():
        print("  width %-22s n %4d lumen %5.1f fwhm %5.1f (+%4.1f) derivative +%4.1f peak_rel %.2f" % (name, row["n"], row["lumen_median"], row["fwhm_median"], row["fwhm_minus_lumen_median"], row["derivative_minus_lumen_median"], row["peak_rel_median"]))
    return res

if __name__ == "__main__":
    real = json.load(open(Path(__file__).resolve().parent / "real_measures.json"))
    preset = oi.PRESETS[sys.argv[1]]
    overrides = {}
    for item in sys.argv[2:]:
        k, v = item.split("=")
        current = getattr(preset, k)
        overrides[k] = type(current)(v) if not isinstance(current, tuple) else tuple(float(x) for x in v.split(","))
    show(oi.replace(preset, **overrides), real)
