"""The merge plan of the register, part 2: seeds of scans, tube fields, trainings and draws, and the side lists."""

from plan_eyes import DRAWN, PROPOSED, RESERVED, SEEN, TEST


def hundreds(fields, scans=range(6), factor=100):
    """The runs of the rule factor * e + q for the fields e and the scans q."""
    return [[factor * e + min(scans), factor * e + max(scans)] for e in fields]


PACKAGE_DESIGN_FIELDS = [*range(8101, 8131), *range(8201, 8205), *range(8301, 8313), *range(8401, 8431), 8451, 8452]

SCANS = [
    dict(n="100 e + q for e in 6001..6008, q in 0..5 (600100 to 600805; 48 numbers)", k="scan", T=[6], C=[58], st=SEEN,
         note="Only 100 e + q with q from 0 to 5: six numbers after every hundred. The same seed serves every family of an eye and scan; "
              "every other random field of a volume comes from numpy.random.default_rng([e, q, family, stream]), a key and no seed number."),
    dict(n="100 e + q for e in 7001..7006, q in 0..5 (700100 to 700605; 36 numbers)", k="scan", T=[7], C=[59], st=SEEN),
    dict(n="100 e + q for e in 6201..6208, q in 0..5 (620100 to 620805; 48 numbers)", k="scan", T=[16], st=PROPOSED),
    dict(n="100 e + q for the fields 8101 to 8452 of the design 'on the package's own eyes' (810100 to 845202)", k="scan", C=[70], st=PROPOSED,
         runs=hundreds(PACKAGE_DESIGN_FIELDS),
         runs_are="at most these: six numbers after the hundred of every field that the design names; it gives most fields fewer scans"),
    dict(n="200100", k="scan", runs=[[200100, 200100]], st=SEEN, found=True,
         done="used once: the instrument's seed 100 e + q of scan 0 of the package eye 2001 in the random family, by the volume maker of "
              "3D-1 in contact run B of the options for the second 3D experiment (6 December)",
         use="3D-2 options: what the package can supply (run B)",
         extra=[("three_d/exp2_options/package/contact_b.json", '"instrument_seed": 200100'),
                ("three_d/exp2_options/package/contact_b.json", '"field": 2001')],
         note="The rule of 3D-1 applied to another field number: under 100 e + q every eye has scan seeds of its own."),
    dict(n="1, 2", k="scan", T=[13], st=SEEN),
    dict(n="1", k="scan", T=[35], C=[(99, [0])], st=SEEN,
         done="used: the nominal scan of seed 1 of the first OCTA pictures of package eyes (the eyes 2001 and 57 of the scouts' contact, "
              "sheets of eye 2001 sent to the owner) and of the deck's field of eye 6001 (plex_3mm, no motion)",
         use="port merge and the deck: scan seed of the first pictures",
         extra=[("deck_brief/pics/code/render_field.py", "seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1")]),
    dict(n="100 n + i: 101, 102, 103 (Triton) and 201, 202, 203 (Zeiss)", k="scan", T=[47], C=[(78, [0])], st=SEEN, runs_of_T=True),
    dict(n="1, 2, 3", k="scan", T=[49], st=SEEN),
    dict(n="7, 8", k="scan", T=[50], st=SEEN),
    dict(n="4101 + i for tile i in 0..47, raised by 100 for each rendering that was refused: 4101 to 4148; 4207; 4225, 4226, 4229, 4230, "
           "4237, 4238, 4242, 4245; 4326, 4345; 4426; 4526; 4626; 4726", k="scan", T=[51], C=[77], st=SEEN,
         runs=[[4101, 4148], [4207, 4207], [4225, 4226], [4229, 4230], [4237, 4238], [4242, 4242], [4245, 4245], [4326, 4326],
               [4345, 4345], [4426, 4426], [4526, 4526], [4626, 4626], [4726, 4726]],
         extra=[("octa/design/judging_instrument/panel_work/LOG.md", "- Kept seeds other than 4101 + i: physics mesh 57 plex superficial 4207; export mesh 2001 triton superficial 4225,")],
         note="COMPLETED: by_texts had 4101 to 4148, 4207 and 4226 to 4726 and said that more were raised; by_code read the names of every "
              "attempt under panel_work/raw. The log's own list of kept seeds (line 164) agrees with the names: 63 scan seeds in all."),
    dict(n="10 x seed + a for seed in 6001..6032, a in 0..3 (60010 to 60323; 128 numbers)", k="scan", T=[53], C=[80], st=SEEN),
    dict(n="10 x seed + a for seed in 6301..6324, a in 0..4 (63010 to 63244; 96 numbers)", k="scan", T=[59], C=[(85, [1])], st=SEEN, runs_of_T=True),
    dict(n="6401 to 6424", k="scan", T=[62], st=SEEN,
         extra=[("octa/twigs/code/make_panel.py", "noise seed = the seed of the eye")]),
    dict(n="10 x seed + a for seed in 6501..6524, a in 0..4 (65010 to 65244; 96 numbers)", k="scan", T=[64], C=[(91, [1])], st=SEEN, runs_of_T=True),
    dict(n="10 x n + a for n in 7501..7524, a in 0..4 (75010 to 75244; 96 numbers)", k="scan", st=SEEN, found=True,
         runs=[[10 * n, 10 * n + (2 if n == 7522 else 4 if n == 7524 else 3)] for n in range(7501, 7525)],
         done="used as the noise seeds of the pictures of the checker's null set of E33 (the beds keyed 7501 to 7524 on the trees of 6501 "
              "to 6524): four acquisitions a number, three of 7522 and five of 7524; trained on",
         use="E33, transfer by trees: noise seeds of the verifier's null set",
         extra=[("octa/macula/transfer_by_trees/verify/work/null2/work/records/U/render_units_all_e7501.json", '"seed": 75010,'),
                ("octa/macula/transfer_by_trees/verify/work/null2/work/records/U/render_units_all_e7524.json", '"seed": 75244,')],
         note="Neither list had them. Read from the 'seed' of the render records of the 24 numbers; for the second draw (8501 to 8524) no "
              "record of a rendering lies in the open folders."),
    dict(n="1, 2", k="scan", T=[82], C=[(95, [0])], st=SEEN),
    dict(n="1 to 5; 11, 12; 101", k="scan", T=[127], C=[(94, [1]), (95, [1, 2])], st=SEEN),
    dict(n="0 to 29; 100 to 115", k="scan", runs=[[0, 29], [100, 115]], st=SEEN, found=True,
         done="used as noise seeds of the two instrument prototypes of round 1 on design networks: the physics prototype's statistic of "
              "motion lines (16 seeds, 100 to 115, per 3 mm preset) and the engineering judge's run of the export prototype's randomiser "
              "(records with the seeds 0 to 29)",
         use="design stage: the instrument prototypes and their engineering judge",
         extra=[("octa/design/physics/proto/motion_lines.py", "SEEDS = range(100, 116)"),
                ("octa/design/judging_instrument/engineering/out/randomise/export_angiovue_3mm.json", '"seed": 29,'),
                ("octa/design/judging_instrument/engineering/out/randomise/export_angiovue_3mm.json", '"seed": 0,')]),
    dict(n="7001 to 7004", k="scan", runs=[[7001, 7004]], st=SEEN, found=True,
         done="used as the render seed of four synthetic scenes of single straight lumens (seed 7000 + scene), rendered by round 2's "
              "renderer for the verification of the twig experiment",
         use="E17, thin twigs in the picture: the verifier's synthetic lumens",
         extra=[("octa/twigs/verify/code/synth_lumens.py", "seed=7000 + scene_id"),
                ("octa/twigs/verify/work/synth/a160_scene4__angiovue_3mm.json", None)],
         note="THE SAME NUMBERS as the tube fields 7001 to 7004 of 3D-1, in another experiment: here a scene of straight lumens has the "
              "number 7000 + scene as its generator's seed, as the 'seed' of its description and as its render seed."),
    dict(n="779, 319", k="scan", T=[84], C=[35], st=TEST, runs=[[319, 319], [779, 779]]),
    dict(n="7, 70, 238; 0 to 299", k="scan", T=[85], C=[37], st=TEST, runs=[[0, 299]],
         runs_are="0 to 299 holds the three named seeds (7, 70, 238) and the statistics over 200 and 300 seeds"),
    dict(n="0 to 1999; 2001; 2^64 + 5", k="scan", T=[86], C=[36], st=TEST, runs=[[0, 1999], [2001, 2001]],
         runs_are="exact below 2^53; the seed 2^64 + 5 is named in 'numbers' and stands in no run"),
    dict(n="1 to 200; 1 to 12", k="scan", T=[87], C=[41], st=SEEN, runs=[[1, 200]],
         done="used for statistics that docs/model.md publishes: the settings of the 200 scans that the randomiser draws for healthy eyes "
              "under the seeds 1 to 200, and the nominal scans of the seeds 1 to 12 of a phantom; no eye of the model"),
    dict(n="1 to 4; 1 to 8; 0 to 39; 0 to 199; 5, 6; 2^64 + 5", k="scan", C=[38], st=TEST, runs=[[0, 199]],
         runs_are="exact below 2^53"),
    dict(n="0 to 21; 2026", k="scan", C=[39], st=TEST, runs=[[0, 21], [2026, 2026]],
         extra=[("$R/tests/octa_helpers.py", "2026, CORE)")]),
    dict(n="0, 1, 3, 7", k="scan", C=[40], st=TEST, runs=[[0, 1], [3, 3], [7, 7]],
         note="Examples of calls in module texts and the README, and the seed 0 of the stream 'plateau'; all four are scan seeds of the tests as well."),
    dict(n="5000 to 5399", k="scan", T=[88], st=SEEN),
    dict(n="4001 to 4003", k="scan", runs=[[4001, 4003]], st=SEEN, found=True,
         done="used: the reflectance of scans with a lowered signal and with floaters (100 x 100 A-scans, three seeds a case, 18 scans), "
              "for the fix of the truth-volume specification; no eye and no picture",
         use="truth-volume specification: where the flow factor is 0 (record flow_factor_zero.json)",
         extra=[("three_d/spec_truth/fix/flow_factor_zero.json", '"seed": 4001,'), ("three_d/spec_truth/fix/flow_factor_zero.json", '"seed": 4003,')],
         note="The script that made the record is not in the folder; the numbers are the 'seed' of its 18 rows."),
    dict(n="2026 to 2031; 3001 to 3004", k="scan", T=[89], st=SEEN),
    dict(n="0 to 399", k="scan", T=[124], st=SEEN),
]

