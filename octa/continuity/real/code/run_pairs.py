"""Two acquisitions of the same tissue, set by set.

    python run_pairs.py octagon     3 mm and 6 mm scan of one eye (Triton), superficial and deep
    python run_pairs.py aroma       3 mm and 6 mm scan of one eye on the same day (PLEX Elite), both graded Good
    python run_pairs.py cardiff     the same eye in two sessions weeks apart (Triton, 3 mm, superficial)
    python run_pairs.py rendered DEVICE   seeds 1 and 2 of the same network through the chain

One line of JSON per pair and slab in out/pairs__<set>.jsonl. A is the reference (the finer or the
first acquisition), B is brought to its grid. Entries of a line:
  registration   the map and how well it fits
  pair           A against B                  (another acquisition; for 3 and 6 mm also another sampling)
  twin_point     A against A sampled as B is  (the same acquisition, sampling alone)
  twin_mean      A against A averaged over the coarser pixel
  twin_vs_b      the twin against B           (the same sampling, another acquisition)
  bed_b, bed_twin, bed_mean   the bed measures of B on A's grid, of the twin and of the mean of the
                 registered acquisitions
Finished pairs are skipped.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cont_measures as cm
import pairs
import pictures as pc

HERE = Path(__file__).resolve().parent.parent
OUT = HERE / "out"
RENDERS = HERE / "work" / "renders"
rd = pc.rd
BRIEF = ("W", "region_mm2", "cuts", "by_cut_length_mm_per_mm2", "by_cut_ends_per_mm", "by_cut_ends_per_mm2", "by_cut_largest_piece_share", "by_cut_run_weighted_um", "cc_closed", "cc_closed_close1", "cc_rater_rule",
         "floor_level", "floor_grain", "black_share", "share_in_links@0.3", "share_in_links@0.4", "share_in_islands@0.4", "crest_brightness_median@0.3", "crest_brightness_cv@0.3")  # fmt: skip


def brief(img: np.ndarray, um: float, ring: np.ndarray) -> dict:
    m = cm.flat(cm.measure_bed(img, um, ring))
    return {k: m.get(k) for k in BRIEF}


def wide_distance(reg_a: dict, b2: np.ndarray, um: float, device: str) -> float:
    """Mean distance (um) from the centre lines of A's wide vessels to those of B on A's grid."""
    reg_b = pc.regions(b2, um, device)
    sa, sb = skeletonize(reg_a["wide_mask"]), skeletonize(reg_b["wide_mask"])
    if sa.sum() < 20 or sb.sum() < 20:
        return float("nan")
    d = ndi.distance_transform_edt(~sb)[sa] * um
    return float(np.mean(d[d < 60.0])) if (d < 60.0).any() else float("nan")


def done_keys(path: Path) -> set:
    if not path.exists():
        return set()
    return {(r["key"], r["slab"]) for r in map(json.loads, path.read_text().splitlines())}


def one_pair(a_slabs: dict, b_slabs: dict, um_a: float, um_b: float, device: str, twin_factor: float | None, average: bool = False) -> dict:
    """slab -> entry, for one pair of scans (registered on the superficial pictures)."""
    a_sup, b_sup = np.asarray(a_slabs["superficial"], dtype=float), np.asarray(b_slabs["superficial"], dtype=float)
    m, info = pairs.register(a_sup, b_sup, um_a, um_b)
    reg = pc.regions(a_sup, um_a, device)
    out = {}
    for slab in a_slabs:
        if slab not in b_slabs:
            continue
        a = np.asarray(a_slabs[slab], dtype=float)
        b2, inside = pairs.bring(b_slabs[slab], m, a.shape)
        ring = reg["ring"] & ndi.binary_erosion(inside, iterations=3)
        entry: dict = {"registration": dict(info), "ring_mm2": float(ring.sum() * um_a * um_a * 1e-6), "zone_ok": reg["zone_ok"]}
        if slab == "superficial":
            entry["registration"]["wide_centre_line_distance_um"] = wide_distance(reg, b2, um_a, device)
        entry["pair"] = pairs.compare(a, b2, um_a, ring, reg)
        entry["bed_b"] = brief(b2, um_a, ring)
        if twin_factor is not None:
            t = pairs.twin(a, twin_factor, "point")
            entry["twin_point"] = pairs.compare(a, t, um_a, ring, reg)
            entry["twin_vs_b"] = pairs.compare(t, b2, um_a, ring, None, full=False)
            entry["bed_twin"] = brief(t, um_a, ring)
            if abs(twin_factor - round(twin_factor)) < 1e-9:
                entry["twin_mean"] = pairs.compare(a, pairs.twin(a, twin_factor, "mean"), um_a, ring, None, full=False)
        if average:
            entry["bed_a"] = brief(a, um_a, ring)
            entry["bed_mean"] = brief(0.5 * (a + b2), um_a, ring)
        out[slab] = entry
    return out


def run(name: str, items: list[dict], twin_factor: float | None, average: bool = False) -> None:
    """items: {"key", "a": {slab: path}, "b": {slab: path}, "um_a", "um_b", "device", plus anything to record}."""
    path = OUT / f"pairs__{name}.jsonl"
    done = done_keys(path)
    start = time.time()
    with path.open("a") as handle:
        for n, item in enumerate(items):
            if (item["key"], "superficial") in done:
                continue
            a = {slab: rd.read_grey(p) for slab, p in item["a"].items()}
            b = {slab: rd.read_grey(p) for slab, p in item["b"].items()}
            try:
                result = one_pair(a, b, item["um_a"], item["um_b"], item["device"], twin_factor, average)
            except Exception as error:  # a pair that cannot be registered is recorded, not hidden
                handle.write(json.dumps({"key": item["key"], "slab": "superficial", "failed": repr(error)}) + "\n")
                handle.flush()
                continue
            extra = {k: v for k, v in item.items() if k not in ("a", "b")}
            for slab, entry in result.items():
                handle.write(json.dumps({**extra, "slab": slab, **entry}, default=float) + "\n")
            handle.flush()
            if n % 5 == 0:
                print(f"{name}: {n + 1} of {len(items)}, {time.time() - start:.0f} s", flush=True)
    print(f"{name}: done, {len(items)} pairs, {time.time() - start:.0f} s")


def octagon_items() -> list[dict]:
    three, six = rd.scans("triton_3mm"), {i["key"]: i for i in rd.scans("triton_6mm")}
    return [{"key": i["key"], "a": {s: i["slabs"][s] for s in ("superficial", "deep")}, "b": {s: six[i["key"]]["slabs"][s] for s in ("superficial", "deep")}, "um_a": i["um"], "um_b": six[i["key"]]["um"], "device": "triton_3mm"} for i in three if i["key"] in six]


def aroma_items() -> list[dict]:
    out = []
    for p in pc.aroma_pairs(("Good",)):
        a, b = p["three"], p["six"]
        slabs = [s for s in ("superficial", "deep") if s in a["slabs"] and s in b["slabs"]]
        out.append({"key": p["key"], "a": {s: a["slabs"][s] for s in slabs}, "b": {s: b["slabs"][s] for s in slabs}, "um_a": a["um"], "um_b": b["um"], "device": "plex_3mm", "seconds_apart": p["seconds_apart"]})
    return out


def cardiff_items() -> list[dict]:
    out = []
    um = rd.UM["triton_3mm_cardiff"]
    for eye, sessions in pc.cardiff_eyes().items():
        for i in range(len(sessions)):
            for j in range(i + 1, len(sessions)):
                out.append({"key": f"{eye}/s{i}s{j}", "a": {"superficial": sessions[i]}, "b": {"superficial": sessions[j]}, "um_a": um, "um_b": um, "device": "triton_3mm", "eye": eye})
    return out


def rendered_items(device: str) -> list[dict]:
    um = rd.UM[device]
    out = []
    for first in sorted((RENDERS / device).glob("*__s1__superficial.png")):
        net = first.name.split("__")[0]
        slabs = ("superficial", "deep")
        out.append({"key": net, "a": {s: RENDERS / device / f"{net}__s1__{s}.png" for s in slabs}, "b": {s: RENDERS / device / f"{net}__s2__{s}.png" for s in slabs}, "um_a": um, "um_b": um, "device": device, "design": net.split("_")[0]})
    return out


if __name__ == "__main__":
    which = sys.argv[1]
    if which == "octagon":
        run("octagon", octagon_items(), 2.0)
    elif which == "aroma":
        run("aroma", aroma_items(), 1.2)
    elif which == "cardiff":
        run("cardiff", cardiff_items(), None, average=True)
    elif which == "rendered":
        device = sys.argv[2]
        run(f"rendered_{device}", rendered_items(device), {"triton_3mm": 2.0, "plex_3mm": 1.2, "angiovue_3mm": None}[device], average=True)
    else:
        raise SystemExit(__doc__)
