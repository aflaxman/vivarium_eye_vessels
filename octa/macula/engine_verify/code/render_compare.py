"""Fundus drawings of the unchanged eye and of the eye of the best variant, pixel by pixel, by distance from
the fovea. My own measure.

    pyv.sh code/render_compare.py           -> work/render_compare.json, sheets/fundus_*.png

The eyes are those of my two reports (work/reports/{base,best}/networks/seedN.parquet); eye number k is drawn
as the report draws it: in frame report.frames_for(8)[k] with labeller seed k, by vnv.observation.render.
A drawing is 584 x 876 working pixels of 20.8 um.

For rings about the fovea and tolerances of 0, 1 and 2 pixels: vessel pixels of the unchanged drawing with no
vessel pixel of the other within the tolerance ("lost"), the reverse ("new"), and (lost + new) over the
vessel pixels of the unchanged drawing (the study's measure, at 2 px). The FLOOR of each measure is taken
two ways: beyond 4 mm (the study's), and by drawing the UNCHANGED eye a second time with another labeller
seed (the same eye in another hand: an upper bound of what a redrawn hand alone does).
"""
from __future__ import annotations

import json

import numpy as np
from scipy import ndimage

from common import HERE, WORK
from vivarium_eye_vessels.retina import network
from vivarium_eye_vessels.vnv import observation, report

RINGS = ((0.0, 1.5), (1.5, 2.4), (2.4, 4.0), (4.0, 1e9))
SEEDS = (101, 102, 103, 104, 105, 106, 107, 108)
LOOK = (101, 102, 103, 104)


def differences(a: np.ndarray, b: np.ndarray, dist: np.ndarray) -> dict:
    da = ndimage.distance_transform_edt(~a)
    db = ndimage.distance_transform_edt(~b)
    out: dict = {}
    for lo, hi in RINGS:
        ring = (dist >= lo) & (dist < hi)
        key = f"{lo:g}_{hi:g}" if hi < 1e8 else f"{lo:g}_up"
        na, nb = int((a & ring).sum()), int((b & ring).sum())
        cell = dict(pixels_unchanged=na, pixels_other=nb, union=int(((a | b) & ring).sum()), differ=int(((a ^ b) & ring).sum()))
        for tol in (0, 1, 2):
            cell[f"lost_{tol}"] = int((a & ring & (db > tol)).sum())
            cell[f"new_{tol}"] = int((b & ring & (da > tol)).sum())
        out[key] = cell
    return out


def colour(artery: np.ndarray, vein: np.ndarray, fov: np.ndarray) -> np.ndarray:
    picture = np.full(artery.shape + (3,), 255, np.uint8)
    picture[~fov] = observation.OUTSIDE_FIELD_GREY
    picture[vein] = observation.VEIN_RGB
    picture[artery] = observation.ARTERY_RGB
    picture[artery & vein] = (90, 20, 110)
    return picture


