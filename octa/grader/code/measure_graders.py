"""Step 1: what the graders of each set mark, measured against their own pictures. TRAINING parts only.

    measure_graders.py fronts               the front end on every training picture, cached (ROSE under restricted/grader/cache/)
    measure_graders.py tables               -> out/graders_marks.json and a text summary

Per candidate piece of a picture (grader.front): its look, and whether the graders marked it (half of its pixels within a pixel of the label).
"""
import json
import pickle
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
import grader as gr
import gpaths as g

ds = g.harness_datasets()
ROSE_CACHE = g.RESTRICTED / "cache"
OPEN_CACHE = g.WORK / "cache"
TRAIN_IDS = {"giarratano": [str(i) for i in range(1, 22)], "rose1_svc": [f"train_{i:02d}" for i in range(1, 26)], "rose1_dvc": [f"train_{i:02d}" for i in range(1, 26)]}


def cache_dir(name: str) -> Path:
    return ROSE_CACHE if name.startswith("rose") else OPEN_CACHE


def load_train(name: str):
    samples = ds.load(name, "train")
    assert [s.sid for s in samples] == TRAIN_IDS[name], "training part only"
    return samples


def thick_of(s) -> np.ndarray:
    return ds._mask(ds.paths.ROSE1 / "SVC" / "train" / "thick_gt" / f"{s.sid.split('_')[-1]}.tif")


def front_of(name: str, s, part: str = "train") -> gr.Front:
    path = cache_dir(name) / f"front_{name}_{part}_{s.sid}.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    f = gr.front(255.0 * s.image.astype(float), s.valid)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(f))
    return f


def zone_of(img: np.ndarray, valid: np.ndarray | None, v: float) -> dict:
    valid = np.ones(img.shape, bool) if valid is None else valid
    return gr.ms.avascular_zone(gr.ms.vessel_mask(img, valid, v), g.UM, valid)


def fronts() -> None:
    for name in TRAIN_IDS:
        start = time.time()
        samples = load_train(name)
        n = [front_of(name, s).n for s in samples]
        print(f"{name}: {len(samples)} pictures, {np.mean(n):.0f} pieces per picture, {time.time() - start:.0f} s", flush=True)


def auc(x, y, w):
    order = np.argsort(x, kind="stable")
    y, w = y[order].astype(bool), w[order]
    below = np.cumsum(w * ~y)
    return float((w * y * below).sum() / max(below[-1] * (w * y).sum(), 1e-12))


def by_class(x, y, w, edges, n_pictures):
    out = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        pick = (x >= lo) & (x < hi)
        if w[pick].sum() > 0:
            out.append(dict(low=float(lo), high=float(hi), px_per_picture=float(w[pick].sum() / n_pictures), marked_share=float(np.average(y[pick], weights=w[pick]))))
    return out


def logistic_half(x, y, w):
    l2 = g.set_maker("large2_rule")
    try:
        return l2.logistic_half(x, y.astype(float), w)
    except Exception:
        return float("nan"), float("nan")


LOOKS = ("z", "z_local", "step", "step_local", "contrast", "fwhm_px", "path_px", "component_px", "curvature_sd")


def looks_of(f: gr.Front) -> dict:
    return dict(z=f.z(), z_local=f.z_local(), step=f.step(), step_local=f.step_local(), contrast=f.contrast(), fwhm_px=np.where(np.isfinite(f.fwhm_px), f.fwhm_px, 0.0),
                path_px=f.path_px, component_px=f.component_px, curvature_sd=f.curvature / f.sd)


EDGES = dict(z=[-9, -0.5, 0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 9], z_local=[-9, -0.5, 0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 9], step=[-1, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 9],
             step_local=[-1, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 9], contrast=[-1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.01], fwhm_px=[0, 0.01, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 99],
             path_px=[0, 4, 6, 8, 12, 16, 24, 32, 48, 9999], component_px=[0, 8, 16, 32, 64, 128, 256, 512, 1024, 99999], curvature_sd=[0, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 9])


