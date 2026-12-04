"""The noise of a line against its level: is the fluctuation along a capillary line a share of its
brightness (speckle that multiplies the flow signal) or an amount of its own (a noise that is added)?

On the colleague's crests and strands, cut into pieces of 21 px (orient.py). For every piece: its mean level
on the picture as it is (in W, the 99th percentile), and the SD of the picture along the piece less its
running mean over 9 px. Pieces are pooled in bins of the level; per bin the root mean square of the SD (in W),
the same over the level (a CV), and the share of the pieces' pixels in the bin.
Beside it the grain off the lines by the same kind of residual: for the pixels of the region that are local
minima of the picture smoothed with 10 um along the direction across the nearest line (valley pixels), the
picture less the mean of its 4 neighbours, robust SD x sqrt(4/5) (white noise of SD s gives s).

Test: test_nlf.py (lines of several levels with a noise that multiplies, with one that is added, and both).

    python nlf.py real SET [N] | rendered DEVICE VARIANT ... | table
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
BINS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.65, 0.8, 1.2)


def measure(img: np.ndarray, um: float, region: np.ndarray | None = None, w: float | None = None) -> dict:
    img = np.asarray(img, dtype=float)
    region = np.ones(img.shape, dtype=bool) if region is None else region
    w = cm.white(img) if w is None else w
    c = cm.crests(img, um, region, w)
    pieces = orient.cut_pieces(cm.strands(c["crest"], c["brightness"]))
    level, var, n = [], [], []
    for path in pieces:
        series = img[path[:, 0], path[:, 1]]
        rest, _ = orient._residual(series)
        level.append(series.mean() / w)
        var.append(float((rest**2).mean()) * 9.0 / 8.0 / w**2)  # the running mean of 9 holds a ninth of the pixel itself
        n.append(len(rest))
    level, var, n = np.asarray(level), np.asarray(var), np.asarray(n, float)
    out: dict = {"W": float(w), "pieces": int(len(pieces))}
    total = n.sum()
    for lo, hi in zip(BINS[:-1], BINS[1:]):
        pick = (level >= lo) & (level < hi)
        tag = f"{lo:g}"
        if pick.sum() >= 5:
            sd = float(np.sqrt((var[pick] * n[pick]).sum() / n[pick].sum()))
            mean_level = float((level[pick] * n[pick]).sum() / n[pick].sum())
            out[f"sd@{tag}"], out[f"level@{tag}"], out[f"cv@{tag}"], out[f"share@{tag}"] = sd, mean_level, sd / mean_level, float(n[pick].sum() / total)
    # off the lines: pixels that are no crest and lie at least 2 px from one, where the smoothed picture is a local minimum in its 3 x 3 window
    smooth = ndi.gaussian_filter(img, 10.0 / um)
    valley = (smooth <= ndi.minimum_filter(smooth, size=3)) & region & (ndi.distance_transform_edt(~c["crest"]) >= 2.0)
    if valley.sum() >= 30:
        four = (np.roll(img, 1, 0) + np.roll(img, -1, 0) + np.roll(img, 1, 1) + np.roll(img, -1, 1)) / 4.0
        rest = (img - four)[valley]
        out["valley_sd"] = float(1.4826 * np.median(np.abs(rest - np.median(rest))) * np.sqrt(4.0 / 5.0) / w)
        out["valley_level"] = float(np.median(img[valley]) / w)
        out["valley_pixels"] = int(valley.sum())
    return out


def run_real(name: str, limit: int | None) -> None:
    if name == "giarratano":
        items = pc.giarratano()
    elif name == "rose1":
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
    path = OUT / f"nlf__real__{name}.jsonl"
    with path.open("w") as handle:
        for item in items:
            um = item["um"]
            pictures = {slab: rd.read_grey(p) for slab, p in item["slabs"].items() if slab in ("superficial", "deep")}
            if name == "giarratano":
                handle.write(json.dumps({"set": name, "key": item["key"], "slab": "superficial", **measure(pictures["superficial"], um)}, default=float) + "\n")
                continue
            reg = pc.regions(pictures["superficial"], um, item["device"])
            for slab, img in pictures.items():
                handle.write(json.dumps({"set": name, "key": item["key"], "slab": slab, **measure(img, um, reg["ring"])}, default=float) + "\n")
    print(f"{name}: {len(items)} scans -> {path.name}")


def run_rendered(device: str, variants: list[str]) -> None:
    um = rd.UM[device]
    path = OUT / f"nlf__rendered__{device}.jsonl"
    done = set()
    if path.exists():
        done = {(r["variant"], r["key"]) for r in map(json.loads, path.read_text().splitlines())}
    with path.open("a") as handle:
        for variant in variants:
            for file in sorted((orient.RENDERS / device / variant).glob("*__s1__superficial.png")):
                net = file.name.split("__")[0]
                if (variant, net) in done:
                    continue
                sup = rd.read_grey(file)
                reg = pc.regions(sup, um, device)
                for slab in ("superficial", "deep"):
                    other = file.with_name(file.name.replace("superficial", slab))
                    if other.exists():
                        handle.write(json.dumps({"set": net.split("_")[0], "variant": variant, "key": net, "slab": slab, **measure(rd.read_grey(other), um, reg["ring"])}, default=float) + "\n")
    print(f"rendered {device}: {variants} -> {path.name}")


def table(paths: list[Path], slabs: tuple = ("superficial", "deep")) -> None:
    for path in paths:
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        groups: dict = {}
        for r in rows:
            groups.setdefault((r["set"] if "variant" not in r else "all designs", r.get("variant", "real"), r["slab"]), []).append(r)
        for (name, variant, slab), group in sorted(groups.items()):
            if slab not in slabs:
                continue
            med = lambda k: float(np.nanmedian([g.get(k, np.nan) for g in group]))  # noqa: E731
            print(f"\n{path.stem}: {name} {variant} {slab} (n = {len(group)}); off the lines: level {med('valley_level'):.3f} W, grain {med('valley_sd'):.3f} W")
            print("  level of the line (W) " + " ".join(f"{med(f'level@{lo:g}'):7.3f}" for lo in BINS[:-1]))
            print("  SD along it (W)       " + " ".join(f"{med(f'sd@{lo:g}'):7.3f}" for lo in BINS[:-1]))
            print("  SD over level         " + " ".join(f"{med(f'cv@{lo:g}'):7.3f}" for lo in BINS[:-1]))
            print("  share of the pixels   " + " ".join(f"{med(f'share@{lo:g}'):7.3f}" for lo in BINS[:-1]))


if __name__ == "__main__":
    if sys.argv[1] == "real":
        run_real(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
    elif sys.argv[1] == "rendered":
        run_rendered(sys.argv[2], sys.argv[3:])
    else:
        table(sorted(OUT.glob("nlf__*.jsonl")), tuple(sys.argv[2:]) or ("superficial", "deep"))
