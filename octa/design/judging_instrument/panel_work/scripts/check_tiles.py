"""Does anything trivial separate the groups of tiles? (python -I -B check_tiles.py) Reads tiles/ and key/key.json,
writes panel_work/checks.json and prints one table per kind of tile.

Per tile: the file (bytes, PNG header, chunk types, modification time), grey statistics, the outer frame against
the inside, traces of 8 x 8 JPEG blocks (on the tile they are 16 pixels wide), fine detail.
Groups: real, physics, export, within device kind and slab.
"""
from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

WORK = Path(__file__).resolve().parent.parent
TILES, KEY = WORK.parent / "tiles", WORK.parent / "key"


def png_facts(path: Path) -> dict:
    raw = path.read_bytes()
    assert raw[:8] == b"\x89PNG\r\n\x1a\n"
    chunks, at = [], 8
    while at < len(raw):
        length, kind = struct.unpack(">I4s", raw[at : at + 8])
        chunks.append(kind.decode())
        if kind == b"IHDR":
            width, height, depth, colour, _, _, interlace = struct.unpack(">IIBBBBB", raw[at + 8 : at + 21])
        at += 12 + length
    return {"bytes": len(raw), "width": width, "height": height, "bit_depth": depth, "colour_type": colour, "interlace": interlace, "chunks": "+".join(sorted(set(chunks))), "mtime": int(path.stat().st_mtime)}


def blockiness(a: np.ndarray, period: int) -> float:
    """Traces of JPEG blocks on a tile that was enlarged twofold: the mean step across the lines where blocks of
    `period` tile pixels meet, over the mean step half a block away. Both sets of lines lie between two pixels of
    the device grid, so the pattern that the enlargement itself leaves cancels. 1.00 = no blocks."""
    out = []
    for axis in (0, 1):
        d = np.abs(np.diff(a.astype(np.float64), axis=axis)).mean(axis=1 - axis)  # step between line i and i + 1
        index = np.arange(len(d))
        edge, middle = (index + 1) % period == 0, (index + 1) % period == period // 2
        out.append(d[edge].mean() / d[middle].mean())
    return float(np.mean(out))


def pixel_facts(a: np.ndarray) -> dict:
    f = a.astype(np.float64)
    q = np.percentile(f, [0.1, 1, 50, 99, 99.9])
    frame = np.ones(a.shape, bool)
    frame[4:-4, 4:-4] = False
    ring = np.zeros(a.shape, bool)
    ring[4:-4, 4:-4] = True
    ring[16:-16, 16:-16] = False
    rows, cols = f.mean(axis=1), f.mean(axis=0)
    return {
        "mean": float(f.mean()), "sd": float(f.std()), "min": int(a.min()), "max": int(a.max()),
        "p0.1": float(q[0]), "p1": float(q[1]), "p50": float(q[2]), "p99": float(q[3]), "p99.9": float(q[4]),
        "share_0": float((a == 0).mean()), "share_255": float((a == 255).mean()), "levels": int(len(np.unique(a))),
        "frame_over_inside": float(f[frame].mean() / max(f[ring].mean(), 1e-9)),
        "first_col_over_next": float(f[:, :2].mean() / max(f[:, 2:6].mean(), 1e-9)), "last_col_over_next": float(f[:, -2:].mean() / max(f[:, -6:-2].mean(), 1e-9)),
        "first_row_over_next": float(f[:2].mean() / max(f[2:6].mean(), 1e-9)), "last_row_over_next": float(f[-2:].mean() / max(f[-6:-2].mean(), 1e-9)),
        "blocks_16": blockiness(a, 16),
        "fine_detail": float(np.abs(np.diff(f, axis=1)).mean()),
        "rows_over_columns": float(np.diff(rows).std() / max(np.diff(cols).std(), 1e-9)),
    }


def main() -> None:
    key = json.loads((KEY / "key.json").read_text())
    manifest = json.loads((TILES / "manifest.json").read_text())
    assert [m["file"] for m in manifest] == [k["tile"] for k in key] and all(set(m) == {"file", "slab", "field"} for m in manifest)
    assert sorted(p.name for p in TILES.iterdir()) == sorted([m["file"] for m in manifest] + ["manifest.json"])
    assert [p.name for p in KEY.iterdir()] == ["key.json"]
    rows = []
    for k in key:
        path = TILES / k["tile"]
        a = np.asarray(Image.open(path))
        assert a.dtype == np.uint8 and a.ndim == 2
        kind = "triton" if "Triton" in k["device"] else "plex"
        group = "real" if k["real_or_rendered"] == "real" else k["source_or_instrument"]
        rows.append({"tile": k["tile"], "kind": kind, "slab": k["slab"], "group": group, **png_facts(path), **pixel_facts(a)})
    (WORK / "checks.json").write_text(json.dumps(rows, indent=1))

    same = {name: sorted({str(r[name]) for r in rows}) for name in ("width", "height", "bit_depth", "colour_type", "interlace", "chunks", "mtime")}
    print("the same in all 72 tiles:", {k: v for k, v in same.items() if len(v) == 1})
    print("NOT the same:", {k: v for k, v in same.items() if len(v) != 1} or "nothing")
    stats = ("bytes", "mean", "sd", "min", "max", "p1", "p50", "p99", "share_0", "share_255", "levels", "frame_over_inside", "first_col_over_next", "last_col_over_next", "first_row_over_next", "last_row_over_next", "blocks_16", "fine_detail", "rows_over_columns")
    summary = {}
    for kind in ("triton", "plex"):
        for slab in ("superficial", "deep"):
            print(f"\n=== {kind} kind, {slab}: median (smallest to largest) per group; * = no overlap with the real tiles")
            print(f"{'':22s}" + "".join(f"{g:>34s}" for g in ("real", "physics", "export")))
            for stat in stats:
                cells, real_range = [], None
                for group in ("real", "physics", "export"):
                    v = np.array([r[stat] for r in rows if r["kind"] == kind and r["slab"] == slab and r["group"] == group], dtype=float)
                    if group == "real":
                        real_range = (v.min(), v.max())
                    apart = group != "real" and (v.min() > real_range[1] or v.max() < real_range[0])
                    summary[f"{kind}/{slab}/{group}/{stat}"] = {"n": int(len(v)), "median": float(np.median(v)), "min": float(v.min()), "max": float(v.max()), "apart_from_real": bool(apart)}
                    cells.append(f"{np.median(v):12.4g} ({v.min():.4g} to {v.max():.4g}){'*' if apart else ' '}".rjust(34))
                print(f"{stat:22s}" + "".join(cells))
    (WORK / "checks_summary.json").write_text(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
