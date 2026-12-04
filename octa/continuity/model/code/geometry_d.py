"""Mechanism d: which share of the free ends of a superficial slab picture lies where a vessel leaves the slab.

    python geometry_d.py DEVICE NET VARIANT [VARIANT ...]     -> lines in out/geometry_d.jsonl

From the network and its layer file: the places where the axis of a vessel that is not a drawn vessel goes
through the lower bound of the superficial slab (the cut of the preset). From the picture (seed 1): the
free ends of the colleague's line set at 0.3 and 0.4 W and of the tracer's drawing (0.25 W). Reported: the
share of the free ends with such a place within 30 um, beside the same share for all pixels of the line set
(chance); places per mm2 beside free ends per mm2.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.interpolate import RegularGridInterpolator

HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code"))
import chainm as cmx  # noqa: E402
import cont_measures as cm  # noqa: E402
import pictures as pc  # noqa: E402
import tracer as tr  # noqa: E402


def main() -> None:
    device, net, variants = sys.argv[1], sys.argv[2], sys.argv[3:]
    nodes, seg, meta, layers = cmx.load_net(net, HERE / "work" / "nets")
    dev = cmx.ch.DEVICES[device]
    um = pc.rd.UM[device]
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    xyz = nodes[["x", "y", "depth"]].to_numpy(float)

    def cut_at(xy):
        if device.startswith("plex"):
            f = RegularGridInterpolator((layers["y"], layers["x"]), layers["z_rpe"].astype(float), bounds_error=False, fill_value=None)
            bm = f(xy[:, [1, 0]])
            rpe = bm - 0.25e-3 * (80.0 + 9.0 * np.exp(-((np.hypot(xy[:, 0], xy[:, 1]) / 0.5) ** 2)))
            return 0.7 * (rpe - 0.110)
        f = RegularGridInterpolator((layers["y"], layers["x"]), layers["z_ipl_inl"].astype(float), bounds_error=False, fill_value=None)
        return f(xy[:, [1, 0]]) - 0.009

    da, db = xyz[a, 2] - cut_at(xyz[a, :2]), xyz[b, 2] - cut_at(xyz[b, :2])
    crossing = (da * db < 0) & (seg["role"].to_numpy() != 0)
    t = da[crossing] / (da[crossing] - db[crossing])
    at = xyz[a[crossing], :2] + t[:, None] * (xyz[b[crossing], :2] - xyz[a[crossing], :2])
    P, half = dev.pixels, dev.field_mm / 2
    col = (at[:, 0] + half) * 1000.0 / dev.pitch_um - 0.5
    row = (half - at[:, 1]) * 1000.0 / dev.pitch_um - 0.5
    ok = (row >= 0) & (row <= P - 1) & (col >= 0) & (col <= P - 1)
    places = np.zeros((P, P), bool)
    places[np.round(row[ok]).astype(int), np.round(col[ok]).astype(int)] = True
    near = ndi.distance_transform_edt(~places) * um <= 30.0
    for variant in variants:
        folder = HERE / "work" / "renders" / device / variant
        img = np.asarray(Image.open(folder / f"{net}__s1__superficial.png").convert("L"), float)
        reg = pc.regions(img, um, device)
        ring = reg["ring"]
        w = cm.white(img)
        c = cm.crests(img, um, ring, w)
        entry = {"device": device, "net": net, "variant": variant, "design": net.split("_")[0], "places_per_mm2_in_the_ring": float((places & ring).sum() / (ring.sum() * um * um * 1e-6)), "share_of_the_ring_within_30um_of_a_place": float(near[ring].mean())}
        sets = {f"{cut:g}": cm.line_set(c, cut * w, ring, um).get("_set") for cut in (0.3, 0.4)}
        sets["tracer"] = cm.set_measures(tr.trace(img, um, region=reg["valid"]), ring, um).get("_set")
        for name, st in sets.items():
            if st is None:
                continue
            end = (st["degree"] <= 1) & st["inside"]
            line = st["inside"]
            entry[name] = {"free_ends_per_mm2": float(end.sum() / (ring.sum() * um * um * 1e-6)), "ends_near_a_place": float(near[st["rows"][end], st["cols"][end]].mean()) if end.any() else None,
                           "line_pixels_near_a_place": float(near[st["rows"][line], st["cols"][line]].mean()) if line.any() else None}
        with (HERE / "out" / "geometry_d.jsonl").open("a") as handle:
            handle.write(json.dumps(entry, default=float) + "\n")
        print(json.dumps(entry, default=float)[:600])


if __name__ == "__main__":
    main()
