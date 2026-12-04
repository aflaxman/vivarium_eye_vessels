"""The grader model, part 2: the rules. Each marks, on a picture alone, what the graders of one set mark.

    rule_all(img, p)                 Giarratano "all": every visible vessel, as pixels
    rule_svc(front, p)               ROSE-1 superficial: "thick" (pixels) and "thin" (centre lines, the thick vessels included)
    rule_deep(front, zone, p)        ROSE-1 deep: centre lines round the avascular zone
    rule_large(img)                  OCTA-500 "large": the set maker's large2 in its picture form, taken over as it stands

Every rule takes an optional truth of a simulated picture (`truth`: bool picture of true centre lines and lumens).
It is used for one thing: a mark that lies on no vessel is taken away. It never adds a mark, and it does not
enter the choice of a vessel, its class or the width of its stroke.

The parameters are in out/rules.json (fit_rules.py writes it from the training parts); DEFAULTS are placeholders
that only the planted tests use.

In words and formulas
  all     a pixel is marked where the exported grey is T_ALL or more; marked pixels in a group (8 neighbours) of
          fewer than N_ALL are dropped.
  thick   a piece of a centre line that the picture shows is thick where z = (grey on its ridge - mean of the
          picture) / SD of the picture is Z_HI or more, or Z_LO or more and it hangs together, along marked centre
          lines, with a piece of Z_HI or more; marked centre lines shorter than L_THICK px are dropped. Its
          pixels: the centre line, and every pixel within REACH_THICK px of it whose own grey (smoothed with
          SIGMA_THICK px) is LEVEL_THICK SDs of the picture or more above its mean: the vessel as wide as it looks.
          (A first form, a band of the width at half height plus a margin, fitted worse by the same cost.)
  thin    the centre lines of the thick pieces, and of every other piece whose ridge stands S_THIN SDs of the
          picture or more above the gap beside it, where such pieces make a line of L_THIN px or more.
  deep    the centre lines of the pieces that lie outside the avascular zone and within D_RING px of its edge
          and whose ridge stands S_DEEP SDs or more above the gap beside it, where they make a line of L_DEEP px
          or more. The zone: the measuring judge's fixed rule on the picture (measures.avascular_zone).
  large   the set maker's rule: a piece is marked where z >= Z_STAR (1.61), drawn (width at half height - 0.51) px
          wide; candidates and widths by the set maker's apparent.py. Not refitted here.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gpaths as g  # noqa: E402
import grader as gr  # noqa: E402

EIGHT = np.ones((3, 3), dtype=bool)
PIXEL_REACH = 2.0  # px: a marked PIXEL lies on a vessel when a true centre line or lumen is this near (strokes are not cut)
LINE_REACH = 1  # px: a marked CENTRE-LINE pixel lies on a vessel when one is among its eight neighbours
DEFAULTS = dict(T_ALL=63.0, N_ALL=1, Z_HI=1.5, Z_LO=1.0, L_THICK=16, SIGMA_THICK=0.0, REACH_THICK=2.0, LEVEL_THICK=0.2, M_THICK=0.35, S_THIN=1.5, L_THIN=12, D_RING=22.0, S_DEEP=1.25, L_DEEP=12)
RULES_JSON = g.OUT / "rules.json"


def params(variant: str | None = None) -> dict:
    """The fitted parameters; with a variant name, that variant's changes on top of them."""
    doc = json.loads(RULES_JSON.read_text())
    p = dict(doc["parameters"])
    if variant:
        p.update(doc["variants"][variant]["changes"])
    return p


def drop_specks(mask: np.ndarray, least: int) -> np.ndarray:
    if least <= 1 or not mask.any():
        return mask
    components, _ = ndi.label(mask, structure=EIGHT)
    return mask & (np.bincount(components.ravel()) >= least)[components]


def near_truth(truth: np.ndarray, reach_px: float = PIXEL_REACH) -> np.ndarray:
    """Pixels with a true centre line or lumen within reach_px (for labels of pixels)."""
    return ndi.distance_transform_edt(~np.asarray(truth, dtype=bool)) <= reach_px


