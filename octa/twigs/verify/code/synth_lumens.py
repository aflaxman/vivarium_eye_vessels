"""Verification, part 5: how wide and how bright does the renderer of the judging draw a single straight
lumen of a known size on a capillary bed?

Synthetic networks of my own in the exchange format: a planar Voronoi bed of capillaries (bed 1) round an
avascular zone, and fourteen straight vessels of 12, 15, 18, 20, 25, 30 and 40 um of lumen (each twice: once as an
artery with a capillary-free zone of 25 um beside its wall, once as a vein without), running outwards from
0.42 mm to beyond the field, within 12 degrees of the radius. The layer file is that of a delivered network
(lobules 6001), so the noise zones are those of an eye. Rendered with round2/judging/render/octa_render.py as
it stands (judging mode, form "loss", no motion) and read

  (a) by the colleague's measure (spokes.measure: brightness and apparent width of the crossing found at the
      place of each vessel on each circle, whether it stands out, its straightness), and
  (b) directly at the known place: the mean profile across the known axis over 100 um (top over the plateau
      that spokes.measure found, full width at half height above the 10th percentile within 70 um), and the
      top of the same profile in the renderer's own linear picture (units of V, before the display).

    run.sh verify/code/synth_lumens.py SCENE [SCENE ...] [--devices triton_3mm,angiovue_3mm] [--density 160] [--tag NAME]
    -> verify/work/synth/NAME_scene{n}__DEVICE.png, .json ; verify/work/synth/NAME_nets/ (the networks)
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import Voronoi

HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parent.parent
sys.path.insert(0, str(OCTA / "round2/judging/render"))
sys.path.insert(0, str(HERE.parent / "code"))  # the colleague's spokes.py (his measure is what is asked for)
sys.path.insert(0, str(HERE / "code"))
import octa_render as R  # noqa: E402
import spokes  # noqa: E402
import mycount as M  # noqa: E402

LUMENS = (12.0, 15.0, 18.0, 20.0, 25.0, 30.0, 40.0)
HALF = 1.9  # mm: field of 3 mm and a margin of 0.4 mm
ZONE = 0.29  # mm
LAYERS = OCTA / "round2/lobules/networks/6001_fovea3mm_layers.npz"


def layer_at(layers: dict, name: str, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    gx, gy = layers["x"].astype(float), layers["y"].astype(float)
    u = np.clip((x - gx[0]) / (gx[1] - gx[0]), 0, len(gx) - 1)
    v = np.clip((y - gy[0]) / (gy[1] - gy[0]), 0, len(gy) - 1)
    return ndi.map_coordinates(layers[name].astype(float), [v, u], order=1, mode="nearest")


def network(scene: int, density: float, free_zone_um: float = 25.0, cap_um: float = 6.5, cap_sd: float = 0.12, anchors: bool = False):
    rng = np.random.default_rng(7000 + scene)
    with np.load(LAYERS) as z:
        layers = {k: z[k] for k in z.files}
    # the vessels
    order = rng.permutation(np.repeat(np.arange(len(LUMENS)), 2))
    kinds = np.zeros(14, dtype=int)
    seen: dict = {}
    for j, k in enumerate(order):  # the first of each lumen is an artery, the second a vein
        kinds[j] = 1 if k not in seen else 2
        seen[k] = True
    vessels = []
    for j in range(14):
        angle = 2 * np.pi * (j + rng.uniform(-0.15, 0.15)) / 14 + scene * 0.21
        heading = angle + np.deg2rad(rng.uniform(-12.0, 12.0))
        start = 0.42 * np.array([np.cos(angle), np.sin(angle)])
        vessels.append({"lumen_um": float(LUMENS[order[j]]), "kind": int(kinds[j]), "start": start, "dir": np.array([np.cos(heading), np.sin(heading)]), "length": 2.4})
    # the bed
    pitch = float(np.sqrt(2.0 / (np.sqrt(3.0) * density)))  # hexagonal pitch (mm) for `density` cells per mm2
    xs, ys = np.meshgrid(np.arange(-HALF - 2 * pitch, HALF + 2 * pitch, pitch), np.arange(-HALF - 2 * pitch, HALF + 2 * pitch, pitch * 0.866))
    xs = xs + (np.arange(xs.shape[0]) % 2)[:, None] * pitch / 2
    pts = np.c_[xs.ravel(), ys.ravel()] + rng.normal(0, 0.28 * pitch, (xs.size, 2))
    pts = pts[np.hypot(pts[:, 0], pts[:, 1]) > ZONE * 0.55]
    vor = Voronoi(pts)
    node_xy: list = []
    node_of: dict = {}
    seg_a, seg_b, seg_r, seg_kind = [], [], [], []

    def node(key, xy) -> int:
        if key not in node_of:
            node_of[key] = len(node_xy)
            node_xy.append((float(xy[0]), float(xy[1])))
        return node_of[key]

    def clear_of_arteries(p: np.ndarray) -> bool:
        for v in vessels:
            if v["kind"] != 1 or v["lumen_um"] < 15.0:
                continue
            t = float(np.clip((p - v["start"]) @ v["dir"], 0.0, v["length"]))
            if np.hypot(*(p - v["start"] - t * v["dir"])) < (v["lumen_um"] / 2 + free_zone_um) / 1000.0:
                return False
        return True

    for ia, ib in vor.ridge_vertices:
        if ia < 0 or ib < 0:
            continue
        p, q = vor.vertices[ia], vor.vertices[ib]
        if max(np.abs(p).max(), np.abs(q).max()) > HALF or min(np.hypot(*p), np.hypot(*q)) < ZONE:
            continue
        mid = 0.5 * (p + q) + rng.normal(0, 0.004, 2)
        if not (clear_of_arteries(p) and clear_of_arteries(q) and clear_of_arteries(mid)):
            continue
        radius = cap_um * np.exp(rng.normal(0, cap_sd)) / 2000.0
        na, nm, nb = node(("v", ia), p), node(("m", ia, ib), mid), node(("v", ib), q)
        for a, b in ((na, nm), (nm, nb)):
            seg_a.append(a), seg_b.append(b), seg_r.append(radius), seg_kind.append(3)
    for j, v in enumerate(vessels):
        n_pieces = 200
        last = None
        for i in range(n_pieces + 1):
            xy = v["start"] + v["dir"] * v["length"] * i / n_pieces
            here = node(("t", j, i), xy)
            if last is not None:
                seg_a.append(last), seg_b.append(here), seg_r.append(v["lumen_um"] / 2000.0), seg_kind.append(v["kind"])
            last = here
    if anchors:
        # four wide vessels (70 um) across the corners of the field, beyond every circle that is read: a real
        # 3 mm picture holds trunks, and the display of the Triton preset puts its white where the 99th
        # percentile of the picture lies; without them that percentile falls on thin vessels
        for j, angle in enumerate(np.deg2rad([45.0, 135.0, 225.0, 315.0]) + scene * 0.21):
            mid = 1.78 * np.array([np.cos(angle), np.sin(angle)])
            along = np.array([-np.sin(angle), np.cos(angle)])
            last = None
            for i in range(101):
                here = node(("anchor", j, i), mid + along * (i / 100.0 - 0.5) * 1.6)
                if last is not None:
                    seg_a.append(last), seg_b.append(here), seg_r.append(0.035), seg_kind.append(2)
                last = here
    xy = np.array(node_xy)
    depth = 0.5 * (layer_at(layers, "z_nfl_gcl", xy[:, 0], xy[:, 1]) + layer_at(layers, "z_gcl_ipl", xy[:, 0], xy[:, 1]))
    depth = np.maximum(depth, 0.025)
    nodes = pd.DataFrame({"x": xy[:, 0], "y": xy[:, 1], "depth": depth})
    segments = pd.DataFrame({"a": np.array(seg_a, dtype=np.int64), "b": np.array(seg_b, dtype=np.int64), "radius": np.array(seg_r), "kind": np.array(seg_kind, dtype=np.int8), "bed": np.ones(len(seg_a), dtype=np.int8)})
    theta = np.linspace(0, 2 * np.pi, 73)[:-1]
    meta = {"what": "synthetic bed with single straight lumens (verification of the twig experiment)", "seed": 7000 + scene, "field": {"centre": [0.0, 0.0], "side": 3.0, "margin": 0.4}, "anat": {"fovea": [0.0, 0.0]}, "avascular_zone_outline_mm": [[float(ZONE * np.cos(t)), float(ZONE * np.sin(t))] for t in theta], "bed_cells_per_mm2": density}
    cap = segments["kind"].to_numpy() == 3
    length = np.hypot(xy[segments["a"], 0] - xy[segments["b"], 0], xy[segments["a"], 1] - xy[segments["b"], 1])
    mx, my = 0.5 * (xy[segments["a"], 0] + xy[segments["b"], 0]), 0.5 * (xy[segments["a"], 1] + xy[segments["b"], 1])
    inside = cap & (np.abs(mx) < 1.5) & (np.abs(my) < 1.5)
    meta["capillary_length_mm_per_mm2_in_field"] = float(length[inside].sum() / (9.0 - np.pi * ZONE**2))
    return nodes, segments, meta, layers, vessels


def crossing_point(v: dict, centre_mm: np.ndarray, radius: float):
    """Where the axis of a vessel cuts the circle of `radius` about `centre_mm` (mm), or None."""
    p = v["start"] - centre_mm
    b = 2.0 * float(p @ v["dir"])
    c = float(p @ p) - radius * radius
    disc = b * b - 4.0 * c
    if disc <= 0:
        return None
    for s in sorted(((-b - np.sqrt(disc)) / 2.0, (-b + np.sqrt(disc)) / 2.0)):
        if 0.06 <= s <= v["length"] - 0.06:
            return v["start"] + s * v["dir"]
    return None


def direct_profile(img: np.ndarray, pitch_mm: float, point: np.ndarray, direction: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Mean profile across the known axis over 100 um about `point` (mm); offsets in um."""
    along = np.arange(-0.05, 0.0501, pitch_mm / 2)
    offs = np.arange(-0.09, 0.0901, pitch_mm / 4)
    normal = np.array([-direction[1], direction[0]])
    x = point[0] + along[:, None] * direction[0] + offs[None, :] * normal[0]
    y = point[1] + along[:, None] * direction[1] + offs[None, :] * normal[1]
    cols, rows = (x + 1.5) / pitch_mm - 0.5, (1.5 - y) / pitch_mm - 0.5
    return 1000.0 * offs, ndi.map_coordinates(img.astype(float), [rows, cols], order=1, mode="nearest").mean(axis=0)


