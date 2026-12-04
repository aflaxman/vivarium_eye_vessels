"""Regions of round 3's networks (eyes 6001 to 6004) through the fitted instrument: as they are, without the
bed of the nerve fibre layer, with the superficial bed thinned, and with other borders of the slab.

    run.sh run_networks.py PHASE [eyes=6001,6002,6003,6004]     -> out/networks.jsonl (finished rows are skipped)

PHASE 1: as_is, no_nfl, thin30, thin25, thin20          PHASE 2: thin30/25/20/15/10 without the nerve-fibre bed, thin15 and thin10 with it
PHASE 3: the network as it is under two other lower borders of the superficial slab (62 um: half the bed; 130 um:
         with the intermediate bed)
PHASE 4: as built, thinned to 25 and to 20 under the export's floor without its growth with the tissue

Regions: four of 91 x 91 pixels per eye, as large as Giarratano's, their centres 0.95 mm from the fovea of the eye
(superior, inferior, nasal, temporal), so that each reaches from 0.50 to 1.40 mm along its axis: the four places
beside a central region of the same size. A region is rendered as a field of its own of 91 x 91 A-scans of the
device's pitch (the tool's region device), from every piece of the network that reaches into it or into the margin
of 8 A-scans round it, with the bed-coded depths of the whole network; a whole 3 mm field took 58 s under the
load of the night and a region takes a tenth. out/networks_whole_field_6001.jsonl holds the four regions of eye
6001 cut from the picture of the whole field, for comparison.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import content as K  # noqa: E402
import thin as T  # noqa: E402

R, F = K.R, K.F
NETS = K.FORMS_DIR.parent / "round3" / "combined" / "networks"
PATH = K.OUT / "networks.jsonl"
OFFSET_MM = 0.95
PLACES = {"superior": (0.0, OFFSET_MM), "inferior": (0.0, -OFFSET_MM), "nasal": (OFFSET_MM, 0.0), "temporal": (-OFFSET_MM, 0.0)}  # x towards the disc, y superior (the node table's frame)
PHASES = {
    "test": [("as_is", None, True, None)],
    "1": [("as_is", None, True, None), ("no_nfl", None, False, None), ("thin30", 30.0, True, None), ("thin25", 25.0, True, None), ("thin20", 20.0, True, None)],
    "2": [("thin30_no_nfl", 30.0, False, None), ("thin25_no_nfl", 25.0, False, None), ("thin20_no_nfl", 20.0, False, None), ("thin15_no_nfl", 15.0, False, None), ("thin10_no_nfl", 10.0, False, None),
          ("thin15", 15.0, True, None), ("thin10", 10.0, True, None)],
    "3": [("as_is_slab62", None, True, 62.0), ("as_is_slab130", None, True, 130.0)],
    "4": [("as_is@flat", None, True, None), ("thin25@flat", 25.0, True, None), ("thin20@flat", 20.0, True, None)],  # the export's floor without its growth with the tissue (scale_per_um 0)
}


def region_geometry(net, za: np.ndarray, zb: np.ndarray, centre: tuple, dev) -> tuple:
    """The pieces of the network on the fine grid of a region device centred at `centre` (mm): the lines of
    forms.network_geometry with the centre and the bed-coded depths given."""
    nodes, segments = net.nodes, net.segments
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    f_um = dev.fine_um
    n = dev.pixels * F.FINE + 2 * F.MARGIN
    half = dev.field_mm / 2.0
    ax, bx = (x[a] - centre[0] + half) * 1000.0 / f_um + F.MARGIN, (x[b] - centre[0] + half) * 1000.0 / f_um + F.MARGIN
    ay, by = (half - (y[a] - centre[1])) * 1000.0 / f_um + F.MARGIN, (half - (y[b] - centre[1])) * 1000.0 / f_um + F.MARGIN
    radius_um = segments["radius"].to_numpy(float) * 1000.0
    r_fine = radius_um / f_um
    near = (np.maximum(ax, bx) + r_fine + 2 > 0) & (np.minimum(ax, bx) - r_fine - 2 < n) & (np.maximum(ay, by) + r_fine + 2 > 0) & (np.minimum(ay, by) - r_fine - 2 < n)
    near &= np.isfinite(ax + ay + bx + by + za + zb)
    i = np.nonzero(near)[0]
    return ax[i], ay[i], za[i], bx[i], by[i], zb[i], radius_um[i]


def content_of(net, za: np.ndarray, zb: np.ndarray, centre: tuple, side_mm: float, slab: tuple) -> dict:
    """What the network holds in a region: projected length per area (mm/mm2) of the pieces whose middle lies
    in the region and in the slab (bed-coded depth), by what they are."""
    g = T.bed_lengths(net, R)
    zm = 0.5 * (za + zb)
    inslab = (zm >= slab[0]) & (zm < slab[1])
    seg = net.segments
    bed, kind, role = seg["bed"].to_numpy(), seg["kind"].to_numpy(), seg["role"].to_numpy()
    drawn = role == net.meta["roles"].index("drawn vessel")
    cap = kind == 3
    groups = {"all": inslab, "superficial_capillaries": inslab & (bed == 1) & cap, "nerve_fibre_capillaries": inslab & (bed == 0) & cap, "drawn_vessels": inslab & drawn,
              "other": inslab & ~((bed == 1) & cap) & ~((bed == 0) & cap) & ~drawn}  # fmt: skip
    inside = (np.abs(g["mx"] - centre[0]) <= side_mm / 2.0) & (np.abs(g["my"] - centre[1]) <= side_mm / 2.0)
    area = side_mm**2
    out = {k: float(g["flat"][inside & m].sum() / area) for k, m in groups.items()}
    out["superficial_capillaries_3d"] = float(g["full"][inside & groups["superficial_capillaries"]].sum() / area)
    out["all_3d"] = float(g["full"][inside & inslab].sum() / area)
    lum = 2000.0 * seg["radius"].to_numpy(float)[inside & groups["superficial_capillaries"]]
    out["superficial_capillary_lumen_um"] = float(np.median(lum)) if len(lum) else None
    return out


def main() -> None:
    from dataclasses import replace

    phase = sys.argv[1]
    opts = dict(a.split("=") for a in sys.argv[2:])
    eyes = opts.get("eyes", "6001,6002,6003,6004").split(",")
    instruments = opts.get("instruments", "|".join(K.INSTRUMENT)).split("|")
    done = {(r["eye"], r["variant"], r["instrument"], r["place"]) for r in (json.loads(l) for l in PATH.read_text().splitlines())} if PATH.exists() else set()
    start = time.time()
    with PATH.open("a") as handle:
        for eye in eyes:
            base = R.load_network(str(NETS / f"eye{eye}_3mm_fovea"))
            fovea = base.meta["anat"]["fovea"]
            for variant, target, nfl, bottom in PHASES[phase]:
                if all((eye, variant, i, place) in done for i in instruments for place in PLACES):
                    continue
                net, record = base, {}
                if target is not None:
                    net, record = T.thin_superficial(net, target, int(eye), R)
                if not nfl:
                    net = R.apply_switches(net, nerve_fibre_bed=False)
                dev = R.device(K.DEVICE)
                if bottom is not None:
                    dev = replace(dev, slabs={"superficial": (-10.0, bottom), "deep": (bottom, 190.0), "all": (-10.0, 190.0)})
                dev = F.region_device(dev, 91)
                za, zb, _ = R.bed_code(net.nodes, net.segments)
                helds = []
                for k, (place, (dx, dy)) in enumerate(PLACES.items()):
                    centre = (fovea[0] + dx, fovea[1] + dy)
                    held = content_of(net, za, zb, centre, dev.field_mm, dev.slabs["superficial"])
                    helds.append(held)
                    thickness, _ = R._zone_thickness(net, dev, centre)
                    scene = F.build_scene(dev, region_geometry(net, za, zb, centre, dev), R.Z0_UM, R.CELLS, dev.slabs["superficial"], thickness["inner"], K.RULES, False, f"eye{eye} {place}")
                    for inst in instruments:
                        if (eye, variant, inst, place) in done:
                            continue
                        seed = 3000 + int(eye) + 10 * k
                        img = K.shoot(scene, inst, seed, "flat" if variant.endswith("@flat") else "export")
                        row = {"eye": eye, "variant": variant, "instrument": inst, "place": place, "seed": seed, "centre_mm": list(centre), "slab_bottom_um": dev.slabs["superficial"][1], "held": held,
                               "thinning": record, "noise_zone_um": float(np.mean(thickness["inner"])), **K.measure(img, K.UM, None)}  # fmt: skip
                        handle.write(json.dumps(row, default=float) + "\n")
                    del scene
                handle.flush()
                print(f"phase {phase} eye {eye} {variant}: done at {time.time() - start:.0f} s; held (mean of 4) {np.mean([h['all'] for h in helds]):.1f} mm/mm2, "
                      f"superficial capillaries {np.mean([h['superficial_capillaries'] for h in helds]):.1f} flat / {np.mean([h['superficial_capillaries_3d'] for h in helds]):.1f} 3-D; "
                      f"thinning {json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in record.items()})}", flush=True)  # fmt: skip


if __name__ == "__main__":
    main()
