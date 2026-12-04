"""Matched measurements: one code on real tracings and pictures, on this prototype and on round 1's "units".

    python measure_matched.py tracing PREFIX[,PREFIX...] OUT.json [loss]
        the superficial slab (beds 0 and 1 with the drawn vessels) drawn as a tracer draws a picture
        (binary, 9.9 um, lines of at least 15 um), in four windows of 0.9 mm beside the fovea and one on it,
        measured with graphstats (the code that measured the real tracings)
    python measure_matched.py pictures real|PREFIX[,PREFIX...] OUT.json [loss]
        superficial and deep slabs as pictures (real: OCTAGON 3 mm; network: through the instrument copy,
        slabs cut as for the Triton), binarised by one rule and measured with graphstats
    python measure_matched.py beds PREFIX OUT.json
        every bed alone in the window of 1 x 1 mm at 2 mm nasal, drawn at its lumens on a grid of 1 um
"""
from __future__ import annotations

import json
import sys

import numpy as np
from scipy import ndimage as ndi

import graphstats as G
import interchange as ix
import pattern as PT

LINE_UM = 15.0  # a tracer's line is one to two pixels of 9.9 um (measured: 16 um per length of skeleton)
WINDOWS = {"nasal": (0.95, 0.0), "temporal": (-0.95, 0.0), "superior": (0.0, 0.95), "inferior": (0.0, -0.95)}


def _ends(nodes, seg):
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    return x[a], y[a], x[b], y[b]


def tracing_stats(prefix: str, loss: float = 0.0) -> dict:
    import see

    nodes, segments, meta = ix.load(prefix)
    seg = segments[segments["bed"].isin((0, 1))]
    if loss > 0:
        seg = seg[see.crude_loss(nodes, seg, int(meta["seed"]), loss)]
    xa, ya, xb, yb = _ends(nodes, seg)
    width = np.maximum(2e3 * seg["radius"].to_numpy(), LINE_UM)
    plain, vessel_dir, align = [], [], []
    for centre in WINDOWS.values():
        mask = PT.tracing(xa, ya, xb, yb, width, centre, 0.9)
        st = G.measure_mask(mask, 9.9)
        plain.append(st)
        vessel_dir.append(G.direction_to_wide_vessels(st, mask, 9.9))
        align.append(G.loop_alignment(st, 9.9))
    mask = PT.tracing(xa, ya, xb, yb, width, (0.0, 0.0), 0.9)
    st = G.measure_mask(mask, 9.9)
    return dict(plain=plain, zone=[st], zone_dir=[G.direction_to_zone(st, mask, 9.9)], vessel_dir=vessel_dir, align=align)


def binarise(picture: np.ndarray) -> np.ndarray:
    """One rule for every picture: smoothed with a Gaussian of 0.5 pixel, above Otsu's threshold,
    specks of fewer than 4 pixels removed."""
    from skimage.filters import threshold_otsu

    smooth = ndi.gaussian_filter(picture.astype(float), 0.5)
    mask = smooth > threshold_otsu(smooth)
    lab, count = ndi.label(mask, structure=np.ones((3, 3), bool))
    size = ndi.sum(mask, lab, np.arange(1, count + 1))
    return mask & np.isin(lab, 1 + np.flatnonzero(size >= 4))


def picture_stats(picture: np.ndarray, um: float = 9.375) -> dict:
    mask = binarise(picture)
    st = G.measure_mask(mask, um, order_window_um=150.0)
    st["align"] = G.loop_alignment(st, um)
    return st


def summarise(stats: list[dict]) -> dict:
    out = G.summary(stats)
    if stats and "align" in stats[0]:
        out["loop_alignment"] = dict(mean=float(np.nanmean([s["align"] for s in stats])), sd=float(np.nanstd([s["align"] for s in stats])))
    return out


