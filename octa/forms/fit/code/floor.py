"""The floor between the lines of a real layout, against the thickness of the slab: real pictures beside
renderings of their layouts under the chosen form, with the floor's noise in several variants.

    run.sh floor.py SET KIND LABEL [n=6]    -> floor__SET__KIND.jsonl in fitlib.out_dir(SET) (numbers per picture;
                                               ROSE-1: restricted), out/floor__SET__KIND.md and .json (means)

Places (the same pixels for the real picture and every rendering; the zone and its centre come from the real
picture, pictures.regions): the slab's thickness T is the renderer's profile round the zone (0 in the pit,
rising from 0.35 of the zone's radius, 0.78 of the slab at its edge, the whole slab from 1.5 radii on).
  core    inside the zone, up to half its radius: no tissue of the slab, no vessel
  slope   inside the zone, from 0.7 of its radius to its edge: 12 to 80 % of the slab, no vessel
  edge    outside the zone up to 1.6 radii, between the lines (25 um and more from every line of the layout, 30 um
          from a wide vessel)
  ring    the ring of the measures (0.5 to 1.4 mm), between the lines: the whole slab
Per place: mean over W, SD over W, grain (robust SD of the picture less its 3 x 3 median) over W, share of
black pixels (grey 0 or 1). W is each picture's own 99th percentile.

Variants of the floor (the form and its numbers are those of LABEL in out/check_forms__DEVICE.json):
  no noise        the lines of the layout alone (beam, smoothing, speckle): what they leave between them
  3.9 (version 1) the specification's family with version 1's numbers: one scale, K = cells_min + cells_per_um T
  3.9, K x 3      the same with three times the cells per um
  vl              the renderer update's numbers: fewer cells per um and a scale that grows, scale (1 + scale_per_um T)
  vl, no growth   the update's cells per um with scale_per_um = 0
  cut 0.25        one scale; a cut (a mask on weak signal, or a black point: the same thing in this family) that
                  leaves a quarter of the values of a cell above zero where the specification leaves half, with
                  the cells doubled, so that as many values pass the cut at every thickness
  cut 0.25, K x 3 the same cut with three times as many cells per um again
  black point     version 1's noise lifted by 0.03 V and a display black point of 0.03 V (the model's own)
"""
from __future__ import annotations

import json
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitlib as fl  # noqa: E402
from fitlib import C, F, L, R, cm, ms, pc  # noqa: E402

PLACES = ("core", "slope", "edge", "ring")


def tissue(rho: np.ndarray) -> np.ndarray:
    """Share of the slab at the relative radius rho (R._zone_thickness, the profile without a layer file)."""
    return np.where(rho < 1.0, 0.78 * np.clip((rho - 0.35) / 0.65, 0.0, 1.0) ** 3, 0.78 + 0.22 * np.clip((rho - 1.0) / 0.5, 0.0, 1.0))


def line_mask(layout: F.Layout) -> np.ndarray:
    """Pixels that hold a centre line of the layout (points every 0.4 px along every piece)."""
    p = layout.pixels
    out = np.zeros((p, p), dtype=bool)
    length = np.hypot(layout.bx - layout.ax, layout.by - layout.ay)
    for t in np.linspace(0.0, 1.0, int(np.ceil(max(1.0, length.max()) / 0.4)) + 1):
        col = np.clip(np.floor(layout.ax + t * (layout.bx - layout.ax)).astype(int), 0, p - 1)
        row = np.clip(np.floor(layout.ay + t * (layout.by - layout.ay)).astype(int), 0, p - 1)
        out[row, col] = True
    return out


def places(real: np.ndarray, layout: F.Layout, um: float, device: str) -> tuple[dict, np.ndarray]:
    reg = pc.regions(real, um, device)
    radius_um = reg["radius_um"]
    zone_um = 1000.0 * np.sqrt(reg["zone_area_mm2"] / np.pi)
    rho = radius_um / max(zone_um, 1.0)
    between = (ndi.distance_transform_edt(~line_mask(layout)) * um >= 25.0) & (reg["to_wide_um"] >= 30.0) & reg["valid"]
    zone = reg["zone_region"] & reg["valid"]
    out = {"core": zone & (rho <= 0.5), "slope": zone & (rho >= 0.7) & between, "edge": ~zone & (rho <= 1.6) & between, "ring": reg["ring"] & between}
    return out, rho, reg


def place_stats(img: np.ndarray, where: dict, reg: dict, um: float) -> dict:
    img = np.asarray(img, dtype=float)
    w = cm.white(img)
    rest = img - ndi.median_filter(img, size=3, mode="nearest")
    out = {"W": w}
    for name, m in where.items():
        if m.sum() < 30:
            continue
        g = img[m]
        out.update({f"{name}_mean": float(g.mean() / w), f"{name}_sd": float(g.std() / w), f"{name}_grain": float(ms.robust_sd(rest[m]) / w), f"{name}_absres": float(np.abs(rest[m]).mean() / w), f"{name}_black": float(np.mean(g <= 1.0)), f"{name}_pixels": int(m.sum())})
    fl_ = cm.floor(img, reg["ring"], w, um)
    out.update({"floor_level": fl_["floor_level"], "floor_grain": fl_["floor_grain"], "black_share": fl_["black_share"]})
    return out


