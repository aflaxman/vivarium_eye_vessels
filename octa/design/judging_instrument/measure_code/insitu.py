"""In the rendered eye: apparent width and brightness of vessels against their true lumen.

    python -I insitu.py OUT.json

A rendering comes from a known network, so every ridge and every piece of a wide vessel that
measures.py finds in a picture can be given the lumen (and the speed) of the vessel under it: the
widest segment of the slab whose axis passes within 8 um (or within its own radius) of the place.
This is the study of Mo 2016 done inside the simulated eye: width by the derivative rule on the
enlarged picture minus the true lumen, for lumens of 3.6 to 38.7 um; and the brightness of a ridge
against its lumen and against the speed of its blood.

Pictures: nominal renderings of the three designs' 3 mm networks, seeds 1 to 3.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import measures as ms
import realdata as rd
import render_lib as rl

WORK = HERE.parent / "work"
BINS = [3.5, 4.5, 5.5, 6.5, 7.5, 9.0, 12.0, 16.0, 24.0, 40.0, 200.0]
# beds of each slab, by prototype and preset (the bed-coded networks; see render_lib)
SLAB_BEDS = {
    ("physics", "angiovue_3mm", "superficial"): (0, 1), ("physics", "angiovue_3mm", "all"): (0, 1, 2, 3, 4),
    ("physics", "triton_3mm", "superficial"): (0, 1, 2), ("physics", "plex_3mm", "superficial"): (0, 1, 2),
    ("export", "angiovue_3mm", "superficial"): (0, 1), ("export", "angiovue_3mm", "all"): (0, 1, 2, 3, 4),
    ("export", "triton_3mm", "superficial"): (0, 1), ("export", "plex_3mm", "superficial"): (0, 1),
}  # fmt: skip


class Lookup:
    def __init__(self, nodes, segments, beds):
        keep = segments["bed"].isin(beds).to_numpy()
        seg = segments[keep]
        self.xa, self.ya = nodes["x"].reindex(seg["a"]).to_numpy(float), nodes["y"].reindex(seg["a"]).to_numpy(float)
        self.xb, self.yb = nodes["x"].reindex(seg["b"]).to_numpy(float), nodes["y"].reindex(seg["b"]).to_numpy(float)
        self.radius = seg["radius"].to_numpy(float) * 1000.0
        self.kind = seg["kind"].to_numpy(int)
        self.bed = seg["bed"].to_numpy(int)
        self.speed = seg["speed"].to_numpy(float)
        self.length = np.hypot(self.xb - self.xa, self.yb - self.ya)
        self.tree = cKDTree(np.c_[0.5 * (self.xa + self.xb), 0.5 * (self.ya + self.yb)])
        self.reach = float(np.percentile(self.length, 99.9) / 2 + 0.1)

    def under(self, x: float, y: float) -> dict | None:
        best = None
        for i in self.tree.query_ball_point([x, y], self.reach):
            ax, ay = self.xb[i] - self.xa[i], self.yb[i] - self.ya[i]
            t = np.clip(((x - self.xa[i]) * ax + (y - self.ya[i]) * ay) / max(ax * ax + ay * ay, 1e-12), 0.0, 1.0)
            d = 1000.0 * np.hypot(self.xa[i] + t * ax - x, self.ya[i] + t * ay - y)
            if d <= max(8.0, self.radius[i]) and (best is None or self.radius[i] > self.radius[best]):
                best = i
        if best is None:
            return None
        return {"lumen_um": 2.0 * self.radius[best], "kind": int(self.kind[best]), "bed": int(self.bed[best]), "speed": float(self.speed[best])}


def collect(proto: str, preset: str, slab: str, nets, seeds=(1, 2, 3), tag: str = "nominal", variant: str = "asis") -> list[dict]:
    rows = []
    um = rd.UM[preset]
    for net in nets:
        nodes, segments, meta = rl.network(net)
        lookup = Lookup(nodes, rl.apply_variant(segments, variant), SLAB_BEDS[(proto, preset, slab)])
        side = meta["field"]["side"]
        cx, cy = meta["field"]["centre"]
        for seed in seeds:
            path = WORK / "renders" / tag / proto / preset / f"{net}__{variant}__s{seed}__{slab}.png"
            if not path.exists():
                continue
            img = rd.read_grey(path)
            res = ms.measure_picture(img, um, rd.valid_mask(preset, img.shape))
            v = res["V"]
            for what, items in (("ridge", res["_aux"]["ridge_detail"]), ("wide", res["_aux"]["wide_detail"])):
                for item in items:
                    x = cx - side / 2 + (item["col"] + 0.5) * um / 1000.0
                    y = cy + side / 2 - (item["row"] + 0.5) * um / 1000.0
                    truth = lookup.under(x, y)
                    if truth is None:
                        continue
                    rows.append({
                        "what": what, "net": net, "seed": seed, **truth,
                        "fwhm_um": item["fwhm_um"], "mo_width_um": item.get("mo_width_um", float("nan")),
                        "brightness_rel": (item["brightness"] if what == "ridge" else item["plateau"]) / v,
                    })  # fmt: skip
    return rows


def summarise(rows: list[dict]) -> dict:
    lumen = np.array([r["lumen_um"] for r in rows])
    mo = np.array([r["mo_width_um"] for r in rows], dtype=float)
    fwhm = np.array([r["fwhm_um"] for r in rows], dtype=float)
    bright = np.array([r["brightness_rel"] for r in rows], dtype=float)
    speed = np.array([r["speed"] for r in rows], dtype=float)
    out = {"vessels": int(len(rows)), "by_lumen": []}
    for lo, hi in zip(BINS[:-1], BINS[1:]):
        pick = (lumen >= lo) & (lumen < hi)
        if pick.sum() < 5:
            continue
        out["by_lumen"].append({
            "lumen_from_um": lo, "lumen_to_um": hi, "n": int(pick.sum()), "lumen_median_um": float(np.median(lumen[pick])),
            "mo_width_median_um": float(np.nanmedian(mo[pick])), "widening_mo_mean_um": float(np.nanmean(mo[pick] - lumen[pick])), "widening_mo_sd_um": float(np.nanstd(mo[pick] - lumen[pick])),
            "fwhm_median_um": float(np.nanmedian(fwhm[pick])), "brightness_rel_median": float(np.nanmedian(bright[pick])),
            "brightness_rel_p10": float(np.nanpercentile(bright[pick], 10)), "brightness_rel_p90": float(np.nanpercentile(bright[pick], 90)),
        })  # fmt: skip
    mo_range = (lumen >= 3.6) & (lumen <= 38.7) & np.isfinite(mo)
    if mo_range.sum() >= 20:
        widening = mo[mo_range] - lumen[mo_range]
        out["as_mo_2016"] = {
            "n": int(mo_range.sum()), "lumen_mean_um": float(lumen[mo_range].mean()), "lumen_sd_um": float(lumen[mo_range].std()),
            "apparent_mean_um": float(mo[mo_range].mean()), "apparent_sd_um": float(mo[mo_range].std()), "apparent_min_um": float(mo[mo_range].min()), "apparent_p01_um": float(np.percentile(mo[mo_range], 1)),
            "widening_mean_um": float(widening.mean()), "widening_sd_um": float(widening.std()),
            "widening_slope_um_per_um": float(np.polyfit(lumen[mo_range], widening, 1)[0]),
            "correlation_of_widening_with_lumen": float(np.corrcoef(lumen[mo_range], widening)[0, 1]),
        }  # fmt: skip
        # the same vessels weighted so that their lumens are distributed as in Mo's sample (mean 14.2, SD 6.3 um):
        # weight = density of Mo's lumens (a gamma distribution) over the density of the lumens found here
        l, wd = lumen[mo_range], widening
        k, theta = (14.2 / 6.3) ** 2, 6.3**2 / 14.2
        edges = np.arange(3.6, 38.7 + 2.0, 2.0)
        counts, _ = np.histogram(l, edges)
        here = counts[np.clip(np.digitize(l, edges) - 1, 0, len(counts) - 1)] / (len(l) * 2.0)
        weight = l ** (k - 1) * np.exp(-l / theta) / np.maximum(here, 1e-9)
        weight = weight / weight.sum()
        mean_l, mean_w = float(np.sum(weight * l)), float(np.sum(weight * wd))
        var_l, var_w = float(np.sum(weight * (l - mean_l) ** 2)), float(np.sum(weight * (wd - mean_w) ** 2))
        cov = float(np.sum(weight * (l - mean_l) * (wd - mean_w)))
        out["as_mo_2016_with_mo_lumens"] = {
            "effective_n": float(1.0 / np.sum(weight**2)), "lumen_mean_um": mean_l, "lumen_sd_um": float(np.sqrt(var_l)),
            "apparent_mean_um": float(np.sum(weight * mo[mo_range])), "widening_mean_um": mean_w, "widening_sd_um": float(np.sqrt(var_w)),
            "widening_slope_um_per_um": cov / var_l, "correlation_of_widening_with_lumen": cov / np.sqrt(var_l * var_w),
        }  # fmt: skip
    wide = (lumen >= 14.0) & (lumen <= 38.7) & np.isfinite(mo)
    if wide.sum() >= 10:
        out["lumens_14_to_38p7_um"] = {"n": int(wide.sum()), "widening_mean_um": float((mo[wide] - lumen[wide]).mean()), "widening_sd_um": float((mo[wide] - lumen[wide]).std())}
    thin = (lumen >= 3.6) & (lumen < 14.0) & np.isfinite(mo)
    if thin.sum() >= 10:
        out["lumens_3p6_to_14_um"] = {"n": int(thin.sum()), "widening_mean_um": float((mo[thin] - lumen[thin]).mean()), "widening_sd_um": float((mo[thin] - lumen[thin]).std()), "apparent_min_um": float(mo[thin].min())}
    capillary = (lumen < 9.0) & np.isfinite(speed) & np.isfinite(bright)
    if capillary.sum() >= 50:
        table = []
        for lo, hi in ((0.0, 0.02), (0.02, 0.05), (0.05, 0.1), (0.1, 0.2), (0.2, 0.4), (0.4, 0.8), (0.8, 10.0)):
            pick = capillary & (speed >= lo) & (speed < hi)
            if pick.sum() >= 5:
                table.append({"speed_from_mm_s": lo, "speed_to_mm_s": hi, "n": int(pick.sum()), "brightness_rel_median": float(np.median(bright[pick])), "lumen_median_um": float(np.median(lumen[pick]))})
        out["capillary_ridges_by_speed"] = table
        out["capillary_ridges_share_slower_than_0p05_mm_s"] = float(np.mean(speed[capillary] < 0.05))
    return out


if __name__ == "__main__":
    result = {}
    for (proto, preset, slab) in SLAB_BEDS:
        for family in ("mesh", "units", "growth"):
            nets = [f"{family}_2001_3", f"{family}_57_3"]
            rows = collect(proto, preset, slab, nets)
            if rows:
                result[f"{proto}/{preset}/{slab}/{family}"] = summarise(rows)
                result.setdefault(f"{proto}/{preset}/{slab}/_rows", []).extend(rows)
        rows = result.pop(f"{proto}/{preset}/{slab}/_rows", [])
        if rows:
            result[f"{proto}/{preset}/{slab}/all designs"] = summarise(rows)
            mo = result[f"{proto}/{preset}/{slab}/all designs"].get("as_mo_2016")
            weighted = result[f"{proto}/{preset}/{slab}/all designs"].get("as_mo_2016_with_mo_lumens")
            print(proto, preset, slab, "vessels", len(rows), "as Mo:", None if mo is None else {k: round(v, 2) for k, v in mo.items()}, "with Mo's lumens:", None if weighted is None else {k: round(v, 2) for k, v in weighted.items()}, flush=True)
        Path(sys.argv[1]).write_text(json.dumps(result, indent=1, default=float) + "\n")
    # the grid of B and beam of the export prototype (one network, every capillary 6 um): widening of wide vessels in the eye
    for folder in sorted((WORK / "renders").glob("bgrid_*")):
        rows = collect("export", "angiovue_3mm", "all", ["mesh_2001_3"], seeds=(1,), tag=folder.name, variant="d6")
        if rows:
            result[f"export/angiovue_3mm/all/{folder.name}"] = summarise(rows)
            wide = [r for r in rows if r["lumen_um"] >= 14.0 and np.isfinite(r["mo_width_um"])]
            if wide:
                result[f"export/angiovue_3mm/all/{folder.name}"]["wide_from_14um"] = {"n": len(wide), "widening_mean_um": float(np.mean([r["mo_width_um"] - r["lumen_um"] for r in wide])), "widening_sd_um": float(np.std([r["mo_width_um"] - r["lumen_um"] for r in wide]))}
            print(folder.name, result[f"export/angiovue_3mm/all/{folder.name}"].get("wide_from_14um"), flush=True)
    Path(sys.argv[1]).write_text(json.dumps(result, indent=1, default=float) + "\n")
