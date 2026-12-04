# COPY for the bounded experiment. Source: octa/macula/engine/code/macstats.py, unchanged but for this line (it loads the verified counter octa/twigs/verify/code/tree_count.py from its file).
"""What the node table of an eye holds near the macula: the numbers of step 1 of the engine study.

One code for the unchanged engine and for every variant. The crossings on circles are counted by the
verification's own function (`octa/twigs/verify/code/tree_count.crossings`, loaded from its file and not
changed); the supplying vessels, their side branches and their Strahler orders are the block E of the
verification's `tree_tables.py`, written here as a function (the same definitions, line for line).

    measure(nodes) -> dict of numbers of one eye
    table(per_eye) -> the rows of a variant (mean over its eyes)

Lumen classes are by the lumen the eye has (2000 x radius), as the verified counts are ("25.4 of 15 um and
more, 16.9 of 20 um and more, 9.2 of 25 um and more"), unless a name says "average" (the lumen over the
calibre traits: the label cut of the specification).
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np

S = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
_spec = importlib.util.spec_from_file_location("verified_tree_count", S / "octa/twigs/verify/code/tree_count.py")
_tc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_tc)

CIRCLES = (0.60, 0.80, 1.00, 1.20)
CUTS = (15.0, 20.0, 25.0)
# what real pictures show on these circles (vessels that stand out; Triton, PLEX Elite, AngioVue; verified)
REAL_STAND_OUT = {0.60: (4.5, 5.3), 0.80: (8.9, 10.1), 1.00: (11.9, 12.6), 1.20: (13.7, 15.5)}


def _arrays(nodes):
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    par = nodes["parent"].to_numpy().astype(int)
    vt = nodes["vtype"].to_numpy().astype(int)
    lum = 2000.0 * nodes["radius"].to_numpy(float)
    flow = nodes["flow"].to_numpy(float)
    eye = nodes.attrs["anat"]["eye"]
    trait = np.where(vt == 2, eye["caliber"] * eye["vein_to_artery"], eye["caliber"])
    return x, y, par, vt, lum, flow, lum / trait


def _segment_crossings(p1, p2, p3, p4, chunk=400):
    """Number of proper crossings of the segments p1-p2 with the segments p3-p4 (the thin-twigs rule)."""
    d2 = p4 - p3
    total = 0
    for lo in range(0, len(p1), chunk):
        a1, a2 = p1[lo : lo + chunk], p2[lo : lo + chunk]
        d1 = a2 - a1
        den = d1[:, None, 0] * d2[None, :, 1] - d1[:, None, 1] * d2[None, :, 0]
        w = p3[None, :, :] - a1[:, None, :]
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (w[..., 0] * d2[None, :, 1] - w[..., 1] * d2[None, :, 0]) / den
            u = (w[..., 0] * d1[:, None, 1] - w[..., 1] * d1[:, None, 0]) / den
        total += int(((np.abs(den) > 1e-18) & (t >= 0) & (t < 1) & (u >= 0) & (u < 1)).sum())
    return total


def supplying(nodes, entry_radius=1.5, least_um=20.0, follow_mm=1.2):
    """Block E of the verification's tree_tables.py: the vessels of `least_um` and more (lumen of the eye)
    that cross the circle of `entry_radius` inwards, followed along the child of the larger flow."""
    x, y, par, vt, lum, flow, _ = _arrays(nodes)
    n = len(par)
    kids = [[] for _ in range(n)]
    for i in np.nonzero(par >= 0)[0]:
        kids[par[i]].append(i)
    rr = np.hypot(x, y)
    start = [i for i in np.nonzero(par >= 0)[0] if rr[par[i]] > entry_radius >= rr[i] and lum[i] >= least_um]
    order = np.ones(n, int)
    stack, post = [i for i in range(n) if par[i] < 0], []
    while stack:
        i = stack.pop()
        post.append(i)
        stack.extend(kids[i])
    for i in post[::-1]:
        if kids[i]:
            o = sorted((order[k] for k in kids[i]), reverse=True)
            order[i] = o[0] + 1 if len(o) > 1 and o[0] == o[1] else o[0]
    rows = []
    for i in start:
        here, done, branches, side_lumens = i, 0.0, 0, []
        forks_15 = 0
        while done < follow_mm and kids[here]:
            ks = sorted(kids[here], key=lambda k: -flow[k])
            if len(ks) > 1:
                branches += len(ks) - 1
                side_lumens += [lum[k] for k in ks[1:]]
                forks_15 += sum(1 for k in ks[1:] if lum[k] >= 15.0)
            nxt = ks[0]
            done += float(np.hypot(x[nxt] - x[here], y[nxt] - y[here]))
            here = nxt
        rows.append(
            dict(
                vtype=int(vt[i]),
                lumen_start=float(lum[i]),
                lumen_end=float(lum[here]),
                flow_start=float(flow[i]),
                length_followed=done,
                side_branches=branches,
                side_branches_15um=forks_15,
                side_lumen_median=float(np.median(side_lumens)) if side_lumens else float("nan"),
                orders_dropped=int(order[i] - order[here]),
                order_start=int(order[i]),
                ended_early=bool(done < follow_mm),
            )
        )
    return rows


def measure(nodes) -> dict:
    x, y, par, vt, lum, flow, average = _arrays(nodes)
    out: dict = {"rows": int(len(nodes))}
    cross = _tc.crossings(nodes)
    for radius in CIRCLES:
        cs = [c for c in cross if c["radius_mm"] == radius]
        key = f"{radius:.1f}"
        out[f"rows_on_{key}"] = len(cs)
        for cut in CUTS:
            out[f"rows_on_{key}_ge{cut:.0f}"] = sum(c["lumen_um"] >= cut for c in cs)
        out[f"rows_on_{key}_ge30"] = sum(c["lumen_um"] >= 30.0 for c in cs)
        # straight and aimed at the fovea: the course of 200 um is straight (length over chord at most 1.03)
        # and the row lies within 20 degrees of the radius (the rule of the spokes of the pictures, on rows)
        straight = [c for c in cs if np.isfinite(c["length_over_chord"]) and c["length_over_chord"] <= 1.03 and c["angle_deg"] <= 20.0]
        out[f"straight_radial_on_{key}"] = len(straight)
        out[f"straight_radial_on_{key}_ge15"] = sum(c["lumen_um"] >= 15.0 for c in straight)
        out[f"radial_share_on_{key}"] = float(np.mean([c["angle_deg"] <= 20.0 for c in cs])) if cs else float("nan")
        out[f"artery_flow_in_{key}"] = float(sum((1 if c["enters"] else -1) * c["flow_mm2"] for c in cs if c["vtype"] == 1))
    # at the rim of the zone: rows across the 0.45 mm circle (the verification: 0.8 of 25 um and more per eye)
    inner = [c for c in cross if c["radius_mm"] == 0.45]
    out["rows_on_0.45"] = len(inner)
    out["rows_on_0.45_ge20"] = sum(c["lumen_um"] >= 20.0 for c in inner)
    out["rows_on_0.45_ge25"] = sum(c["lumen_um"] >= 25.0 for c in inner)
    # how far the courses of the rows lie off a straight line over 200 um (rms, um), rows on the four circles pooled
    for name, lo, hi in (("lt15", 0, 15), ("15to20", 15, 20), ("20to25", 20, 25), ("ge25", 25, 1e9)):
        rms = np.array([c["rms_um"] for c in cross if c["radius_mm"] in CIRCLES and lo <= c["lumen_um"] < hi], float)
        rms = rms[np.isfinite(rms)]
        out[f"rms_um_{name}"] = rms.tolist()
    # the rows of 20 um and more on the circles of 0.8, 1.0 and 1.2 mm: how many, how many of them lie within
    # 20 degrees of the radius, how many are straight over 200 um (length over chord at most 1.03). Kept as
    # counts so that the shares are taken over the eyes pooled.
    wide = [c for c in cross if c["radius_mm"] in (0.8, 1.0, 1.2) and c["lumen_um"] >= 20.0]
    followed = [c for c in wide if np.isfinite(c["length_over_chord"])]
    out["wide_on_circles_n"] = len(wide)
    out["wide_on_circles_radial_n"] = sum(c["angle_deg"] <= 20.0 for c in wide)
    out["wide_on_circles_followed_n"] = len(followed)
    out["wide_on_circles_straight_n"] = sum(c["length_over_chord"] <= 1.03 for c in followed)
    sup = supplying(nodes)
    out["supplying"] = sup
    out["supplying_n"] = len(sup)
    out["supplying_arterial"] = sum(r["vtype"] == 1 for r in sup)
    # what the labels of a 3 x 3 mm field would hold at a cut of the average lumen
    has = par >= 0
    idx = np.nonzero(has)[0]
    pa, pb = np.c_[x[par[idx]], y[par[idx]]], np.c_[x[idx], y[idx]]
    mid = 0.5 * (pa + pb)
    inside = (np.abs(mid[:, 0]) <= 1.5) & (np.abs(mid[:, 1]) <= 1.5)
    length = np.hypot(*(pa - pb).T)
    for cut in (15.0, 20.0):
        kept = inside & (average[idx] >= cut)
        ka, kv = kept & (vt[idx] == 1), kept & (vt[idx] == 2)
        out[f"kept_mm_per_mm2_cut{cut:.0f}"] = float(length[kept].sum() / 9.0)
        out[f"av_crossings_cut{cut:.0f}"] = _segment_crossings(pa[ka], pb[ka], pa[kv], pb[kv])
    out["length_mm_per_mm2_3mm_all"] = float(length[inside].sum() / 9.0)
    # vessels that run ROUND the fovea: length (mm per eye) of rows whose direction lies more than 60 degrees
    # off the radius, by distance from the fovea and lumen. A ring of wide vessel at the zone is no anatomy,
    # and a count of rows across circles cannot see it.
    direction = (pb - pa) / np.maximum(length, 1e-12)[:, None]
    dist = np.hypot(*mid.T)
    cos_radial = np.abs((direction * mid).sum(1)) / np.maximum(dist, 1e-12)
    round_ = cos_radial < 0.5
    for name, lo, hi in (("within_0.8", 0.0, 0.8), ("0.8_to_1.5", 0.8, 1.5)):
        zone = (dist >= lo) & (dist < hi)
        for cut in (20.0, 25.0):
            sel = zone & (lum[idx] >= cut)
            out[f"round_mm_{name}_ge{cut:.0f}"] = float(length[sel & round_].sum())
            out[f"all_mm_{name}_ge{cut:.0f}"] = float(length[sel].sum())
    ring = (np.hypot(*mid.T) >= 0.5) & (np.hypot(*mid.T) <= 1.4)
    area = np.pi * (1.4**2 - 0.5**2)
    for name, lo, hi in (("lt12", 0, 12), ("12to15", 12, 15), ("15to20", 15, 20), ("20to25", 20, 25), ("ge25", 25, 1e9)):
        out[f"ring_mm_per_mm2_{name}"] = float(length[ring & (lum[idx] >= lo) & (lum[idx] < hi)].sum() / area)
    rr = np.hypot(x, y)
    out["nearest_node_mm"] = float(rr.min())
    for cut in (20.0, 25.0, 30.0):
        sel = lum >= cut
        out[f"nearest_ge{cut:.0f}_mm"] = float(rr[sel].min()) if sel.any() else float("nan")
    return out


def summary(per_eye: list[dict]) -> dict:
    """Means over the eyes of a variant (and pooled numbers of the supplying vessels)."""
    out = {}
    scalar = [k for k, v in per_eye[0].items() if isinstance(v, (int, float))]
    for k in scalar:
        v = np.array([e[k] for e in per_eye], float)
        out[k] = float(np.nanmean(v))
        out[k + "_sd"] = float(np.nanstd(v, ddof=1)) if len(v) > 1 else float("nan")
    for name in ("lt15", "15to20", "20to25", "ge25"):
        pooled = np.concatenate([np.asarray(e[f"rms_um_{name}"], float) for e in per_eye])
        out[f"rms_um_{name}_median"] = float(np.median(pooled)) if len(pooled) else float("nan")
        out[f"rms_um_{name}_n"] = int(len(pooled))
    if "wide_on_circles_n" in per_eye[0]:
        total = lambda k: sum(e[k] for e in per_eye)  # noqa: E731
        out["wide_radial_share"] = total("wide_on_circles_radial_n") / max(total("wide_on_circles_n"), 1)
        out["wide_straight_share"] = total("wide_on_circles_straight_n") / max(total("wide_on_circles_followed_n"), 1)
    sup = [r for e in per_eye for r in e["supplying"]]
    if sup:
        out["side_branches_per_mm"] = float(sum(r["side_branches"] for r in sup) / max(sum(r["length_followed"] for r in sup), 1e-9))
        out["side_branches_15um_per_mm"] = float(sum(r["side_branches_15um"] for r in sup) / max(sum(r["length_followed"] for r in sup), 1e-9))
        out["orders_dropped"] = float(np.mean([r["orders_dropped"] for r in sup]))
        out["order_start"] = float(np.mean([r["order_start"] for r in sup]))
        out["supplying_lumen_start_median"] = float(np.median([r["lumen_start"] for r in sup]))
        full = [r for r in sup if not r["ended_early"]]
        out["supplying_lumen_after_1.2mm_median"] = float(np.median([r["lumen_end"] for r in full])) if full else float("nan")
        out["supplying_followed_whole"] = float(len(full) / len(sup))
        out["side_lumen_median"] = float(np.nanmedian([r["side_lumen_median"] for r in sup]))
    return out
