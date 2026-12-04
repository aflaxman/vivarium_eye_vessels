"""Planted tests: lines of known place, width and contrast in noise of known level; each rule has to give back
what a person would trace of them. Run with the FITTED parameters (out/rules.json).

    /opt/vev/bin/python -I -B tests.py        -> out/tests.json; exit 1 if a check fails

T1 front        the centre lines of planted lines are found where they are, with their width and height, with and without noise
T2 drawer       a stroke of an asked width comes out that wide (area over length) at four slopes
T3 all          a line above the cut is marked along its whole course as wide as it is at the cut; a line below it and the
                ground are not; the truth takes the marks of a line away that is in no truth, leaves the others, adds nothing
T4 thick, thin  a bright long line is thick and has a centre line; a clear dim line has a centre line and is not thick;
                a faint line has nothing; the thick pixels are the line as wide as it looks at the rule's level
T5 deep         rings round a dark disc: those within D_RING of its edge are traced, those beyond and a faint one are not
T6 truth        centre lines on a true line stay, those on no true line go, nothing is added (lines and pixels)
T7 large        large2 with the border: a bright wide line is marked up to the border, as wide as it looks less the margin;
                inside the picture the marks are those of the rule as the set maker ran it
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
import rules as R  # noqa: E402

lm = g.set_maker("label_measures")
RESULTS: list[dict] = []


def check(name: str, ok: bool, **numbers) -> None:
    RESULTS.append(dict(check=name, passed=bool(ok), **{k: (float(v) if isinstance(v, (int, float, np.floating, np.integer)) else v) for k, v in numbers.items()}))
    print(("PASS " if ok else "FAIL ") + name + ": " + ", ".join(f"{k} {v:.3f}" if isinstance(v, (float, np.floating)) else f"{k} {v}" for k, v in numbers.items()), flush=True)


def near(truth: np.ndarray, px: int = 1) -> np.ndarray:
    return ndi.binary_dilation(truth, structure=np.ones((3, 3), bool), iterations=px)


def circle(radius: float, centre: tuple = (152.0, 152.0), n: int = 96) -> list:
    a = np.linspace(0.0, 2.0 * np.pi, n + 1)
    return [(centre[0] + radius * np.sin(t), centre[1] + radius * np.cos(t)) for t in a]


def t1_front() -> None:
    lines = [dict(points=[(40, 20), (40, 280)], fwhm_px=2.0, height=60.0), dict(points=[(100, 20), (160, 280)], fwhm_px=3.0, height=60.0),
             dict(points=[(200, 20), (280, 150), (200, 280)], fwhm_px=5.0, height=120.0)]
    for noise in (0.0, 10.0):
        img, truths = gr.planted(lines, noise_sd=noise, seed=1)
        f = gr.front(img)
        for i, truth in enumerate(truths):
            on = gr.piece_share(f, near(truth)) >= 0.5
            width, height = float(np.nanmedian(f.fwhm_px[on])), float(np.nanmedian(f.peak[on]) - 40.0)
            reached = gr.found_share(truth, f.skeleton, 1)
            check(f"T1 front, noise {noise:g}, line {i}", abs(width - lines[i]["fwhm_px"]) <= 0.35 and abs(height / lines[i]["height"] - 1.0) <= 0.08 and reached >= 0.97,
                  width_px=width, planted_width_px=lines[i]["fwhm_px"], height=height, planted_height=lines[i]["height"], true_pixels_within_1_px_of_a_centre_line=reached)


def t2_drawer() -> None:
    """The band drawer (grader.draw_strokes; the final rules do not use it, the comparison of forms of fit_svc_refine.py did)."""
    slanted, on_grid = 0.0, 0.0
    for a, b, grid in (((50, 30), (50, 270), True), ((40, 30), (140, 270), False), ((30, 30), (270, 270), True), ((30, 100), (270, 200), False)):
        img, truths = gr.planted([dict(points=[a, b], fwhm_px=3.0, height=120.0)], noise_sd=0.0)
        f = gr.front(img)
        on = gr.piece_share(f, near(truths[0])) >= 0.5
        length = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        for width in (1.5, 2.3, 3.0, 4.5):
            miss = abs(float(gr.draw_strokes(f, on, np.full(f.n, width)).sum() / length) - width)
            if grid:
                on_grid = max(on_grid, miss)
            else:
                slanted = max(slanted, miss)
    check("T2 drawer: area over length against the asked width (1.5 to 4.5 px): on slanted lines within 0.3 px, along the grid and the diagonal within a pixel's quantisation", slanted <= 0.3 and on_grid <= 0.8,
          largest_miss_on_slanted_lines_px=slanted, largest_miss_along_grid_and_diagonal_px=on_grid)


def t3_all(p: dict) -> None:
    t = p["T_ALL"]
    ground = 30.0
    lines = [dict(points=[(60, 20), (60, 280)], fwhm_px=3.0, height=t - ground + 56.0), dict(points=[(140, 20), (200, 280)], fwhm_px=3.0, height=t - ground - 9.0),
             dict(points=[(260, 20), (230, 280)], fwhm_px=3.0, height=t - ground + 56.0)]
    img, truths = gr.planted(lines, ground=ground, noise_sd=6.0, seed=3)
    mask = R.rule_all(img, p)
    sigma = 3.0 / 2.3548
    expect = 2.0 * sigma * np.sqrt(2.0 * np.log(lines[0]["height"] / (t - ground)))
    length = float(np.hypot(0, 260))
    got = float((mask & near(truths[0], 4)).sum() / length)
    on_a = float((mask & truths[0]).sum() / truths[0].sum())
    on_b = float((mask & truths[1]).sum() / truths[1].sum())
    off = float((mask & ~near(np.any(truths, axis=0), 6)).mean())
    check("T3 all: the line above the cut is marked along its course", on_a >= 0.97, share_of_its_centre_line_marked=on_a)
    check("T3 all: as wide as it is at the cut", abs(got - expect) <= 0.6, marked_px_across=got, width_at_the_cut_px=float(expect))
    check("T3 all: the line 9 grey levels below the cut and the ground are not marked", on_b <= 0.15 and off <= 0.002, share_of_the_dim_line_marked=on_b, share_of_the_ground_marked=off)
    left = R.rule_all(img, p, truth=truths[0] | truths[1])
    kept_a = float((left & near(truths[0], 4)).sum() / max((mask & near(truths[0], 4)).sum(), 1))
    gone_c = float((left & near(truths[2], 4)).sum() / max((mask & near(truths[2], 4)).sum(), 1))
    check("T3 all: the truth takes away the marks of the line that is in no truth and nothing else", kept_a >= 0.97 and gone_c <= 0.02 and not (left & ~mask).any(), kept_on_the_true_line=kept_a, left_on_the_line_without_truth=gone_c,
          pixels_added=int((left & ~mask).sum()))


def t4_svc(p: dict) -> None:
    # A bright slab over the lower two fifths of the picture lifts its mean and SD, so that "bright against the picture" (z)
    # and "stands out of its gap" (step) are two things, as they are in a real picture: here z = step - 0.82.
    ground, slab = 40.0, 120.0
    def make(h_bright, h_clear, h_faint, seed=4):
        lines = [dict(points=[(30, 20), (50, 284)], fwhm_px=4.0, height=h_bright), dict(points=[(80, 20), (100, 284)], fwhm_px=2.2, height=h_clear), dict(points=[(130, 20), (150, 284)], fwhm_px=2.2, height=h_faint)]
        img, truths = gr.planted(lines, ground=ground, noise_sd=4.0, seed=seed)
        img[182:, :] = ground + slab
        return img, truths, lines
    img, _, _ = make(150.0, 100.0, 20.0)
    mean, sd = float(img.mean()), float(img.std())
    # heights from the cuts: bright well above Z_HI; clear well above S_THIN and below Z_LO; faint a third of S_THIN
    h_bright = min((p["Z_HI"] + 0.9) * sd + mean - ground, 255.0 - ground - 12.0)
    h_clear = (p["S_THIN"] + 0.6) * sd
    h_faint = 0.35 * p["S_THIN"] * sd
    img, truths, lines = make(h_bright, h_clear, h_faint)
    f = gr.front(img)
    mask, thin, picks = R.rule_svc(img, f, p)
    z, step = f.z(), f.step()
    looks = []
    for truth in truths:
        on = gr.piece_share(f, near(truth)) >= 0.5
        looks.append((float(np.median(z[on])), float(np.median(step[on]))))
    inner = np.zeros(img.shape, bool)
    inner[:170, 8:-8] = True  # away from the slab and the ends of the lines
    def line_found(truth):
        return gr.found_share(truth & inner, thin, 1)
    def thick_on(truth):
        return float((mask & truth & inner).sum() / max((truth & inner).sum(), 1))
    check("T4 the bright long line is thick and has a centre line", thick_on(truths[0]) >= 0.95 and line_found(truths[0]) >= 0.95, z=looks[0][0], step=looks[0][1], Z_HI=p["Z_HI"],
          share_of_its_centre_in_thick=thick_on(truths[0]), share_with_a_line_within_1_px=line_found(truths[0]))
    check("T4 the clear dim line has a centre line and is not thick", thick_on(truths[1]) <= 0.10 and line_found(truths[1]) >= 0.90, z=looks[1][0], step=looks[1][1], Z_LO=p["Z_LO"], S_THIN=p["S_THIN"],
          share_of_its_centre_in_thick=thick_on(truths[1]), share_with_a_line_within_1_px=line_found(truths[1]))
    check("T4 the faint line has nothing", thick_on(truths[2]) <= 0.05 and line_found(truths[2]) <= 0.15, z=looks[2][0], step=looks[2][1], share_of_its_centre_in_thick=thick_on(truths[2]),
          share_with_a_line_within_1_px=line_found(truths[2]))
    # the thick pixels of the bright line: the line as wide as it is at LEVEL_THICK SDs above the mean, at most 2 REACH + 1
    sigma = 4.0 / 2.3548
    level = f.mean + p["LEVEL_THICK"] * f.sd - ground
    widest = 2.0 * p["REACH_THICK"] + 1.0
    expect = min(2.0 * sigma * np.sqrt(2.0 * np.log(h_bright / level)), widest) if 0 < level < h_bright else widest
    band = near(truths[0], 6) & inner
    got = float((mask & band).sum() / lm.length_px(truths[0] & inner))
    check("T4 thick is the line as wide as it looks at the rule's level", abs(got - expect) <= 0.8, marked_px_across=got, expected_px=float(expect))
    empty = inner & ~near(np.any(truths, axis=0), 8)
    check("T4 nothing is marked on the ground", float((mask & empty).sum() / empty.sum()) <= 0.002 and float((thin & empty).sum() / empty.sum()) <= 0.002, thick_share=float((mask & empty).sum() / empty.sum()),
          line_share=float((thin & empty).sum() / empty.sum()))


def t5_deep(p: dict) -> None:
    ground = 25.0
    radii_in = [32.0, 32.0 + 0.4 * p["D_RING"], 32.0 + 0.75 * p["D_RING"]]
    radii_out = [32.0 + p["D_RING"] + 14.0, 32.0 + p["D_RING"] + 34.0, 32.0 + p["D_RING"] + 54.0]
    lines = [dict(points=circle(r), fwhm_px=2.2, height=100.0) for r in radii_in + radii_out]
    img, truths = gr.planted(lines, ground=ground, noise_sd=4.0, seed=5)
    f = gr.front(img)
    step_of_a_ring = float(np.median(f.step()[gr.piece_share(f, near(truths[0])) >= 0.5]))
    # a faint ring inside the reach: its step is a third of the rule's cut
    faint_height = (p["S_DEEP"] / 3.0) * f.sd
    lines.append(dict(points=circle(32.0 + 0.57 * p["D_RING"]), fwhm_px=2.2, height=faint_height))
    img, truths = gr.planted(lines, ground=ground, noise_sd=4.0, seed=5)
    f = gr.front(img)
    zone = R.zone_of(img, f.v)
    traced, _ = R.rule_deep(f, zone, p)
    radius = float(zone["inscribed_radius_um"] / g.UM)
    check("T5 the zone is the dark disc inside the first ring", zone["found"] and abs(radius - 31.0) <= 3.0, found=float(zone["found"]), inscribed_radius_px=radius, planted_px=31.0)
    shares = [gr.found_share(t, traced, 1) for t in truths]
    check("T5 the rings within D_RING of the zone are traced", min(shares[:3]) >= 0.90, traced_shares=str([round(s, 3) for s in shares[:3]]), D_RING=p["D_RING"], step_of_a_ring=step_of_a_ring, S_DEEP=p["S_DEEP"])
    check("T5 the rings beyond D_RING and the faint ring are not", max(shares[3:6]) <= 0.05 and shares[6] <= 0.15, traced_shares_beyond=str([round(s, 3) for s in shares[3:6]]), traced_share_of_the_faint_ring=shares[6])
    inside = np.hypot(*(np.indices(img.shape) - 152.0)) < 26.0
    check("T5 nothing is traced inside the zone", not (traced & inside).any(), pixels=int((traced & inside).sum()))


def t6_truth(p: dict) -> None:
    lines = [dict(points=[(60, 20), (90, 284)], fwhm_px=2.5, height=110.0), dict(points=[(200, 20), (170, 284)], fwhm_px=2.5, height=110.0)]
    img, truths = gr.planted(lines, ground=35.0, noise_sd=4.0, seed=6)
    f = gr.front(img)
    pick = (gr.piece_share(f, near(truths[0])) >= 0.5) | (gr.piece_share(f, near(truths[1])) >= 0.5)
    before = gr.centre_lines(f, pick)
    after = gr.centre_lines(f, pick, keep=gr.on_vessel(truths[0]))
    kept = float((after & near(truths[0])).sum() / max((before & near(truths[0])).sum(), 1))
    gone = float((after & near(truths[1])).sum() / max((before & near(truths[1])).sum(), 1))
    check("T6 truth, centre lines: on the true line they stay, on the other they go, none is added", kept >= 0.95 and gone == 0.0 and not (after & ~near(before, 1)).any(), kept=kept, left_on_the_line_without_truth=gone)
    q = dict(p, T_ALL=80.0)
    mask = R.rule_all(img, q)
    left = R.rule_all(img, q, truth=truths[0])
    check("T6 truth, pixels: nothing is added and every mark more than 2 px from the truth goes", not (left & ~mask).any() and not (left & ~R.near_truth(truths[0])).any() and (left & near(truths[0])).sum() == (mask & near(truths[0])).sum(),
          marks_before=int(mask.sum()), marks_after=int(left.sum()))


def t7_large() -> None:
    module, z_star, margin = R.large2()
    # two wide bright lines, a faint one, and a thin bright one (28 um: a ridge, not a "wide vessel") that runs into the left border
    lines = [dict(points=[(0, 60), (303, 110)], fwhm_px=4.6, height=160.0), dict(points=[(40, 303), (150, 150), (300, 250)], fwhm_px=3.6, height=120.0), dict(points=[(20, 180), (290, 220)], fwhm_px=2.4, height=22.0),
             dict(points=[(200, 0), (262, 46)], fwhm_px=2.8, height=130.0)]
    img, truths = gr.planted(lines, ground=60.0, noise_sd=8.0, seed=7)
    mask, info = R.rule_large(img)
    plain, _ = R.rule_large(img, pad=0)
    mean, sd = info["mean"], info["sd"]
    z_planted = [(60.0 + line["height"] - mean) / sd for line in lines]
    on = [float((mask & t).sum() / t.sum()) for t in truths]
    check("T7 large: the bright lines are marked, the dim one is not", on[0] >= 0.9 and on[1] >= 0.85 and on[3] >= 0.85 and on[2] <= 0.1, marked_shares=str([round(v, 3) for v in on]), planted_z=str([round(v, 2) for v in z_planted]), Z_STAR=z_star)
    inner = np.zeros(img.shape, bool)
    inner[20:-20, 20:-20] = True
    band = near(truths[0], 6) & inner
    got = float((mask & band).sum() / lm.length_px(truths[0] & inner))
    check("T7 large: the stroke is the width at half height less the set maker's margin", abs(got - (4.6 - margin)) <= 0.5, marked_px_across=got, planted_width_less_margin_px=4.6 - margin)
    edge = np.zeros(img.shape, bool)
    edge[:, :2] = True
    at_border = truths[3] & edge
    check("T7 large: with the mirrored border a thin bright line is marked up to the border; as the set maker ran it, it stops 4 px short",
          float((mask & at_border).sum() / at_border.sum()) >= 0.7 and int((plain & at_border).sum()) == 0, marked_share_in_the_last_2_px=float((mask & at_border).sum() / at_border.sum()),
          marked_px_there_without_the_border=int((plain & at_border).sum()))
    inside = np.zeros(img.shape, bool)
    inside[14:-14, 14:-14] = True
    both = 2.0 * (mask & plain & inside).sum() / max((mask & inside).sum() + (plain & inside).sum(), 1)
    check("T7 large: inside the picture the marks are those of the rule as the set maker ran it", both >= 0.97, dice_inside=float(both))
    left, info2 = R.rule_large(img, truth=truths[0])
    check("T7 large: the truth takes the bright lines away that are in no truth and adds nothing", float((left & truths[1]).sum() / truths[1].sum()) <= 0.08 and float((left & truths[0]).sum() / truths[0].sum()) >= 0.9 and not (left & ~mask).any(),
          left_on_the_true_line=float((left & truths[0]).sum() / truths[0].sum()), left_on_another=float((left & truths[1]).sum() / truths[1].sum()), pieces_removed=info2["removed_by_truth"])


def main() -> int:
    p = R.params()
    t1_front()
    t2_drawer()
    t3_all(p)
    t4_svc(p)
    t5_deep(p)
    t6_truth(p)
    t7_large()
    failed = [r for r in RESULTS if not r["passed"]]
    (g.OUT / "tests.json").write_text(json.dumps(dict(parameters=p, checks=RESULTS, passed=len(RESULTS) - len(failed), failed=len(failed)), indent=1))
    print(f"{len(RESULTS) - len(failed)} of {len(RESULTS)} checks hold")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