def describe(rows: dict, marked: np.ndarray, n_pictures: int, edges_extra: dict | None = None) -> dict:
    w = rows["n"].astype(float)
    out = dict(candidate_px_per_picture=float(w.sum() / n_pictures), marked_px_per_picture=float((w * marked).sum() / n_pictures), marked_share_of_candidate_length=float(np.average(marked, weights=w)), looks={})
    for name in list(LOOKS) + list((edges_extra or {}).keys()):
        x = rows[name]
        half, band = logistic_half(x, marked, w)
        out["looks"][name] = dict(area_under_curve=auc(x, marked, w), half_marked_at=half, quarter_to_three_quarters=band,
                                  by_class=by_class(x, marked, w, (edges_extra or {}).get(name) or EDGES[name], n_pictures))
    return out


def collect(name: str) -> tuple[dict, list]:
    """Per piece over all training pictures: the looks, and the relation to the label(s)."""
    samples = load_train(name)
    rows: dict = {}
    per_picture = []
    for index, s in enumerate(samples):
        f = front_of(name, s)
        img = 255.0 * s.image.astype(float)
        valid = np.ones(img.shape, bool) if s.valid is None else s.valid
        zone = zone_of(img, s.valid, f.v)
        add = looks_of(f)
        add.update(n=f.piece_n, picture=np.full(f.n, index), wide=f.wide, row=f.row, col=f.col)
        rr, cc = np.indices(img.shape)
        edge_px = np.minimum(np.minimum(rr, img.shape[0] - 1 - rr), np.minimum(cc, img.shape[1] - 1 - cc)).astype(float)
        zone_px = ndi.distance_transform_edt(~zone["region"]) if zone["ok"] and zone["region"].any() else np.full(img.shape, np.nan)
        centre_px = np.hypot(rr - zone["row"], cc - zone["col"])
        r, c = f.row.astype(int), f.col.astype(int)
        add.update(edge_px=edge_px[r, c], zone_px=zone_px[r, c], centre_px=centre_px[r, c])
        info = dict(sid=s.sid, pieces=f.n, candidate_px=int(f.skeleton.sum()), zone_ok=bool(zone["ok"]), zone_radius_um=float(zone["inscribed_radius_um"]), zone_area_mm2=float(zone["area_mm2"]),
                    mean=f.mean, sd=f.sd, v=f.v)
        if name == "giarratano":
            lab = s.target
            sk = skeletonize(lab)
            add["on_label"] = gr.piece_share(f, gr.on_vessel(lab))
            add["stroke_px"] = np.array([gr.stroke_across(lab, f, k) if add["on_label"][k] >= 0.5 else np.nan for k in range(f.n)])
            info.update(label_fraction=float(lab.mean()), label_skeleton_px=int(sk.sum()), skeleton_within_1=gr.found_share(sk, f.skeleton, 1), skeleton_within_2=gr.found_share(sk, f.skeleton, 2))
        elif name == "rose1_svc":
            thick, thin = thick_of(s) & valid, s.centre & valid
            add["on_thick"] = gr.piece_share(f, gr.on_vessel(thick))
            add["in_thick"] = gr.piece_share(f, thick)
            add["on_thin"] = gr.piece_share(f, gr.on_vessel(thin))
            add["on_thin2"] = gr.piece_share(f, gr.on_vessel(thin, reach=2))
            add["stroke_px"] = np.array([gr.stroke_across(thick, f, k) if add["on_thick"][k] >= 0.5 else np.nan for k in range(f.n)])
            sk = skeletonize(thick)
            info.update(thick_fraction=float(thick.sum() / valid.sum()), thin_px=int(thin.sum()), thin_off_thick_px=int((thin & ~thick).sum()), thick_skeleton_px=int(sk.sum()),
                        thin_within_1=gr.found_share(thin, f.skeleton, 1), thin_within_2=gr.found_share(thin, f.skeleton, 2),
                        thin_off_thick_within_1=gr.found_share(thin & ~thick, f.skeleton, 1), thin_off_thick_within_2=gr.found_share(thin & ~thick, f.skeleton, 2),
                        thick_skeleton_within_2=gr.found_share(sk, f.skeleton, 2))
        else:
            lines = s.centre & valid
            add["on_thin"] = gr.piece_share(f, gr.on_vessel(lines))
            add["on_thin2"] = gr.piece_share(f, gr.on_vessel(lines, reach=2))
            lr, lc = np.nonzero(lines)
            info.update(line_px=int(lines.sum()), lines_within_1=gr.found_share(lines, f.skeleton, 1), lines_within_2=gr.found_share(lines, f.skeleton, 2))
            if zone["ok"] and len(lr):
                d = zone_px[lr, lc]
                info.update(line_zone_px_p5=float(np.percentile(d, 5)), line_zone_px_p50=float(np.percentile(d, 50)), line_zone_px_p90=float(np.percentile(d, 90)), line_zone_px_p95=float(np.percentile(d, 95)),
                            line_zone_px_max=float(d.max()), line_centre_px_p5=float(np.percentile(centre_px[lr, lc], 5)), line_centre_px_p95=float(np.percentile(centre_px[lr, lc], 95)))
        for key, value in add.items():
            rows.setdefault(key, []).append(np.asarray(value))
        per_picture.append(info)
    return {k: np.concatenate(v) for k, v in rows.items()}, per_picture