def main() -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    frames = report.frames_for(len(SEEDS))
    result: dict = {"frames": dict(zip(map(str, SEEDS), frames)), "eyes": {}}
    for k, seed in enumerate(SEEDS):
        frame = frames[k]
        tables = {name: network.load_network(WORK / "reports" / name / "networks" / f"seed{seed}.parquet") for name in ("base", "best")}
        drawn = {name: observation.render(tables[name], frame, seed=k) for name in tables}
        again = observation.render(tables["base"], frame, seed=k + 1000)
        rows, cols = np.indices(drawn["base"]["all"].shape)
        x_mm, y_mm = observation.from_working(cols, rows, frame)
        dist = np.hypot(x_mm, y_mm)
        result["eyes"][str(seed)] = dict(
            frame=frame,
            best_against_unchanged=differences(drawn["base"]["all"], drawn["best"]["all"], dist),
            another_hand_against_unchanged=differences(drawn["base"]["all"], again["all"], dist),
            fovea_in_field=bool(drawn["base"]["fov"][dist.argmin() // dist.shape[1], dist.argmin() % dist.shape[1]]),
        )
        print(seed, frame, {key: (cell["lost_2"] + cell["new_2"]) / max(cell["pixels_unchanged"], 1) for key, cell in result["eyes"][str(seed)]["best_against_unchanged"].items()}, flush=True)
        if seed in LOOK:
            fov = drawn["base"]["fov"]
            # the whole field, as the masks are shown: white vessels on black
            fig, axes = plt.subplots(1, 2, figsize=(15.6, 5.3), dpi=100)
            for ax, name, title in zip(axes, ("base", "best"), ("unchanged", "closing stage")):
                ax.imshow(observation.to_display(drawn[name]["all"], fov), cmap="gray", interpolation="nearest")
                ax.set_title(f"seed {seed} drawn as {frame}: {title}", fontsize=9)
                ax.axis("off")
            fig.subplots_adjust(0.003, 0.003, 0.997, 0.95, 0.01, 0)
            fig.savefig(HERE / "sheets" / f"fundus_{seed}.png", dpi=100)
            plt.close(fig)
            # the macula: 6.2 mm about the fovea, three times enlarged, arteries red and veins blue
            row0, col0 = np.unravel_index(dist.argmin(), dist.shape)
            half = 150
            sl = (slice(max(row0 - half, 0), row0 + half), slice(max(col0 - half, 0), col0 + half))
            fig, axes = plt.subplots(1, 3, figsize=(15.6, 5.4), dpi=100)
            for ax, name, title in zip(axes, ("base", "best"), ("unchanged", "closing stage")):
                ax.imshow(colour(drawn[name]["artery"], drawn[name]["vein"], fov)[sl], interpolation="nearest")
                ax.set_title(f"seed {seed} as {frame}, 6.2 mm at the fovea: {title}", fontsize=9)
                ax.axis("off")
            a, b = drawn["base"]["all"][sl], drawn["best"]["all"][sl]
            diff = np.full(a.shape + (3,), 255, np.uint8)
            diff[a & b] = (170, 170, 170)
            diff[a & ~b] = (220, 30, 160)
            diff[b & ~a] = (20, 150, 60)
            axes[2].imshow(diff, interpolation="nearest")
            axes[2].set_title("grey: both; magenta: only unchanged; green: only closing stage", fontsize=9)
            axes[2].axis("off")
            fig.subplots_adjust(0.003, 0.003, 0.997, 0.95, 0.01, 0)
            fig.savefig(HERE / "sheets" / f"fundus_macula_{seed}.png", dpi=100)
            plt.close(fig)
    # pooled over the eyes
    pooled: dict = {}
    for which in ("best_against_unchanged", "another_hand_against_unchanged"):
        pooled[which] = {}
        for key in result["eyes"][str(SEEDS[0])][which]:
            cells = [result["eyes"][str(seed)][which][key] for seed in SEEDS]
            total = {name: sum(cell[name] for cell in cells) for name in cells[0]}
            row = dict(total)
            for tol in (0, 1, 2):
                row[f"lost_share_{tol}"] = total[f"lost_{tol}"] / max(total["pixels_unchanged"], 1)
                row[f"new_share_{tol}"] = total[f"new_{tol}"] / max(total["pixels_other"], 1)
                row[f"study_measure_{tol}"] = (total[f"lost_{tol}"] + total[f"new_{tol}"]) / max(total["pixels_unchanged"], 1)
            row["differ_over_union"] = total["differ"] / max(total["union"], 1)
            pooled[which][key] = row
    result["pooled"] = pooled
    (WORK / "render_compare.json").write_text(json.dumps(result, indent=1))
    for which, table in pooled.items():
        print(which)
        for key, row in table.items():
            print("  ", key, {name: round(value, 4) for name, value in row.items() if "share" in name or "study" in name or "union" in name})


if __name__ == "__main__":
    main()