TUBES = [
    dict(n="7001 to 7005", k="tube field", T=[4], C=[56], st=SEEN),
    dict(n="7006", k="tube field", T=[5], C=[57], st=SEEN),
    dict(n="8401 to 8430; 8451, 8452", k="tube field", T=[24], C=[69], st=PROPOSED),
]

TRAININGS = [
    dict(n="0, 1, 2", k="training", T=[8], C=[60], st=DRAWN),
    dict(n="3, 4", k="training", T=[9], C=[61], st=RESERVED,
         note="The reservation has lapsed: 'STEP 11 WAS NOT STARTED AND WILL NOT BE'. As training seeds they may be used again if the new text says so."),
    dict(n="10 to 14", k="training", T=[18], C=[(66, [0, 2])], st=PROPOSED),
    dict(n="10 to 17", k="training", T=[19], C=[(66, [1])], st=PROPOSED),
    dict(n="0 to 4", k="training", T=[20], C=[71], st=PROPOSED),
    dict(n="0, 1, 2", k="training", T=[54], C=[(81, [0])], st=DRAWN),
    dict(n="0, 1, 2", k="training", T=[67], C=[(81, [1, 2, 3])], st=DRAWN),
    dict(n="0, 1", k="training", T=[121], C=[107], st=DRAWN,
         note="by_code set the number 20261204 beside these as 'the seed of a second draw of labelled images': the run notes say 'U + null and "
              "random curves + a second draw (seed 20261204)', a second draw of a simulated set (its entry among the draws)."),
    dict(n="100 + draw: 100, 101, 102", k="training", runs=[[100, 102]], st=DRAWN, found=True,
         done="used: the seed of a few-label run of the 2D harness is 100 + the number of the draw (it sets Python, NumPy and PyTorch); "
              "run records in the verifiers' shadow copies of the harness hold 101 and 102 for the draws 1 and 2 and 100 for a repeated run "
              "(lines met by the scan; see 'disclosures')",
         use="the 2D harness (protocol, section on seeds): few-label runs of E27 and the tests that followed",
         extra=[("octa/round2/judging/transfer/out/state_before/protocol.md", "Few-label runs: seed 100 + draw")],
         note="From a copy of the harness's protocol that round 2 kept; the harness itself (octa/eval) is closed. E35 read draws 0 to 5, "
              "which under this rule would be the seeds 100 to 105: not seen in any open file, so not listed."),
]

