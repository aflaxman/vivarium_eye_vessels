"""Part 1: the first 3D experiment (3D-1), from its fixed texts, its report and the run notes."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import e, s, write  # noqa: E402

ENTRIES = [
    e(
        "6001 to 6008",
        6001,
        6008,
        "eye",
        "grown (prototype networks of round 3, 3 mm at the fovea; 6001 also at 6 mm); used as the eight eyes "
        "of 3D-1; truth counted on all eight before any training",
        "3D-1, stage S: the eight prototype eyes (not the package's eyes)",
        [
            s("PROT", 37, "networks 6001 to 6008, read through `scene.legacy_network`. They are not the package's networks."),
            s("COORD", 16, "A2. THE EYES. Stage S uses the eight prototype eyes 6001 to 6008 (3 mm at the fovea; files"),
            s("TRUTH1", 19, "`octa/round3/combined/networks/eye600N_3mm_fovea` (seeds 6001 to 6008) and"),
            s("PROT", 366, "Made by `protocol/probes/count_positive_class.py` on each of the eyes 6001 to 6008 (no random"),
            s("RUNS", 2667, "simulated now (eyes 6001-6005 train, 6006 thresholds, 6007-6008 test; four families; five arms R, N, X, Z, H; three"),
        ],
        "The networks lie in octa/round3 (closed to this reader); the numbers are from the texts. The same eight "
        "numbers were the shaping eyes of earlier experiments (other entries).",
    ),
    e(
        "6001 to 6005",
        6001,
        6005,
        "eye",
        "trained on (3D-1: arms R, X, Z, H, R0 and the 2D references 2D-V, 2D-P); looked at in checks and pictures",
        "3D-1: training eyes",
        [
            s("PROT", 75, "| train | 6001, 6002, 6003, 6004, 6005 | trainings of the arms R, X, Z, H and of the 2D references |"),
            s("PLACES", 56, "EYES_TRAIN = (6001, 6002, 6003, 6004, 6005)"),
            s("PROT", 1231, "R: `random`, eyes 6001 to 6005. N: `random`, tube fields 7001 to 7005."),
        ],
    ),
    e(
        "6006",
        6006,
        6006,
        "eye",
        "used for development and validation (3D-1: every threshold of a network and every number of a rule; "
        "the gate's eye; many trials and probes)",
        "3D-1: threshold eye",
        [
            s("PROT", 76, "| threshold | 6006 | every threshold of a network and every number of a rule |"),
            s("PLACES", 57, "EYE_THRESHOLD = 6006"),
            s("TXT", 534, "The two test eyes were read. Eye 6006 was read many times, by design: every threshold,"),
        ],
    ),
    e(
        "6007, 6008",
        6007,
        6008,
        "eye",
        "scored as test eyes (3D-1, once, by the queue, from 02:09:14 UTC on 6 December; scores printed): SPENT. "
        "Also read before the trainings: their truth was counted when the class was chosen; the stack as built of "
        "scan 0 of both was made and checked at 03:19 UTC; truth, held scan 0 and picture of 6007 were made at "
        "03:46 UTC and a 20-step network and the rules were scored on scan 0 of 6007 at 03:58 UTC on 5 December",
        "3D-1: test eyes",
        [
            s("PROT", 77, "| test | 6007, 6008 | scores; read once, after all trainings are done |"),
            s("PLACES", 58, "EYES_TEST = (6007, 6008)"),
            s("RUNS", 5022, "- THE TEST EYES 6007 AND 6008 ARE SPENT: read once by the queue, their scores printed. For whatever follows they"),
            s("COORD", 949, "(4) WHAT IS CLOSED FROM NOW ON. The test eyes 6007 and 6008 were read once, by the queue's step, from"),
            s("ADD1", 377, "The truth of the test eyes 6007 and 6008 was read before any training: when"),
            s("DISC", 7, "builder of the harness tried its code on scan 0 of test eye 6007: a network of 20 steps (03:58:07 UTC) and the"),
            s("DISC", 55, "the stack as built of scan 0 of eyes 6007 and 6008 and read the checks C1 to C3 on them; those numbers stand in"),
            s("DISC", 57, "6007). (b) At 03:46 UTC the builder of the harness made the truth, the held scan 0 and the picture of eye 6007,"),
        ],
        "A design for the second experiment proposes them as development eyes (see the entry of design 'the smallest change').",
    ),
    e(
        "7001 to 7005",
        7001,
        7005,
        "tube field",
        "made (field n from numpy.random.default_rng([n, 0])); trained on (3D-1, arm N); 7001 looked at in probes "
        "before the cache (10.6 % more class voxels than the eyes' mean)",
        "3D-1: tube fields that train arm N",
        [
            s("PROT", 80, "Tube fields 7001 to 7005 train arm N, tube field 7006 sets its thresholds (section 2.8)."),
            s("PROT", 312, "the same class, the same grid. Field n has the seed n: `numpy.random.default_rng([n, 0])`."),
            s("PLACES", 59, "TUBES_TRAIN = (7001, 7002, 7003, 7004, 7005)"),
            s("ADD2", 604, "inner zone reads 0.970 to 0.998. Tube fields 7002 to 7005 are not made."),
            s("RUNS", 3802, "- GATE'S WORD ON 'ANATOMY' (gate.json, step 7, whole cache): the tube fields are 'not matched': 10.8 % (7001 to 7006)"),
        ],
        "When addendum 2 was written only 7001 and 7006 existed; the whole cache (all six) was made on 5 December "
        "(run notes, line 3732). The same numbers 7001 to 7009 are stream numbers of the instrument (see "
        "not_seeds_but_look_like_them).",
    ),
    e(
        "7006",
        7006,
        7006,
        "tube field",
        "made; used for validation (3D-1: thresholds of arm N); looked at in probes (11.4 % above the eyes' mean)",
        "3D-1: threshold tube field of arm N",
        [
            s("PROT", 112, "| threshold of N | 7006 | random | 6 | 6 |"),
            s("PLACES", 60, "TUBE_THRESHOLD = 7006"),
            s("RUNS", 3732, "- THE CACHE (background bu8mcjxne): at 12:22:43 at tube field 7006, random q4 (770 s; the last fields); harness/cache"),
        ],
    ),
    e(
        "100 e + q for e in 6001..6008, q in 0..5 (600100 to 600805; 48 numbers)",
        600100,
        600805,
        "scan",
        "used as the instrument's seed of scan q of eye e in every family of 3D-1 (training eyes and 6006: six "
        "scans in four or five families; test eyes 6007, 6008: six scans in the held family, q = 0, 1 in the others)",
        "3D-1: scan seeds of the eyes",
        [
            s("PROT", 97, "Six scans an eye, q = 0 to 5. The instrument's seed of scan q of eye e is 100 e + q (600100 to"),
            s("PROT", 113, "| test, main | 6007, 6008 | held | 6 | 12 |"),
            s("ADD2", 490, "to 6006 (seeds 600100 to 600600): outer zone"),
            s("ADD2", 572, "the mend (08:06 to 08:09 UTC, seeds 600600 to 600605; `followup/mend/checks_eye_6006.py`)."),
            s("ADD2", 386, "6005 and 6006, the largest on eye 6005, scan 5 (seed 600505, generator [6005, 5, 2, stream];"),
            s("VOL1", 85, "Scan q of field e has the instrument's seed 100 e + q, and every other random field comes from"),
        ],
        "Not every number between 600100 and 600805 is a seed: only 100 e + q with q from 0 to 5. Every other "
        "random field of a volume comes from numpy.random.default_rng([e, q, family, stream]), a key and no seed number.",
    ),
    e(
        "100 e + q for e in 7001..7006, q in 0..5 (700100 to 700605; 36 numbers)",
        700100,
        700605,
        "scan",
        "used as the instrument's seed of scan q of tube field e (3D-1, random family; training scans of arm N "
        "and the threshold field)",
        "3D-1: scan seeds of the tube fields",
        [
            s("REP", 2295, "| 7001 | 0 | 700100 |"),
            s("REP", 2330, "| 7006 | 5 | 700605 |"),
            s("ADD2", 595, "What was read. Tube field 7001, scan 1, random family (seed 700101, generator [7001, 1, 2,"),
            s("ADD2", 598, "where 0.90 is asked. It is a training scan of arm N. Tube field 7006, scan 2 (seed 700602,"),
            s("PROT", 110, "| training of N | 7001 to 7005 | random | 6 | 30 |"),
        ],
        "Only 100 e + q with q from 0 to 5.",
    ),
    e(
        "0, 1, 2",
        0,
        2,
        "training",
        "trained (3D-1: eight arms R, H, N, Z, X, R0, 2D-V, 2D-P at 2,000 steps; seeds 1 and 2 of six arms again "
        "at 4,000 steps; seed 0 as twins of 4,000 and of 8,000 steps); all scored on the test eyes",
        "3D-1: training seeds (they set Python, NumPy and PyTorch; windows from default_rng([arm, seed]), "
        "[arm, seed, 4000], [arm, seed, 8000])",
        [
            s("PROT", 631, "stopping, no choice among weights. Seeds 0, 1, 2 set Python, NumPy and PyTorch; windows and changes"),
            s("QUEUE", 82, "SEEDS = (0, 1, 2)"),
            s("REP", 233, "24 runs of 2,000 steps (eight arms, three seeds), 8 twins of 4,000 steps, 12 more runs of 4,000 steps (seeds 1 and 2 of the six arms that were trained again) and 6 twins of 8,000 steps"),
            s("ADD2", 182, "training computes it. A run of 8,000 steps has the generator [arm, seed, 8000]. Gamma is applied"),
        ],
        "Training seeds are small numbers that are also eye seeds elsewhere (0, 1, 2 are eyes in other entries): "
        "another kind of seed.",
    ),
    e(
        "3, 4",
        3,
        4,
        "training",
        "reserved by the protocol of 3D-1 for a second try (step 11); never trained: no row called them",
        "3D-1: training seeds 3 and 4 of the second try",
        [
            s("PROT", 1228, "| seeds | 0, 1, 2 (3 and 4 where section 5 asks); they set Python, NumPy and PyTorch |"),
            s("COORD", 946, "(3) STEP 11 WAS NOT STARTED AND WILL NOT BE. No row calls seeds 3 and 4 (seeds_3_and_4.called is false in"),
            s("REP", 958, "**No row called the second try.**"),
        ],
    ),
    e(
        "99",
        99,
        99,
        "draw",
        "used: the fixed set of 64 windows of an arm's training volumes for the word 'trained out', "
        "drawn with default_rng([arm, 99])",
        "3D-1: draw of the fixed windows of the guard",
        [
            s("PROT", 652, "training volumes (drawn once with the generator seeded [arm, 99]; no changes of the values). An"),
            s("TRAIN", 49, "FIXED_WINDOWS, FIXED_SEED = 64, 99"),
        ],
    ),
    e(
        "20261205",
        20261205,
        20261205,
        "draw",
        "used as the first word of the generators of probes and checks of 3D-1: [20261205, n] (power of the rule), "
        "[20261205, 41], [20261205, 1], [20261205, 7], [20261205, 31], [20261205, 9], [20261205, 3] (probes of "
        "addendum 1), [20261205, 78, rule] and [20261205, 78, rule, scan] (the rules held against the scorers on eye 6006)",
        "3D-1: draws of probes, simulations and checks (the date of the day as a number)",
        [
            s("PROT", 732, "n normal draws about a true difference, generator seeded [20261205, n], steps of 0.001 (the normal"),
            s("ADD1", 463, "2,000,000 draws, generator seeded [20261205, 41], `probes3/shares_of_the_fixed_ranges.py`; the"),
            s("ADD1", 599, "numbers (`probes/noise_along_depth.py`, generator seeded [20261205, 1]; `probes2/noise_rule_again.py`,"),
            s("ADD1", 600, "seeded [20261205, 7]; the second reader's `attack/noise_rule_attack.py`, seeded [20261205, 31];"),
            s("ADD1", 645, "filters them; generator seeded [20261205, 9]; r, p = 0, 1 / 0.6, 1.25 / 0.9, 1 / 0.9, 1.75; the"),
            s("ADD1", 681, "generator seeded [20261205, 3]): the zone's level is not a field of its own but the rank, over"),
            s("RUNS", 3606, "DRAWN = 6, rng([20261205, 78, rule]); write the variant to gate/before_start/ with the cache path harness/cache,"),
        ],
        "No eye and no scan has this number.",
    ),
    e(
        "31 (second word of the key [eye, 31])",
        31,
        31,
        "draw",
        "used by the first reader of the protocol for a crude speckle and noise on the truth of eyes 6006, 6007 and 6008",
        "3D-1: the reader's attack on the truth (before any training)",
        [
            s("PROT", 1318, "with a crude speckle and noise (seed [eye, 31]; `attack/attack_truth.json`, part 5)."),
            s("PROT", 1295, "Shown by the reader (`attack/attack_truth.py`, eyes 6006 / 6007 / 6008, no seed)"),
        ],
    ),
    e(
        "1, 2",
        1,
        2,
        "scan",
        "used as the instrument's seed of single scans of eyes 6001 and 6005 in the scratch truth of 3D-1 and in "
        "the plan's check of the stack (seed 1: a still scan, motion 0; seed 2: a moving scan, motion 3.0)",
        "3D-1: checks of the truth against the 2D labels, and three_d/judge/check_stack.py",
        [
            s("TRUTH1", 211, "and all of `angiovue_3mm`). Still scan (seed 1, motion 0): `slab_label([slab_cover(...)])`"),
            s("TRUTH1", 214, "byte for byte. Moving scan (seed 2, motion 3.0; 5,096 and 8,208 displaced A-scans in the two"),
            s("PROT", 239, "6001, seed 1, `three_d/judge/check_stack.py`)."),
        ],
    ),
    e(
        "5",
        5,
        5,
        "draw",
        "used: 200 random places of a single thin tube in the test of the truth raster",
        "3D-1: scratch truth, test of a thin tube",
        [s("TRUTH1", 107, "(seed 5): an upright tube of 6 um")],
    ),
]

if __name__ == "__main__":
    write("part_01", ENTRIES)
