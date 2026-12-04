"""A network through the copy of the instrument prototype "export" (../instrument, not tuned), and
sheets that put the result beside real exports of the same kind at the same scale.

    python see.py render PREFIX OUT_STEM [preset [instrument_seed]]     OUT_STEM_superficial.png, OUT_STEM_deep.png
    python see.py beside PREFIX OUT.png [preset [real_index [instrument_seed]]]

Slabs are cut by bed label. For the Triton preset (comparison with OCTAGON): drawn vessels, bed of the
nerve fibre layer and superficial bed above, intermediate and deep bed below. For the PLEX preset
(AROMA): the three upper beds above, the deep bed alone below. This is the coordinator's finding of
07:30 (instrument specification, experiment e6): with the published Triton offsets, which put the
intermediate bed into the superficial slab, the deep slab stays half empty. ``intermediate_deep``
overrides it. Every lumen is rendered at full signal (the networks of this round carry no speeds),
and without motion lines (strength "motion" 0): full-width bright lines were named as a tell and
have nothing to do with the pattern of a bed.

Real exports: OCTAGON (Topcon Triton, healthy eyes, 3 mm, 320 px) for the preset triton_3mm, AROMA
(Zeiss PLEX Elite, 3 mm, 300 px, scans graded "Good") for plex_3mm. No other real data is read here.

The loss (``LOSS``, function ``lose``). The instrument copy draws every capillary of a slab; a device
shows only a part of them (coordinator's note of 05:55: real 3 mm superficial pictures show a skeleton of
14 to 22 mm/mm2 where anatomy has 21 to 27 in each bed). For a comparison with real pictures a crude
loss is applied to a copy of the network, and to nothing else: every vessel of the capillary model
thinner than 10 um is cut along its length into runs of 30 to 80 um (one run length per vessel between
junctions, by a hash of the place of its first piece); a run is taken out with the probability
0.5 x (1 + 0.5 x thinness) x (1 + 0.4 x how far its pieces run along the fast scan axis), where
thinness is (6.5 um - lumen) / 2 um between -1 and 1 and the last term is cos(2 x angle to the
horizontal); the draw is a hash of the same place and of the number of the run. Drawn vessels and
vessels of 10 um and more (stems, arms) are kept. The network files are not changed.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "instrument"))
import instrument as oi  # noqa: E402

DATA = HERE.parents[2] / "data"
DEPTH = {0: 0.014, 1: 0.062, 2: 0.080, 3: 0.157}  # mm: nominal depth by bed label (the flat layers of the instrument cut at 0.091)
TREES = 0.045


def load(prefix: str):
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    segments = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    return nodes, segments, meta


LOSS = dict(share=0.5, thin=0.5, fast=0.4, runs_mm=(0.030, 0.080), widest_um=10.0)


def _mix(z: np.ndarray) -> np.ndarray:
    z = (z + np.uint64(0x9E3779B97F4A7C15)).astype(np.uint64)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    return z ^ (z >> np.uint64(31))


def _hash01(*names: np.ndarray | int) -> np.ndarray:
    with np.errstate(over="ignore"):
        z = np.uint64(0x1234567)
        for name in names:
            z = _mix(z ^ np.asarray(name).astype(np.int64).astype(np.uint64))
    return (z >> np.uint64(11)).astype(np.float64) / float(1 << 53)


def lose(nodes: pd.DataFrame, segments: pd.DataFrame, loss: dict | None = None) -> pd.DataFrame:
    """The segments that a device would still show, by the crude loss of the module text."""
    q = dict(LOSS, **(loss or {}))
    x, y = nodes["x"], nodes["y"]
    xa, ya = x.reindex(segments["a"]).to_numpy(), y.reindex(segments["a"]).to_numpy()
    xb, yb = x.reindex(segments["b"]).to_numpy(), y.reindex(segments["b"]).to_numpy()
    length = np.hypot(xb - xa, yb - ya)
    lumen = 2e3 * segments["radius"].to_numpy()
    link = segments["link"].to_numpy()
    open_to_loss = (segments["role"].to_numpy() != 0) & (lumen < q["widest_um"])
    order = np.lexsort((np.arange(len(link)), link))
    first = np.r_[True, link[order][1:] != link[order][:-1]]
    start = np.maximum.accumulate(np.where(first, np.arange(len(order)), 0))
    cum = np.cumsum(length[order])
    along_sorted = cum - length[order] - (cum - length[order])[start]  # mm from the first piece of the vessel between junctions
    along = np.empty(len(link))
    along[order] = along_sorted
    first_piece = np.empty(len(link), np.int64)
    first_piece[order] = order[start]
    name_x, name_y = np.rint(1e4 * xa[first_piece]).astype(np.int64), np.rint(1e4 * ya[first_piece]).astype(np.int64)
    run_length = q["runs_mm"][0] + (q["runs_mm"][1] - q["runs_mm"][0]) * _hash01(name_x, name_y, 1)
    run = np.floor((along + run_length * _hash01(name_x, name_y, 2)) / run_length).astype(np.int64)
    thin = np.clip((6.5 - lumen) / 2.0, -1.0, 1.0)
    cos2 = np.where(length > 0, ((xb - xa) ** 2 - (yb - ya) ** 2) / np.maximum(length**2, 1e-18), 0.0)
    chance = np.clip(q["share"] * (1.0 + q["thin"] * thin) * (1.0 + q["fast"] * cos2), 0.0, 0.95)
    gone = open_to_loss & (_hash01(name_x, name_y, 3, run) < chance)
    return segments[~gone]


def bed_coded(nodes: pd.DataFrame, segments: pd.DataFrame, intermediate_deep: bool = False) -> tuple[pd.DataFrame, pd.DataFrame]:
    """A copy of the network in which every piece lies at the nominal depth of its bed, so that the
    flat layers of the instrument cut slabs by bed label. A vessel between beds (label 4) goes with
    the slab that its own depth lies in."""
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    x, y, z = (nodes[c] for c in ("x", "y", "depth"))
    bed = segments["bed"].to_numpy()
    role = segments["role"].to_numpy() if "role" in segments else np.full(len(segments), -1)
    own = 0.5 * (z.reindex(a).to_numpy() + z.reindex(b).to_numpy())
    table = dict(DEPTH)
    if intermediate_deep:
        table[2] = 0.115
    depth = np.select([bed == k for k in table], [table[k] for k in table], default=np.where(own < 0.091, 0.070, 0.150))
    depth = np.where(role == 0, TREES, depth)
    count = len(segments)
    new_nodes = pd.DataFrame({"x": np.r_[x.reindex(a).to_numpy(), x.reindex(b).to_numpy()], "y": np.r_[y.reindex(a).to_numpy(), y.reindex(b).to_numpy()], "depth": np.r_[depth, depth]})
    new_segments = segments.assign(a=np.arange(count), b=count + np.arange(count), speed=np.nan)
    return new_nodes, new_segments


def render(prefix: str, preset: str = "triton_3mm", seed: int = 1, intermediate_deep: bool | None = None, centre=None, strengths: dict | None = None,
           without: tuple[int, ...] = (), loss: dict | bool | None = None) -> dict[str, np.ndarray]:
    """The superficial and the deep slab of a network as the instrument copy exports them.
    ``intermediate_deep``: whether the intermediate bed goes into the deep slab (None: yes for a Triton preset, no otherwise).
    ``without``: bed labels that are left out (to look at one bed through the instrument).
    ``loss``: True or a dict of other values than ``LOSS``: the crude loss of capillaries is applied first."""
    if intermediate_deep is None:
        intermediate_deep = preset.startswith("triton")
    strengths = {"motion": 0.0, **(strengths or {})}
    nodes, segments, meta = load(prefix)
    if loss:
        segments = lose(nodes, segments, None if loss is True else loss)
    if without:
        segments = segments[~(segments["bed"].isin(without) & (segments["role"] != 0))]
    nodes, segments = bed_coded(nodes, segments, intermediate_deep)
    scene = oi.Scene(nodes, segments, meta, oi.PRESETS[preset], centre=centre)
    shot = oi.render(scene, seed=seed, strengths=strengths)
    return {name: shot.images[name] for name in ("superficial", "deep")}


def real_pairs(preset: str) -> list[tuple[str, Path, Path]]:
    """(name, superficial file, deep file) of the real eyes for a preset, in a fixed order."""
    if preset.startswith("triton"):
        base = DATA / "octagon/unpacked/OCTAGON2.0/health_labeled"
        eyes = sorted(p.parent for p in base.rglob("angio3superf.tif"))
        return [(f"OCTAGON healthy eye {i}", e / "angio3superf.tif", e / "angio3prof.tif") for i, e in enumerate(eyes)]
    table = pd.read_excel(DATA / "aroma/unpacked/artefacts_labels.xlsx") if False else None  # the grades are not needed for a look
    out = []
    for part in ("AROMA_train", "AROMA_test"):
        for folder in sorted((DATA / "aroma/unpacked" / part).iterdir()):
            if not folder.is_dir():
                continue
            sup = [f for f in folder.iterdir() if "(3mmx3mm)" in f.name and "_SuperficialAngioEnface__" in f.name]
            deep = [f for f in folder.iterdir() if "(3mmx3mm)" in f.name and "_DeepAngioEnfaceProjectionRemoved__" in f.name]
            if len(sup) == 1 and len(deep) == 1:
                out.append((f"AROMA 3 mm scan {len(out)}", sup[0], deep[0]))
    return out


def grey(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        return np.asarray(image.convert("L"), dtype=np.uint8)


def titled(picture: np.ndarray | Image.Image, text: str, zoom: int = 2) -> Image.Image:
    image = picture if isinstance(picture, Image.Image) else Image.fromarray(picture)
    image = image.convert("L").resize((image.width * zoom, image.height * zoom), Image.BICUBIC)
    out = Image.new("L", (image.width, image.height + 22), 255)
    out.paste(image, (0, 22))
    ImageDraw.Draw(out).text((4, 5), text, fill=0, font=ImageFont.load_default())
    return out


def grid(tiles: list[Image.Image], columns: int, gap: int = 6) -> Image.Image:
    rows = (len(tiles) + columns - 1) // columns
    w, h = max(t.width for t in tiles), max(t.height for t in tiles)
    sheet = Image.new(tiles[0].mode, (columns * w + (columns - 1) * gap, rows * h + (rows - 1) * gap), 255 if tiles[0].mode == "L" else (255, 255, 255))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % columns) * (w + gap), (i // columns) * (h + gap)))
    return sheet


def beside(prefix: str, out: str, preset: str = "triton_3mm", real_index: int = 0, seed: int = 1, zoom: int = 2) -> None:
    """Simulated with every capillary, simulated after the crude loss, real: superficial above, deep below."""
    pictures = render(prefix, preset, seed)
    lost = render(prefix, preset, seed, loss=True)
    name, sup, deep = real_pairs(preset)[real_index]
    label = Path(prefix).name
    above, below = ("beds 0 and 1", "beds 2 and 3") if preset.startswith("triton") else ("beds 0, 1 and 2", "bed 3 alone")
    tiles = [
        titled(pictures["superficial"], f"simulated {label}: superficial slab ({above}), every capillary ({preset})", zoom),
        titled(lost["superficial"], "the same after the crude loss of capillaries (see.py)", zoom),
        titled(grey(sup), f"real: {name}, superficial", zoom),
        titled(pictures["deep"], f"simulated {label}: deep slab ({below}), every capillary", zoom),
        titled(lost["deep"], "the same after the crude loss of capillaries", zoom),
        titled(grey(deep), f"real: {name}, deep", zoom),
    ]
    grid(tiles, 3).save(out)


def zoom(prefix: str, out: str, preset: str = "triton_3mm", real_index: int = 0, seed: int = 1, box=(60, 60, 140), factor: int = 5) -> None:
    """Crops (left, top, size in pixels of the export) of the simulated and the real slabs, enlarged: with
    all beds, and the superficial slab without the bed of the nerve fibre layer and without the intermediate bed."""
    left, top, size = box
    pictures = render(prefix, preset, seed)
    alone = render(prefix, preset, seed, without=(0, 2))
    name, sup, deep = real_pairs(preset)[real_index]

    def crop(picture):
        return Image.fromarray(picture).crop((left, top, left + size, top + size))

    tiles = [
        titled(crop(pictures["superficial"]), "simulated: superficial slab", factor),
        titled(crop(alone["superficial"]), "simulated: superficial bed alone with the trees", factor),
        titled(crop(grey(sup)), f"real: {name}, superficial", factor),
        titled(crop(pictures["deep"]), "simulated: deep slab", factor),
        titled(crop(grey(deep)), f"real: {name}, deep", factor),
    ]
    grid(tiles, 3).save(out)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[0] == "render":
        preset = args[3] if len(args) > 3 else "triton_3mm"
        pictures = render(args[1], preset, int(args[4]) if len(args) > 4 else 1)
        for name, picture in pictures.items():
            Image.fromarray(picture).save(f"{args[2]}_{name}.png")
    elif args[0] == "beside":
        beside(args[1], args[2], args[3] if len(args) > 3 else "triton_3mm", int(args[4]) if len(args) > 4 else 0, int(args[5]) if len(args) > 5 else 1)
    elif args[0] == "zoom":
        box = tuple(int(v) for v in args[5:8]) if len(args) > 7 else (60, 60, 140)
        zoom(args[1], args[2], args[3] if len(args) > 3 else "triton_3mm", int(args[4]) if len(args) > 4 else 0, 1, box)
    else:
        raise SystemExit(__doc__)
