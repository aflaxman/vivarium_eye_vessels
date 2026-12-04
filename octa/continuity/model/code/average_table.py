"""Five frames against one, and the variation of a pixel between frames: a table from out/average__<device>.jsonl."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for device in ("angiovue_3mm", "triton_3mm"):
    path = HERE / "out" / f"average__{device}.jsonl"
    if not path.exists():
        continue
    rows = {}
    for line in path.read_text().splitlines():
        r = json.loads(line)
        rows[(r["net"], r["variant"])] = r  # the last run of a variant stands
    for (net, variant), r in rows.items():
        for slab in ("superficial", "all", "deep"):
            if slab not in r:
                continue
            s = r[slab]
            one, two, five = s["one"], s["two"], s["all"]
            f = lambda a, b, k1, k2: b[k1][k2] / a[k1][k2] - 1.0 if a[k1][k2] else float("nan")  # noqa: E731
            cv, cvb = s["frame_cv"], s["frame_cv_after_half_a_pixel_of_blur"]
            print(f"{device} {net} {variant} {slab}: free ends per mm2 at 0.3 W: two {f(one, two, '0.3', 'ends_per_mm2'):+.2f}, five {f(one, five, '0.3', 'ends_per_mm2'):+.2f}; at 0.4 W: {f(one, two, '0.4', 'ends_per_mm2'):+.2f}, {f(one, five, '0.4', 'ends_per_mm2'):+.2f}; "
                  f"free ends per mm at 0.3 W (two over one) {two['0.3']['ends_per_mm'] / one['0.3']['ends_per_mm']:.2f}, at 0.4 W {two['0.4']['ends_per_mm'] / one['0.4']['ends_per_mm']:.2f}; "
                  f"tracer: ends per mm2 five {f(one, five, 'tracer', 'ends_per_mm2'):+.2f}, mean stretch {f(one, five, 'tracer', 'mean_stretch_um'):+.2f}, length {f(one, five, 'tracer', 'length_mm_per_mm2'):+.2f}; "
                  f"line set 0.4 W: mean stretch {f(one, five, '0.4', 'mean_stretch_um'):+.2f}, length {f(one, five, '0.4', 'length_mm_per_mm2'):+.2f}; "
                  f"frame CV: capillary centre lines {cv['capillary_centre_lines_median']:.3f} (bright ones {cv['capillary_bright_lines_median']:.3f}), wide {cv['wide_centre_lines_median']:.3f}; after half a pixel of blur {cvb['capillary_centre_lines_median']:.3f} and {cvb['wide_centre_lines_median']:.3f}")
