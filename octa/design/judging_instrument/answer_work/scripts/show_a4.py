"""Print the mean numbers of a4 runs (out/a4/a4_<tag>.json)."""
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "out" / "a4"


def show(tag):
    f = OUT / f"a4_{tag}.json"
    if not f.exists():
        print("missing", tag)
        return
    d = json.loads(f.read_text())
    m = d["mean"]
    s = m["superficial"]
    g = lambda e, k: e.get(k, float("nan"))
    print(tag)
    print(f"  sup: V {s['V']:.0f} p99 {s['grey_p99']:.0f} ridges {s['ridge_brightness_rel']:.3f} p10 {s['ridge_brightness_p10_rel']:.3f} beading {s['ridge_beading_cv']:.3f} grain {g(s, 'wide_grain_cv'):.3f} gap {s['ridge_gap_rel']:.3f} median {s['grey_p50_rel']:.3f} density {s['density']:.3f} skel {s['skeleton_mm_per_mm2']:.1f} wide {g(s, 'wide_fwhm_um'):.1f} ridge {s['ridge_fwhm_um']:.1f} | zone {s['zone_mean_rel']:.3f} {s['zone_sd_rel']:.3f} {s['zone_black_share']:.3f} black {s['grey_black_share']:.3f} sat {s['grey_saturated_share']:.4f} acf {s['acf_x1']:.3f}")
    for slab in ("deep", "deep_raw"):
        e = m[slab]
        print(f"  {slab}: ridges {e['ridge_brightness_rel']:.3f} p99 {e['grey_p99']:.0f} beading {e['ridge_beading_cv']:.3f} median {e['grey_p50_rel']:.3f} density {e['density']:.3f} skel {e['skeleton_mm_per_mm2']:.1f} zone {e['zone_mean_rel']:.3f} {e['zone_sd_rel']:.3f} {e['zone_black_share']:.3f} black {e['grey_black_share']:.3f} | on wide {g(e, 'pair_deep_on_wide'):.0f} beside {g(e, 'pair_deep_beside_wide'):.0f} copy {g(e, 'pair_copy_of_wide_vessels'):+.3f} corr {e['pair_correlation']:.3f}")
    e = m["all"]
    print(f"  all: median {e['grey_p50_rel']:.3f} density {e['density']:.3f} skel {e['skeleton_mm_per_mm2']:.1f} ridges {e['ridge_brightness_rel']:.3f} zone {e['zone_mean_rel']:.3f} {e['zone_sd_rel']:.3f}")
    pw = d["plateau_against_width"]
    slope = f"{pw['slope_per_10um']:+.4f} +- {pw['se']:.4f} ({pw['pieces']} pieces)" if pw else "too few pieces"
    print(f"  white {d['white_v']:.3f}; plateau against width {slope}; acquisition {d['acquisition_s']:.2f} s; occupancy {d['occupancy_s']:.1f} s; beam {d['beam_law_s']:.1f} s; peak {d['peak_mb']:.0f} MB; {d['seconds']:.0f} s in all")


for tag in sys.argv[1:]:
    show(tag)
