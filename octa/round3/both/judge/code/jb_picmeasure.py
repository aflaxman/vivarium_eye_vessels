"""Deficits on a RENDERED PICTURE taken through the steps of Jeremic and others 2025 as the coordinator's note of 12:34 gives them
(PLEX Elite 6 x 6 mm, superficial slab, one acquisition, Phansalkar threshold, skeleton; a deficit is a connected region farther
than 30 um from the nearest skeleton pixel; large vessels left out of the area; the avascular zone is in).

    python jb_picmeasure.py EYE NETWORK_PREFIX OUT.json [--crops PNG X,Y;X,Y] NAME=PICTURES.npz [NAME=...]

The pictures are those of jb_render.py (the instrument code of the worktree wt/octa_6: unfinished, its presets start values; a
picture from it is a look and not a measurement of a device). 500 x 500 pixels of 12 um. My steps: the picture 'superficial' to
0..1; Phansalkar's local threshold (k 0.25, r 0.5, p 2, q 10, a square window of 31 pixels); skeletonize (skimage); the distance
of every pixel to the skeleton; deficits = connected regions beyond 30 um; the lumens of drawn vessels of 25 um and more (from
the network, on the same grid) left out of the area. The orientation of the picture against the network is found by trying the
eight flips and turns against the drawn lumens. I read none of the papers; the rule is the coordinator's account of it."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
from skimage.morphology import skeletonize

import jd_gaps as G

PX = 0.012


def phansalkar(img: np.ndarray, size: int = 31, k: float = 0.25, r: float = 0.5, p: float = 2.0, q: float = 10.0) -> np.ndarray:
    mean = ndimage.uniform_filter(img, size, mode="reflect")
    sq = ndimage.uniform_filter(img * img, size, mode="reflect")
    std = np.sqrt(np.maximum(sq - mean * mean, 0.0))
    return img > mean * (1.0 + p * np.exp(-q * mean) + k * (std / r - 1.0))


def where(x: float, y: float) -> str:
    r = float(np.hypot(x, y))
    ang = np.arctan2(y, x)
    quad = "nasal" if abs(ang) <= np.pi / 4 else "temporal" if abs(ang) >= 3 * np.pi / 4 else "superior" if ang > 0 else "inferior"
    ring = "centre" if r < 0.5 else "inner ring" if r < 1.5 else "outer ring" if r < 3.0 else "corner"
    return f"{ring} {quad}"


def main() -> None:
    args = sys.argv[1:]
    crops = None
    if "--crops" in args:
        k = args.index("--crops")
        crops = (args[k + 1], [tuple(float(v) for v in c.split(",")) for c in args[k + 2].split(";")])
        del args[k : k + 3]
    eye, prefix, out = args[0], args[1], args[2]
    pictures = dict(a.split("=", 1) for a in args[3:])
    net = G.load(prefix)
    grid = G.Grid(net["meta"])
    drawn = net["role"] == 0
    fine_all = grid.lumens(net, drawn)
    fine_large = grid.lumens(net, drawn & (2000 * net["radius"] >= G.LARGE_UM))
    # the 6 x 6 mm square on the 4 um grid -> 500 x 500 pixels of 12 um (row 0 = least y, column 0 = least x)
    lo = int(round((0.4) / G.H))
    n4 = int(round(6.0 / G.H))

    def coarse(mask: np.ndarray) -> np.ndarray:
        m = mask[lo : lo + n4, lo : lo + n4]
        return m.reshape(500, 3, 500, 3).any(axis=(1, 3))

    drawn_c, large_c = coarse(fine_all), coarse(fine_large)
    centres = (np.arange(500) + 0.5) * PX - 3.0
    px, py = np.meshgrid(centres, centres)
    r = np.hypot(px, py)
    ang = np.arctan2(py, px)
    quadrant = {"nasal": np.abs(ang) <= np.pi / 4, "temporal": np.abs(ang) >= 3 * np.pi / 4, "superior": (ang > np.pi / 4) & (ang < 3 * np.pi / 4), "inferior": (ang < -np.pi / 4) & (ang > -3 * np.pi / 4)}
    regions = {"whole image (6 x 6 mm)": np.ones_like(r, bool), "centre (1 mm circle)": r < 0.5}
    for name, a0, a1 in (("inner ring", 0.5, 1.5), ("outer ring", 1.5, 3.0)):
        for qn, mask in quadrant.items():
            regions[f"{name} {qn}"] = (r >= a0) & (r < a1) & mask
    regions["ring 0.5 to 1.5 mm"] = (r >= 0.5) & (r < 1.5)
    result: dict = {"eye": int(eye), "pixel_um": 1000 * PX, "states": {}}
    shown = {}
    turn = None
    for name, path in pictures.items():
        data = np.load(path)
        img = np.asarray(data["superficial"], float)
        img = img / 255.0 if img.max() > 1.5 else img
        if turn is None:  # which flip and turn of the picture lies on the network
            best = None
            for k in range(4):
                for flip in (False, True):
                    cand = np.rot90(img, k)
                    cand = cand[:, ::-1] if flip else cand
                    score = float(cand[drawn_c].mean() - cand[~drawn_c].mean())
                    if best is None or score > best[0]:
                        best = (score, k, flip)
            turn = best[1:]
            result["orientation"] = dict(quarter_turns=int(turn[0]), mirrored=bool(turn[1]), contrast_on_the_drawn_lumens=round(best[0], 4))
        img = np.rot90(img, turn[0])
        img = img[:, ::-1] if turn[1] else img
        binary = phansalkar(img)
        skeleton = skeletonize(binary)
        dist = ndimage.distance_transform_edt(~skeleton) * PX
        deficit = (dist > 0.030) & ~large_c
        label, count = ndimage.label(deficit)
        table = {}
        for rname, region in regions.items():
            area = float((region & ~large_c).sum() * PX * PX)
            sizes = np.bincount(label[region & deficit], minlength=count + 1)[1:] * PX * PX
            sizes = np.sort(sizes[sizes > 0])[::-1]
            table[rname] = {"share_beyond_30um_%": round(100 * float(sizes.sum() / area), 3), "deficits_per_mm2": round(float(len(sizes) / area), 2),
                            "mean_of_the_ten_largest_um2": round(1e6 * float(sizes[:10].mean())) if len(sizes) else 0, "largest_um2": round(1e6 * float(sizes[0])) if len(sizes) else 0,
                            "deficits_above_28000um2": int((sizes > 0.028).sum())}
        sizes_all = np.bincount(label.ravel(), minlength=count + 1)[1:] * PX * PX
        idx = np.arange(1, count + 1)
        cx = ndimage.mean(px, label, idx) if count else np.zeros(0)
        cy = ndimage.mean(py, label, idx) if count else np.zeros(0)
        big = np.flatnonzero((np.hypot(cx, cy) >= 0.5) & (sizes_all > 0.028))
        big = big[np.argsort(-sizes_all[big])]
        result["states"][name] = dict(share_of_the_picture_that_is_vessel=round(float(binary.mean()), 4), skeleton_mm_per_mm2=round(float(skeleton.sum() * PX / 36.0), 2), deficits=table,
                                      above_28000um2_outside_the_centre=[[round(1e6 * float(sizes_all[i])), round(float(cx[i]), 2), round(float(cy[i]), 2), where(cx[i], cy[i])] for i in big[:30]])
        shown[name] = (img, binary, skeleton, dist)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(result, indent=1) + "\n")
    if crops is not None:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        png, places = crops
        names = list(shown)
        half = 42  # pixels: a crop of 1 mm
        fig, axes = plt.subplots(len(places), 2 * len(names), figsize=(2.9 * 2 * len(names), 3.1 * len(places)), dpi=110, squeeze=False)
        for i, (x, y) in enumerate(places):
            cj, ci = int((x + 3.0) / PX), int((y + 3.0) / PX)
            sl = (slice(max(ci - half, 0), min(ci + half, 500)), slice(max(cj - half, 0), min(cj + half, 500)))
            for j, name in enumerate(names):
                img, binary, skeleton, dist = shown[name]
                ax = axes[i, 2 * j]
                ax.imshow(img[sl], cmap="gray", vmin=0, vmax=1, origin="lower", interpolation="nearest")
                ax.set_title(f"{name}: picture at ({x}, {y}) mm", fontsize=8)
                ax = axes[i, 2 * j + 1]
                show = np.zeros(img[sl].shape + (3,))
                show[..., 0] = show[..., 1] = show[..., 2] = 0.25 * binary[sl]
                show[skeleton[sl]] = (1, 1, 1)
                show[(dist[sl] > 0.030) & ~large_c[sl]] = (0.9, 0.2, 0.2)
                ax.imshow(show, origin="lower", interpolation="nearest")
                ax.set_title(f"{name}: skeleton; red = beyond 30 um", fontsize=8)
            for ax in axes[i]:
                ax.set_xticks([]); ax.set_yticks([])
        fig.suptitle(f"Simulated eye {eye}: crops of 1 mm of one rendered scan (instrument code of the side branch, plex_6mm, superficial picture; +y is up)", fontsize=9)
        fig.tight_layout()
        fig.savefig(png)
    for name, row in result["states"].items():
        d = row["deficits"]
        print("picture eye", eye, name, "| vessel share", row["share_of_the_picture_that_is_vessel"], "skeleton mm/mm2", row["skeleton_mm_per_mm2"], "| beyond 30 um: whole", d["whole image (6 x 6 mm)"]["share_beyond_30um_%"],
              "ring", d["ring 0.5 to 1.5 mm"]["share_beyond_30um_%"], "outer nasal", d["outer ring nasal"]["share_beyond_30um_%"], "outer temporal", d["outer ring temporal"]["share_beyond_30um_%"],
              "| ten largest whole", d["whole image (6 x 6 mm)"]["mean_of_the_ten_largest_um2"], "| >28000 outside centre", len(row["above_28000um2_outside_the_centre"]), row["above_28000um2_outside_the_centre"][:6])


if __name__ == "__main__":
    main()
