# Register of seeds

A register of every seed, or range of seeds, that was used, shown, reserved or proposed in this project, as far as the files that were open to the sweep say it, made from the lists of two readers (one by the texts, one by the code and the records), with the sources of their entries held against the files, a hunt for what both missed, and ranges that are free. IT IS NOT a proof that a number outside it is unused: closed folders were not searched, most work folders of the scratch space were searched by the names of their files alone, and a seed that somebody typed at a prompt and wrote nowhere is not in it.

Written 2026-12-06T08:06:48Z (UTC) from two lists: 132 entries by the texts and 124 by the code and the records. It holds 186 entries with 763 sources (123 of eyes, 31 of scans, 3 of tube fields, 9 of trainings, 20 of draws); 8 things of the lists were corrected or struck, and the hunt found 17 entries that neither list had and added to 4 others. The whole register, with every source, note and exact run of numbers, is `register.json`; this page is made of it by `build_register.py`.

## In short

- SPENT: the eyes 6007 and 6008, the test eyes of 3D-1. Both seeds had been used before 3D-1 as well: in the pilot's 2D training sets, as shaping eyes of the prototypes of rounds 2 and 3, as reference networks of the port; the fundus eye of seed 6007 was a tile of blind panel 4.
- NEARLY EVERY BLOCK FROM 6001 TO 7124 IS USED: 6001 to 6032, 6101 to 6104, 6201, 6202, 6301 to 6324, 6401 to 6424, 6501 to 6524, 6701, 6702, 6801 to 6804, 6901 to 6916, 6921 to 6936, 7113 to 7124 grown; 7001 to 7020 anatomy drawn (7008, 7009 grown); 7101 to 7112 and 'seeds from 6201 up' set aside in writing.
- THE PROPOSALS ARE NOT CLEAN. Of 6201 to 6208, the eyes 6201 and 6202 were built. The ranges 8101 to 8452 of two designs overlap each other (8101 to 8108 train in both; 8201 to 8204 are development eyes in one and test eyes in the other), and beside them lie 8000 to 8099 (field numbers of a test), 8141 and 8272 (calibration eyes) and 8501 to 8524 (keys of capillary beds).
- RESERVED BUT NOT UNTOUCHED: 9000 to 9023 are kept for the fit and the calibration of the instrument; 9001 to 9004 were grown and rendered on 3 December to fit the prototype renderer of round 2.
- BELOW 4001 NOTHING IS FREE: the anatomy of every seed from 0 to 4000 was drawn for statistics, and hundreds were grown (1 to 208, 101 to 108, 2001 to 2014, 3001 to 3024, the thirty seeds, the panels' seeds).
- SCATTERED ABOVE: 5001 to 5040, the 60 seeds of the second calibration set between 5319 and 95847, 10000 to 10299, 30000 to 30599, 40000 to 40399, and single seeds of panels up to 15485863.
- THE SAME DIGITS, OTHER MEANINGS: 7001 to 7009 and 7101 to 7103 are stream numbers; 7001 to 7006 tube fields of 3D-1; 7001 to 7004 scenes of straight lumens of another experiment; 7001 to 7020 eye seeds; 10301 to 10500 real eyes of OCTA-500.
- SCAN SEEDS IN USE: 100 e + q (600100 to 600805, 700100 to 700605, 200100), 10 x seed + a (60010 to 60323, 63010 to 63244, 65010 to 65244, 75010 to 75244), 4101 + i with raised seeds to 4726, 4001 to 4003, 5000 to 5399, 6401 to 6424, 7001 to 7004 and small ones.
- TRAINING SEEDS: 0, 1, 2 trained (3D-1 and the 2D work); 3 and 4 reserved by 3D-1 and never trained; 100 to 102 few-label runs of the 2D harness; 10 to 17 proposed and unused.
- FREE: test eyes 444001 to 444100, development eyes 385001 to 385100, training eyes 558001 to 558200, tube fields 366001 to 366050, scan seeds 100 e + q of these fields (last section).

## How to read the tables

- One row is one entry: numbers, kind and use. A number can stand in several rows and in several tables.
- The third column begins with what the entry means for a new test: **SPENT** (scored as a test eye), **seen** (grown, looked at, or used in a way that rules it out), **held in a test** of the package, **reserved**, **proposed only**, or **may be used again** (a training or draw seed; say so in the new text). A number has the strongest of its rows.
- 'seen' is used with caution: it also stands for an anatomy that was drawn without growing the eye, for a seed that keyed a capillary generator on the trees of another eye, and for a seed of a published example command.
- A source is a path from the repository or from the scratch space, and a line; a path without a line is the name of a file or folder. `register.json` has the words of every line.

## Seeds of eyes (123)

The seed of a grown eye, of an anatomy that was drawn, or of a capillary generator.

| id | numbers | what was done | use | one source |
|---|---|---|---|---|
| E001 | 0, 3, 5, 7 | seen: grown | port merge: the smallest real runs of octa_dataset | merge_port/contact.json:298 |
| E002 | 0, 1, 11, 2^63 + 1, 2^64 + 1, 10^30, 10^4299 | held in a test: held in a test of the package | the package's tests of tissue.py | repository: CLAUDE.md:132 |
| E003 | 0 to 17, 2^63, 10^30 | held in a test: grown; held in a test of the package | the package's tests of the engine and of the layers | repository: tests/test_retina_engine.py:71 |
| E004 | 0 to 99 | seen: anatomy drawn, not grown | capillary specification 3: statistics of the layer model | octa/design/v3/capillaries_spec_v3.md:1026 |
| E005 | 0 to 99; 0 to 9; 3; 0, 1; 5, 6 | seen: published as an example of a command (not known to have been run) | the package's documents: examples of octa_dataset | repository: CLAUDE.md:51 |
| E006 | 0 to 9; 0 to 199 | held in a test: held in a test of the package | instrument tests: eye numbers of tests/test_octa_dataset.py | repository: tests/test_octa_dataset.py:224 |
| E007 | 0 to 219 | seen: anatomy drawn, not grown | design stage: the growth design's population numbers | octa/design/growth/work/measured_table.md:14 |
| E008 | 0 to 299 | seen: anatomy drawn, not grown; used for development or validation | capillary specification 3 and the package's documents: the avascular zone of the layer model over 300 eyes that are not grown | octa/design/v3/capillaries_spec_v3.md:1041 |
| E009 | 0 to 999 | held in a test: anatomy drawn, not grown; held in a test of the package; published | the layer model: the ranges of its 18 traits over 1,000 eyes | repository: docs/model.md:1506 |
| E010 | 0 to 1999 | seen: anatomy drawn, not grown; used for development or validation | port merge, scouts: which named fields can be built | merge_port/contact.json:284 |
| E011 | 0, 7, 101 to 108, 2001 to 2012 | seen: grown; looked at; used for development or validation | E28, the bounded variant of the engine's closing stage: judging eyes | octa/macula/bounded/build/bounded_answer.md:8 |
| E012 | 0 to 2999 | seen: anatomy drawn, not grown; used for development or validation; published | the package's documents: statistics over the anatomy of 3,000 seeds | repository: docs/model.md:224 |
| E013 | 0, 11, 68, 103, 204, 2001, 6001 to 6008, 7008, 7009 | seen: grown; looked at; used for development or validation | E21, the check of the engine study: eighteen eyes, pinned engine against the patched copy | octa/macula/engine_verify/engine_verify.md:142 |
| E014 | 0 to 19, 68, 103, 204, 2001 to 2012, 30086 | seen: grown | the review of the command vessel_dataset (task 25) | review_dataset/geometry/edge/coarse_a/eye_0 |
| E015 | 0, 15, 40, 107, 123456, 4294967295 | seen: grown; used for development or validation | six seeds checked step by step (docs/validation.md section 3.4) | repository: docs/validation.md:825 |
| E016 | 0 to 3, 5, 7, 8, 11, 13, 15, 40, 41, 77, 97, 202, 909, 2718, 4242, 123456, 2147483647, 4294967295 | seen: grown; used for development or validation | the port of the round 4 engine into the package: its check eyes | integration/engine4_port/runs/twelve/model_spec_seed40.yaml |
| E017 | 15, 123456, 11, 202, 909, 4242, 101 to 108, 0, 41, 42, 97, 2718, 4096, 31415, 65536, 271828, 999983, 20261128 … | seen: grown; used for development or validation; published | validation of the fundus eyes: robustness of the default model | repository: docs/validation.md:805 |
| E018 | 1 to 6 | seen: grown; used for development or validation | design stage: anatomy judge of the capillary designs | octa/design/judging/anatomy.md:19 |
| E019 | 1 to 8 | seen: grown; used for development or validation | validation of the fundus eyes: scorecards over other seeds | repository: docs/validation.md:994 |
| E020 | 1 to 9 | held in a test: grown; held in a test of the package | the package's tests of retina/dataset.py | repository: tests/test_retina_dataset.py:46 |
| E021 | 1 to 40 (coarse plexus); 15, 40 (defaults) | held in a test: grown (the first steps only); held in a test of the package | the package's tests of the component: 'the default model takes its first steps whatever the seed' | repository: tests/test_vasculature_component.py:1190 |
| E022 | 1 to 40, 77 | seen: published as an example of a command (not known to have been run) | the package's documents: an example of vessel_dataset | repository: README.rst:142 |
| E023 | 1 to 7, 101, 102 | held in a test: grown; held in a test of the package | eyes of the tests of the validation commands | repository: tests/test_vnv_pictures.py:139 |
| E024 | 1 to 200 | seen: tissue laid (grown to the end: not said); used for development or validation; published | sites and demand of the nerve head in 187 further eyes | repository: docs/model.md:274 |
| E025 | 1 to 208 | seen: grown | design stage: the mesh design's statistic of the avascular zone | octa/design/mesh/design.md:158 |
| E026 | 1 to 1000 | seen: anatomy drawn, not grown | design stage: the units design's statistics of the avascular zone | octa/design/units/measured.json:363 |
| E027 | 1 to 4000 | seen: anatomy drawn, not grown | design stage: the mesh design's trait population | octa/design/mesh/design.md:158 |
| E028 | 1 to 4000 | seen: anatomy drawn, not grown | the OCTA research report (task 26): traits of a population | octa/research/_scripts/check/chk_population.py:10 |
| E029 | 1, 2, 3, 6001 | seen: grown; looked at; published | the deck for the owner (slides eyes, field, depth, voxels, signal, physics) | deck_brief/project/slides/eyes.html:18 |
| E030 | 1 to 5, 8, 11, 64, 77, 202, 909, 2718, 4242, 31337, 123456 | seen: grown; looked at | the fundus tournament before panel 1: seeds on which the candidates were developed | tournament/accretion/out/r12/seed77_card.json |
| E031 | 2, 3, 5, 23, 57, 100 to 159, 2001 | held in a test: anatomy drawn, not grown; held in a test of the package | eyes of the tests of the layer model | repository: tests/test_retina_layers.py:48 |
| E032 | 5, 12 | held in a test: grown; held in a test of the package | further eyes of the engine tests | repository: tests/test_retina_engine.py:340 |
| E033 | 5, 50, 100000 | held in a test: held in a test of the package | instrument tests: octa_dataset (T-DS2) | octa/design/instrument_v3/instrument_spec_v3.md:4424 |
| E034 | panel 1: 11, 202, 909, 4242 (and 123456 for the legacy model); panel 2: 5, 808, 1234, 2718, 31415; panel 3: 7, 4096 … | seen: grown; looked at; used for development or validation; published | validation of the fundus eyes: blind panels 1, 2 and 3 | repository: docs/validation.md:1629 |
| E035 | 7, 42, 909, 2024, 123456, 31, 77, 5150 (calibration); 11, 202, 909, 4242 (held out) | seen: grown; used for development or validation | the earlier model (changelog): calibration and held-out seeds | repository: CHANGELOG.rst:1611 |
| E036 | 11 | seen: grown; looked at; used for development or validation; held in a test of the package; published | the package's tests and figures | repository: CLAUDE.md:132 |
| E037 | 11, 12, 13 | held in a test: grown; held in a test of the package | grown eyes of tests/test_retina_wiring.py | wt/merge_port/tests/test_retina_wiring.py:39 |
| E038 | 11 to 15 | seen: grown; used for development or validation | design stage: the mesh design's own measurements | octa/design/mesh/design.md:158 |
| E039 | 11 to 18 | seen: grown; used for development or validation | E29, the port: coordinator's check of work package D | octa/tools/wf/RUNS.md:710 |
| E040 | 11, 57, 2001 | seen: grown; used for development or validation | truth volume in the package: the review of its use | truth_volume/review_use.json:31 |
| E041 | 11, 103, 2001, 2002 | seen: grown; used for development or validation | E18, the instrument core: the last check ('no existing output changed') | octa/design/instrument_v3/LAST_CHECK_RESULT.md:78 |
| E042 | 2001 to 2004; 11, 12 | seen: published as an example of a command (not known to have been run) | the merge tree's documents: examples of vnv_capillary_report | wt/merge_port/docs/validation.md:2661 |
| E043 | 11, 202, 909, 4242 | seen: grown; looked at; used for development or validation; published | default seeds of vnv_contact_sheet; the eyes of the contact sheet figure; shown in blind panel 1 | repository: src/vivarium_eye_vessels/vnv/contact_sheet.py:45 |
| E044 | 11, 31, 77, 202, 909, 4242 | seen: grown; looked at; used for development or validation; published | six eyes on which the plan of the nerve head and the template were set | repository: docs/model.md:547 |
| E045 | 11, 15, 202, 909, 4242, 123456 | seen: grown; used for development or validation; published | six finished eyes measured for docs/model.md sections 4.3 and 4.8 | repository: docs/model.md:336 |
| E046 | 123456, 11, 202, 909, 4242, 15, 103, 8675309 | seen: grown; looked at; used for development or validation; published | validation of the fundus eyes: eight eyes drawn in the 15 frames (the observation model) | repository: docs/validation.md:443 |
| E047 | 12 | seen: grown; looked at; held in a test of the package | the port (E29): tests of the capillary model; first picture of a package field | wt/merge_port/docs/model.md:2738 |
| E048 | 21 to 25 | seen: published as an example of a command (not known to have been run) | the package's documents: an example of vnv_blind_panel | repository: docs/validation.md:2176 |
| E049 | 41, 97, 124, 211, 733, 30086, 31337 | seen: grown | single eyes of the final review and of the refinement rounds of the fundus engine | kept_records/final_review/engine/cli30086 |
| E050 | 57, 2001 | seen: grown; looked at; used for development or validation | design stage of the capillary model and of the instrument (E-numbers of 2 and 3 December) | octa/design/judging/anatomy.md:12 |
| E051 | 57, 2001 | seen: grown; looked at | port merge, first contact of the instrument with eyes of the model | merge_port/contact.json:414 |
| E052 | 57, 2001 | held in a test: held in a test of the package | the package's tests: cached networks of earlier generators | repository: tests/octa_helpers.py:426 |
| E053 | 57, 2001, 6001 to 6008 | seen: grown; looked at | E15, why real capillary beds look open and rendered ones closed | octa/continuity/real/report.md:86 |
| E054 | 68, 204 | held in a test: grown; held in a test of the package | the package's tests of the engine: shared-edge eyes | repository: tests/test_retina_engine.py:67 |
| E055 | 86, 123456 | seen: grown; used for development or validation; published | two eyes of the rounding trial of the vessel geometry | repository: docs/model.md:676 |
| E056 | 101 to 108 | seen: grown; looked at; used for development or validation | E21 engine study and its check; E28 bounded stage and its checkers: the package's report | octa/macula/engine/engine_answer.md:44 |
| E057 | 101 to 108 | seen: grown; looked at; used for development or validation; published | the package's report (fundus eyes) | repository: docs/validation.md:873 |
| E058 | 414, 2003 | seen: grown; used for development or validation | E29, the port: the last check ('no existing output changed') | last_check_port/scripts/outputs.sh:34 |
| E059 | 919, 5387, 86249, 7927, 104743 (family v3b_g3); 1319, 6143, 99991, 7907, 15485863 (family supply_g3) | seen: grown; looked at; used for development or validation | validation of the fundus eyes: blind panel 4, the two other families | repository: docs/validation.md:1910 |
| E060 | 1000 to 1023; 7000 to 7011 | held in a test: held in a test of the package | the merge tree's tests of the capillary beds (tests/test_retina_beds.py) | wt/merge_port/tests/test_retina_beds.py:4960 |
| E061 | 1001 to 1060 | seen: grown; looked at; used for development or validation | validation of the fundus eyes: calibration of the caliber trait | repository: docs/validation.md:1229 |
| E062 | 1013, 2237, 4099, 6007, 65539 (black and white); 31339, 161807, 271829 (arteries and veins) | seen: grown; looked at; used for development or validation | validation of the fundus eyes: blind panel 4, the engine of this package | repository: docs/validation.md:1632 |
| E063 | 2001 | seen: grown; looked at | 3D-2 options: what the package can supply (runs A to E) | three_d/exp2_options/package/what_it_can_supply.md:45 |
| E064 | 2001 | seen: grown; looked at | pictures for the owner (4 to 6 December) | octa/tools/wf/RUNS.md:344 |
| E065 | 2001 to 2008 | seen: grown; looked at; used for development or validation; published | the port (E29): the report of the capillary model of the package | wt/merge_port/docs/validation.md:1618 |
| E066 | 2001, 2005, 2009 | seen: grown; used for development or validation; published | fields of a vessel data set measured for docs/model.md section 9 | repository: docs/model.md:1057 |
| E067 | 2001 to 2012 | seen: grown; published | the package's data set command (fundus graphs and masks) | repository: src/vivarium_eye_vessels/retina/dataset.py:96 |
| E068 | 2001 to 2014 | seen: grown; used for development or validation | OCTA research stage (2 December): what the package draws in a field | octa/tools/wf/from_session/octa-data-and-code-wf_511ed3cf-40d.js:48 |
| E069 | 2003 | seen: grown; looked at; used for development or validation | design stage: stand-in networks of the instrument designs; mesh design | octa/design/judging/panel.md:33 |
| E070 | 3001 to 3006 | seen: grown; looked at; used for development or validation | E28, the bounded variant: the two independent checkers | octa/macula/bounded/verify_counts/verify_counts.md:787 |
| E071 | 3001 to 3006 | seen: grown; used for development or validation | design stage: capillary specification 2, its attack and its answers | octa/design/judging/spec_attack.md:21 |
| E072 | 3001 to 3024 | seen: grown; used for development or validation | the OCTA research report (task 26): further eyes of its check | octa/research/_scripts/check/chk_average_eye.py:1 |
| E073 | 3011, 4242 | seen: grown; used for development or validation | design stage: engineering judge of the capillary designs; capillary specification 2 | octa/design/judging/engineering.md:17 |
| E074 | 4099, 6007, 271829 | seen: grown; looked at; used for development or validation; published | three eyes of the fourth blind panel on which the rules of the observation model were read back | repository: docs/validation.md:412 |
| E075 | 5001 to 5016 | seen: grown | design stage: answers to the attack on capillary specification 2 | octa/design/judging/spec_answers_log.md:194 |
| E076 | 5001 to 5040 | seen: anatomy drawn, not grown | design stage: capillary specification 2, experiment E7 on the layer models | octa/design/judging/spec_log.md:101 |
| E077 | 5001 to 5040 | held in a test: anatomy drawn, not grown; held in a test of the package | the layer model: the mean eye against the measured one | repository: docs/model.md:1403 |
| E078 | 60 seeds between 5001 and 99999: 5319, 5527, 8141, 8272, 9647, 12768, 14008, 17859, 18916, 21465, 22607, 22663 … | seen: grown; looked at; used for development or validation | the second calibration set of 60 eyes of docs/validation.md section 3.7 ('seeds that had not been used before') | closing/work/scripts/reread_calibration.py:100 |
| E079 | 6001 | seen: grown; looked at; published | pictures for the owner and the deck (3 to 6 December) | octa/tools/wf/RUNS.md:166 |
| E080 | 6001 to 6004 | seen: grown; looked at; used for development or validation | E21, the trees near the macula (harness, two designs, their judge); E23, the forms of the instrument (content runs) | octa/macula/dissolve/design.md:4 |
| E081 | 6001 to 6005 | seen: grown; looked at; trained on | 3D-1: training eyes | three_d/exp1/protocol/protocol.md:75 |
| E082 | 6001 to 6008 | seen: grown; used for development or validation | 3D-1, stage S: the eight prototype eyes (not the package's eyes) | three_d/exp1/protocol/protocol.md:37 |
| E083 | 6001 to 6008 | seen: grown; looked at; used for development or validation | rounds 2 and 3 of the capillary prototypes; E15, E17, E21, E23, E28, E36; the port's checkpoint | octa/round2/judging/anatomy/report.md:4 |
| E084 | 6001 to 6008 | reserved: reserved | the port's merge into the development branch (decision D4 of its task) | octa/tools/wf/merge-port-into-development.go.js:52 |
| E085 | 6001 to 6008 | held in a test: grown; used for development or validation; held in a test of the package | the reference networks of the capillary port, held in tests of the merge tree (3 mm at the fovea of 6001 to 6008, 6 mm of 6001) | wt/merge_port/tests/reference/sources.py:110 |
| E086 | 6001 to 6032 | seen: grown; looked at; trained on; used for development or validation | pilot of the pre-training test (night of 3 December; E16) | octa/pilot/sets.md:63 |
| E087 | 6001 to 6008, 6101 to 6104, 6701, 6702, 6801 to 6804 | seen: grown; used for development or validation | E32, the mended nerve-fibre bed: its judge's eighteen eyes | octa/tools/wf/round3-nfl-mend.js:126 |
| E088 | 6005 | seen: grown; looked at | E36 and E37: pictures for the owner | octa/tools/wf/RUNS.md:1137 |
| E089 | 6006 | seen: grown; used for development or validation | 3D-1: threshold eye | three_d/exp1/protocol/protocol.md:76 |
| E090 | 6007, 6008 | SPENT: grown; looked at; scored as a test eye | 3D-1: test eyes | three_d/exp1/protocol/protocol.md:77 |
| E091 | 6007, 6008 | proposed only: proposed | 3D-2 options: what the designs do with the spent test eyes of 3D-1 | three_d/exp2_options/design_smallest/design.md:66 |
| E092 | 6101 to 6104 | seen: grown; used for development or validation | round 2 anatomy judge; E21 dissolve, branches and their judge; round 3 pattern | octa/round2/judging/anatomy/report.md:100 |
| E093 | 6201 and up (the upper end is not written) | reserved: reserved | round 2 judging: seeds for the tiles of its panels | octa/tools/wf/judge-round2-part2.js:285 |
| E094 | 6201 to 6208 | proposed only: proposed | 3D-2 options, design 'the smallest change': eight new prototype eyes as the test | three_d/exp2_options/design_smallest/design.md:67 |
| E095 | 6201, 6202, 6301, 6302 | seen: grown; used for development or validation | round 3 pattern (E20): further eyes of its builders | octa/design/v3/capillaries_spec_v3.md:5799 |
| E096 | 6301 to 6324 | seen: grown; trained on; used for development or validation | round 2 training sets ('r2_*' and the grader's 'g1*' sets): E19, E24, E27, E27b, E27c, E27d, E35 | octa/round2/judging/sets/README.md:101 |
| E097 | 6401 to 6424 | seen: grown; looked at | E17, thin twigs in the picture: the panel | octa/twigs/log.md:198 |
| E098 | 6501 to 6524 | seen: grown; looked at; trained on; used for development or validation | E33, does the sunburst matter for pre-training (transfer by trees) | octa/macula/transfer_by_trees/build/addendum.md:43 |
| E099 | 6701, 6702 | seen: grown; used for development or validation | round 3 (E20, E25, E32) judges; E36 and E37 judges; the count on 22 eyes | octa/tools/wf/RUNS.md:744 |
| E100 | 6801 to 6804 | seen: grown; looked at; used for development or validation | E32, E36, E37 judges and checkers | octa/tools/wf/RUNS.md:930 |
| E101 | 6901 to 6916 | seen: grown; looked at; used for development or validation | E36, the pattern's dead patches: builder | octa/tools/wf/RUNS.md:978 |
| E102 | 6921 to 6936 | seen: grown; used for development or validation | E36 judge; E37 judge and checkers; the count on 22 eyes | octa/tools/wf/RUNS.md:980 |
| E103 | 7001 to 7020 | seen: anatomy drawn, not grown | E21, the check of the engine study: scan of the planned zone | octa/macula/engine_verify/log.md:35 |
| E104 | 7101 to 7112 | reserved: reserved | E37: eyes set aside for a second judge | octa/tools/wf/RUNS.md:1386 |
| E105 | 7113 to 7124 | seen: grown; used for development or validation | E37, the two mends of the pattern together: judge and checkers | octa/tools/wf/RUNS.md:1377 |
| E106 | 7501 to 7524 | seen: used as the key of a capillary generator on the trees of other eyes (no eye of the seed grown); trained on | E33, transfer by trees: the verifier's null set | octa/macula/transfer_by_trees/verify/log.md:267 |
| E107 | 8101 to 8108 | proposed only: proposed | 3D-2 options, design 'question first' | three_d/exp2_options/design_question/design.md:44 |
| E108 | 8101 to 8130 | proposed only: proposed | 3D-2 options, design 'on the package's own eyes' | three_d/exp2_options/design_package/design.md:39 |
| E109 | 8111, 8112 | proposed only: proposed | 3D-2 options, design 'question first' | three_d/exp2_options/design_question/design.md:45 |
| E110 | 8121 to 8124 | proposed only: proposed | 3D-2 options, design 'question first' | three_d/exp2_options/design_question/design.md:46 |
| E111 | 8201 to 8204 | proposed only: proposed | 3D-2 options, design 'on the package's own eyes' | three_d/exp2_options/design_package/design.md:41 |
| E112 | 8201 to 8224 | proposed only: proposed | 3D-2 options, design 'question first' | three_d/exp2_options/design_question/design.md:47 |
| E113 | 8301 to 8312 | proposed only: proposed | 3D-2 options, design 'on the package's own eyes' | three_d/exp2_options/design_package/design.md:42 |
| E114 | 8501 to 8524 | seen: used as the key of a capillary generator on the trees of other eyes (no eye of the seed grown); a build begun, not trained | E33, transfer by trees: the verifier's second null draw | octa/macula/transfer_by_trees/verify/log.md:277 |
| E115 | 9000 to 9023 | reserved: reserved | instrument: fit eyes and calibration eyes (packages 9 and 8c; not built) | octa/design/instrument_v3/instrument_spec_v3.md:2384 |
| E116 | 9000 to 9023 | held in a test: held in a test of the package | the eyes of a calibration record in the tests of octa_dataset (labels.CALIBRATIONS is empty in the package) | repository: tests/test_octa_dataset.py:1889 |
| E117 | 9001 to 9004 | seen: grown; looked at; used for development or validation | round 2 renderer (E16): calibration eyes of the prototype renderer, 3 December | octa/round2/judging/render/LOG.md:146 |
| E118 | 10000 to 10299 | seen: anatomy drawn, not grown; used for development or validation | round 1: anatomy of 300 seeds for the zone of the layer model | octa/design/judging/answer_work/x6_zone.py:69 |
| E119 | 30000 to 30599; 40000 to 40399 | seen: grown; used for development or validation; published | the engine: two screens of 1,000 seeds for shared edges | repository: docs/model.md:514 |
| E120 | 31337 | seen: grown; used for development or validation | the port (E29): determinism between numerical environments | wt/merge_port/docs/model.md:2879 |
| E121 | 45234 | seen: grown; used for development or validation | the engine: shared edges | repository: docs/model.md:520 |
| E122 | 123456 | seen: grown; looked at; used for development or validation; published | the package's default eye | repository: src/vivarium_eye_vessels/model_specifications/model_spec.yaml:25 |
| E123 | 2^53 + 1, 10^30, 10^31 + 1, 10^218, 10^227, 10^400 | held in a test: held in a test of the package | long seeds of the tests of the Vivarium component | repository: tests/test_vasculature_component.py:500 |

## Seeds of scans (31)

The seed of an acquisition of the instrument or of the noise of a prototype renderer.

| id | numbers | what was done | use | one source |
|---|---|---|---|---|
| S001 | 0, 1, 3, 7 | held in a test: held in a test of the package; published | scan seeds named in the texts of the instrument | repository: src/vivarium_eye_vessels/octa/randomise.py:10 |
| S002 | 0 to 29; 100 to 115 | seen: used; used for development or validation | design stage: the instrument prototypes and their engineering judge | octa/design/physics/proto/motion_lines.py:25 |
| S003 | 1 to 4; 1 to 8; 0 to 39; 0 to 199; 5, 6; 2^64 + 5 | held in a test: held in a test of the package | scan seeds of tests/test_octa_acquire.py | repository: tests/test_octa_acquire.py:4727 |
| S004 | 7, 70, 238; 0 to 299 | held in a test: held in a test of the package | instrument tests: the plan of the motion of a seed | repository: tests/test_octa_motion.py:121 |
| S005 | 0 to 399 | seen: used | truth volume in the package: the review of its use | truth_volume/review_use.json:181 |
| S006 | 0 to 1999; 2001; 2^64 + 5 | held in a test: held in a test of the package | instrument tests: rates of the randomiser (T-D4) | octa/design/instrument_v3/instrument_spec_v3.md:4380 |
| S007 | 0 to 21; 2026 | held in a test: held in a test of the package | scan seeds of tests/test_octa_labels.py | repository: tests/test_octa_labels.py:580 |
| S008 | 1 | seen: used; looked at; published | port merge and the deck: scan seed of the first pictures | octa/tools/wf/RUNS.md:4767 |
| S009 | 1, 2 | seen: used; used for development or validation | 3D-1: checks of the truth against the 2D labels, and three_d/judge/check_stack.py | three_d/exp1/truth/README.md:211 |
| S010 | 1, 2 | seen: used; looked at | E15, E16, E21, E23: noise seeds of the prototype renderers | octa/continuity/real/report.md:86 |
| S011 | 1, 2, 3 | seen: used; used for development or validation | design stage: judges of the instrument designs | octa/design/judging_instrument/measure.md:153 |
| S012 | 1 to 5; 11, 12; 101 | seen: used; used for development or validation | E15 and E23: noise seeds beyond 1 and 2 | octa/continuity/model/model_answer.md:493 |
| S013 | 1 to 200; 1 to 12 | seen: used; used for development or validation; published | instrument: documented counts and tests on stand-in networks | repository: docs/model.md:3414 |
| S014 | 7, 8 | seen: used; used for development or validation | design stage: engineering judge of the instrument designs | octa/design/judging_instrument/engineering.md:80 |
| S015 | 100 n + i: 101, 102, 103 (Triton) and 201, 202, 203 (Zeiss) | seen: used | design stage: blind panel of the capillary designs (AI vision models as judges) | octa/design/judging/panel_work/LOG.md:121 |
| S016 | 779, 319 | held in a test: held in a test of the package | instrument tests: the scan of a seed | octa/design/instrument_v3/instrument_spec_v3.md:2780 |
| S017 | 2026 to 2031; 3001 to 3004 | seen: used | truth-volume specification: the blink and the label 'shown' | three_d/spec_truth/attack_build/blink.py:46 |
| S018 | 4001 to 4003 | seen: used | truth-volume specification: where the flow factor is 0 (record flow_factor_zero.json) | three_d/spec_truth/fix/flow_factor_zero.json:11 |
| S019 | 4101 + i for tile i in 0..47, raised by 100 for each rendering that was refused: 4101 to 4148; 4207; 4225, 4226 … | seen: used; looked at | design stage: blind panel of the instrument designs (AI vision models as judges) | octa/design/judging_instrument/panel_work/LOG.md:96 |
| S020 | 5000 to 5399 | seen: used | truth-volume specification: where the flow factor is 0 in drawn scans | three_d/spec_truth/truth_volume_spec.md:509 |
| S021 | 6401 to 6424 | seen: used | E17, thin twigs in the picture: the panel | octa/twigs/log.md:635 |
| S022 | 7001 to 7004 | seen: used; looked at | E17, thin twigs in the picture: the verifier's synthetic lumens | octa/twigs/verify/code/synth_lumens.py:216 |
| S023 | 10 x seed + a for seed in 6001..6032, a in 0..3 (60010 to 60323; 128 numbers) | seen: used; looked at | pilot of the pre-training test: acquisition seeds | octa/pilot/sets.md:464 |
| S024 | 10 x seed + a for seed in 6301..6324, a in 0..4 (63010 to 63244; 96 numbers) | seen: used | round 2 training sets: noise seeds | octa/round2/judging/sets/README.md:107 |
| S025 | 10 x seed + a for seed in 6501..6524, a in 0..4 (65010 to 65244; 96 numbers) | seen: used | E33, transfer by trees: noise seeds | octa/macula/transfer_by_trees/build/addendum.md:44 |
| S026 | 10 x n + a for n in 7501..7524, a in 0..4 (75010 to 75244; 96 numbers) | seen: used; looked at; trained on; used for development or validation | E33, transfer by trees: noise seeds of the verifier's null set | octa/macula/transfer_by_trees/verify/work/null2/work/records/U/render_units_all_e7501.json:22 |
| S027 | 200100 | seen: used | 3D-2 options: what the package can supply (run B) | three_d/exp2_options/package/contact_b.json:50 |
| S028 | 100 e + q for e in 6001..6008, q in 0..5 (600100 to 600805; 48 numbers) | seen: used | 3D-1: scan seeds of the eyes | three_d/exp1/protocol/protocol.md:97 |
| S029 | 100 e + q for e in 6201..6208, q in 0..5 (620100 to 620805; 48 numbers) | proposed only: proposed | 3D-2 options, design 'the smallest change' | three_d/exp2_options/design_smallest/design.md:67 |
| S030 | 100 e + q for e in 7001..7006, q in 0..5 (700100 to 700605; 36 numbers) | seen: used; used for development or validation | 3D-1: scan seeds of the tube fields | three_d/exp1/report/report.md:2295 |
| S031 | 100 e + q for the fields 8101 to 8452 of the design 'on the package's own eyes' (810100 to 845202) | proposed only: proposed | second 3D experiment, design 'package': scan seeds | three_d/exp2_options/design_package/write_result.py:198 |

## Tube fields (3)

The number of a field of random tubes.

| id | numbers | what was done | use | one source |
|---|---|---|---|---|
| F001 | 7001 to 7005 | seen: made; looked at; trained on | 3D-1: tube fields that train arm N | three_d/exp1/protocol/protocol.md:80 |
| F002 | 7006 | seen: made; looked at; used for development or validation | 3D-1: threshold tube field of arm N | three_d/exp1/protocol/protocol.md:112 |
| F003 | 8401 to 8430; 8451, 8452 | proposed only: proposed | 3D-2 options, design 'on the package's own eyes' | three_d/exp2_options/design_package/design.md:40 |

## Seeds of trainings (9)

The seed of a network's first weights and of its draws of windows.

| id | numbers | what was done | use | one source |
|---|---|---|---|---|
| T001 | 0, 1 | may be used again: used; trained on | E19, E27c, E35: training seeds of the 2D experiments | octa/tools/wf/RUNS.md:2043 |
| T002 | 0, 1, 2 | may be used again: used; trained on | 3D-1: training seeds (they set Python, NumPy and PyTorch; windows from default_rng([arm, seed]), [arm, seed, 4000], [arm, seed … | three_d/exp1/protocol/protocol.md:631 |
| T003 | 0, 1, 2 | may be used again: used; trained on | E19, E24, E33: training seeds of the 2D harness | octa/macula/transfer_by_trees/build/addendum.md:112 |
| T004 | 0, 1, 2 | may be used again: used; trained on; used for development or validation | pilot of the pre-training test: training seeds | octa/pilot/runs_log.md:23 |
| T005 | 0 to 4 | proposed only: proposed | 3D-2 options, design 'on the package's own eyes' | three_d/exp2_options/design_package/design.md:54 |
| T006 | 3, 4 | reserved: reserved | 3D-1: training seeds 3 and 4 of the second try | three_d/exp1/protocol/protocol.md:1228 |
| T007 | 10 to 14 | proposed only: proposed | 3D-2 options: new training seeds, so that no run repeats one whose pilot scores are known | three_d/exp2_options/design_smallest/design.md:91 |
| T008 | 10 to 17 | proposed only: proposed | 3D-2 options, design 'question first' | three_d/exp2_options/design_question/design.md:57 |
| T009 | 100 + draw: 100, 101, 102 | may be used again: used; trained on | the 2D harness (protocol, section on seeds): few-label runs of E27 and the tests that followed | octa/round2/judging/transfer/out/state_before/protocol.md:174 |

## Seeds of draws (20)

The seed of a random choice: a split, a panel's order, a sample, a made-up scene of a test.

| id | numbers | what was done | use | one source |
|---|---|---|---|---|
| D001 | draws 0 to 2 (E27, E27b, E27c); 0 to 5 (E35) | may be used again: used | E27, E27b, E27c, E27d, E35: the few-label test (2D) | octa/tools/wf/RUNS.md:122 |
| D002 | data set seed: 0 (default), 3, 5 | may be used again: used | the command octa_dataset | repository: src/vivarium_eye_vessels/octa/dataset.py:5097 |
| D003 | panel seed: 1 (example), 17 (example of the module text), 0 (default) | may be used again: used; published | the package's panel tool | repository: docs/validation.md:2176 |
| D004 | 2 | held in a test: used for development or validation; held in a test of the package; published | generator of the tests for the negative controls of structure.py | repository: docs/validation.md:774 |
| D005 | small seeds of synthetic pictures: 3 to 7; 20 + k; 100 + k to 900 + k in hundreds; 401 | may be used again: used; used for development or validation | scratch tests of measuring tools (E15, E17, E24) | octa/twigs/code/test_spokes.py:104 |
| D006 | 5 | may be used again: used | 3D-1: scratch truth, test of a thin tube | three_d/exp1/truth/README.md:107 |
| D007 | single numbers from 5 to 25, and [0, 99], [2, 5], [9, 7], [5, 11, q] | may be used again: used | 3D-1: tests of the volume maker and of the harness | three_d/exp1/volumes/test_checks.py:51 |
| D008 | 2026; 4052; 4242; 20261204; 31; 5; 77 | held in a test: held in a test of the package | the merge tree's tests of the capillary beds | wt/merge_port/tests/test_retina_beds.py:5351 |
| D009 | 31 (second word of the key [eye, 31]) | may be used again: used | 3D-1: the reader's attack on the truth (before any training) | three_d/exp1/protocol/protocol.md:1318 |
| D010 | 77; 1010 to 1012; 2020 to 2024; 2026; 5000 to 5004 | may be used again: used; used for development or validation | scratch checks of the capillary and instrument judges and of the continuity verification | octa/design/judging/answer_work/x2_deep_feed.py:56 |
| D011 | 99 | may be used again: used; trained on | 3D-1: draw of the fixed windows of the guard | three_d/exp1/protocol/protocol.md:652 |
| D012 | 100 + k for frame k in 0..14 (100 to 114) | may be used again: used; looked at | validation of the fundus eyes: the observation model's drawings of eight eyes | repository: docs/validation.md:444 |
| D013 | 7001 to 7004 | may be used again: used | E17, thin twigs in the picture: the verifier's synthetic lumens | octa/twigs/verify/code/synth_lumens.py:57 |
| D014 | 8000 to 8099 | may be used again: used; used for development or validation | 3D-1: field numbers of a test of the drawn numbers of a scan | three_d/exp1/volumes/test_volumes.py:361 |
| D015 | 12345 | may be used again: used; used for development or validation | scratch probes of the design stages | three_d/design_u/probe_volume.py:393 |
| D016 | 20261203 | may be used again: used; used for development or validation | design stage panels (3 December); engine check | octa/design/judging/panel_work/LOG.md:118 |
| D017 | 20261204 | may be used again: used | E35, the few-label test with a larger network | octa/tools/wf/RUNS.md:2043 |
| D018 | 20261205 | may be used again: used; used for development or validation | 3D-1: draws of probes, simulations and checks (the date of the day as a number) | three_d/exp1/protocol/protocol.md:732 |
| D019 | 20261205, 20261206 | may be used again: used | truth-volume specification: probes of the rule | three_d/spec_truth/design_rule.md:14 |
| D020 | 2026112901 | may be used again: used; used for development or validation | validation of the fundus eyes: the draw of the second calibration set | closing/work/scripts/reread_calibration.py:100 |

## Not seeds, but numbers that look like them

| numbers | what they are |
|---|---|
| 7001 to 7009 | stream numbers of the instrument's random numbers (randomise.STREAMS: plan, strips, speckle, tail, noise, texture, floaters, randomise, plateau). THE SAME DIGITS ARE SEEDS ELSEWHERE: tube fields 7001 to 7006 of 3D-1, the synthetic lumen scenes 7001 to 7004 of E17's verification, the eye seeds 7001 to 7020 of E21's check (7008 … |
| 7101 to 7103 | stream numbers of the command octa_dataset (DATASET_STREAMS: scan 7101, fixation 7102, side 7103). The eyes 7101 to 7112 were set aside and 7113 to 7124 grown in E37. |
| 1000 | acquire.CELL_KEY, added to the number of a depth cell in the key of its random numbers: a key, no seed |
| 0 to 46 | stream numbers of the tissue's randomness (tissue.STREAMS: 47 names numbered from 0) |
| 15793235383387715774, 7434755675892716031, 3926704849073358691, 15136095514296927893 and others of 20 digits | the 64-bit keys that tissue.seed_key makes of seeds (0, 1, 11, four long seeds; in the merge tree the key of eye 6001): hashes, no seeds |
| 10301 to 10500 | numbers of real eyes of OCTA-500 (3 mm: 10301 to 10440 training part of the 2D harness, 10441 to 10450 its validation part, 10451 to 10500 kept for the end; stage R of 3D-1 names 10301 to 10310 and 10311 to 10450): no seeds and no eyes of the model. They lie right above the eye seeds 10000 to 10299. |
| the words of keys: [e, q, family, stream] with family 0 to 3 and stream 0 to 4; [arm, seed] with arm … | keys of the generators of 3D-1 beside a seed: the numbers of a family, a stream, an arm and a number of steps are no seeds |
| 01 to 15; 1 to 55; 01 to 39; OCTAGON eye 0, 5, 11 | numbers of real pictures and regions: HRF photographs (frames 01_h to 15_h), the traced regions of Giarratano et al., the pictures of ROSE-1, single eyes of OCTAGON |
| 159, 47, and rows such as 102/81/108/100/159/95/90/203 | scores of the earlier model that the changelog and old commit messages write after the word 'seed': scores of a seed, no seeds |
| 7315828, 8894286 and other commit ids of digits alone | commit ids in the run notes, no seeds |
| 0, 1, 2, 3, 11, 77, 97, 101, 202, 1234, 4242, 20261203 | values of PYTHONHASHSEED of fresh processes that build a network twice to show that its bytes do not depend on the hash seed; they seed nothing of the model |
| 41011 to 41013, 41101 to 41124, 51001 to 51033, 52001 to 52012, 777 | stream numbers and a key of the capillary prototypes (design 'units', the round 3 pattern, the macula design 'branches', the nerve-fibre bed), which the package replaced by tissue.STREAMS; there a 'seed' is also the starting point of a growing capillary |
| 9000 in 'PLEX Elite 9000' | the name of a device, not the seed 9000 |
| 30334420 | the number of a figshare record (the raw research volume) |
| 2152, 0040, 2210, 1130 and the like in the names of pictures | times of day in the names of the pictures made for the owner (updates/deck_cover_2152.png is of 21:52), no seeds |
| 117,774; 130,672; 155,155 and other counts | counts of voxels, pieces and rows that texts write after the word 'eyes' or 'eye' ('the five training eyes (130,441 and 130,300 against 117,774)'): counts, no seeds |
| the CRC-32 of a text | seeds that no text writes as a number: the draws of real labelled images of the 2D harness ('name\|k=..\|draw=..') and the draws of stage R of 3D-1 ('3d1\|r1\|', '3d1\|k=..\|draw=..') |
| s21, s24 and the like at the end of the names of drawings | labeller seeds in the names of drawings of panel eyes (seed6007_02_h_s21.npz: eye 6007 in frame 02_h with the labeller seed 21): draw seeds of the observation model, no eyes |

## Heard of, not found

- The eyes, sets, draws and seeds of the few-label tests E27, E27b, E27c, E27d and E35 as their own records hold them: Their folders (octa/eval) are closed. Open texts give: round 2's and the grader's sets on the eyes 6301 to 6324; for E27d the set U of E33 (6501 to 6524), its null set (beds 7501 to 7524) and the earlier set (6301 to 6324); for E35 'U + null and random curves + a second draw (seed 20261204)', pre-training seeds 0 and 1, draws 0 to 5; the rule 'seed 100 + draw'.
- Training seeds 's3' and 's4' in the names of runs: No open folder has such a name: runs end in s0, s1, s2 (pilot, round 2, grader, E33, 3D-1). In 3D-1 the seeds 3 and 4 were reserved for step 11 and never trained.
- The test seeds of the recommended design for the second 3D experiment: None is named, by design: 'The test seeds are worked out from the digest of the fixed protocol' (three_d/exp2_options/memo/judgement.md, line 187). Nor does the design 'on the package's own eyes' name the seed of its long run.
- The eyes that the builders and judges of round 3 (E20, E25, E32, E36, E37) built, by their own records: octa/round3 is closed: every number of round 3 rests on the run notes, the workflow scripts, the capillary specification and, for 6201 and 6202, on names in the port's work folder.
- Tiles of round 2's panels on 'seeds from 6201 up': The task text of round 2's judging sets these seeds aside; no name and no text of octa/round2 shows a tile built on one.
- The 'scattered others' among four-digit eye seeds that E33's builder found in use: Not named in its log (octa/macula/transfer_by_trees/build/log.md, line 57); the single four-digit seeds that open files name are entries.
- The 'four other eyes' on which the twig anchor and the spread of couples were set before panel 4, the 'twelve eyes' of the comparison of processors, the 14 eyes 'of the default plexus' of the engine check's anatomy card, the '300 eyes that are not grown' of the attacker of capillary specification 2: Counts without numbers in the texts (docs/validation.md, line 1915; docs/model.md, line 1066; engine_verify.md, line 38; spec_attack.md, line 22); no script that names them was found.
- A second judge of E37 on the eyes 7101 to 7112: The run notes set the eyes aside and tell the judge where to work; nothing open says that it ran.
- Seeds of the first 3D experiment's stage R (real volumes): Stage R was not run; its draws are seeded by CRC-32 values of texts.

Heard of by one reader and found since:

- by_texts heard of the eyes 2013 and 2014 (E33's log: '2001 to 2014 ... are in use') and found no user: by_code found them in the check of the research report (octa/research/_scripts/check/chk_json_fix.py, line 146); they are in the entry '2001 to 2014'.
- by_code heard that panel 4 showed ten seeds that docs/validation.md does not name: both readers found them in the panel's answer keys.
- by_texts could not say which are 'the 120 eyes of the calibration' beyond 1001 to 1060 and 45234: by_code read the second 60 from the rows of the calibration's records (entry of the second calibration set); no document lists them.

## Corrected or struck

- by_texts #109 (draw: labeller seeds 100 + k): corrected. Was: 100 to 107 ('frame k in 0..7', eight drawings). Now: 100 to 114: eight eyes, each drawn in all 15 frames. (/home/user/vivarium_eye_vessels/src/vivarium_eye_vessels/vnv/observation.py:58 to 60 ('were each drawn in the 15 frames, with the labeller seed 100 plus the number of the frame from 0'); docs/validation.md:439 ('Eight further eyes ... drawn in all 15 frames'))
- by_texts #108 (eye: 123456, 11, 202, 909, 4242, 15, 103, 8675309): corrected. Was: 'drawn as artery/vein labels ... (eight drawings)'. Now: eight eyes, each drawn in all 15 frames (120 drawings). (the same lines; by_code #9 had it right)
- by_texts #51 (scan: 4101 + i, raised by 100): corrected (completed). Was: 4101 to 4148, 4207, 4226 to 4726 in steps of 100, 'at least these'. Now: 4101 to 4148 and 15 raised seeds: 4207, 4225, 4226, 4229, 4230, 4237, 4238, 4242, 4245, 4326, 4345, 4426, 4526, 4626, 4726. (octa/design/judging_instrument/panel_work/LOG.md:164 to 166 ('Kept seeds other than 4101 + i: ...'); the names under panel_work/raw (by_code #77))
- by_code #90 (eye: the eyes of the check of the engine study): corrected (completed). Was: nine eyes: 11, 103, 2001, 6001, 6003, 7009, 7008, 204, 68. Now: the eighteen: with 6002, 6004 to 6008 and 0. (octa/macula/engine_verify/engine_verify.md:142 to 147; octa/macula/engine_verify/code/common.py:37 and 38 hold 6002 and 0)
- by_code #107 (training: 0, 1 of E35) and its line of 'not seeds': corrected. Was: 20261204 'as the seed of a second draw of labelled images'. Now: a second draw of a simulated set of E35; what it seeds is not said (entry of the draw seed 20261204). (octa/tools/wf/RUNS.md:2043 ('U + null and random curves + a second draw (seed 20261204)'); the draws of labelled images are numbered and seeded by a CRC-32 (octa/round2/judging/transfer/out/state_before/protocol.md:175))
- by_texts #129 (eye: 2001 to 2006; 2011, 2012): corrected. Was: the report's checker 'was to use two eyes more, 2011 and 2012' (its task text). Now: 2001 to 2014: the report measured 2007 to 2012 as a check, and the checker grew 2013 and 2014 as its unseen eyes. (octa/research/_scripts/report_text.py:96; octa/research/_scripts/check/chk_json_fix.py:146 (by_code #121))
- by_code #92 (other: 7501 to 7524; 8501 to 8524): corrected (kind). Was: kind 'other' (keys of the bed generator). Now: kind 'eye': seeds of a capillary generator, as the kinds of the task count them; their noise seeds 75010 to 75244 were added as a scan entry. (octa/macula/transfer_by_trees/verify/report.md:126 ('The generator keys every draw, and the traits it adds to an eye, by that number'))
- by_code #100 (eye: 5, 3, 7): struck (one source, not the entry). Was: source merge_port/docs_work/trial/scans_eye (a name). Now: the name no longer exists; the entry stands on its three other sources. (os.path.exists at the time of the build)
- by_code #117 (eye: 'seeds from 6201 up'): kept, made plain. Was: from 6201 to 6201. Now: an open-ended reservation: the run holds the first number alone and 'runs_are' says so. (octa/tools/wf/judge-round2-part2.js:285)
- by_texts #41 and by_code #123 (eye: 1 to 4000): decided between the lists. Was: one range, two uses. Now: two entries: the mesh design's population and the research report's traits; a third, 1 to 1000 of the units design, was found by the hunt. (octa/design/mesh/proto/measure.py:504; octa/research/_scripts/population_traits.py:16)

## Found by the hunt

Entries that neither list had:

- E014 (eye): 0 to 19, 68, 103, 204, 2001 to 2012, 30086. the review of the command vessel_dataset (task 25).
- E021 (eye): 1 to 40 (coarse plexus); 15, 40 (defaults). the package's tests of the component: 'the default model takes its first steps whatever the seed'.
- E026 (eye): 1 to 1000. design stage: the units design's statistics of the avascular zone.
- E058 (eye): 414, 2003. E29, the port: the last check ('no existing output changed').
- E060 (eye): 1000 to 1023; 7000 to 7011. the merge tree's tests of the capillary beds (tests/test_retina_beds.py).
- S002 (scan): 0 to 29; 100 to 115. design stage: the instrument prototypes and their engineering judge.
- S018 (scan): 4001 to 4003. truth-volume specification: where the flow factor is 0 (record flow_factor_zero.json).
- S022 (scan): 7001 to 7004. E17, thin twigs in the picture: the verifier's synthetic lumens.
- S026 (scan): 10 x n + a for n in 7501..7524, a in 0..4 (75010 to 75244; 96 numbers). E33, transfer by trees: noise seeds of the verifier's null set.
- S027 (scan): 200100. 3D-2 options: what the package can supply (run B).
- T009 (training): 100 + draw: 100, 101, 102. the 2D harness (protocol, section on seeds): few-label runs of E27 and the tests that followed.
- D005 (draw): small seeds of synthetic pictures: 3 to 7; 20 + k; 100 + k to 900 + k in hundreds; 401. scratch tests of measuring tools (E15, E17, E24).
- D007 (draw): single numbers from 5 to 25, and [0, 99], [2, 5], [9, 7], [5, 11, q]. 3D-1: tests of the volume maker and of the harness.
- D008 (draw): 2026; 4052; 4242; 20261204; 31; 5; 77. the merge tree's tests of the capillary beds.
- D010 (draw): 77; 1010 to 1012; 2020 to 2024; 2026; 5000 to 5004. scratch checks of the capillary and instrument judges and of the continuity verification.
- D013 (draw): 7001 to 7004. E17, thin twigs in the picture: the verifier's synthetic lumens.
- D015 (draw): 12345. scratch probes of the design stages.

Added to entries of the lists:

- 6201 and 6202 (entry '6201, 6202, 6301, 6302'): networks of both eyes lie in the work folder of the port's package G (port_g_work/out/eye6201_3mm_fovea.json, eye6202_3mm_fovea.json), a second source beside the capillary specification.
- 1 to 8 (entry '1 to 8'): looked at. A picture of the six default eyes of seeds 1 to 6 (updates/six_eyes_seeds_1_to_6.png, updates/plot_six_eyes.py:48) and a contact sheet of the seeds 5 to 8 (updates/sheet_5_8/contact_sheet.json) were made for the owner.
- 54476 (entry of the second calibration set): one of the 60 was looked at as a picture of its own (integration/traits/check/figures/sparsest_seed54476_in_03_h.png).
- 20261205 (draw entry of 3D-1): three more second words of the same generator, 32, 43 and 77.

## The starting points, held against the sources

- "eyes 6001 to 6008 of 3D-1 (6007 and 6008 were its test eyes and are spent)": confirmed (three_d/exp1/protocol/protocol.md:75 to 77; three_d/exp1/harness/places.py:56 to 58; octa/tools/wf/RUNS.md:5022). Incomplete: all eight seeds had been used before 3D-1 (pilot, rounds 2 and 3, the port's reference), and the fundus eye of seed 6007 was shown in blind panel 4.
- "tube fields 7001 to 7006": confirmed (three_d/exp1/protocol/protocol.md:80; three_d/exp1/harness/places.py:59 and 60). The numbers 7001 to 7004 are also scenes of straight lumens of the twig experiment's verification.
- "scan seeds 600100 to 600805 and 700100 to 700605": confirmed, with a limit (three_d/exp1/protocol/protocol.md:97; three_d/exp1/report/report.md:2295 and 2330). Not the whole ranges: 100 e + q with q from 0 to 5, 48 and 36 numbers. A 49th seed of the rule exists: 200100 (package eye 2001).
- "9000 to 9023 reserved for the fit of the instrument": confirmed, and not untouched (octa/design/instrument_v3/instrument_spec_v3.md:2384 and 3227; wt/merge_port/docs/validation.md:1622). 9000 to 9007 are the fit eyes, 9000 to 9023 the calibration eyes. 9001 to 9004 were grown and rendered for round 2's renderer (octa/round2/judging/render/LOG.md:146).
- "the defaults of the command vessel_dataset (2001 to 2012)": confirmed (src/vivarium_eye_vessels/retina/dataset.py:96). 2001 to 2014 were grown by the research stage, 2001 to 2008 as package eyes.
- "the seed held in tests of the engine (11) and of the randomiser (779)": confirmed, and more (tests/test_retina_engine.py:35; tests/test_octa_randomise.py:644). Also held: the scans 70, 238, 7 and 319, the eyes 0 to 17, 23, 2, 204, 68, 5001 to 5040, and in the merge tree the eye 12 and the key of eye 6001.
- "eyes looked at during design, among them 57, 5, 7, 3, 12, 31337, 123456, 6103, 6104": confirmed, every one (entries of these numbers). 57 and 2001 (round 1 and the scouts), 5, 7, 3 (panels 2 and 3; small runs of the merge), 12 (the port's fixture eye, a picture sent), 31337 (two numerical environments; the tournament), 123456 (the default eye), 6103 and 6104 (E21's judge; a fault seen in 6104).
- "the anatomy of the seeds 0 to 1999 drawn for a statistic": confirmed, but it was a check and not the widest (merge_port/contact.json:284). A check of the named fields by the scouts of the merge. Anatomy alone was also drawn for 0 to 2999, 1 to 4000 (twice), 1 to 1000, 0 to 999, 0 to 299, 0 to 219, 0 to 99, 5001 to 5040, 7001 to 7020 and 10000 to 10299.
- "the seeds of the four blind panels of fundus drawings": confirmed, with ten seeds that the document does not name (docs/validation.md:1629 to 1632; judging_keys/round1 to round4). Panel 4 also showed 919, 5387, 86249, 7927, 104743 and 1319, 6143, 99991, 7907, 15485863 (two other engines); panel 1 also 123456 for the legacy model.
- "the eyes of the 2D training sets of the experiments E27 to E35": in part (octa/macula/transfer_by_trees/build/addendum.md:58; octa/tools/wf/few-labels-draws.js:32 and 34). 6301 to 6324 and 6501 to 6524 by open texts; the experiments' own records are in a closed folder.
- "designs for the second 3D experiment that proposed 6201 to 6208 and 8101 to 8452": confirmed (three_d/exp2_options/design_smallest/design.md:67; design_package/design.md:39 to 42; design_question/design.md:44 to 47). 8101 to 8452 is no single range: eyes 8101 to 8130, 8201 to 8224, 8301 to 8312, tube fields 8401 to 8430, 8451, 8452. 6201 and 6202 are used.

## One seed is not one eye

- An eye of a seed is another eye under another version of the generator. The seed fixes the anatomy (landmarks, traits) and, with one growth engine and one set of parameters, the tissue sites and the two trees of wide vessels. The capillaries are made by another code: the designs of round 1 (mesh, units, growth), the prototypes of round 2 (lobules, sprouts, fitted), the round 3 prototype 'combined' with its mends, and the port in the package each build other capillaries on the same trees, and the capillary specification says that seed 6001 of the package is another eye than seed 6001 of the prototype.
- The trees differ too where the engine differs: the candidate engines of the fundus tournament and of the panels 1 to 3, the earlier particle model, the variants of the closing stage (U, S, B*, the bounded forms) and the coarse plexus of the tests each grow another eye for the same seed. With the engine of the package at its defaults a seed has had the same trees since the fourth panel, but for the eyes in which the closing step was corrected (about one in a hundred).
- WHAT FOLLOWS FOR THE REGISTER: a seed that was only ever grown by prototype code, by a candidate engine or on a coarse plexus is still listed as seen. The anatomy and the wide vessels of an eye do not depend on the capillary code, the wide vessels are what a judge or a network recognises first (the raters of the first OCTA panels recognised two eyes by them), and nobody can show afterwards how much of an eye a new generator leaves unchanged. So 'unseen' is said of a NUMBER, not of an eye of one generator: a test eye is a seed that no entry of the kind eye holds. The field 'maker' says which generator an entry's eyes came from, for whoever has to judge a single case.
- The other way round holds as well: that a seed is free says nothing about its eye until one commit of the generator is named. A protocol names the seeds AND the commit, and the register lists the seeds under that commit once they are grown.

## What the register cannot know

- What lies in the closed folders: octa/round3 (the builders', judges' and checkers' own records of round 3: which eyes they built beyond those their tasks and the run notes name), octa/eval (the 2D harness and the few-label tests E27 to E35: their sets, draws and seeds), octa/data, three_d/exp1_kept, three_d/depth_forms, and in three_d/exp1/harness the folders cache, cache_few, runs_trial, kept_for_the_record, answers_own, test_answers_own and the file rules_trial.log. Copies of them in other places (the work tree of the branch claude/octa-prototypes, the backup) were not entered either.
- Seeds that were typed at a prompt, in an interactive session or in a command that no script, log or note kept; seeds of runs whose folders were deleted (the second null draw of E33 has left no folder; one name that a reader cited is gone already).
- Seeds inside files that the sweep did not read: pictures, arrays, pickles, weights, parquet tables, files above 5 MB, logs (.log), CSV tables, notebooks. A cached eye or network carries its seed in its name (read) and in its content (not read).
- Most of the 205 top folders of the scratch space (work folders of packages, reviews and merges, the other 46 work trees) by their CONTENT: they were searched by the names of their files alone. A seed that stands only inside a script there is not in the register.
- The contents of three_d/exp1/harness/runs (records, logs, weights) and the printed scores of 3D-1: only the names of the runs were read.
- What happened outside this machine and this scratch space: other sessions, the owner's own runs, readers of the public repository who followed an example command, the remote branches as they are on the server.
- Whether an example of a command in a document was ever run as written (the entries say 'published as an example').
- The scan seeds that a data set of octa_dataset derives from its seed through streams: they stand in the rows of data sets, which were not read, and they are numbers of a seed sequence, far from every range here.
- The numbers of seeds that are made by a formula from a text (the CRC-32 of 'name|k=..|draw=..' and the like) and never written.
- Whether a second judge of E37 ran on 7101 to 7112, whether tiles of round 2's panels were built on seeds from 6201 up, how far the second null draw 8501 to 8524 was built, which panel seeds the four fundus panels had, what the seed 20261204 seeded in E35.
- What changes after it was written. The register is a file of one hour ('written_utc'): a seed that is used afterwards is in it only if somebody adds it. Its line numbers are those of the time of the build.

## For the coordinator

- TO DECIDE: take the four ranges (test eyes 444001 to 444100, development eyes 385001 to 385100, training eyes 558001 to 558200, tube fields 366001 to 366050) and the scan seeds 100 e + q of these fields, or others. The rule of 3D-1 is kept on purpose, so that its volume maker runs unchanged; 1000 e + q is free too if a rule that looks different is wanted.
- TO DECIDE: whether the protocol names its test seeds or works them out from its digest, as the memo's judgement says. For a digest the whole thousand 444001 to 444999 passes the same checks as the first hundred.
- TO DO BEFORE THE PROTOCOL IS FIXED: whoever may open the closed folders runs three_d/seeds/register_work/search_range.sh there for the four patterns and the scan seeds (it takes seconds). The register cannot say that octa/round3 or octa/eval holds none of them.
- TO DECIDE: the reservation 9000 to 9023. The eyes 9001 to 9004 were grown and rendered for the prototype renderer of round 2 (other capillaries, the same trees and anatomy). Either the reservation stands and its sentence says so, or the fit and calibration eyes move to a block that nothing has touched; the merged tree's docs/validation.md (line 1622) and the instrument specification (lines 2384, 3227, 5942) name the range.
- TO DECIDE: who keeps the register and where. It is true of the hour in which it was written. A rule would keep it true: a protocol enters its seeds here on the day it is fixed, with the commit of the generator, and a builder who needs fresh eyes takes them from the register and not from a search of his own (twice such a search called used seeds fresh: 3001 to 3006 for a checker of E28, and 6201 to 6208 in a design for the second 3D experiment).
- TO DECIDE: how strict 'seen' is to be. The register counts as seen the seeds whose anatomy alone was drawn for a statistic (0 to 4000, 5001 to 5040, 7001 to 7020, 10000 to 10299), seeds that keyed a capillary generator on other trees (7501 to 7524, 8501 to 8524) and seeds of published example commands. Nothing proposed here depends on it.
- TO LOOK AT: the test eyes of 3D-1 were prototype networks of seeds that had long been in use (both lists say it; entries of 6007, 6008). Whatever is written about 3D-1's test should not call their seeds unseen.
- TO LOOK AT: the two designs on package eyes say that a search met none of their numbers as a seed. That holds for the numbers they name; 8141 and 8272 are calibration eyes by a record that no document lists, and the scan seed 200100 of a package eye exists already (contact run B).
- NOT DETERMINED, and worth a question to whoever knows: whether a second judge of E37 ran on 7101 to 7112; whether tiles of round 2's panels were built on seeds from 6201 up; how far the second null draw 8501 to 8524 was built; which simulated sets and seeds E27 to E35 used by their own records; what the seed 20261204 seeded in E35.
- FOR THE NEW TEXT: training seeds are small numbers that are eye seeds too. 10 to 17 have no use of any kind as training seeds; 0, 1, 2 start from first weights that 3D-1 has seen; 3 and 4 were reserved by 3D-1 for a step that never ran.
- DISCLOSED: the scan passed over two shadow copies of the 2D harness inside the pilot's and round 2's folders, and lines with scores of old experiments were printed while seeds were read (see 'disclosures'). No score, picture or array was opened.

## Free for a new experiment

Four ranges of six digits in the band 271830 to 600099, which no entry of any kind touches: test eyes 444001 to 444100, development eyes 385001 to 385100, training eyes 558001 to 558200, tube fields 366001 to 366050; scan seeds by the unchanged rule 100 e + q, which with these field numbers have eight digits.

Of the five-digit ranges of a hundred numbers that begin at a full hundred plus one, a single one passes the same checks with 300 free numbers on both sides (87601 to 87700, with 674 and 436 free numbers beside it): the anatomy of every seed from 0 to 4000 has been drawn, nearly every block from 5000 to 9023 is used, reserved or proposed, and 60 calibration seeds lie scattered up to 95847, so that a five-digit number with a digit dropped or changed often lands on one of them. Between 271830 and 600099 the register holds nothing (the one number there that a text writes after the word seed is 400,000, a count of places).

The package takes any whole number from 0 up as the seed of an eye and of a scan, and octa_dataset pads an eye to five digits at the least and takes six. The harness of 3D-1 names its files by the number as it is (field<e>_q<q>, eye<e>_3mm_fovea) and tells a tube field from an eye by its lists of fields (three_d/exp1/harness/places.py, lines 187 to 208): six digits change the form of no name. That was read in the code and not run.

| for | numbers | how many | nearest numbers in the register | last search |
|---|---|---|---|---|
| test eyes | 444001 to 444100 | 100 | below: 271829 (E062); above: 600100 (S028) | lines found: 0 (2026-12-06T07:59:19Z) |
| development eyes | 385001 to 385100 | 100 | below: 271829 (E062); above: 600100 (S028) | lines found: 0 (2026-12-06T07:59:25Z) |
| training eyes | 558001 to 558200 | 200 | below: 271829 (E062); above: 600100 (S028) | lines found: 0 (2026-12-06T07:59:29Z) |
| tube fields | 366001 to 366050 | 50 | below: 271829 (E062); above: 600100 (S028) | lines found: 0 (2026-12-06T07:59:33Z) |

- test eyes: Scores, once. If the protocol works its test seeds out from its digest, it takes them from this range, or from the whole thousand 444001 to 444999, every number of which passes the same checks (the files hold 444444 as a colour and two other numbers of that thousand as counts, none as a seed).
- development eyes: Thresholds, the numbers of rules, trials, guards: everything that is read before the test.
- training eyes: Trainings of every arm.
- tube fields: Fields of random tubes (training and thresholds of a tube arm). A tube field is no eye, but it shares the rule of the scan seeds with the eyes, so its numbers are kept apart from theirs.

A typing slip is one digit changed, dropped or added, or two neighbours swapped. For every number of every range all numbers that lie one slip away were made and looked up: none is in a run of any entry, among the numbers that look like seeds and are none, among the numbers that the hunts met after a seed word or in a name, or in another proposed range. (8408 for the test eyes, 8808 for the development eyes, 15907 for the training eyes, 4610 for the tube fields.)

The first three digits of the four ranges (444, 385, 558, 366) differ from each other in at least two places, so that one wrong digit never turns a test eye into a training or development eye or a tube field; the check above covers dropped, added and swapped digits as well.

**Scan seeds.** The instrument's seed of scan q of field e (an eye or a tube field) is 100 e + q, with q from 0 to 99: the rule of 3D-1, unchanged, so that its volume maker runs as it is (families.json: seed_per_field 100).

- 100 e + q with q below 100 is one-to-one in (e, q): two fields never share a scan seed, so a field number that 3D-1 did not use cannot give a scan seed that 3D-1 used. The one way to collide is to take a field number again.
- With the field numbers proposed here the scan seeds have eight digits (36600100 to 55820099). Every scan seed that the register holds as used is below 10^6 (the largest is 700605); the proposed ones of the three designs end at 845202.
- No entry of any kind touches 36600100 to 36605099, 38500100 to 38510099, 44400100 to 44410099 or 55800100 to 55820099, and the last search met none of these numbers.

Conditions: q stays below 100 (3D-1 used 0 to 5), and a field number comes from the proposed ranges and from nowhere else.

Another rule: 1000 e + q (nine digits, 366001000 to 558200999) is untouched as well; it needs another seed_per_field in the maker's families.json, which the memo's judgement wants unchanged.

**The last search**, one command for each range and one for the scan seeds (three_d/seeds/register_work/search_range.sh PATTERN: a find over the repository and the whole scratch space piped into grep -P, which prints every place where a number of the pattern stands as a number of its own or glued to eye, seed, e or _, and then the count of the lines. It does not enter the closed folders, folders of their names, the backups and three_d/seeds.):

```
three_d/seeds/register_work/search_range.sh '444,?(?:0(?:0[1-9]|[1-9][0-9])|100)'
    lines found: 0    (2026-12-06T07:59:19Z)
three_d/seeds/register_work/search_range.sh '385,?(?:0(?:0[1-9]|[1-9][0-9])|100)'
    lines found: 0    (2026-12-06T07:59:25Z)
three_d/seeds/register_work/search_range.sh '558,?(?:0(?:0[1-9]|[1-9][0-9])|1[0-9]{2}|200)'
    lines found: 0    (2026-12-06T07:59:29Z)
three_d/seeds/register_work/search_range.sh '366,?0(?:0[1-9]|[1-4][0-9]|50)'
    lines found: 0    (2026-12-06T07:59:33Z)
three_d/seeds/register_work/search_range.sh '(?:444(?:0(?:0[1-9]|[1-9][0-9])|100)|385(?:0(?:0[1-9]|[1-9][0-9])|100)|558(?:0(?:0[1-9]|[1-9][0-9])|1[0-9]{2}|200)|3660(?:0[1-9]|[1-4][0-9]|50))[0-9]{2}'
    lines found: 0    (2026-12-06T07:59:37Z)
```

On 6936, a judging eye of round 3, the same command finds 66 lines (the run notes, a copy of them, counts in records).

What the checks do not cover:

- The closed folders and their copies, and the backups: whoever may open octa/round3 and octa/eval runs the same search there for the four patterns before the protocol is fixed (it takes seconds).
- Files that are no text of the nine kinds or are larger than 5 MB, and anything outside this machine.
- Two slips at once. A number of a range with two digits wrong can be anything.

The ranges are free on the day of the register. They stay free only if the protocol that takes them is entered here on the day it is fixed, with the commit of the generator, and if nobody grows an eye of a test seed before the reading is fixed: whoever knows a seed can grow its eye in half a minute.

An eye of a seed is another eye under another version of the generator:

- WHAT FOLLOWS FOR THE REGISTER: a seed that was only ever grown by prototype code, by a candidate engine or on a coarse plexus is still listed as seen. The anatomy and the wide vessels of an eye do not depend on the capillary code, the wide vessels are what a judge or a network recognises first (the raters of the first OCTA panels recognised two eyes by them), and nobody can show afterwards how much of an eye a new generator leaves unchanged. So 'unseen' is said of a NUMBER, not of an eye of one generator: a test eye is a seed that no entry of the kind eye holds. The field 'maker' says which generator an entry's eyes came from, for whoever has to judge a single case.
- The other way round holds as well: that a seed is free says nothing about its eye until one commit of the generator is named. A protocol names the seeds AND the commit, and the register lists the seeds under that commit once they are grown.

## Entered after the register was made: step 0 of the second 3D experiment (2026-12-06T15:08:21Z)

The text of step 0 was fixed with the SHA-256 `06570b70bcbca3b611903521fb76e69ccc6c532b2e84942a57a46c41294ce814`; its grower is the package at commit `8afc4d219422b5534d9229383d21939077735e21`.
These entries were made on that day, before anything of the step was built or grown. Each says what the text
has the step do with its numbers.

| entry | kind | numbers | what the step does with them | for a new test |
|---|---|---|---|---|
| E124 | eye | 558001 to 558016 | training eyes of step 0: grown; arm R is trained on their 96 random scans, twice, and three times for 200 steps in the rehearsal | seen: grown or looked at, cannot be a test eye |
| E125 | eye | 385001, 385002 | threshold eyes of step 0: grown, and grown again in two ways with every row drawn for a count; the thresholds of every look and end are set on their random scans; the checks are asked of their 24 scans; six scans of 385001 as built are the control | seen: grown or looked at, cannot be a test eye |
| E126 | eye | 385003 to 385006 | development eyes of step 0: grown, and grown again in two ways with every row drawn for a count; arm R is scored on their 16 held scans at the sixteen looks of the long run, at the end of the short run and at the two looks of the rehearsal, and the scores are sealed; the form of the later experiment is chosen with them | seen: grown or looked at, cannot be a test eye |
| E127 | eye | 558017 to 558020, 385007 to 385010 | set aside by step 0 for a seed that the package refuses (3.3) | reserved |
| S032 | scan | the 124 seeds 100 e + q: 55800100 to 55800105, 55800200 to 55800205, and so on to 55801600 to 55801605 (96); 38500100 to 38500105 and 38500200 to 38500205 (12); 38500300 to 38500303, 38500400 to 38500403, 38500500 to 38500503 and 38500600 to 38500603 (16) | the scans of step 0 | seen: grown or looked at, cannot be a test eye |
| T010 | training | 90, 91 | the two runs and the rehearsal of step 0; the later test uses neither | a training or draw seed: may be used again, say so in the new text |

Of the ranges that the register kept free, the step takes the training eyes 558001 to 558020 (four of them set
aside) and the development eyes 385001 to 385010 (four of them set aside). It touches no number of the range
of the test eyes, no tube field, and not the two numbers that the development range leaves out.

## Entered after the register was made: the second 3D experiment, the whole of it (2026-12-29T10:21:14Z)

The text and the code were fixed with the SHA-256 `c094386ee50721ef09248447f6a6026f09b8f3e829d2ea64cd801b895facf08f` (`three_d/exp3d2/protocol/fixed.json`).
Its grower is a frozen copy of the package between two commits (`three_d/exp3d2/pkg`, digest `8c515779648831bd6482aa4b226c8b418a6226946d0303481748176cb0e61044`),
which is another generator than any commit has: its eyes are not those of the same seeds elsewhere.

| entry | kind | numbers | what the experiment does with them | for a new test |
|---|---|---|---|---|
| E128 | eye | 558021 to 558044 | training eyes: 24 scans of each in each of two families | seen, cannot be a test eye |
| E129 | eye | 385011 to 385014 | development eyes: thresholds of the networks, numbers of the method without training; a pilot network was scored on them before the text was fixed | seen, cannot be a test eye |
| E130 | eye | 24 of 444001 to 444999, in the order of the SHA-256 of `digest/number` | test eyes: 2 scans each, read once. Which they are stands in `three_d/exp3d2/data/test_eyes.json` once they are derived; until then no number of the range was grown or looked at | the 24 are seen after the reading; the rest of the range stays free |
| T011 | training | 201 to 206, and 900 (a pilot of 2,000 steps) | the networks of both arms | may be used again, say so in the new text |

The scans of an eye are drawn from the numbers (eye, scan, family, stream) and have no seeds of their own.
