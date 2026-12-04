"""Fundus scale, by drawing: the eyes of my two reports (U and B*) as the labeller's masks, pixel by pixel.

    py.sh code/fundus.py            -> work/fundus.json, sheets/fundus_SEED.png, sheets/fundus_macula_SEED.png

Eye number k of the report (seeds 101 to 108) is drawn as the report draws it: in frame report.frames_for(8)[k]
with labeller seed k, by vnv.observation.render (584 x 876 working pixels of 20.8 um). Three drawings per eye:
U, B*, and U once more with labeller seed k + 1000 (the same vessels in another hand: the floor of every
measure). Per ring about the fovea (within 1.5, 1.5 to 2.4, 2.4 to 4, beyond 4 mm, and beyond 2.4 mm as one):
    study  = (vessel pixels of U with none of the other within 2 px + the reverse) / vessel pixels of U
             (the measure of the study and of its check, so that their numbers can stand beside mine)
    lost   = share of the vessel pixels of U with none of the other within 2 px;  new = the reverse share
    exact  = pixels that differ / pixels of either
Also the 31 image statistics of each of the three drawings (structure.image_statistics), so that the shift
from U to B* of a statistic can be held against what another hand alone does to it.
"""
from __future__ import annotations

import json

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

from common import HERE, WORK
from vivarium_eye_vessels.retina import network
from vivarium_eye_vessels.vnv import observation, report, structure

RINGS = {"within 1.5 mm": (0.0, 1.5), "1.5 to 2.4 mm": (1.5, 2.4), "2.4 to 4 mm": (2.4, 4.0), "beyond 4 mm": (4.0, 1e9), "beyond 2.4 mm": (2.4, 1e9)}
SEEDS = (101, 102, 103, 104, 105, 106, 107, 108)
LOOK = (101, 102, 103, 104)


def differences(a: np.ndarray, b: np.ndarray, dist: np.ndarray) -> dict:
    da = ndimage.distance_transform_edt(~a)
    db = ndimage.distance_transform_edt(~b)
    out = {}
    for key, (lo, hi) in RINGS.items():
        ring = (dist >= lo) & (dist < hi)
        cell = dict(pixels_a=int((a & ring).sum()), pixels_b=int((b & ring).sum()), union=int(((a | b) & ring).sum()), differ=int(((a ^ b) & ring).sum()))
        for tol in (0, 2):
            cell[f"lost_{tol}"] = int((a & ring & (db > tol)).sum())
            cell[f"new_{tol}"] = int((b & ring & (da > tol)).sum())
        out[key] = cell
    return out


def font(size: int):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default()


def labelled(image: Image.Image, text: str) -> Image.Image:
    out = Image.new("RGB", (image.size[0], image.size[1] + 26), "white")
    ImageDraw.Draw(out).text((6, 3), text, fill="black", font=font(16))
    out.paste(image, (0, 26))
    return out


def side_by_side(images: list[Image.Image]) -> Image.Image:
    width = sum(i.size[0] for i in images) + 6 * (len(images) - 1)
    out = Image.new("RGB", (width, max(i.size[1] for i in images)), "white")
    x = 0
    for image in images:
        out.paste(image, (x, 0))
        x += image.size[0] + 6
    return out


def colour(artery: np.ndarray, vein: np.ndarray) -> np.ndarray:
    picture = np.full(artery.shape + (3,), 255, np.uint8)
    picture[vein] = (26, 71, 191)
    picture[artery] = (200, 18, 38)
    picture[artery & vein] = (90, 20, 110)
    return picture


