"""Part 5: the instrument (reserved and held seeds), the capillary model of the package (the
port), the repository's documents on the fundus eyes, the four blind panels, the deck and the
truth-volume specification."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import REPO, S, e, s, write  # noqa: E402

INST = S + "/octa/design/instrument_v3/instrument_spec_v3.md"
CAP = S + "/octa/design/v3/capillaries_spec_v3.md"
VAL = REPO + "/docs/validation.md"
MOD = REPO + "/docs/model.md"
CHL = REPO + "/CHANGELOG.rst"
T = REPO + "/tests"
MP = S + "/wt/merge_port"
KEYS = S + "/judging_keys"
DECK = S + "/deck_brief"
ST = S + "/three_d/spec_truth"

ENTRIES = [
    e(
        "9000 to 9023",
        9000,
        9023,
        "eye",
        "reserved in writing: seeds of the capillary model kept for the fit (9000 to 9007) and the calibration "
        "(9000 to 9023) of the instrument, which no report, panel or check of the capillary model is to use. "
        "The fit and the calibration have not been run. 9001 to 9004 WERE grown and rendered on 3 December for "
        "the renderer of round 2, with beds of the round 1 design 'units' (see the entry '9001 to 9004')",
        "instrument: fit eyes and calibration eyes (packages 9 and 8c; not built)",
        [
            s(INST, 2384, "- **Fit eyes**: seeds 9000 to 9007 of the capillary model (which no panel and no report of section 8"),
            s(INST, 3227, "*Calibration eyes*: seeds 9000 to 9023 of the capillary model, which no panel and no report uses (the"),
            s(MP + "/docs/validation.md", 1622, "6001. The seeds 9000 to 9023 are kept for the fit and the calibration of the OCTA"),
            s("RUNS", 4793, "D13 one sentence in the documents that the seeds 9000 to 9023 are kept for the fit and the calibration of the"),
            s("RUNS", 4630, "calibrated or compared, and the documents stay as strict about realism; seeds 9000-9023 and 6001-6008 are not used;"),
        ],
        "The sentence of the merged tree's documents ('no report, panel or check of the capillary model uses "
        "them') is true of the capillary model of the package; the eyes 9001 to 9004 of the prototype renderer "
        "are the same seeds of the growth engine.",
    ),
    e(
        "779",
        779,
        779,
        "scan",
        "held in a test of the package as a fixed example (THE_SCAN_OF_THE_SEED: the settings that randomise.draw "
        "gives seed 779 with angiovue_6mm_hd at the rates of the clinic)",
        "instrument tests: the scan of a seed",
        [
            s(INST, 2780, "One scan is held as it is (`THE_SCAN_OF_THE_SEED` in the tests: seed 779 with `angiovue_6mm_hd` at the"),
            s(T + "/test_octa_randomise.py", 644, "assert_same_scan(draw(A6, 779, 1.0, \"clinic\"), THE_SCAN_OF_THE_SEED)"),
        ],
        "The same test file holds the defocus and floaters of scan seed 319 (line 185). Tests and documents also "
        "hold that the scan seed 2^64 + 5 is a seed of its own and not the seed 5 (docs/model.md, line 2887).",
    ),
    e(
        "70, 238, 7",
        7,
        238,
        "scan",
        "held in a test of the package as fixed examples (THE_PLAN_OF_THE_SEED: the plan of the motion of seed "
        "70 with triton_6mm; the strips of seed 238 with angiovue_3mm; the texture of seed 7)",
        "instrument tests: the plan of the motion of a seed",
        [
            s(T + "/test_octa_motion.py", 121, "# The plan of volume 0 of the seed 70 with triton_6mm at the nominal motion and with two"),
            s(T + "/test_octa_motion.py", 122, "# blinks, the strips of the seed 238 with angiovue_3mm, and the texture of six A-scans"),
        ],
        "Three single scan seeds.",
    ),
    e(
        "0 to 1999",
        0,
        1999,
        "scan",
        "used in a test of the package: the settings of the scans of the seeds 0 to 1,999 are drawn and their "
        "rates held against the randomiser's table (no picture is made)",
        "instrument tests: rates of the randomiser (T-D4)",
        [
            s(INST, 4380, "- T-D4 Over the seeds 0 to 1,999 the rates of defocus, tilt, floaters, blinks and vignette are those of"),
            s(T + "/test_octa_randomise.py", 158, "SEEDS = 2000"),
        ],
        "The eye seeds 0 to 1999 had their anatomy read by the port merge's scouts (another kind, another entry).",
    ),
    e(
        "1 to 200",
        1,
        200,
        "scan",
        "used: the settings of 200 scans drawn for healthy eyes (counts published in the model document); the "
        "nominal scans of the seeds 1 to 12 of a phantom were acquired; seeds 1 to 8 and 1 to 4 are the scans of "
        "the bench and of the first check of the core in the tests",
        "instrument: documented counts and tests on stand-in networks",
        [
            s(MOD, 3414, "event. Of the 200 scans that the randomiser draws for healthy eyes under the seeds 1 to 200, 4"),
            s(MOD, 2461, "did read. In the nominal scans of the seeds 1 to 12 of a phantom no shift was cut on"),
            s(MOD, 3394, "| the same over the seeds 1 to 8 |"),
            s(VAL, 2517, "of each of the seeds 1 to 4 is measured with the measures of 7.1, and the mean of the four has"),
        ],
        "Scans of phantoms and of a synthetic network that a test builds: no eye of the model.",
    ),
    e(
        "5000 to 5399",
        5000,
        5399,
        "scan",
        "used: the settings of 400 scans drawn at amount 1 (three presets without a notice, healthy and clinic) "
        "and their reflectance on 100 x 100 A-scans, for the truth-volume specification",
        "truth-volume specification: where the flow factor is 0 in drawn scans",
        [
            s(ST + "/truth_volume_spec.md", 509, "*Measured for the scans of the randomiser:* of 2,400 scans drawn at amount 1 (400 seeds; three presets without a"),
            s(ST + "/fix/flow_factor_of_drawn_scans.py", 24, "for seed in range(5000, 5400):"),
        ],
        "The text gives the count; the range is from the script that it names. The eye seeds 5001 to 5040 are "
        "another kind (another entry).",
    ),
    e(
        "2026 to 2031; 3001 to 3004",
        2026,
        3004,
        "scan",
        "used: scans with a blink on a small stand-in network (100 A-scans), by the first reader of the "
        "truth-volume specification (2026 to 2031) and in its fix (3001 to 3004)",
        "truth-volume specification: the blink and the label 'shown'",
        [
            s(ST + "/attack_build/blink.py", 46, "for seed in range(2026, 2032):"),
            s(ST + "/fix/blink_again.py", 57, "for seed in range(3001, 3005):"),
            s(ST + "/truth_volume_spec.md", 1270, "- **B1. `shown` is 1 where a blink took the B-scan.** Real. Made again with other seeds: 997 to 2,890 voxels in a"),
        ],
        "Two groups of scan seeds (not the range 2026 to 3004); the eye seeds 3001 to 3006 are another kind.",
    ),
    e(
        "20261205, 20261206",
        20261205,
        20261206,
        "draw",
        "used: random places of planted tubes in the probes of the design of the truth volume's rule",
        "truth-volume specification: probes of the rule",
        [
            s(ST + "/design_rule.md", 14, "**[P1]** `planted.json` (`probe_rule.py planted`, seed 20261205): single tubes at random places, 24 places a case (4"),
            s(ST + "/design_rule.md", 15, "for 40 and 100 um). **[P2]** `pattern.json` (`probe_more.py pattern`, seed 20261206, 24 places a case). **[TI]**"),
        ],
    ),
    e(
        "2001 to 2008",
        2001,
        2008,
        "eye",
        "grown with the capillary beds of the package (the port): 3 mm at the fovea and 4 mm at (0.5, 0), the far "
        "fields of 2001 and 2002, measured row by row by the capillary report (75 minutes, 5 December); "
        "published in the merged tree's documents; default seeds of the command vnv_capillary_report; a drawing "
        "of the superficial bed of eye 2001 and a picture of its truth in depth were sent to the owner",
        "the port (E29): the report of the capillary model of the package",
        [
            s(MP + "/docs/validation.md", 1618, "**The run of this section.** Eight eyes, the seeds 2001 to 2008, with the defaults of the"),
            s(CAP, 5427, "read; (2) eight eyes of the package, the seeds 2001 to 2008, each as 3 mm at the fovea and"),
            s(MP + "/CLAUDE.md", 61, "`vnv_capillary_report` takes `--seeds` (2001-2008),"),
            s("RUNS", 2787, "bed of eye 2001 under both rules, side by side) and the bundle backup/private/bundles/side_branches_20261205_0127.bundle"),
            s("RUNS", 2571, "away from the fovea, bare terminals on the nerve head, the island of seed 2005; faults of depth named for the 3D work"),
        ],
    ),
    e(
        "12",
        12,
        12,
        "eye",
        "held in the tests of the capillary model of the package as the fixture eye (four fields built once for "
        "the session; THE_SMALL_FIELD: 1.5 mm at (0.6137, -0.4051)); a picture of its 3 mm field was sent to "
        "the owner; its 6 mm field was solved for flow in a scratch run",
        "the port (E29): tests of the capillary model; first picture of a package field",
        [
            s(MP + "/docs/model.md", 2738, "`_flow.py`, 46) build four fields of one eye once for the session, seed 12: 3 mm at the"),
            s(CAP, 4503, "12, 1.5 mm at (0.6137, -0.4051)); the fixture eye is seed 12; the three refusals beyond the entry (a"),
            s("RUNS", 2014, "- Picture sent 17:44: updates/package_field_seed12_1743.png (script updates/draw_package_field.py SEED SIDE OUT with"),
            s("RUNS", 2177, "- Seed 12, 6 mm field (K's scratch run, one eye): the solve needs 77.8 mmHg at the arterial roots (weighted by"),
        ],
        "The merged tree's documents also name the 3 mm fields of the eyes 11 and 12 (docs/model.md, line 2486) "
        "and the example 'vnv_capillary_report --seeds 11,12'.",
    ),
    e(
        "31337",
        31337,
        31337,
        "eye",
        "grown and its field of 1.5 mm built with numpy's AVX-512 code and without it, to measure what another "
        "numerical environment changes",
        "the port (E29): determinism between numerical environments",
        [
            s(MP + "/docs/model.md", 2879, "at (0.6137, -0.4051) of eye 31337, grown and built with numpy's AVX-512 code and without"),
            s(CAP, 3978, "a thousand: for the field of 1.5 mm of eye 31337, 146 and 137 of 46,400 nodes without a"),
        ],
    ),
    e(
        "123456",
        123456,
        123456,
        "eye",
        "published: the default eye of the shipped model specification (the growth film of the README and the "
        "documents); grown with capillary beds for the cost table of the port; one of the thirty seeds of the "
        "evaluation; shown in panel 1 as the 'legacy' model",
        "the package's default eye",
        [
            s(REPO + "/src/vivarium_eye_vessels/model_specifications/model_spec.yaml", 25, "random_seed: 123456               # one seed, one eye"),
            s(MOD, 96, "*The default eye (seed 123456) from day 0 to day 231 of development, a frame every 4 days:"),
            s(CAP, 5486, "1.5 mm (entry 15 of 9.0).* Measured on the default eye of the package, seed 123456, with kept"),
            s(KEYS + "/round1/bw_key.json", 35, "\"source\": \"legacy:seed123456\","),
        ],
    ),
    e(
        "11",
        11,
        11,
        "eye",
        "held in tests of the package as a fixed example (THE_EYE_OF_THE_SEED on the coarse plexus, "
        "THE_DEFAULT_EYE_OF_THE_SEED with the defaults, THE_LAYERS_OF_THE_SEED); published in the contact sheet "
        "of the README (with 202, 909, 4242) and the growth film command; shown in panel 1; one of the thirty "
        "seeds of the evaluation",
        "the package's tests and figures",
        [
            s(REPO + "/CLAUDE.md", 132, "`tests/test_retina_engine.py`: seed 11 on the coarse plexus, with its outline, landmarks, trees and counts"),
            s(T + "/test_retina_engine.py", 35, "SEED = 11"),
            s(REPO + "/README.rst", 16, "Top row: four simulated eyes (seeds 11, 202, 909 and 4242, which are among the eyes on which the"),
        ],
    ),
    e(
        "0 to 17, 2^63, 10^30",
        0,
        17,
        "eye",
        "grown to the end on the coarse plexus in tests of the package (twenty eyes: GROWN_SEEDS; the same twenty "
        "for the layers); 23 (a thin eye) and 2 (a capped eye) are named by the tests of the layers; 204 and 68 "
        "are the coarse eyes that keep a shared edge",
        "the package's tests of the engine and of the layers",
        [
            s(T + "/test_retina_engine.py", 71, "GROWN_SEEDS = (*range(18), 2**63, 10**30)"),
            s(T + "/test_retina_engine.py", 67, "SHARED_EDGE_SEEDS = (204, 68)"),
            s(T + "/test_retina_layers.py", 48, "THIN_EYE = 23"),
            s(T + "/test_retina_layers.py", 50, "THE_CAPPED_EYE = 2"),
        ],
        "On the coarse plexus (h 0.4, h_macula 0.3, h_coarse 1.0) a seed is another eye than with the defaults. "
        "'from' and 'to' span 0 to 17; the seeds 2^63 and 10^30 are named in 'numbers' and left out of the span, "
        "because numbers above 2^53 are not read exactly by every program.",
    ),
    e(
        "5001 to 5040",
        5001,
        5040,
        "eye",
        "anatomy made for the mean eye of the layer model ('forty eyes'); NOT grown by the package's documents "
        "and tests (5001 to 5016 were grown at the design stage, see that entry)",
        "the layer model: the mean eye against the measured one",
        [
            s(MOD, 1403, "in um where anatomy is. Numbers \"of forty eyes\" below are means over the seeds 5001 to 5040,"),
            s(T + "/test_retina_layers.py", 52, "MEAN_EYE_SEEDS = range(5001, 5041)"),
        ],
    ),
    e(
        "0 to 2999",
        0,
        2999,
        "eye",
        "anatomy drawn for statistics that the documents publish (the cup beyond the rim over seeds 0 to 2,999; "
        "ranges of the layer traits over seeds 0 to 999; the zone over seeds 0 to 299); NOT grown",
        "the package's documents: statistics over many eyes without growth",
        [
            s(MOD, 224, "Nothing keeps the circle on the disc: in 2.8 % of eyes (seeds 0 to 2,999) it reaches beyond"),
            s(MOD, 1506, "for 1,000 eyes are those of the seeds 0 to 999; the others follow from the cut at two"),
            s(MOD, 1561, "to be laid. In the eyes of seeds 0 to 299, which were not grown:"),
        ],
    ),
    e(
        "101 to 108",
        101,
        108,
        "eye",
        "published: the default seeds of the command vnv_report (the scorecard and the image statistics of the "
        "documents are means over them); grown many times; drawn as labellers' masks",
        "the package's report (fundus eyes)",
        [
            s(VAL, 873, "`vnv_report` with its defaults: seeds 101 to 108 of the default model. Of the 49 quantities, the"),
            s(REPO + "/src/vivarium_eye_vessels/vnv/report.py", 74, "DEFAULT_SEEDS = (101, 102, 103, 104, 105, 106, 107, 108)"),
            s(MOD, 138, "the eye itself. Model values are means over seeds 101 to 108 unless stated; the complete"),
        ],
    ),
    e(
        "15, 123456, 11, 202, 909, 4242, 101 to 108, 0, 41, 42, 97, 2718, 4096, 31415, 65536, 271828, 999983, "
        "20261128, 2147483647, 4294967295, 500, 777, 8675309",
        0,
        4294967295,
        "eye",
        "grown to completion through Vivarium and through network.generate and drawn: the thirty seeds of the "
        "evaluation of the default model (report.THIRTY_SEEDS; 'vnv_report --seeds thirty'); published in the "
        "validation document",
        "validation of the fundus eyes: robustness of the default model",
        [
            s(VAL, 805, "`retina.network.generate`: 15, 123456, 11, 202, 909, 4242, 101 to 108, 0, 41, 42, 97, 2718,"),
            s(VAL, 806, "4096, 31415, 65536, 271828, 999983, 20261128, 2^31 - 1, 2^32 - 1, 500, 777 and 8675309. They"),
            s(REPO + "/src/vivarium_eye_vessels/vnv/report.py", 81, "*(0, 41, 42, 97, 2718, 4096, 31415, 65536, 271828, 999983, 20261128),"),
        ],
        "Thirty single seeds, not a range.",
    ),
    e(
        "1 to 8",
        1,
        8,
        "eye",
        "grown and evaluated as a second sample of eight eyes ('a narrow draw of the caliber trait'); the "
        "documents' example of the report command (--seeds 1,2,3,4,5,6,7,8)",
        "validation of the fundus eyes: scorecards over other seeds",
        [
            s(VAL, 994, "the anatomy scorecard within one tolerance, between one and two, and beyond two). Seeds 1 to"),
            s(VAL, 2141, "vnv_report MODEL_SPEC --seeds 1,2,3,4,5,6,7,8 --output-dir out/report"),
        ],
    ),
    e(
        "1001 to 1060",
        1001,
        1060,
        "eye",
        "grown and drawn: the 60 eyes on which the spread of the caliber trait was calibrated to 0.055 (each "
        "drawn in the frame that vnv_report would give it); 1013 is also an eye of the fourth panel",
        "validation of the fundus eyes: calibration of the caliber trait",
        [s(VAL, 1229, "whose seeds (1001 to 1060) are not among those of the scorecards (one of them, 1013, is an eye")],
        "The model document speaks of 'the 120 eyes of the calibration', one of them seed 45234 "
        "(docs/model.md, lines 519 and 520): which the other 60 are is not said in the texts read.",
    ),
    e(
        "30000 to 30599; 40000 to 40399",
        30000,
        40399,
        "eye",
        "screened (development followed where an early shared edge appeared; eleven eyes found, seven looked at "
        "closely; seed 30086 is one) for eyes that keep a venous vessel in an arterial edge",
        "the engine: two screens of 1,000 seeds for shared edges",
        [
            s(MOD, 514, "about one default eye in a hundred. Two screens of 1,000 seeds in all (30000 to 30599 and 40000"),
            s(MOD, 515, "to 40399; seed 30086 is one) found 11 such eyes, every one with the edge on its nerve head: in"),
        ],
        "Two ranges (not 30000 to 40399).",
    ),
    e(
        "45234",
        45234,
        45234,
        "eye",
        "grown: one of 'the 120 eyes of the calibration', which keeps a shared edge of another kind",
        "the engine: shared edges",
        [s(MOD, 520, "edge of another kind (seed 45234): 0.12 mm long and 1.9 mm from the fovea, between a vein of")],
    ),
    e(
        "11, 202, 909, 4242 (panel 1); 5, 808, 1234, 2718, 31415 (panel 2); 7, 4096, 65537, 271828, 161803 (panel 3)",
        5,
        271828,
        "eye",
        "grown with the candidate engines of the rounds and SHOWN to the judges of blind panels 1 to 3 of fundus "
        "drawings (AI vision models); 11, 202, 909 and 4242 are also the eyes on which the candidates were "
        "developed and the contact sheet's default seeds",
        "validation of the fundus eyes: blind panels 1, 2 and 3",
        [
            s(VAL, 1629, "- **Seeds.** Panel 1 showed seeds on which the candidates had been developed (11, 202, 909,"),
            s(VAL, 1630, "4242). Panels 2 and 3 showed seeds whose pictures nobody had looked at before (5, 808, 1234,"),
            s(VAL, 1631, "2718, 31415; then 7, 4096, 65537, 271828, 161803), and so did panel 4 (for the engine of this"),
            s(KEYS + "/round2/bw_key.json", 27, "\"source\": \"round1base:seed5:frame07_h\","),
            s(KEYS + "/round3/bw_key.json", 3, "\"source\": \"v3a_g3:seed7:frame11_h\","),
        ],
        "Single seeds. In panels 1 to 3 the same seed was drawn with several candidate engines; the eye of a seed "
        "under a candidate is not the eye of the package's engine.",
    ),
    e(
        "1013, 2237, 4099, 6007, 65539 (black and white); 31339, 161807, 271829 (arteries and veins)",
        1013,
        271829,
        "eye",
        "grown with the engine of this package and SHOWN to the judges of the fourth blind panel of fundus "
        "drawings; 4099, 6007 and 271829 were drawn again in the frames of the photographs to read the rules "
        "back. NOTE: seed 6007 is the fundus eye of a test eye of 3D-1",
        "validation of the fundus eyes: blind panel 4, the engine of this package",
        [
            s(VAL, 1632, "package 1013, 2237, 4099, 6007 and 65539 in black and white, 31339, 161807 and 271829 with"),
            s(VAL, 412, "**The rules read back on eyes of the growth engine.** Three eyes of the engine (seeds 4099, 6007"),
            s(KEYS + "/round4/bw_key.json", 75, "\"source\": \"r4:seed6007:frame09_h\","),
            s(KEYS + "/round4/av_key.json", 11, "\"source\": \"r4:seed31339:frame12_h\","),
        ],
        "Eight single seeds.",
    ),
    e(
        "5387, 86249, 919, 104743, 7927 (family v3b_g3); 6143, 99991, 1319, 7907, 15485863 (family supply_g3)",
        919,
        15485863,
        "eye",
        "grown with two earlier candidate engines (the two best families of panel 3, five seeds each) and SHOWN "
        "to the judges of the fourth blind panel",
        "validation of the fundus eyes: blind panel 4, the two other families",
        [
            s(VAL, 1910, "Three families, every simulated eye shown once: the engine of this package on eight seeds, and"),
            s(KEYS + "/round4/bw_key.json", 15, "\"source\": \"v3b_g3:seed5387:frame05_h\","),
            s(KEYS + "/round4/bw_key.json", 19, "\"source\": \"supply_g3:seed6143:frame10_h\","),
            s(KEYS + "/round4/av_key.json", 35, "\"source\": \"supply_g3:seed15485863:frame13_h\","),
            s(KEYS + "/round4/av_key.json", 31, "\"source\": \"v3b_g3:seed104743:frame09_h\","),
        ],
        "The validation document gives the count; the seeds are from the panel's answer keys. Eyes of other "
        "engines than the package's.",
    ),
    e(
        "123456, 11, 202, 909, 4242, 15, 103, 8675309",
        11,
        8675309,
        "eye",
        "drawn as artery/vein labels in the frames of the photographs (eight drawings) to measure the labeller model",
        "validation of the fundus eyes: the artery/vein labeller",
        [s(VAL, 443, "are seeds 123456, 11, 202, 909, 4242, 15, 103 and 8675309, each drawn in frame number k (from")],
    ),
    e(
        "100 + k for frame k in 0..7 (100 to 107)",
        100,
        107,
        "draw",
        "used as the labeller seed of the eight drawings of the artery/vein labeller",
        "validation of the fundus eyes: the artery/vein labeller",
        [s(VAL, 444, "0) with the labeller seed 100 + k.")],
    ),
    e(
        "11, 15, 31, 77, 202, 909, 4242, 86",
        11,
        4242,
        "eye",
        "grown and measured while the engine was set (six finished eyes 11, 15, 202, 909, 4242, 123456; drawings "
        "of the six eyes 11, 31, 77, 202, 909, 4242; two eyes 86 and 123456 for the rounding of the geometry)",
        "the engine of the package: eyes named in the model document",
        [
            s(MOD, 336, "decided by the flow that the retina sends through it. In six finished eyes (seeds 11, 15, 202,"),
            s(MOD, 547, "(seeds 11, 31, 77, 202, 909 and 4242) were measured with the same code as the 15 real masks,"),
            s(MOD, 676, "one to nine of some 60,000 in two eyes (seeds 86 and 123456) when every length of the geometry"),
        ],
        "Single seeds.",
    ),
    e(
        "2001 to 2012",
        2001,
        2012,
        "eye",
        "published: the default seeds of the command vessel_dataset; an example data set of these twelve eyes "
        "was written before the command and passed on; fields of several of them are quoted in the documents",
        "the package's data set command (fundus graphs and masks)",
        [
            s(REPO + "/src/vivarium_eye_vessels/retina/dataset.py", 96, "DEFAULT_SEEDS = \"2001-2012\""),
            s(MOD, 1024, "**A dataset of graphs and masks** (`vessel_dataset OUT --seeds 2001-2012`, or"),
            s(CHL, 653, "command.** Seeds 2001 to 2012 had been written with two scripts"),
            s(S + "/octa/macula/engine_verify/engine_verify.md", 496, "- The example dataset: seeds 2001 to 2012 are other eyes at the macula, and its first eye is the one with an"),
        ],
    ),
    e(
        "1-40,77; 21, 22, 23 and 24, 25; 0-99; 0-9; 3; 2001-2004; 11,12",
        0,
        2004,
        "eye",
        "published as EXAMPLES of command lines in the documents (vessel_dataset --seeds 1-40,77; vnv_blind_panel "
        "tiles --seeds 21,22,23 --av-seeds 24,25 --panel-seed 1; octa_dataset --eyes 0-99, --eyes 0-9, --eyes 3; "
        "in the merged tree vnv_capillary_report --seeds 2001-2004 and --seeds 11,12): no text says that these "
        "were run as written",
        "the package's documents: example commands",
        [
            s(REPO + "/README.rst", 142, "vessel_dataset eyes --seeds 1-40,77 --fields macula_3x3mm --no-previews"),
            s(VAL, 2176, "vnv_blind_panel tiles --seeds 21,22,23 --av-seeds 24,25 --panel-seed 1"),
            s(REPO + "/CLAUDE.md", 51, "octa_dataset OUT --eyes 0-99 --presets angiovue_3mm,plex_3mm --fields fovea --networks DIR"),
            s(REPO + "/README.rst", 311, "octa_dataset scans --eyes 0-9 --presets angiovue_3mm,plex_3mm --fields fovea --networks networks"),
            s(MP + "/docs/validation.md", 3157, "Without `--networks networks` the same command grows eye 3 of the model"),
            s(MP + "/docs/validation.md", 2661, "vnv_capillary_report --seeds 2001-2004 --no-far-fields --output-dir out/four"),
            s(MP + "/docs/validation.md", 2662, "vnv_capillary_report --seeds 11,12 --field 0,0,1.2 --no-far-fields    # one small field of two eyes"),
        ],
        "A reader of the documents may have run them: seeds that a published example names are not unseen.",
    ),
    e(
        "7, 42, 909, 2024, 123456, 31, 77, 5150 (calibration); 11, 202, 909, 4242 (held out)",
        7,
        123456,
        "eye",
        "grown and scored with the EARLIER model of the package (the particle model, last complete at commit "
        "091564c): eight calibration seeds and four held-out seeds; the review of that model ran seeds 123456 and 11",
        "the earlier model (changelog): calibration and held-out seeds",
        [
            s(CHL, 1611, "- Eight seeds (7/42/909/2024/123456 and 31/77/5150): mean score"),
            s(CHL, 1178, "- **Held-out gate** (seeds 11/202/909/4242): 4/4 colonize 100%,"),
            s(CHL, 2188, "- The comb-era candidates were re-judged on seeds 123456/7/42:"),
            s(REPO + "/docs/comprehensive_review.md", 17, "full 800-step runs of the shipped model (seeds 123456 and 11; the first reproduces the committed"),
        ],
        "Another model: the eye of a seed there is not the eye of today's engine. Numbers such as 159 and 47 "
        "after the word 'seed' in the changelog are scores of a seed, not seeds (see not_seeds_but_look_like_them).",
    ),
    e(
        "6001, 1, 2 (and 3)",
        1,
        6001,
        "eye",
        "grown with the package's defaults for the deck; the eyes of seeds 6001, 1 and 2 are PUBLISHED on the "
        "deck's slide 'Every seed grows a different eye'; the node table of seed 3 was made and not shown",
        "the deck for the owner (slides eyes, field, depth, voxels, signal, physics)",
        [
            s(DECK + "/project/slides/eyes.html", 18, "Simulated eyes of the merged package with its default settings, seeds 6001, 1 and 2; none was chosen for its looks."),
            s("RUNS", 2402, "tables of seeds 6001, 1, 2, 3; eye6001_plex_3mm.npz with pictures, labels and the graph), out/ (the PNG files),"),
            s(DECK + "/project/slides/field.html", 17, "Simulated eye of seed 6001, 3 mm at the fovea, joined by hand for this deck: a network of the round 3 prototype"),
            s(DECK + "/project/slides/physics.html", 10, "Simulated eye of seed 6001 (a training eye), one B-scan 0.84 mm above the fovea"),
        ],
        "Single seeds. The deck's pictures of the field of eye 6001 were rendered with plex_3mm, scan seed 1, no "
        "motion (run notes, line 2406).",
    ),
    e(
        "2001, 57",
        57,
        2001,
        "eye",
        "held in tests of the package as cached stand-in networks (octa_gate: mesh_2001_3, units_2001_3, "
        "growth_2001_3, 2001_fovea6mm, 2001_fovea3mm, 57_fovea3mm; capillary_networks/<design>/fovea6_2001): "
        "networks of the first three capillary designs, not of the package",
        "the package's tests: cached networks of earlier generators",
        [
            s(T + "/octa_helpers.py", 426, "WITHOUT_SUMS = (\"2001_fovea3mm\", \"57_fovea3mm\")"),
            s(T + "/test_vnv_capillary_anatomy.py", 3642, "EARLIER_FIELD = \"fovea6_2001\""),
            s(VAL, 1569, "**Networks that a model made.** One test measures the field of 6 mm at the fovea of eye 2001"),
        ],
    ),
]

if __name__ == "__main__":
    write("part_05", ENTRIES)
