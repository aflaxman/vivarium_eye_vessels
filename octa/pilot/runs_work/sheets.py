"""Sheets: what the networks mark, beside the label, on real development images and on simulated pictures.

    python -I sheets.py real TEST TAG[,TAG...] [--seed 0] [--pick low,mid,high | --ids a,b,c] [--crop y0,x0,side] [--name NAME]
    python -I sheets.py reverse giarratano|octa500_3m [--ids e6001_a1,...] [--name NAME]

real     networks trained on simulated pictures alone (eval/weights/), applied to images of the real
         VALIDATION part of TEST (the clean part of the development images; no test image).
         One row per image, columns: the image, the label on it, and per TAG the marks:
           green  marked and labelled        red   marked, not labelled      blue  labelled, missed
         --pick chooses the images at the lowest, middle and highest primary score of the first TAG.
reverse  the network trained on real labels (reverse_test.py) on simulated pictures of the six sets.

Where a sheet goes: a sheet that shows ROSE images (tests rose1_svc, rose1_dvc) is written under
restricted/_sheets/pilot/ and nowhere else; every other sheet under pilot/runs_sheets/.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
CODE = OCTA / "eval" / "code"
WORK = OCTA / "pilot" / "runs_work"
OPEN_SHEETS = OCTA / "pilot" / "runs_sheets"
RESTRICTED_SHEETS = OCTA / "restricted" / "_sheets" / "pilot"

sys.path.insert(0, str(CODE))
sys.path.insert(0, str(WORK))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import datasets  # noqa: E402
import experiments as ex  # noqa: E402
import models  # noqa: E402
import paths  # noqa: E402
import train  # noqa: E402

GREEN, RED, BLUE = (60, 220, 60), (255, 60, 60), (70, 130, 255)


def folder_for(test: str) -> Path:
    return RESTRICTED_SHEETS if datasets.INFO[test].restricted else OPEN_SHEETS


def grey_rgb(image: np.ndarray, dim: float = 1.0) -> np.ndarray:
    lo, hi = np.percentile(image, 1), np.percentile(image, 99.5)
    g = np.clip((image - lo) / max(hi - lo, 1e-6), 0, 1) * 255 * dim
    return np.repeat(g[..., None], 3, axis=2).astype(np.uint8)


def marks_rgb(image: np.ndarray, pred: np.ndarray, label: np.ndarray) -> np.ndarray:
    out = grey_rgb(image, 0.45)
    out[pred & label] = GREEN
    out[pred & ~label] = RED
    out[~pred & label] = BLUE
    return out


def label_rgb(image: np.ndarray, label: np.ndarray) -> np.ndarray:
    out = grey_rgb(image, 0.6)
    out[label] = (255, 220, 60)
    return out


def compose(rows: list[list[tuple[str, np.ndarray]]], scale: int, path: Path, title: str) -> None:
    pad, head = 6, 30
    h, w = rows[0][0][1].shape[:2]
    cols = max(len(r) for r in rows)
    sheet = Image.new("RGB", (pad + cols * (w * scale + pad), 26 + len(rows) * (h * scale + head + pad)), (18, 18, 18))
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 6), title, fill=(255, 255, 255))
    for i, row in enumerate(rows):
        for j, (caption, rgb) in enumerate(row):
            x, y = pad + j * (w * scale + pad), 26 + i * (h * scale + head + pad)
            draw.text((x, y + 2), caption[: max(10, (w * scale) // 6)], fill=(230, 230, 230))
            tile = Image.fromarray(rgb).resize((rgb.shape[1] * scale, rgb.shape[0] * scale), Image.NEAREST)
            sheet.paste(tile, (x, y + head))
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path)
    print("wrote", path, sheet.size)


def network(tag: str, test: str, seed: int):
    import torch

    rec = json.loads((paths.RUNS_DEV / f"dev__sim__{tag}__{test}__unet__s{seed}.json").read_text())
    model = models.build("unet")
    model.load_state_dict(torch.load(ex.weights_path(tag, test, "unet", seed), map_location="cpu", weights_only=True))
    return model, rec


def do_real(args) -> int:
    test, tags = args.test, args.tags.split(",")
    info = datasets.INFO[test]
    primary = train.primary_key(info)
    nets = [network(t, test, args.seed) for t in tags]
    val = datasets.load(test, "val")
    first = {r["sid"]: r[primary] for r in nets[0][1]["per_image"]}
    if args.ids:
        chosen = [s for i in args.ids.split(",") for s in val if s.sid.split("_")[-1] == i or s.sid == i]
    else:
        order = sorted(val, key=lambda s: first[s.sid])
        chosen = [order[0], order[len(order) // 2], order[-1]]
    crop = None
    if args.crop:
        y0, x0, side = (int(v) for v in args.crop.split(","))
        crop = (slice(y0, y0 + side), slice(x0, x0 + side))
    rows = []
    for s in chosen:
        valid = np.ones(s.image.shape, bool) if s.valid is None else s.valid
        label = s.target & valid
        cut = crop or (slice(None), slice(None))
        row = [(f"{test} {s.sid}", grey_rgb(s.image)[cut]), ("label (yellow)", label_rgb(s.image, label)[cut])]
        for tag, (model, rec) in zip(tags, nets):
            pred = (train.predict(model, [s])[0] >= rec["threshold"]) & valid
            score = {r["sid"]: r for r in rec["per_image"]}[s.sid]
            row.append((f"{tag.replace('pilot_', '')}: {primary} {score[primary]:.3f}, marks {score['pred_fraction']:.3f} / label {score['label_fraction']:.3f}",
                        marks_rgb(s.image, pred, label)[cut]))
        rows.append(row)
    side = rows[0][0][1].shape[0]
    scale = args.scale or (4 if side <= 120 else 2)
    name = args.name or f"real_{test}__{'__'.join(t.replace('pilot_', '') for t in tags)}" + ("_crop" if crop else "")
    compose(rows, scale, folder_for(test) / f"{name}.png",
            f"{test}, real validation images; networks trained on simulated pictures only (seed {args.seed}). green: marked and labelled, red: marked, not labelled, blue: labelled, missed")
    return 0


def do_reverse(args) -> int:
    import reverse_test as rt

    real = args.test
    model, thr = rt.load_net(real, rt.REVERSE)
    info = datasets.INFO[real]
    ids = args.ids.split(",") if args.ids else ["e6001_a1", "e6030_a2"]
    for sid in ids:
        rows = []
        for name in rt.SVC6:
            folder = rt.SETS / name
            samples = {s.sid: s for s in rt.sim_all(folder, info)}
            s = samples[sid]
            if real == "giarratano":  # nine tiles of 91 px, as the network was trained; put together again
                side = 3 * rt.TILE
                y0 = (s.image.shape[0] - side) // 2
                pred = np.zeros((side, side), bool)
                for _, t, sl in rt.tiles_of(s):
                    p = train.predict(model, [t])[0] >= thr
                    pred[sl[0].start - y0: sl[0].stop - y0, sl[1].start - y0: sl[1].stop - y0] = p
                cut = (slice(y0, y0 + side), slice(y0, y0 + side))
                image, label = s.image[cut], s.target[cut]
            else:
                pred = train.predict(model, [s])[0] >= thr
                image, label = s.image, s.target
            d = 2.0 * np.count_nonzero(pred & label) / max(1, np.count_nonzero(pred) + np.count_nonzero(label))
            rows.append([(f"{name} {sid}", grey_rgb(image)), (f"its own label, policy {rt.REAL[real]} (yellow)", label_rgb(image, label)),
                         (f"network of real {real}: Dice {d:.3f}, marks {pred.mean():.3f} / label {label.mean():.3f}", marks_rgb(image, pred, label))])
        compose(rows, 2, OPEN_SHEETS / f"{args.name or 'reverse_' + real}__{sid}.png",
                f"reverse test: U-Net trained on the real {real} training labels, applied to simulated pictures. green: marked and labelled, red: marked, not labelled, blue: labelled, missed")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["real", "reverse"])
    ap.add_argument("test")
    ap.add_argument("tags", nargs="?", default="")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--ids", default="")
    ap.add_argument("--crop", default="")
    ap.add_argument("--scale", type=int, default=0)
    ap.add_argument("--name", default="")
    args = ap.parse_args()
    return do_real(args) if args.what == "real" else do_reverse(args)


if __name__ == "__main__":
    sys.exit(main())