def main() -> None:
    frames = report.frames_for(len(SEEDS))
    result: dict = {"frames": dict(zip(map(str, SEEDS), frames)), "eyes": {}, "statistics": {}}
    (HERE / "sheets").mkdir(exist_ok=True)
    for k, seed in enumerate(SEEDS):
        frame = frames[k]
        tables = {name: network.load_network(WORK / "reports" / name / "networks" / f"seed{seed}.parquet") for name in ("U", "Bs")}
        drawn = {name: observation.render(tables[name], frame, seed=k) for name in tables}
        again = observation.render(tables["U"], frame, seed=k + 1000)
        rows, cols = np.indices(drawn["U"]["all"].shape)
        x_mm, y_mm = observation.from_working(cols, rows, frame)
        dist = np.hypot(x_mm, y_mm)
        fov = drawn["U"]["fov"]
        row0, col0 = np.unravel_index(dist.argmin(), dist.shape)
        area = {key: int((fov & (dist >= lo) & (dist < hi)).sum()) for key, (lo, hi) in RINGS.items()}
        result["eyes"][str(seed)] = dict(
            frame=frame,
            field_pixels=area,
            fovea_in_field=bool(fov[row0, col0]),
            bounded_against_unchanged=differences(drawn["U"]["all"], drawn["Bs"]["all"], dist),
            another_hand_against_unchanged=differences(drawn["U"]["all"], again["all"], dist),
        )
        stats = {}
        for label, nodes, hand in (("U", tables["U"], k), ("Bs", tables["Bs"], k), ("U_other_hand", tables["U"], k + 1000), ("Bs_other_hand", tables["Bs"], k + 1000)):
            stats[label] = {name: float(value) for name, value in structure.image_statistics(structure.rendered_image(nodes, frame=frame, seed=hand)).items()}
        result["statistics"][str(seed)] = stats
        cell = result["eyes"][str(seed)]
        print(seed, frame, {key: round((c["lost_2"] + c["new_2"]) / max(c["pixels_a"], 1), 3) for key, c in cell["bounded_against_unchanged"].items()}, "floor", {key: round((c["lost_2"] + c["new_2"]) / max(c["pixels_a"], 1), 3) for key, c in cell["another_hand_against_unchanged"].items()}, flush=True)
        if seed in LOOK:
            whole = [labelled(Image.fromarray(observation.to_display(drawn[name]["all"], fov)).convert("RGB"), f"seed {seed} drawn in the frame {frame}: {title}") for name, title in (("U", "U unchanged"), ("Bs", "B* bound with a slack of 0.3"))]
            side_by_side(whole).save(HERE / "sheets" / f"fundus_{seed}.png", optimize=True)
            half = 149
            sl = (slice(max(row0 - half, 0), row0 + half + 1), slice(max(col0 - half, 0), col0 + half + 1))
            tiles = []
            for name, title in (("U", "U unchanged"), ("Bs", "B*")):
                picture = colour(drawn[name]["artery"], drawn[name]["vein"])
                picture[~fov] = (128, 128, 128)
                tiles.append((picture[sl], f"seed {seed}, 6.2 mm about the fovea: {title}"))
            a, b = drawn["U"]["all"][sl], drawn["Bs"]["all"][sl]
            diff = np.full(a.shape + (3,), 255, np.uint8)
            diff[a & b] = (170, 170, 170)
            diff[a & ~b] = (220, 30, 160)
            diff[b & ~a] = (20, 150, 60)
            tiles.append((diff, "grey both, magenta only U, green only B*"))
            a2 = again["all"][sl]
            floor = np.full(a.shape + (3,), 255, np.uint8)
            floor[a & a2] = (170, 170, 170)
            floor[a & ~a2] = (220, 30, 160)
            floor[a2 & ~a] = (20, 150, 60)
            tiles.append((floor, "the same for U drawn by another hand"))
            big = [labelled(Image.fromarray(t).resize((t.shape[1] * 3, t.shape[0] * 3), Image.NEAREST), title) for t, title in tiles]
            sheet = Image.new("RGB", (2 * big[0].size[0] + 6, 2 * big[0].size[1] + 6), "white")
            for i, tile in enumerate(big):
                sheet.paste(tile, ((i % 2) * (tile.size[0] + 6), (i // 2) * (tile.size[1] + 6)))
            sheet.save(HERE / "sheets" / f"fundus_macula_{seed}.png", optimize=True)
    pooled: dict = {}
    for which in ("bounded_against_unchanged", "another_hand_against_unchanged"):
        pooled[which] = {}
        for key in RINGS:
            cells = [result["eyes"][str(seed)][which][key] for seed in SEEDS]
            total = {name: sum(c[name] for c in cells) for name in cells[0]}
            per_eye = [(c["lost_2"] + c["new_2"]) / max(c["pixels_a"], 1) for c in cells]
            pooled[which][key] = dict(
                total,
                study=(total["lost_2"] + total["new_2"]) / max(total["pixels_a"], 1),
                study_per_eye=per_eye,
                lost=total["lost_2"] / max(total["pixels_a"], 1),
                new=total["new_2"] / max(total["pixels_b"], 1),
                exact=total["differ"] / max(total["union"], 1),
                pixels_b_over_a=total["pixels_b"] / max(total["pixels_a"], 1),
                pixels_b_over_a_per_eye=[c["pixels_b"] / max(c["pixels_a"], 1) for c in cells],
            )
    result["pooled"] = pooled
    (WORK / "fundus.json").write_text(json.dumps(result, indent=1))
    for which, table in pooled.items():
        print(which)
        for key, row in table.items():
            print("  ", key, {name: round(row[name], 4) for name in ("study", "lost", "new", "exact", "pixels_b_over_a")}, "per eye", [round(v, 3) for v in row["study_per_eye"]])


if __name__ == "__main__":
    main()