def bed_stats(prefix: str, centre=(2.0, 0.0), side=1.0) -> dict:
    nodes, segments, meta = ix.load(prefix)
    out = {}
    for bed in (0, 1, 2, 3):
        seg = segments[(segments["bed"] == bed) & (segments["role"] != 0)]
        xa, ya, xb, yb = _ends(nodes, seg)
        lumen = 2e3 * seg["radius"].to_numpy()
        length = np.hypot(xa - xb, ya - yb)
        mx, my = 0.5 * (xa + xb), 0.5 * (ya + yb)
        inside = (np.abs(mx - centre[0]) < side / 2) & (np.abs(my - centre[1]) < side / 2)
        cap = lumen < 10.0
        # loops: enclosed by the vessels with that bed label (the judge's rule); for the superficial bed with the drawn vessels too
        if bed == 1:
            tree = segments[segments["role"] == 0]
            ta, tb, tc, td = _ends(nodes, tree)
            mask = PT.tracing(np.r_[xa, ta], np.r_[ya, tb], np.r_[xb, tc], np.r_[yb, td], np.r_[lumen, 2e3 * tree["radius"].to_numpy()], centre, side, um=2.0, fine=2)
        else:
            mask = PT.tracing(xa, ya, xb, yb, lumen, centre, side, um=2.0, fine=2)
        st = G.measure_mask(mask, 2.0, wide_um=1e9)
        area = st["loop_area_um2"]
        real = area[area >= 100.0]
        between = st["branch_kind"] == 0
        ln, ch = st["branch_length_um"][between], st["branch_chord_um"][between]
        long_ = ln >= 30.0
        out[str(bed)] = dict(
            capillary_length_mm_per_mm2=float(length[inside & cap].sum() / side**2),
            loops=int(len(real)),
            loop_area_mean_um2=float(real.mean()) if len(real) else None,
            loop_area_median_um2=float(np.median(real)) if len(real) else None,
            loop_area_cv=float(real.std() / real.mean()) if len(real) else None,
            loop_elongation_median=float(np.median(st["loop_elongation"][area >= 100.0])) if len(real) else None,
            share_of_window_in_closed_loops=float(real.sum() / 1e6 / side**2),
            junction_share_four_or_more=float((st["junction_degree"] >= 4).mean()) if len(st["junction_degree"]) else None,
            length_between_junctions_um=dict(mean=float(ln.mean()), median=float(np.median(ln))) if len(ln) else None,
            length_over_chord=dict(mean=float(np.mean(ln[long_] / np.maximum(ch[long_], 2.0))), median=float(np.median(ln[long_] / np.maximum(ch[long_], 2.0)))) if long_.any() else None,
            free_ends_per_mm2=float(st["free_ends_per_mm2"]),
            lumen_um=dict(mean=float((lumen * length)[inside & cap].sum() / max(length[inside & cap].sum(), 1e-12))),
        )
    return out


def main() -> None:
    mode, what, out = sys.argv[1], sys.argv[2], sys.argv[3]
    loss = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
    if mode == "tracing":
        parts = [tracing_stats(prefix, loss) for prefix in what.split(",")]
        plain = [s for p_ in parts for s in p_["plain"]]
        for s, p_ in zip(plain, [a for p_ in parts for a in p_["align"]]):
            s["align"] = p_
        zone = [s for p_ in parts for s in p_["zone"]]
        per_eye = [float(np.mean([s["skeleton_mm_per_mm2"] for s in p_["plain"]])) for p_ in parts]
        res = dict(
            what="superficial slab drawn as a tracing; four windows of 0.9 mm at 0.95 mm from the fovea ('plain') and one on the fovea ('zone')",
            loss=loss, networks=what.split(","), plain=summarise(plain), zone=G.summary(zone),
            direction_to_zone=G.pool_bands([d for p_ in parts for d in p_["zone_dir"]]),
            direction_to_wide_vessels=G.pool_bands([d for p_ in parts for d in p_["vessel_dir"]]),
            skeleton_between_eyes=dict(mean=float(np.mean(per_eye)), sd=float(np.std(per_eye)), n=len(per_eye)),
        )
    elif mode == "pictures":
        sup, deep = [], []
        if what == "real":
            import compare_sheet as CS

            for eye in CS.octagon_eyes():
                s, d = CS.real_pair(eye)
                sup.append(picture_stats(s))
                deep.append(picture_stats(d))
            label = "OCTAGON, healthy, 3 mm, Topcon Triton: all eyes"
        else:
            import see

            for prefix in what.split(","):
                pics = see.render(prefix, "triton", loss=loss)
                sup.append(picture_stats(pics["superficial"]))
                deep.append(picture_stats(pics["deep"]))
            label = what
        res = dict(what="slabs as pictures of 320 x 320 pixels, binarised by Otsu's threshold after a Gaussian of 0.5 pixel; direction in windows of 150 um",
                   pictures=label, loss=loss, superficial=summarise(sup), deep=summarise(deep))
    else:
        res = dict(what="each bed alone at 2 mm nasal, capillaries (not drawn, lumen under 10 um) at their lumens on a grid of 1 um", network=what, beds=bed_stats(what))
    json.dump(res, open(out, "w"), indent=1)
    print(out, "written")


if __name__ == "__main__":
    main()
