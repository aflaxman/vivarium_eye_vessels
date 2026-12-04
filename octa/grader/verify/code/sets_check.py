"""Task 3: labels of set pictures made again from picture and truth by my code and held against the files; label statistics
of the sets against the real training parts, by my own measures. Numbers only.

    python -I -B sets_check.py recompute | statistics | grey
"""
import hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, str(Path(__file__).resolve().parent))
import myrules as mr, vlib as v

KEPT = v.R2SETS / "work" / "kept"
EIGHT = np.ones((3, 3), bool)
VARIANT = {"g1": {}, "g1s": dict(T_ALL=70.0, Z_HI=1.75, Z_LO=1.625, S_THIN=1.5), "g1l": dict(T_ALL=58.0, Z_HI=1.25, Z_LO=1.125, S_THIN=1.0)}


def png(path):
    return np.asarray(Image.open(path))


def truth_of(pattern, seed, slab):
    name = {"svc": "superficial", "dvc": "deep", "inner": "all"}[slab]
    with np.load(KEPT / pattern / f"e{seed}__all.npz") as kept, np.load(KEPT / pattern / f"e{seed}__geometry.npz") as geo:
        centre = kept[f"visible_{name}"].astype(bool)
        lumen = (geo["calibre_superficial_half_um"] > 0) | (geo["calibre_deep_half_um"] > 0) if slab == "inner" else geo[f"calibre_{name}_half_um"] > 0
    t = centre | lumen
    return t[:, ::-1].copy() if seed % 2 == 0 else t


def recompute():
    out = []
    for tag in ("g1_units_svc", "g1_sprouts_svc", "g1s_units_svc"):
        prefix, pattern, slab = tag.split("_")
        p = dict(mr.RULES, **VARIANT[prefix])
        folder = v.SETS / tag
        source = v.R2SETS / f"r2_{pattern}_all_{slab}"
        for sid in ("e6301_a0", "e6306_a1", "e6313_a2", "e6324_a3"):
            seed = int(sid[1:5])
            raw = (folder / "images" / f"{sid}.png").read_bytes()
            same_bytes = hashlib.sha256(raw).hexdigest() == hashlib.sha256((source / "images" / f"{sid}.png").read_bytes()).hexdigest()
            img = png(folder / "images" / f"{sid}.png").astype(float)
            truth = truth_of(pattern, seed, slab)
            wrong = truth_of(pattern, seed + 1 if seed % 2 else seed - 1, slab)  # a truth that is not this picture's (another eye, other flip)
            files = {k: png(folder / "labels" / k / f"{sid}.png") > 127 for k in ("all", "thick", "thin")}
            mine_all, plain_all = mr.rule_all(img, truth, p["T_ALL"]), mr.rule_all(img, None, p["T_ALL"])
            f = mr.front(img)
            thick, lines = mr.rule_svc(img, f, truth=truth, p=p)
            thick0, lines0 = mr.rule_svc(img, f, p=p)
            near_mine, near_file = ndi.binary_dilation(lines, structure=EIGHT), ndi.binary_dilation(files["thin"], structure=EIGHT)
            keep = ndi.binary_dilation(truth, structure=EIGHT)
            row = dict(set=tag, picture=sid, picture_is_the_source_file=same_bytes,
                       all_pixels_that_differ=int((mine_all ^ files["all"]).sum()), all_marked=int(files["all"].sum()),
                       all_file_outside_the_cut=int((files["all"] & ~plain_all).sum()), all_taken_by_the_truth=int((plain_all & ~mine_all).sum()),
                       all_file_further_than_2px_from_truth=int((files["all"] & ~mr.near(truth, 2.0)).sum()),
                       all_taken_by_a_wrong_truth=int((plain_all & ~mr.near(wrong, 2.0)).sum()),
                       thick_dice_mine_file=v.dice(thick, files["thick"]), thick_fraction_mine=float(thick.mean()), thick_fraction_file=float(files["thick"].mean()),
                       thick_file_outside_my_rule_without_truth=float((files["thick"] & ~thick0).sum() / max(files["thick"].sum(), 1)),
                       thin_px_mine=int(lines.sum()), thin_px_file=int(files["thin"].sum()),
                       thin_file_within_1px_of_mine=float(near_mine[files["thin"]].mean()), thin_mine_within_1px_of_file=float(near_file[lines].mean()),
                       thin_file_off_the_truth=int((files["thin"] & ~keep).sum()),
                       thin_taken_by_the_truth_mine=float(1 - lines.sum() / max(lines0.sum(), 1)),
                       truth_share_of_picture=float(truth.mean()), truth_within_1px_share=float(keep.mean()), truth_within_2px_share=float(mr.near(truth, 2.0).mean()))
            out.append(row)
            print(json.dumps({k: (round(x, 4) if isinstance(x, float) else x) for k, x in row.items()}), flush=True)
    (v.OUT / "sets_recompute.json").write_text(json.dumps(out, indent=1))


def line_fraction(m, valid=None):
    return float((m & valid).sum() / valid.sum()) if valid is not None else float(m.mean())