DRAWS = [
    dict(n="99", k="draw", T=[10], C=[62], st=DRAWN),
    dict(n="20261205", k="draw", T=[11], st=DRAWN,
         extra=[("three_d/exp1/gate/second/two_scorers_on_three_scans.py", "rng = np.random.default_rng([20261205, 77, field])"),
                ("three_d/exp1/followup/reader/two_scorers_by_the_reader.py", "rng = np.random.default_rng([20261205, 77, field, q])")],
         note="The hunt met three more second words of the same generator: 32 and 43 (probes of the addenda) and 77 (the two scorers held "
              "against each other, with the number of a field and of a scan)."),
    dict(n="31 (second word of the key [eye, 31])", k="draw", T=[12], st=DRAWN),
    dict(n="5", k="draw", T=[14], st=DRAWN),
    dict(n="20261203", k="draw", T=[48], C=[(78, [1])], st=DRAWN),
    dict(n="20261204", k="draw", T=[120], st=DRAWN,
         extra=[("wt/merge_port/tests/test_retina_capillaries.py", "np.random.seed(20261204)")],
         note="DECIDED between the lists: by_code read 'a second draw of labelled images'. The line lists the simulated sets of E35 ('U + null "
              "and random curves + a second draw (seed 20261204)'); the draws of labelled images are numbered 0 to 5 and seeded by a "
              "CRC-32. What the number seeds (bed, noise or curves) is not said. The same number sets numpy's global generator in a test of "
              "the merge tree, and seeded the layouts of the forms experiment with 20261203 (by_code)."),
    dict(n="20261205, 20261206", k="draw", T=[90], st=DRAWN),
    dict(n="100 + k for frame k in 0..14 (100 to 114)", k="draw", T=[109], C=[10], st=DRAWN, runs=[[100, 114]],
         done="used as the labeller seed of the drawings of eight eyes in the 15 frames of the HRF photographs (frame k has the seed 100 + k)",
         use="validation of the fundus eyes: the observation model's drawings of eight eyes",
         note="CORRECTED from by_texts, which had 100 to 107 ('eight drawings', frame k in 0..7): the eight are eyes, each drawn in all 15 "
              "frames, so k runs from 0 to 14 (src/vivarium_eye_vessels/vnv/observation.py, lines 58 to 60; docs/validation.md, line 439)."),
    dict(n="draws 0 to 2 (E27, E27b, E27c); 0 to 5 (E35)", k="draw", T=[119], C=[120], st=DRAWN, runs=[[0, 5]],
         extra=[("octa/round2/judging/transfer/out/state_before/protocol.md", 'CRC-32 of "name|k=..|draw=.."')],
         note="NUMBERS OF DRAWS, not seeds: the k images of a draw are chosen by a generator seeded with the CRC-32 of the text "
              "'name|k=..|draw=..', a number that no text gives; the training of a draw has the seed 100 + draw (its entry)."),
    dict(n="2", k="draw", C=[34], st=TEST),
    dict(n="8000 to 8099", k="draw", C=[63], st=DRAWN,
         note="FIELD NUMBERS, not eyes: a test of 3D-1's volume maker draws the physics numbers of scans for the fields 8000 to 8099 "
              "(generator [field, q, family, 0]) and holds them to their ranges. No eye, network or volume has these numbers; a new "
              "experiment that uses the same maker should still stay off them."),
    dict(n="panel seed: 1 (example), 17 (example of the module text), 0 (default)", k="draw", runs=[[0, 1], [17, 17]], st=DRAWN, from_note="by_code #33 (in a note)",
         done="published: the seed of a blind panel (it fixes the order of the tiles and the labeller seeds) in the examples of "
              "vnv_blind_panel; which panel seeds the four panels had is not said in the files read",
         use="the package's panel tool",
         extra=[("$R/docs/validation.md", "vnv_blind_panel tiles --seeds 21,22,23 --av-seeds 24,25 --panel-seed 1"),
                ("$R/src/vivarium_eye_vessels/vnv/panel.py", "seed=17)")],
         note="by_code named it in a note of its example entry; here it has an entry of its kind."),
    dict(n="data set seed: 0 (default), 3, 5", k="draw", runs=[[0, 0], [3, 3], [5, 5]], st=DRAWN, from_note="by_code #43 (in a note)",
         done="used: the seed of an OCTA data set (--seed), from which the seeds of its scans, fixation offsets and sides follow through "
              "streams: 0 by default, 3 in the review of the truth volume's use, 5 in a test",
         use="the command octa_dataset",
         extra=[("$R/src/vivarium_eye_vessels/octa/dataset.py", "default=0,"), ("truth_volume/review_use.json", "--flow --seed 3"),
                ("$R/tests/test_octa_dataset.py", "seed=5,")],
         note="The scan seeds that a data set derives from its seed are large numbers of a seed sequence; they stand in the rows of a data "
              "set and were not listed."),
    dict(n="2026112901", k="draw", runs=[[2026112901, 2026112901]], C=[(110, [0, 1])], st=DRAWN,
         done="used: numpy.random.default_rng(2026112901).choice(arange(5001, 100000), 60) drew the 60 seeds of the second calibration set",
         use="validation of the fundus eyes: the draw of the second calibration set",
         note="by_code held it inside its entry of the 60 seeds; here it is a draw seed of its own."),
    dict(n="12345", k="draw", runs=[[12345, 12345]], st=DRAWN, found=True,
         done="used as the seed of generators in scratch probes and checks (a probe of the 3D design, a check of the engineering judge "
              "that numpy's global generator is untouched, a judge's answer on lumens along a vessel)",
         use="scratch probes of the design stages",
         extra=[("three_d/design_u/probe_volume.py", "rng = np.random.default_rng(12345)"),
                ("octa/design/judging/engineering/tools/untouched.py", "np.random.seed(12345)"),
                ("octa/design/judging_instrument/answer_work/scripts/a8_lumen_along.py", "rng = np.random.default_rng(12345)")]),
    dict(n="77; 1010 to 1012; 2020 to 2024; 2026; 5000 to 5004", k="draw", st=DRAWN, found=True,
         runs=[[77, 77], [1010, 1012], [2020, 2024], [2026, 2026], [5000, 5004]],
         done="used as seeds of generators and of synthetic lattices and meshes in the checks of the design judges and of E15's "
              "verification (1010 + trial, 2020 + trial, a3.generator(5000 + trial), plexus_mesh(5000 + trial), default_rng(2026), "
              "default_rng(77), default_rng([2026, index]))",
         use="scratch checks of the capillary and instrument judges and of the continuity verification",
         extra=[("octa/design/judging/answer_work/x2_deep_feed.py", "rng = np.random.default_rng(1010 + trial)"),
                ("octa/design/judging/answer_work/x3_jitter.py", "rng = np.random.default_rng(2020 + trial)"),
                ("octa/design/judging/answer_work/x3_jitter.py", "V, R = a3.generator(5000 + trial, 26.0, True)"),
                ("octa/design/judging/attack_work/a4_venous_pressure.py", "mesh = sl.plexus_mesh(5000 + trial, 500,"),
                ("octa/continuity/verify/code/mc_check.py", "rng = np.random.default_rng(2026)"),
                ("octa/continuity/verify/code/pairs_v.py", "rng = np.random.default_rng(77)"),
                ("octa/design/physics/proto/sheets_more.py", "rng = np.random.default_rng([2026, index])")],
         note="Synthetic lattices and meshes, no eyes. 5000 to 5004 lie beside the scan seeds 5000 to 5399 and the eye seeds 5001 to 5040."),
    dict(n="7001 to 7004", k="draw", runs=[[7001, 7004]], st=DRAWN, found=True,
         done="used: default_rng(7000 + scene) draws the synthetic bed of single straight lumens of scene 1 to 4, and 7000 + scene is "
              "written as the 'seed' of the made-up network's description",
         use="E17, thin twigs in the picture: the verifier's synthetic lumens",
         extra=[("octa/twigs/verify/code/synth_lumens.py", "rng = np.random.default_rng(7000 + scene)"),
                ("octa/twigs/verify/code/synth_lumens.py", '"seed": 7000 + scene')],
         note="Scenes of straight lumens with the numbers of 3D-1's tube fields 7001 to 7004 (another generator, another experiment)."),
    dict(n="2026; 4052; 4242; 20261204; 31; 5; 77", k="draw", st=TEST, found=True,
         runs=[[5, 5], [31, 31], [77, 77], [2026, 2026], [4052, 4052], [4242, 4242], [20261204, 20261204]],
         done="held in tests of the merge tree: generators of made-up scenes ([2026, number], [4052, number]) and the seeds that a test "
              "gives the global generators to show that the capillary code leaves them alone (numpy 20261204, random 4242)",
         use="the merge tree's tests of the capillary beds",
         extra=[("wt/merge_port/tests/test_retina_beds.py", "draw = np.random.default_rng([4052, number])"),
                ("wt/merge_port/tests/test_retina_beds.py", "draw = np.random.default_rng([2026, number])"),
                ("wt/merge_port/tests/test_retina_capillaries.py", "random.seed(4242)")]),
    dict(n="single numbers from 5 to 25, and [0, 99], [2, 5], [9, 7], [5, 11, q]", k="draw", st=DRAWN, found=True,
         runs=[[5, 7], [9, 14], [17, 17], [21, 25]],
         done="used as seeds of the generators of made-up volumes in the tests of 3D-1's volume maker and harness",
         use="3D-1: tests of the volume maker and of the harness",
         extra=[("three_d/exp1/volumes/test_checks.py", "generator = np.random.default_rng(9)"),
                ("three_d/exp1/volumes/test_after_the_reader.py", "generator = np.random.default_rng(25)"),
                ("three_d/exp1/harness/test_torch.py", "plain = train.window(np.random.default_rng([0, 99]), held, augment=False)")]),
    dict(n="small seeds of synthetic pictures: 3 to 7; 20 + k; 100 + k to 900 + k in hundreds; 401", k="draw", st=DRAWN, found=True,
         runs=[[3, 7]], runs_are="NOT exact: the indices k were not read; every number seen lies below 1000",
         done="used as seeds of synthetic pictures and beds in the tests of scratch measuring tools (the twig experiment's spokes and "
              "count, the continuity verification, the grader)",
         use="scratch tests of measuring tools (E15, E17, E24)",
         extra=[("octa/twigs/code/test_spokes.py", "cv.bed(seed=100 + seed"),
                ("octa/twigs/verify/code/test_mycount.py", "rng = np.random.default_rng(100 + k)"),
                ("octa/continuity/verify/code/test_vm.py", "g = synth.net(wall_gap_p=prob, seed=100 + seed)"),
                ("octa/grader/code/tests.py", "seed=3)")]),
]

