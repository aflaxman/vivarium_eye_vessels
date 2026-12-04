"""Verification, part 1: real and rendered pictures measured by two counters,

  mine         mycount.measure (absolute thresholds T on the persistence brightness; no bed statistics), and
  colleague's  spokes.measure, with its threshold EXCESS at 3, 4 (his), 5 and 6,

one record per picture in verify/work/measured.jsonl (resumable: a picture that has a record is skipped).

    /opt/vev/bin/python -I verify/code/measure_pictures.py [SET ...]

-I because real exports are opened (read with Pillow only; nothing is executed from them). Sets:
  real_triton   OCTAGON, 36 healthy eyes, superficial and deep slab
  real_plex     AROMA, scans graded Good, every third (37), superficial
  real_angiovue ROSE-1, the 30 pictures of the TRAINING folder, superficial; numbers only: no place of any
                crossing and no file name is kept
  colleague     his stored renders (work/renders): eyes 6001 to 6004, lobules and fitted, both devices,
                rules T0, T1, T6+T3, T6+T3@20, T1+T6+T3@20, superficial; deep where stored
  mine          my renders (verify/work/renders)
  tiles         the 32 tiles of the panel (group from the key)
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent.parent
TWIGS = HERE.parent
OCTA = TWIGS.parent
sys.path.insert(0, str(HERE / "code"))
sys.path.insert(0, str(TWIGS / "code"))
import mycount as M  # noqa: E402
import spokes  # noqa: E402  (puts the judge's measure_code on the path)
import realdata as rd  # noqa: E402

OUT = HERE / "work" / "measured.jsonl"
EXCESS = (3.0, 4.0, 5.0, 6.0)
UM = {"triton_3mm": 3000.0 / 320, "angiovue_3mm": 3000.0 / 304, "plex_3mm": 10.0}
RULES = ("T0", "T1", "T6+T3", "T6+T3@20", "T1+T6+T3@20", "T6@20", "T6+T3@23.5")


def read(path: Path) -> np.ndarray:
    im = Image.open(path)
    if im.mode != "L":
        im = im.convert("RGB").convert("L")
    return np.asarray(im).astype(float)


def both(img: np.ndarray, um: float, valid: np.ndarray, centre=None, places: bool = True) -> dict:
    """Both counters on one picture. `centre` (row, col): used by both instead of their own (deep slabs)."""
    mine = M.measure(img, um, valid, centre=centre)
    theirs = spokes.measure(img, um, valid, centre=centre)
    out = {"mine": {"picture": mine["picture"], "counts_T": M.counts(mine), "counts_contrast": M.counts(mine, thresholds=(0.2, 0.3, 0.4, 0.5, 0.6), key="contrast")}}
    out["mine"]["spokes_all"] = {f"{r:.2f}": (sum(M.is_spoke(c) for c in mine["crossings"] if c["radius_mm"] == r) / mine["picture"]["share_of_circle"][f"{r:.2f}"] if mine["picture"]["share_of_circle"].get(f"{r:.2f}", 0) >= 0.5 else float("nan")) for r in M.RADII_MM}
    keep = ("radius_mm", "peak", "persistence", "contrast", "width_um", "top", "base", "length_over_chord", "rms_um", "angle_to_radius_deg", "direction_deg", "followed") + (("row", "col") if places else ())
    out["mine"]["crossings"] = [{k: c[k] for k in keep} for c in mine["crossings"]]
    pic = theirs["picture"]
    out["theirs"] = {"picture": {k: pic[k] for k in ("V", "V_from_wide_vessels", "zone_ok", "zone_area_mm2", "centre_used_row", "centre_used_col")}, "by_excess": {}}
    shares = {r: theirs["circles"][r]["share_of_circle"] for r in theirs["circles"]}
    for excess in EXCESS:
        crossings = copy.deepcopy([{k: v for k, v in c.items() if k != "_course"} for c in theirs["crossings"]])
        spokes._against_the_bed(crossings, um, excess)
        block = {}
        for r in theirs["circles"]:
            s = spokes._summary([c for c in crossings if c["radius_mm"] == r], shares[r], r)
            block[f"{r:.2f}"] = {k: s[k] for k in ("crossings", "stand_out", "spokes_all_crossings", "spokes_standing_out", "stand_out_width_um_median", "stand_out_brightness_median", "stand_out_share_straight", "stand_out_length_over_chord_median", "stand_out_rms_um_median", "stand_out_share_within_20deg", "bed_brightness_median", "bed_brightness_sd_median", "bed_width_um_median", "bed_width_sd_um_median")}
        out["theirs"]["by_excess"][f"{excess:.0f}"] = block
        if excess == 4.0:
            keep_t = ("radius_mm", "brightness", "width_um", "stands_out", "z_brightness", "z_width", "excess", "length_over_chord", "rms_um", "angle_deg", "bed_brightness", "bed_brightness_sd") + (("row", "col") if places else ())
            out["theirs"]["crossings"] = [{k: c.get(k) for k in keep_t} for c in crossings]
    if not places:
        for k in ("centre_row", "centre_col", "zone_row", "zone_col"):
            out["mine"]["picture"].pop(k, None)
        for k in ("centre_used_row", "centre_used_col"):
            out["theirs"]["picture"].pop(k, None)
    return out


def jobs(sets: list[str]):
    """(key, set, attributes, path, device, slab, key of the superficial picture whose centre to use)"""
    if "real_triton" in sets:
        for item in rd.scans("triton_3mm"):
            yield f"real_triton|{item['key']}|superficial", "real_triton", {"eye": item["key"]}, item["slabs"]["superficial"], "triton_3mm", "superficial", None
            if "deep" in item["slabs"]:
                yield f"real_triton|{item['key']}|deep", "real_triton", {"eye": item["key"]}, item["slabs"]["deep"], "triton_3mm", "deep", f"real_triton|{item['key']}|superficial"
    if "real_plex" in sets:
        for item in rd.scans("plex_3mm", quality=("Good",))[::3]:
            yield f"real_plex|{item['key']}|superficial", "real_plex", {"eye": item["key"]}, item["slabs"]["superficial"], "plex_3mm", "superficial", None
    if "real_angiovue" in sets:
        scans = [s for s in rd.scans("angiovue_3mm") if s["key"].startswith("train_")]
        assert len(scans) == 30 and all("/train/" in str(s["slabs"]["superficial"]) for s in scans)
        for k, item in enumerate(scans):
            yield f"real_angiovue|rose1_training_{k:02d}|superficial", "real_angiovue", {"eye": f"rose1_training_{k:02d}"}, item["slabs"]["superficial"], "angiovue_3mm", "superficial", None
    for name, root in (("colleague", TWIGS / "work" / "renders"), ("mine", HERE / "work" / "renders")):
        if name not in sets:
            continue
        for path in sorted(root.glob("*/*/eye*__loss.png")):
            design, device = path.parts[-3], path.parts[-2]
            eye, rule = path.stem.split("__")[0][3:], path.stem.split("__")[1]
            if rule not in RULES:
                continue
            base = f"{name}|{design}|{device}|{eye}|{rule}"
            yield base + "|superficial", name, {"design": design, "eye": int(eye), "rule": rule}, path, device, "superficial", None
            deep = path.with_name(path.stem + "__deep.png")
            if deep.exists() and rule in ("T0", "T6+T3@20", "T1+T6+T3@20"):
                yield base + "|deep", name, {"design": design, "eye": int(eye), "rule": rule}, deep, device, "deep", base + "|superficial"
    if "tiles" in sets:
        key = json.loads((TWIGS / "key" / "key.json").read_text())["tiles"]
        for tile in sorted(key):
            yield f"tiles|{tile}|superficial", "tiles", {"tile": tile, "group": key[tile]["group"], "design": key[tile].get("design"), "eye": key[tile].get("seed")}, TWIGS / "tiles" / tile, "triton_3mm", "superficial", None


def main(sets: list[str]) -> None:
    done, centres = set(), {}
    if OUT.exists():
        for line in OUT.read_text().splitlines():
            rec = json.loads(line)
            done.add(rec["key"])
            if rec["slab"] == "superficial" and "centre_used_row" in rec["theirs"]["picture"]:
                centres[rec["key"]] = (rec["theirs"]["picture"]["centre_used_row"], rec["theirs"]["picture"]["centre_used_col"])
    count = 0
    with open(OUT, "a") as handle:
        for key, set_name, attrs, path, device, slab, centre_key in jobs(sets):
            if key in done:
                continue
            img = read(Path(path))
            um = UM[device]
            valid = rd.valid_mask(device, img.shape)
            centre = centres.get(centre_key) if centre_key else None
            if centre_key and centre is None:
                continue  # the superficial picture of the same eye comes first; without its centre the deep slab is left out
            places = set_name != "real_angiovue"
            try:
                rec = both(img, um, valid, centre=centre, places=places)
            except Exception as error:
                rec = {"error": f"{type(error).__name__}: {error}", "mine": {}, "theirs": {"picture": {}}}
            rec.update({"key": key, "set": set_name, "device": device, "slab": slab, "um": um, "pixels": list(img.shape), **attrs})
            if slab == "superficial" and places and "error" not in rec:
                centres[key] = (rec["theirs"]["picture"]["centre_used_row"], rec["theirs"]["picture"]["centre_used_col"])
            handle.write(json.dumps(rec, default=float) + "\n")
            handle.flush()
            count += 1
            if count % 20 == 0:
                print(count, key, flush=True)
    print("measured", count, "pictures of", sets, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or ["real_triton", "real_plex", "real_angiovue", "colleague", "mine", "tiles"])
