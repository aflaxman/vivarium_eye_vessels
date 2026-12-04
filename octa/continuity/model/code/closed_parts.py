"""Which cells are the closed ones: those that a wide vessel helps to enclose, or those of the capillary bed?

closed_parts(img, um, cut, wide): the colleague's closed share of the ground at the cut (cells of 265 to
66,000 um2 that do not touch the frame, 4-connected), and the same when the wide vessels (the measuring
judge's mask, grown by one pixel) are taken out of the bright phase and out of the ground: a cell that a
wide vessel helped to enclose then opens into the vessel's place and is closed no more, unless capillary
lines alone enclose it. `bed`: closed share of the ground that is not wide vessel, by cells that capillary
lines alone enclose. `with_wide` = all - (the part of `bed` in all the ground).

Test: test_closed_parts.py.     python closed_parts.py real SET [N] | rendered DEVICE VARIANT ... | table
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import orient  # noqa: E402

cm, pc, rd = orient.cm, orient.pc, orient.rd
OUT = orient.OUT


def closed_parts(img: np.ndarray, um: float, cut: float, wide: np.ndarray) -> dict:
    img = np.asarray(img, dtype=float)
    bright = img >= cut
    whole = cm.closed_cells(bright, um)
    grown = ndi.binary_dilation(wide, structure=cm.EIGHT)
    ground = ~(bright & ~grown)  # the wide vessels are ground now
    labels, count = ndi.label(ground, structure=cm.FOUR)
    size = np.bincount(labels.ravel(), minlength=count + 1).astype(float)
    frame = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
    has_wide = np.zeros(count + 1, dtype=bool)
    has_wide[np.unique(labels[grown])] = True
    closed = (size * um * um >= cm.CELL_LEAST_UM2) & (size * um * um <= cm.CELL_MOST_UM2) & ~has_wide
    closed[frame] = False
    closed[0] = False
    dark = ~bright & ~grown
    bed_closed = float(size[closed].sum())
    return {"all": whole["share"], "bed": bed_closed / max(float(dark.sum()), 1.0), "bed_in_all_ground": bed_closed / max(float((~bright).sum()), 1.0),
            "with_wide": whole["share"] - bed_closed / max(float((~bright).sum()), 1.0), "wide_share_of_picture": float(grown.mean()), "bright_share": float(bright.mean())}


def one(pictures: dict, um: float, device: str) -> dict:
    reg = pc.regions(pictures["superficial"], um, device)
    out = {}
    for slab, img in pictures.items():
        m = cm.measure_bed(np.asarray(img, float), um, reg["ring"])
        cut = m["cut_for_15mm"]
        if cut is None or not np.isfinite(cut):
            continue
        parts = closed_parts(img, um, cut * m["W"], reg["wide_mask"])
        fixed = closed_parts(img, um, 0.4 * m["W"], reg["wide_mask"])
        out[slab] = {"cut15": cut, **parts, **{f"{k}@0.4": v for k, v in fixed.items()}}
    return out


def run_real(name: str, limit: int | None) -> None:
    if name == "rose1":
        items = pc.rose1_training()
    elif name == "cardiff":
        items = [{"key": f"{eye}/s{k}", "slabs": {"superficial": p}, "um": rd.UM["triton_3mm_cardiff"], "device": "triton_3mm_cardiff"} for eye, sessions in pc.cardiff_eyes().items() for k, p in enumerate(sessions[:1])]
    elif name == "plex_3mm":
        items = rd.scans("plex_3mm", quality=("Good",))
        for k, item in enumerate(items):
            item["key"] = f"good{k:03d}"
    else:
        items = rd.scans(name)
    items = items[:limit] if limit else items
    path = OUT / f"closed_parts__real__{name}.jsonl"
    with path.open("w") as handle:
        for item in items:
            pictures = {slab: rd.read_grey(p) for slab, p in item["slabs"].items() if slab in ("superficial", "deep")}
            for slab, m in one(pictures, item["um"], item["device"]).items():
                handle.write(json.dumps({"set": name, "variant": "real", "key": item["key"], "slab": slab, **m}, default=float) + "\n")
            handle.flush()
    print(f"{name}: {len(items)} scans -> {path.name}")


def run_rendered(device: str, variants: list[str]) -> None:
    um = rd.UM[device]
    path = OUT / f"closed_parts__rendered__{device}.jsonl"
    done = set()
    if path.exists():
        done = {(r["variant"], r["key"]) for r in map(json.loads, path.read_text().splitlines())}
    with path.open("a") as handle:
        for variant in variants:
            for file in sorted((orient.RENDERS / device / variant).glob("*__s1__superficial.png")):
                net = file.name.split("__")[0]
                if (variant, net) in done:
                    continue
                pictures = {"superficial": rd.read_grey(file)}
                deep = file.with_name(file.name.replace("superficial", "deep"))
                if deep.exists():
                    pictures["deep"] = rd.read_grey(deep)
                for slab, m in one(pictures, um, device).items():
                    handle.write(json.dumps({"set": "rendered", "variant": variant, "key": net, "slab": slab, **m}, default=float) + "\n")
                handle.flush()
    print(f"rendered {device}: {variants} -> {path.name}")


def table() -> None:
    keys = ("cut15", "all", "bed", "with_wide", "wide_share_of_picture", "all@0.4", "bed@0.4", "with_wide@0.4")
    print("set | variant | slab | n | " + " | ".join(keys))
    for path in sorted(OUT.glob("closed_parts__*.jsonl")):
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        groups: dict = {}
        for r in rows:
            groups.setdefault((path.stem.split("__")[-1], r["variant"], r["slab"]), []).append(r)
        for (name, variant, slab), group in sorted(groups.items()):
            print(f"{name} | {variant} | {slab} | {len(group)} | " + " | ".join(f"{np.median([g[k] for g in group]):.3f}" for k in keys))


if __name__ == "__main__":
    if sys.argv[1] == "real":
        run_real(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
    elif sys.argv[1] == "rendered":
        run_rendered(sys.argv[2], sys.argv[3:])
    else:
        table()
