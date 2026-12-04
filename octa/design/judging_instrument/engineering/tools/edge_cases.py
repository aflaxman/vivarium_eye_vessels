"""What does a prototype do with input it was not written for? Raise, or go on without a word?

    python [-I -B] edge_cases.py PROTOTYPE OUT.json

A small acquisition (1 mm, 100 x 100 A-scans, made from the Triton 3 mm preset with the prototype's
own replace) on a part of units_fovea3, superficial and deep slab, with labels. One case at a time,
each inside try/except; the record says whether it raised (and what) or what came out.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for extra in (str(HERE), "/home/user/vivarium_eye_vessels/src"):
    if extra not in sys.path:
        sys.path.insert(0, extra)

import numpy as np  # noqa: E402

import eng_lib as el  # noqa: E402


def main() -> None:
    prototype, out_path = sys.argv[1], Path(sys.argv[2])
    network = "units_fovea3"
    nodes0, segments0, meta = el.load(network)
    layers = el.design_layers(network, meta)
    cx, cy = meta["field"]["centre"]
    centre0 = (cx + 0.8, cy + 0.5)
    a, b = segments0["a"].to_numpy(), segments0["b"].to_numpy()
    xm = 0.5 * (nodes0["x"].reindex(a).to_numpy(float) + nodes0["x"].reindex(b).to_numpy(float))
    ym = 0.5 * (nodes0["y"].reindex(a).to_numpy(float) + nodes0["y"].reindex(b).to_numpy(float))
    near = (np.abs(xm - centre0[0]) < 0.75) & (np.abs(ym - centre0[1]) < 0.75)
    segments0 = segments0[near].reset_index(drop=True)
    rng = np.random.default_rng(5)
    tenth = rng.random(len(segments0)) < 0.1

    if prototype == "physics":
        oi, lb = el.physics_modules()
        base = oi.PRESETS["triton_3mm"]
        preset = oi.replace(base, name="edge", field_mm=1.0, a_scans=100, b_scans=100, export_px=100)
        table, _ = el.safe_response(oi, lb, base, el.PHYSICS_PROTO / f"response_{base.name}.json")

        def run(nodes, segments, centre=centre0, seed=1, strengths=None, slabs=("superficial", "deep_complex")) -> dict:
            out = oi.render(nodes, segments, layers, preset, centre=centre, seed=seed, strengths=strengths or oi.Strengths(), slabs=slabs)
            labels = lb.make(out, layers, preset, slabs[0], meta=meta, centre=centre, table=table)
            picture = out["slabs"][slabs[0]]["picture"]
            deep = out["slabs"][slabs[-1]]["picture"]
            return {
                "picture_finite": bool(np.isfinite(picture.astype(float)).all()), "mean_grey": float(picture.mean()), "mean_grey_last_slab": float(deep.mean()),
                "linear_finite": bool(all(np.isfinite(e["decorrelation"]).all() for e in out["slabs"].values())),
                "segments_used": int(len(out["net"]["radius"])), "lumen_label_fraction": float((labels["lumen"] > 0).mean()),
                "kind_values": sorted(int(v) for v in np.unique(labels["kind"])), "bed_values": sorted(int(v) for v in np.unique(labels["bed"])),
            }  # fmt: skip

        unknown_strength = lambda: oi.Strengths(sparkle=2.0)  # noqa: E731
    else:
        oi, lb, rz = el.export_modules()
        base = oi.PRESETS["triton_3mm"]
        preset = oi.with_preset(base, name="edge", field_mm=1.0, pixels=100, export_pixels=100)

        def run(nodes, segments, centre=centre0, seed=1, strengths=None, slabs=("superficial", "deep")) -> dict:
            used = el.flat_depth_nodes(nodes, layers, "TRITON")
            scene = oi.Scene(used, segments, meta, preset, centre=centre)
            shot = oi.render(scene, seed=seed, strengths=strengths, slabs=slabs) if strengths is not None else oi.render(scene, seed=seed, slabs=slabs)
            labels = lb.labels(scene, shot, fine=False)
            picture = shot.images[slabs[0]]
            deep = shot.images[slabs[-1]]
            kinds = labels.get("centreline_kind")
            return {
                "picture_finite": bool(np.isfinite(picture.astype(float)).all()), "mean_grey": float(picture.mean()), "mean_grey_last_slab": float(deep.mean()),
                "linear_finite": bool(all(np.isfinite(v).all() for v in shot.linear.values())),
                "segments_used": int(len(scene.segments)), "lumen_label_fraction": float((labels[f"lumen_{slabs[0]}"] > 0).mean()),
                "kind_values": sorted(int(v) for v in np.unique(kinds)) if kinds is not None else None,
                "beds_with_a_label": sorted(k for k in labels if k.startswith("bed_")),
                "segments_in_no_slab": int((scene.layer_model.slab_of(scene.segments.depth) == 2).sum()),
            }  # fmt: skip

        unknown_strength = lambda: {"sparkle": 2.0}  # noqa: E731

    def changed(**columns) -> "object":
        s = segments0.copy()
        for name, value in columns.items():
            s[name] = value
        return s

    nan_nodes = nodes0.copy()
    first = int(segments0["a"].iloc[0])
    nan_nodes.loc[first, "x"] = np.nan
    radius_zero = segments0["radius"].to_numpy(float).copy()
    radius_zero[tenth] = 0.0
    radius_negative = segments0["radius"].to_numpy(float).copy()
    radius_negative[tenth] *= -1.0
    speed_signed = segments0["speed"].to_numpy(float).copy()
    speed_signed[tenth] *= -1.0
    kind_new = segments0["kind"].to_numpy().copy()
    kind_new[tenth] = 7
    bed_new = segments0["bed"].to_numpy().copy()
    bed_new[tenth] = 9
    deep_nodes = nodes0.copy()
    deep_nodes["depth"] = deep_nodes["depth"] * 1000.0  # micrometres written where millimetres are expected

    cases = {
        "baseline": lambda: run(nodes0, segments0),
        "seed -1": lambda: run(nodes0, segments0, seed=-1),
        "seed 2**64 + 5": lambda: run(nodes0, segments0, seed=2**64 + 5),
        "seed 1.5": lambda: run(nodes0, segments0, seed=1.5),
        "field outside the network (centre 30 mm away)": lambda: run(nodes0, segments0, centre=(30.0, 30.0)),
        "segment table without rows": lambda: run(nodes0, segments0.iloc[:0]),
        "one node with x = NaN": lambda: run(nan_nodes, segments0),
        "radius 0 on a tenth of the segments": lambda: run(nodes0, changed(radius=radius_zero)),
        "negative radius on a tenth": lambda: run(nodes0, changed(radius=radius_negative)),
        "signed speed (negative on a tenth)": lambda: run(nodes0, changed(speed=speed_signed)),
        "kind 7 on a tenth": lambda: run(nodes0, changed(kind=kind_new)),
        "bed 9 on a tenth": lambda: run(nodes0, changed(bed=bed_new)),
        "no speed column": lambda: run(nodes0, segments0.drop(columns=["speed"])),
        "no bed column": lambda: run(nodes0, segments0.drop(columns=["bed"])),
        "depth in micrometres": lambda: run(deep_nodes, segments0),
        "a strength that does not exist": lambda: run(nodes0, segments0, strengths=unknown_strength()),
        "a slab that does not exist": lambda: run(nodes0, segments0, slabs=("superficial", "choroid")),
    }
    result = {"prototype": prototype, "segments_given": int(len(segments0)), "cases": {}}
    for name, call in cases.items():
        clock = el.Clock()
        try:
            entry = {"raised": None, **call()}
        except Exception as error:  # the record says how it failed
            entry = {"raised": f"{type(error).__name__}: {str(error)[:200]}"}
        entry["cpu_s"] = clock.lap()[1]
        result["cases"][name] = entry
        print(f"{name:48s} {json.dumps(entry, default=float)[:260]}", flush=True)
    result["peak_mb"] = el.peak_mb()
    out_path.write_text(json.dumps(result, indent=1, default=float))


if __name__ == "__main__":
    main()