NOT_SEEDS = [
    dict(numbers="7001 to 7009", what="stream numbers of the instrument's random numbers (randomise.STREAMS: plan, strips, speckle, tail, "
         "noise, texture, floaters, randomise, plateau). THE SAME DIGITS ARE SEEDS ELSEWHERE: tube fields 7001 to 7006 of 3D-1, the "
         "synthetic lumen scenes 7001 to 7004 of E17's verification, the eye seeds 7001 to 7020 of E21's check (7008 and 7009 grown), "
         "and the keys 7000 to 7011 of a test of the merge tree.", T=0, C=0),
    dict(numbers="7101 to 7103", what="stream numbers of the command octa_dataset (DATASET_STREAMS: scan 7101, fixation 7102, side 7103). "
         "The eyes 7101 to 7112 were set aside and 7113 to 7124 grown in E37.", T=1, C=1),
    dict(numbers="1000", what="acquire.CELL_KEY, added to the number of a depth cell in the key of its random numbers: a key, no seed", T=2, C=2),
    dict(numbers="0 to 46", what="stream numbers of the tissue's randomness (tissue.STREAMS: 47 names numbered from 0)", T=3, C=3),
    dict(numbers="15793235383387715774, 7434755675892716031, 3926704849073358691, 15136095514296927893 and others of 20 digits",
         what="the 64-bit keys that tissue.seed_key makes of seeds (0, 1, 11, four long seeds; in the merge tree the key of eye 6001): "
              "hashes, no seeds", C=4,
         extra=[("wt/merge_port/tests/test_retina_tissue.py", "THE_KEY_OF_THAT_EYE = 15136095514296927893")]),
    dict(numbers="10301 to 10500", what="numbers of real eyes of OCTA-500 (3 mm: 10301 to 10440 training part of the 2D harness, 10441 to "
         "10450 its validation part, 10451 to 10500 kept for the end; stage R of 3D-1 names 10301 to 10310 and 10311 to 10450): no seeds "
         "and no eyes of the model. They lie right above the eye seeds 10000 to 10299.", T=4, C=5),
    dict(numbers="the words of keys: [e, q, family, stream] with family 0 to 3 and stream 0 to 4; [arm, seed] with arm numbers 0 to 6; "
         "[arm, seed, 4000], [arm, seed, 8000]", what="keys of the generators of 3D-1 beside a seed: the numbers of a family, a stream, "
         "an arm and a number of steps are no seeds", T=5),
    dict(numbers="01 to 15; 1 to 55; 01 to 39; OCTAGON eye 0, 5, 11", what="numbers of real pictures and regions: HRF photographs (frames "
         "01_h to 15_h), the traced regions of Giarratano et al., the pictures of ROSE-1, single eyes of OCTAGON", T=6, C=6),
    dict(numbers="159, 47, and rows such as 102/81/108/100/159/95/90/203", what="scores of the earlier model that the changelog and old "
         "commit messages write after the word 'seed': scores of a seed, no seeds", T=7),
    dict(numbers="7315828, 8894286 and other commit ids of digits alone", what="commit ids in the run notes, no seeds", T=8),
    dict(numbers="0, 1, 2, 3, 11, 77, 97, 101, 202, 1234, 4242, 20261203", what="values of PYTHONHASHSEED of fresh processes that build a "
         "network twice to show that its bytes do not depend on the hash seed; they seed nothing of the model", T=9, C=7),
    dict(numbers="41011 to 41013, 41101 to 41124, 51001 to 51033, 52001 to 52012, 777", what="stream numbers and a key of the capillary "
         "prototypes (design 'units', the round 3 pattern, the macula design 'branches', the nerve-fibre bed), which the package replaced "
         "by tissue.STREAMS; there a 'seed' is also the starting point of a growing capillary", T=11, C=8),
    dict(numbers="9000 in 'PLEX Elite 9000'", what="the name of a device, not the seed 9000", T=12),
    dict(numbers="30334420", what="the number of a figshare record (the raw research volume)", T=13),
    dict(numbers="2152, 0040, 2210, 1130 and the like in the names of pictures", what="times of day in the names of the pictures made for "
         "the owner (updates/deck_cover_2152.png is of 21:52), no seeds",
         extra=[("updates/deck_cover_2152.png", None)]),
    dict(numbers="117,774; 130,672; 155,155 and other counts", what="counts of voxels, pieces and rows that texts write after the word "
         "'eyes' or 'eye' ('the five training eyes (130,441 and 130,300 against 117,774)'): counts, no seeds",
         extra=[("three_d/exp1/protocol/protocol.md", "training eyes (117,774 by the count)")]),
    dict(numbers="the CRC-32 of a text", what="seeds that no text writes as a number: the draws of real labelled images of the 2D harness "
         "('name|k=..|draw=..') and the draws of stage R of 3D-1 ('3d1|r1|', '3d1|k=..|draw=..')",
         extra=[("three_d/exp1/protocol/protocol.md", 'generator seeded with the CRC-32 of "3d1|r1|"'),
                ("octa/round2/judging/transfer/out/state_before/protocol.md", 'CRC-32 of "name|k=..|draw=.."')]),
    dict(numbers="s21, s24 and the like at the end of the names of drawings", what="labeller seeds in the names of drawings of panel eyes "
         "(seed6007_02_h_s21.npz: eye 6007 in frame 02_h with the labeller seed 21): draw seeds of the observation model, no eyes",
         extra=[("integration/obs_port4/equiv/out_prototype/seed6007_02_h_s21.npz", None)]),
]

