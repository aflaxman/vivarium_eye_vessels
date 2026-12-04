"""Task 4, the slabs: do the stored superficial, inner and deep pictures of an eye hold the slabs they say?

    PYTHONPATH=<engine pin>/src:<kit> /opt/vev/bin/python -B v5c_slabs.py DESIGN SEED      -> out/v5c_slabs__DESIGN_SEED.json

Two roads, for one eye of one design (one process per design: the prototypes share module names):

1. THE CHAIN AGAIN, by my own calls. The eye is grown again on the pinned engine (the prototypes' cache is pointed
   into verify/work/eyes, so nothing of the set maker's cache is read and nothing is written beside a prototype), the
   3 x 3 mm network at the fovea is built by the design's own assemble.make with the margin of the set maker's record,
   and rendered by version 1 of the renderer (octa/round3/render_v1/octa_render.py: the file whose checksum every
   meta.json of the sets carries) through its Python calls: build_scene(net, "angiovue_3mm"), render(scene, 10 x seed +
   acquisition, form). The renderer's pictures "superficial", "all" and "deep" are held, pixel for pixel, against the
   stored pictures of the sets _svc, _inner and _dvc (mirrored left to right for an even seed), and the renderer's own
   label traced_superficial against labels/all.
2. THE TABLES OF THE NETWORK, without the renderer. From the exchange tables alone (x, y of the nodes, kind and bed of
   the segments): the centre lines of the capillaries of the superficial beds (bed 0 and 1) and of the deeper beds (bed
   2 and 3) are drawn on the picture's grid; a pixel is "superficial only" when a superficial capillary runs through it
   and no deeper capillary and no artery or vein comes within 2 px, "deep only" the other way round, "neither" when no
   vessel comes within 2 px. On each stored picture (standardised: mean 0, SD 1): the mean grey of the three kinds of
   pixel. A superficial picture must be bright on "superficial only" and not on "deep only", a deep picture the other
   way round, an inner picture on both.

The network (12 MB) is deleted at the end; the grown eye is kept in verify/work/eyes until the report is written.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
SETS = OCTA / "round2" / "judging" / "sets"
V = OCTA / "round2" / "judging" / "transfer" / "verify"
WORK = V / "work"
RENDER_V1 = OCTA / "round3" / "render_v1"
PROTO = {"units": (OCTA / "design" / "units" / "proto", 0.6), "lobules": (OCTA / "round2" / "lobules" / "proto", 0.4),
         "sprouts": (OCTA / "round2" / "sprouts" / "proto", 0.4), "fitted": (OCTA / "round2" / "fitted" / "proto", 0.6)}
PIXELS, SIDE = 304, 3.0
SLAB_OF_SET = {"svc": "superficial", "inner": "all", "dvc": "deep"}


def png(path: Path) -> np.ndarray:
    return np.array(Image.open(path))


def acquisitions(seed: int) -> list[int]:
    names = sorted(p.stem for p in (SETS / "r2_units_loss_svc" / "images").glob(f"e{seed}_a*.png"))
    return [int(n.split("_a")[1]) for n in names]


def draw_lines(x0, y0, x1, y1) -> np.ndarray:
    """Centre lines on the picture's grid: every pixel that a straight piece passes through, by sampling each piece at
    steps of a quarter of a pixel (row 0 superior, column 0 at the smallest x)."""
    out = np.zeros((PIXELS, PIXELS), bool)
    scale = PIXELS / SIDE
    length = np.hypot(x1 - x0, y1 - y0) * scale
    n = np.maximum(2, np.ceil(length * 4).astype(int) + 1)
    for k in range(int(n.max())):
        t = np.minimum(k / np.maximum(n - 1, 1), 1.0)
        x, y = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
        col = np.floor((x + SIDE / 2) * scale).astype(int)
        row = np.floor((SIDE / 2 - y) * scale).astype(int)
        ok = (k < n) & (col >= 0) & (col < PIXELS) & (row >= 0) & (row < PIXELS)
        out[row[ok], col[ok]] = True
    return out


def near(mask: np.ndarray, r: int = 2) -> np.ndarray:
    p = np.pad(mask, r)
    out = np.zeros(mask.shape, bool)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dy * dy + dx * dx <= r * r:
                out |= p[r + dy:r + dy + PIXELS, r + dx:r + dx + PIXELS]
    return out


def main() -> int:
    design, seed = sys.argv[1], int(sys.argv[2])
    proto, margin = PROTO[design]
    out: dict = {"design": design, "seed": seed, "started_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())}
    record = json.loads((SETS / "work" / "records" / f"net_{design}_{seed}.json").read_text())
    assert record["margin_mm"] == margin and record["side_mm"] == SIDE and record["centre"] == [0.0, 0.0]
    out["set_makers_record"] = {k: record[k] for k in ("call", "margin_mm", "segments", "content_sha256", "eye_from_cache")}

    # ---- 1. the chain again
    sys.path.insert(0, str(proto))
    import grow  # the prototype's

    eyes = WORK / "eyes"
    eyes.mkdir(parents=True, exist_ok=True)
    grow.CACHE = eyes
    out["eye_grown_again"] = not (eyes / f"eye{seed}.pkl").exists()
    import assemble as A  # the prototype's

    prefix = WORK / "networks" / design / f"e{seed}"
    prefix.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    res = A.make(seed, (0.0, 0.0), SIDE, margin, prefix=prefix)
    out["build_s"] = round(time.time() - t0, 1)
    nodes, segments = res["nodes"], res["segments"]
    h = hashlib.sha256()
    for a in [nodes.index.to_numpy(), *(nodes[k].to_numpy(dtype=np.float64) for k in ("x", "y", "depth")),
              *(segments[k].to_numpy(dtype=np.int64) for k in ("a", "b", "kind", "bed")), segments["radius"].to_numpy(dtype=np.float64)]:
        a = np.ascontiguousarray(a)
        h.update(str(a.dtype).encode())
        h.update(str(a.shape).encode())
        h.update(a.tobytes())
    out["network"] = {"segments": int(len(segments)), "content_sha256": h.hexdigest(), "same_as_the_record": h.hexdigest() == record["content_sha256"]}

    sys.path.insert(0, str(RENDER_V1))
    import octa_render as R

    sha = hashlib.sha256((RENDER_V1 / "octa_render.py").read_bytes()).hexdigest()
    meta = json.loads((SETS / f"r2_{design}_loss_svc" / "meta.json").read_text())
    code = meta["code_sha256"]
    out["renderer"] = {"file": str(RENDER_V1 / "octa_render.py"), "sha256": sha, "is_the_checksum_of_the_sets": sha in (code if isinstance(code, str) else json.dumps(code))}
    net = R.load_network(prefix)
    t0 = time.time()
    scene = R.build_scene(net, "angiovue_3mm")
    out["scene_s"] = round(time.time() - t0, 1)
    flip = seed % 2 == 0
    orient = (lambda a: a[:, ::-1]) if flip else (lambda a: a)
    comp = []
    for form in ("loss", "all"):
        for a in acquisitions(seed):
            shot = R.render(scene, 10 * seed + a, form)
            for suffix, slab in SLAB_OF_SET.items():
                stored = png(SETS / f"r2_{design}_{form}_{suffix}" / "images" / f"e{seed}_a{a}.png")
                mine = orient(shot.images[slab])
                row = {"form": form, "acquisition": a, "set": f"r2_{design}_{form}_{suffix}", "renderer_slab": slab, "pixels_that_differ": int((stored != mine).sum()), "same_dtype_and_shape": stored.dtype == mine.dtype and stored.shape == mine.shape}
                # and against the two other slabs of the renderer: a stored picture must be its own slab and no other
                row["pixels_that_differ_from_the_other_slabs"] = {o: int((stored != orient(shot.images[o])).sum()) for o in ("superficial", "all", "deep") if o != slab}
                comp.append(row)
            if a == acquisitions(seed)[0]:
                lab = R.labels(scene, shot)
                stored = png(SETS / f"r2_{design}_{form}_svc" / "labels" / "all" / f"e{seed}_a{a}.png") > 127
                comp.append({"form": form, "acquisition": a, "set": f"r2_{design}_{form}_svc", "label": "all against the renderer's traced_superficial",
                             "pixels_that_differ": int((stored != orient(np.asarray(lab["traced_superficial"], bool))).sum())})
    out["pictures_against_the_renderer"] = comp
    out["pictures_compared"] = sum(1 for c in comp if "renderer_slab" in c)
    out["pictures_identical"] = sum(1 for c in comp if "renderer_slab" in c and c["pixels_that_differ"] == 0)
    out["labels_all_identical"] = [c["pixels_that_differ"] == 0 for c in comp if "label" in c]

    # ---- 2. the tables of the network, without the renderer
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    ids = nodes.index.to_numpy()
    pos = {int(i): k for k, i in enumerate(ids)} if not np.array_equal(ids, np.arange(len(ids))) else None
    ia = np.array([pos[int(i)] for i in a]) if pos else a
    ib = np.array([pos[int(i)] for i in b]) if pos else b
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    kind, bed = segments["kind"].to_numpy(), segments["bed"].to_numpy()

    def lines(pick: np.ndarray) -> np.ndarray:
        m = draw_lines(x[ia][pick], y[ia][pick], x[ib][pick], y[ib][pick])
        return m[:, ::-1] if flip else m

    cap_sup = lines((kind == 3) & np.isin(bed, (0, 1)))
    cap_deep = lines((kind == 3) & np.isin(bed, (2, 3)))
    other = lines((kind != 3) | (bed == 4))
    sup_only = cap_sup & ~near(cap_deep | other)
    deep_only = cap_deep & ~near(cap_sup | other)
    neither = ~near(cap_sup | cap_deep | other)
    out["pixels"] = {"superficial_capillary_lines": int(cap_sup.sum()), "deeper_capillary_lines": int(cap_deep.sum()), "arteries_veins_connecting_lines": int(other.sum()),
                     "superficial_only": int(sup_only.sum()), "deep_only": int(deep_only.sum()), "neither": int(neither.sum())}
    out["beds_of_capillary_segments"] = {str(k): int(((kind == 3) & (bed == k)).sum()) for k in sorted(set(bed.tolist()))}
    rows = []
    for form in ("loss", "all"):
        for suffix in SLAB_OF_SET:
            vals = {"superficial_only": [], "deep_only": [], "neither": []}
            for acq in acquisitions(seed):
                im = png(SETS / f"r2_{design}_{form}_{suffix}" / "images" / f"e{seed}_a{acq}.png").astype(float)
                z = (im - im.mean()) / im.std()
                for k, m in (("superficial_only", sup_only), ("deep_only", deep_only), ("neither", neither)):
                    vals[k].append(float(z[m].mean()))
            rows.append({"set": f"r2_{design}_{form}_{suffix}", **{k: float(np.mean(v)) for k, v in vals.items()}})
    out["grey_in_sd_by_kind_of_pixel"] = rows

    for suffix in ("_nodes.parquet", "_segments.parquet", ".json", "_layers.npz"):
        Path(f"{prefix}{suffix}").unlink(missing_ok=True)
    out["ended_utc"] = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
    (V / "out" / f"v5c_slabs__{design}_{seed}.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "pictures_against_the_renderer"}, indent=1))
    bad = [c for c in comp if c["pixels_that_differ"] != 0]
    print("pictures and labels that differ from the renderer's:", bad[:6])
    return 0


if __name__ == "__main__":
    sys.exit(main())
