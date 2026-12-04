"""Judge B, pictures: one code for real exports and for renderings of one device.

    python pic_measure.py rendered            every render of renders/ that is not measured yet -> measured_rendered.jsonl
    python pic_measure.py real DEVICE [N]     real scans of the device -> measured_real_DEVICE.jsonl
                                              triton_3mm: OCTAGON healthy, all 36; plex_3mm: AROMA graded Good, every third
                                              of the 109 in the order of the index (36 scans). N: only the first N.
    python pic_measure.py selftest            the judge's own additions on synthetic pictures with a known answer

A scan is its superficial and its deep picture. Applied to each, unchanged:
  measures.py (the measuring judge's)      plateau V, vessel mask (0.35 V), avascular zone, skeleton length, density
  continuity/real/code (run_measure.measure_scan: cont_measures.measure_bed in the parafoveal ring of
                        pictures.regions, and the tracer)   closed share against the cut, free ends, links,
                        largest piece, alignment between strands; read at equal length of line by this file
  twigs/code/spokes.py                     vessels that stand out and straight ones aimed at the fovea per circle,
                                           spread of the bed's brightness between crossings
This judge's own additions (function `extra`; tested by `selftest`), because no code that is not a builder's
measures them:
  zone border    of the zone of measures.avascular_zone: acircularity = perimeter / (2 sqrt(pi area)) with the
                 perimeter of the outline followed at pixel resolution (skimage.measure.perimeter), and roughness =
                 SD of (radius of the border about the centroid less its running mean over 60 degrees) over the
                 mean radius, on 360 directions.
  tiles          SD over mean of the share of mask pixels (0.35 V) over tiles of 300 um in the bed region of
                 pictures.regions between 0.5 and 1.4 mm from the zone centre (tiles at least 80 % inside).
  deep centres   a bright centre of the deep slab is a local maximum of the picture smoothed with a Gaussian of
                 15 um that stands at least 1.0 robust SD of that smoothed picture above the median of the picture
                 smoothed with 100 um there, at least 90 um from a higher one; counted per mm2 of the ring.
  convergence    about every centre, over the crest pixels (cont_measures.crests, brightness at least 0.2 W)
                 30 to 120 um from it: the mean of cos 2(angle of the line - direction to the centre): +1 lines
                 that point at the centre (a star), 0 no order, -1 lines that run round it. The same about
                 control points (the points of a 150 um grid in the ring that lie at least 90 um from every
                 centre) says what a bed without centres gives.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[3]
for folder in (OCTA / "design" / "judging_instrument" / "measure_code", OCTA / "twigs" / "code", OCTA / "continuity" / "real" / "code"):
    sys.path.insert(0, str(folder))
import cont_measures as cm  # noqa: E402
import measures as ms  # noqa: E402
import pictures as pc  # noqa: E402
import run_measure as rm  # noqa: E402
import spokes as sp  # noqa: E402

rd = pc.rd
RING_UM = (500.0, 1400.0)


def at_length(row: dict, target: float, name: str):
    """continuity/real/code/tables.at_length, copied: a by-cut curve read at the cut that leaves `target` mm/mm2 of line."""
    cuts, length = row.get("cuts"), row.get("by_cut_length_mm_per_mm2")
    series = cuts if name == "cut" else row.get(name)
    if cuts is None or length is None or series is None:
        return None
    for i in range(len(cuts) - 1):
        a, b = length[i], length[i + 1]
        if a is None or b is None or series[i] is None or series[i + 1] is None:
            continue
        if a >= target > b:
            f = (a - target) / max(a - b, 1e-12)
            if not (np.isfinite(series[i]) and np.isfinite(series[i + 1])):
                return None
            return float(series[i] + f * (series[i + 1] - series[i]))
    return None


def at_length_main(row: dict, target: float, name: str):
    """continuity/real/code/tables.at_length_main, copied: a quantity of the cuts 0.3, 0.4, 0.5 W read at equal length."""
    points = [(row.get(f"length_mm_per_mm2@{c}"), row.get(f"{name}@{c}")) for c in ("0.3", "0.4", "0.5")]
    for (a, va), (b, vb) in zip(points[:-1], points[1:]):
        if a is None or b is None or va is None or vb is None or not (np.isfinite(va) and np.isfinite(vb)):
            continue
        if a >= target > b:
            return float(va + (a - target) / max(a - b, 1e-12) * (vb - va))
    return None


def zone_border(region: np.ndarray, um: float) -> dict:
    from skimage.measure import perimeter

    if not region.any():
        return {}
    area = float(region.sum())
    per = float(perimeter(region, neighborhood=4))
    rows, cols = np.nonzero(region)
    r0, c0 = rows.mean(), cols.mean()
    edge = region & ~ndi.binary_erosion(region)
    er, ec = np.nonzero(edge)
    theta = np.arctan2(er - r0, ec - c0)
    radius = np.hypot(er - r0, ec - c0)
    bins = np.floor((theta + np.pi) / (2 * np.pi) * 360).astype(int) % 360
    far = np.full(360, np.nan)
    for b in range(360):
        sel = bins == b
        if sel.any():
            far[b] = radius[sel].max()
    if np.isnan(far).any():
        idx = np.arange(360)
        good = ~np.isnan(far)
        far = np.interp(idx, idx[good], far[good], period=360)
    smooth = ndi.uniform_filter1d(far, 60, mode="wrap")
    dr, dc = rows - r0, cols - c0
    cov = np.cov(np.vstack([dr, dc]))
    ev = np.sort(np.linalg.eigvalsh(cov))
    return {"zone_area_mm2_own": area * um * um * 1e-6, "zone_acircularity": per / (2.0 * np.sqrt(np.pi * area)), "zone_roughness": float(np.std(far - smooth) / far.mean()),
            "zone_axis_ratio": float(np.sqrt(ev[1] / max(ev[0], 1e-12)))}


def tile_variation(mask: np.ndarray, bed: np.ndarray, radius_um: np.ndarray, um: float, tile_um: float = 300.0) -> dict:
    region = bed & (radius_um >= RING_UM[0]) & (radius_um <= RING_UM[1])
    t = max(4, int(round(tile_um / um)))
    values = []
    for r in range(0, mask.shape[0] - t + 1, t):
        for c in range(0, mask.shape[1] - t + 1, t):
            inside = region[r : r + t, c : c + t]
            if inside.mean() >= 0.8:
                values.append(float(mask[r : r + t, c : c + t][inside].mean()))
    v = np.array(values)
    return {"tiles": int(len(v)), "tile_density_mean": float(v.mean()) if len(v) else float("nan"), "tile_density_cv": float(v.std() / v.mean()) if len(v) > 3 and v.mean() > 0 else float("nan")}


def deep_centres(deep: np.ndarray, um: float, ring: np.ndarray, valid: np.ndarray) -> dict:
    img = np.asarray(deep, dtype=float)
    s15 = ndi.gaussian_filter(img, 15.0 / um)
    s100 = ndi.gaussian_filter(img, 100.0 / um)
    spread = ms.robust_sd(s15[ring])
    reach = max(2, int(round(90.0 / um)))
    top = ndi.maximum_filter(s15, size=2 * reach + 1)
    peaks = (s15 >= top) & (s15 - s100 >= 1.0 * spread) & ring
    pr, pc_ = np.nonzero(peaks)
    area_mm2 = float(ring.sum() * um * um * 1e-6)
    out = {"deep_centres": int(len(pr)), "deep_centres_per_mm2": float(len(pr) / max(area_mm2, 1e-12)), "deep_s15_robust_sd_over_median": float(spread / max(np.median(s15[ring]), 1e-9))}
    c = cm.crests(img, um, valid)
    w = cm.white(img)
    keep = c["crest"] & (c["brightness"] >= 0.2 * w)
    kr, kc = np.nonzero(keep)
    ang = c["angle"][kr, kc]  # 0 = along a row (columns change), from +column towards +row

    def about(points_r, points_c):
        from scipy.spatial import cKDTree

        if len(points_r) == 0 or len(kr) == 0:
            return float("nan"), 0
        tree = cKDTree(np.column_stack([kr, kc]) * um)
        total, weight = 0.0, 0
        for r, col in zip(points_r, points_c):
            near = np.array(tree.query_ball_point([r * um, col * um], 120.0), dtype=int)
            if len(near) == 0:
                continue
            dr, dc = (kr[near] - r) * um, (kc[near] - col) * um
            d = np.hypot(dr, dc)
            sel = d >= 30.0
            if not sel.any():
                continue
            to_centre = np.arctan2(dr[sel], dc[sel])
            total += float(np.cos(2.0 * (ang[near][sel] - to_centre)).sum())
            weight += int(sel.sum())
        return (total / weight if weight else float("nan")), weight

    conv, n = about(pr, pc_)
    step = max(4, int(round(150.0 / um)))
    gr, gc = np.meshgrid(np.arange(step // 2, img.shape[0], step), np.arange(step // 2, img.shape[1], step), indexing="ij")
    gr, gc = gr.ravel(), gc.ravel()
    ok = ring[gr, gc]
    if len(pr):
        from scipy.spatial import cKDTree

        far = cKDTree(np.column_stack([pr, pc_]) * um).query(np.column_stack([gr, gc]) * um)[0] >= 90.0
        ok &= far
    ctrl, m = about(gr[ok], gc[ok])
    out.update({"deep_convergence_on_centres": conv, "deep_convergence_pixels": n, "deep_convergence_on_control_points": ctrl, "deep_control_points": int(ok.sum()),
                "deep_convergence_excess": float(conv - ctrl) if np.isfinite(conv) and np.isfinite(ctrl) else float("nan")})
    return out


def extra(pictures: dict, um: float, device: str, reg: dict) -> dict:
    out: dict = {}
    valid = reg["valid"]
    out["superficial"] = dict(zone_border(reg["zone_region"], um)) if reg["zone_ok"] else {}
    zone = {"ok": reg["zone_ok"], "region": reg["zone_region"]}
    for slab, img in pictures.items():
        img = np.asarray(img, dtype=float)
        mask = ms.vessel_mask(img, valid, reg["V"])
        d = out.setdefault(slab, {})
        d.update({f"fixed_mask_{k}": v for k, v in ms.density_measures(mask, um, valid, zone).items()})
        skeleton = ms.skeletonize(mask) & reg["ring"]
        d["fixed_mask_skeleton_mm_per_mm2_ring"] = float(ms.skeleton_length_px(skeleton) * um * 1e-3 / max(reg["ring"].sum() * um * um * 1e-6, 1e-12))
        d.update(tile_variation(mask, reg["bed"], reg["radius_um"], um))
    if "deep" in pictures:
        ring_all = valid & (reg["radius_um"] >= RING_UM[0]) & (reg["radius_um"] <= RING_UM[1])
        out["deep"].update(deep_centres(pictures["deep"], um, ring_all, valid))
    return out


def measure(pictures: dict, um: float, device: str, with_cont: bool = True) -> dict:
    pictures = {k: np.asarray(v, dtype=float) for k, v in pictures.items() if k in ("superficial", "deep")}
    reg = pc.regions(pictures["superficial"], um, device)
    out: dict = {slab: {} for slab in pictures}
    if with_cont:
        results, _ = rm.measure_scan(pictures, um, device)
        for slab, m in results.items():
            out[slab].update(m)
    for slab, m in extra(pictures, um, device, reg).items():
        out[slab].update(m)
    spokes = sp.plain(sp.measure(pictures["superficial"], um, reg["valid"]), with_crossings=False)
    out["superficial"]["spokes"] = spokes["circles"]
    out["superficial"]["spokes_picture"] = spokes["picture"]
    for slab, m in out.items():
        m.update({"V": reg["V"], "zone_ok": reg["zone_ok"], "zone_area_mm2": reg["zone_area_mm2"], "zone_inscribed_radius_um": reg["zone_inscribed_radius_um"]})
    return out


def done(path: Path) -> set:
    return {json.loads(line)["key"] for line in path.read_text().splitlines()} if path.exists() else set()


def run_rendered() -> None:
    path = HERE / "measured_rendered.jsonl"
    have = done(path)
    with path.open("a") as handle:
        for record in sorted((HERE / "renders").glob("*__record.json")):
            key = record.name.replace("__record.json", "")
            if key in have:
                continue
            info = json.loads(record.read_text())
            start = time.time()
            pictures = {slab: rd.read_grey(HERE / "renders" / f"{key}__{slab}.png") for slab in ("superficial", "deep")}
            m = measure(pictures, rd.UM[info["device"]], info["device"])
            handle.write(json.dumps({"key": key, "source": "rendered", "design": info["design"], "seed": info["seed"], "device": info["device"], "slabs": m}, default=float) + "\n")
            handle.flush()
            print(time.strftime("%H:%M:%S", time.gmtime()), key, f"{time.time() - start:.0f} s", flush=True)


def real_items(device: str) -> list[dict]:
    if device == "triton_3mm":
        items = rd.scans("triton_3mm")
        for n, item in enumerate(items):
            item["index"] = n
        return items
    items = rd.scans("plex_3mm", quality=("Good",))
    for n, item in enumerate(items):  # folder names are subject codes: number the scans instead
        item["key"], item["index"] = f"good{n:03d}", n
    return items[::3]


OWN = 12  # real scans per device on which the continuity measures are computed here; for the others they are read from that experiment's file


def run_real(device: str, limit: int | None = None) -> None:
    """The continuity measures (run_measure.measure_scan) of the first OWN scans are computed here and held against the
    continuity experiment's own file (continuity/real/out/measured__real__DEVICE.jsonl, same code, same pictures); for the
    other scans they are taken from that file (time: nine jobs share four cores). Everything else is computed here."""
    path = HERE / f"measured_real_{device}.jsonl"
    have = done(path)
    items = real_items(device)[:limit]
    theirs: dict = {}
    for line in (OCTA / "continuity" / "real" / "out" / f"measured__real__{device}.jsonl").read_text().splitlines():
        r = json.loads(line)
        theirs.setdefault(r["key"], {})[r["slab"]] = r
    with path.open("a") as handle:
        for count, item in enumerate(items):
            if item["key"] in have or "deep" not in item["slabs"]:
                continue
            start = time.time()
            pictures = {slab: rd.read_grey(item["slabs"][slab]) for slab in ("superficial", "deep")}
            if pictures["superficial"].shape != pictures["deep"].shape or pictures["superficial"].shape[0] != pictures["superficial"].shape[1]:
                continue
            own = count < OWN or item["key"] not in theirs
            m = measure(pictures, rd.UM[device], device, with_cont=own)
            check = None
            if item["key"] in theirs:
                if own:
                    keys = ("cc_rater_rule", "cut_for_15mm", "alignment_between_300@0.4", "share_in_links@0.4", "crest_pixels_mm_per_mm2")
                    check = max(abs((m[slab].get(k) or 0.0) - (theirs[item["key"]][slab].get(k) or 0.0)) for slab in ("superficial", "deep") for k in keys)
                else:
                    for slab in ("superficial", "deep"):
                        m[slab] = {**{k: v for k, v in theirs[item["key"]][slab].items() if k not in ("source", "set", "device", "slab", "key", "tile")}, **m[slab]}
            handle.write(json.dumps({"key": item["key"], "index": item["index"], "source": "real", "device": device, "continuity_measures": "computed here" if own else "read from the continuity experiment's file",
                                     "largest_difference_from_that_file_in_five_keys": check, "slabs": m}, default=float) + "\n")
            handle.flush()
            print(time.strftime("%H:%M:%S", time.gmtime()), device, item["index"], f"{time.time() - start:.0f} s", flush=True)


def selftest() -> None:
    um = 10.0
    rng = np.random.default_rng(5)
    n = 300
    rr, cc = np.indices((n, n), dtype=float)
    # 1. zone border: a disc has acircularity near 1 and no roughness; a disc with eight bays is rougher
    disc = np.hypot(rr - 150, cc - 150) <= 30
    theta = np.arctan2(rr - 150, cc - 150)
    bays = np.hypot(rr - 150, cc - 150) <= 30 * (1 + 0.25 * np.sign(np.sin(8 * theta)))
    a, b = zone_border(disc, um), zone_border(bays, um)
    assert 0.95 < a["zone_acircularity"] < 1.08 and a["zone_roughness"] < 0.03, a
    assert b["zone_acircularity"] > 1.25 and b["zone_roughness"] > 0.15, b
    # 2. stars: lines that meet at centres on a 60-pixel grid give centres at those places and convergence near 1;
    #    straight parallel lines give no convergence on control points
    star = np.zeros((n, n))
    centres = [(r, c) for r in range(45, n, 70) for c in range(45, n, 70)]
    for r0, c0 in centres:
        for k in range(8):
            ang = np.pi * k / 8 + 0.2
            for t in np.linspace(-22, 22, 200):
                r, c = int(round(r0 + t * np.sin(ang))), int(round(c0 + t * np.cos(ang)))
                if 0 <= r < n and 0 <= c < n:
                    star[r, c] = 200.0
    star = ndi.gaussian_filter(star, 0.8) * 2 + rng.normal(8, 2, (n, n))
    whole = np.ones((n, n), dtype=bool)
    s = deep_centres(star, um, whole, whole)
    assert abs(s["deep_centres"] - len(centres)) <= 2, s
    assert s["deep_convergence_on_centres"] > 0.6, s
    lines = np.zeros((n, n))
    lines[::6] = 200.0
    lines = ndi.gaussian_filter(lines, 0.8) * 2 + rng.normal(8, 2, (n, n))
    p = deep_centres(lines, um, whole, whole)
    assert abs(p["deep_convergence_on_control_points"]) < 0.25, p
    # 3. tiles: an even mask has no variation, a mask that is half empty has a large one
    even = (rr.astype(int) % 5 == 0)
    radius = np.full((n, n), 1000.0)
    assert tile_variation(even, whole, radius, um)["tile_density_cv"] < 0.02
    half = even & (cc < 150)
    assert tile_variation(half, whole, radius, um)["tile_density_cv"] > 0.8
    print("selftest passed:", {"disc": a, "bays": b, "star": {k: round(v, 3) if isinstance(v, float) else v for k, v in s.items()}, "lines_control": round(p["deep_convergence_on_control_points"], 3)})


if __name__ == "__main__":
    if sys.argv[1] == "selftest":
        selftest()
    elif sys.argv[1] == "rendered":
        run_rendered()
    else:
        run_real(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
