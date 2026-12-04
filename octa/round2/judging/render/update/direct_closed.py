"""The closed share at the cut that leaves 15 mm/mm2 of line, computed at that very cut.

    python -I -B direct_closed.py [real] [DEVICE ...]   -> out/direct_closed.json (numbers only; entries are replaced, not doubled)

The tables of the continuity experiment read this quantity off a straight line between cuts that lie 0.05 W
(above 0.5 W: 0.1 W) apart; its verification found that this is wrong where the curve bends, most in the deep
slab (continuity/verify/verify_answer.md, fault 8). Here: the continuity colleague's own function
(`cont_measures.closed_cells`) on the picture cut at the stored cut (`cut_for_15mm`, a share of the picture's
own 99th percentile), for the real development pictures (ROSE-1 training folders: numbers only; OCTAGON;
AROMA graded Good) with "real", and for every picture of `renders/DEVICE/VARIANT/` that `measure_update.py`
measured. The reading off the line is written beside it.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[3]
sys.path.append(str(OCTA / "continuity" / "real" / "code"))
import cont_measures as cm  # noqa: E402
import pictures as pc  # noqa: E402
import run_measure as rm  # noqa: E402

rd = rm.rd
REAL_FILES = {"angiovue_3mm": "measured__real__rose1.jsonl", "triton_3mm": "measured__real__triton_3mm.jsonl", "plex_3mm": "measured__real__plex_3mm.jsonl"}


def real_items(device: str) -> list:
    if device == "angiovue_3mm":
        return pc.rose1_training()
    if device == "plex_3mm":
        items = rd.scans("plex_3mm", quality=("Good",))
        for n, item in enumerate(items):  # as run_measure numbers them
            item["key"] = f"good{n:03d}"
        return items
    return rd.scans(device)


def at_cut(img: np.ndarray, um: float, row: dict) -> dict | None:
    cut = row.get("cut_for_15mm")
    if cut is None or not np.isfinite(cut):
        return None
    img = np.asarray(img, dtype=float)
    w = cm.white(img)
    return {"cut15": float(cut), "direct": float(cm.closed_cells(img >= cut * w, um)["share"]), "interpolated": float(np.interp(cut, row["cuts"], row["cc_closed"]))}


def summary(values: list) -> dict:
    d = np.array([v["direct"] for v in values])
    i = np.array([v["interpolated"] for v in values])
    return {"n": int(len(d)), "median": float(np.median(d)), "sd": float(d.std(ddof=1)) if len(d) > 1 else 0.0, "interpolated_median": float(np.median(i))}


def main() -> None:
    args = sys.argv[1:]
    path = HERE / "out" / "direct_closed.json"
    out = json.loads(path.read_text()) if path.exists() else {"real": {}, "rendered": {}}
    devices = [a for a in args if a != "real"] or list(REAL_FILES)
    if "real" in args:
        for device in devices:
            stored = {}
            for line in (OCTA / "continuity" / "real" / "out" / REAL_FILES[device]).read_text().splitlines():
                r = json.loads(line)
                if r.get("tile") is None:
                    stored[(r["key"], r["slab"])] = r
            found: dict = {}
            for item in real_items(device):
                for slab, picture in item["slabs"].items():
                    row = stored.get((item["key"], slab))
                    if row is None:
                        continue
                    v = at_cut(rd.read_grey(picture), item["um"], row)
                    if v:
                        found.setdefault(slab, []).append(v)
            out["real"][device] = {slab: summary(values) for slab, values in found.items()}
            print(device, "real:", {slab: (round(s["median"], 3), round(s["sd"], 3), s["n"], "line:", round(s["interpolated_median"], 3)) for slab, s in out["real"][device].items()}, flush=True)
    for device in devices:
        rows_path = HERE / "out" / f"measured__{device}.jsonl"
        if not rows_path.exists():
            continue
        um = rm.rd.UM[device]
        entries = {}
        for line in rows_path.read_text().splitlines():
            r = json.loads(line)
            if r["slab"] not in ("superficial", "deep"):
                continue
            picture = HERE / "renders" / device / r["variant"] / f"{r['net']}__s{r['seed']}__{r['slab']}.png"
            if not picture.exists():
                continue
            v = at_cut(np.asarray(Image.open(picture)).astype(np.float32), um, r)
            if v:
                entries[f"{r['variant']}|{r['net']}|{r['slab']}"] = v
        out["rendered"][device] = entries
        print(device, "rendered:", len(entries), "pictures", flush=True)
    path.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