def mean_of(per_picture: list, key: str) -> float:
    values = [p[key] for p in per_picture if key in p and p[key] is not None and np.isfinite(p[key])]
    return float(np.mean(values)) if values else float("nan")


def stroke_relation(rows: dict, marked: np.ndarray) -> dict:
    ok = marked & np.isfinite(rows["stroke_px"]) & (rows["fwhm_px"] > 0)
    w, s, n = rows["fwhm_px"][ok], rows["stroke_px"][ok], rows["n"][ok].astype(float)
    out = dict(pieces=int(ok.sum()), stroke_px_median=float(np.median(s)), apparent_px_median=float(np.median(w)), margin_px_median=float(np.median(w - s)), ratio_median=float(np.median(s / w)), by_apparent_width=[])
    slope, intercept = np.polyfit(w, s, 1)
    out.update(line_slope=float(slope), line_intercept_px=float(intercept))
    for lo, hi in zip([0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0], [1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 99]):
        pick = (w >= lo) & (w < hi)
        if pick.sum() >= 10:
            out["by_apparent_width"].append(dict(px_from=lo, px_to=hi, share_of_marked_length=float(n[pick].sum() / n.sum()), stroke_px_median=float(np.median(s[pick])),
                                                 stroke_px_q25=float(np.percentile(s[pick], 25)), stroke_px_q75=float(np.percentile(s[pick], 75))))
    return out