def variants(name: str, device: str) -> dict:
    """Display per variant (the noise of the inner zone and the black point)."""
    vl = C.display_of(name)
    v1 = R.device(device).noise_inner  # version 1's numbers: one scale
    out = {"no noise": replace(vl, noise=None), "vl": vl, "vl, no growth": replace(vl, noise=replace(vl.noise, scale_per_um=0.0)),
           "3.9 (version 1)": replace(vl, noise=v1), "3.9, K x 3": replace(vl, noise=replace(v1, cells_per_um=3.0 * v1.cells_per_um))}  # fmt: skip
    if v1.family == "laplace" and v1.offset == 0.0:
        # a cut that leaves a quarter of a cell's values above zero: offset = -ln(2) scale; twice the cells keep
        # (1 - q)^K, the black share, nearly as it was: K0' = K0 ln(1 - 0.5) / ln(1 - 0.25)
        k0 = v1.cells_min * np.log(0.5) / np.log(0.75)
        cut = replace(v1, offset=-float(np.log(2.0)) * v1.scale, cells_min=float(k0), cells_per_um=2.0 * v1.cells_per_um)
        out["cut 0.25"] = replace(vl, noise=cut)
        out["cut 0.25, K x 3"] = replace(vl, noise=replace(cut, cells_per_um=6.0 * v1.cells_per_um))
        out["black point"] = replace(vl, noise=replace(v1, offset=0.03), black=0.03)
    return out


def main() -> None:
    name, kind, label = sys.argv[1], sys.argv[2], sys.argv[3]
    opts = dict(a.split("=") for a in sys.argv[4:])
    device = fl.DEVICE[name]
    entry = json.loads((fl.OUT / f"check_forms__{device}.json").read_text())[label]
    shown = variants(name, device)
    path = fl.out_dir(name) / f"floor__{name}__{kind}.jsonl"
    rows = []
    start = time.time()
    with path.open("w") as handle:
        for item in fl.subset(L.items(name, "fit"), int(opts.get("n", 6))):
            key, um = item["key"], item["um"]
            real = L.rd.read_grey(item["slabs"]["superficial"])
            layout = L.load_layout(L.layout_path(name, key, kind))
            where, rho, reg = places(real, layout, um, device)
            if not reg["zone_ok"]:
                continue
            row = {"key": key, "variant": "real", **place_stats(real, where, reg, um)}
            rows.append(row)
            handle.write(json.dumps(row, default=float) + "\n")
            scene = F.layout_scene(layout, device, rules=(F.Looks("d17"), F.Looks("i1"), fl.LIGHT[device]), keep_cover=False, name=key)
            scene.thickness_um = scene.slab[1] * tissue(rho)
            for variant, display in shown.items():
                form, disp, _ = fl.form_of(device, entry["form"], entry["theta"], display, scene.device.smooth_px)
                shot = F.acquire(scene, form, 1, disp, gain_v=fl.gain_of(form, scene.slab[1]))
                row = {"key": key, "variant": variant, **place_stats(shot["image"], where, reg, um)}
                rows.append(row)
                handle.write(json.dumps(row, default=float) + "\n")
            handle.flush()
            print(f"{name} {key}: {time.time() - start:.0f} s", flush=True)
    names = ["real"] + list(shown)
    cols = [f"{p}_{s}" for p in PLACES for s in ("mean", "sd", "grain", "black")] + ["floor_level", "floor_grain"]
    table = {v: {c: float(np.mean([r[c] for r in rows if r["variant"] == v and r.get(c) is not None])) for c in cols if any(r["variant"] == v and r.get(c) is not None for r in rows)} for v in names}
    for v in names:
        t = table[v]
        if "core_sd" in t and t["core_sd"] > 0:
            t.update({"slope_sd_over_core": t.get("slope_sd", np.nan) / t["core_sd"], "ring_sd_over_core": t.get("ring_sd", np.nan) / t["core_sd"]})
        if "core_grain" in t and t["core_grain"] > 0:
            t["ring_grain_over_core"] = t.get("ring_grain", np.nan) / t["core_grain"]
    pictures = len({r["key"] for r in rows})
    text = [f"# The floor against the thickness of the slab: {name} {kind}, {pictures} fit pictures, form {label} ({entry['form']})", "",
            "Mean over the pictures. mean, SD and grain over each picture's own W; black: share of pixels at grey 0 or 1.", "",
            "| variant | core: mean, SD, grain, black | slope | edge, between lines | ring, between lines | SD slope / core | SD ring / core | grain ring / core | floor level, grain (the measure of the ring) |", "|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for v in names:
        t = table[v]
        cell = lambda p: ", ".join(f"{t.get(f'{p}_{s}', float('nan')):.3f}" for s in ("mean", "sd", "grain", "black"))  # noqa: E731
        text.append(f"| {v} | {cell('core')} | {cell('slope')} | {cell('edge')} | {cell('ring')} | {t.get('slope_sd_over_core', float('nan')):.2f} | {t.get('ring_sd_over_core', float('nan')):.2f} | {t.get('ring_grain_over_core', float('nan')):.2f} | {t.get('floor_level', float('nan')):.3f}, {t.get('floor_grain', float('nan')):.3f} |")
    (fl.OUT / f"floor__{name}__{kind}.md").write_text("\n".join(text) + "\n")
    (fl.OUT / f"floor__{name}__{kind}.json").write_text(json.dumps({"set": name, "kind": kind, "label": label, "form": entry, "pictures": pictures, "table": table}, indent=1, default=float) + "\n")
    print("\n".join(text))


if __name__ == "__main__":
    main()
