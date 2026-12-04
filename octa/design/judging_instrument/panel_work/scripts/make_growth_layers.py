"""The layer boundaries of the 'growth' capillary design on a grid, in the form of the 'units' layer files.

The growth design ships no layer file: its layer model is the class Layers of growth/proto/layers.py
(design.md, section 1), evaluated here unchanged (grid of 20 um), plus the amount by which the design
lowers every bed under a wide vessel ("the layer that holds it is thicker by that much and every bed
below lies deeper by the same"; node column `lowered`). That amount is taken from the capillary nodes of
the superficial, intermediate and deep bed (linear interpolation between them, 0 outside them) and laid
on a grid of 5 um (`lowered`, axes `lx`, `ly`); every boundary from GCL/IPL down is deeper by it.

    python make_growth_layers.py EYE OUT.npz
"""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import LinearNDInterpolator, RegularGridInterpolator

D = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design")
sys.path.insert(0, str(D / "growth/proto"))
from layers import Layers  # noqa: E402  (the designer's file, read only)


def main() -> None:
    eye, out = int(sys.argv[1]), sys.argv[2]
    prefix = D / f"growth/networks/{eye}_fovea3"
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    seg = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    with open(D / f"growth/cache/eye{eye}.pkl", "rb") as handle:
        state, _ = pickle.load(handle)
    lay = Layers(state["anat"], eye)
    for key, value in meta["layer_traits"].items():  # the eye of the model is the eye of the network
        assert abs(lay.traits[key] - value) < 1e-9, (key, lay.traits[key], value)
    step = 0.02
    xs = np.round(np.arange(-2.0, 2.0 + step / 2, step), 6)
    gx, gy = np.meshgrid(xs, xs)
    b = lay.boundaries(gx.ravel(), gy.ravel())
    base = {name: b[name].reshape(gx.shape) for name in ("nfl", "gcl", "ipl", "inl", "opl", "rpe")}

    cap = seg[(seg["kind"] == 3) & seg["bed"].isin((1, 2, 3))]
    ids = np.unique(np.r_[cap["a"].to_numpy(), cap["b"].to_numpy()])
    px, py, low = nodes["x"].reindex(ids).to_numpy(), nodes["y"].reindex(ids).to_numpy(), nodes["lowered"].reindex(ids).to_numpy()
    scattered = LinearNDInterpolator(np.column_stack([px, py]), low, fill_value=0.0)
    fine = 0.005
    ls = np.round(np.arange(-2.0, 2.0 + fine / 2, fine), 6)
    fx, fy = np.meshgrid(ls, ls)
    lowered = scattered(np.column_stack([fx.ravel(), fy.ravel()])).reshape(fx.shape)

    arrays = {"z_nfl_gcl": base["nfl"], "z_gcl_ipl": base["gcl"], "z_ipl_inl": base["ipl"], "z_inl_opl": base["inl"], "z_opl_onl": base["opl"], "z_rpe": base["rpe"]}
    np.savez_compressed(out, x=xs, y=xs, lx=ls, ly=ls, lowered=lowered.astype(np.float32), **{k: v.astype(np.float32) for k, v in arrays.items()})

    # check: the deep bed lies on the INL/OPL border of this model (wavy by 1.5 um), the intermediate bed on IPL/INL (wavy by 5 um)
    low_at = RegularGridInterpolator((ls, ls), lowered, bounds_error=False, fill_value=0.0)
    for bed, name, label in ((3, "z_inl_opl", "deep bed minus INL/OPL"), (2, "z_ipl_inl", "intermediate bed minus IPL/INL")):
        part = seg[(seg["kind"] == 3) & (seg["bed"] == bed) & (seg["role"] == 3)]
        ids = np.unique(np.r_[part["a"].to_numpy(), part["b"].to_numpy()])
        x, y, d = nodes["x"].reindex(ids).to_numpy(), nodes["y"].reindex(ids).to_numpy(), nodes["depth"].reindex(ids).to_numpy()
        inside = (np.abs(x) < 1.9) & (np.abs(y) < 1.9)
        x, y, d = x[inside], y[inside], d[inside]
        grid = RegularGridInterpolator((xs, xs), arrays[name], bounds_error=False, fill_value=None)((y, x)) + low_at((y, x))
        diff = 1000 * (d - grid)
        print(f"eye {eye}: {label}: median {np.median(diff):+.2f} um, 5 to 95 % {np.percentile(diff, 5):+.1f} to {np.percentile(diff, 95):+.1f}, largest |.| {np.abs(diff).max():.1f}, beyond 10 um {int((np.abs(diff) > 10).sum())} of {len(diff)}")
    print(f"eye {eye}: lowered field: share of the 3 mm field above 5 um {float((lowered[np.ix_(np.abs(ls) <= 1.5, np.abs(ls) <= 1.5)] > 0.005).mean()):.3f}, largest {1000 * lowered.max():.0f} um; wrote {out}")


if __name__ == "__main__":
    main()
