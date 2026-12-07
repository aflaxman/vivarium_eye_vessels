"""Part 2: the designs for a second 3D experiment (none of them run) and what their readers met."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import S, e, s, write  # noqa: E402

CONTACT = S + "/merge_port/contact.json"

ENTRIES = [
    e(
        "6201 to 6208",
        6201,
        6208,
        "eye",
        "proposed as test eyes (design 'the smallest change' for a second 3D experiment; not made, not run). "
        "NOT UNSEEN: 6201 and 6202 were built and measured by the builders of the round 3 pattern (see the entry "
        "'6101 to 6104, 6201, 6202, 6301, 6302')",
        "3D-2 options, design 'the smallest change': eight new prototype eyes as the test",
        [
            s("D_SMALL", 67, "| test | **6201 to 6208** | 48: six scans each, \"held\", scan seeds 100 e + q | **to be made** |"),
            s("D_SMALL", 79, "against the reference. (4) The generator is no part of the package. (5) I found 6201 to 6208 in no"),
            s("RUNS", 5200, "arms R and H, five NEW seeds (10 to 14) at 4,000 and 8,000 steps, EIGHT NEW PROTOTYPE EYES 6201 to 6208 as the"),
        ],
        "The design says it found 6201 to 6208 in no text; the capillary specification (v3, line 5800) and the "
        "log of experiment E33 (line 56) name 6201 and 6202 as eyes in use.",
    ),
    e(
        "100 e + q for e in 6201..6208, q in 0..5 (620100 to 620805; 48 numbers)",
        620100,
        620805,
        "scan",
        "proposed (scan seeds of the proposed test eyes of design 'the smallest change'; not run)",
        "3D-2 options, design 'the smallest change'",
        [s("D_SMALL", 67, "48: six scans each, \"held\", scan seeds 100 e + q")],
        "Only 100 e + q with q from 0 to 5.",
    ),
    e(
        "6007, 6008",
        6007,
        6008,
        "eye",
        "proposed as development eyes of a second experiment (design 'the smallest change'); the design 'question "
        "first' gives them no part",
        "3D-2 options: the spent test eyes of 3D-1",
        [
            s("D_SMALL", 66, "| development | 6007, 6008 | 12, family \"held\" | cache; **spent as a test**; for the guard and trials only |"),
            s("D_QUEST", 53, "*The spent eyes 6007 and 6008* take no part: they are prototype eyes."),
            s("RUNS", 5069, "see) and no difference between arms is told as a finding; eyes 6007 and 6008 never a test again; the test eyes'"),
        ],
    ),
    e(
        "10 to 14",
        10,
        14,
        "training",
        "proposed (design 'the smallest change': arms R and H at 4,000 and 8,000 steps; design 'question first': "
        "both arms at 8,000 steps with twins of 16,000 steps); not run",
        "3D-2 options: new training seeds, so that no run repeats one whose pilot scores are known",
        [
            s("D_SMALL", 91, "5 % warm-up and a cosine fall to 1 %, the last weights. **Seeds 10 to 14**: new first weights, so no"),
            s("D_QUEST", 59, "Seeds 10 to 14 of both arms have a twin of 16,000 steps."),
            s("RUNS", 5200, "five NEW seeds (10 to 14) at 4,000 and 8,000 steps"),
        ],
    ),
    e(
        "10 to 17",
        10,
        17,
        "training",
        "proposed (design 'question first': eight training seeds of arms R and H at 8,000 steps); not run",
        "3D-2 options, design 'question first'",
        [
            s("D_QUEST", 57, "Training seeds 10 to 17 give new first weights, shared by both arms of a seed, so differences are paired."),
            s("D_QUEST", 95, "| trainings of 8,000 steps: R, H, seeds 10 to 17 | 16 |"),
        ],
    ),
    e(
        "0 to 4",
        0,
        4,
        "training",
        "proposed (design 'on the package's own eyes': every arm has seeds 0 to 4 at 4,000 and 8,000 steps); not "
        "run. The judgement notes that these start from first weights that 3D-1 has seen",
        "3D-2 options, design 'on the package's own eyes'",
        [
            s("D_PACK", 54, "Every arm has 30 volumes and seeds 0 to 4."),
            s("JUDGE", 92, "- Seeds 0 to 4 start from first weights that 3D-1 has seen (V, P-6); four development eyes serve"),
        ],
    ),
    e(
        "8101 to 8130",
        8101,
        8130,
        "eye",
        "proposed as training eyes of package eyes (design 'on the package's own eyes': R and H all 30, R5 the "
        "first five, 8101 to 8105); not grown",
        "3D-2 options, design 'on the package's own eyes'",
        [
            s("D_PACK", 39, "| train | 8101 to 8130 | random: one scan each, six for 8101 to 8105 (55); held: one each (30) | R and H: all 30. R5: 8101 to 8105 |"),
            s("RUNS", 5206, "30 package eyes to train (8101 to 8130), 4 development eyes (8201 to 8204), 12 test"),
        ],
        "Overlaps the design 'question first' (8101 to 8108 train, 8111 and 8112 thresholds, 8121 to 8124 development).",
    ),
    e(
        "8201 to 8204",
        8201,
        8204,
        "eye",
        "proposed as development eyes (design 'on the package's own eyes'); not grown",
        "3D-2 options, design 'on the package's own eyes'",
        [s("D_PACK", 41, "| development | 8201 to 8204 | held 3, random 3 each (24) | thresholds, the rules' numbers, the check of section 4, every trial |")],
        "Overlaps the TEST eyes of the design 'question first' (8201 to 8224).",
    ),
    e(
        "8301 to 8312",
        8301,
        8312,
        "eye",
        "proposed as test eyes (design 'on the package's own eyes'); not grown",
        "3D-2 options, design 'on the package's own eyes'",
        [
            s("D_PACK", 42, "| test | 8301 to 8312 | held, 4 each (48) | scores, once |"),
            s("RUNS", 5207, "eyes (8301 to 8312), tube fields 8401 to 8430; truth by the package's rule; questions P1 (more than a rule), P2"),
        ],
    ),
    e(
        "8401 to 8430; 8451, 8452",
        8401,
        8452,
        "tube field",
        "proposed (design 'on the package's own eyes': 8401 to 8430 train arm N, 8451 and 8452 set its "
        "thresholds); not made",
        "3D-2 options, design 'on the package's own eyes'",
        [s("D_PACK", 40, "| tubes | 8401 to 8430; 8451, 8452 | random: 30; 6 | N; its thresholds |")],
        "The numbers 8431 to 8450 are not named by the design.",
    ),
    e(
        "8101 to 8108",
        8101,
        8108,
        "eye",
        "proposed as training eyes (design 'question first'); not grown",
        "3D-2 options, design 'question first'",
        [
            s("D_QUEST", 44, "| train | 8: 8101 to 8108 | 6; random for R, held for H | 96 | training |"),
            s("RUNS", 5282, "the package design waits for two merges. The seeds of two designs overlap (8101 to 8108 and others): A REGISTER."),
        ],
    ),
    e(
        "8111, 8112",
        8111,
        8112,
        "eye",
        "proposed as threshold eyes (design 'question first'); not grown",
        "3D-2 options, design 'question first'",
        [s("D_QUEST", 45, "| threshold | 2: 8111, 8112 | 6; random and held | 24 |")],
    ),
    e(
        "8121 to 8124",
        8121,
        8124,
        "eye",
        "proposed as development eyes (design 'question first'); not grown",
        "3D-2 options, design 'question first'",
        [s("D_QUEST", 46, "| development | 4: 8121 to 8124 | 4; held | 16 | the length stage; never a threshold |")],
    ),
    e(
        "8201 to 8224",
        8201,
        8224,
        "eye",
        "proposed as test eyes (design 'question first': 24 eyes that are not grown until the rule is fixed); not grown",
        "3D-2 options, design 'question first'",
        [
            s("D_QUEST", 47, "| test | 24: 8201 to 8224 | 3; held | 72 | scores, once |"),
            s("D_QUEST", 51, "*Why unseen.* The seeds are named in part 1 and were never grown."),
        ],
        "The memo's judgement names no test seeds: 'The test seeds are worked out from the digest of the fixed "
        "protocol' (memo/judgement.md, line 187).",
    ),
    e(
        "2001",
        2001,
        2001,
        "eye",
        "grown and looked at by the reader of the package for the 3D-2 options (five small runs, 6 December: a "
        "3 mm field at the fovea with the capillary worktree and with the merge commit, volumes by the maker of "
        "3D-1, truth by the package's rule)",
        "3D-2 options: what the package can supply (runs A to E)",
        [
            s("PKG", 45, "on **eye 2001**: a development eye, which the capillary documents and the scouts had already"),
            s("D_PACK", 103, "which grows the bytes of the capillary worktree for eye 2001 (PKG, run D)"),
        ],
    ),
    e(
        "2001, 57",
        57,
        2001,
        "eye",
        "grown as package eyes with capillary beds and scanned by the instrument (the scouts of the port's merge, "
        "5 and 6 December: seventeen scenes, fovea, disc, temporal and a centre at 3 mm, fovea and disc at 6 mm, "
        "with and without flow); pictures of eye 2001 sent to the owner",
        "port merge, first contact of the instrument with eyes of the model",
        [
            s(CONTACT, 414, "the contacts used the eyes 2001 and 57, the small runs eye 5, the question of the named fields the anatomy of the eyes 0 to 1999 without growing one"),
            s("RUNS", 4886, "of the eyes 2001 and 57 (fovea, disc, temporal, a centre at 3 mm; fovea and disc at 6 mm; with and without flow):"),
            s("RUNS", 4765, "in its scratch tree: merge_port/contact/pictures/eye2001_{fovea,disc}_plex_3mm_{superficial,deep,all,retina,sheet}.png."),
        ],
        "Two single eyes, 57 and 2001 (not a range).",
    ),
    e(
        "5",
        5,
        5,
        "eye",
        "grown on the coarse plexus with capillary beds in the small runs of the port merge's scouts (candidates "
        "for the smallest real run of octa_dataset); the eye that the instrument's tests beside it use",
        "port merge: smallest real run of the data set command",
        [
            s(CONTACT, 298, "4: candidates for the smallest real run, write_dataset of eye 5 with plex_3mm on 100 A-scans over 1 mm, each in a process of its own"),
            s(CONTACT, 414, "the small runs eye 5"),
        ],
    ),
    e(
        "0",
        0,
        0,
        "eye",
        "grown with capillary beds and rendered with angiovue_3mm by the instrument's refusal test on the merged "
        "tree (it did not refuse; nothing kept)",
        "port merge: the test of the refusal on the merged tree",
        [
            s(CONTACT, 23, "write_dataset(out, [0], ['angiovue_3mm'], ['fovea']) grew eye 0, made its network and wrote its data set into the temporary folder of pytest (71 s)"),
        ],
    ),
    e(
        "0 to 1999",
        0,
        1999,
        "eye",
        "anatomy drawn (capillaries.check_field for the named fields with the worst fixation offset); NOT grown",
        "port merge, scouts: which named fields can be built",
        [
            s(CONTACT, 284, "3c: capillaries.check_field for the named fields over the eyes 0 to 1999, with the fixation offset that lies worst (0.3 mm along each axis); anatomy alone, no eye grown"),
            s("PKG", 596, "seeds of the command that writes vessel data sets. The anatomy of the eyes 0 to 1999 was read"),
        ],
        "The same numbers 0 to 1,999 are scan seeds in a test of the instrument's randomiser (another entry).",
    ),
    e(
        "7",
        7,
        7,
        "eye",
        "grown with capillary beds in the trial mend of the port's merge (the refusal test replaced by a real small run of eye 7, 46 s)",
        "port merge: map of the merge",
        [s("RUNS", 4776, "replaced (the refusal -> a real small run of eye 7, 46 s; the columns of eyes.parquet; the notes of a phantom's")],
    ),
    e(
        "1",
        1,
        1,
        "scan",
        "used: nominal scan, seed 1, of the first OCTA pictures of an eye of the model (eye 2001, plex_3mm) that "
        "were sent to the owner",
        "port merge, first pictures of a package eye by the instrument",
        [s("RUNS", 4767, "without flow, nominal scan, seed 1; each sheet says that no preset is fitted and nothing about realism follows.")],
    ),
]

if __name__ == "__main__":
    write("part_02", ENTRIES)
