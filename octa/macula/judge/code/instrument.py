"""How wide and how bright the experiment's chain (form VL) draws a single straight lumen, and what real
pictures and the rendered networks show by class of apparent width.

    harness/py.sh code/instrument.py synth SCENE [SCENE ...]     -> work/synth/chain_scene{n}__DEVICE.json (+ .png)
    harness/py.sh code/instrument.py table                       -> out/instrument_synth.json
    harness/py.sh code/instrument.py real                        -> out/widths_real.json   (records of real pictures; no picture is opened)
    harness/py.sh code/instrument.py rendered NAME [NAME ...]    -> out/widths_rendered.json (kept pictures of out/pictures)

The synthetic networks are the thin-twigs verification's (twigs/verify/code/synth_lumens.network, called unchanged:
a planar Voronoi bed of 160 cells per mm2 round a zone, four wide anchors, fourteen straight vessels within 12
degrees of the radius, each lumen once as an artery with a free zone and once as a vein), with the lumens
10, 12, 15, 20, 25, 30 and 40 um in the place of its 12 to 40. They are drawn by the chain as the harness draws a
network (form VL: looks by height, the law of one look at the device's CV, no trains) and read as that
verification read the judging renderer: by spokes.measure at the place of each vessel on each circle, by mycount,
and directly across the known axis (top over the plateau, full width at half height).
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
J = HERE.parent
sys.path.insert(0, str(J / "harness"))
import mh_paths as P  # noqa: E402
import mh_pictures as MP  # noqa: E402

LUMENS = (10.0, 12.0, 15.0, 20.0, 25.0, 30.0, 40.0)
SYNTH = J / "work" / "synth"
CLASSES = ((0.0, 18.0), (18.0, 22.0), (22.0, 26.0), (26.0, 30.0), (30.0, 36.0), (36.0, 1e9))
CLASS_NAMES = ("under 18", "18 to 22", "22 to 26", "26 to 30", "30 to 36", "36 and more")


def synth_module():
    spokes = P.colleague("spokes")  # so that the verification's module finds the colleague's spokes already loaded
    mycount = P.colleague("mycount")
    sys.path.insert(0, str(P.OCTA / "round2" / "judging" / "render"))
    spec = importlib.util.spec_from_file_location("synth_lumens", P.VERIFY_CODE / "synth_lumens.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["synth_lumens"] = module
    spec.loader.exec_module(module)
    module.LUMENS = LUMENS
    return module, spokes, mycount


def synth(scenes: list[int]) -> None:
    import pandas as pd

    sl, spokes, mycount = synth_module()
    cmx, rd = P.colleague("chainm"), P.colleague("realdata")
    SYNTH.mkdir(parents=True, exist_ok=True)
    for scene_id in scenes:
        nodes, segments, meta, layers, vessels = sl.network(scene_id, 160.0, anchors=True)
        prefix = SYNTH / f"net_scene{scene_id}"
        segments = segments.assign(role=np.where(segments["kind"].to_numpy() == 3, 1, 0).astype(np.int8), flow=np.nan)
        meta = dict(meta, roles=["drawn vessel", "capillary"], anat={"fovea": [0.0, 0.0], "eye": {"caliber": 1.0, "vein_to_artery": 1.0}})
        nodes.to_parquet(f"{prefix}_nodes.parquet")
        segments.to_parquet(f"{prefix}_segments.parquet")
        Path(f"{prefix}.json").write_text(json.dumps(meta))
        np.savez_compressed(f"{prefix}_layers.npz", **layers)
        for device in MP.DEVICES:
            stem = f"chain_scene{scene_id}__{device}"
            if (SYNTH / f"{stem}.json").exists():
                continue
            scene = cmx.Scene(prefix.name, device, prefix.parent)
            scene.set_vessels(MP.no_vessels(len(segments)))
            scene.set_drawn(None)
            pics, _ = scene.acquire(7000 + scene_id, trains=False, looks="height", family="estimator", speckle_cv=MP.CV4[device])
            img = np.asarray(pics["superficial"])
            Image.fromarray(img).save(SYNTH / f"{stem}.png")
            um = rd.UM[device]
            pitch_mm = um / 1000.0
            valid = rd.valid_mask(device, img.shape)
            res = spokes.measure(img.astype(float), um, valid)
            mine = mycount.measure(img.astype(float), um, valid)
            v_plateau = res["picture"]["V"]
            centre = np.array([(res["picture"]["centre_used_col"] + 0.5) * pitch_mm - 1.5, 1.5 - (res["picture"]["centre_used_row"] + 0.5) * pitch_mm])
            centre_mine = np.array([(mine["picture"]["centre_col"] + 0.5) * pitch_mm - 1.5, 1.5 - (mine["picture"]["centre_row"] + 0.5) * pitch_mm])
            rows = []
            for j, v in enumerate(vessels):
                for radius in (0.60, 0.80, 1.00, 1.20):
                    point = sl.crossing_point(v, centre, radius)
                    if point is None:
                        continue
                    entry = {"vessel": j, "lumen_um": v["lumen_um"], "kind": v["kind"], "radius_mm": radius}
                    col, row = (point[0] + 1.5) / pitch_mm - 0.5, (1.5 - point[1]) / pitch_mm - 0.5
                    best, hit = 25.0, None
                    for c in res["crossings"]:
                        if c["radius_mm"] == radius:
                            d = float(np.hypot(c["row"] - row, c["col"] - col)) * um
                            if d < best:
                                best, hit = d, c
                    entry["found"] = hit is not None
                    if hit is not None:
                        for key in ("brightness", "width_um", "stands_out", "z_brightness", "z_width", "length_over_chord", "rms_um", "angle_deg", "bed_brightness", "bed_brightness_sd", "bed_width_um"):
                            entry[key] = hit[key]
                        entry["spoke"] = bool(spokes.is_spoke(hit))
                    offs, prof = sl.direct_profile(img, pitch_mm, point, v["dir"])
                    top, base, width = sl.fwhm(offs, prof)
                    entry.update({"direct_top_over_V": top / v_plateau, "direct_base_over_V": base / v_plateau, "direct_fwhm_um": width, "direct_top_over_p99": top / float(np.percentile(img, 99))})
                    pm = sl.crossing_point(v, centre_mine, radius)
                    if pm is not None:
                        colm, rowm = (pm[0] + 1.5) / pitch_mm - 0.5, (1.5 - pm[1]) / pitch_mm - 0.5
                        bestm, hitm = 25.0, None
                        for c in mine["crossings"]:
                            if c["radius_mm"] == radius:
                                d = float(np.hypot(c["row"] - rowm, c["col"] - colm)) * um
                                if d < bestm:
                                    bestm, hitm = d, c
                        if hitm is not None:
                            entry.update({"mine_persistence": hitm["persistence"], "mine_width_um": hitm["width_um"], "mine_rms_um": hitm["rms_um"]})
                    rows.append(entry)
            bed = [c for c in res["crossings"] if not c.get("stands_out")]
            record = {"scene": scene_id, "device": device, "form": "VL", "cv": MP.CV4[device], "V": v_plateau, "p99": float(np.percentile(img, 99)), "capillary_length_mm_per_mm2": meta["capillary_length_mm_per_mm2_in_field"],
                      "bed_brightness_median": float(np.median([c["brightness"] for c in bed])), "bed_width_median_um": float(np.median([c["width_um"] for c in bed])),
                      "mine_bed_persistence": mine["picture"]["bed_persistence"], "vessels": rows}  # fmt: skip
            (SYNTH / f"{stem}.json").write_text(json.dumps(record, default=float) + "\n")
            print(stem, "bed", round(record["bed_brightness_median"], 3), "V", v_plateau, "found", np.mean([r["found"] for r in rows]), flush=True)
            del scene
        for suffix in ("_nodes.parquet", "_segments.parquet", ".json", "_layers.npz"):
            Path(f"{prefix}{suffix}").unlink()


def med(values, digits=2):
    v = np.array([x for x in values if x is not None and np.isfinite(x)], float)
    return None if len(v) == 0 else round(float(np.median(v)), digits)


def table() -> None:
    out: dict = {}
    for device in MP.DEVICES:
        records = [json.loads(p.read_text()) for p in sorted(SYNTH.glob(f"chain_scene*__{device}.json"))]
        rows = [v for r in records for v in r["vessels"]]
        block = {"scenes": len(records), "bed_brightness (spokes.py, over V)": med([r["bed_brightness_median"] for r in records], 3), "bed_width_um": med([r["bed_width_median_um"] for r in records], 1),
                 "bed persistence (mycount, over the 99th percentile)": med([r["mine_bed_persistence"] for r in records], 3), "lumens": {}}  # fmt: skip
        for lumen in LUMENS:
            g = [v for v in rows if v["lumen_um"] == lumen]
            f = [v for v in g if v["found"]]
            block["lumens"][f"{lumen:g}"] = {
                "n": len(g), "found": round(float(np.mean([v["found"] for v in g])), 2), "brightness over V (spokes.py)": med([v["brightness"] for v in f]), "apparent width um (spokes.py)": med([v["width_um"] for v in f], 1),
                "stands out": round(float(np.mean([bool(v.get("stands_out")) for v in g])), 2), "spoke": round(float(np.mean([bool(v.get("spoke")) for v in g])), 2),
                "top over V, read at the known place": med([v["direct_top_over_V"] for v in g]), "full width at half height um, at the known place": med([v["direct_fwhm_um"] for v in g], 1),
                "persistence over the 99th percentile (mycount)": med([v.get("mine_persistence") for v in g]), "width um (mycount)": med([v.get("mine_width_um") for v in g], 1),
                "artery / vein brightness": [med([v["brightness"] for v in f if v["kind"] == 1]), med([v["brightness"] for v in f if v["kind"] == 2])],
            }  # fmt: skip
        out[device] = block
    # beside it: the judging renderer on the same kind of scene (the thin-twigs verification's record)
    theirs = json.loads((P.OCTA / "twigs" / "verify" / "work" / "synth_tables_a160.json").read_text())
    out["the judging renderer (twigs/verify/work/synth_tables_a160.json)"] = {d: {k: {"brightness over V (spokes.py)": v["his_brightness"], "apparent width um (spokes.py)": v["his_width_um"], "stands out": v["stands_out"], "persistence (mycount)": v["mine_persistence"]} for k, v in block.items()} for d, block in theirs.items()}
    (J / "out" / "instrument_synth.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


def by_class(crossings: list[dict], pictures: int, radius: float) -> dict:
    """Crossings of one circle over several pictures, by class of apparent width: per picture, and what they are like."""
    here = [c for c in crossings if abs(c["radius_mm"] - radius) < 1e-6 and np.isfinite(c.get("width_um", np.nan))]
    out = {}
    for (lo, hi), name in zip(CLASSES, CLASS_NAMES):
        g = [c for c in here if lo <= c["width_um"] < hi]
        s = [c for c in g if c.get("stands_out")]
        straight = [c for c in g if np.isfinite(c["length_over_chord"]) and c["length_over_chord"] <= 1.03]
        spoke = [c for c in straight if np.isfinite(c["angle_deg"]) and c["angle_deg"] <= 20.0]
        out[name] = {"per picture": round(len(g) / pictures, 2), "that stand out, per picture": round(len(s) / pictures, 2), "brightness over V, median": med([c["brightness"] for c in g]),
                     "brightness of those that stand out": med([c["brightness"] for c in s]), "share straight": round(len(straight) / max(len(g), 1), 2), "spokes per picture": round(len(spoke) / pictures, 2),
                     "rms from a line um, median": med([c["rms_um"] for c in g], 1)}  # fmt: skip
    out["all"] = {"per picture": round(len(here) / pictures, 2), "bed brightness, median": med([c["bed_brightness"] for c in here]), "bed width um, median": med([c["bed_width_um"] for c in here], 1)}
    return out


def real() -> None:
    records = json.loads(P.REAL_SPOKES.read_text())
    out = {}
    for device, label in (("angiovue_3mm", "ROSE-1 training (30; numbers only)"), ("triton_3mm", "OCTAGON (36)")):
        eyes = records[device]
        if device == "angiovue_3mm":
            eyes = {k: v for k, v in eyes.items() if k.startswith("rose1_training_")}
        full = {r: [e for e in eyes.values() if e["circles"][f"{r:.2f}"]["counted"] and e["circles"][f"{r:.2f}"]["share_of_circle"] >= 0.999] for r in (1.0, 1.2)}
        out[device] = {"set": label, "pictures": len(eyes)}
        for r in (1.0, 1.2):
            out[device][f"{r:.1f} mm circle (pictures that hold the whole circle: {len(full[r])})"] = by_class([c for e in full[r] for c in e["crossings"]], max(len(full[r]), 1), r)
    (J / "out" / "widths_real.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


def rendered(names: list[str]) -> None:
    spokes, rd = P.colleague("spokes"), P.colleague("realdata")
    path = J / "out" / "widths_rendered.json"
    out = json.loads(path.read_text()) if path.exists() else {}
    cvb = {"angiovue_3mm": "cv0.6__b0.32", "triton_3mm": "cv0.35__b0.5"}
    for name in names:
        design, seed = name.split("_")
        for device in MP.DEVICES:
            key = f"{name} {device}"
            png = J / "out" / "pictures" / f"{design}_eye{seed}__as_it_is__{device}__VL__{cvb[device]}__s1.png"
            if key in out or not png.exists():
                continue
            img = np.asarray(Image.open(png), float)
            res = spokes.plain(spokes.measure(img, rd.UM[device], rd.valid_mask(device, img.shape)))
            out[key] = {"crossings": [{k: c[k] for k in ("radius_mm", "brightness", "width_um", "length_over_chord", "rms_um", "angle_deg", "stands_out", "bed_brightness", "bed_width_um", "bed_brightness_sd", "bed_width_sd_um", "z_brightness", "z_width", "excess")} for c in res["crossings"] if c["radius_mm"] in (1.0, 1.2)],
                        "share_of_circle": {r: res["circles"][r]["share_of_circle"] for r in ("1.00", "1.20")}}  # fmt: skip
    path.write_text(json.dumps(out) + "\n")
    summary = {}
    for design in ("spec", "dissolve", "branches"):
        for device in MP.DEVICES:
            keys = [k for k in out if k.startswith(design + "_") and k.endswith(device)]
            if keys:
                summary[f"{design} {device} ({len(keys)} eyes)"] = {f"{r:.1f} mm circle": by_class([c for k in keys for c in out[k]["crossings"]], len(keys), r) for r in (1.0, 1.2)}
    # what if the instrument drew the thin vessels dimmer? the crossings that stand out and look under 26 um wide, made
    # dimmer by a step of the plateau, the beds left as they are (a counterfactual on the records, no new picture)
    for design in ("spec", "dissolve", "branches"):
        for device in MP.DEVICES:
            keys = [k for k in out if k.startswith(design + "_") and k.endswith(device)]
            if not keys:
                continue
            block = {}
            for r in (1.0, 1.2):
                row = {}
                for step in (0.0, 0.05, 0.07, 0.10, 0.15, 0.20):
                    left = 0
                    for k in keys:
                        for c in out[k]["crossings"]:
                            if abs(c["radius_mm"] - r) > 1e-6 or not c["stands_out"]:
                                continue
                            if c["width_um"] >= 26.0:
                                left += 1
                                continue
                            zb = c["z_brightness"] - step / max(c["bed_brightness_sd"], 1e-9)
                            left += (max(zb, 0.0) + max(c["z_width"], 0.0)) >= 4.0
                    row[f"{step:.2f} V dimmer"] = round(left / len(keys), 2)
                block[f"{r:.1f} mm circle: vessels that stand out"] = row
            summary[f"{design} {device} ({len(keys)} eyes)"]["thin ones drawn dimmer"] = block
    (J / "out" / "widths_rendered_summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "synth":
        synth([int(s) for s in sys.argv[2:]])
    elif what == "table":
        table()
    elif what == "real":
        real()
    else:
        rendered(sys.argv[2:])