def tables() -> None:
    out: dict = {"note": "training parts only: Giarratano regions 1 to 21, ROSE-1 train folder 01 to 25 (superficial and deep). Numbers only."}

    rows, per = collect("giarratano")
    marked = rows["on_label"] >= 0.5
    e = describe(rows, marked, len(per), dict(zone_px=[0, 0.5, 3, 6, 10, 15, 25, 40, 999], edge_px=[0, 2, 4, 8, 16, 99]))
    e.update(pictures=len(per), label_fraction=mean_of(per, "label_fraction"), label_skeleton_px=mean_of(per, "label_skeleton_px"), candidate_px=mean_of(per, "candidate_px"),
             label_skeleton_within_1_px_of_a_candidate=mean_of(per, "skeleton_within_1"), within_2_px=mean_of(per, "skeleton_within_2"), stroke=stroke_relation(rows, marked))
    out["giarratano_all"] = e

    rows, per = collect("rose1_svc")
    thick = rows["on_thick"] >= 0.5
    thin = rows["on_thin2"] >= 0.5
    extra = dict(zone_px=[0, 0.5, 5, 10, 20, 40, 80, 999], edge_px=[0, 4, 8, 16, 32, 999])
    e = dict(pictures=len(per), thick_fraction=mean_of(per, "thick_fraction"), thin_px=mean_of(per, "thin_px"), thin_off_thick_px=mean_of(per, "thin_off_thick_px"), candidate_px=mean_of(per, "candidate_px"),
             thin_within_1_px_of_a_candidate=mean_of(per, "thin_within_1"), thin_within_2_px=mean_of(per, "thin_within_2"), thin_off_thick_within_1_px=mean_of(per, "thin_off_thick_within_1"),
             thin_off_thick_within_2_px=mean_of(per, "thin_off_thick_within_2"), thick_skeleton_within_2_px=mean_of(per, "thick_skeleton_within_2"), zone_found=mean_of(per, "zone_ok"))
    e["thick: which candidate pieces lie on the thick label"] = describe(rows, thick, len(per), extra)
    e["thin: which candidate pieces lie within 2 px of a thin line"] = describe(rows, thin, len(per), extra)
    off = ~thick
    sub = {k: v[off] for k, v in rows.items()}
    e["capillary lines: of the pieces NOT on thick, which lie within 2 px of a thin line"] = describe(sub, thin[off], len(per), extra)
    lab = thin | thick
    sub = {k: v[lab] for k, v in rows.items()}
    e["class: of the labelled pieces, which are thick (and not a line alone)"] = describe(sub, thick[lab], len(per))
    e["stroke of thick"] = stroke_relation(rows, thick)
    e["thick_marked_but_no_thin_line_within_2_px_share"] = float(np.average(~thin[thick], weights=rows["n"][thick]))
    out["rose1_svc"] = e

    rows, per = collect("rose1_dvc")
    marked = rows["on_thin2"] >= 0.5
    extra = dict(zone_px=[0, 0.5, 3, 6, 10, 15, 20, 25, 30, 40, 60, 999], centre_px=[0, 20, 30, 40, 50, 60, 70, 80, 100, 999], edge_px=[0, 4, 8, 16, 32, 999])
    e = dict(pictures=len(per), line_px=mean_of(per, "line_px"), candidate_px=mean_of(per, "candidate_px"), lines_within_1_px_of_a_candidate=mean_of(per, "lines_within_1"), lines_within_2_px=mean_of(per, "lines_within_2"),
             zone_found=mean_of(per, "zone_ok"), zone_radius_um=mean_of(per, "zone_radius_um"),
             label_distance_from_the_zone_px=dict(p5=mean_of(per, "line_zone_px_p5"), p50=mean_of(per, "line_zone_px_p50"), p90=mean_of(per, "line_zone_px_p90"), p95=mean_of(per, "line_zone_px_p95"), max=mean_of(per, "line_zone_px_max")),
             label_distance_from_the_centre_px=dict(p5=mean_of(per, "line_centre_px_p5"), p95=mean_of(per, "line_centre_px_p95")))
    e["all pieces"] = describe(rows, marked, len(per), extra)
    ring = np.isfinite(rows["zone_px"]) & (rows["zone_px"] <= 25)
    sub = {k: v[ring] for k, v in rows.items()}
    e["pieces within 25 px of the zone"] = describe(sub, marked[ring], len(per), extra)
    out["rose1_dvc"] = e
    out["per_picture"] = "kept out of this file for ROSE; means only"
    g.OUT.mkdir(exist_ok=True)
    (g.OUT / "graders_marks.json").write_text(json.dumps(out, indent=1))

    def show(title, d):
        print(f"\n== {title}: candidates {d['candidate_px_per_picture']:.0f} px per picture, marked {d['marked_px_per_picture']:.0f} ({d['marked_share_of_candidate_length']:.3f})")
        for name, look in sorted(d["looks"].items(), key=lambda kv: -abs(kv[1]["area_under_curve"] - 0.5)):
            cls = "  ".join(f"[{c['low']:g},{c['high']:g}) {c['marked_share']:.2f}" for c in look["by_class"])
            print(f"   {name:13s} AUC {look['area_under_curve']:.3f} half at {look['half_marked_at']:.3f} band {look['quarter_to_three_quarters']:.3f} | {cls}")

    gi = out["giarratano_all"]
    print("giarratano:", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in gi.items() if not isinstance(v, (dict, list))})
    show("giarratano all", gi)
    print("   stroke:", json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in gi["stroke"].items() if k != "by_apparent_width"}))
    for r in gi["stroke"]["by_apparent_width"]:
        print(f"      apparent {r['px_from']}-{r['px_to']} px: share {r['share_of_marked_length']:.2f} stroke {r['stroke_px_median']:.2f} ({r['stroke_px_q25']:.2f}-{r['stroke_px_q75']:.2f})")
    rs = out["rose1_svc"]
    print("\nrose1_svc:", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in rs.items() if not isinstance(v, (dict, list))})
    for key in rs:
        if isinstance(rs[key], dict) and "looks" in rs[key]:
            show(key, rs[key])
    print("   stroke of thick:", json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in rs["stroke of thick"].items() if k != "by_apparent_width"}))
    for r in rs["stroke of thick"]["by_apparent_width"]:
        print(f"      apparent {r['px_from']}-{r['px_to']} px: share {r['share_of_marked_length']:.2f} stroke {r['stroke_px_median']:.2f} ({r['stroke_px_q25']:.2f}-{r['stroke_px_q75']:.2f})")
    rd = out["rose1_dvc"]
    print("\nrose1_dvc:", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in rd.items() if not isinstance(v, (dict, list))})
    print("   label distance from the zone (px):", rd["label_distance_from_the_zone_px"], "from the centre:", rd["label_distance_from_the_centre_px"])
    show("deep, all pieces", rd["all pieces"])
    show("deep, pieces within 25 px of the zone", rd["pieces within 25 px of the zone"])


