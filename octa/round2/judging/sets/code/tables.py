"""The tables and numbers of README.md, made from the measurement files (nothing is typed).

    /opt/vev/bin/python -I -B tables.py            -> work/tables.json  (markdown tables and single values by name)
    /opt/vev/bin/python -I -B tables.py readme     -> README.md from code/README_template.md: every {{name}} is
                                                      replaced by the table or value of that name; a name that
                                                      is not known stops the run.

Sources: work/records (builds and renders), work/set_labels.json and work/real_labels.json (measure_labels.py),
work/set_pictures.json and work/real_pictures.json (measure_pictures.py), work/large2 (large2_measure.py,
large2_rule.py), work/registration.json, work/check/summary.txt, work/logs/integrity.json and verify_*.json.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import common as c  # noqa: E402

FAR_SD = 2.0  # a set is called far from the real pictures in a quantity when its median lies this many real SDs from the real median


def load(path: Path) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}


def md(head: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    lines += ["| " + " | ".join(str(v) for v in row) + " |" for row in rows]
    return "\n".join(lines)


def f(value: float | None, digits: int = 3) -> str:
    if value is None or (isinstance(value, float) and not np.isfinite(value)):
        return "-"
    return f"{value:.{digits}f}"


def forms_present() -> list[str]:
    found = sorted({p.name.split("_")[2] for p in c.HOME.glob("r2_*") if p.is_dir()})
    return [x for x in c.FORMS if x in found] + [x for x in found if x not in c.FORMS]


def mean_of(entry: dict | None, label: str, key: str) -> float | None:
    try:
        return entry[label][key]["mean"]
    except (KeyError, TypeError):
        return None


# ----------------------------------------------------------------------------- builds, renders, files


def builds(values: dict) -> str:
    rows = []
    for design in c.DESIGNS:
        nets = [load(p) for p in sorted(c.RECORDS.glob(f"net_{design}_*.json"))]
        if not nets:
            continue
        seg = [n["segments"] for n in nets]
        pm = lambda key: float(np.mean([n["projected_mm_per_mm2"][key] for n in nets]))  # noqa: E731
        renders = [load(p) for p in sorted(c.RECORDS.glob(f"render_{design}_loss_e*.json"))]
        rows.append([design, len(nets), f"{min(seg):,} to {max(seg):,} ({int(np.median(seg)):,})", f(pm("all"), 1), f(pm("capillary"), 1), f(pm("lumen_19p8um_or_more"), 2),
                     f(pm("lumen_9um_or_more_artery_or_vein"), 1), f(float(np.mean([n["cpu_s"] for n in nets])), 0), f(float(np.mean([r["seconds"]["all"] for r in renders])), 0) if renders else "-",
                     f(float(np.max([r["peak_mb"] for r in renders])), 0) if renders else "-", sum(n.get("unsolved_units") or 0 for n in nets)])
        values[f"eyes_built_{design}"] = len(nets)
        for slab, tag in (("0", "svc"), ("1", "dvc")):
            if renders:
                values[f"cap_{tag}_{design}"] = f(float(np.mean([r["info"]["capillary_mm_per_mm2_by_slab"][slab] for r in renders])), 0)
    return md(["design", "eyes", "segments per network (median)", "vessel length in the field, mm/mm2", "of it capillaries", "lumen 19.8 um and more", "arteries and veins of 9 um and more",
               "build, CPU s", "scene, renders and labels of both forms, s", "peak MB of a render", "units without a flow solution"], rows)


def set_files(values: dict) -> str:
    rows = []
    total_files = total_bytes = 0
    for folder in sorted(p for p in c.HOME.glob("r2_*") if p.is_dir()):
        files = [p for p in folder.rglob("*") if p.is_file()]
        size = sum(p.stat().st_size for p in files)
        total_files += len(files)
        total_bytes += size
        meta = load(folder / "meta.json")
        pictures = len(list((folder / "images").glob("*.png")))
        labels = sorted(p.name for p in (folder / "labels").iterdir() if p.is_dir())
        rows.append([f"`{folder.name}`", pictures, ", ".join(labels), meta.get("slab", "no meta.json"), ", ".join(meta.get("meant_for_tests", [])), f(size / 1e6, 1)])
    values["sets_count"] = len(rows)
    values["sets_files"] = f"{total_files:,}"
    values["sets_mb"] = f(total_bytes / 1e6, 0)
    return md(["set", "pictures", "labels", "slab in `meta.json`", "`--tests`", "MB"], rows)


def disk(values: dict) -> None:
    def du(path: Path) -> str:
        done = subprocess.run(["du", "-sm", str(path)], capture_output=True, text=True)
        return done.stdout.split()[0] if done.returncode == 0 and done.stdout else "?"

    values["disk_all_mb"] = du(c.HOME)
    values["disk_work_mb"] = du(c.WORK)
    values["disk_kept_mb"] = du(c.KEPT)
    values["disk_eyes_mb"] = du(c.EYES)
    values["disk_sheets_mb"] = du(c.SHEETS)
    values["disk_code_mb"] = du(c.CODE)
    values["networks_left"] = str(len(list(c.NETWORKS.rglob("*.parquet"))))


# ----------------------------------------------------------------------------- labels beside the real training labels


def label_tables(values: dict) -> dict:
    sets, real = load(c.WORK / "set_labels.json"), load(c.WORK / "real_labels.json")
    out = {}
    if not sets or not real:
        return out
    g = real["giarratano_all"]
    mask_head = ["set", "fraction", "skeleton, mm/mm2", "stroke (area over skeleton), px", "share of the skeleton 1-2 / 3-4 / 5+ px wide", "area kept by a 3 x 3 opening"]

    def mask_row(name: str, e: dict | None) -> list[str]:
        if e is None:
            return [name] + ["-"] * 5
        return [name, f(e["fraction"]["mean"]) + f" (sd {f(e['fraction']['sd'])})", f(e["skeleton_mm_per_mm2"]["mean"], 2), f(e["width_px"]["mean"], 2),
                f"{f(e['share_1_to_2_px']['mean'], 2)} / {f(e['share_3_to_4_px']['mean'], 2)} / {f(e['share_5_px_or_more']['mean'], 2)}", f(e["area_kept_by_3x3_opening"]["mean"], 2)]

    def names(slab: str, suffix: str = "") -> list[str]:
        return [c.set_name(d, form, slab) + suffix for form in forms_present() for d in c.DESIGNS if c.set_name(d, form, slab) + suffix in sets]

    rows = [mask_row("REAL Giarratano, regions 1 to 21 (91 px)", g["all_regions"])] + [mask_row(f"`{n}`, whole pictures", sets[n].get("all")) for n in names("svc")]
    out["labels_all"] = md(mask_head, rows)
    rows = [["REAL, regions with the zone (4) / beside it (17)", f"{f(g['regions_with_the_zone']['fraction']['mean'])} / {f(g['regions_beside_the_zone']['fraction']['mean'])}",
             f"{f(g['regions_with_the_zone']['skeleton_mm_per_mm2']['mean'], 1)} / {f(g['regions_beside_the_zone']['skeleton_mm_per_mm2']['mean'], 1)}",
             f"{f(g['regions_with_the_zone']['width_px']['mean'], 2)} / {f(g['regions_beside_the_zone']['width_px']['mean'], 2)}",
             f"{f(g['regions_with_the_zone']['largest_free_disc_px']['mean'], 1)} / {f(g['regions_beside_the_zone']['largest_free_disc_px']['mean'], 1)}"]]
    for n in names("svc"):
        a, b = sets[n].get("all_region_on_the_fovea"), sets[n].get("all_regions_beside_the_fovea")
        if a and b:
            rows.append([f"`{n}`", f"{f(a['fraction']['mean'])} / {f(b['fraction']['mean'])}", f"{f(a['skeleton_mm_per_mm2']['mean'], 1)} / {f(b['skeleton_mm_per_mm2']['mean'], 1)}",
                         f"{f(a['width_px']['mean'], 2)} / {f(b['width_px']['mean'], 2)}", f"{f(a['largest_free_disc_px']['mean'], 1)} / {f(b['largest_free_disc_px']['mean'], 1)}"])
    out["labels_all_regions"] = md(["`labels/all` in regions of 91 x 91 px: on the fovea / the four beside it", "fraction", "skeleton, mm/mm2", "stroke, px", "largest disc without label, px (radius)"], rows)

    rows = [mask_row("REAL OCTA-500 3 mm, eyes 10301 to 10440", real["octa500_large"])]
    rows += [mask_row(f"`{n}`", sets[n].get("large")) for n in names("inner") + names("inner", "_large2") + names("svc")]
    out["labels_large"] = md(mask_head, rows)

    rows = [mask_row("REAL ROSE-1 superficial `thick_gt`, train 01 to 25", real["rose1_svc_thick"])] + [mask_row(f"`{n}`", sets[n].get("thick")) for n in names("svc")]
    out["labels_thick"] = md(mask_head, rows)

    t, tt = real["rose1_svc_thin"], real["rose1_svc_thick_or_thin"]
    rows = [["REAL ROSE-1 superficial `thin_gt` and `gt`, train 01 to 25", f(t["fraction"]["mean"], 4), f(t["length_mm_per_mm2"]["mean"], 1), f(t["off_thick_mm_per_mm2"]["mean"], 1),
             f(t["share_of_line_pixels_on_thick"]["mean"], 2), f(tt["fraction"]["mean"]) + f" (sd {f(tt['fraction']['sd'])})"]]
    for n in names("svc"):
        e = sets[n].get("thin")
        if e:
            rows.append([f"`{n}`", f(e["fraction"]["mean"], 4), f(e["length_mm_per_mm2"]["mean"], 1), f(e["off_thick_mm_per_mm2"]["mean"], 1), f(e["share_of_line_pixels_on_thick"]["mean"], 2),
                         f(e["thick_or_thin_fraction"]["mean"]) + f" (sd {f(e['thick_or_thin_fraction']['sd'])})"])
    out["labels_thin"] = md(["set", "`thin`: fraction", "length of the lines, mm/mm2", "of it off the thick label", "share of the line pixels on the thick label", "thick or thin, fraction (what `rose1_svc` trains on)"], rows)

    d = real["rose1_dvc_thin"]
    rows = [["REAL ROSE-1 deep, train 01 to 25", f(d["fraction"]["mean"], 4), f(d["grown_fraction"]["mean"]) + f" (sd {f(d['grown_fraction']['sd'])})", f(d["length_mm_per_mm2"]["mean"], 2), "-", "-"]]
    for n in names("dvc"):
        e = sets[n].get("thin")
        design, form = n.split("_")[1], n.split("_")[2]
        recs = [load(p) for p in sorted(c.RECORDS.glob(f"render_{design}_{form}_e*.json"))]
        edge = float(np.mean([r["info"]["ring"]["edge_radius_mm_median"] for r in recs if r["info"]["ring"].get("edge_radius_mm_median") is not None])) * 1000 if recs else None
        if e:
            rows.append([f"`{n}`", f(e["fraction"]["mean"], 4), f(e["grown_fraction"]["mean"]) + f" (sd {f(e['grown_fraction']['sd'])})", f(e["length_mm_per_mm2"]["mean"], 2), f(edge, 0),
                         f"{int(round(e['empty']['mean'] * e['empty']['n']))} of {e['empty']['n']}"])
    span = lambda xs, digits=3: f"{f(min(xs), digits)} to {f(max(xs), digits)}" if xs else "-"  # noqa: E731
    values["thick_or_thin_range"] = span([sets[n]["thin"]["thick_or_thin_fraction"]["mean"] for n in names("svc") if "thin" in sets[n]])
    values["deep_grown_range"] = span([sets[n]["thin"]["grown_fraction"]["mean"] for n in names("dvc") if "thin" in sets[n]])
    values["all_fraction_range"] = span([sets[n]["all"]["fraction"]["mean"] for n in names("svc") if "all" in sets[n]])
    values["large_fraction_range"] = span([sets[n]["large"]["fraction"]["mean"] for n in names("inner") if "large" in sets[n]])
    values["large2_fraction_range"] = span([sets[n]["large"]["fraction"]["mean"] for n in names("inner", "_large2") if "large" in sets[n]])
    out["labels_deep"] = md(["set", "lines: fraction", "grown by one pixel (what `rose1_dvc` trains on)", "lines, mm per mm2 of picture", "edge of the zone, um (median radius of the innermost deep vessels)",
                             "pictures with an empty label"], rows)

    # single values for the sentences: the real mean, and the range of the set means (over all sets of a slab, or over the sets of some designs)
    def over(set_names: list[str], label: str, key: str, digits: int) -> str:
        xs = [sets[n][label][key]["mean"] for n in set_names if label in sets[n] and key in sets[n][label]]
        if not xs:
            return "-"
        return f(xs[0], digits) if f(min(xs), digits) == f(max(xs), digits) else f"{f(min(xs), digits)} to {f(max(xs), digits)}"

    of = lambda designs: [n for n in names("svc") if n.split("_")[1] in designs]  # noqa: E731
    ga, lg, tk = g["all_regions"], real["octa500_large"], real["rose1_svc_thick"]
    values.update(
        all_fraction_real=f(ga["fraction"]["mean"]), all_skel_real=f(ga["skeleton_mm_per_mm2"]["mean"], 1), all_stroke_real=f(ga["width_px"]["mean"], 2),
        all_fraction_ul=over(of(("units", "lobules")), "all", "fraction", 2), all_skel_ul=over(of(("units", "lobules")), "all", "skeleton_mm_per_mm2", 1), all_stroke_ul=over(of(("units", "lobules")), "all", "width_px", 2),
        all_fraction_sf=over(of(("sprouts", "fitted")), "all", "fraction", 2), all_skel_sf=over(of(("sprouts", "fitted")), "all", "skeleton_mm_per_mm2", 1), all_stroke_sf=over(of(("sprouts", "fitted")), "all", "width_px", 2),
        large_fraction_real=f(lg["fraction"]["mean"]), large_skel_real=f(lg["skeleton_mm_per_mm2"]["mean"], 2), large_stroke_real=f(lg["width_px"]["mean"], 2),
        large_skel_range=over(names("inner"), "large", "skeleton_mm_per_mm2", 2), large_stroke_range=over(names("inner"), "large", "width_px", 2),
        large2_skel_range=over(names("inner", "_large2"), "large", "skeleton_mm_per_mm2", 2), large2_stroke_range=over(names("inner", "_large2"), "large", "width_px", 2),
        thick_fraction_real=f(tk["fraction"]["mean"]), thick_skel_real=f(tk["skeleton_mm_per_mm2"]["mean"], 1), thick_stroke_real=f(tk["width_px"]["mean"], 2),
        thick_fraction_range=over(names("svc"), "thick", "fraction", 2), thick_skel_range=over(names("svc"), "thick", "skeleton_mm_per_mm2", 1), thick_stroke_range=over(names("svc"), "thick", "width_px", 2),
        thin_length_real=f(t["length_mm_per_mm2"]["mean"], 1), thin_length_range=over(names("svc"), "thin", "length_mm_per_mm2", 1), thick_or_thin_real=f(tt["fraction"]["mean"]),
        deep_grown_real=f(d["grown_fraction"]["mean"]), deep_length_real=f(d["length_mm_per_mm2"]["mean"], 1), deep_length_range=over(names("dvc"), "thin", "length_mm_per_mm2", 1),
    )
    shares = lambda e: " / ".join(f(e[k]["mean"], 2) for k in ("share_1_to_2_px", "share_3_to_4_px", "share_5_px_or_more"))  # noqa: E731
    values["large_shares_real"] = shares(lg)
    for tag, some in (("large_shares_pilot", names("inner")), ("large2_shares", names("inner", "_large2"))):
        texts = sorted({shares(sets[n]["large"]) for n in some if "large" in sets[n]})
        values[tag] = " and ".join(texts) if texts else "-"
    return out


# ----------------------------------------------------------------------------- pictures beside the real training pictures

PICTURE_ROWS = [
    ("grey_p50", "median grey", 0), ("grey_p01", "grey, 1st percentile", 0), ("grey_p05", "5th percentile", 0), ("grey_p95", "95th percentile", 0), ("grey_p99", "99th percentile", 0),
    ("grey_black_share", "share of pixels at 0", 4), ("grey_saturated_share", "share of pixels at 255", 4), ("grey_levels_used", "grey levels used", 0), ("V", "plateau V of the wide vessels, grey", 0),
    ("grey_p50_rel", "median grey / V", 3), ("plateau_in_z", "V in SDs of the picture above its mean", 2), ("density", "density by the fixed rule (above 0.35 V)", 3),
    ("skeleton_mm_per_mm2", "skeleton of that mask, mm/mm2", 1), ("ridge_mm_per_mm2", "thin ridges, mm/mm2", 2), ("ridge_fwhm_um", "apparent width of a thin ridge, um", 1),
    ("ridges_w15_30_share_of_length", "ridges that look 15 to 30 um wide: share of the ridge length", 2), ("ridges_w15_30_grey_rel_p50", "their grey / V, typical ridge", 3),
    ("ridges_w15_30_grey_rel_p90", "their grey / V, brightest tenth", 3), ("ridges_w15_30_grey_p90_over_p50", "brightest tenth over typical", 3),
    ("ridges_w15_30_height_rel_p50", "their height above the gap beside, in V: typical", 3), ("ridges_w15_30_height_rel_p90", "height: tallest tenth", 3),
    ("ridges_w15_30_z_p50", "their grey in SDs above the mean: typical", 2), ("ridges_w15_30_z_p90", "in SDs: brightest tenth", 2),
    ("ridges_w15_30_standing_out_share", "share of their length as bright as a marked large vessel (1.61 SD)", 3), ("ridges_w15_30_standing_out_mm_per_mm2", "that length, mm/mm2", 2),
    ("zone_area_mm2", "avascular zone by the fixed rule, mm2", 3),
]
REGION_KEYS = {"grey_p50", "grey_p01", "grey_p05", "grey_p95", "grey_p99", "grey_black_share", "grey_levels_used", "V", "grey_p50_rel", "density", "skeleton_mm_per_mm2", "ridge_mm_per_mm2", "ridge_fwhm_um",
               "ridges_w15_30_share_of_length", "ridges_w15_30_grey_rel_p50", "ridges_w15_30_grey_rel_p90", "ridges_w15_30_grey_p90_over_p50", "ridges_w15_30_height_rel_p50", "ridges_w15_30_height_rel_p90",
               "ridges_w15_30_z_p50", "ridges_w15_30_z_p90", "ridges_w15_30_standing_out_share"}


def picture_table(real: dict, sets: dict, slab: str, part: str, far: list, real_name: str, keys: set | None = None) -> str:
    """One row per quantity: the real pictures (median, quartiles), then per form and design the median of the
    set and, in brackets, its distance from the real median in SDs between the real pictures. Bold: far."""
    columns = [(form, design) for form in forms_present() for design in c.DESIGNS if c.set_name(design, form, slab) in sets and part in sets[c.set_name(design, form, slab)]]
    head = ["quantity", f"REAL: median (quartiles), n = {real['n']}"] + [f"{design}, {form}" for form, design in columns]
    rows = []
    for key, text, digits in PICTURE_ROWS:
        if key not in real or (keys is not None and key not in keys):
            continue
        r = real[key]
        row = [text, f"{f(r['median'], digits)} ({f(r['q25'], digits)} to {f(r['q75'], digits)})"]
        for form, design in columns:
            e = sets[c.set_name(design, form, slab)][part].get(key)
            if e is None:
                row.append("-")
                continue
            if r["sd"] < 0.02 * abs(r["median"]) or r["sd"] <= 0:
                # the real pictures do not vary in this quantity (the top of the scale of OCTA-500, a percentile at grey 0): no distance in SDs;
                # far then means more than 5 % of the real median away (more than 2 grey levels where that median is 0)
                apart = abs(e["median"] - r["median"]) > (0.05 * abs(r["median"]) if r["median"] else 2.0)
                cell = f"{f(e['median'], digits)} (n.v.)"
                distance = float("nan")
            else:
                distance = (e["median"] - r["median"]) / r["sd"]
                apart = abs(distance) >= FAR_SD
                cell = f"{f(e['median'], digits)} ({distance:+.1f})"
            if apart:
                cell = f"**{cell}**"
                far.append(dict(real=real_name, set=c.set_name(design, form, slab), quantity=text, real_median=r["median"], real_sd=r["sd"], set_median=e["median"], distance_sd=distance))
            row.append(cell)
        rows.append(row)
    return md(head, rows)


def picture_tables(values: dict) -> dict:
    real, sets = load(c.WORK / "real_pictures.json"), load(c.WORK / "set_pictures.json")
    out = {}
    if not real or not sets:
        return out
    far: list = []
    key = lambda start: next(k for k in real if k.startswith(start))  # noqa: E731
    out["pictures_inner"] = picture_table(real[key("octa500_3m")], sets, "inner", "pictures", far, "OCTA-500 training part")
    out["pictures_svc"] = picture_table(real[key("rose1_svc training part (25 scans)")], sets, "svc", "pictures", far, "ROSE-1 superficial, training folder")
    out["pictures_dvc"] = picture_table(real[key("rose1_dvc")], sets, "dvc", "pictures", far, "ROSE-1 deep, training folder")
    out["pictures_regions"] = picture_table(real[key("giarratano regions 1 to 21, superficial")], sets, "svc", "regions", far, "Giarratano regions 1 to 21", REGION_KEYS)
    out["pictures_regions_beside"] = picture_table(real[key("giarratano regions 1 to 21 beside")], sets, "svc", "regions_beside_the_zone", far, "Giarratano regions 1 to 21 beside the zone", REGION_KEYS)
    # single values for the sentences of section 6.5: the real median, and per form the range of the set medians over the designs
    short = {"grey": ("grey_p50", 0), "greyrel": ("grey_p50_rel", 2), "density": ("density", 2), "skel": ("skeleton_mm_per_mm2", 1), "ridges": ("ridge_mm_per_mm2", 1), "levels": ("grey_levels_used", 0),
             "vz": ("plateau_in_z", 2), "width": ("ridge_fwhm_um", 1), "out": ("ridges_w15_30_standing_out_mm_per_mm2", 1), "outshare": ("ridges_w15_30_standing_out_share", 2),
             "typ": ("ridges_w15_30_grey_rel_p50", 2), "top": ("ridges_w15_30_grey_p90_over_p50", 2), "height": ("ridges_w15_30_height_rel_p50", 2), "p95": ("grey_p95", 0), "v": ("V", 0),
             "zone": ("zone_area_mm2", 2), "black": ("grey_black_share", 3), "zp90": ("ridges_w15_30_z_p90", 2)}
    for tag, start, slab, part in (("inner", "octa500_3m", "inner", "pictures"), ("svc", "rose1_svc training part (25 scans)", "svc", "pictures"), ("dvc", "rose1_dvc", "dvc", "pictures"),
                                   ("reg", "giarratano regions 1 to 21, superficial", "svc", "regions"), ("regb", "giarratano regions 1 to 21 beside", "svc", "regions_beside_the_zone")):
        r = real[key(start)]
        for name, (quantity, digits) in short.items():
            if quantity not in r:
                continue
            values[f"pr_{tag}_{name}"] = f(r[quantity]["median"], digits)
            for form in forms_present():
                medians = [sets[c.set_name(d, form, slab)][part][quantity]["median"] for d in c.DESIGNS
                           if c.set_name(d, form, slab) in sets and part in sets[c.set_name(d, form, slab)] and quantity in sets[c.set_name(d, form, slab)][part]]
                if medians:
                    values[f"pv_{tag}_{form}_{name}"] = f(medians[0], digits) if f(min(medians), digits) == f(max(medians), digits) else f"{f(min(medians), digits)} to {f(max(medians), digits)}"
                for d in c.DESIGNS:  # the distance of one set from the real median, in SDs between the real pictures (signed, as in the tables)
                    name_of_set = c.set_name(d, form, slab)
                    if name_of_set in sets and part in sets[name_of_set] and quantity in sets[name_of_set][part] and r[quantity]["sd"] > 0:
                        values[f"pd_{tag}_{form}_{d}_{name}"] = f"{(sets[name_of_set][part][quantity]['median'] - r[quantity]['median']) / r[quantity]['sd']:+.1f}"
                for group, designs in (("ul", ("units", "lobules")), ("sf", ("sprouts", "fitted"))):  # the same for two designs at a time, where the designs part
                    some = [sets[c.set_name(d, form, slab)][part][quantity]["median"] for d in designs
                            if c.set_name(d, form, slab) in sets and part in sets[c.set_name(d, form, slab)] and quantity in sets[c.set_name(d, form, slab)][part]]
                    if some:
                        values[f"pg_{tag}_{form}_{group}_{name}"] = f(some[0], digits) if f(min(some), digits) == f(max(some), digits) else f"{f(min(some), digits)} to {f(max(some), digits)}"
    by_set: dict = {}
    for item in far:
        by_set.setdefault((item["real"], item["set"]), []).append(item)
    lines = []
    for (real_name, name), items in sorted(by_set.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        order = sorted(items, key=lambda i: -(abs(i["distance_sd"]) if np.isfinite(i["distance_sd"]) else 1e9))
        lines.append(f"- `{name}` against {real_name}: " + "; ".join(f"{i['quantity']} {i['set_median']:.3g} against {i['real_median']:.3g} (" + (f"{i['distance_sd']:+.1f} SD" if np.isfinite(i["distance_sd"]) else "n.v.") + ")"
                                                                      for i in order))
    out["pictures_far"] = "\n".join(lines) if lines else "(none)"
    values["pictures_far_count"] = len(far)
    c.write_json(c.WORK / "pictures_far.json", far)
    return out


# ----------------------------------------------------------------------------- the second rule


def quantiles(x: np.ndarray, w: np.ndarray, q: list[float]) -> list[float]:
    order = np.argsort(x)
    cum = np.cumsum(w[order]) - 0.5 * w[order]
    return [float(v) for v in np.interp(np.array(q) * w.sum(), cum, x[order])]


def along(prefix: str, d, eye_index: dict | None) -> dict | None:
    """Looks of the vessels under a label, from the rows of large2_measure (A or E)."""
    if f"{prefix}_pixels" not in d.files:
        return None
    n, width, stroke, grey = d[f"{prefix}_pixels"], d[f"{prefix}_width_um"], d[f"{prefix}_stroke_px"], d[f"{prefix}_grey"]
    eye = d[f"{prefix}_eye"].astype(int)
    k = eye if eye_index is None else np.array([eye_index[int(s)] for s in eye])
    z = (grey - d["eye_mean"][k]) / d["eye_sd"][k]
    ok = np.isfinite(width) & np.isfinite(z)
    shares = [float(n[ok & (width >= a) & (width < b)].sum() / n[ok].sum()) for a, b in zip([0, 20, 25, 30, 35, 40, 50], [20, 25, 30, 35, 40, 50, 999])]
    s_ok = np.isfinite(stroke)
    return dict(pieces=int(len(n)), measured=float(ok.mean()), px_per_eye=float(n.sum() / len(d["eye_mean"])), width_shares=shares, width_q=quantiles(width[ok], n[ok], [0.1, 0.25, 0.5, 0.75, 0.9]),
                z_q=quantiles(z[ok], n[ok], [0.05, 0.1, 0.25, 0.5, 0.75, 0.9]), stroke_median=float(np.median(stroke[s_ok])), stroke_mean=float(np.average(stroke[s_ok], weights=n[s_ok])),
                stroke_q=[float(v) for v in np.percentile(stroke[s_ok], [25, 75])], below_z_star=None)


LINES_SHOWN_ROWS = [("all", "all"), ("w0_20", "looking under 20 um wide"), ("w20_25", "20 to 25 um"), ("w25_30", "25 to 30 um"), ("w30_35", "30 to 35 um"), ("w35_40", "35 to 40 um"), ("w40_50", "40 to 50 um"),
                    ("w50_999", "50 um and more"), ("z_dim", "ridge under 1.0 SD above the mean"), ("z_mid", "1.0 to 1.61 SD"), ("z_bright", "1.61 SD and more (where the graders mark a large vessel)"),
                    ("z_bright_thin", "of those: looking under 30 um wide")]


def lines_shown(d, eye_index: dict | None) -> dict:
    width, grey, n = d["picture_width_um"], d["picture_grey"], d["picture_pixels"]
    eye = d["picture_eye"].astype(int)
    k = eye if eye_index is None else np.array([eye_index[int(s)] for s in eye])
    z = (grey - d["eye_mean"][k]) / d["eye_sd"][k]
    pictures = len(d["eye_mean"])
    out = {"all": float(n.sum() / pictures)}
    for low, high in ((0, 20), (20, 25), (25, 30), (30, 35), (35, 40), (40, 50), (50, 999)):
        out[f"w{low}_{high}"] = float(n[(width >= low) & (width < high)].sum() / pictures)
    out.update(z_dim=float(n[z < 1.0].sum() / pictures), z_mid=float(n[(z >= 1.0) & (z < 1.61)].sum() / pictures), z_bright=float(n[z >= 1.61].sum() / pictures),
               z_bright_thin=float(n[(z >= 1.61) & (width < 30)].sum() / pictures))
    return out


def large2_tables(values: dict) -> dict:
    out = {}
    rule = load(c.WORK / "large2" / "rule.json")
    if not rule:
        return out
    real = rule["real"]
    values.update(z_star=rule["Z_STAR"], stroke_margin=rule["STROKE_MARGIN_PX"])
    out["large2_looks"] = md(["what of a vessel in the picture", "area under the curve for \"the graders marked it\"", "half marked at", "from a quarter to three quarters over", "length on the wrong side of the best cut",
                              "SD of the cut between eyes, in units of that band"],
                             [[name, f(row["area_under_curve"]), f(row["half_marked_at"], 3), f(row["quarter_to_three_quarters"], 3), f(row["length_on_the_wrong_side"]), f(row["per_eye_cut_sd_in_bands"], 2)]
                              for name, row in real["looks"].items()])
    out["large2_marked_by_z"] = md(["grey on the ridge, SDs of the picture above its mean", "length of centre lines per picture, px", "share that the graders marked"],
                                   [[("below " + f(r["z_to"], 2)) if r["z_from"] < -1 else (f(r["z_from"], 2) + (" and more" if r["z_to"] > 8 else " to " + f(r["z_to"], 2))), f(r["length_px_per_eye"], 0), f(r["marked_share"])]
                                    for r in real["marked_share_by_z"]])
    out["large2_marked_by_width"] = md(["apparent width, um", "length of centre lines per picture, px", "share that the graders marked"],
                                       [[("under " + str(r["um_to"])) if r["um_from"] == 0 else (str(r["um_from"]) + (" and more" if r["um_to"] > 900 else " to " + str(r["um_to"]))), f(r["length_px_per_eye"], 0), f(r["marked_share"])]
                                        for r in real["marked_share_by_apparent_width"]])
    out["large2_stroke"] = md(["apparent width of the vessel under the graders' skeleton, um", "share of the labelled length", "the graders' stroke across it, px: median (quartiles)", "the rule: apparent width - margin, px"],
                              [[str(r["um_from"]) + (" and more" if r["um_to"] > 900 else " to " + str(r["um_to"])), f(r["share_of_labelled_length"]), f"{f(r['stroke_px_median'], 2)} ({f(r['stroke_px_q25'], 2)} to {f(r['stroke_px_q75'], 2)})",
                                f(max((0.5 * (r["um_from"] + min(r["um_to"], 80))) / c.PIXEL_UM - rule["STROKE_MARGIN_PX"], 1.0), 2)] for r in real["stroke"]["by_apparent_width"]])
    values.update(
        real_auc_z=f(real["looks"]["z: (grey on the ridge - mean of the picture) / SD of the picture"]["area_under_curve"]), real_auc_width=f(real["looks"]["apparent width, um"]["area_under_curve"]),
        real_marked_share=f(real["marked_share_of_candidate_length"]), real_pieces_picture=f"{real['pieces_of_picture_centre_lines']:,}", real_pieces_label=f"{real['pieces_of_label_skeleton']:,}",
        stroke_rms_margin=f(real["stroke"]["rms_error_px"]["width_minus_margin"], 2), stroke_rms_ratio=f(real["stroke"]["rms_error_px"]["ratio_times_width"], 2),
        stroke_rms_one_width=f(real["stroke"]["rms_error_px"]["one_width_of_2p3_px"], 2), stroke_ratio=f(real["stroke"]["ratio_median"], 2),
        real_share_below_z_star=f(real["labelled_length_by_look"]["share_below_z_star"]),
        real_width_q10=f(real["labelled_length_by_look"]["apparent_width_um_percentiles_10_25_50_75_90"][0], 1),
        real_width_q25=f(real["labelled_length_by_look"]["apparent_width_um_percentiles_10_25_50_75_90"][1], 1),
        cut_corr_v=f(real["per_eye_cut_in_grey"]["correlation"]["plateau_V"], 2), cut_corr_mean=f(real["per_eye_cut_in_grey"]["correlation"]["mean"], 2),
        cut_corr_sd=f(real["per_eye_cut_in_grey"]["correlation"]["sd"], 2), cut_corr_bed=f(real["per_eye_cut_in_grey"]["correlation"]["typical_thin_ridge"], 2),
    )
    tried = load(c.WORK / "large2" / "try_real.json")
    if tried:
        a, g, o, s = tried["the_rule_on_the_pictures"], tried["the_graders"], tried["the_graders_own_choice_of_pieces_drawn_by_the_rule"], tried["agreement"]
        row = lambda name, e, dice: [name, f(e["fraction"]["mean"], 4) + f" (sd {f(e['fraction']['sd'], 4)})", f(e["skeleton_mm_per_mm2"]["mean"], 2), f(e["width_px"]["mean"], 2),  # noqa: E731
                                     f"{f(e['share_1_to_2_px']['mean'], 2)} / {f(e['share_3_to_4_px']['mean'], 2)} / {f(e['share_5_px_or_more']['mean'], 2)}", dice]
        out["large2_try_real"] = md(["on the 140 training pictures", "fraction", "skeleton, mm/mm2", "stroke (area over skeleton), px", "share of the skeleton 1-2 / 3-4 / 5+ px wide", "Dice with the graders' label"],
                                    [row("the graders' label", g, "1"), row("the rule on the picture alone", a, f"{f(s['dice']['mean'])} (sd {f(s['dice']['sd'])}); precision {f(s['precision']['mean'], 2)}, recall {f(s['recall']['mean'], 2)}"),
                                     row("the pieces that the graders marked, drawn by the rule's stroke", o, f(o["dice_with_the_graders"]["mean"]))])
        values.update(try_real_dice=f(s["dice"]["mean"]), try_real_fraction=f(a["fraction"]["mean"], 4), try_real_carried_dice=f(o["dice_with_the_graders"]["mean"]))
    r = rule.get("rendered")
    if r:
        back = r["read_back"]
        zname = "z: (grey on the ridge - mean of the picture) / SD of the picture"
        values.update(d_star_sd=f(r["d_star_sd_over_pictures_drawn_again"], 2), d_star_sd_from_z=f(r["d_star_sd_from_the_real_half_point"], 2), z_star_sd=f(rule["z_star_sd_over_eyes_drawn_again"], 3),
                      per_set_d_star=", ".join(f"{k.split('_')[0]} {f(v['d_star'], 1)} um" for k, v in r["per_set"].items()))
        values.update(d_star=r["D_STAR_UM"], width_w0=r["WIDTH_W0_UM"], width_a=r["WIDTH_A"], z_at_pilot_cut=f(r["z_shown_at_the_pilot_cut"], 2), z_at_d_star=f(r["z_shown_at_d_star"], 2),
                      width_fit_rms=f(r["width_fit_residual_um"]["rms"], 2), pilot_half=f(back["pilot_rule"]["half_marked_at"], 2), second_half=f(back["second_rule"]["half_marked_at"], 2),
                      calibration_pictures=r["pictures"], second_marked_px=f(back["second_rule"]["marked_px_per_picture"], 0), pilot_marked_px=f(back["pilot_rule"]["marked_px_per_picture"], 0),
                      real_marked_px=f(real["marked_candidate_px_per_eye"], 0),
                      second_over_real_length=f(back["second_rule"]["marked_px_per_picture"] / real["marked_candidate_px_per_eye"], 2),
                      pilot_over_real_length=f(back["pilot_rule"]["marked_px_per_picture"] / real["marked_candidate_px_per_eye"], 2))
        row = lambda name, e, px, share: [name, f(e["half_marked_at"], 2), f(e["quarter_to_three_quarters"], 2), f(e["area_under_curve"]), f(e["length_on_the_wrong_side"]), f(share), f(px, 0)]  # noqa: E731
        out["large2_read_back"] = md(["label, read from the pictures: pieces of every centre line that a picture shows, marked or not", "half marked at, SDs above the mean", "from a quarter to three quarters over",
                                      "area under the curve", "length on the wrong side of the best cut", "marked share of the length of centre lines", "marked length per picture, px of path"],
                                     [row("REAL: the graders, OCTA-500 training part (140 pictures)", real["looks"][zname], real["marked_candidate_px_per_eye"], real["marked_share_of_candidate_length"]),
                                      row(f"rendered ({r['pictures']} pictures): arteries and veins from {r['D_STAR_UM']} um (the second rule)", back["second_rule"], back["second_rule"]["marked_px_per_picture"], back["second_rule"]["marked_share_of_length"]),
                                      row(f"rendered: arteries and veins from 19.8 um (the pilot's cut)", back["pilot_rule"], back["pilot_rule"]["marked_px_per_picture"], back["pilot_rule"]["marked_share_of_length"])])
        cuts = load(c.WORK / "large2" / "cuts.json")
        if cuts:
            real_px, real_fraction = cuts["graders_marked_px_per_picture"], cuts["graders_label_fraction"]
            out["large2_cuts"] = md(["lumen cut, um", "centre lines of the pictures that such a label marks, px per picture", "against the graders'", "half marked at, SDs above the mean"]
                                    + [f"label fraction, {k.split('_')[0]}" for k in cuts["rows"][0]["label"]] + ["against the graders' fraction", "vessel in the label, mm/mm2"],
                                    [[f(x["cut_um"], 1) + (" (the second rule)" if abs(x["cut_um"] - r["D_STAR_UM"]) < 1e-9 else " (the pilot's cut)" if abs(x["cut_um"] - 19.8) < 1e-9 else ""),
                                      f(x["read_back"]["marked_px_per_picture"], 0), f(x["read_back"]["marked_px_per_picture"] / real_px, 2) + " x", f(x["read_back"]["half_marked_at"], 2)]
                                     + [f(v["fraction"], 4) for v in x["label"].values()] + [f(x["label_fraction_mean"] / real_fraction, 2) + " x", " / ".join(f(v["mm_per_mm2"], 2) for v in x["label"].values())]
                                     for x in cuts["rows"]])
            values.update(cut_of_the_graders_length=f(cuts["cut_that_marks_the_graders_length_um"], 1), cut_of_the_graders_fraction=f(cuts["cut_that_covers_the_graders_fraction_um"], 1),
                          half_at_the_graders_length=f(cuts["half_point_at_the_cut_of_the_graders_length"], 2), half_at_the_graders_fraction=f(cuts["half_point_at_the_cut_of_the_graders_fraction"], 2))
        out["large2_cut_curve"] = md(["lumen cut of the label, um"] + [f(x["cut_um"], 1) for x in back["curve"] if abs(x["cut_um"] - round(x["cut_um"])) < 1e-9],
                                     [["half marked at, SDs above the mean"] + [f(x["half_marked_at"], 2) for x in back["curve"] if abs(x["cut_um"] - round(x["cut_um"])) < 1e-9]])
        out["large2_by_lumen"] = md(["lumen of an artery or vein, um", "pieces", "grey on its ridge, SDs above the mean (median)", "share at 1.61 SD or more", "grey / V", "apparent width, um: median (quartiles)",
                                     "width of the fitted curve", "stroke of the rule, px", "noise-free signal of the renderer", "apparent width in the noise-free signal"],
                                    [[f"{x['lumen_from']} to {x['lumen_to']}" if x["lumen_to"] < 200 else f"{x['lumen_from']} and more", x["pieces"], f(x["z_median"], 2), f(x["share_at_z_star_or_above"], 2), f(x["grey_over_v_median"], 3),
                                      f"{f(x['width_um_median'], 1)} ({f(x['width_um_q25'], 1)} to {f(x['width_um_q75'], 1)})", f(float(np.hypot(r["WIDTH_W0_UM"], r["WIDTH_A"] * x["lumen_median"])), 1),
                                      f(max(float(np.hypot(r["WIDTH_W0_UM"], r["WIDTH_A"] * x["lumen_median"])) / c.PIXEL_UM - rule["STROKE_MARGIN_PX"], 1.0), 2), f(x["noise_free_signal_median"], 3),
                                      f(x["noise_free_width_um_median"], 1)] for x in r["by_lumen"]])
        values["sim_width_floor"] = f(min(x["width_um_median"] for x in r["by_lumen"]), 0)
        for key, value in r["d_star_by_other_readings_of_the_look"].items():
            if key.startswith("grey / plateau V"):
                values["d_star_grey_over_v"] = f(value, 1)
            if key.startswith("between the thin ridges"):
                values["d_star_two_anchor"] = f(value, 1)
        out["large2_other_readings"] = md(["reading of \"as bright as the vessels of which the graders marked half\"", "lumen at which the rendered pictures show it, um"],
                                          [[k, f(v, 1)] for k, v in r["d_star_by_other_readings_of_the_look"].items()])
        out["large2_pictures"] = md(["pictures", "plateau V", "mean", "SD", "typical thin ridge", "V in SDs above the mean", "thin ridge in SDs above the mean", "lumen shown at 1.61 SD, um"],
                                    [["REAL OCTA-500, training part (medians of 140)", f(real["picture"]["V"], 0), f(real["picture"]["mean"], 1), f(real["picture"]["sd"], 1), f(real["picture"]["typical_thin_ridge"], 1),
                                      f(real["picture"]["plateau_in_z"], 2), f(real["picture"]["thin_ridge_in_z"], 2), "-"]]
                                    + [[f"`r2_{k}_inner` ({v['eyes']} eyes)", f(v["picture"]["V"], 0), f(v["picture"]["mean"], 1), f(v["picture"]["sd"], 1), f(v["picture"]["typical_thin_ridge"], 1),
                                        f(v["picture"]["plateau_in_z"], 2), f(v["picture"]["thin_ridge_in_z"], 2), f(v["d_star"], 1)] for k, v in r["per_set"].items()])
    # the look of what each label holds: real graders, pilot's rule, second rule
    rows = []
    real_file = c.WORK / "large2" / "real_pieces.npz"
    if real_file.exists():
        with np.load(real_file) as d:
            a = along("label", d, None)
        rows.append(("REAL: the graders' label, OCTA-500 training part", a))
    for path in sorted((c.WORK / "large2").glob("sim_*.npz")):
        with np.load(path) as d:
            if "eye_eye" not in d.files:
                continue
            index = {int(s): i for i, s in enumerate(d["eye_eye"])}
            for name in ("pilot", "large2"):
                e = along(f"label_{name}", d, index)
                if e is not None:
                    rows.append((f"`r2_{path.stem[4:]}_inner`, " + ("the pilot's rule" if name == "pilot" else "the second rule"), e))
    if rows:
        span3 = lambda xs, digits: f(xs[0], digits) if f(min(xs), digits) == f(max(xs), digits) else f"{f(min(xs), digits)} to {f(max(xs), digits)}"  # noqa: E731
        under25 = lambda e: e["width_shares"][0] + e["width_shares"][1]  # noqa: E731
        for tag, pick in (("real", lambda n: n.startswith("REAL")), ("second", lambda n: n.endswith("the second rule")), ("pilot", lambda n: n.endswith("the pilot's rule"))):
            some = [e for n, e in rows if pick(n)]
            if some:
                values[f"label_width_q50_{tag}"] = span3([e["width_q"][2] for e in some], 0)
                values[f"label_width_q10_{tag}"] = span3([e["width_q"][0] for e in some], 0)
                values[f"label_under25_{tag}"] = span3([under25(e) for e in some], 2)
                values[f"label_z_q05_{tag}"] = span3([e["z_q"][0] for e in some], 2)
        out["large2_label_looks"] = md(["label", "skeleton pieces per picture, px", "share of the labelled length by apparent width: under 20 / 20-25 / 25-30 / 30-35 / 35-40 / 40-50 / 50+ um",
                                        "apparent width, um: 10th, 25th, 50th, 75th, 90th percentile", "grey on the ridge in SDs above the mean: 5th, 10th, 25th, 50th, 75th, 90th", "stroke across the skeleton, px: median (quartiles); mean"],
                                       [[name, f(e["px_per_eye"], 0), " / ".join(f(v, 2) for v in e["width_shares"]), ", ".join(f(v, 1) for v in e["width_q"]), ", ".join(f(v, 2) for v in e["z_q"]),
                                         f"{f(e['stroke_median'], 2)} ({f(e['stroke_q'][0], 2)} to {f(e['stroke_q'][1], 2)}); {f(e['stroke_mean'], 2)}"] for name, e in rows])
    # the centre lines that the pictures themselves show, by look: real beside rendered (B and C of large2_measure)
    shown = []
    if real_file.exists():
        with np.load(real_file) as d:
            shown.append(("REAL OCTA-500, training part", lines_shown(d, None)))
    for path in sorted((c.WORK / "large2").glob("sim_*.npz")):
        with np.load(path) as d:
            if "eye_eye" in d.files:
                shown.append((f"`r2_{path.stem[4:]}_inner`", lines_shown(d, {int(s): i for i, s in enumerate(d["eye_eye"])})))
    if len(shown) > 1:
        head = ["centre lines that a picture shows, px of path per picture"] + [name for name, _ in shown]
        rows = [[text] + [f(e[key], 0) + (f" ({e[key] / shown[0][1][key]:.2f} x)" if i else "") for i, (_, e) in enumerate(shown)] for key, text in LINES_SHOWN_ROWS]
        out["large2_lines_shown"] = md(head, rows)
        wide = lambda e: e["w25_30"] + e["w30_35"] + e["w35_40"] + e["w40_50"]  # noqa: E731
        ratios_wide = [wide(e) / wide(shown[0][1]) for _, e in shown[1:]]
        ratios_bright = [e["z_bright"] / shown[0][1]["z_bright"] for _, e in shown[1:]]
        ratios_all = [e["all"] / shown[0][1]["all"] for _, e in shown[1:]]
        span = lambda xs: f(min(xs), 2) if max(xs) - min(xs) < 0.005 else f"{f(min(xs), 2)} to {f(max(xs), 2)}"  # noqa: E731
        values["trees_measured"] = (f"the inner pictures of {' and '.join(n.strip('`').split('_')[1] for n, _ in shown[1:])} (form loss) show {span(ratios_all)} times the length of centre lines of the OCTA-500 "
                                    f"training pictures, {span(ratios_wide)} times the length that looks 25 to 50 um wide, and {span(ratios_bright)} times the length that is as bright as the vessels "
                                    f"the graders mark (section 6.1).")
    sim = load(c.WORK / "large2" / "try_sim.json")
    if sim:
        span2 = lambda xs, digits=3: f(xs[0], digits) if max(xs) - min(xs) < 0.5 * 10**-digits else f"{f(min(xs), digits)} and {f(max(xs), digits)}"  # noqa: E731
        values["try_sim_dice"] = span2([v["dice_with_the_label"]["mean"] for v in sim.values()])
        values["try_sim_dice_pilot"] = span2([v["dice_with_the_pilot_label"]["mean"] for v in sim.values()])
        values["try_sim_fraction_picture"] = span2([v["fraction_rule_on_the_picture"]["mean"] for v in sim.values()], 4)
        values["try_sim_fraction_label"] = span2([v["fraction_label"]["mean"] for v in sim.values()], 4)
        out["large2_try_sim"] = md(["set", "the label marks", "the rule on the stored picture alone marks", "Dice of the two", "precision / recall of the picture's marks against the label", "Dice of the picture's marks with the pilot's label"],
                                   [[f"`{k}`", f(v["fraction_label"]["mean"], 4), f(v["fraction_rule_on_the_picture"]["mean"], 4), f"{f(v['dice_with_the_label']['mean'])} (sd {f(v['dice_with_the_label']['sd'])})",
                                     f"{f(v['precision']['mean'], 2)} / {f(v['recall']['mean'], 2)}", f(v["dice_with_the_pilot_label"]["mean"])] for k, v in sim.items()])
    rows = []
    for design, form in (("units", "loss"), ("sprouts", "loss")):
        lab = load(c.WORK / "large2" / f"labels_{design}_{form}.json")
        if lab:
            eyes = lab["eyes"].values()
            m = lambda key: float(np.mean([e[key] for e in eyes]))  # noqa: E731
            rows.append([f"`{lab['set']}`", len(lab["eyes"]), f(m("mm_per_mm2"), 2), f(m("mm_per_mm2_pilot_cut"), 2), f(m("stroke_px_mean"), 2), f(m("fraction"), 4), f(m("fraction_pilot_rule"), 4), f(m("dice_with_pilot_rule")),
                         sum(e["capillary_pieces"] for e in eyes), f(m("share_of_the_label_skeleton_on_visible_centre_lines"))])
    labs = [load(c.WORK / "large2" / f"labels_{design}_{form}.json") for design, form in (("units", "loss"), ("sprouts", "loss"))]
    labs = [lab for lab in labs if lab]
    if labs:
        mean_of_key = lambda lab, key: float(np.mean([e[key] for e in lab["eyes"].values()]))  # noqa: E731
        pair = lambda key, digits: " and ".join(f(mean_of_key(lab, key), digits) for lab in labs)  # noqa: E731
        values.update(large2_mm=pair("mm_per_mm2", 2), pilot_mm=pair("mm_per_mm2_pilot_cut", 2), large2_fraction=pair("fraction", 4), pilot_fraction=pair("fraction_pilot_rule", 4),
                      large2_stroke_mean=pair("stroke_px_mean", 2), large2_dice_with_pilot=pair("dice_with_pilot_rule", 3), large2_on_visible=pair("share_of_the_label_skeleton_on_visible_centre_lines", 3),
                      large2_designs=" and ".join(lab["set"].split("_")[1] for lab in labs))
    if rows:
        out["large2_sets"] = md(["set", "eyes", "vessel in the label, mm/mm2 (true length)", "above the pilot's cut of 19.8 um", "stroke, px (mean by length)", "label fraction", "the pilot's rule on the same eyes", "Dice of the two labels",
                                 "capillary pieces in the label", "share of the label's skeleton on the renderer's `visible_all`"], rows)
    return out


# ----------------------------------------------------------------------------- checks


def check_tables(values: dict) -> dict:
    out = {}
    reg = load(c.WORK / "registration.json")
    if reg:
        rows = []
        faults = 0
        for name in sorted(reg):
            faults += len(reg[name]["faults"])
            for label, e in reg[name]["labels"].items():
                if "shift_rows_px" not in e:
                    rows.append([f"`{name}`", label, e["pictures"], e["empty_labels"]] + ["-"] * 7)
                    continue
                rows.append([f"`{name}`", label, e["pictures"], e["empty_labels"], e["fails_whole_pixel_test"], f"{e['renderer_dx_px']['odd']:+.3f} / {e['renderer_dx_px']['even']:+.3f}",
                             f"{e['renderer_dy_px']['odd']:+.3f} / {e['renderer_dy_px']['even']:+.3f}", f"{f(e['renderer_dx_px']['largest'], 2)}, {f(e['renderer_dy_px']['largest'], 2)}",
                             f"{e['shift_rows_px']['odd']:+.2f} / {e['shift_rows_px']['even']:+.2f}; {e['shift_cols_px']['odd']:+.2f} / {e['shift_cols_px']['even']:+.2f}", e["fits_the_flipped_picture_as_well"],
                             f"{e['stands_out_sd']:+.2f} / {e['stands_out_on_next_eye_sd']:+.2f}" + (f" / {e['stands_out_on_superficial_picture_sd']:+.2f}" if "stands_out_on_superficial_picture_sd" in e else "")])
        out["registration"] = md(["set", "label", "pictures", "empty labels", "fail the whole-pixel test", "shift of the label by correlation, columns, px: odd / even seeds", "rows: odd / even", "largest of any picture: columns, rows",
                                  "shift by the grey under the label (the pilot's fit), px: rows odd / even; columns odd / even", "labels that fit the flipped picture as well",
                                  "picture under the label against 3 px beside it, SD: own picture / next eye's / (deep) the superficial picture"], rows)
        values["registration_faults"] = faults
        values["registration_sets"] = len(reg)
        values["registration_largest_px"] = f(max(max(e["renderer_dx_px"]["largest"], e["renderer_dy_px"]["largest"]) for s in reg.values() for e in s["labels"].values() if "renderer_dx_px" in e), 2)
        values["registration_fail_whole_pixel"] = sum(e.get("fails_whole_pixel_test", 0) for s in reg.values() for e in s["labels"].values())
        values["registration_labels_checked"] = f"{sum(e['pictures'] - e['empty_labels'] for s in reg.values() for e in s['labels'].values()):,}"
        # the mean shifts: masks, and the one-pixel line labels (thin), whose small offset the mirror of the even seeds turns in the columns
        lines_ = [e for s_ in reg.values() for label, e in s_["labels"].items() if label == "thin" and "renderer_dx_px" in e]
        masks_ = [e for s_ in reg.values() for label, e in s_["labels"].items() if label != "thin" and "renderer_dx_px" in e]
        if lines_ and masks_:
            cols = [abs(e["renderer_dx_px"][g]) for e in lines_ for g in ("odd", "even")]
            rows_ = [e["renderer_dy_px"][g] for e in lines_ for g in ("odd", "even")]
            values.update(reg_mask_largest_mean=f(max(abs(e[k][g]) for e in masks_ for k in ("renderer_dx_px", "renderer_dy_px") for g in ("odd", "even")), 3),
                          reg_thin_cols=f"{f(min(cols), 2)} to {f(max(cols), 2)}", reg_thin_rows=f"{min(rows_):+.2f} to {max(rows_):+.2f}", reg_thin_labels=len(lines_),
                          reg_thin_sign_turns=sum(e["renderer_dx_px"]["odd"] * e["renderer_dx_px"]["even"] < 0 for e in lines_),
                          reg_thin_rows_same_side=sum(e["renderer_dy_px"]["odd"] * e["renderer_dy_px"]["even"] > 0 for e in lines_))
    summary = c.WORK / "check" / "summary.txt"
    if summary.exists():
        lines = [line for line in summary.read_text().splitlines() if line.startswith("r2_")]
        values["harness_checked"] = len(lines)
        values["harness_passed"] = sum(": exit 0:" in line for line in lines)
        out["harness_check"] = "\n".join("    " + line for line in lines)
    integrity = load(c.LOGS / "integrity.json")
    if integrity:
        values.update(integrity_files=f"{integrity['files_decoded']:,}", integrity_faults=len(integrity["faults"]), integrity_records=integrity["render_records"])
    verified = [load(p) for p in sorted(c.LOGS.glob("verify_*.json"))]
    if verified:
        values["verified_eyes"] = ", ".join(f"{v['design']} {v['seed']}" for v in verified)
        values["verified_differences"] = sum(v["number_of_differences"] for v in verified)
        values["verified_files"] = sum(v["compared"]["pictures_and_labels"] for v in verified)
    return out


def run_values(values: dict) -> None:
    """Waits, peak memory and CPU time of the queue, from its log and the records; builds.csv."""
    log = c.LOGS / "queue.log"
    waited = 0.0
    if log.exists():
        waited = sum(float(m) for m in re.findall(r"going on after (\d+) s", log.read_text()))
    values["queue_waited_min"] = f(waited / 60.0, 0)
    nets = [load(p) for p in sorted(c.RECORDS.glob("net_*.json"))]
    renders = [load(p) for p in sorted(c.RECORDS.glob("render_*.json"))]
    values["peak_mb"] = f(max([r["peak_mb"] for r in renders + nets], default=float("nan")), 0)
    per_eye = {(r["design"], r["seed"]): r for r in renders}  # one process rendered both forms of an eye; its CPU time is in both records
    values["cpu_builds_min"] = f(sum(n["cpu_s"] for n in nets) / 60.0, 0)
    values["cpu_renders_min"] = f(sum(r["cpu_s"] for r in per_eye.values()) / 60.0, 0)
    values["time_summary"] = (f"CPU time of the {len(nets)} builds {values['cpu_builds_min']} minutes (the 24 eyes grown among them), of the {len(per_eye)} render jobs "
                              f"({len(renders)} eye-and-form records) {values['cpu_renders_min']} minutes.")
    values["far_sd"] = f(FAR_SD, 0)
    if per_eye:
        scene = [r["seconds"]["scene_with_reading"] for r in per_eye.values()]
        values["scene_s_range"] = f"{f(min(scene), 0)} to {f(max(scene), 0)}"
        values["render_s_per_acquisition"] = f(float(np.median([r["seconds"]["renders_all_forms"] / len(r["samples"]) for r in per_eye.values()])), 1)
        values["label_s_per_eye"] = f(float(np.median([r["seconds"]["labels_all_forms"] for r in per_eye.values()])), 0)
        losses = [r for r in renders if r["form"] == "loss"]
        if losses:
            values["capillary_length_not_shown_share"] = f(float(np.mean([sum(r["info"]["capillary_mm_per_mm2_not_shown_by_slab"].values()) / sum(r["info"]["capillary_mm_per_mm2_by_slab"].values()) for r in losses])), 2)
    lines = ["seed,design,margin_mm,segments,segments_in_field,mm_per_mm2,content_sha256,eye_grown_by_this_build,call"]
    for n in sorted(nets, key=lambda n: (n["seed"], list(c.DESIGNS).index(n["design"]))):
        lines.append(f"{n['seed']},{n['design']},{n['margin_mm']},{n['segments']},{n['segments_in_field']},{n['projected_mm_per_mm2']['all']:.2f},{n['content_sha256']},{not n['eye_from_cache']},\"{n['call']}\"")
    (c.HOME / "builds.csv").write_text("\n".join(lines) + "\n")
    parts = HERE / "README_parts"
    if parts.is_dir():
        for path in sorted(parts.glob("*.md")):
            values[path.stem] = path.read_text().strip()


def sets_summary() -> list[dict]:
    """One entry per set, for the closing report: name, path, slab, form, pictures, label fractions, harness check."""
    measured = load(c.WORK / "set_labels.json")
    summary = c.WORK / "check" / "summary.txt"
    passed = {line.split(":")[0]: ": exit 0:" in line for line in summary.read_text().splitlines() if line.startswith("r2_")} if summary.exists() else {}
    out = []
    for folder in sorted(p for p in c.HOME.glob("r2_*") if p.is_dir()):
        meta = load(folder / "meta.json")
        e = measured.get(folder.name, {})
        parts = []
        for label in sorted(k for k in e if isinstance(e[k], dict) and "fraction" in e[k] and not k.startswith("all_region")):
            text = f"{label} {e[label]['fraction']['mean']:.4f}"
            if "skeleton_mm_per_mm2" in e[label]:
                text += f" (skeleton {e[label]['skeleton_mm_per_mm2']['mean']:.2f} mm/mm2, stroke {e[label]['width_px']['mean']:.2f} px)"
            if "length_mm_per_mm2" in e[label]:
                text += f" (lines {e[label]['length_mm_per_mm2']['mean']:.2f} mm/mm2"
                text += f"; grown by one pixel {e[label]['grown_fraction']['mean']:.4f}" if folder.name.endswith("_dvc") else ""
                text += f"; thick or thin {e[label]['thick_or_thin_fraction']['mean']:.4f}" if "thick_or_thin_fraction" in e[label] else ""
                text += ")"
            parts.append(text)
        out.append(dict(name=folder.name, path=str(folder), slab=meta.get("slab", "?"), form=meta.get("form", folder.name.split("_")[2]), images=len(list((folder / "images").glob("*.png"))),
                        label_fractions="; ".join(parts), passes_the_harness_check=bool(passed.get(folder.name, False))))
    return out


def visibility_tables(values: dict) -> dict:
    real, sets = load(c.WORK / "visibility_real.json"), load(c.WORK / "visibility_sets.json")
    out = {}
    if not real or not sets:
        return out

    def cell(e: dict | None, key: str = "dark_centre_line", digits: int = 3) -> str:
        if not e or key not in e:
            return "-"
        return f(e[key]["mean"], digits)

    def dark(e: dict | None) -> str:
        if not e or "dark_centre_line" not in e:
            return "-"
        d = e["dark_centre_line"]
        return f"{f(d['mean'])} (worst {f(d['max'], 2)}; over 0.20 in {d['pictures_over_0p20']} of {e['n']})"

    names = lambda slab, suffix="": [c.set_name(d, form, slab) + suffix for form in forms_present() for d in c.DESIGNS if c.set_name(d, form, slab) + suffix in sets]  # noqa: E731
    rows = [["REAL, training parts (Giarratano; OCTA-500; ROSE-1)", dark(real["all"]), cell(real["all"], "contrast", 2), cell(real["all"], "separability"), cell(real["all"], "bright_outside", 2),
             cell(real["thick"]), cell(real["thin"]), cell(real["thin off thick"]), cell(real["large"])]]
    for n in names("svc"):
        e = sets[n]
        rows.append([f"`{n}`", dark(e.get("all")), cell(e.get("all"), "contrast", 2), cell(e.get("all"), "separability"), cell(e.get("all"), "bright_outside", 2), cell(e.get("thick")), cell(e.get("thin")),
                     cell(e.get("thin off thick")), cell(e.get("large"))])
    out["visibility_svc"] = md(["set", "`all`: share of the centre line not above its surroundings", "how far it stands out, SD", "probability that a pixel of `all` is brighter than one outside it",
                                "share of the picture away from `all` that is as bright as its centre line", "`thick`: share not above", "`thin`, whole", "`thin` off the thick label", "`large`"], rows)
    rows = [["REAL ROSE-1 deep / OCTA-500, training parts", dark(real["deep thin"]), cell(real["deep thin"], "contrast", 2), cell(real["deep thin"], "bright_outside", 2), dark(real["large"]), cell(real["large"], "contrast", 2)]]
    for n in names("dvc"):
        e = sets[n]
        inner = sets.get(n[: -len("dvc")] + "inner", {})
        second = sets.get(n[: -len("dvc")] + "inner_large2", {})
        rows.append([f"`{n}` / `_inner`" + (" / `_inner_large2`" if second else ""), dark(e.get("deep thin")), cell(e.get("deep thin"), "contrast", 2), cell(e.get("deep thin"), "bright_outside", 2),
                     dark(inner.get("large")) + (" / " + dark(second.get("large")) if second else ""), cell(inner.get("large"), "contrast", 2) + (" / " + cell(second.get("large"), "contrast", 2) if second else "")])
    out["visibility_other"] = md(["set", "deep `thin`: share of the centre line not above its surroundings", "how far it stands out, SD", "share of the picture away from the label that is as bright",
                                  "`large` of the inner set: share not above", "how far it stands out, SD"], rows)
    worst = max((sets[n]["all"]["dark_centre_line"]["mean"] for n in names("svc") if "all" in sets[n]), default=float("nan"))
    values["visibility_all_range"] = f"{f(min(sets[n]['all']['dark_centre_line']['mean'] for n in names('svc')))} to {f(worst)}"
    values["visibility_all_real"] = f(real["all"]["dark_centre_line"]["mean"])
    values["visibility_deep_range"] = f"{f(min(sets[n]['deep thin']['dark_centre_line']['mean'] for n in names('dvc')))} to {f(max(sets[n]['deep thin']['dark_centre_line']['mean'] for n in names('dvc')))}"
    values["visibility_deep_real"] = f(real["deep thin"]["dark_centre_line"]["mean"])
    for n in names("svc"):
        design, form = n.split("_")[1], n.split("_")[2]
        e = sets[n].get("all")
        if e and "dark_centre_line" in e:
            values[f"vis_all_{design}_{form}"] = f(e["dark_centre_line"]["mean"])
            values[f"vis_all_over_{design}_{form}"] = e["dark_centre_line"]["pictures_over_0p20"]
            values[f"vis_all_contrast_{design}_{form}"] = f(e["contrast"]["mean"], 2)
    span = lambda xs, digits=3: f(xs[0], digits) if f(min(xs), digits) == f(max(xs), digits) else f"{f(min(xs), digits)} to {f(max(xs), digits)}"  # noqa: E731
    off = [sets[n]["thin off thick"]["dark_centre_line"]["mean"] for n in names("svc") if "thin off thick" in sets[n] and "dark_centre_line" in sets[n]["thin off thick"]]
    deep_contrast = [sets[n]["deep thin"]["contrast"]["mean"] for n in names("dvc") if "deep thin" in sets[n]]
    values.update(visibility_all_worst_real=f(real["all"]["dark_centre_line"]["max"], 2), visibility_all_contrast_real=f(real["all"]["contrast"]["mean"], 2),
                  visibility_thin_off_range=span(off, 2) if off else "-", visibility_thin_off_real=f(real["thin off thick"]["dark_centre_line"]["mean"], 2),
                  visibility_deep_contrast_range=span(deep_contrast, 2) if deep_contrast else "-", visibility_deep_contrast_real=f(real["deep thin"]["contrast"]["mean"], 2),
                  pictures_per_set_measured=next(iter(sets.values()))["all"]["n"] if "all" in next(iter(sets.values())) else 24)
    return out


def all_tables() -> tuple[dict, dict]:
    values: dict = {}
    tables = {"builds": builds(values), "set_files": set_files(values)}
    disk(values)
    run_values(values)
    for part in (label_tables, picture_tables, large2_tables, check_tables, visibility_tables):
        tables.update(part(values))
    return tables, values


def main() -> None:
    tables, values = all_tables()
    c.write_json(c.WORK / "tables.json", dict(tables=tables, values=values))
    c.write_json(c.WORK / "sets_summary.json", sets_summary())
    if len(sys.argv) > 1 and sys.argv[1] == "readme":
        template = (HERE / "README_template.md").read_text()
        known = {**tables, **{k: str(v) for k, v in values.items()}}
        for _ in range(3):  # a part may itself name values, and a part a part
            known = {k: re.sub(r"\{\{([a-z0-9_]+)\}\}", lambda m: known.get(m.group(1), m.group(0)), v) for k, v in known.items()}
        missing = sorted({m for m in re.findall(r"\{\{([a-z0-9_]+)\}\}", template) if m not in known})
        if missing:
            raise SystemExit(f"README_template.md asks for names that are not known: {missing}")
        text = re.sub(r"\{\{([a-z0-9_]+)\}\}", lambda m: known[m.group(1)], template)
        left = sorted(set(re.findall(r"\{\{([a-z0-9_]+)\}\}", text)))
        if left or "TO BE WRITTEN" in text or "(not finished)" in text:
            raise SystemExit(f"README.md would be left with open names or unwritten parts: {left}")
        (c.HOME / "README.md").write_text(text)
        c.say("README.md written:", len(template.splitlines()), "lines of template")
    else:
        for name, table in tables.items():
            print(f"\n## {name}\n{table}")
        print(json.dumps(values, indent=1))


if __name__ == "__main__":
    main()
