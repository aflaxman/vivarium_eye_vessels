"""Part 6: what is left: pictures of single eyes that were sent to the owner, the few-label
experiments (from the run notes alone: their folders are closed), the last check of the instrument's
core, the review of the truth volume's use, and seeds that tests hold as examples."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import REPO, S, e, s, write  # noqa: E402

INST = S + "/octa/design/instrument_v3/instrument_spec_v3.md"
LAST = S + "/octa/design/instrument_v3/LAST_CHECK_RESULT.md"
MOD = REPO + "/docs/model.md"
T = REPO + "/tests"
TV = S + "/truth_volume"

ENTRIES = [
    e(
        "6001",
        6001,
        6001,
        "eye",
        "looked at and SHOWN more than any other eye: at least eight pictures of it were sent to the owner (the "
        "fundus eye with and without the closing stage; simulated OCTA of its 3 mm field with labels and with "
        "motion; its truth in depth; its signal volume in four families of depth physics) and six slides of "
        "the deck show it; the reference network of the instrument's examples",
        "pictures for the owner and the deck (3 to 6 December)",
        [
            s("RUNS", 166, "- Picture sent 22:45: macula/engine_verify/sheets/pole_6001.png (the engine check's own drawing, eye 6001 unchanged and with the closing stage)."),
            s("RUNS", 1332, "- Picture sent to the owner at 12:42: updates/instrument_eye6001_angiovue_3mm_1241.png, marked as my own quick"),
            s("RUNS", 1513, "- PICTURE SENT 13:53: updates/instrument_labels_eye6001_1353.png (pictures and labels of one simulated scan; made by"),
            s("RUNS", 1980, "- Picture sent at 17:35: updates/instrument_motion_eye6001_1734.png (script updates/instrument_try/render_motion.py"),
            s("RUNS", 2959, "- Picture sent to the owner: N/updates/truth_in_depth_0317.png (dark; eye 6001, grid of plex_3mm, which is NOT under the"),
            s("RUNS", 3858, "- N/updates/depth_physics_four_families_1314.png (3344 x 3013): truth of eye 6001 (training eye) and the same cut"),
            s(INST, 4805, "2. *What `visible_<slab>` is, and what it is not.* On the reference network of eye 6001 (3 mm about the fovea,"),
        ],
    ),
    e(
        "6005",
        6005,
        6005,
        "eye",
        "looked at: the builder's drawing of its largest gap and four variants of its 3 mm scan were sent to the owner",
        "E36 and E37: pictures for the owner",
        [
            s("RUNS", 1137, "- Picture sent to the owner at 11:08: updates/e36_largest_gap_eye6005_1108.png (the builder's drawing of the"),
            s("RUNS", 1419, "- Picture sent to the owner at 13:15: updates/instrument_eye6005_four_variants_1314.png (four variants of eye 6005"),
        ],
    ),
    e(
        "2001",
        2001,
        2001,
        "eye",
        "looked at and SHOWN: pictures of it were sent to the owner (a sheet of E28; the wide vessels at the rim "
        "of its zone; its truth in depth as a package eye; its first OCTA pictures as a package eye at 3 mm and "
        "at 6 mm); the first eye of the example data set; called an unusual eye by a judge",
        "pictures for the owner (4 to 6 December)",
        [
            s("RUNS", 344, "- Pictures sent to the owner: 01:51 (chart of the 30 grader trainings), 02:20 (E28 sheet of eye 2001)."),
            s("RUNS", 4749, "- THE PICTURE: updates/truth_first_2001.png (code updates/code/truth_first_{network,volume,figure}.py; colours"),
            s("RUNS", 4923, "A THIRD SHEET SENT TO THE OWNER at 00:52: eye 2001 at 6 mm with plex_6mm (updates/first_octa/)."),
            s("RUNS", 175, "(seed 2001: an artery of 50 to 60 um at 0.40 mm; the package's own card: 1 -> 5 of 14 eyes more than two tolerances too near)"),
        ],
    ),
    e(
        "0 to 2 (draws of E27, E27b, E27c); 0 to 5 (draws of E35)",
        0,
        5,
        "draw",
        "used: draws of k real labelled images from the training part of a label set in the few-label "
        "experiments ('three draws'; E35: Q1 on six draws, Q2 on draws 0 to 2, block A5b on draws 3 to 5)",
        "E27, E27b, E27c, E27d, E35: the few-label test (2D)",
        [
            s("RUNS", 122, "the earlier simulator and the null set; k = 1, 5, 20; three draws)."),
            s("RUNS", 2045, "draws (95 % interval over draws, floor 0.010); Q2 the kinds at 0.002 and 0.0003 on draws 0 to 2 (four differences"),
            s("RUNS", 2129, "A5 (60 cells, 77.0), L5 (6 cells with twice the steps, 14.25), A5b (36 cells on draws 3 to 5, 46.2), S5q (48"),
        ],
        "The folders of these experiments (octa/eval) are closed to this reader: how a draw number becomes a "
        "seed is not known here.",
    ),
    e(
        "20261204",
        20261204,
        20261204,
        "draw",
        "used: the seed of a second draw of a simulated training set in E35 ('U + null and random curves + a "
        "second draw (seed 20261204)')",
        "E35, the few-label test with a larger network",
        [s("RUNS", 2043, "labels; U + null and random curves + a second draw (seed 20261204); pre-training seeds 0 and 1 for every set at")],
        "Whether it seeds the bed, the noise or the random curves is not said in the run notes.",
    ),
    e(
        "0, 1",
        0,
        1,
        "training",
        "trained: pre-training seeds 0 and 1 of every set at both network sizes in E35; two trainings of every "
        "start in E27c; the two seeds of E19's sets",
        "E19, E27c, E35: training seeds of the 2D experiments",
        [
            s("RUNS", 2043, "pre-training seeds 0 and 1 for every set at"),
            s("RUNS", 71, "(units, two seeds)"),
        ],
    ),
    e(
        "11, 2001, 103 (grown); 2001, 2002 (a data set)",
        11,
        2002,
        "eye",
        "grown with two commits and compared entry for entry in the last check of the instrument's core (seeds "
        "11 and 2001 with the defaults; 11 and 103 on the coarse plexus); a data set of the seeds 2001 and 2002 "
        "was written with each tree",
        "E18, the instrument core: the last check ('no existing output changed')",
        [
            s(LAST, 78, "- Four eyes grown with 19c8f284 and with the head (seeds 11 and 2001 with the defaults: 11,664 and 11,606 sites"),
            s(LAST, 80, "- A dataset of the seeds 2001 and 2002 in four fields with previews, written by python -m vivarium_eye_vessels.retina.dataset"),
        ],
        "Single seeds.",
    ),
    e(
        "57, 2001 (scans); 11, 2001 (a vessel data set)",
        11,
        2001,
        "eye",
        "used in the review of the truth volume's use: octa_dataset --eyes 57,2001 with given networks, two "
        "presets, two scans a scene, --flow --seed 3 (eye 57 written as a left eye); a vessel data set of the "
        "seeds 11 and 2001 was written from each tree",
        "truth volume in the package: the review of its use",
        [
            s(TV + "/review_use.json", 31, "octa_dataset review_use/dataset --eyes 57,2001 --presets plex_3mm,angiovue_3mm --fields fovea --scans-per-scene 2 --networks review_use/networks --flow --seed 3"),
            s(TV + "/review_use.json", 131, "vessel_dataset OUT --seeds 11,2001 from each tree (PYTHONPATH, /opt/vev): 83 files each, the same bytes in every file"),
        ],
        "Single eyes. '--seed 3' is the seed of the data set command (its scans' seeds follow from it).",
    ),
    e(
        "0 to 399",
        0,
        399,
        "scan",
        "used: the settings and the plan of the motion of the scans of the seeds 0 to 399 were drawn to count "
        "scans that do not move (no picture made)",
        "truth volume in the package: the review of its use",
        [s(TV + "/review_use.json", 181, "For seeds 0 to 399: randomise.draw(PRESETS[name], seed), motion.plan(device, seed, volume, drawn.motion, drawn.blinks)")],
    ),
    e(
        "0, 1, 11, 2^63 + 1, 2^64 + 1, 10^30, 10^4299",
        0,
        11,
        "eye",
        "held in a test of the package as fixed examples: the keys and hashes of seven seeds of the tissue's "
        "randomness (no eye is grown for them)",
        "the package's tests of tissue.py",
        [
            s(REPO + "/CLAUDE.md", 132, "and so are the keys and hashes of seven seeds (`tests/test_retina_tissue.py`, exactly)"),
            s(T + "/test_retina_tissue.py", 46, "SEEDS = {"),
        ],
        "'from' and 'to' span 0 to 11; the four seeds above 2^53 are named in 'numbers' and left out of the span.",
    ),
    e(
        "4, 3",
        3,
        4,
        "eye",
        "grown on a coarse plexus in the tests of the vessel data set command (a data set of the eyes 4 and 3, "
        "in that order); seed 4 of a coarse plexus is the eye whose path differed between sets of instructions",
        "the package's tests of retina/dataset.py",
        [
            s(T + "/test_retina_dataset.py", 46, "SEEDS = [4, 3]"),
            s(MOD, 1068, "differed in their last digits in every one, and in one eye (seed 4 of a coarse plexus) the path"),
        ],
    ),
    e(
        "1 to 5; 11, 12; 101",
        1,
        101,
        "scan",
        "used as noise seeds of prototype renderers: seeds 1 to 5 on the network lobules 6001 (E15); seeds 11 "
        "and 12 for planted truths on the 21 fit layouts, seeds 1 to 4 for planted labels and seed 101 for a "
        "stand-in picture (E23 and its check)",
        "E15 and E23: noise seeds beyond 1 and 2",
        [
            s(S + "/octa/continuity/model/model_answer.md", 493, "Run: seeds 1 to 5 of A0, VLB and D20 under VLB, lobules 6001, both devices, exactly registered"),
            s(S + "/octa/forms/log.md", 366, "Truths on the 21 fit layouts, seeds 11 and 12: T1 = I2 0.60, D17, B 0.32; T2 = I2 0.60, I1, B 0.158."),
            s(S + "/octa/forms/verify/verify_answer.md", 138, "Planted (seed 4 of a label as the truth, seeds 1 to 3 of every label as candidates): a W-D17 truth returns"),
            s(S + "/octa/forms/verify/verify_answer.md", 255, "(seed 101) stands in for the real picture; the colleagues' tracer lays it out as it lays out a real region"),
        ],
        "Single seeds and a short run, not the range 1 to 101. E23 rendered real layouts (hand tracings), not eyes of the model.",
    ),
    e(
        "5, 50, 100000",
        5,
        100000,
        "eye",
        "used as eye numbers of stand-in networks in a test of the OCTA data set command (identifiers sort by eye)",
        "instrument tests: octa_dataset (T-DS2)",
        [s(INST, 4424, "max(1, n // 10) sorted identifiers), and identifiers sort by eye for the eyes 5, 50 and 100000.")],
        "Numbers of stand-in networks that a test builds: no eye of these seeds is grown by that test.",
    ),
]

if __name__ == "__main__":
    write("part_06", ENTRIES)
