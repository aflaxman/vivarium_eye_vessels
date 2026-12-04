"""The nerve fibre bed about the nerve head of one network (a field that holds the disc), by the judge of this stage.

    PROTO=nfl jrun.sh jm_head.py PREFIX OUT.json

- length per area of the bed (label 0) on the head (0.55 to 1.0 disc radii from its centre) and in bands beyond the disc
  margin (0 to 0.25, 0.25 to 0.75, 0.75 to 1.25 mm), beside what rule 2.2 asks there (the judge's own writing of 2.1 and
  2.2 in jm_expect.py, with the traits of the prototype's eye);
- spacing as Yu 2015 measures it (a line across the capillaries on the projection of the whole layer: its length over
  the number of capillaries it crosses): on circles 0.25, 0.5, 0.75 and 1.0 mm beyond the disc margin, the circumference
  over the number of pieces of the bed that cross the circle; all round and for the six sectors of 60 degrees;
- from the description of the network: what the builder's code recorded of places, ties and the removal on the head;
- ties (pieces of roles 1 and 2 with bed label 4 that hang on the bed): number, length;
- tips of drawn vessels on the head with nothing at them.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

import jm_bed as B
import jm_expect as E
import grow
import layers as L


def main() -> None:
    prefix, out_path = sys.argv[1], Path(sys.argv[2])
    net = B.load(prefix)
    meta = net["meta"]
    seed = int(meta["seed"])
    state, _ = grow.grown(seed)
    eye = L.eye_traits(seed, state["anat"])
    disc, radius = np.asarray(eye["disc"], float), float(eye["disc_radius"])
    drawn = net["role"] == 0
    bed = (net["bed"] == 0) & ~drawn
    px, py, pl, _ = B.cut(net, bed)
    d = np.hypot(px - disc[0], py - disc[1])
    theta = np.linspace(-np.pi, np.pi, 2881)
    zone = (theta, L.zone_radius(theta, eye))
    g = np.arange(-2.3, 2.3, 0.01) + 0.005
    gx, gy = (v.ravel() for v in np.meshgrid(disc[0] + g, disc[1] + g))
    gd = np.hypot(gx - disc[0], gy - disc[1])
    target, _ = E.target_spec(gx, gy, eye, zone)
    bands = {"on the head, 0.55 to 1.0 disc radii": (0.55 * radius, radius), "0 to 0.25 mm beyond the margin": (radius, radius + 0.25),
             "0.25 to 0.75 mm beyond": (radius + 0.25, radius + 0.75), "0.75 to 1.25 mm beyond": (radius + 0.75, radius + 1.25)}
    out: dict = {"prefix": prefix, "seed": seed, "disc": disc.tolist(), "disc_radius": radius, "bands": {}}
    for name, (lo, hi) in bands.items():
        area = np.pi * (hi * hi - lo * lo)
        out["bands"][name] = {"bed_mm_per_mm2": float(pl[(d >= lo) & (d < hi)].sum() / area), "rule_2_2_mm_per_mm2": float(target[(gd >= lo) & (gd < hi)].mean())}
    # spacing on circles
    s = np.flatnonzero(bed)
    xa, ya, xb, yb = net["x"][net["a"][s]], net["y"][net["a"][s]], net["x"][net["b"][s]], net["y"][net["b"][s]]
    da, db = np.hypot(xa - disc[0], ya - disc[1]), np.hypot(xb - disc[0], yb - disc[1])
    ang = np.arctan2(0.5 * (ya + yb) - disc[1], 0.5 * (xa + xb) - disc[0])
    out["spacing_um"] = {}
    for beyond in (0.25, 0.5, 0.75, 1.0):
        r_ = radius + beyond
        cross = (da - r_) * (db - r_) < 0
        sectors = [int((cross & (ang >= lo) & (ang < lo + np.pi / 3)).sum()) for lo in np.arange(-np.pi, np.pi - 1e-9, np.pi / 3)]
        out["spacing_um"][f"{beyond} mm beyond the margin"] = {"all round": float(1e3 * 2 * np.pi * r_ / max(int(cross.sum()), 1)), "crossings": int(cross.sum()),
                                                                 "by sector of 60 degrees (from -180 degrees)": [round(1e3 * (np.pi / 3) * r_ / max(c, 1), 1) for c in sectors]}
    # ties and bare tips
    on_bed = np.zeros(len(net["x"]), bool)
    on_bed[net["a"][s]] = True
    on_bed[net["b"][s]] = True
    tie = (net["bed"] == 4) & np.isin(net["role"], (1, 2)) & ~drawn
    head_node = np.hypot(net["x"] - disc[0], net["y"] - disc[1]) <= radius
    tie_mid_on_head = tie & (np.hypot(0.5 * (net["x"][net["a"]] + net["x"][net["b"]]) - disc[0], 0.5 * (net["y"][net["a"]] + net["y"][net["b"]]) - disc[1]) <= radius + 0.3)
    tie_len = np.hypot(net["x"][net["a"]] - net["x"][net["b"]], net["y"][net["a"]] - net["y"][net["b"]])
    ends_on_bed = (on_bed[net["a"]] | on_bed[net["b"]]) & tie
    degree = np.bincount(np.r_[net["a"], net["b"]], minlength=len(net["x"]))
    drawn_degree = np.bincount(np.r_[net["a"][drawn], net["b"][drawn]], minlength=len(net["x"]))
    bare = (drawn_degree == 1) & (degree == 1)
    out["ties"] = {"pieces of arterial or venous ties (roles 1, 2; label 4) within 0.3 mm of the head": int(tie_mid_on_head.sum()), "their length (mm)": float(tie_len[tie_mid_on_head].sum()),
                   "tie pieces that end on a point of the bed (ties that reach the bed)": int(ends_on_bed.sum())}
    out["tips of drawn vessels with nothing at them: on the head; in what is saved"] = [int((bare & head_node).sum()), int(bare.sum())]
    rec = meta.get("growth", {}).get("nfl", {})
    out["builder's record"] = {"nerve_head": rec.get("nerve_head"), "removal on the head": rec.get("removal", {}).get("on_the_nerve_head"),
                               "left standing on no way in what is saved": rec.get("removal", {}).get("left_standing_on_no_way_in_what_is_saved"),
                               "the prototype's own removal, left standing in what is saved": meta.get("growth", {}).get("wiring", {}).get("left_standing_on_no_way_in_what_is_saved")}
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=1) + "\n")
    print(Path(prefix).name, {k: (round(v["bed_mm_per_mm2"], 1), round(v["rule_2_2_mm_per_mm2"], 1)) for k, v in out["bands"].items()},
          "spacing", [round(v["all round"], 1) for v in out["spacing_um"].values()], "removal share on head", (rec.get("removal", {}).get("on_the_nerve_head") or {}).get("share_taken_out"),
          "bare tips head/saved", out["tips of drawn vessels with nothing at them: on the head; in what is saved"])


if __name__ == "__main__":
    main()