def fwhm(offs: np.ndarray, prof: np.ndarray) -> tuple[float, float, float]:
    """(top, base, full width at half height between top and base) of a profile centred near 0."""
    near = np.abs(offs) <= 10.0
    top = int(np.nonzero(near)[0][np.argmax(prof[near])])
    base = float(np.percentile(prof[np.abs(offs) <= 70.0], 10.0))
    level = 0.5 * (prof[top] + base)
    left, right = top, top
    while left > 0 and prof[left] > level:
        left -= 1
    while right < len(prof) - 1 and prof[right] > level:
        right += 1
    if prof[left] > level or prof[right] > level:
        return float(prof[top]), base, float("nan")
    xl = offs[left] + (level - prof[left]) / max(prof[left + 1] - prof[left], 1e-9) * (offs[left + 1] - offs[left])
    xr = offs[right] - (level - prof[right]) / max(prof[right - 1] - prof[right], 1e-9) * (offs[right] - offs[right - 1])
    return float(prof[top]), base, float(xr - xl)


def edge_width(offs: np.ndarray, prof: np.ndarray) -> float:
    """Width as Mo et al. 2016 measured it: the distance between the two extrema of the derivative of the
    mean profile (steepest rise on one side of the top, steepest fall on the other), within 45 um of the top."""
    smooth = ndi.gaussian_filter1d(prof, 2.0)  # samples are a quarter of a pixel apart
    d = np.gradient(smooth, offs)
    near = np.abs(offs) <= 10.0
    top = int(np.nonzero(near)[0][np.argmax(smooth[near])])
    left = np.nonzero((offs < offs[top]) & (offs >= offs[top] - 45.0))[0]
    right = np.nonzero((offs > offs[top]) & (offs <= offs[top] + 45.0))[0]
    if len(left) < 3 or len(right) < 3:
        return float("nan")
    return float(offs[right[np.argmin(d[right])]] - offs[left[np.argmax(d[left])]])