def statistics():
    out = {"sets": {}, "real_training_parts": {}}
    gi = v.giarratano("train")
    out["real_training_parts"]["giarratano_all"] = dict(fraction=float(np.mean([s["target"].mean() for s in gi])))
    rs = v.rose1("SVC", "train")
    out["real_training_parts"]["rose1_svc"] = dict(
        thick=float(np.mean([line_fraction(s["thick"], s["valid"]) for s in rs])), thick_or_thin=float(np.mean([line_fraction(s["target"], s["valid"]) for s in rs])),
        thin_line_fraction=float(np.mean([line_fraction(s["centre"], s["valid"]) for s in rs])),
        thin_off_thick_line_fraction=float(np.mean([line_fraction(s["centre"] & ~s["thick"], s["valid"]) for s in rs])),
        thick_stats={k: float(np.mean([v.skeleton_stats(s["thick"], s["valid"])[k] for s in rs])) for k in ("skeleton_mm_per_mm2", "stroke_px")})
    rd = v.rose1("DVC", "train")
    out["real_training_parts"]["rose1_dvc"] = dict(line_fraction=float(np.mean([line_fraction(s["centre"], s["valid"]) for s in rd])),
                                                   grown_fraction=float(np.mean([line_fraction(s["target"], s["valid"]) for s in rd])))
    oc = v.octa500("train")
    st = [v.skeleton_stats(s["target"]) for s in oc]
    out["real_training_parts"]["octa500_large"] = {k: float(np.mean([x[k] for x in st])) for k in st[0]}
    print(json.dumps(out["real_training_parts"]), flush=True)
    for tag in ("g1_units_svc", "g1_sprouts_svc", "g1s_units_svc", "g1s_sprouts_svc", "g1l_units_svc", "g1w_units_svc", "r2_units_all_svc", "r2_sprouts_all_svc",
                "g1_units_dvc", "g1_sprouts_dvc", "g1s_units_dvc", "r2_units_all_dvc", "r2_sprouts_all_dvc",
                "g1_units_inner", "g1_sprouts_inner", "g1lumen_units_inner", "g1lumen_sprouts_inner", "r2_units_all_inner", "r2_units_loss_inner_large2"):
        folder = (v.R2SETS if tag.startswith("r2_") else v.SETS) / tag
        ids = sorted(p.stem for p in (folder / "images").glob("*.png"))
        rows = []
        for sid in ids:
            lab = {k: png(folder / "labels" / k / f"{sid}.png") > 127 for k in ("all", "thick", "thin", "large") if (folder / "labels" / k / f"{sid}.png").exists()}
            row = {}
            if tag.endswith("_svc"):
                row = dict(all=float(lab["all"].mean()), thick=float(lab["thick"].mean()), thick_or_thin=float((lab["thick"] | lab["thin"]).mean()),
                           thin_line_fraction=float(lab["thin"].mean()), thin_off_thick_line_fraction=float((lab["thin"] & ~lab["thick"]).mean()))
                s = v.skeleton_stats(lab["thick"])
                row.update(thick_skeleton_mm_per_mm2=s["skeleton_mm_per_mm2"], thick_stroke_px=s["stroke_px"])
            elif tag.endswith("_dvc"):
                row = dict(line_fraction=float(lab["thin"].mean()), grown_fraction=float(ndi.binary_dilation(lab["thin"], structure=EIGHT).mean()), empty=float(not lab["thin"].any()))
            else:
                s = v.skeleton_stats(lab["large"])
                row = dict(fraction=s["fraction"], skeleton_mm_per_mm2=s["skeleton_mm_per_mm2"], stroke_px=s["stroke_px"])
            rows.append(row)
        out["sets"][tag] = dict(pictures=len(ids), **{k: float(np.nanmean([r[k] for r in rows])) for k in rows[0]})
        print(tag, json.dumps({k: (round(x, 4) if isinstance(x, float) else x) for k, x in out["sets"][tag].items()}), flush=True)
    (v.OUT / "sets_statistics.json").write_text(json.dumps(out, indent=1))


def grey():
    def stats(imgs):
        q = np.array([[im.mean(), im.std(), np.quantile(im, 0.05), np.quantile(im, 0.5), np.quantile(im, 0.95), (im >= 64).mean()] for im in imgs])
        return dict(zip(("mean", "sd", "q05", "q50", "q95", "share_64_or_more"), [round(float(x), 3) for x in q.mean(axis=0)])) | dict(
            sd_between_pictures_of_the_mean=round(float(q[:, 0].std()), 2), sd_between_pictures_of_the_share=round(float(q[:, 5].std()), 3), n=len(imgs))
    out = {"giarratano_training_regions": stats([255.0 * s["image"] for s in v.giarratano("train")])}
    rs = v.rose1("SVC", "train")
    out["rose1_svc_training_pictures"] = stats([255.0 * s["image"][s["valid"]] for s in rs])
    for tag in ("g1_units_svc", "g1_sprouts_svc"):
        folder = v.SETS / tag
        imgs = [png(p).astype(float) for p in sorted((folder / "images").glob("*.png"))]
        out[tag] = stats(imgs)
        # the five 91 px regions that Giarratano's set cuts from a scan: here four regions beside the centre, as a like-for-like for the share
        tiles = [im[a:a + 91, b:b + 91] for im in imgs for a, b in ((15, 106), (198, 106), (106, 15), (106, 198))]
        out[tag + "_four_regions_of_91px_beside_the_centre"] = stats(tiles)
    (v.OUT / "grey_scale.json").write_text(json.dumps(out, indent=1))
    for k, x in out.items():
        print(k, x)


if __name__ == "__main__":
    {"recompute": recompute, "statistics": statistics, "grey": grey}[sys.argv[1]]()
