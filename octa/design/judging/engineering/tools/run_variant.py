"""Room for disease: build the 3 mm field at the fovea of eye 3011 with one change, through the
handle that each prototype offers for it, without editing a line of the prototype.

    python run_variant.py DESIGN VARIANT NAME

VARIANT
  faz        the avascular zone of the capillaries about a quarter wider (radius x 1.25)
  dropout    no capillaries of any bed in a disc of 0.3 mm radius at (0.9, 0.6)
  deep       the same disc, only the deep bed
  veins      every drawn vein 1.3 times as wide (a changed copy of the node table)
  twigs      a node table without the twigs thinner than 12 um (as if the engine drew fewer)

How the change is made (and so what the package would have to offer) is written into
<design>/logs/NAME.variant.json under "handle". The node table of the engine is never changed:
"veins" hands the prototype a copy.
"""

from __future__ import annotations

import json
import os
import pickle
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
SEED, CENTRE, SIDE = 3011, (0.0, 0.0), 3.0
LESION = (0.9, 0.6, 0.3)
FAZ_FACTOR = 1.25
VEIN_FACTOR = 1.3
TWIG_UM = 12.0


def in_lesion(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    return np.hypot(np.asarray(x) - LESION[0], np.asarray(y) - LESION[1]) < LESION[2]


def main() -> None:
    design, variant, name = sys.argv[1:4]
    sys.path.insert(0, str(HERE / design / "proto"))
    import interchange as ix

    prefix = HERE / design / "networks" / name
    with open(HERE / "eyes" / f"eye{SEED}_full.pkl", "rb") as handle:
        state, table = pickle.load(handle)
    if variant == "veins":
        table = table.copy()
        table.loc[table["vtype"] == 2, "radius"] *= VEIN_FACTOR
    if variant == "twigs":
        # the node table as the engine would give it if it drew no twig thinner than TWIG_UM: ends of
        # trees are taken away until none is thinner, and the rows are numbered anew
        attrs = dict(table.attrs)
        pruned = table.copy()
        while True:
            parent = pruned["parent"].to_numpy()
            has_child = np.isin(pruned.index.to_numpy(), parent[parent >= 0])
            thin_end = ~has_child & (parent >= 0) & (2000.0 * pruned["radius"].to_numpy() < TWIG_UM)
            if not thin_end.any():
                break
            pruned = pruned[~thin_end]
        number = dict(zip(pruned.index.to_numpy().tolist(), range(len(pruned))))
        pruned["parent"] = [number[p] if p >= 0 else -1 for p in pruned["parent"].to_numpy().tolist()]
        pruned.index = np.arange(len(pruned))
        pruned.attrs = attrs
        removed = len(table) - len(pruned)
        table = pruned
    beds_hit = {"dropout": ("rpc", "nfl", "svp", "icp", "dcp"), "deep": ("dcp",)}.get(variant, ())
    handle_used = ""
    start = time.time()

    if design == "mesh":
        import build
        import layers as layer_model

        if variant == "faz":
            base = layer_model.traits(SEED, state["anat"])["faz_radius_cap"] / float(state["anat"]["faz"]["radius"])
            layer_model.PARAMS["faz_scale"] = layer_model.PARAMS["faz_scale"] * FAZ_FACTOR
            layer_model.PARAMS["faz_scale_max"] = max(layer_model.PARAMS["faz_scale_max"], base * FAZ_FACTOR)
            handle_used = "layers.PARAMS['faz_scale'] (and 'faz_scale_max'), set in the module: make_network passes no layer parameters; the pit widens with the zone"
        if beds_hit:
            original = layer_model.Layers.bed_density

            def bed_density(self, bed, xy, thickness=None):
                value = original(self, bed, xy, thickness)
                xy = np.atleast_2d(np.asarray(xy, dtype=float))
                return np.where(in_lesion(xy[:, 0], xy[:, 1]) & (bed in beds_hit), 0.0, value)

            layer_model.Layers.bed_density = bed_density
            handle_used = "Layers.bed_density wrapped (density 0 in the disc): the generator turns tissue below min_density into void seeds, as it does for the avascular zone"
        if variant == "veins":
            handle_used = "a copy of the node table with wider veins, passed as eye=(state, table)"
        if variant == "twigs":
            handle_used = f"a copy of the node table without {removed} rows of twigs thinner than {TWIG_UM} um, passed as eye=(state, table)"
        nodes, segs, meta = build.make_network(SEED, CENTRE, SIDE, eye=(state, table))
        ix.save(prefix, nodes, segs, meta)
    elif design == "units":
        import assemble as A
        import layers as L
        import plan
        import tissue as T
        from beds import STREAMS

        plan.grown = lambda s: (state, table)
        plan.eye_plan.cache_clear()
        if variant == "faz":
            # the zone is the contour on which the inner retina has the critical thickness of the eye:
            # find the critical thickness that makes its mean radius a quarter larger
            eye0 = L.eye_traits(SEED, state["anat"])
            theta = np.linspace(0, 2 * np.pi, 73)[:-1]
            r0 = L.zone_radius(theta, eye0, eye0["t_crit"], capped=False).mean()
            lo, hi = eye0["t_crit"], eye0["t_crit"] + 80.0
            for _ in range(30):
                mid = 0.5 * (lo + hi)
                if L.zone_radius(theta, eye0, mid, capped=False).mean() < FAZ_FACTOR * r0:
                    lo = mid
                else:
                    hi = mid
            shift = 0.5 * (lo + hi) - eye0["t_crit"]
            L.T_CRIT = L.T_CRIT + shift
            handle_used = f"layers.T_CRIT raised by {shift:.1f} um in the module (the trait t_crit has no parameter); layers and pit stay as they are; the zone is capped at 0.93 of the engine's zone"
        if beds_hit:
            original = T.candidates
            streams = {STREAMS[k] for k in beds_hit if k in STREAMS}

            def candidates(seed, stream, box, density):
                points, marks = original(seed, stream, box, density)
                if stream in streams:
                    keep = ~in_lesion(points[:, 0], points[:, 1])
                    points, marks = points[keep], marks[keep]
                return points, marks

            T.candidates = candidates
            handle_used = "tissue.candidates wrapped (no candidate point of the bed in the disc); the units, their arms and collecting venules are not asked"
        if variant == "veins":
            handle_used = "a copy of the node table with wider veins, by replacing plan.grown (eye_plan reads the eye from its cache)"
        if variant == "twigs":
            handle_used = f"a copy of the node table without {removed} rows of twigs thinner than {TWIG_UM} um, by replacing plan.grown"
        A.make(SEED, CENTRE, SIDE, 0.6, prefix=prefix)
    elif design == "growth":
        import beds

        layer_params = None
        Field = beds.Field
        if variant == "faz":
            layer_params = {"zone_ratio": beds.Layers(state["anat"], SEED).p["zone_ratio"] * FAZ_FACTOR}
            handle_used = "layer_params={'zone_ratio': ...} of Field (capped at 0.93 of the engine's zone); the pit follows the outline"
        if beds_hit:

            class Field(beds.Field):  # type: ignore[no-redef]
                def target(self, bed, xy, sheet=0, zone=True):
                    value = super().target(bed, xy, sheet, zone)
                    if zone and bed in beds_hit:
                        value = np.where(in_lesion(xy[:, 0], xy[:, 1]), 0.0, value)
                    return value

            handle_used = "Field.target overridden in a subclass (target 0 in the disc where the zone counts): cells of the plexus there are left unsupplied, as in the avascular zone"
        if variant == "veins":
            handle_used = "a copy of the node table with wider veins, passed to Field(state, table, ...)"
        if variant == "twigs":
            handle_used = f"a copy of the node table without {removed} rows of twigs thinner than {TWIG_UM} um, passed to Field(state, table, ...)"
        nodes, segs, meta = Field(state, table, SEED, CENTRE, SIDE, layer_params=layer_params).build()
        ix.save(prefix, nodes, segs, meta)
    else:
        raise SystemExit(design)
    record = dict(design=design, variant=variant, name=name, handle=handle_used, seconds=round(time.time() - start, 1), load=list(os.getloadavg()),
                  lesion=list(LESION), faz_factor=FAZ_FACTOR, vein_factor=VEIN_FACTOR)
    (HERE / design / "logs" / f"{name}.variant.json").write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps(record))


if __name__ == "__main__":
    main()
