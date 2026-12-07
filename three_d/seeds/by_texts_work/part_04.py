"""Part 4: the prototype rounds of the capillary beds and the 2D experiments around them: the
pilot, round 2, round 3 and its mends, thin twigs, the macula studies, the bounded stage, transfer by
trees, and what the capillary specification says of the eyes it rests on."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import S, e, s, write  # noqa: E402

O = S + "/octa"
CAP = O + "/design/v3/capillaries_spec_v3.md"
PILOT = O + "/pilot"
R2 = O + "/round2"
M = O + "/macula"
TT = M + "/transfer_by_trees"

ENTRIES = [
    e(
        "6001 to 6032",
        6001,
        6032,
        "eye",
        "grown (plexus.run and network.vessel_network of the package at commit c632059); capillary networks of "
        "the three first prototypes built on 3 mm at the fovea; rendered by two instrument prototypes into 18 "
        "training sets of 128 pictures; trained on (6001 to 6029) and used for the threshold (6030 to 6032); "
        "sheets of eye 6001 looked at",
        "pilot of the pre-training test (night of 3 December; E16)",
        [
            s(PILOT + "/sets.md", 63, "1. **Eyes.** Seeds 6001 to 6032 with `plexus.run` and `network.vessel_network` of the package at commit"),
            s(PILOT + "/sets.md", 38, "- Names: `e<seed>_a<acquisition>.png`, seeds 6001 to 6032, acquisitions 0 to 3. Sorted by name an eye"),
            s(PILOT + "/sets.md", 467, "3. Names `e<seed>_a<acquisition>`; the validation part is the eyes 6030 to 6032."),
        ],
        "The eye of a seed here is the fundus eye of the package's engine with the beds of a prototype; the "
        "prototypes of rounds 2 and 3 built other beds on the same eyes 6001 to 6008.",
    ),
    e(
        "10 x seed + a for seed in 6001..6032, a in 0..3 (60010 to 60323; 128 numbers)",
        60010,
        60323,
        "scan",
        "used as the acquisition seed of every picture of the pilot's sets (the same for every network and both "
        "instrument prototypes; the sampler of physics seeded [acquisition seed, 31])",
        "pilot of the pre-training test: acquisition seeds",
        [
            s(PILOT + "/sets.md", 464, "2. Acquisition seed 10 x seed + acquisition, the same for every network and both instruments, so that"),
            s(PILOT + "/sets.md", 466, "`[acquisition seed, 31]`; export's sampler with its defaults."),
        ],
        "Only 10 x seed + a with a from 0 to 3.",
    ),
    e(
        "0, 1 (2 for the null set and the earlier simulator)",
        0,
        2,
        "training",
        "trained: the harness's U-Net on the pilot's sets (seed 0 on all, seed 1 on two sets), on the null set "
        "and the earlier simulator's set (seeds 0, 1, 2), scored on development parts of real label sets",
        "pilot of the pre-training test: training seeds",
        [
            s(PILOT + "/runs_log.md", 23, "| i | seed 0 on octa500_3m and rose1_svc for units_export_svc, trees_export_svc, units_physics_svc, trees_physics_svc, mesh_physics_svc, meshnotwigs_physics_svc | 12 |"),
            s(PILOT + "/runs_log.md", 26, "| iv | seed 1 on octa500_3m and rose1_svc for units_export_svc, trees_export_svc | 4 |"),
            s(PILOT + "/runs_log.md", 478, "The null set, seed 2 minus seed 1 on OCTA-500"),
        ],
    ),
    e(
        "6001 to 6008",
        6001,
        6008,
        "eye",
        "grown; the beds of round 2 (lobules, sprouts, fitted) and of round 3 (the pattern 'combined') built on "
        "them at 3 mm at the fovea, 6001 also at 6 mm: the SHAPING eyes of the pattern (calibrated and set on "
        "them); measured by the judges; rendered and looked at in many pictures, several sent to the owner; "
        "development eyes of the bounded stage (E28) and of the engine study (E21); 6001 to 6003 are the port's "
        "reference networks in the package's tests",
        "rounds 2 and 3 of the capillary prototypes; E15, E17, E21, E23, E28, E36; the port's checkpoint",
        [
            s(R2 + "/judging/anatomy/report.md", 4, "eyes, all measured by one code that is none of the designers'. Networks: eight eyes (seeds 6001 to 6008) at"),
            s(CAP, 5786, "- **J**: set by the builders of the pattern on eyes 6001 to 6008 with the measurers' code"),
            s(CAP, 38, "account (`design.md`, `log.md`, `measured.json`) and its networks (`networks/`: eyes 6001 to"),
            s(M + "/bounded/build/bounded_answer.md", 8, "fixed by the task: 6001 to 6008 to shape the rule (development eyes), 2001 to 2012, 101 to 108, 0 and 7 to"),
            s(M + "/engine/engine_answer.md", 25, "(`ref40_f15_tm1_nt_hold`). On the eyes 6001 to 6008, unchanged -> with the stage: vessels of 20 um and more"),
            s("RUNS", 209, "{\"only_waves\": true, \"last_wave\": \"3\"}: it STOPS after wave 3, the checkpoint (reference test Q1 to Q6 on eyes"),
            s("RUNS", 1542, "- 14:37: label shares of EIGHT simulated eyes (6001-6008, angiovue_3mm, one scan each, start values;"),
        ],
        "The capillary specification says that seed 6001 of the package is another eye than seed 6001 of the "
        "prototype (line 981): the drawn vessels are the same, the beds and the traits are not.",
    ),
    e(
        "6101 to 6104",
        6101,
        6104,
        "eye",
        "grown; beds built and measured by the anatomy judge of round 2 ('eyes no designer built'), by the "
        "builders and the judge of the macula designs (E21: 6101 to 6104) and by the builders of the round 3 "
        "pattern; a fault seen in 6104 set one number of the pattern, and two rules were dropped after a look at "
        "6102 and 6104",
        "round 2 anatomy judge; E21 dissolve, branches and their judge; round 3 pattern",
        [
            s(R2 + "/judging/anatomy/report.md", 100, "eyes no designer built (6101 to 6104)"),
            s(M + "/judge/judge_answer.md", 17, "(6103, 6104), three networks each; they equal the delivered networks byte for byte. The harness in a copy; three"),
            s(CAP, 5800, "(6101 to 6104, 6201, 6202, 6301, 6302) were not tuned on, with two exceptions: `zone_keep_deep`"),
            s(CAP, 5801, "was set after a fault seen in eye 6104, and the decisions not to keep two rules that were"),
            s(S + "/octa/tools/wf/judge-round2-patterns.js", 231, "9. Unseen eyes: seeds 6101 to 6104 (take one with a small and one with a large avascular zone); cost and peak memory at 3 and 6 mm."),
            s(S + "/octa/tools/wf/round3-combined.js", 148, "on the eyes 6001 to 6008 and on 6101 and 6102"),
        ],
    ),
    e(
        "6201, 6202, 6301, 6302",
        6201,
        6302,
        "eye",
        "grown; beds of the round 3 pattern built and measured on them by its builders ('eight further eyes ... "
        "were not tuned on'). 6301 and 6302 are also eyes of the round 2 training sets and were grown again in E33",
        "round 3 pattern (E20): further eyes of its builders",
        [
            s(CAP, 5799, "**What was set on data, and on which.** Everything marked C8, J, G, P or X. Eight further eyes"),
            s(CAP, 5800, "(6101 to 6104, 6201, 6202, 6301, 6302) were not tuned on, with two exceptions: `zone_keep_deep`"),
            s(TT + "/build/log.md", 56, "code and file names: 6001 to 6032, 6101 to 6104, 6201, 6202, 6301 to 6324, 6401 to 6424, 6701, 6702,"),
            s(CAP, 116, "Measured: closed in sixteen of sixteen eyes by the vessels that touch the zone"),
        ],
        "Four single eyes, not the range 6201 to 6302. With 6001 to 6008 and 6101 to 6104 they are the "
        "'sixteen eyes' of the pattern's measurements. 6201 and 6202 lie inside the range 6201 to 6208 that a "
        "design for the second 3D experiment proposes as unseen test eyes.",
    ),
    e(
        "6301 to 6324",
        6301,
        6324,
        "eye",
        "grown; round 2's training sets built on them (the same eyes in every design: units, lobules, sprouts, "
        "fitted; 96 pictures a set); trained on (6301 to 6322) and used for the threshold (6323, 6324) in E19, "
        "E24 and the few-label experiments E27 to E35; the lumen cut and the width model of the large-vessel "
        "label were calibrated on their pictures",
        "round 2 training sets ('r2_*' and the grader's 'g1*' sets): E19, E24, E27, E27b, E27c, E27d, E35",
        [
            s(R2 + "/judging/sets/README.md", 101, "- Samples: `e<seed>_a<acquisition>.png`, seeds 6301 to 6324, the same eyes in every design. **Four acquisitions"),
            s(R2 + "/judging/sets/README.md", 105, "part is exactly the eyes 6323 and 6324 (9 pictures), the training part the eyes 6301 to 6322 (87 pictures),"),
            s(TT + "/build/addendum.md", 43, "not 6301 to 6324, on whose pictures the lumen cut and the width model of the large-vessel label were calibrated"),
            s(O + "/grader/runs/log.md", 39, "(b) the 9 validation pictures (eyes 6323, 6324), on which the harness sets a threshold,"),
            s(TT + "/build/addendum.md", 58, "| recipe | quantity | U | S | B\\* | the copied set (eyes 6301 to 6324, trees of the engine) |"),
            s("RUNS", 533, "(Giarratano g1_units_svc,"),
        ],
        "That the sets of E27 to E35 are these eyes is said by E33's addendum ('the copied sets ... eyes 6301 to "
        "6324'); the experiments' own folders (octa/eval) are closed to this reader.",
    ),
    e(
        "10 x seed + a for seed in 6301..6324, a in 0..4 (63010 to 63244)",
        63010,
        63244,
        "scan",
        "used as the noise seed of every acquisition of round 2's training sets (four acquisitions an eye, "
        "three of eye 6322 and five of eye 6324)",
        "round 2 training sets: noise seeds",
        [
            s(R2 + "/judging/sets/README.md", 107, "- Noise seed of an acquisition: 10 x seed + acquisition, the same in every design, form and slab, so two sets"),
            s(R2 + "/judging/sets/README.md", 102, "per eye, but three of eye 6322 (a0 to a2) and five of eye 6324 (a0 to a4).** The harness takes the last"),
        ],
        "Only 10 x seed + a: a from 0 to 3, to 2 for eye 6322, to 4 for eye 6324.",
    ),
    e(
        "9001 to 9004",
        9001,
        9004,
        "eye",
        "grown; networks of the round 1 design 'units' built on them and rendered (noise seeds 1 and 2) to "
        "calibrate and fit round 2's renderer (9001 to 9003 for the look and the overlap constant, 9001 to 9004 "
        "for the calibration); pictures of them were looked at",
        "round 2 renderer (E16): calibration eyes of the prototype renderer, 3 December",
        [
            s(R2 + "/judging/render/LOG.md", 146, "Networks: round 1 \"units\" for eyes 9001 to 9004, built from an unchanged copy of its files on the pinned engine"),
            s(R2 + "/judging/render/LOG.md", 321, "`calibrate.py` on the four eyes of round 1 \"units\" (9001 to 9004), noise seeds 1 and 2, 8 pictures per form"),
            s(R2 + "/judging/render/README.md", 140, "All fitted on round 1 \"units\" (eyes 9001 to 9003 for the look and the overlap constant, 9001 to 9004 for the"),
            s(R2 + "/judging/render/update.md", 301, "**Fitted where the task said**: round 1 \"units\", eyes 9001 to 9004, with `drawn_cut_um=15,"),
        ],
        "INSIDE THE RESERVED RANGE 9000 to 9023 (the fit and calibration eyes of the instrument, see that entry): "
        "these four seeds were grown, rendered and looked at on 3 December as the fit eyes of the PROTOTYPE "
        "renderer ('fitted where the task said'), with beds of another generator than the package's. The fit of "
        "the package's instrument has not been run on any eye.",
    ),
    e(
        "6401 to 6424",
        6401,
        6424,
        "eye",
        "grown; networks of round 2's lobules (odd seeds) and fitted (even seeds) built and rendered as the 24 "
        "simulated tiles of a blind panel (8 as specified: 6401 to 6408; rule A: 6409 to 6416; rule B: 6417 to "
        "6424); looked at by raters (AI vision models)",
        "E17, thin twigs in the picture: the panel",
        [
            s(O + "/twigs/log.md", 198, "seeds 6401 to 6424, odd lobules, even fitted)."),
            s(O + "/twigs/log.md", 632, "32 tiles: 8 real (OCTAGON, Triton 3 mm, superficial, the right eyes of 8 persons), 8 as specified (seeds 6401"),
            s(O + "/twigs/log.md", 633, "to 6408), 8 under rule A = T6 + T3 at 20 um (6409 to 6416), 8 under rule B = T1 + T6 + T3 at 20 um (6417 to"),
        ],
    ),
    e(
        "6401 to 6424",
        6401,
        6424,
        "scan",
        "used as noise seeds of the panel's tiles (noise seed = seed of the eye)",
        "E17, thin twigs in the picture: the panel",
        [s(O + "/twigs/log.md", 635, "3 mm, judging mode, the renderer's loss with its calibrated number (0.2859), no motion, noise seed = seed of")],
    ),
    e(
        "6501 to 6524",
        6501,
        6524,
        "eye",
        "grown (developed once, closed under three variants of the engine's closing stage U, S, B*); beds of the "
        "round 1 design 'units' built; twelve training sets of 96 pictures rendered; trained on (6501 to 6522) "
        "and used for the threshold (6523, 6524); four eyes rebuilt by the verifier",
        "E33, does the sunburst matter for pre-training (transfer by trees)",
        [
            s(TT + "/build/addendum.md", 43, "- **Eyes**: seeds 6501 to 6524, 24 eyes that no stage has used and no rule of a stage was shaped on (not 6001 to 6008"),
            s(TT + "/build/addendum.md", 72, "the first 87 pictures of a set (eyes 6501 to 6522) for training and the last 9 (eyes 6523 and 6524) for the threshold"),
            s(TT + "/build/log.md", 55, "- **03:58** THE EYES: seeds 6501 to 6524. Searched the scratchpad for every four-digit eye seed in logs,"),
            s("RUNS", 489, "Stages: trees:build (folder octa/macula/transfer_by_trees/build: addendum first, 24 eyes x U, S, B*, twelve sets,"),
            s(S + "/octa/tools/wf/few-labels-draws.js", 32, "named tbt_U_g1lumen_units_inner in its records: 24 eyes 6501 to 6524, 96 pictures, the engine as it is)"),
        ],
        "The set U of these eyes and its three saved networks were used again in E27d (the task text of "
        "few-labels-draws) and, by the run notes, in E35.",
    ),
    e(
        "10 x seed + a for seed in 6501..6524, a in 0..4 (65010 to 65244)",
        65010,
        65244,
        "scan",
        "used as noise seeds of E33's pictures (four acquisitions an eye, three of eye 6522 and five of eye "
        "6524; the same in the three roots)",
        "E33, transfer by trees: noise seeds",
        [s(TT + "/build/addendum.md", 44, "noise seed 10 x seed + acquisition, the same in the three roots; eyes with an even seed mirrored.")],
        "Only 10 x seed + a, as in round 2's rule.",
    ),
    e(
        "7501 to 7524",
        7501,
        7524,
        "eye",
        "used as the numbers under which the 24 eyes of E33 (trees of 6501 to 6524 under U) were laid into the "
        "bed generator's cache, so that it drew another bed and another noise on the same trees (the verifier's "
        "null set); trained on; threshold pictures e7523 and e7524",
        "E33, transfer by trees: the verifier's null set",
        [
            s(TT + "/verify/log.md", 267, "- NULL SET (the trees of U, another draw of bed and noise; numbers 7501 to 7524): built 10:12:00 to 10:42:32 (24 eyes"),
            s(TT + "/verify/report.md", 126, "laid into the bed generator's cache under the numbers 7501 to 7524"),
        ],
        "Not grown as the engine's seeds 7501 to 7524: bed and noise seeds on the trees of other eyes.",
    ),
    e(
        "8501 to 8524",
        8501,
        8524,
        "eye",
        "used as the numbers of a SECOND draw of the null set of E33's verifier (another bed and noise on the "
        "trees of 6501 to 6524): begun to be built, not trained",
        "E33, transfer by trees: the verifier's second null draw",
        [
            s(TT + "/verify/log.md", 277, "- The second draw (numbers 8501 to 8524) is being built (code/v_null3.sh)."),
            s(TT + "/verify/report.md", 236, "**A second draw of the null** was begun and not trained: the yardstick of section 6.6 is ONE draw."),
        ],
        "Bed and noise numbers on the trees of other eyes, like 7501 to 7524. They lie beside the ranges 8101 "
        "to 8452 that the designs for the second 3D experiment propose.",
    ),
    e(
        "0, 1, 2",
        0,
        2,
        "training",
        "trained: the harness's U-Net on each of E33's sets (seeds 0, 1, 2) and on round 2's and the grader's "
        "sets (seeds 0 and 1; E19, E24)",
        "E19, E24, E33: training seeds of the 2D harness",
        [
            s(TT + "/build/addendum.md", 112, "then seed 0 of every set (OCTA-500, Giarratano, ROSE-1 superficial, ROSE-1 deep; within a test U, S, B\\*), then seed 1, then seed 2"),
            s(O + "/grader/runs/log.md", 54, "under the tags g1old_<pattern>_dvc); B (8) seed 1 of A; C (12) the variants with seed 0."),
            s(R2 + "/judging/transfer/results.md", 101, "a set with two seeds: seed 0 / seed 1 (mean)."),
        ],
    ),
    e(
        "2001 to 2012, 101 to 108, 0, 7",
        0,
        2012,
        "eye",
        "grown once with each variant of the engine's closing stage and measured as the 22 JUDGING eyes of the "
        "bounded stage; drawn on sheets (a sheet of eye 2001 and one of eye 2004 were sent to the owner)",
        "E28, the bounded variant of the engine's closing stage: judging eyes",
        [
            s(M + "/bounded/build/bounded_answer.md", 8, "fixed by the task: 6001 to 6008 to shape the rule (development eyes), 2001 to 2012, 101 to 108, 0 and 7 to"),
            s("RUNS", 225, "shaped on eyes 6001 to 6008, judged once on 2001 to 2012, 101 to 108, 0 and 7), then two independent checkers"),
            s("RUNS", 459, "- Picture sent to the owner at 03:22: octa/macula/bounded/build/sheets/eye2004_within_3mm.png (five versions of the"),
        ],
        "Four groups: 2001 to 2012, 101 to 108, 0 and 7 (not the range 0 to 2012).",
    ),
    e(
        "3001 to 3006",
        3001,
        3006,
        "eye",
        "grown by both checkers of the bounded stage as 'fresh eyes' and measured; drawn on sheets and looked at; "
        "3001 to 3004 rendered as simulated OCTA (a picture of eye 3001 was sent to the owner)",
        "E28, the bounded variant: the two independent checkers",
        [
            s(M + "/bounded/verify_counts/verify_counts.md", 787, "Seeds 3001 to 3006, which the task gives as eyes that nobody has used (`grep` finds them in no code, parameter"),
            s(M + "/bounded/verify_look/verify_look.md", 21, "them never drawn by anybody, and the six fresh seeds 3001 to 3006) under U, S, B-, B0 and B\\* at three"),
            s(M + "/bounded/verify_look/log.md", 114, "- **03:13 to 03:29** OCTA step done: 2001, 3001, 3002, 3003, 3004 under U and B* (ten networks, one"),
            s("RUNS", 480, "- Picture sent to the owner at 03:47: octa/macula/bounded/verify_look/sheets/octa_3001.png (simulated OCTA of eye 3001"),
        ],
        "They were not fresh: the capillary specification 2 and its judges had grown 3001 to 3006 on 2 and 3 "
        "December (see the design-stage entry).",
    ),
    e(
        "101 to 108",
        101,
        108,
        "eye",
        "grown through the package's report (vnv.report --seeds 101,...,108) with the unchanged engine and with "
        "variants of the closing stage: scorecards and image statistics at the fundus scale; drawn as the "
        "labeller's masks and looked at by a checker",
        "E21 engine study and its check; E28 bounded stage and its checkers: the package's report",
        [
            s(M + "/engine/engine_answer.md", 44, "6. **The cost at fundus scale of the stage** (the package's report, seeds 101 to 108): the scorecards barely"),
            s(M + "/engine_verify/engine_verify.md", 263, "**The reports** (`python -m vivarium_eye_vessels.vnv.report specs/{base,best}.yaml --seeds 101,...,108`,"),
            s(M + "/bounded/build/bounded_answer.md", 66, "10. **At the fundus scale** (the package's report, seeds 101 to 108) the bounded forms move no quantity of"),
        ],
    ),
    e(
        "11, 103, 2001, 0, 7008, 7009, 204, 68 (with 6001 to 6008: eighteen eyes)",
        0,
        7009,
        "eye",
        "grown with the pinned engine and with the patched copy by the check of the engine study (seed 11 on the "
        "coarse plexus and with the defaults, and cut off by max_steps; 204 and 68 on the coarse plexus); eye "
        "2001 was looked at (wide vessels at the rim of the zone; a sheet sent to the owner)",
        "E21, the check of the engine study: eighteen eyes, pinned engine against the patched copy",
        [
            s(M + "/engine_verify/engine_verify.md", 142, "**Eighteen eyes, pinned engine against the patched copy at its defaults**: seed 11 on the coarse plexus and"),
            s(M + "/engine_verify/engine_verify.md", 145, "numbers), 103, 2001, 6001 to 6008, 0, seeds 7009 and 7008 (the smallest and the largest planned zone of the"),
            s(M + "/engine_verify/engine_verify.md", 146, "seeds 7001 to 7020: 0.330 and 0.534 mm), the two coarse eyes of the tests that keep a shared edge (204, 68),"),
            s("RUNS", 177, "- Picture sent 23:06: macula/engine_verify/sheets/wide_2001.png, with the correction of the 22:45 caption"),
        ],
        "Single eyes, not a range. 7008 and 7009 are eye seeds here; 7008 and 7009 are also stream numbers of the instrument.",
    ),
    e(
        "7001 to 7020",
        7001,
        7020,
        "eye",
        "planned avascular zone computed by plexus.anatomy; NOT grown (but 7008 and 7009 were then grown, see "
        "the entry of the eighteen eyes)",
        "E21, the check of the engine study: scan of the planned zone",
        [s(M + "/engine_verify/log.md", 35, "- `code/faz_scan.py`: planned avascular zone of the seeds 7001 to 7020 by `plexus.anatomy` (nothing grown):")],
        "The same numbers 7001 to 7006 are the tube fields of 3D-1 (another kind) and 7001 to 7009 are stream "
        "numbers of the instrument.",
    ),
    e(
        "6001 to 6004",
        6001,
        6004,
        "eye",
        "beds of the two macula designs (dissolve, branches) set and measured on them; rendered with two "
        "acquisitions (noise seeds 1 and 2) by the macula harness; finalists of eyes 6001 and 6002 drawn and "
        "sent to the owner",
        "E21, the trees near the macula: harness, two designs, their judge",
        [
            s(M + "/dissolve/design.md", 4, "`table.md`; how it was arrived at: `log.md`; networks of eyes 6001 to 6004: `networks/`; sheets: `sheets/`."),
            s(M + "/judge/judge_answer.md", 16, "- **What was measured** (section 1). My own builds of eyes 6001 to 6004 and of two eyes that no builder used"),
            s(M + "/harness/README.md", 48, "| `--final` | The same with two acquisitions (seeds 1 and 2); a cell is their mean, both are shown. | about 3.5 minutes |"),
            s("RUNS", 121, "- E21 engine: finalists (octa/macula/engine/sheets/eye600[12]_finalists.png); candidate ref40_f15_tm1_nt (closing stage)"),
        ],
    ),
    e(
        "6701, 6702",
        6701,
        6702,
        "eye",
        "grown; judging eyes of the round 3 pattern and of its mends (an island of the superficial bed found in "
        "the 6 mm field of 6701); among the 22 judging eyes of E36 and the twelve eyes of E37's judge",
        "round 3 (E20, E25, E32) judges; E36 and E37 judges; the count on 22 eyes",
        [
            s("RUNS", 744, "THE SUPERFICIAL BED in the 6 mm field of eye 6701 (15 vessels, 1.535 mm), there without the nerve-fibre bed"),
            s("RUNS", 1766, "- 22 judging eyes (6701, 6702, 6801-6804, 6921-6936), 177 builds of the frozen copy. BEFORE the mend 7 of 22 eyes"),
            s("RUNS", 2089, "eyes 6701 and 6702 are among them. Fix entry 11 (f) and the log's D23 row when the recount is in."),
        ],
        "The folders of these experiments (octa/round3) are closed to this reader: numbers from the run notes only.",
    ),
    e(
        "6801 to 6804",
        6801,
        6804,
        "eye",
        "grown; judging eyes of the mended nerve-fibre bed (E32: dead superficial bed found in 6801 and 6803) "
        "and of E36 and E37 (a drawing of the worst hole of eye 6803 was sent to the owner)",
        "E32, E36, E37 judges and checkers",
        [
            s("RUNS", 930, "- **THE MOST IMPORTANT FINDING IS THE PATTERN'S, NOT THIS BED'S:** in two judging eyes (6801, 6803) the pattern"),
            s("RUNS", 981, "6702, 6801 to 6804 and 6921 to 6936. Nothing of it goes into the package before the port's checkpoint."),
            s("RUNS", 1628, "- PICTURE SENT 15:08: updates/e37_worst_hole_eye6803_1508.png (the judging stage's drawing of the worst hole under"),
        ],
    ),
    e(
        "6901 to 6916",
        6901,
        6916,
        "eye",
        "grown; shaping eyes of E36's builder with 6001 to 6008 (census of dead branches on 24 eyes, fields of 3, "
        "4 and 6 mm); drawings of eyes 6908 and 6911 were sent to the owner",
        "E36, the pattern's dead patches: builder",
        [
            s("RUNS", 978, "how common and how wide the branches are that step 11 leaves standing on no way (shaping eyes 6001 to 6008 and"),
            s("RUNS", 979, "new ones 6901 to 6916; fields of 3, 4 and 6 mm), which step makes them, candidates measured, one rule built"),
            s("RUNS", 1283, "- Picture sent to the owner at 12:10: updates/e36_worst_gap_eye6908_1210.png (the builder's drawing of the worst"),
        ],
    ),
    e(
        "6921 to 6936",
        6921,
        6936,
        "eye",
        "grown; judging eyes of E36 (with 6701, 6702, 6801 to 6804: 22 judging eyes); 6928 to 6936 used again "
        "by the judge and the checkers of E37 and by the count on 22 eyes",
        "E36 judge; E37 judge and checkers; the count on 22 eyes",
        [
            s("RUNS", 980, "in a copy of the prototype, the amended text of step 11 from the code, then an independent judge on eyes 6701,"),
            s("RUNS", 981, "6702, 6801 to 6804 and 6921 to 6936. Nothing of it goes into the package before the port's checkpoint."),
            s("RUNS", 1618, "code of its own, on eyes the stage did not build (7119-7124 fresh; 6929-6936, 6802, 6804); about ninety"),
            s("RUNS", 2096, "octa/round3/both/count22/results_from_journal.json. RECOUNT: 'the count stands' (three eyes 6930, 6934, 6935 with"),
        ],
    ),
    e(
        "7101 to 7124",
        7101,
        7124,
        "eye",
        "7113 to 7118 grown and measured by the judge of E37 (taken as fresh eyes); 7119 to 7124 grown by the two "
        "checkers of E37's copy (fresh eyes); 7101 to 7112 were set aside by the coordinator for a second judge "
        "of E37 (a judge that was to work in octa/round3/both/judge2): whether that judge ran on them is not said",
        "E37, the two mends of the pattern together: judge, checkers",
        [
            s("RUNS", 1377, "orders on judging eyes (it took 7113 to 7124 as fresh eyes). I LET IT RUN: that measurement is what my decision"),
            s("RUNS", 1438, "mends (octa/round3/both/judge/proto) and measures both orders on twelve eyes (queue 1 since 13:15: 7113-7118,"),
            s("RUNS", 1386, "the journal and the judge runs; tell that judge to work in octa/round3/both/judge2/ and to use eyes 7101 to"),
            s("RUNS", 1618, "code of its own, on eyes the stage did not build (7119-7124 fresh; 6929-6936, 6802, 6804); about ninety"),
            s("RUNS", 1800, "7122 and others). NOTHING REFUSED OR STOPPED by the service; the hard limit on the three files was kept."),
            s(S + "/octa/tools/wf/launch-pattern-both-mends-check.js", 103, "fresh eyes 7119 to 7124 not grown (7101 to 7112 left for a later judge)."),
            s(S + "/octa/tools/wf/launch-pattern-both-mends-check.js", 21, "A2, the same bytes: eye 7114 at 3 mm with PYTHONHASHSEED 101, 202 and 0 under A, F and G"),
        ],
        "Reserved in writing: 7101 to 7112. Used: 7113 to 7124. The folder is closed to this reader.",
    ),
    e(
        "11 to 18",
        11,
        18,
        "eye",
        "grown on the coarse plexus by the coordinator to check three facts about the node table",
        "E29, the port: coordinator's check of work package D",
        [
            s("RUNS", 710, "octa/design/v3/NOTE_FROM_THE_COORDINATOR_0550.md. I CHECKED three of D's facts myself on coarse eyes 11 to 18"),
            s(CAP, 4200, "checked the first three on eight eyes of the coarse plexus (seeds 11 to 18). Where a sentence"),
        ],
    ),
    e(
        "0 to 99",
        0,
        99,
        "eye",
        "the rule of the avascular zone written out on the built layer model; eyes NOT grown",
        "capillary specification 3: statistics of the layer model",
        [s(CAP, 1026, "of eight (the rule written out on the built model for the seeds 0 to 99, eyes not grown:")],
    ),
    e(
        "0 to 299",
        0,
        299,
        "eye",
        "statistics of the zone and the layers as built; eyes NOT grown",
        "capillary specification 3: statistics of the layer model",
        [s(CAP, 1041, "7. Statistics, as built (seeds 0 to 299, not grown): area of R_w 0.270 +- 0.102 mm2 (0.278 +-")],
    ),
    e(
        "1, 2",
        1,
        2,
        "scan",
        "used as noise (acquisition) seeds of the prototype renderers in E15 (18 networks, two acquisitions "
        "each), E16 (round 2's renderer on eyes 9001 to 9004), E21's harness and E23 (rendered real layouts)",
        "E15, E16, E21, E23: noise seeds of the prototype renderers",
        [
            s(O + "/continuity/real/report.md", 86, "on lobules and sprouts 6001 to 6008 and units 2001 and 57 | 18 networks, two acquisitions each (seeds 1 and 2) | superficial, deep |"),
            s(R2 + "/judging/render/LOG.md", 147, "(`units_ref/make_units.py`; 164,000 to 185,000 pieces, 12 to 16 s each). Noise seeds 1 and 2."),
            s(O + "/forms/log.md", 53, "renderer reads it), on angiovue_3mm, triton_3mm, plex_3mm, seeds 1 and 2."),
        ],
        "E15 also used seeds 1 to 5 for one run (continuity/model/model_answer.md, line 493); E23 used seeds 11 "
        "and 12 for planted truths on the 21 fit layouts and seeds 1 to 4 and 101 in its verification "
        "(forms/log.md, line 366; forms/verify/verify_answer.md, lines 138 and 255).",
    ),
]

if __name__ == "__main__":
    write("part_04", ENTRIES)
