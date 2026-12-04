"""Does the breaking of a capillary line depend on its direction in the scan, and does a dip of the
line reach across its whole width?

Why: speckle that is drawn per A-scan and smoothed alike in both directions (the chain) gives lines whose
beading is the same along rows and along columns, and whose two pixels across the line fluctuate nearly
independently. Anything that belongs to the moment of a B-scan (the red cells that are in a capillary when
the B-scan passes, a row gain) gives, on a device with one volume whose B-scans are the rows, lines along
the columns (one B-scan per pixel of the line: the cross-section is taken at one moment) that differ from
lines along the rows (the line is taken at one moment, its two rows at two).

Measures (on the colleague's crests and strands, `continuity/real/code/cont_measures.py`, unchanged):

  pieces          strands cut into pieces of 21 pixels; a piece is "row" if its chord lies within 30 degrees
                  of a row, "col" if within 30 degrees of a column, and is used if it is nearly straight
                  (chord at least 0.85 of its path).
  bead_cv, r1..   the colleague's `beading` per class (running mean of 9 px removed).
  across          the picture (not smoothed) at the crest pixel (centre) and one pixel to either side across
                  the line (bilinear); each series less its running mean over 9 px along the line;
                  across_r = correlation of the centre residual with the mean of the two side residuals;
                  side_over_centre = SD of the side residual over SD of the centre residual.
  dips            share of the crest pixels below 0.6 of the running mean of their line (dip_share), and the
                  share of those dips at which the mean of the two side pixels is below 0.6 of its running
                  mean too (dip_across: the dip reaches across the line).
  hp_r_row1, hp_r_col1   correlation of the picture less its Gaussian smoothing (2 px) between neighbours
                  along a row and along a column, over the region.

Tests with known answers: test_orient.py.

    python orient.py real SET [N]          SET: triton_3mm (OCTAGON), cardiff, plex_3mm (graded Good), rose1 (numbers), giarratano
    python orient.py rendered DEVICE VARIANT [VARIANT ...]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parents[1]
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code"))
import cont_measures as cm  # noqa: E402
import pictures as pc  # noqa: E402

rd = pc.rd
OUT = HERE / "out"
RENDERS = HERE / "work" / "renders"
PIECE_PX, LEAST_PX, WINDOW = 21, 15, 9
DIP = 0.6


def cut_pieces(strand_list: list[np.ndarray], piece_px: int = PIECE_PX, least_px: int = LEAST_PX) -> list[np.ndarray]:
    out = []
    for path in strand_list:
        n = len(path)
        for start in range(0, n, piece_px):
            piece = path[start : start + piece_px]
            if len(piece) >= least_px:
                out.append(piece)
    return out


def piece_class(path: np.ndarray, limit_deg: float = 30.0, straight: float = 0.85) -> str | None:
    chord = (path[-1] - path[0]).astype(float)
    length = float(np.hypot(*np.diff(path, axis=0).T).sum())
    if length <= 0 or np.hypot(*chord) < straight * length:
        return None
    angle = np.degrees(np.arctan2(abs(chord[0]), abs(chord[1])))  # 0: along a row
    if angle <= limit_deg:
        return "row"
    if angle >= 90.0 - limit_deg:
        return "col"
    return "diag"


def _residual(series: np.ndarray, window: int = WINDOW) -> tuple[np.ndarray, np.ndarray]:
    kernel = np.ones(window) / window
    half = window // 2
    mean = np.convolve(series, kernel, mode="same")
    return (series - mean)[half:-half], mean[half:-half]


def across_measures(paths: list[np.ndarray], img: np.ndarray, across_r: np.ndarray, across_c: np.ndarray, w: float, least_mean: float = 0.3) -> dict:
    cc, ss, sc, n = 0.0, 0.0, 0.0, 0
    dips, dips_across, pixels, used = 0, 0, 0, 0
    for path in paths:
        r, c = path[:, 0].astype(float), path[:, 1].astype(float)
        ar, ac = across_r[path[:, 0], path[:, 1]], across_c[path[:, 0], path[:, 1]]
        centre = img[path[:, 0], path[:, 1]].astype(float)
        if centre.mean() < least_mean * w or len(path) < WINDOW + 4:
            continue
        side = 0.5 * (ndi.map_coordinates(img, [r + ar, c + ac], order=1, mode="nearest") + ndi.map_coordinates(img, [r - ar, c - ac], order=1, mode="nearest"))
        rc, mc = _residual(centre)
        rs, msd = _residual(side)
        cc += float((rc * rc).sum())
        ss += float((rs * rs).sum())
        sc += float((rc * rs).sum())
        n += len(rc)
        dip = centre[WINDOW // 2 : -(WINDOW // 2)] < DIP * mc
        dips += int(dip.sum())
        dips_across += int((dip & (side[WINDOW // 2 : -(WINDOW // 2)] < DIP * msd)).sum())
        pixels += len(rc)
        used += 1
    out = {"pieces": used, "pixels": pixels}
    if n and cc > 0 and ss > 0:
        out.update({"across_r": sc / np.sqrt(cc * ss), "side_over_centre": float(np.sqrt(ss / cc)), "dip_share": dips / pixels, "dip_across": (dips_across / dips) if dips else float("nan")})
    return out


def highpass_neighbours(img: np.ndarray, region: np.ndarray) -> dict:
    rest = img - ndi.gaussian_filter(img, 2.0)
    both = region[:, :-1] & region[:, 1:]
    a, b = rest[:, :-1][both], rest[:, 1:][both]
    row = float(np.corrcoef(a, b)[0, 1])
    both = region[:-1] & region[1:]
    a, b = rest[:-1][both], rest[1:][both]
    return {"hp_r_row1": row, "hp_r_col1": float(np.corrcoef(a, b)[0, 1])}


def measure(img: np.ndarray, um: float, region: np.ndarray | None = None, w: float | None = None) -> dict:
    """The measures of one picture, per class of direction ("row", "col", "diag") and for all pieces."""
    img = np.asarray(img, dtype=float)
    region = np.ones(img.shape, dtype=bool) if region is None else region
    w = cm.white(img) if w is None else w
    c = cm.crests(img, um, region, w)
    strand_list = cm.strands(c["crest"], c["brightness"])
    pieces = cut_pieces(strand_list)
    classes = {"row": [], "col": [], "diag": []}
    for piece in pieces:
        k = piece_class(piece)
        if k:
            classes[k].append(piece)
    classes["all"] = pieces
    out: dict = {"W": float(w)}
    for name, paths in classes.items():
        bead = cm.beading(paths, c["brightness"], w)
        for key in ("bead_cv", "bead_r1", "bead_r2", "bead_r3", "bead_r4", "bead_strands"):
            if key in bead:
                out[f"{name}_{key}"] = bead[key]
        raw = cm.beading(paths, img, w)  # the same on the picture as it is (the colleague's brightness is smoothed with 0.5 px)
        for key in ("bead_cv", "bead_r1", "bead_r2", "bead_r3"):
            if key in raw:
                out[f"{name}_raw_{key}"] = raw[key]
        for key, value in across_measures(paths, img, c["across_r"], c["across_c"], w).items():
            out[f"{name}_{key}"] = value
    out.update(highpass_neighbours(img, region))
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
        for n, item in enumerate(items):
            item["key"] = f"good{n:03d}"
    else:
        items = rd.scans(name)
    items = items[:limit] if limit else items
    path = OUT / f"orient__real__{name}.jsonl"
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
            handle.flush()
    print(f"{name}: {len(items)} scans -> {path.name}")


def run_rendered(device: str, variants: list[str]) -> None:
    um = rd.UM[device]
    path = OUT / f"orient__rendered__{device}.jsonl"
    done = set()
    if path.exists():
        done = {(r["variant"], r["key"]) for r in map(json.loads, path.read_text().splitlines())}
    with path.open("a") as handle:
        for variant in variants:
            for file in sorted((RENDERS / device / variant).glob("*__s1__superficial.png")):
                net = file.name.split("__")[0]
                if (variant, net) in done:
                    continue
                sup = rd.read_grey(file)
                reg = pc.regions(sup, um, device)
                for slab in ("superficial", "deep"):
                    other = file.with_name(file.name.replace("superficial", slab))
                    if other.exists():
                        handle.write(json.dumps({"set": net.split("_")[0], "variant": variant, "key": net, "slab": slab, **measure(rd.read_grey(other), um, reg["ring"])}, default=float) + "\n")
                handle.flush()
    print(f"rendered {device}: {variants} -> {path.name}")


def table(paths: list[Path]) -> None:
    keys = ("bead_cv", "bead_r1", "bead_r2", "raw_bead_cv", "raw_bead_r1", "across_r", "side_over_centre", "dip_share", "dip_across")
    for path in paths:
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        groups: dict = {}
        for r in rows:
            groups.setdefault((r["set"], r.get("variant", "real"), r["slab"]), []).append(r)
        for (name, variant, slab), group in sorted(groups.items()):
            print(f"\n{path.stem}: {name} {variant} {slab} (n = {len(group)}); hp row/col {np.nanmedian([g['hp_r_row1'] for g in group]):.3f} / {np.nanmedian([g['hp_r_col1'] for g in group]):.3f}")
            print("  class " + " ".join(f"{k:>16s}" for k in keys))
            for cls in ("row", "col", "diag", "all"):
                vals = [np.nanmedian([g.get(f"{cls}_{k}", np.nan) for g in group]) for k in keys]
                print(f"  {cls:5s} " + " ".join(f"{v:16.3f}" for v in vals))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    if sys.argv[1] == "real":
        run_real(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
    elif sys.argv[1] == "rendered":
        run_rendered(sys.argv[2], sys.argv[3:])
    else:
        table(sorted(OUT.glob("orient__*.jsonl")))
