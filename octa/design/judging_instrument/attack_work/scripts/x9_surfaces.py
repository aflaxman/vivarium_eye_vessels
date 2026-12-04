"""X9: the slab rules of 3.9 and the noise rule against a real layer model, without rendering.

The units design's networks carry a layer file in the form the capillary specification took over
(z_nfl_gcl ... z_opl_onl; its `z_rpe` is Bruch's membrane). The outer boundaries of version 2 are added by
its formulas (2.1): z_rpe = z_bm - 0.25 E, E = 80 + 9 exp(-(r / 0.5)^2) um.

Reports per network: (a) thickness of the two noise zones against eccentricity and the K that 3.9 gives,
beside the K of the export designer's own profile; (b) where the Zeiss cut lies against the intermediate
and the deep bed; (c) how much of the wide vessels' length has lumen in a cell of the deep slab; (d) in
which slabs the pieces of each bed show by the cell rule of 3.2 and 3.7.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator

DESIGN = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design")
OUT = Path(__file__).resolve().parent.parent / "x9_surfaces.json"


def load(prefix):
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    segments = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    layers = dict(np.load(f"{prefix}_layers.npz"))
    return nodes, segments, meta, layers


def surfaces(layers):
    """name -> function (x_mm, y_mm) -> um below the ILM."""
    x, y = layers["x"], layers["y"]
    out = {}
    for key in ("z_nfl_gcl", "z_gcl_ipl", "z_ipl_inl", "z_inl_opl", "z_opl_onl", "z_rpe"):
        f = RegularGridInterpolator((y, x), 1000.0 * layers[key].astype(float), bounds_error=False, fill_value=None)
        out[key] = lambda px, py, f=f: f(np.stack([py, px], axis=-1))
    return out


def slab_cuts(s, px, py, fovea=(0.0, 0.0)):
    r = np.hypot(px - fovea[0], py - fovea[1])
    e = 80.0 + 9.0 * np.exp(-((r / 0.5) ** 2))
    bm = s["z_rpe"](px, py)  # Bruch's membrane in the units files
    rpe = bm - 0.25 * e
    zeiss_opl = rpe - 110.0
    return {
        "angiovue": s["z_ipl_inl"](px, py) - 9.0,
        "angiovue_bottom": s["z_opl_onl"](px, py) + 9.0,
        "topcon_published": s["z_ipl_inl"](px, py) + 15.6,
        "zeiss_ipl": 0.7 * zeiss_opl,
        "zeiss_opl": zeiss_opl,
        "ipl_inl": s["z_ipl_inl"](px, py),
        "inl_opl": s["z_inl_opl"](px, py),
        "opl_onl": s["z_opl_onl"](px, py),
    }


result = {}
for name, prefix, side in (("units_2001_3", "units/networks/2001_fovea3mm", 3.0), ("units_57_3", "units/networks/57_fovea3mm", 3.0), ("units_2001_6", "units/networks/2001_fovea6mm", 6.0), ("units_2001_ts3", "units/networks/2001_temporalsuperior3mm", 3.0), ("units_57_disc", "units/networks/57_disc4p5mm", 4.5)):
    nodes, segments, meta, layers = load(DESIGN / prefix)
    s = surfaces(layers)
    cx, cy = meta["field"]["centre"]
    entry = {"field": meta["field"]}
    # (a) thickness of the noise zones against eccentricity (fields at the fovea only)
    if abs(cx) < 1e-6 and abs(cy) < 1e-6:
        rows = []
        zone_r = float(np.min([p[1] for p in meta["avascular_zone_outline_deg_mm"]])) if "avascular_zone_outline_deg_mm" in meta else float("nan")
        for r in (0.0, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.75, 1.0, 1.4, 2.0, 2.8):
            if r > side / 2:
                continue
            th = np.linspace(0, 2 * np.pi, 72, endpoint=False)
            px, py = r * np.cos(th), r * np.sin(th)
            c = slab_cuts(s, px, py)
            inner = np.maximum(c["angiovue"], 0.0)
            outer = np.maximum(c["angiovue_bottom"] - np.maximum(c["angiovue"], 0.0), 0.0)
            q = r / zone_r
            t = 0.0 if q <= 0.35 else (0.78 * (q - 0.35) / 0.65 if q <= 1.0 else min(1.0, 0.78 + 0.22 * (q - 1.0) / 0.5))
            rows.append({"r_mm": r, "inner_um": float(inner.mean()), "outer_um": float(outer.mean()), "K_inner_A3_spec": float(1.91 + 0.046 * inner.mean()), "K_inner_A3_export_profile": 1.91 + (6.6 - 1.91) * t, "K_outer_A3_spec": float(5.94 + 0.036 * outer.mean()), "K_outer_A3_export_profile": 5.94 + (9.1 - 5.94) * t, "zeiss_ipl": float(c["zeiss_ipl"].mean()), "ipl_inl": float(c["ipl_inl"].mean()), "inl_opl": float(c["inl_opl"].mean()), "opl_onl": float(c["opl_onl"].mean())})
        entry["zone_radius_mm"] = zone_r
        entry["by_radius"] = rows
        print(name, "zone radius", round(zone_r, 3))
        for row in rows:
            print("   r %.2f  inner %.0f um  outer %.0f um | K inner: spec %.2f, export profile %.2f | K outer: spec %.2f, export %.2f | IPL/INL %.0f, Zeiss cut %.0f, INL/OPL %.0f, OPL/ONL %.0f" % (row["r_mm"], row["inner_um"], row["outer_um"], row["K_inner_A3_spec"], row["K_inner_A3_export_profile"], row["K_outer_A3_spec"], row["K_outer_A3_export_profile"], row["ipl_inl"], row["zeiss_ipl"], row["inl_opl"], row["opl_onl"]))
    # pieces: place, depth, radius
    index = pd.Series(np.arange(len(nodes)), index=nodes.index)
    a, b = index.reindex(segments["a"].to_numpy()).to_numpy(), index.reindex(segments["b"].to_numpy()).to_numpy()
    x, y, z = (nodes[c].to_numpy(float) for c in ("x", "y", "depth"))
    mx, my, mz = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b]), 500.0 * (z[a] + z[b])
    length = np.hypot(np.hypot(x[a] - x[b], y[a] - y[b]), z[a] - z[b])
    rad = 1000.0 * segments["radius"].to_numpy(float)
    kind, bed = segments["kind"].to_numpy(), segments["bed"].to_numpy()
    inside = (np.abs(mx - cx) <= side / 2) & (np.abs(my - cy) <= side / 2) & np.isfinite(mz)
    cuts = slab_cuts(s, mx, my)
    k_lo, k_hi = np.floor((mz - rad) / 5.0), np.floor((mz + rad) / 5.0)
    top_centre, bottom_centre = 5.0 * k_lo + 2.5, 5.0 * k_hi + 2.5
    entry["rules"] = {}
    for rule, cut_key, bottom_key in (("angiovue_and_triton_as_specified", "angiovue", "angiovue_bottom"), ("topcon_published", "topcon_published", None), ("zeiss", "zeiss_ipl", "zeiss_opl")):
        cut = cuts[cut_key]
        in_sup = top_centre < cut
        in_deep = bottom_centre >= cut
        if bottom_key is not None:
            in_deep &= top_centre < cuts[bottom_key]
            below_all = top_centre >= cuts[bottom_key]
        else:
            below_all = np.zeros(len(cut), bool)
        rows = {}
        for label, pick in (("bed0_capillaries", (bed == 0) & (kind == 3)), ("bed1_capillaries", (bed == 1) & (kind == 3)), ("bed2_capillaries", (bed == 2) & (kind == 3)), ("bed3_capillaries", (bed == 3) & (kind == 3)), ("drawn_vessels_35um_and_more", np.isin(kind, (1, 2)) & (2 * rad >= 35.0)), ("drawn_vessels_60um_and_more", np.isin(kind, (1, 2)) & (2 * rad >= 60.0))):
            pick = pick & inside
            w = length[pick]
            if w.sum() == 0:
                continue
            rows[label] = {"length_mm": float(w.sum()), "only_superficial": float(w[in_sup[pick] & ~in_deep[pick]].sum() / w.sum()), "both": float(w[in_sup[pick] & in_deep[pick]].sum() / w.sum()), "only_deep": float(w[~in_sup[pick] & in_deep[pick]].sum() / w.sum()), "below_every_slab": float(w[below_all[pick]].sum() / w.sum())}
        entry["rules"][rule] = rows
        print(name, rule)
        for label, v in rows.items():
            print("   %-30s %7.1f mm: superficial only %.3f, both %.3f, deep only %.3f, below every slab %.3f" % (label, v["length_mm"], v["only_superficial"], v["both"], v["only_deep"], v["below_every_slab"]))
    entry["depth_range_um"] = [float(np.nanmin(mz - rad)), float(np.nanmax(mz + rad))]
    entry["opl_onl_max_um"] = float(1000 * layers["z_opl_onl"].max())
    entry["bm_max_um"] = float(1000 * layers["z_rpe"].max())
    print(name, "lumens from %.0f to %.0f um; greatest OPL/ONL %.0f um; greatest Bruch's membrane %.0f um" % (*entry["depth_range_um"], entry["opl_onl_max_um"], entry["bm_max_um"]))
    result[name] = entry
OUT.write_text(json.dumps(result, indent=1) + "\n")