def run(scene_id: int, device: str, density: float, tag: str, out: Path, loss: bool = True, cap_sd: float = 0.12, anchors: bool = False) -> None:
    stem = f"{tag}_scene{scene_id}__{device}"
    if (out / f"{stem}.json").exists():
        return
    start = time.time()
    nodes, segments, meta, layers, vessels = network(scene_id, density, cap_sd=cap_sd, anchors=anchors)
    rnet = R.Network(nodes, segments, meta, layers, stem, coded=False)
    R.check_network(rnet)
    dev = R.device(device)
    sc = R.build_scene(rnet, dev, label_layers=False)
    shot = R.render(sc, seed=7000 + scene_id, form="loss" if loss else "all")
    img = np.asarray(shot.images["superficial"])
    linear = np.asarray(shot.linear["superficial"], dtype=float)
    Image.fromarray(img).save(out / f"{stem}.png")
    um = dev.pitch_um
    pitch_mm = um / 1000.0
    res = spokes.measure(img.astype(float), um)
    mine = M.measure(img.astype(float), um)
    v_plateau = res["picture"]["V"]
    centre_mm = np.array([(res["picture"]["centre_used_col"] + 0.5) * pitch_mm - 1.5, 1.5 - (res["picture"]["centre_used_row"] + 0.5) * pitch_mm])
    centre_mine = np.array([(mine["picture"]["centre_col"] + 0.5) * pitch_mm - 1.5, 1.5 - (mine["picture"]["centre_row"] + 0.5) * pitch_mm])
    rows = []
    for j, v in enumerate(vessels):
        for radius in (0.60, 0.80, 1.00, 1.20):
            point = crossing_point(v, centre_mm, radius)
            if point is None:
                continue
            entry = {"vessel": j, "lumen_um": v["lumen_um"], "kind": v["kind"], "radius_mm": radius}
            col, row = (point[0] + 1.5) / pitch_mm - 0.5, (1.5 - point[1]) / pitch_mm - 0.5
            best, hit = 25.0, None
            for c in res["crossings"]:
                if c["radius_mm"] == radius:
                    d = float(np.hypot(c["row"] - row, c["col"] - col)) * um
                    if d < best:
                        best, hit = d, c
            entry["found"] = hit is not None
            if hit is not None:
                for key in ("brightness", "width_um", "stands_out", "z_brightness", "z_width", "excess", "bed_brightness", "bed_brightness_sd", "bed_width_um", "bed_width_sd_um", "length_over_chord", "rms_um", "angle_deg"):
                    entry[key] = hit[key]
                entry["spoke"] = bool(spokes.is_spoke(hit))
            offs, prof = direct_profile(img, pitch_mm, point, v["dir"])
            top, base, width = fwhm(offs, prof)
            entry.update({"direct_top_over_V": top / v_plateau, "direct_base_over_V": base / v_plateau, "direct_fwhm_um": width, "direct_edge_width_um": edge_width(offs, prof)})
            offs, prof = direct_profile(linear, pitch_mm, point, v["dir"])
            top, base, width = fwhm(offs, prof)
            entry.update({"linear_top_V": top, "linear_base_V": base, "linear_fwhm_um": width, "linear_edge_width_um": edge_width(offs, prof)})
            pm = crossing_point(v, centre_mine, radius)
            if pm is not None:
                colm, rowm = (pm[0] + 1.5) / pitch_mm - 0.5, (1.5 - pm[1]) / pitch_mm - 0.5
                bestm, hitm = 25.0, None
                for c in mine["crossings"]:
                    if c["radius_mm"] == radius:
                        d = float(np.hypot(c["row"] - rowm, c["col"] - colm)) * um
                        if d < bestm:
                            bestm, hitm = d, c
                if hitm is not None:
                    entry.update({"mine_persistence": hitm["persistence"], "mine_width_um": hitm["width_um"], "mine_rms_um": hitm["rms_um"], "mine_length_over_chord": hitm["length_over_chord"]})
            rows.append(entry)
    bed = [c for c in res["crossings"] if not c.get("stands_out")]
    record = {
        "scene": scene_id, "device": device, "density": density, "form": "loss" if loss else "all", "seconds": round(time.time() - start, 1),
        "capillary_length_mm_per_mm2": meta["capillary_length_mm_per_mm2_in_field"],
        "V": v_plateau, "V_from_wide_vessels": res["picture"]["V_from_wide_vessels"], "centre_error_um": float(np.hypot(*centre_mm) * 1000.0), "centre_error_mine_um": float(np.hypot(*centre_mine) * 1000.0),
        "white_v": float(shot.record.get("white_v", float("nan"))),
        "bed_brightness_median": float(np.median([c["brightness"] for c in bed])), "bed_brightness_robust_sd": float(1.4826 * np.median(np.abs(np.array([c["brightness"] for c in bed]) - np.median([c["brightness"] for c in bed])))),
        "bed_width_median_um": float(np.median([c["width_um"] for c in bed])), "crossings_per_circle": {f"{r:.2f}": res["circles"][r]["crossings"] for r in (0.6, 0.8, 1.0, 1.2)},
        "stand_out_per_circle": {f"{r:.2f}": res["circles"][r]["stand_out"] for r in (0.6, 0.8, 1.0, 1.2)},
        "mine_bed_persistence": mine["picture"]["bed_persistence"], "mine_V": mine["picture"]["V"],
        "grey_median": float(np.median(img)), "grey_p99": float(np.percentile(img, 99)),
        "vessels": rows,
    }
    (out / f"{stem}.json").write_text(json.dumps(record, default=float) + "\n")
    print(f"{stem}: {record['seconds']} s; bed {record['bed_brightness_median']:.3f} +- {record['bed_brightness_robust_sd']:.3f} V, width {record['bed_width_median_um']:.1f} um, capillary length {record['capillary_length_mm_per_mm2']:.1f} mm/mm2, crossings per circle {record['crossings_per_circle']}, V {v_plateau:.0f} (wide: {record['V_from_wide_vessels']}), centre off {record['centre_error_um']:.0f} um; found {np.mean([r['found'] for r in rows]):.2f}", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("scenes", nargs="+", type=int)
    ap.add_argument("--devices", default="triton_3mm,angiovue_3mm")
    ap.add_argument("--density", type=float, default=160.0)
    ap.add_argument("--tag", default="d160")
    ap.add_argument("--no-loss", action="store_true")
    ap.add_argument("--cap-sd", type=float, default=0.12, help="spread of the capillary lumen between strands, in the logarithm")
    ap.add_argument("--anchors", action="store_true", help="four wide vessels across the corners of the field")
    args = ap.parse_args()
    folder = HERE / "work" / "synth"
    folder.mkdir(parents=True, exist_ok=True)
    for s in args.scenes:
        for d in args.devices.split(","):
            run(s, d, args.density, args.tag, folder, loss=not args.no_loss, cap_sd=args.cap_sd, anchors=args.anchors)
