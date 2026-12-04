"""The closed-cell share and the free ends per mm of ten real and ten rendered pictures, by the verifier's
own code (vm.py), beside what the colleague's code stored for the same pictures.

    python repro.py            -> out/repro.jsonl (one line per picture; numbers only), out/repro_summary.json

Real: five OCTAGON eyes (Triton, 3 mm, superficial) and five ROSE-1 scans of the training folders (AngioVue;
numbers only, nothing is drawn). Rendered: the model part's own pictures (work/renders), chain as specified
(A0), instrument changed (VLB) and the closest probe (FD15_VLB).
No test part is read: ROSE-1 keys start with "train_".
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code"))
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
import vm  # noqa: E402

import realdata as rd  # noqa: E402  (index of the files and the icon mask only)
import pictures as pc  # noqa: E402  (the colleague's ring, for the second column)

OUT = HERE.parent / "out"
MODEL = OCTA / "continuity" / "model"
REALOUT = OCTA / "continuity" / "real" / "out"
CUTS = [0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7]


def read(path: Path) -> np.ndarray:
    im = Image.open(path)
    if im.mode != "L":
        im = im.convert("RGB").convert("L")
    return np.asarray(im).astype(np.float32)


def mine(img: np.ndarray, um: float, device: str, their_ring: np.ndarray | None) -> dict:
    w = vm.white(img)
    valid = rd.valid_mask(device, img.shape)
    reg = vm.my_region(img, um, valid=valid)
    ridge, bright = vm.ridges(img, um)
    out = {"W": w, "rater": vm.rater_share(img, um), "rater_spline": vm.rater_share(img, um, "spline"), "rater_nearest": vm.rater_share(img, um, "nearest"),
           "closed_native_0.4": vm.closed_share(img, um, 0.4), "closed_native_0.4_eight": vm.closed_share(img, um, 0.4, conn=vm.EIGHT),
           "zone_row": reg["row"], "zone_col": reg["col"], "ring_mm2": float(reg["ring"].sum() * um * um * 1e-6), "wide_share": reg["wide_share"]}
    curve = [vm.closed_share(img, um, c, w) for c in CUTS]
    out["closed_curve"] = curve
    for name, ring in (("my_ring", reg["ring"]), ("their_ring", their_ring)):
        if ring is None:
            continue
        inner = vm.erode(ring)
        cut15, lengths = vm.cut_for_length(ridge, bright, w, um, ring, inner, 15.0, CUTS)
        s04 = vm.ends_and_length(vm.line_set(ridge, bright, 0.4 * w, ring), um, inner)
        tracer = vm.line_set(ridge & valid, bright, 0.25 * w, None)  # the tracer draws the whole picture and is measured in the ring
        t = vm.ends_and_length(tracer, um, inner)
        lab, n = ndi.label(tracer, structure=vm.EIGHT)
        size = np.bincount(lab.ravel(), minlength=n + 1)
        specks = vm.ends_and_length(tracer & (size[lab] <= 4), um, inner)
        thr = vm.ends_and_length(vm.threshold_lines(img, um, 0.4 * w, ring), um, inner)
        out[name] = {"cut15": cut15, "lengths": lengths, "ends_per_mm_0.4": s04["ends_per_mm"], "length_0.4": s04["length_mm_per_mm2"],
                     "tracer_ends_per_mm": t["ends_per_mm"], "tracer_length": t["length_mm_per_mm2"], "tracer_share_of_ends_in_pieces_up_to_4px": specks["ends"] / max(t["ends"], 1),
                     "threshold_ends_per_mm_0.4": thr["ends_per_mm"], "threshold_length_0.4": thr["length_mm_per_mm2"],
                     "closed_at_cut15_direct": vm.closed_share(img, um, cut15, w) if np.isfinite(cut15) else float("nan"),
                     "closed_at_cut15_interpolated": float(np.interp(cut15, CUTS, curve)) if np.isfinite(cut15) else float("nan")}
    return out


def theirs(row: dict) -> dict:
    cuts = row["cuts"]
    length = np.array(row["by_cut_length_mm_per_mm2"], float)
    above = np.nonzero(length >= 15.0)[0]
    cut15 = row.get("cut_for_15mm")
    return {"rater": row["cc_rater_rule"], "closed_native_0.4": row["cc_closed"][cuts.index(0.4)], "cut15": cut15,
            "ends_per_mm_0.4": row["by_cut_ends_per_mm"][cuts.index(0.4)], "length_0.4": row["by_cut_length_mm_per_mm2"][cuts.index(0.4)],
            "tracer_ends_per_mm": row.get("tr_ends_per_mm"), "tracer_length": row.get("tr_length_mm_per_mm2"),
            "closed_at_cut15_interpolated": float(np.interp(cut15, cuts, row["cc_closed"])) if cut15 is not None and np.isfinite(cut15) else None,
            "ring_mm2": row.get("ring_mm2"), "zone_row": row.get("zone_row"), "zone_col": row.get("zone_col")}


def main() -> None:
    OUT.mkdir(exist_ok=True)
    jobs = []
    octagon = rd.scans("triton_3mm")
    for i in (0, 7, 14, 21, 28):
        jobs.append(("real", "OCTAGON", "triton_3mm", octagon[i]["key"], octagon[i]["slabs"]["superficial"], None))
    rose = {s["key"]: s for s in rd.scans("angiovue_3mm") if s["key"].startswith("train_")}
    assert len(rose) == 30
    for key in ("train_02", "train_08", "train_14", "train_20", "train_26"):
        jobs.append(("real", "ROSE-1 training", "angiovue_3mm", key, rose[key]["slabs"]["superficial"], None))
    for device, items in (("triton_3mm", [("A0", "lobules_6001_3"), ("VLB", "lobules_6001_3"), ("FD15_VLB", "lobules_6001_3"), ("A0", "sprouts_6003_3"), ("VLB", "sprouts_6003_3")]),
                          ("angiovue_3mm", [("A0", "lobules_6001_3"), ("VLB", "lobules_6001_3"), ("FD15_VLB", "lobules_6001_3"), ("A0", "units_6002_3"), ("VLB", "units_6002_3")])):
        for variant, net in items:
            jobs.append(("rendered", variant, device, net, MODEL / "work" / "renders" / device / variant / f"{net}__s1__superficial.png", None))
    stored = {}
    for name, file in (("OCTAGON", "measured__real__triton_3mm.jsonl"), ("ROSE-1 training", "measured__real__rose1.jsonl")):
        for line in (REALOUT / file).read_text().splitlines():
            r = json.loads(line)
            if r["slab"] == "superficial" and r.get("tile") is None:
                stored[("real", name, r["key"])] = r
    for device in ("triton_3mm", "angiovue_3mm"):
        for line in (MODEL / "out" / f"models__{device}.jsonl").read_text().splitlines():
            r = json.loads(line)
            if r["slab"] == "superficial":
                stored[("rendered", r["variant"], device, r["net"])] = r
    path = OUT / "repro.jsonl"
    done = {json.loads(l)["id"] for l in path.read_text().splitlines()} if path.exists() else set()
    with path.open("a") as handle:
        for source, name, device, key, file, _ in jobs:
            ident = f"{source}/{name}/{device}/{key}"
            if ident in done:
                continue
            t0 = time.time()
            img = read(file)
            um = rd.UM[device]
            their_ring = pc.regions(img, um, device)["ring"]
            m = mine(img, um, device, their_ring)
            row = stored[("real", name, key)] if source == "real" else stored[("rendered", name, device, key)]
            handle.write(json.dumps({"id": ident, "source": source, "name": name, "device": device, "key": key, "mine": m, "theirs": theirs(row)}, default=float) + "\n")
            handle.flush()
            print(f"{ident}: {time.time() - t0:.0f} s | rater mine {m['rater']:.3f} theirs {row['cc_rater_rule']:.3f} | tracer ends/mm mine(their ring) {m['their_ring']['tracer_ends_per_mm']:.2f} theirs {row.get('tr_ends_per_mm'):.2f}", flush=True)


if __name__ == "__main__":
    main()