def line_ends() -> None:
    """Where the graders' centre lines end (ROSE-1 superficial and deep, training parts): at the border, where the centre line that
    the picture shows ends too, or while it goes on (a candidate centre line ahead of the end, within 4 px and 45 degrees of the
    direction of the last 5 px of the line, that no graders' line follows). For the last kind: the look of the line that goes on beside
    the look under the last pixels of the traced line. -> out/line_ends.json"""
    out = {}
    for name in ("rose1_svc", "rose1_dvc"):
        counts = dict(ends=0, at_the_border=0, the_line_goes_on=0, the_line_ends_too=0, lines=0)
        step_on, step_under, z_on, z_under = [], [], [], []
        for s in load_train(name):
            f = front_of(name, s)
            valid = s.valid
            lines = s.centre & valid
            counts["lines"] += ndi.label(lines, structure=gr.EIGHT)[1]
            neighbours = ndi.convolve(lines.astype(np.uint8), np.ones((3, 3), np.uint8), mode="constant") - lines
            ends = lines & (neighbours == 1)
            followed = gr.on_vessel(lines, reach=1)
            free = f.skeleton & ~followed
            step, z = f.step(), f.z()
            lr, lc = np.nonzero(lines)
            fr, fc = np.nonzero(free)
            h, w = lines.shape
            for r, c in zip(*np.nonzero(ends)):
                counts["ends"] += 1
                if min(r, c, h - 1 - r, w - 1 - c) < 3 or not valid[max(r - 3, 0) : r + 4, max(c - 3, 0) : c + 4].all():
                    counts["at_the_border"] += 1
                    continue
                back = (np.hypot(lr - r, lc - c) <= 5.0) & ((lr != r) | (lc != c))
                if back.sum() < 2:
                    continue
                d = np.array([r - lr[back].mean(), c - lc[back].mean()])
                d /= max(np.hypot(*d), 1e-9)
                dr, dc = fr - r, fc - c
                dist = np.hypot(dr, dc)
                ahead = (dist > 0) & (dist <= 4.0) & ((dr * d[0] + dc * d[1]) / np.maximum(dist, 1e-9) >= np.cos(np.pi / 4))
                if ahead.any():
                    counts["the_line_goes_on"] += 1
                    k = f.piece_of[fr[ahead], fc[ahead]]
                    k = k[k >= 0]
                    # the pieces under the last pixels of the traced line: a hand-drawn line lies beside the centre line, so within a pixel
                    near = [f.piece_of[np.clip(lr[back] + a, 0, h - 1), np.clip(lc[back] + b, 0, w - 1)] for a in (-1, 0, 1) for b in (-1, 0, 1)]
                    under = np.concatenate(near)
                    under = under[under >= 0]
                    if len(k) and len(under):
                        step_on.append(float(np.median(step[k]))), step_under.append(float(np.median(step[under])))
                        z_on.append(float(np.median(z[k]))), z_under.append(float(np.median(z[under])))
                else:
                    counts["the_line_ends_too"] += 1
        n = max(counts["ends"], 1)
        out[name] = dict(counts, pictures=25, share_at_the_border=counts["at_the_border"] / n, share_where_the_line_goes_on=counts["the_line_goes_on"] / n, share_where_the_line_ends_too=counts["the_line_ends_too"] / n,
                         where_it_goes_on=dict(n=len(step_on), step_under_the_traced_end_median=float(np.median(step_under)) if step_on else None, step_of_the_line_ahead_median=float(np.median(step_on)) if step_on else None,
                                               share_where_the_line_ahead_is_dimmer=float(np.mean(np.array(step_on) < np.array(step_under))) if step_on else None,
                                               z_under_median=float(np.median(z_under)) if step_on else None, z_ahead_median=float(np.median(z_on)) if step_on else None))
        print(name, json.dumps(out[name]))
    (g.OUT / "line_ends.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"fronts": fronts, "tables": tables, "ends": line_ends}[sys.argv[1]]()
