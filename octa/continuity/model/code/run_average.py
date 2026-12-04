"""Several acquisitions of one simulated tissue: what their average shows against one frame, and how much a
pixel on a centre line varies from frame to frame.

    python run_average.py DEVICE NET VARIANT [frames=5]   -> one line in out/average__<device>.jsonl

Needs the pictures of the seeds 1 to N (run_models.py ... seeds=N). Published numbers this is held against,
each by its own rule as far as the rule is known:
  Schmidt 2019 (AngioVue 3x3 mm superficial, 19 subjects): five registered frames averaged have 32 % fewer
      skeleton end points and a 14 % longer mean skeleton branch than one frame (binarisation not described:
      only the relative change can be used). Here: the line set of the colleague at 0.3 and 0.4 W and the
      tracer's drawing (0.25 W) of one frame and of the mean of 2 and of N frames: free ends per mm2 and
      per mm, length, mean length of a stretch between forks or ends.
  Yu 2023 (AngioVue, 20 merged volumes, full-thickness slab): coefficient of variation over the frames of
      the intensity at centre-line pixels: about 33 % in capillaries, about 16 % in major vessels. Here: per
      pixel of the centre lines of the mean picture (crests at 0.25 W in the ring for capillaries, the
      skeleton of the judge's wide-vessel mask for wide vessels), SD over the frames (N - 1, corrected for
      the small sample) over the mean; median over the pixels.
  The colleague's real pairs (Cardiff, Triton): the mean of two registered frames has 0.68 of the free ends
      per mm of one frame at 0.3 W and 0.77 at 0.4 W.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.special import gammaln
from skimage.morphology import skeletonize

HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parents[1]
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code"))
import cont_measures as cm  # noqa: E402
import pictures as pc  # noqa: E402
import tracer as tr  # noqa: E402


def c4(n: int) -> float:
    """Expected sample SD (n - 1) of a normal sample over its true SD."""
    return float(np.sqrt(2.0 / (n - 1)) * np.exp(gammaln(n / 2.0) - gammaln((n - 1) / 2.0)))


def line_numbers(img: np.ndarray, um: float, ring: np.ndarray, valid: np.ndarray) -> dict:
    img = np.asarray(img, float)
    w = cm.white(img)
    c = cm.crests(img, um, ring, w)
    out = {"W": w}
    for cut in (0.3, 0.4):
        ls = cm.line_set(c, cut * w, ring, um)
        st = ls.get("_set")
        n_stretch = int(len(np.unique(st["stretch"][st["inside"] & (st["stretch"] > 0)]))) if st else 0
        length_mm = ls["length_mm_per_mm2"] * ls["area_mm2"]
        out[f"{cut:g}"] = {"length_mm_per_mm2": ls["length_mm_per_mm2"], "ends_per_mm": ls["ends_per_mm"], "ends_per_mm2": ls["ends_per_mm2"], "mean_stretch_um": 1000.0 * length_mm / max(n_stretch, 1)}
    lines = tr.trace(img, um, region=valid)
    m = cm.set_measures(lines, ring, um)
    st = m.get("_set")
    n_stretch = int(len(np.unique(st["stretch"][st["inside"] & (st["stretch"] > 0)]))) if st else 0
    out["tracer"] = {"length_mm_per_mm2": m["length_mm_per_mm2"], "ends_per_mm": m["ends_per_mm"], "ends_per_mm2": m["ends_per_mm2"], "mean_stretch_um": 1000.0 * m["length_mm_per_mm2"] * m["area_mm2"] / max(n_stretch, 1), "share_in_links": m.get("share_in_links")}
    return out


def main() -> None:
    device, net, variant = sys.argv[1:4]
    opts = {a.split("=")[0]: a.split("=")[1] for a in sys.argv[4:] if "=" in a}
    n = int(opts.get("frames", 5))
    folder = HERE / "work" / "renders" / device / variant
    um = pc.rd.UM[device]
    entry = {"device": device, "net": net, "variant": variant, "design": net.split("_")[0], "eye": net.split("_")[1], "frames": n}
    sup = [np.asarray(Image.open(folder / f"{net}__s{s}__superficial.png").convert("L"), float) for s in range(1, n + 1)]
    reg = pc.regions(sup[0], um, device)
    for slab in ("superficial", "all", "deep"):
        if not (folder / f"{net}__s{n}__{slab}.png").exists():
            continue
        frames = sup if slab == "superficial" else [np.asarray(Image.open(folder / f"{net}__s{s}__{slab}.png").convert("L"), float) for s in range(1, n + 1)]
        stack = np.stack(frames)
        res = {"one": line_numbers(frames[0], um, reg["ring"], reg["valid"]), "two": line_numbers(stack[:2].mean(axis=0), um, reg["ring"], reg["valid"]), "all": line_numbers(stack.mean(axis=0), um, reg["ring"], reg["valid"])}
        mean = stack.mean(axis=0)
        sd = stack.std(axis=0, ddof=1) / c4(n)
        cv = sd / np.maximum(mean, 1e-9)
        w = cm.white(mean)
        c = cm.crests(mean, um, reg["ring"], w)
        cap = c["crest"] & (c["brightness"] >= 0.25 * w) & reg["ring"]
        wide = skeletonize(reg["wide_mask"]) & reg["valid"]
        res["frame_cv"] = {"capillary_centre_lines_median": float(np.median(cv[cap])) if cap.any() else None, "capillary_pixels": int(cap.sum()),
                           "capillary_bright_lines_median": float(np.median(cv[cap & (c["brightness"] >= 0.4 * w)])) if (cap & (c["brightness"] >= 0.4 * w)).any() else None,
                           "wide_centre_lines_median": float(np.median(cv[wide])) if wide.any() else None, "wide_pixels": int(wide.sum())}
        # the frames smoothed as a registration of real frames would (bicubic resampling: about half a pixel of blur)
        from scipy import ndimage as ndi

        sm = np.stack([ndi.gaussian_filter(f, 0.5) for f in frames])
        cv2 = (sm.std(axis=0, ddof=1) / c4(n)) / np.maximum(sm.mean(axis=0), 1e-9)
        res["frame_cv_after_half_a_pixel_of_blur"] = {"capillary_centre_lines_median": float(np.median(cv2[cap])) if cap.any() else None, "wide_centre_lines_median": float(np.median(cv2[wide])) if wide.any() else None}
        entry[slab] = res
    with (HERE / "out" / f"average__{device}.jsonl").open("a") as handle:
        handle.write(json.dumps(entry, default=float) + "\n")
    s = entry["superficial"]
    print(f"{device} {net} {variant}: ends per mm2 at 0.4 W: one {s['one']['0.4']['ends_per_mm2']:.0f}, two {s['two']['0.4']['ends_per_mm2']:.0f}, {n} frames {s['all']['0.4']['ends_per_mm2']:.0f}; tracer ends per mm2 {s['one']['tracer']['ends_per_mm2']:.0f} -> {s['all']['tracer']['ends_per_mm2']:.0f}; mean stretch {s['one']['tracer']['mean_stretch_um']:.0f} -> {s['all']['tracer']['mean_stretch_um']:.0f} um; frame CV capillaries {s['frame_cv']['capillary_centre_lines_median']:.3f}, wide {s['frame_cv']['wide_centre_lines_median']}")


if __name__ == "__main__":
    main()