HEARD_OF_NOT_FOUND = [
    dict(what="The eyes, sets, draws and seeds of the few-label tests E27, E27b, E27c, E27d and E35 as their own records hold them",
         why="Their folders (octa/eval) are closed. Open texts give: round 2's and the grader's sets on the eyes 6301 to 6324; for E27d "
             "the set U of E33 (6501 to 6524), its null set (beds 7501 to 7524) and the earlier set (6301 to 6324); for E35 'U + null "
             "and random curves + a second draw (seed 20261204)', pre-training seeds 0 and 1, draws 0 to 5; the rule 'seed 100 + draw'.",
         said_by="the coordinator's task; both readers"),
    dict(what="Training seeds 's3' and 's4' in the names of runs",
         why="No open folder has such a name: runs end in s0, s1, s2 (pilot, round 2, grader, E33, 3D-1). In 3D-1 the seeds 3 and 4 were "
             "reserved for step 11 and never trained.", said_by="the coordinator's task; by_code"),
    dict(what="The test seeds of the recommended design for the second 3D experiment",
         why="None is named, by design: 'The test seeds are worked out from the digest of the fixed protocol' "
             "(three_d/exp2_options/memo/judgement.md, line 187). Nor does the design 'on the package's own eyes' name the seed of its long run.",
         said_by="both readers"),
    dict(what="The eyes that the builders and judges of round 3 (E20, E25, E32, E36, E37) built, by their own records",
         why="octa/round3 is closed: every number of round 3 rests on the run notes, the workflow scripts, the capillary specification "
             "and, for 6201 and 6202, on names in the port's work folder.", said_by="both readers"),
    dict(what="Tiles of round 2's panels on 'seeds from 6201 up'",
         why="The task text of round 2's judging sets these seeds aside; no name and no text of octa/round2 shows a tile built on one.",
         said_by="by_code"),
    dict(what="The 'scattered others' among four-digit eye seeds that E33's builder found in use",
         why="Not named in its log (octa/macula/transfer_by_trees/build/log.md, line 57); the single four-digit seeds that open files name are entries.",
         said_by="by_texts"),
    dict(what="The 'four other eyes' on which the twig anchor and the spread of couples were set before panel 4, the 'twelve eyes' of the "
              "comparison of processors, the 14 eyes 'of the default plexus' of the engine check's anatomy card, the '300 eyes that are "
              "not grown' of the attacker of capillary specification 2",
         why="Counts without numbers in the texts (docs/validation.md, line 1915; docs/model.md, line 1066; engine_verify.md, line 38; "
             "spec_attack.md, line 22); no script that names them was found.", said_by="by_texts"),
    dict(what="A second judge of E37 on the eyes 7101 to 7112",
         why="The run notes set the eyes aside and tell the judge where to work; nothing open says that it ran.", said_by="both readers"),
    dict(what="Seeds of the first 3D experiment's stage R (real volumes)", why="Stage R was not run; its draws are seeded by CRC-32 values of texts.",
         said_by="by_texts"),
]

RESOLVED = [
    "by_texts heard of the eyes 2013 and 2014 (E33's log: '2001 to 2014 ... are in use') and found no user: by_code found them in the "
    "check of the research report (octa/research/_scripts/check/chk_json_fix.py, line 146); they are in the entry '2001 to 2014'.",
    "by_code heard that panel 4 showed ten seeds that docs/validation.md does not name: both readers found them in the panel's answer keys.",
    "by_texts could not say which are 'the 120 eyes of the calibration' beyond 1001 to 1060 and 45234: by_code read the second 60 from the "
    "rows of the calibration's records (entry of the second calibration set); no document lists them.",
]
