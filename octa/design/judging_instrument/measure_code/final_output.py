"""The summary that is handed back, in one file: work/final_output.json.

    python -I final_output.py

Table: work/tables/final_rows.json (final_rows.py). Claims: work/claims.json (claims.py). The texts
below are written by hand from the results; the numbers are those of measure.md.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = ROOT / "work"

DARKNESS = (
    "Only the thin-volume prototype is too dark, and the stand-in is not the cause. Median grey of the superficial slab, real / thin volume on the stand-in / "
    "thin volume on the three designs: AngioVue 3 mm 46 / 27 / 24 to 27; Triton 3 mm 63 / 46 / 38 to 44; PLEX Elite 3 mm 43 / 28 / 26 to 27 (27 to 48 % low). "
    "The export prototype is too bright on the same networks (68 and 74 to 78 against 46; 66 and 72 to 76 against 63; 64 and 70 to 76 against 43). "
    "The designs' capillaries are wider than the stand-in's (6.1 to 6.8 um against 5.6 um) and no sparser, yet as dark, because the thin-volume flow response dims "
    "their slow speeds (medians 0.18 to 0.31 mm/s against 1.2 to 1.5 mm/s measured in human capillaries): with speeds times 5 or removed they render at 30 to 37, "
    "3 to 10 grey levels above the stand-in where 19 are missing. Lumen series (thin volume, AngioVue 3 mm, no speeds): times 1.2 gives 38 to 44, times 1.35 43 to 50, "
    "times 1.5 48 to 56, every capillary 8 um 40 to 44; the designer's own 27 to 37 at times 1.35 on the stand-in is reproduced. So it needs saturated capillaries of "
    "8 to 9 um to reach ROSE-1, and then its slab of both complexes, right as built (64 to 68 against 67), is 25 to 40 % too bright (82 to 93) and half again too dense "
    "(0.71 to 0.79 against 0.49). Cause: a round capillary fills a third of its 18 um axial gate. A lone 6 um capillary reads 0.23 of the plateau (export prototype 0.52); "
    "in a rendered eye a 6 um capillary stands at 0.27 V (export 0.64 V); real ridges stand at 0.556 V (ROSE-1). With a gate of 10 um, 6 um capillaries give the real "
    "median (47) and density (0.29); B 0.15 at 18 um does the same on the bench (0.33). Export prototype: every capillary at 5, 6, 7, 8 um gives ridges of 0.60 to 0.66, "
    "0.65 to 0.71, 0.69 to 0.75, 0.72 to 0.78 V and medians of 0.36 to 0.45 V against the real 0.556 and 0.235: wider capillaries make it worse; what it lacks is loss "
    "(no speeds read at nominal, every capillary of the slab drawn: skeleton 24 to 26 mm/mm2 against 13.8). Jointly consistent with Su (B 0.32 at this sampling step), "
    "Mo's mean widening (5.7 um) and real ridge brightness, in the picture-plane law: beam 8.6 to about 12 um, B 0.32 to 0.55, lumen 4.5 um (ROSE-1) to 6.5 um "
    "(Edinburgh regions); in the volume law: gate 10 um or B 0.15 with 6 um, or the nominal gate 18 um and B 0.26 with 8 to 8.5 um. Mo's mean cannot choose between "
    "these (4.5 to 6.0 um for all), and no setting of either prototype gives Mo's independence of the lumen. Two more findings bear on 'darker than real': real exports "
    "of one device differ by a factor of 1.6 in skeleton length (ROSE-1 13.8, Edinburgh regions 22.3 mm/mm2; the Edinburgh regions have the numbers of ROSE-1's slab of "
    "both complexes), and a real deep export is shown about 1.25 times brighter than the same structures in the combined slab, which explains a good part of the dim "
    "deep slabs both designers report. Verdict: the instrument has to change in the thin-volume prototype (axial fill of capillaries), not the network's lumens; the "
    "network's share is its speeds, four to seven times too slow; the export prototype needs a loss of capillaries, and both need the display scale of each slab."
)

BENCH = [
    "Su 2016, channels of 8, 12, 24, 32 um against 64 um (published 0.77, 0.84, 0.93, 0.94): thin volume 0.71, 0.79, 0.90, 0.93 (own channel phantom); export 0.71, 0.81, 0.92, 0.95 without its blur of the eye and 0.61, 0.72, 0.88, 0.92 with it. Both 4 to 8 % low for the two thinnest channels.",
    "Su 2016, loss of plateau with sampling step (published 0.89 and 0.84 at 17.4 and 23.0 um against 11.5 um): thin volume 0.99 and 0.98 (absent), export 0.97 and 0.93 (a third to a half).",
    "Mo 2016, mean widening (published +5.7 um, SD 3.2, over lumens of mean 14.2 um). Phantoms, averaged over lumens like Mo's, read as Mo read: thin volume +5.7 um noise-free and +5.1 um in noisy pieces of 100 um; export +7.2 and +6.2 um (+5.3 um for lumens of 14 um and more, as its designer says). Inside rendered eyes, in Mo's slab of both complexes: thin volume +5.4 um (apparent widths mean 19.7 um, smallest 10.9 um; Mo 19.9 and 11), export +11.3 um; superficial slab: thin volume +5.1, +4.7, +5.7 um and export +8.8, +6.0, +9.9 um on AngioVue, Triton, PLEX.",
    "Mo 2016, no dependence of the widening on the lumen: reproduced by neither. Slopes of -0.15 um per um (export) and -0.20 to -0.50 (thin volume) on phantoms, -0.23 to -0.66 in rendered eyes; 273 segments would have shown 0.06. Capillaries are widened by 9 to 11 um, vessels of 39 um by 5 um; no pair of B and beam (20 pairs) or of gate and B (9 sets) removes the slope while keeping the mean.",
    "Mo 2016, smallest drawn width of 11 um (according to PubMed, https://doi.org/10.1167/iovs.15-18932, Mo read exports enlarged to about 1.3 um per pixel and took the peak and trough of the derivative of the profile): it is the pixel of the 304 grid (a line one pixel wide reads 10/9 px = 11.0 um after bicubic enlargement). Real ROSE-1 pictures read 11.3 um, renderings 11.4 to 11.9 um in both prototypes; the 15 um that both designers report is the noise-free phantom (14.5 and 15.0 um, reproduced).",
    "Yao 2021 (PLEX Elite, Otsu width minus lumen; published +4.7 um at 10 um sampling, +4.2 um at 18 um): export +7.7 to +7.9 and +14.4 to +14.7 um; thin volume +3.8 um noise-free and -1.0 um with noise at 10 um, +8.1 and +2.7 um at 18 um. Missed by both; the threshold depends on the rest of the picture.",
    "Gao 2016, background against signal strength (published mean 0.19, 0.59, 0.80, 1.20, 1.41 of its value at S = 1067 for S = 767 to 1217; SD over mean 0.59, 0.39, 0.31 at 917, 1067, 1217): export exactly the published mean (built in) and a flat SD over mean of 0.70; thin volume 0.20, 0.60, 0.81, 1.19, 1.34 and SD over mean 1.66, 1.18, 0.94 in the pit (0.76, 0.57, 0.48 in the whole-retina slab outside it). In neither does signal strength change the brightness of capillaries against wide vessels (ridges 0.677, 0.677, 0.675 V and 0.37 to 0.45 V at -0.2 to -0.6 log units).",
    "Brightness of a lone noise-free capillary of 5, 6, 7, 8 um over the plateau: AngioVue 3 mm thin volume 0.18, 0.23, 0.28, 0.32 and export 0.48, 0.52, 0.58, 0.61; Triton 3 mm 0.15, 0.20, 0.25, 0.29 and 0.34, 0.38, 0.43, 0.48; PLEX 3 mm 0.24, 0.32, 0.38, 0.44 and 0.42, 0.46, 0.51, 0.55; AngioVue HD 6 mm 0.13 to 0.24 and 0.37 to 0.48; Triton 6 mm 0.09 to 0.19 and 0.21 to 0.31; PLEX 6 mm 0.25 to 0.48 and 0.42 to 0.57. The prototypes differ by a factor of 1.4 to 2.4 on this number and no bench paper measures it for a round capillary (Su's channels are 17 um deep). In a rendered eye a ridge reads about 0.1 V above a lone capillary of its lumen.",
    "Grid of B and beam, picture-plane law (noisy pieces read as Mo, Mo's lumens): beam 8.6 um with B 0.15, 0.32, 0.47, 0.63 gives +9.2, +6.3, +4.8, +3.8 um; 11.8 um with 0.47 and 0.63 gives +6.4 and +5.1 um; 15 um with 0.63 gives +6.6 um. Mo's mean fixes a line (8.6 um with B about 0.38, 11.8 um with 0.55, 15 um with 0.75); Su's B 0.32 allows only its short end. Volume law: gate 18 um with B 0.26 or 0.15 gives +5.0 and +5.8 um, gate 10 um +5.3 um, gate 5 um +6.0 um (B 0.26) and +4.5 um (B 0.47); a beam of 15 um gives +9.5 um.",
    "Flow response. Thin volume reads speeds at nominal: a 6 um capillary at 0, 0.01, 0.03, 0.1, 0.2, 0.3, 0.6 mm/s reads 0.00, 0.08, 0.21, 0.56, 0.81, 0.92, 0.99 of saturated on AngioVue (5 ms) and 0.00, 0.05 to 0.06, 0.15 to 0.16, 0.43 to 0.45, 0.68 to 0.70, 0.83 to 0.85, 0.97 to 0.98 on Triton and PLEX; a segment with speed 0 is not drawn, one without a speed is saturated. Export reads no speeds at nominal (0.98 to 1.05 at every speed, zero included: an unperfused capillary is drawn at full brightness); with its alternative response switched on: 0.01, 0.13, 0.32, 0.69, 0.85, 0.95, 0.98. In rendered eyes the thin volume finds 35 ridges on capillaries slower than 0.05 mm/s where the export prototype finds 814 (0.9 % against 10.8 % of capillary ridges; such capillaries are 7 to 17 % of the designs' capillary length): slow capillaries are missing from its picture, not dimmer in it.",
]

VERDICT_HEAD = (
    "Neither prototype can be taken as it is, and they fail in opposite directions on the one thing that decides how a capillary bed looks: how bright a capillary is "
    "against a wide vessel and how many capillaries a slab shows. Real superficial slabs lie between them on every device at 3 mm (median grey, real / thin volume / "
    "export on the designs' networks: AngioVue 46 / 24 to 27 / 74 to 78; Triton 63 / 38 to 44 / 72 to 76; PLEX Elite 43 / 26 to 27 / 70 to 76). "
)


TABLE_KEY = (
    " Key to the table: 'physics' is the thin-volume prototype; real = median over the real pictures (quartiles) and their number;"
    " both prototype columns give the value on the networks of the three capillary designs (median of the three) and on the stand-in,"
    " nominal acquisition, at least three noise seeds per network; a value is near within 2 robust SDs of the real pictures or 10 %"
    " of the real median; the bracket in the cause is the distance of the designs' value from the real median in those SDs (line"
    " events: in standard errors of the difference of the two means); 'network' means that one of the four networks brings the"
    " prototype near, 'instrument' that the four networks differ among themselves by less than half the miss, 'both' neither."
)


def main() -> None:
    table = json.loads((WORK / "tables" / "final_rows.json").read_text())
    claims = json.loads((WORK / "claims.json").read_text())
    verdict_tail = (WORK / "verdict_tail.txt").read_text().strip() if (WORK / "verdict_tail.txt").exists() else ""
    out = {
        "report_path": str(ROOT / "measure.md"),
        "table": table,
        "darkness_finding": DARKNESS,
        "bench_findings": BENCH,
        "claims_not_reproduced": [f"{c['designer']}: {c['claim']} Measured: {c['measured']} Verdict: {c['verdict']}" for c in claims],
        "verdict": VERDICT_HEAD + verdict_tail + TABLE_KEY,
    }
    (WORK / "final_output.json").write_text(json.dumps(out, indent=1) + "\n")
    text = json.dumps(out)
    print("final_output.json:", len(text), "characters;", len(table), "rows;", len(claims), "claims;", len(BENCH), "bench findings")


if __name__ == "__main__":
    main()
