"""Step 4: the simulated pictures labelled by the grader model.

    /opt/vev/bin/python -I -B make_sets.py PATTERN SLAB [--limit N]        PATTERN units|sprouts, SLAB svc|dvc|inner

Pictures: the files of round2/judging/sets/r2_<PATTERN>_all_<SLAB>/images, copied byte for byte (nothing is rendered).
Labels: the rule applied to each picture (every acquisition has its own label now), then the ONE use of the truth:
marks that lie on no vessel of the slab are taken away. The truth of a picture is what the set maker kept of its
rendering (work/kept/<PATTERN>/): the centre lines of the pieces of the slab that the picture shows (visible_<slab>,
form "all") and the pixels whose centre lies in a lumen (calibre_<slab> > 0); both are stored as rendered and are
flipped left to right for the eyes with an even seed, as their pictures were.

Writes  sets/g1_<PATTERN>_<SLAB>/           the fitted rule            (svc: labels all, thick, thin; dvc: thin; inner: large)
        sets/g1<v>_<PATTERN>_<SLAB>/        each variant v of out/rules.json that changes a label of this slab
        out/sets/<set>.json                 per picture: what each label marks, and how much of the rule's marks the truth took away
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gpaths as g  # noqa: E402
import grader as gr  # noqa: E402
import rules as R  # noqa: E402

lm = g.set_maker("label_measures")
SLAB_OF = {"svc": "superficial", "dvc": "deep", "inner": "all"}
LABELS_OF = {"svc": ("all", "thick", "thin"), "dvc": ("thin",), "inner": ("large",)}
KEYS_OF = {"all": ("T_ALL", "N_ALL"), "thick": ("Z_HI", "Z_LO", "L_THICK", "SIGMA_THICK", "REACH_THICK", "LEVEL_THICK"), "thin_svc": ("Z_HI", "Z_LO", "L_THICK", "S_THIN", "L_THIN"),
           "thin_dvc": ("D_RING", "S_DEEP", "L_DEEP"), "large": ()}


def truth_of(pattern: str, seed: int, slab: str) -> np.ndarray:
    """True centre lines and lumens of the slab, on the grid of the picture as it lies in the set."""
    with np.load(g.KEPT / pattern / f"e{seed}__all.npz") as kept, np.load(g.KEPT / pattern / f"e{seed}__geometry.npz") as geometry:
        centre = kept[f"visible_{SLAB_OF[slab]}"].astype(bool)
        if slab == "inner":
            lumen = (geometry["calibre_superficial_half_um"] > 0) | (geometry["calibre_deep_half_um"] > 0)
        else:
            lumen = geometry[f"calibre_{SLAB_OF[slab]}_half_um"] > 0
    truth = centre | lumen
    return np.ascontiguousarray(truth[:, ::-1]) if seed % 2 == 0 else truth


def save_mask(path: Path, mask: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(mask.astype(np.uint8) * 255).save(path, format="PNG", optimize=True)


def measures(name: str, mask: np.ndarray) -> dict:
    if name == "thin":
        m = lm.line_measures(mask)
        m["grown_fraction"] = float(lm.grown(mask).mean())
        return m
    return lm.mask_measures(mask)


def share_removed(raw: np.ndarray, left: np.ndarray) -> float:
    return float(1.0 - left.sum() / raw.sum()) if raw.any() else 0.0


def label_one(img: np.ndarray, slab: str, p: dict, truth: np.ndarray, cache: dict) -> tuple[dict, dict]:
    """The labels of one picture under one parameter set, and what the truth took away. `cache` carries what does not
    depend on the parameters (the front end, the zone, the measured pieces of large2)."""
    labels, removed = {}, {}
    if slab == "svc":
        raw = R.rule_all(img, p)
        labels["all"] = R.rule_all(img, p, truth=truth)
        removed["all"] = share_removed(raw, labels["all"])
        if "front" not in cache:
            cache["front"] = gr.front(img)
        f = cache["front"]
        thick_raw, thin_raw, _ = R.rule_svc(img, f, p)
        labels["thick"], labels["thin"], _ = R.rule_svc(img, f, p, truth=truth)
        removed["thick"], removed["thin"] = share_removed(thick_raw, labels["thick"]), share_removed(thin_raw, labels["thin"])
    elif slab == "dvc":
        if "front" not in cache:
            cache["front"] = gr.front(img)
            cache["zone"] = R.zone_of(img, cache["front"].v)
        f = cache["front"]
        raw, _ = R.rule_deep(f, cache["zone"], p)
        labels["thin"], _ = R.rule_deep(f, cache["zone"], p, truth=truth)
        removed["thin"] = share_removed(raw, labels["thin"])
        removed["zone_found"] = float(cache["zone"]["found"])
    else:
        if "pieces" not in cache:
            cache["pieces"] = R.large_pieces(img)
        raw, _ = R.large_mask(cache["pieces"])
        labels["large"], info = R.large_mask(cache["pieces"], truth=truth)
        removed["large"] = share_removed(raw, labels["large"])
        removed["large_pieces_removed_share"] = info["removed_by_truth"] / max(info["marked"] + info["removed_by_truth"], 1)
    return labels, removed


def variants_for(slab: str, doc: dict) -> dict:
    """{suffix: parameters} of the sets of this slab: "" is the fitted rule; a variant counts if it changes a parameter that a label of this slab reads."""
    base = dict(doc["parameters"])
    read = set(sum((KEYS_OF[k] for k in ({"svc": ("all", "thick", "thin_svc"), "dvc": ("thin_dvc",), "inner": ("large",)}[slab])), ()))
    out = {"": base}
    for name, v in doc.get("variants", {}).items():
        if set(v["changes"]) & read:
            out[name] = dict(base, **v["changes"])
    return out


def describe(slab: str, p: dict, doc: dict) -> dict:
    truth = (" Then the one use of the truth: marks with no vessel of the slab within reach (pixels: no true centre line or lumen within 2 px; centre lines and pieces: none among the eight neighbours) are taken away; "
             "the truth adds nothing and decides no class and no width.")
    if slab == "svc":
        return {
            "all": (f"Grader model of Giarratano's label, rule of the picture alone: a pixel is marked where the exported grey is {p['T_ALL']:g} or more (of 255)"
                    + (f"; groups of fewer than {p['N_ALL']} marked pixels are dropped." if p["N_ALL"] > 1 else ".") + truth),
            "thick": (f"Grader model of ROSE-1 thick, rule of the picture alone: pieces of the centre lines that the picture shows whose ridge is {p['Z_HI']:g} SDs of the picture or more above its mean (or {p['Z_LO']:g} and joined to such a piece); "
                      f"their pixels are the centre line and the pixels within {p['REACH_THICK']:g} px of it that are {p['LEVEL_THICK']:g} SDs or more above the mean." + truth),
            "thin": (f"Grader model of ROSE-1 thin, rule of the picture alone: one-pixel centre lines of the thick pieces and of every other piece whose ridge stands {p['S_THIN']:g} SDs of the picture or more above the gap beside it, "
                     f"in lines of {p['L_THIN']:g} px or more." + truth),
        }
    if slab == "dvc":
        return {"thin": (f"Grader model of the ROSE-1 deep label, rule of the picture alone: one-pixel centre lines of the pieces outside the avascular zone that the picture shows (measuring judge's fixed rule) and within {p['D_RING']:g} px of its edge, "
                         f"whose ridge stands {p['S_DEEP']:g} SDs of the picture or more above the gap beside it, in lines of {p['L_DEEP']:g} px or more." + truth)}
    return {"large": ("The set maker's second rule of the large-vessel label (large2) in its PICTURE form, taken over as it stands: pieces of the centre lines that the picture shows whose ridge is 1.61 SDs of the picture or more above its mean, "
                      "drawn as wide as the vessel looks at half height less 0.51 px (both numbers from OCTA-500 eyes 10301 to 10440); the picture is mirrored 8 px outwards first so that vessels are found up to the border." + truth)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pattern", choices=("units", "sprouts"))
    parser.add_argument("slab", choices=("svc", "dvc", "inner"))
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()
    doc = json.loads(R.RULES_JSON.read_text())
    source = g.R2SETS / f"r2_{args.pattern}_all_{args.slab}"
    source_meta = json.loads((source / "meta.json").read_text())
    ids = sorted(p.stem for p in (source / "images").glob("*.png"))
    assert len(ids) == 96, len(ids)
    if args.limit:
        ids = ids[: args.limit]
    sets = variants_for(args.slab, doc)
    names = {suffix: f"g1{suffix}_{args.pattern}_{args.slab}" for suffix in sets}
    records = {suffix: {} for suffix in sets}
    start = time.time()
    for index, sid in enumerate(ids):
        seed = int(sid[1:5])
        picture_path = source / "images" / f"{sid}.png"
        img = np.asarray(Image.open(picture_path)).astype(float)
        truth = truth_of(args.pattern, seed, args.slab)
        cache: dict = {}
        for suffix, p in sets.items():
            labels, removed = label_one(img, args.slab, p, truth, cache)
            folder = g.SETS / names[suffix]
            (folder / "images").mkdir(parents=True, exist_ok=True)
            shutil.copyfile(picture_path, folder / "images" / f"{sid}.png")
            row = dict(removed_by_the_truth=removed)
            for name, mask in labels.items():
                save_mask(folder / "labels" / name / f"{sid}.png", mask)
                row[name] = measures(name, mask)
            if args.slab == "svc":
                tiles = lm.tiles_91(labels["all"])  # the five regions of 91 px that Giarratano's set cuts from a scan
                beside = [lm.mask_measures(tile) for where, tile in tiles.items() if where != "fovea"]
                on_fovea = lm.mask_measures(tiles["fovea"])
                row["all_regions_beside"] = {key: float(np.mean([b[key] for b in beside])) for key in ("fraction", "skeleton_mm_per_mm2", "width_px")}
                row["all_region_on_fovea"] = {key: float(on_fovea.get(key, np.nan)) for key in ("fraction", "skeleton_mm_per_mm2", "width_px")}
                row["thick_or_thin_fraction"] = float((labels["thick"] | labels["thin"]).mean())
                row["thin"]["share_of_line_pixels_on_thick"] = float((labels["thin"] & labels["thick"]).sum() / max(labels["thin"].sum(), 1))
                off = lm.line_measures(labels["thin"] & ~labels["thick"])
                row["thin"]["off_thick_mm_per_mm2"] = off["length_mm_per_mm2"]
            records[suffix][sid] = row
        if index % 8 == 0:
            print(f"{time.strftime('%H:%M:%S', time.gmtime())} {names['']}: {index + 1} of {len(ids)} pictures, {time.time() - start:.0f} s", flush=True)
    for suffix, p in sets.items():
        folder = g.SETS / names[suffix]
        variant = doc.get("variants", {}).get(suffix)
        meta = {k: source_meta[k] for k in ("layout", "pixel_size_um", "device", "slab", "field_mm", "capillaries", "instrument", "form", "images_show", "eyes", "samples", "mirrored", "validation") if k in source_meta}
        if "samples" in meta:  # the sentence of round 2 ("one label per eye and form") does not hold here
            meta["samples"] = meta["samples"].replace("The labels do not depend on the acquisition: one label per eye and form.", "Every acquisition has a label of its own, made from its own picture.")
        meta.update(
            name=names[suffix], labels=describe(args.slab, p, doc), images=len(ids),
            source=f"grader model, stage 1 (octa/grader/rules_answer.md): the pictures of {source.name} (round2/judging/sets), byte for byte, with labels made from each picture by the rules of the grader model",
            pictures_from=source.name, label_rule_parameters={k: p[k] for k in sorted(p)}, variant=(suffix or "the fitted rule"), variant_reason=(variant["reason"] if variant else "parameters as fitted on the training parts"),
            rules_fitted_on=doc.get("fitted_on"), labels_differ_between_acquisitions="yes: a label is made from its own picture, noise included",
            code_sha256={name: hashlib.sha256((g.CODE / name).read_bytes()).hexdigest() for name in ("grader.py", "rules.py", "make_sets.py")},
        )
        (folder / "meta.json").write_text(json.dumps(meta, indent=1))
        (g.OUT / "sets").mkdir(parents=True, exist_ok=True)
        (g.OUT / "sets" / f"{names[suffix]}.json").write_text(json.dumps(dict(set=names[suffix], pictures_from=source.name, parameters=p, pictures=records[suffix]), indent=1))
    print(f"{time.strftime('%H:%M:%S', time.gmtime())} {', '.join(names.values())}: {len(ids)} pictures each, {time.time() - start:.0f} s", flush=True)


if __name__ == "__main__":
    main()