def drop_short_lines(lines: np.ndarray, least_px: float, anchor: np.ndarray | None = None) -> np.ndarray:
    """Connected lines of fewer than least_px pixels are dropped, unless they hold a pixel of `anchor` (lines that the
    rule keeps at any length)."""
    if least_px <= 1 or not lines.any():
        return lines
    components, count = ndi.label(lines, structure=EIGHT)
    keep = np.bincount(components.ravel(), minlength=count + 1) >= least_px
    if anchor is not None:
        keep[np.unique(components[anchor & lines])] = True
    keep[0] = False
    return lines & keep[components]


# ----------------------------------------------------------------------------- all (Giarratano)


def rule_all(img: np.ndarray, p: dict, truth: np.ndarray | None = None, truth_reach: float = PIXEL_REACH) -> np.ndarray:
    mask = drop_specks(np.asarray(img, dtype=float) >= p["T_ALL"], int(p["N_ALL"]))
    if truth is not None:
        mask = mask & near_truth(truth, truth_reach)
    return mask


# ----------------------------------------------------------------------------- thick and thin (ROSE-1 superficial)


def pick_thick(f: gr.Front, p: dict) -> np.ndarray:
    z = f.z()
    strong = z >= p["Z_HI"]
    pick = gr.hysteresis(f, strong, z >= p["Z_LO"]) if p["Z_LO"] < p["Z_HI"] else strong
    return gr.component_filter(f, pick, p["L_THICK"])


def stroke_thick(f: gr.Front, p: dict) -> np.ndarray:
    """The first form of the stroke (a band per piece): kept for the comparison of fit_svc_refine.py and the planted test of the drawer."""
    look = np.where(np.isfinite(f.fwhm_px), f.fwhm_px, 2.0)
    return np.maximum(look + p["M_THICK"], 1.0)


def bright_beside(img: np.ndarray, f: gr.Front, centre: np.ndarray, p: dict) -> np.ndarray:
    """The pixels of thick vessels: their centre lines, and the pixels within REACH_THICK px of one that are themselves bright."""
    if not centre.any():
        return centre.copy()
    img = np.asarray(img, dtype=float)
    z = ((ndi.gaussian_filter(img, p["SIGMA_THICK"]) if p["SIGMA_THICK"] > 0 else img) - f.mean) / f.sd
    return ((z >= p["LEVEL_THICK"]) & (ndi.distance_transform_edt(~centre) <= p["REACH_THICK"])) | centre


def pick_capillaries(f: gr.Front, p: dict, thick: np.ndarray) -> np.ndarray:
    return gr.component_filter(f, (f.step() >= p["S_THIN"]) & ~thick, p["L_THIN"])


def rule_svc(img: np.ndarray, f: gr.Front, p: dict, truth: np.ndarray | None = None, truth_reach: int = LINE_REACH, valid: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray, dict]:
    """(thick as pixels, thin as one-pixel lines, what was picked). With a truth, the centre-line pixels that lie
    on no vessel are taken away first; what is left of a line is dropped when it is shorter than the rule's own least length."""
    keep = None if truth is None else gr.on_vessel(truth, reach=truth_reach)
    thick = pick_thick(f, p)
    capillaries = pick_capillaries(f, p, thick)
    centre = gr.marked_pixels(f, thick)
    lines = gr.centre_lines(f, thick | capillaries, keep=keep)
    if keep is not None:
        centre = drop_short_lines(centre & keep, p["L_THICK"])
        lines = drop_short_lines(lines, p["L_THIN"], anchor=centre)  # what the truth left of a capillary line; thick centre lines stay as the rule has them
    mask = bright_beside(img, f, centre, p)
    if valid is not None:
        mask, lines = mask & valid, lines & valid
    return mask, lines, dict(thick=thick, capillaries=capillaries)


# ----------------------------------------------------------------------------- deep (ROSE-1 deep)


