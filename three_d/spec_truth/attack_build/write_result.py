"""Writes the result of this reading of the draft to attack_build.json."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad"
KEY = (
    f"Short forms in this file: A: = {ROOT}/three_d/spec_truth/attack_build/ (my scripts and number "
    f"files); W: = {ROOT}/wt/octa_base/ (the instrument's branch; W:octa/ is "
    f"W:src/vivarium_eye_vessels/octa/); P: = {ROOT}/wt/port_base/src/vivarium_eye_vessels/ (the "
    f"port's branch); SI = {ROOT}/octa/design/instrument_v3/instrument_spec_v3.md; X: = "
    f"{ROOT}/three_d/exp1/ (truth/ and protocol/protocol.md only); D: = {ROOT}/three_d/spec_truth/ "
    "(the draft is D:truth_volume_spec_draft.md)."
)

FINDINGS = [
    {
        "title": "`shown` is 1 where a blink took the B-scan",
        "severity": "cannot be built or gives wrong labels",
        "where": "R5.1, R5.2; 7.3, the array `shown`; README sentences 12 and 13; section 13, the first "
        "sentence of the new 6.11",
        "what": "`shown` is made from `acquire.cells_at_a_scans` and `acquire.looks_seen` alone, and "
        "neither knows of a blink. In the first volume of a scan a blink takes a band of B-scans: their "
        "flow is multiplied by 0. For the four presets with one volume nothing else read those A-scans, "
        "and `shown` is still 1 there. The README then says 'the scan could have shown flow there' of "
        "voxels in which the scan read nothing. The definition is that of the experiment's protocol "
        "(3.3), whose scans have no motion and no line artifacts (its 2.3); the randomiser of a data "
        "set draws a blink in 9.9 % of the scans at amount 1. A dark line only dims a B-scan and does "
        "not change `shown`.",
        "how_shown": "Computed (A:blink.py, A:blink_little_eye.json): the planted little eye of the "
        "instrument's test helpers, `plex_3mm` on 100 A-scans of 10 um, one volume, six scans with one "
        "blink each. On the middle B-scan of the band the picture before display is 0.0 in every "
        "slab, and the rule of R5.1 marks 309 to 624 voxels there (2,214 to 4,979 in the band of 700 "
        "to 1,100 A-scans). In the code: "
        "W:octa/acquire.py:631-633 (`cells_at_a_scans(scene, beam_fwhm_um, volume, "
        "shifts)`) and 692-694 (`looks_seen(lumen, looks, above, looks_max)`): no argument carries a "
        "blink. W:octa/acquire.py:1028-1034: `left = np.where(plan.blink, 0.0, plan.gain)`; lines 81-82 "
        "of its head: flow and tail 'are nothing in a B-scan that a blink took'. W:octa/motion.py:34: "
        "'The first volume of a scan has blinks bands of B-scans without signal'. "
        "W:octa/randomise.py:276 and 612: `blinks_rate` 0.099, `int(blink < blinks_rate * amount)`. "
        "X:protocol/protocol.md, 2.3: 'no motion and no line artifacts'. R5.2 lists what `shown` "
        "follows; blinks are not in the list. Volumes by preset (a count, read from `PRESETS`): one in "
        "four of six.",
        "mend": "R5.1: add 'and no blink took the B-scan of the A-scan in that volume' (the record of "
        "a shot has the bands, the label `blink` has them per A-scan); R5.2: add the blinks; one "
        "planted test with a blink for a preset of one volume and for one of two. If the definition is "
        "to stay: say in R5.2, in the dictionary and in sentence 13 that a blink is not in `shown` and "
        "that the label `blink` says it, and drop 'is in depth what `visible` is in a picture' from "
        "section 13.",
    },
    {
        "title": "Pictures that are not on the grid of the A-scans",
        "severity": "will mislead a user or a builder",
        "where": "R1.1 (its reason); 4.1 item 7; R5.5; README sentences 9 and 12 and the line `label` "
        "of 7.5; `scenes.parquet` (7.3)",
        "what": "The text takes a picture to have one pixel an A-scan. That holds for the six presets "
        "as shipped, not for every run: `--params` may give a preset another `export_pixels` (up to "
        "1,024 on at most 512 A-scans), and the tests of the command do. Pictures and labels are then "
        "resampled. For such a run voxel (k, i, j) does not lie under pixel (i, j), the largest cover "
        "over a slab is not `lumen_<slab>`, and the line `label` has another shape than the label. The "
        "truth is always written, so such a data set would get sentences 9 and 12 as they stand, and "
        "the test of 4.1 item 7 could not pass on it.",
        "how_shown": "W:octa/presets.py:10 (`preset(\"plex_3mm\", export_pixels=1024)  # the same "
        "device, another export`); W:octa/labels.py:1764-1776 (a label is resampled bilinearly 'where "
        "the picture has another number of pixels'); W:octa/acquire.py:1135-1151 (the picture, "
        "bicubic); W:octa/dataset.py:1231-1241 (bounds 512 and 1,024); W:tests/test_octa_dataset.py:"
        "877-888 (runs with 95 and with 96 pixels on 100 A-scans). The draft has no word on it: the "
        "string 'export' does not occur. Today's README maps a pixel with `pixel_um` "
        "(W:octa/dataset.py:4687-4690), the truth with the pitch.",
        "mend": "R1.1 and sentence 12: 'for a preset whose pictures have one pixel an A-scan ({n} of "
        "{m} presets of this run); for the others a pixel and a voxel meet in millimetres, by the two "
        "sets of lines'. 4.1 item 7, the last sentence of sentence 9 and the line `label`: for those "
        "presets only; the test of the lines picks such a scene, and one more case holds a preset with "
        "another export. `scenes.parquet` gets `pixels`.",
    },
    {
        "title": "The bounds of a thin tube are the range of 24 places, not what the rule can give",
        "severity": "will mislead a user or a builder",
        "where": "R3.9 (the table and 'In words'); 4.2 item 10; "
        "`test_a_single_thin_tube_is_off_by_where_it_stands`; README sentence 2",
        "what": "The table gives the least and the greatest of 24 random places, and the test is to "
        "hold 'the bounds of R3.9 with their seed'. They are not bounds of the rule. A tube along the "
        "beam is counted by whole sample lines: a lumen of 6 um on lines 2.5 um apart has 4, 5 or 6 "
        "lines inside, which is 0.88, 1.11 or 1.33 of its volume, never within a tenth; the draft has "
        "0.89 to 1.10. A lumen of 4 um has 1 to 4 lines: 0.50 to 1.99. Sentence 2 of the README ('can "
        "be off by a tenth of its volume or more') is true and far too mild for the vessels between "
        "beds. The 24 places cannot be made again from the text: they follow from the order of the "
        "draws in a probe script, and were taken before the rounding of R3.4. And the '1 %' and the "
        "'tenth' of sentence 2 are numbers of a test and of a probe, where every number of a README "
        "comes from the rows or from constants of the modules (SI 7.4); R8.2 lists no such constant.",
        "how_shown": "Own computation from the words of R3.3 and R3.4 (A:planted.py, "
        "A:planted_own.json; A:lines_in_a_lumen.py, A:lines_in_a_lumen.json). 2,000 places, pitch 10 "
        "um, 4 x 4 lines, a tube 60 um long along the beam: 6 um 0.885 to 1.311; 12 um 0.893 to 1.151 "
        "(draft 0.89 to 1.15); 40 um 0.977 to 1.026 (draft 0.993 to 1.026, 4 places). Lines inside a "
        "lumen of 6 um at 400,000 places: 4 at 55.2 %, 5 at 37.4 %, 6 at 7.4 %; 24 places miss the six "
        "with a chance of 0.158, and the designer's did (D:design_rule/planted.json: 0.8862, 0.9858, "
        "1.1026). 4 um: 1 line at 17.6 %, 4 lines at 3.3 % of the places (planted.json: 0.51 to 1.48). "
        "At 18.75 um with 8 x 8 lines, 6 um: 0.78 to 1.36 by count (draft 0.79 to 1.34). The level "
        "rows agree with mine (6 um 0.919 to 1.115; 12 um 0.935 to 1.045; 40 um 0.987 to 1.006). The "
        "draws: D:design_rule/probe_rule.py:94-124.",
        "mend": "R3.9: for a tube along the beam give the count rule (lines inside, times the square "
        "of the line distance, over pi r^2) with its least and greatest for the diameters of the "
        "table, and call the 24 places a sample. The test plants three tubes (axis on a line, between "
        "two lines, between four) and holds the three counts exactly. Sentence 2 prints that bound for "
        "the pitch and the lines of the run, and takes the 1 % from a constant of `truth` that the "
        "volume test reads.",
    },
    {
        "title": "Three lines of the README that give a user wrong voxels",
        "severity": "will mislead a user or a builder",
        "where": "7.5, the lines `voxels`, `scan` with `not_shown`, and `classes`",
        "what": "(a) `voxels` holds one (k, i, j) for every node of the network. A network holds field "
        "and margin, so many nodes lie outside the volume, and numpy reads an index below 0 at the "
        "other side of the array without an error. (b) `scan` is the first scan of the scene, moved or "
        "not; `not_shown = vessel & ~shown` is right only for a scan with `a_scans_displaced` 0 (R5.5 "
        "says so; the line does not select). (c) `classes` gives 0, which its comment calls 'none', to "
        "a `vessel` voxel that lies on a centre line and holds no lumen (R3.7 allows such voxels and "
        "counts them).",
        "how_shown": "A:nodes_outside.py, A:nodes_outside_eye6001.json: prototype eye 6001, 3 mm, "
        "margin 0.4 mm, 300 A-scans of 10 um, by the line of the draft: 147,930 nodes, 90,553 in the "
        "grid (the count of the draft's [F]), 29,519 with an index below 0, of which 26,340 numpy "
        "would read at a wrapped place. The test of the lines keeps 'every end of a piece that lies in "
        "the field' (7.5, 'Reading it'); the printed lines have no such step.",
        "mend": "One line after `voxels`: `inside = ((voxels >= 0) & (voxels < "
        "truth[\"lumen\"].shape)).all(axis=1)`. `scan = scans[(scans[\"scene\"] == scene) & "
        "(scans[\"a_scans_displaced\"] == 0)].iloc[0]`, and the data set of the test has such a scan. "
        "The comment of `classes`: '0 none, or a centre line without lumen'.",
    },
    {
        "title": "Which voxel has a face, and what the README lines do with a place on one",
        "severity": "will mislead a user or a builder",
        "where": "R1.2 (last sentence); R1.4 ('One limit'); R3.7; `test_the_centre_line_is_exact`; "
        "`test_origin_and_step_find_the_voxel_of_a_node`",
        "what": "(a) 'The voxel that begins there, in the frame of the eye' does not say which row has "
        "the face between two rows. In the frame of the eye y grows upward, so a row would begin at "
        "its lower edge; the instrument and the scratch centre line give the face to the row with the "
        "larger index, which begins at its superior edge. The test of the centre line names this case, "
        "so a builder has to ask. (b) The limit of R1.4 is not the only one and is not as stated: the "
        "two lines compute in mm with a step of 0.005, and a place on a face falls to either "
        "neighbour by rounding, in a right eye too, and along depth.",
        "how_shown": "W:octa/scene.py:350-362 (`Grid.column`: 'fine column c holds the places from c "
        "to c + 1'; `Grid.row`: rows 'counted downward from the superior edge'); "
        "X:truth/tubes.py:467 (floor in grid coordinates). Own arithmetic with the second line of R1.4 "
        "(A:planted_own.json, A:faces_depth.json): of the 64 cell borders from -20 to 295 um, five "
        "(145, 150, 205, 210, 215 um) are put into the cell above; with the centre (0.3, -0.2) mm and "
        "8 A-scans of 10 um the face between rows 2 and 3 is given row 2 (exact arithmetic: 3), and in "
        "a left eye the face between two columns the smaller index, where R1.4 says the larger. Nodes "
        "do lie on borders: 1,118 of the 147,930 nodes of prototype eye 6001 have a depth of exactly "
        "0.01 mm (there the line is right).",
        "mend": "R1.2: 'a voxel has its face of smaller x, its superior face and its top; the raster "
        "decides this in whole steps'. R1.4: in place of the sentence on the left eye, 'for a place on "
        "a face of a voxel the two lines may give either neighbour'. The two tests plant their nodes "
        "off the faces; the face case of the centre line is planted in the units of the raster.",
    },
    {
        "title": "`shift_px` points outside `cover` near the border of the field",
        "severity": "will mislead a user or a builder",
        "where": "R5.4; 7.3, `shift_px`; `test_a_left_eye_flips_columns_and_the_x_of_a_shift`",
        "what": "A shift reaches 24 fine pixels, six A-scans. `cover` holds the field and nothing "
        "beside it. For an A-scan near the border the rule 'read `cover` at the fine columns C + x and "
        "the fine rows R - y' points outside the file, and below 0 numpy reads the other edge of the "
        "field without an error. The instrument reads there on its own grid, which reaches 32 fine "
        "pixels beyond the field. The test as worded cannot hold for those A-scans. Section 14 knows "
        "that the margin was left out; the rule and the dictionary do not say what follows from it.",
        "how_shown": "W:octa/motion.py:127 (`_MOST_SHIFT_PX = 24`); W:octa/scene.py:157-158 and "
        "324-328 (4 fine pixels an A-scan, 8 A-scans beyond the field); W:octa/acquire.py:529-538 "
        "(`rows = before_centre - sy`, `columns = before_centre + sx`; refused only beyond the fine "
        "grid); R4.1 (the shape of `cover`: cells x 4 a_scans x 4 a_scans).",
        "mend": "R5.4 and the dictionary: 'where C + x or R - y lies outside 0 to 4 a_scans - 1 the "
        "A-scan read beside the field, which no file holds'; the row of a scan counts those A-scans; "
        "the test reads the A-scans whose places lie in the file.",
    },
    {
        "title": "A run of legacy networks and the dictionary",
        "severity": "will mislead a user or a builder",
        "where": "7.3 ('How one source makes it': '`other_files()` loses the switch for networks'); "
        "7.2, last sentence; R8.4; the three new columns of `scans.parquet`",
        "what": "A run with `--legacy-networks` writes none of the new files, so its dictionary must "
        "not describe them: `check_dictionary` refuses a data set that lacks a file its dictionary "
        "describes. `other_files` therefore keeps a switch (the truth written or not); it does not "
        "lose one. The text does not say what else such a run holds: whether `scenes.parquet`, "
        "`crossings.parquet` and `volumes.json` are written, whether `DATA_DICTIONARY.md` has the "
        "section 'Volumes', and what `scene`, `a_scans_displaced` and `voxels_shown` of `scans.parquet` "
        "are when no `shown` is made. Legacy runs are a tested way of the command today.",
        "how_shown": "W:octa/dataset.py:846-856 and 895-900 (`other_files(fine_labels, keep_networks, "
        "harness)`: the networks 'are among them if the data set has them'); W:octa/dataset.py:"
        "4801-4807 (the check expects the files of a network only when kept); SI 7.4 ('or the "
        "reverse'); W:tests/test_octa_dataset.py: 8 lines with `legacy_networks=True` or "
        "`--legacy-networks` (grep). R8.3: `truth.shown` refuses a legacy scene.",
        "mend": "One paragraph in 7.3: `other_files(fine_labels, truth, harness)`; in a legacy run the "
        "two tables, `volumes.json`, the folder `scenes/` and the section 'Volumes' are not written, "
        "and `scans.parquet` has `scene` and `a_scans_displaced` and no value in `voxels_shown` (or "
        "say that the three columns are left out). "
        "`test_legacy_networks_write_no_truth_and_the_readme_says_so` holds it through "
        "`check_dictionary`.",
    },
    {
        "title": "The truth is not dropped before the cells, and the cover is not in the estimate",
        "severity": "will mislead a user or a builder",
        "where": "R8.5 (first bullet, 'Estimated', 'Not measured'); R8.4 (the sketch); 7.3 "
        "(`voxels_truth_only`, `voxels_cells_only`)",
        "what": "R8.5 says that the truth of a scene is written and dropped before its cells. The "
        "sketch of R8.4 makes the cells while the truth is held, then draws the measures, and writes "
        "the truth after that; and the two columns that compare truth and cover need both. The "
        "estimate of 1.5 GB leaves out the cover, 256 MB at 500 A-scans. With the scene (0.6 GB), the "
        "arrays (0.32), the cover (0.26) and one band of 8 x 8 lines (0.56) the sketch stands at about "
        "1.74 GB, and at 2.06 GB if `truth.flipped` copies for a left eye: at the bound of 2 GB of the "
        "6 mm test in which truth and cells are to be drawn. Each kind and each bed by itself are "
        "eight more unions (3 kinds, 5 beds), not seven.",
        "how_shown": "My arithmetic from the numbers of R8.5 and 7.4 and the shape of R4.1: 64 x "
        "2,000 x 2,000 = 256,000,000 bytes; 500 x 500 x 64 x 20 = 320,000,000. In the sketch `cells = "
        "truth.cells(...)` stands two lines above `del arrays, written`, and `_scene_row(run, made, "
        "arrays, cells, truth.measures(...), ...)` takes both. Nothing of it was measured.",
        "mend": "Count the two columns cell by cell from `scene.cell(k)` while the truth is held (one "
        "cell of the fine grid is 4 MB at 500 A-scans), draw the measures, write the truth and drop "
        "it, then make `cover` and write it; `truth.flipped` gives views. Put the sketch into that "
        "order, the cover into the estimate, and write 'eight'.",
    },
    {
        "title": "A pitch above 20 um is refused, and not before the run",
        "severity": "will mislead a user or a builder",
        "where": "R8.6 (first sentence) against R3.2 and R8.3",
        "what": "'Before a run begins nothing new can be refused' cannot hold beside 'a pitch above "
        "20 um is refused'. A preset changed through `--params` may have any field and up to 512 "
        "A-scans: 6 mm on 256 A-scans are 23.4 um. Its truth is always written, so the run would stop "
        "in `tubes.check_tubes` after a network was read or an eye grown, with a `ValueError` of a "
        "module that knows no preset. The rule of the command is that what is wrong with the "
        "arguments is refused before an eye is grown, by the name of the entry.",
        "how_shown": "W:octa/dataset.py:1231-1241 (the only bounds on a pattern: 512 A-scans, 1,024 "
        "pixels); W:octa/dataset.py:2932-2939 (the rule, in `write_dataset`); "
        "W:tests/octa_helpers.py:62 and W:tests/test_octa_dataset.py:2322-2326 (patterns changed "
        "through params). 6,000 / 256 = 23.4 (my arithmetic).",
        "mend": "R8.6: 'Before a run begins: a preset whose pitch is above 20 um is a usage error "
        "that names the preset, its field and its A-scans', checked where the pattern is checked "
        "today; one case beside the test of 513 A-scans.",
    },
    {
        "title": "A test that cannot fail",
        "severity": "will mislead a user or a builder",
        "where": "Section 9, `tests/test_octa_truth.py`: "
        "`test_the_truth_reads_nothing_of_a_preset_but_its_pattern`",
        "what": "`truth.volume` takes tables, a centre, a field and a number of A-scans (R8.2). It has "
        "no preset to change. Called with the grids of two scenes whose presets have one pattern it "
        "gets the same arguments twice, so the test passes whatever the code does. A preset could "
        "leak into the truth only in the command.",
        "how_shown": "The signature of `truth.volume` in R8.2 and the reason given there ('the truth "
        "then rests on nothing of a preset but its field and its A-scans').",
        "mend": "Move it to `tests/test_octa_dataset.py`: two runs on the same networks whose preset "
        "differs in inset, slabs and beam (through params) give `truth/<prefix>.npz` with the same "
        "bytes and `cells/<prefix>.npz` with other bytes.",
    },
    {
        "title": "`truth.volume(..., depth=...)` has no rule for the hard label",
        "severity": "will mislead a user or a builder",
        "where": "R8.2 (`depth: tuple[float, float, int]`), R8.3, R2.2",
        "what": "The three members of `depth` and their unit are not named. On another depth step the "
        "rules of the file have no form: `vessel` and `truth.check` are fixed at `lumen >= 10240`, "
        "which is half a voxel of 5 um and a fifth of one of 12.5 um (51,200 units); `first_cell`, "
        "`origin_mm[0]` and the divisor of the README are those of 5 um. The data set uses none of it.",
        "how_shown": "R2.2 ('`vessel` is `(lumen >= 10240) | (centreline >= 0)`'); R8.2 ('12.5 um is "
        "3,200', 'the data set uses neither'); the test of 12.5 um in section 9 is of `tubes.shares`, "
        "which serves that grid already.",
        "mend": "Leave `depth` out of `truth.volume` in version 1 (section 10 rests the later grid on "
        "`tubes.shares`), or name the three members with their unit and write 'half of the units of a "
        "voxel' in R2.2 and R8.3.",
    },
    {
        "title": "`truth.volume` cannot refuse a field at the edge of a network",
        "severity": "will mislead a user or a builder",
        "where": "R3.1 (fourth point), R8.2, R8.3",
        "what": "'No piece is cut at the border' rests on the scene, which refuses a field that does "
        "not lie in the network with its border. `truth.volume` is public, takes no description and "
        "so does not know field and margin. For a field that reaches to the edge of the margin it "
        "gives a volume in which the lumen of the pieces just outside is missing, and says nothing; "
        "R8.2 offers the function to 'anyone with the package'.",
        "how_shown": "W:octa/scene.py:1443-1461 (`_check_field_in_network` reads `meta[\"field\"]` and "
        "the border of the preset); the format keeps a piece 'when its middle lies in field and "
        "margin' (CLAUDE.md of the development branch, Data Structure, Network); R8.3 has no door for "
        "it.",
        "mend": "`truth.volume` takes the description, as `truth.crossings` does, and refuses a field "
        "that does not lie in field and margin with the widest lumen radius and half the longest "
        "piece to spare; one planted test.",
    },
    {
        "title": "'Line for line' against the five operations",
        "severity": "wording",
        "where": "R3.3 (last paragraph), R3.8, section 12 (package A)",
        "what": "'The builder ports line for line' and 'the module uses no power operator and no sum "
        "of floating-point numbers over an axis' cannot both hold: the lines named use both. And the "
        "check of package A ('the heights of eye 6001 are those of the scratch module') has no "
        "tolerance, though `truth.tubes_of` takes the ends from the tables and the scratch form from "
        "the fine grid of a scene, by other operations.",
        "how_shown": "X:truth/tubes.py:280 (`np.sqrt((along**2).sum(axis=1))`), 283 (`unit[:, 0] ** 2 "
        "+ unit[:, 1] ** 2`), 316 (`radius[of] ** 2`), 199-200 (`pieces.start * of_scene_um`).",
        "mend": "'Ported operation by operation, with products for the squares and the terms of a "
        "length added one by one'; give the check a tolerance (assumed: 1e-9 um).",
    },
    {
        "title": "Every drawn artery and vein has bed 1, and the dictionary does not say so",
        "severity": "wording",
        "where": "Section 2, the rows `bed` and `beds`; 7.3 (`lumen_mm3_bed<n>`, "
        "`lumen_units_by_bed_and_layer`); README sentence 10",
        "what": "By the role table of the format a drawn vessel is of the superficial bed wherever "
        "it lies. `bed` 1, the volume of bed 1 and the row of bed 1 in the table of beds by layers "
        "therefore hold all drawn arteries and veins with the superficial capillaries. A user who "
        "reads 'superficial' as a capillary bed gets it wrong, and the row of bed 1 in the README's "
        "table of beds by layers mixes the wide vessels with the superficial capillaries.",
        "how_shown": "P:retina/interchange.py:216-217 (`(\"kept segment of the node table\", (ARTERY, "
        "VEIN), (SUPERFICIAL,))`, `(\"stem\", (ARTERY, VEIN), (SUPERFICIAL,))`).",
        "mend": "The dictionary entry of `bed`: '1 superficial, which every drawn artery and vein "
        "has'; sentence 10 names it under its table.",
    },
    {
        "title": "Marks of a brief in the headings",
        "severity": "wording",
        "where": "The headings of sections 1 to 12: '(Q1)' to '(Q12)'",
        "what": "Each heading carries the number of a question that the text does not hold. It says "
        "how the work was set, which a text that is meant to last does not say. It also reads as a "
        "requirement of the instrument's specification, whose section 12 numbers its rows Q1 to Q30 "
        "and to which this draft adds Q31 to Q33.",
        "how_shown": "grep on the draft: twelve headings, lines 43 to 817; no 'Q1' is defined in it. "
        "SI, section 12: 'Rows Q1 to Q25 keep their numbers from version 2; Q26 to Q30 are new'.",
        "mend": "Drop the twelve marks.",
    },
    {
        "title": "A sentence of the notice is quoted",
        "severity": "wording",
        "where": "Section 11, first sentence",
        "what": "It repeats a sentence of the notice word for word. The owner's decision keeps the "
        "words in one constant because they may still change, and lets documents say only that the "
        "presets carry a notice and where it stands. R11.1 says the same of files, and the section "
        "quotes all the same.",
        "how_shown": "SI 10.2, D26, point 7: 'It is ONE constant, and nothing else in the package "
        "repeats its words but the shipped file'; added at 21:51 UTC: 'the words of the notice may "
        "still change before the merge'.",
        "mend": "'By its words (`presets.NOTICE`) [Left out of this copy: words of the notice of three device presets.] the presets are "
        "covered': cite the constant, do not quote it.",
    },
]

CHECKED = [
    KEY,
    "Names that the draft leans on are in the instrument's branch as cited: `raster.DZ_UM` "
    "(W:octa/raster.py:119), `Scene.cell(k).cover`, `Slab.first`, `Slab.end`, `Slab.lumen`, "
    "`Grid.blocks`, `Grid.centre_mm`, `field_mm`, `a_scans` (W:octa/scene.py:299-406, 549-575, "
    "763-780), `acquire.cells_at_a_scans` and `acquire.looks_seen` (W:octa/acquire.py:631, 692), "
    "`surfaces.from_layer_grid` (W:octa/surfaces.py:213), `_as_written` with `stored[:, ::-1]` "
    "(W:octa/dataset.py:2658-2662), `_npz`, `_write`, `_write_whole`, `_json`, `_fill`, "
    "`_write_scan`, `_FOLDERS`, `settings[\"networks\"][\"kept\"]`, the columns `id` and `mirrored` "
    "of a scan's row, `OF_THE_LABELS` and `PUBLIC` (W:tests/test_octa_package.py:200, 206), "
    "`len(reading) == 9 and len(formula) == 5` (W:tests/test_octa_dataset.py:1345).",
    "The exchange format in both branches: eleven `SURFACES` in the order of R2.1, `TREE_ROLES = (0, "
    "1)`, the key `crossings` with `x`, `y`, `artery_on_top`, `save(prefix, nodes, segments, meta, "
    "layer_grid)`, which writes over files that are there, so a stopped scene can be written again "
    "(P:retina/interchange.py:225, 252-264, 285, 312-339). `z_ilm` is a depth in the frame of "
    "`depth` (0 nearly everywhere, negative over a vessel that rises: lines 108-116), so `layer` 0 "
    "'above `z_ilm`' and a flat top do not contradict each other. The surfaces are read with four "
    "products and sums (W:octa/surfaces.py:179-191).",
    "Number types: the six 3 mm prototype networks have 124,809 to 147,930 nodes and 130,412 to "
    "155,275 pieces (row counts of their parquet files); the 6 mm prototype scene has 401,540 pieces "
    "(the draft, R8.5; not counted by me). int32 for `piece` and `centreline` holds them; int8 holds "
    "a shift (at most 24 fine pixels, W:octa/motion.py:127); uint16 holds 20,480 and 51,200 units and "
    "the 4,080 of `cover_a_scans`; a sum of `lumen` can reach 512 x 512 x 128 x 20,480 = 6.9e11 and a "
    "whole number of a table is 64 bits (W:octa/dataset.py:397-403). I found no type that cannot hold "
    "its values.",
    "The rule of R3.3 to R3.5 as written, in a script of my own (A:planted.py, A:planted_own.json): "
    "a tube along the beam from 20 to 60 um with a radius of 5 um (the draft names no tube) fills "
    "the cells 3 to 12 and no other, none empty; a tube at 45 degrees agrees with 'is this point "
    "within the radius?' asked every 0.01 um on all 44 lines with a chord, worst end 0.0077 um, and "
    "fills cells 3 to 10 where the level tube at its mean depth fills 6 and 7; two tubes that cross "
    "give units of both = units of each less the units in both as whole numbers (397,237 = 325,276 + "
    "82,580 - 10,619), and the wider has all 8 voxels that both reach; the shoulder of R3.1 is "
    "293.84 um^3 by its form and 293.35 by lines 0.25 um apart. 16 x 1,280 = 64 x 320 = 20,480.",
    "The line `label` of 7.5 is the expression by which the label is made for a preset with one "
    "pixel an A-scan (W:octa/labels.py:1529-1541, 1773-1776; W:octa/scene.py:396-406).",
    "The order of the packages: A to E need nothing that the instrument's branch lacks (its "
    "`interchange` has the eleven surfaces, the role table and the key `crossings`; "
    "W:tests/octa_helpers.py:803 already builds eleven flat surfaces).",
    "SI 7.2 to 7.4 and D26 against sections 7 and 11: the row of a scene is written last, as the "
    "row of a scan is; no column holds a time; the closing step reads heads and rows only; "
    "`noncommercial_presets` of `dataset.json` stays. No contradiction beyond the findings.",
    "What a reader who distrusts simulated labels would ask and the sentences of the README "
    "answer: the hard label is no volume (4), two vessels in one voxel (5), no device, a flat "
    "top, lumen only (6 to 8), the instrument's own drawing (9), the faults of depth counted and "
    "not mended (10), `shown` no visibility (13). No lumen is cut at the top or the bottom of "
    "the grid: the axis grows (R1.3). What they do not answer is in findings 1, 3, 4, 12 and "
    "14.",
    "The notice: no number or picture of a preset under it was made here (the blink probe uses "
    "`plex_3mm`); I found no number of such a preset in the draft beyond counts and sizes "
    "(A-scans, pitches, cells of a scene); the numbers of 4.3 and of section 5 are of `plex_3mm`.",
]

NOT_CHECKED = [
    "No truth volume, cells file or `shown` was built, and nothing was run on a whole eye. My "
    "planted cases are my reading of R3.3 to R3.5 in one script without tests; 8 x 8 lines were "
    "only counted (A:lines_in_a_lumen.json).",
    "The numbers that the draft cites from [R], [U], [M], [F] and [K] were not held against their "
    "files, but for D:design_rule/planted.json. Not read: the capillary specification, the port's "
    "makers (beds.py to places.py), compose.py, most of labels.py and acquire.py, the protocol "
    "outside 2.3 and 3.3, the two addenda, D:scope_*.md, D:design_*.md, D:write.json, the JSON files "
    "of the planning run.",
    "Whether a crossing of the description can lie on a node of a drawn piece. Then two pieces of "
    "one vessel cross 'nearest the place' (R6.2) and a second computation needs a rule for which is "
    "named; and `artery_above` has no value for two axes at one depth. I would need the crossing "
    "points of the 475 crossings against the nodes of their pieces.",
    "Whether the same network is written once per preset. The tests name a network by eye and "
    "field and the command reads it for every preset of that field, so `networks/<prefix>` may hold "
    "the same bytes several times an eye. I would need to know what a run of all six presets "
    "writes; it changes the sizes of 7.4, not a rule.",
    "The memory of finding 8 is arithmetic, not a measurement. Whether `truth.flipped` copies is "
    "the builder's choice.",
    "How many scans of a usual run have a displaced A-scan, so how often the changed line `scan` "
    "of finding 4 finds a scan; the draft lists it as not settled.",
    "Whether the networks of the port hold nodes exactly on a border of depth cells, as the "
    "prototype does at 0.01 mm.",
    "Whether `truth.py`, which loads `scene` and `acquire`, fits the rules that "
    "W:tests/test_octa_package.py holds for the modules of `OF_THE_LABELS`: I read the two names "
    "and not the tests.",
    "The 6 mm prototype network was not opened. A listing of the folder of the prototypes showed "
    "the sizes of its four files; I use them for nothing.",
    "Whether sentence 9 of the README should also name the radius that a preset draws: the inset "
    "is 0 in the three presets without a notice, and I did not look at the other three.",
]

RESULT = {
    "written_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    "of": f"{ROOT}/three_d/spec_truth/truth_volume_spec_draft.md",
    "result_file": f"{ROOT}/three_d/spec_truth/attack_build.json",
    "in_three_sentences": (
        "The rule that draws a tube can be built as it is written: my own script from its words "
        "gives the planted cases that I tried, and the functions, columns and files of the "
        "instrument and of the exchange format that I looked up are there as the draft names them. "
        "What is wrong lies "
        "around the rule: `shown` is 1 in a band that a blink took, the text takes one pixel an "
        "A-scan where a run may export another grid, the printed bounds of a thin tube are a "
        "sample of 24 places (a lumen of 6 um along the beam is 0.88, 1.11 or 1.33 of its volume), "
        "and three lines of the README hand a user wrong voxels. For the builder there are four "
        "pairs of sentences that cannot both hold (memory order, the pitch above 20 um, a legacy "
        "run and the dictionary, 'line for line') and one test that cannot fail; each has a mend "
        "of a sentence or a line."
    ),
    "verdict": "a builder can work from it after the mends I list",
    "findings": FINDINGS,
    "checked": CHECKED,
    "not_checked": NOT_CHECKED,
    "refused_by_a_safeguard": (
        "Nothing was refused. One run of my own stopped on a wrong argument of mine "
        "(`legacy_network` wants the layer grid by name) and was run again."
    ),
    "files": [
        f"{ROOT}/three_d/spec_truth/attack_build/{name}"
        for name in (
            "planted.py",
            "planted_own.json",
            "planted_own.log",
            "lines_in_a_lumen.py",
            "lines_in_a_lumen.json",
            "nodes_outside.py",
            "nodes_outside_eye6001.json",
            "faces_depth.json",
            "blink.py",
            "blink_little_eye.json",
            "blink.log",
            "write_result.py",
        )
    ],
}


def main() -> None:
    Path(sys.argv[1]).write_text(json.dumps(RESULT, indent=1, ensure_ascii=False) + "\n")
    print(len(FINDINGS), "findings;", RESULT["written_utc"])


if __name__ == "__main__":
    main()
