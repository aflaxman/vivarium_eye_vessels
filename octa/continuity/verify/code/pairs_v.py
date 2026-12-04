"""Two acquisitions of one eye, by the verifier's own code: is the registration good enough to say that a
capillary is missing rather than moved?

    python pairs_v.py  -> out/pairs_v.json, sheets/pairs_<eye>.png (Cardiff pictures; in no test, not restricted)

Pairs: three eyes of the Cardiff set (Topcon Triton, 3 mm, the same sampling, sessions weeks apart), and as
controls the model part's two acquisitions of one network (seeds 1 and 2; nothing displaced), as they are and
with a planted smooth warp of RMS 1 px.

For each pair: A is the reference, B is registered to it (reg.py: shift, affine, quadratic field; tested on
planted displacements in test_reg.py). Then
  residual        shifts of blocks of 48 px that are left (all structure; the bed without wide vessels)
  lines           my centre lines (vm.py); S_A at 0.4 W of A's white, S_B at 0.25 W of B's white
  unmatched       share of the pixels of S_A in the ring with no pixel of S_B within 15 um
  stretches       pieces of S_A between forks, 60 um and longer; a stretch is "missing as a whole" if less than
                  0.34 of its pixels are matched. Counted (by length) with B as registered, with B after a local
                  refinement of the field, and with each stretch moved to the best of 25 places within 2 px
                  (19 um); the same against another tissue (B moved by 150 um)
  brightness      of B along the stretches that are missing as B lies: at the floor of B, between floor and
                  0.25 W (a dim line), or at 0.25 W and more (a line whose crest lies elsewhere)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code"))
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
import reg  # noqa: E402
import vm  # noqa: E402

import pictures as pc  # noqa: E402  (only its list of the sessions of each Cardiff eye)

UM = 3000.0 / 320
REACH_PX = 15.0 / UM
MOVES = [(dy, dx) for dy in range(-2, 3) for dx in range(-2, 3)]


def read(path: Path) -> np.ndarray:
    im = Image.open(path)
    if im.mode != "L":
        im = im.convert("RGB").convert("L")
    return np.asarray(im).astype(np.float32)


def stretches(s: np.ndarray, least_px: int = 7) -> list[np.ndarray]:
    cn = vm.crossing_number(s)
    plain = s & (cn <= 2)
    lab, n = ndi.label(plain, structure=vm.EIGHT)
    out = []
    for k, sl in enumerate(ndi.find_objects(lab), start=1):
        pts = np.argwhere(lab[sl] == k)
        if len(pts) >= least_px:  # 7 pixels: 60 um and more along the line
            out.append(pts + np.array([sl[0].start, sl[1].start]))
    return out


def matched_share(pts: np.ndarray, dist_b: np.ndarray, move=(0, 0)) -> float:
    r = np.clip(pts[:, 0] + move[0], 0, dist_b.shape[0] - 1)
    c = np.clip(pts[:, 1] + move[1], 0, dist_b.shape[1] - 1)
    return float(np.mean(dist_b[r, c] <= REACH_PX))


def wide_mask(img: np.ndarray, w: float) -> np.ndarray:
    r = int(round(20.0 / UM))
    yy, xx = np.ogrid[-r : r + 1, -r : r + 1]
    return ndi.grey_opening(ndi.gaussian_filter(img, 0.7), footprint=(yy * yy + xx * xx) <= r * r) >= 0.5 * w


def floor_of(img: np.ndarray, w: float) -> tuple[np.ndarray, float]:
    s = ndi.gaussian_filter(img, 0.5)
    valley = ndi.percentile_filter(s, 20, size=5, mode="nearest")
    rest = img - ndi.median_filter(img, size=3, mode="nearest")
    dark = s <= np.median(s)
    grain = 1.4826 * np.median(np.abs(rest[dark] - np.median(rest[dark])))
    return valley, float(grain)


def analyse(a: np.ndarray, b: np.ndarray, name: str, sheet: Path | None = None) -> dict:
    out: dict = {"pair": name}
    got = reg.register(a, b)
    b_reg = got["b"]
    valid_b = np.isfinite(b_reg)
    b_fill = np.nan_to_num(b_reg, nan=float(np.nanmedian(b_reg)))
    out["registration_steps"] = got["steps"]
    ra = vm.my_region(a, UM)
    ring = ra["ring"] & ndi.binary_erosion(valid_b, iterations=6)
    near_wide = ~ra["ring"] & (np.hypot(*(np.indices(a.shape) - np.array([ra["row"], ra["col"]])[:, None, None])) * UM >= 500.0)
    res_all = reg.residual(a, b_reg)
    res_bed = reg.residual(a, b_reg, mask=ring)
    out["residual_all_structure"] = {k: v for k, v in res_all.items() if not k.startswith("_")}
    out["residual_bed_without_wide_vessels"] = {k: v for k, v in res_bed.items() if not k.startswith("_")}
    lr, lc = reg.local_refine(a, b, got["dr"], got["dc"])
    b_loc = reg.warp(b, lr, lc)
    b_loc_fill = np.nan_to_num(b_loc, nan=float(np.nanmedian(b_loc)))
    out["residual_after_local_refinement"] = {k: v for k, v in reg.residual(a, b_loc).items() if not k.startswith("_")}
    out["correlation_smoothed_20um"] = float(np.corrcoef(ndi.gaussian_filter(a, 20.0 / UM)[ring], ndi.gaussian_filter(b_fill, 20.0 / UM)[ring])[0, 1])
    wa, wb = vm.white(a), vm.white(b_fill[valid_b])
    ridge_a, bright_a = vm.ridges(a, UM, w=wa)
    s_a = vm.line_set(ridge_a, bright_a, 0.4 * wa, ring)
    inner = vm.erode(ring)
    lines = {}
    for label, img in (("as registered", b_fill), ("after local refinement", b_loc_fill), ("another tissue", np.roll(b_fill, int(round(150.0 / UM)), axis=1))):
        ridge_b, bright_b = vm.ridges(img, UM, w=wb)
        s_b = vm.line_set(ridge_b, bright_b, 0.25 * wb, None)
        lines[label] = (s_b, bright_b, ndi.distance_transform_edt(~s_b))
    sa_in = s_a & inner
    out["length_A_0.4_mm_per_mm2"] = vm.ends_and_length(s_a, UM, inner)["length_mm_per_mm2"]
    for label, (s_b, _, dist) in lines.items():
        out[f"unmatched_share, B {label}"] = float(np.mean(dist[sa_in] > REACH_PX))
        out[f"unmatched_share within 1 px, B {label}"] = float(np.mean(dist[sa_in] > 1.0))
    # how far the centre lines of the wide vessels of A are from those of B: ridge pixels of A that lie on what a grey
    # opening calls wide (vm.my_region) and are at least 0.6 W bright, to the nearest ridge pixel of B of at least 0.5 W
    wide_a = ridge_a & (bright_a >= 0.6 * wa) & ~ra["ring"] & ndi.binary_erosion(valid_b, iterations=6) & wide_mask(a, wa)
    for label in ("as registered", "after local refinement"):
        ridge_b, bright_b = vm.ridges(b_fill if label == "as registered" else b_loc_fill, UM, w=wb)
        d = ndi.distance_transform_edt(~(ridge_b & (bright_b >= 0.5 * wb)))
        if wide_a.sum() > 30:
            out[f"wide_vessel_centre_lines_apart_um, B {label}"] = float(np.mean(np.minimum(d[wide_a], 4.0)) * UM)
            out["wide_centre_line_pixels"] = int(wide_a.sum())
    st = [p for p in stretches(s_a) if inner[p[:, 0], p[:, 1]].all()]
    lengths = np.array([len(p) for p in st], float)
    out["stretches"] = int(len(st))
    out["share_of_line_in_stretches"] = float(lengths.sum() / max(sa_in.sum(), 1))
    rows = {}
    for label, (s_b, bright_b, dist) in lines.items():
        as_lies = np.array([matched_share(p, dist) for p in st])
        best = np.array([max(matched_share(p, dist, m) for m in MOVES) for p in st])
        rows[label] = (as_lies, best)
        out[f"missing_as_wholes, B {label}, as it lies"] = float(lengths[as_lies < 0.34].sum() / lengths.sum())
        out[f"missing_as_wholes, B {label}, best of 25 places"] = float(lengths[best < 0.34].sum() / lengths.sum())
        out[f"present_as_wholes, B {label}, as it lies"] = float(lengths[as_lies > 0.8].sum() / lengths.sum())
    chance = out["missing_as_wholes, B another tissue, best of 25 places"]
    out["absent = missing after the best move over the same for another tissue"] = float(out["missing_as_wholes, B as registered, best of 25 places"] / chance) if chance > 0 else None
    # the brightness of B along the stretches that are missing as B lies
    s_b, bright_b, dist = lines["as registered"]
    valley, grain = floor_of(b_fill, wb)
    as_lies, best = rows["as registered"]
    kinds = {"at_floor": 0.0, "dim_line": 0.0, "line_at_0.25_W_or_more": 0.0}
    kinds_best = dict(kinds)
    detail = []
    for p, share, share_best in zip(st, as_lies, best):
        if share >= 0.34:
            continue
        level = float(np.mean(bright_b[p[:, 0], p[:, 1]]) / wb)
        level_best = max(float(np.mean(bright_b[np.clip(p[:, 0] + m[0], 0, a.shape[0] - 1), np.clip(p[:, 1] + m[1], 0, a.shape[1] - 1)]) / wb) for m in MOVES)
        fl = float(np.mean(valley[p[:, 0], p[:, 1]]) / wb)
        limit = fl + 1.5 * grain / wb
        for store, lv in ((kinds, level), (kinds_best, level_best)):
            key = "line_at_0.25_W_or_more" if lv >= 0.25 else ("at_floor" if lv < limit else "dim_line")
            store[key] += len(p)
        detail.append({"pixels": len(p), "level_A": float(np.mean(bright_a[p[:, 0], p[:, 1]]) / wa), "level_B": level, "level_B_best_move": level_best, "floor_B": fl, "matched_best": float(share_best), "at": [int(p[:, 0].mean()), int(p[:, 1].mean())]})
    total = sum(kinds.values())
    out["missing_as_B_lies: brightness of B along them (share of their length)"] = {k: v / total for k, v in kinds.items()} if total else None
    out["the same at the best of 25 places"] = {k: v / total for k, v in kinds_best.items()} if total else None
    out["floor_B_W"], out["grain_B_W"] = float(np.median(valley[ring]) / wb), float(grain / wb)
    out["median_level_A_of_missing"] = float(np.median([d["level_A"] for d in detail])) if detail else None
    out["median_level_A_of_all_stretches"] = float(np.median([np.mean(bright_a[p[:, 0], p[:, 1]]) / wa for p in st]))
    if sheet is not None and detail:
        still = sorted([d for d in detail if d["matched_best"] < 0.34], key=lambda d: -d["pixels"])[:4] or sorted(detail, key=lambda d: -d["pixels"])[:4]
        tiles = []
        for d in still:
            r0, c0 = max(d["at"][0] - 20, 0), max(d["at"][1] - 20, 0)
            r0, c0 = min(r0, a.shape[0] - 40), min(c0, a.shape[1] - 40)
            crops = [np.clip(x[r0 : r0 + 40, c0 : c0 + 40] * 255.0 / max(wx, 1.0), 0, 255) for x, wx in ((a, wa), (b_fill, wb), (b_loc_fill, wb))]
            mark = np.zeros((40, 40), bool)
            for p in st:
                if abs(int(p[:, 0].mean()) - d["at"][0]) < 1 and abs(int(p[:, 1].mean()) - d["at"][1]) < 1:
                    q = p - np.array([r0, c0])
                    ok = (q[:, 0] >= 0) & (q[:, 0] < 40) & (q[:, 1] >= 0) & (q[:, 1] < 40)
                    mark[q[ok, 0], q[ok, 1]] = True
            row = []
            for crop in crops:
                rgb = np.stack([crop] * 3, axis=-1)
                big = np.repeat(np.repeat(rgb, 8, axis=0), 8, axis=1)
                edge = np.repeat(np.repeat(mark, 8, axis=0), 8, axis=1)
                outline = edge & ~ndi.binary_erosion(edge, iterations=1)
                big[outline] = [255, 60, 60]
                row.append(big)
                row.append(np.full((320, 6, 3), 255.0))
            tiles.append(np.concatenate(row, axis=1))
            tiles.append(np.full((6, tiles[-1].shape[1], 3), 255.0))
        Image.fromarray(np.concatenate(tiles, axis=0).astype(np.uint8)).save(sheet)
    out["_detail"] = detail
    return out


def main() -> None:
    (HERE.parent / "sheets").mkdir(exist_ok=True)
    results = []
    eyes = pc.cardiff_eyes()
    names = sorted(eyes)
    for n, eye in enumerate((names[0], names[len(names) // 3], names[2 * len(names) // 3])):
        a, b = read(eyes[eye][0]), read(eyes[eye][1])
        r = analyse(a, b, f"Cardiff pair {n + 1} (two sessions of one eye)", HERE.parent / "sheets" / f"pairs_cardiff_{n + 1}.png")
        results.append(r)
        print(json.dumps({k: v for k, v in r.items() if not k.startswith("_") and k != "registration_steps"}, default=float, indent=0)[:3000], flush=True)
    R = OCTA / "continuity" / "model" / "work" / "renders" / "triton_3mm"
    rr, cc = np.indices((320, 320), dtype=float)
    for variant in ("A0", "VLB"):
        a = np.asarray(Image.open(R / variant / "lobules_6001_3__s1__superficial.png"), float)
        b = np.asarray(Image.open(R / variant / "lobules_6001_3__s2__superficial.png"), float)
        for kind, warp_rms in (("none", 0.0), ("mine", 1.0), ("theirs", 1.0), ("theirs", 1.5)):
            if kind == "mine":  # white noise smoothed with 25 px, RMS of the vector 1 px, cubic, and a shift
                rng = np.random.default_rng(9)
                fr, fc = ndi.gaussian_filter(rng.standard_normal(a.shape), 25.0), ndi.gaussian_filter(rng.standard_normal(a.shape), 25.0)
                k = warp_rms / np.sqrt(np.mean(fr**2 + fc**2))
                bb = ndi.map_coordinates(b, [rr + k * fr + 3.2, cc + k * fc - 2.4], order=3, mode="reflect")
                label = f", second warped by a field smoothed with 25 px, RMS {warp_rms:g} px in all"
            elif kind == "theirs":  # the model part's pairs_warp.py: white noise smoothed with 12 px, RMS per axis, bilinear, seed 77
                rng = np.random.default_rng(77)
                fields = []
                for _ in range(2):
                    f = ndi.gaussian_filter(rng.standard_normal(a.shape), 12.0, mode="wrap")
                    fields.append(f / f.std() * warp_rms)
                bb = np.clip(np.rint(ndi.map_coordinates(b, [rr + fields[0], cc + fields[1]], order=1, mode="nearest")), 0, 255)
                label = f", second warped as the model part warped it (12 px, RMS {warp_rms:g} px per axis)"
            else:
                bb, label = b, ", nothing displaced"
            r = analyse(a, bb, f"rendered {variant}, lobules 6001, seeds 1 and 2" + label)
            results.append(r)
            print(json.dumps({k: v for k, v in r.items() if not k.startswith("_") and k != "registration_steps"}, default=float, indent=0)[:3000], flush=True)
    (HERE.parent / "out" / "pairs_v.json").write_text(json.dumps([{k: v for k, v in r.items() if k != "_detail"} for r in results], indent=1, default=float))


if __name__ == "__main__":
    main()