def zone_of(img: np.ndarray, v: float, valid: np.ndarray | None = None) -> dict:
    """The avascular zone that the picture shows, by the measuring judge's fixed rule; and the distance of
    every pixel outside it from its edge (px; 0 inside; NaN everywhere where no zone is found)."""
    valid = np.ones(np.shape(img), bool) if valid is None else valid
    zone = gr.ms.avascular_zone(gr.ms.vessel_mask(np.asarray(img, dtype=float), valid, v), g.UM, valid)
    found = bool(zone["ok"] and zone["region"].any())
    zone["found"] = found
    zone["outside_px"] = ndi.distance_transform_edt(~zone["region"]) if found else np.full(np.shape(img), np.nan)
    return zone


def pick_deep(f: gr.Front, zone: dict, p: dict) -> np.ndarray:
    if not zone["found"]:
        return np.zeros(f.n, bool)
    d = zone["outside_px"][f.row.astype(int), f.col.astype(int)]
    return gr.component_filter(f, (d > 0) & (d <= p["D_RING"]) & (f.step() >= p["S_DEEP"]), p["L_DEEP"])


def rule_deep(f: gr.Front, zone: dict, p: dict, truth: np.ndarray | None = None, truth_reach: int = LINE_REACH) -> tuple[np.ndarray, dict]:
    keep = None if truth is None else gr.on_vessel(truth, reach=truth_reach)
    pick = pick_deep(f, zone, p)
    lines = gr.centre_lines(f, pick, keep=keep)
    if keep is not None:
        lines = drop_short_lines(lines, p["L_DEEP"])
    return lines, dict(deep=pick)


# ----------------------------------------------------------------------------- large (OCTA-500): large2, taken over


LARGE_PAD = 8  # px: the set maker's candidates leave out 4 px at the border; the picture is mirrored outwards so that the border is inside


def large2():
    """The set maker's module and its two numbers, as they stand."""
    module = g.set_maker("large2_rule")
    rule = json.loads((g.R2SETS / "work" / "large2" / "rule.json").read_text())
    return module, float(rule["Z_STAR"]), float(rule["STROKE_MARGIN_PX"])


def large_pieces(img: np.ndarray, pad: int = LARGE_PAD) -> dict:
    """The set maker's measured pieces of a picture (large2_rule.measured_pieces), on the picture mirrored `pad` px
    outwards so that vessels are found up to the border; mean and SD are the picture's own."""
    module, z_star, margin = large2()
    img = np.asarray(img, dtype=float)
    padded = np.pad(img, pad, mode="reflect") if pad else img
    pieces, info = module.measured_pieces(padded)
    return dict(pieces=pieces, mean=float(img.mean()), sd=float(img.std()), pad=pad, shape=padded.shape, candidates=len(pieces))


def large_mask(found: dict, truth: np.ndarray | None = None, truth_reach: int = LINE_REACH) -> tuple[np.ndarray, dict]:
    """large2's marks from measured pieces: z >= Z_STAR, drawn by the set maker's draw_pieces. With a truth, a piece
    is drawn only if half of its pixels lie on a vessel."""
    module, z_star, margin = large2()
    pad = found["pad"]
    keep = None
    if truth is not None:
        keep = gr.on_vessel(truth, reach=truth_reach)
        keep = np.pad(keep, pad, mode="reflect") if pad else keep
    chosen, removed = [], 0
    for piece, m in found["pieces"]:
        if (m["grey"] - found["mean"]) / found["sd"] < z_star:
            continue
        if keep is not None and keep[piece[:, 0], piece[:, 1]].mean() < 0.5:
            removed += 1
            continue
        chosen.append((piece, m))
    mask = module.draw_pieces(found["shape"], chosen, margin)
    if pad:
        mask = mask[pad:-pad, pad:-pad]
    return mask, dict(pieces=found["candidates"], marked=len(chosen), removed_by_truth=removed, mean=found["mean"], sd=found["sd"])


def rule_large(img: np.ndarray, truth: np.ndarray | None = None, pad: int = LARGE_PAD, truth_reach: int = LINE_REACH) -> tuple[np.ndarray, dict]:
    """large2 in its picture form, with two things of mine round it: the mirrored border (pad) and the truth."""
    return large_mask(large_pieces(img, pad), truth, truth_reach)
