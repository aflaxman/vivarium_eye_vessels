"""The words of the register that are not entries: what it is, how it was checked and hunted, what it cannot know."""

WHAT_THIS_IS = (
    "A register of every seed, or range of seeds, that was used, shown, reserved or proposed in this project, as far as the files "
    "that were open to the sweep say it, made from the lists of two readers (one by the texts, one by the code and "
    "the records), with the sources of their entries held against the files, a hunt for what both missed, and ranges that are free. "
    "IT IS NOT a proof that a number outside it is unused: closed folders were not searched, most work folders of the scratch space "
    "were searched by the names of their files alone, and a seed that somebody typed at a prompt and wrote nowhere is not in it."
)

HOW_TO_READ = [
    "An entry is one (numbers, kind, use). 'runs' holds its numbers exactly, as pairs [first, last] with both ends included; 'from' and "
    "'to' are the smallest and the largest and span numbers that an entry of single seeds does not hold. 'runs_are' says where the "
    "runs are not the whole truth. Seeds above 2^53 are named in 'numbers' and stand in no run, so that every program reads the file alike.",
    "Kinds: eye (the seed of a grown eye, of an anatomy that was drawn, or of a capillary generator), scan (the seed of an acquisition "
    "or of a renderer's noise), tube field, training, draw. Stream numbers, keys and hashes are in 'not_seeds_but_look_like_them'.",
    "'status_for_a_new_test' is one of six, and it is the status that THIS entry gives its numbers. A number has the strongest status "
    "of the entries that hold it: spent, then seen, then held in a test, then reserved, then proposed. 'by_kind' lists every run of "
    "every entry by its first number, so that the entries of one number stand together.",
    "'seen' is used with caution, and for every kind: for an eye it also covers an anatomy that was drawn for a statistic without "
    "growing the eye (the entry says 'anatomy drawn, not grown' and names the maker as 'anatomy only'), a seed of a capillary generator "
    "on the trees of another eye, and a seed that a published example of a command names (the entry says that no source shows it run). "
    "For a scan seed or a tube field 'seen' means: used, made or acquired, and not to be the seed of a test scan or a test field.",
    "'maker' says which generator made the eye of a seed: the same seed is another eye under another generator (see 'one_seed_is_not_one_eye').",
    "'what_was_done' holds the task's words for what was done with a seed (grown; looked at; trained on; used for development or "
    "validation; scored as a test eye; held in a test of the package; published; reserved; proposed), with 'anatomy drawn, not grown', "
    "'made' and 'used' beside them; 'done' says it in full.",
    "Every source is path, line and the words of that line that show it; line 0 is the name of a file or folder that exists. 'by' says "
    "which reader gave the source ('the register' for those added here). The build held every source against its file when the "
    "register was written; the run notes are appended to and two work trees are being edited, so lines may move, and the words are "
    "there to find them again.",
]

CORRECTED_OR_STRUCK = [
    dict(counted=True, what="corrected", entry="by_texts #109 (draw: labeller seeds 100 + k)",
         was="100 to 107 ('frame k in 0..7', eight drawings)", now="100 to 114: eight eyes, each drawn in all 15 frames",
         source="/home/user/vivarium_eye_vessels/src/vivarium_eye_vessels/vnv/observation.py:58 to 60 ('were each drawn in the 15 frames, "
                "with the labeller seed 100 plus the number of the frame from 0'); docs/validation.md:439 ('Eight further eyes ... drawn in all 15 frames')"),
    dict(counted=True, what="corrected", entry="by_texts #108 (eye: 123456, 11, 202, 909, 4242, 15, 103, 8675309)",
         was="'drawn as artery/vein labels ... (eight drawings)'", now="eight eyes, each drawn in all 15 frames (120 drawings)",
         source="the same lines; by_code #9 had it right"),
    dict(counted=True, what="corrected (completed)", entry="by_texts #51 (scan: 4101 + i, raised by 100)",
         was="4101 to 4148, 4207, 4226 to 4726 in steps of 100, 'at least these'",
         now="4101 to 4148 and 15 raised seeds: 4207, 4225, 4226, 4229, 4230, 4237, 4238, 4242, 4245, 4326, 4345, 4426, 4526, 4626, 4726",
         source="octa/design/judging_instrument/panel_work/LOG.md:164 to 166 ('Kept seeds other than 4101 + i: ...'); the names under panel_work/raw (by_code #77)"),
    dict(counted=True, what="corrected (completed)", entry="by_code #90 (eye: the eyes of the check of the engine study)",
         was="nine eyes: 11, 103, 2001, 6001, 6003, 7009, 7008, 204, 68", now="the eighteen: with 6002, 6004 to 6008 and 0",
         source="octa/macula/engine_verify/engine_verify.md:142 to 147; octa/macula/engine_verify/code/common.py:37 and 38 hold 6002 and 0"),
    dict(counted=True, what="corrected", entry="by_code #107 (training: 0, 1 of E35) and its line of 'not seeds'",
         was="20261204 'as the seed of a second draw of labelled images'",
         now="a second draw of a simulated set of E35; what it seeds is not said (entry of the draw seed 20261204)",
         source="octa/tools/wf/RUNS.md:2043 ('U + null and random curves + a second draw (seed 20261204)'); the draws of labelled images are "
                "numbered and seeded by a CRC-32 (octa/round2/judging/transfer/out/state_before/protocol.md:175)"),
    dict(counted=True, what="corrected", entry="by_texts #129 (eye: 2001 to 2006; 2011, 2012)",
         was="the report's checker 'was to use two eyes more, 2011 and 2012' (its task text)",
         now="2001 to 2014: the report measured 2007 to 2012 as a check, and the checker grew 2013 and 2014 as its unseen eyes",
         source="octa/research/_scripts/report_text.py:96; octa/research/_scripts/check/chk_json_fix.py:146 (by_code #121)"),
    dict(counted=True, what="corrected (kind)", entry="by_code #92 (other: 7501 to 7524; 8501 to 8524)",
         was="kind 'other' (keys of the bed generator)", now="kind 'eye': seeds of a capillary generator, as the kinds of the task count them; "
         "their noise seeds 75010 to 75244 were added as a scan entry",
         source="octa/macula/transfer_by_trees/verify/report.md:126 ('The generator keys every draw, and the traits it adds to an eye, by that number')"),
    dict(counted=True, what="struck (one source, not the entry)", entry="by_code #100 (eye: 5, 3, 7)",
         was="source merge_port/docs_work/trial/scans_eye (a name)", now="the name no longer exists; the entry stands on its three other sources",
         source="os.path.exists at the time of the build"),
    dict(counted=False, what="kept, made plain", entry="by_code #117 (eye: 'seeds from 6201 up')",
         was="from 6201 to 6201", now="an open-ended reservation: the run holds the first number alone and 'runs_are' says so",
         source="octa/tools/wf/judge-round2-part2.js:285"),
    dict(counted=False, what="decided between the lists", entry="by_texts #41 and by_code #123 (eye: 1 to 4000)",
         was="one range, two uses", now="two entries: the mesh design's population and the research report's traits; a third, 1 to 1000 "
         "of the units design, was found by the hunt", source="octa/design/mesh/proto/measure.py:504; octa/research/_scripts/population_traits.py:16"),
]

ADDED_TO_ENTRIES = [
    "6201 and 6202 (entry '6201, 6202, 6301, 6302'): networks of both eyes lie in the work folder of the port's package G "
    "(port_g_work/out/eye6201_3mm_fovea.json, eye6202_3mm_fovea.json), a second source beside the capillary specification.",
    "1 to 8 (entry '1 to 8'): looked at. A picture of the six default eyes of seeds 1 to 6 (updates/six_eyes_seeds_1_to_6.png, "
    "updates/plot_six_eyes.py:48) and a contact sheet of the seeds 5 to 8 (updates/sheet_5_8/contact_sheet.json) were made for the owner.",
    "54476 (entry of the second calibration set): one of the 60 was looked at as a picture of its own "
    "(integration/traits/check/figures/sparsest_seed54476_in_03_h.png).",
    "20261205 (draw entry of 3D-1): three more second words of the same generator, 32, 43 and 77.",
]

HUNTS = [
    "A. Every whole number that follows a seed word (seed, seeds, eye, eyes, --seeds, --eyes, --seed, --av-seeds, --panel-seed, "
    "random_seed, default_rng, SeedSequence, noise seed, scan seed, tube field) or is glued to one (eye6001, seed77, e6032_a3) in "
    "16,330 files of the open places (.py .md .json .txt .sh .js .html .yaml .rst up to 5 MB): 188,585 hits, held against the union "
    "of both lists' numbers; the residue above 4,000 was read number by number, and the numbers of every area were read as a map "
    "(register_work/hunt_a.py, hunt_a_residue.py, hunt_a_map.py; a second pass without cutting long lines: hunt_a_long.py). Found: "
    "the scan seeds 4001 to 4003, 75010 to 75244, 200100, 100 to 115 and 0 to 29, the render and draw seeds 7001 to 7004, the anatomy "
    "of 1 to 1000, the training seeds 100 + draw, and the draw seeds 12345, 2026112901 and the small ones of scratch checks.",
    "B. The NAMES of all 222,219 files and folders of the scratch space (no file opened; closed folders, their copies and every folder "
    "named eval not entered) for eye<n>, seed<n>, e<n>_a, <n>_fovea and the like (register_work/hunt_b.py): 76 areas. Found: the "
    "networks of 6201 and 6202 in the port's work folder, eye 414 of the port's last check, the pictures of the seeds 1 to 8 and of "
    "54476, the eye folders 0 to 19 of the review of the data set command. No number above 4,000 that the lists did not have.",
    "C. The messages of all commits of the repository (git log --all with no optional locks, read only; register_work/git_messages.txt): "
    "they name 2001 to 2012, 6001, 11, 15, 30086, 909, 7, 42, 123456 and 11/202/909/4242, all in the lists.",
    "D. The tests and sources of the package in three trees (development branch, wt/merge_port, wt/truth_volume) read as syntax trees: "
    "every whole number given to a function that takes a seed, every constant whose name says seed or eye, every parametrised seed "
    "(register_work/hunt_d.py; 402 distinct uses). Found: the eyes 1 to 40 of a test of the component, the keys of the made-up seeds "
    "1000 to 1023 and 7000 to 7011 and the draw seeds of the merge tree's tests. The package's module of tubes takes no seed.",
    "E. The folders of the pictures made for the owner and of the coordinator's checks (scratchpad/updates, octa/updates, octa/proto, "
    "octa/scout, octa/coord_checks) with the scan of hunt A: the pictures of the seeds 1 to 6 and 5 to 8.",
]

CHECKED = [
    "All 790 sources of the two lists were held against their files by a script (register_work/check_sources.py): 717 have their words "
    "on their line, 72 are names that exist, 1 name is gone (struck). The build of the register does the same again for every source it keeps.",
    "Opened and read against what the entry says: one or two sources of each of the 43 entries that only one list has (22 of by_texts, "
    "21 of by_code), of each of the 57 entries that are a range of more than 20 numbers (29 and 28), and of every fourth of the other "
    "156 entries (21 and 19): 140 entries in all, with the line before and after, the cited line alone for run notes, logs and reports "
    "(register_work/open_sources.py, context.py). Where the two lists disagreed the sources of both were read; the cases stand under corrected_or_struck and in the notes of the entries.",
    "The 60 seeds of the second calibration set were read again from the 'seed' of the rows of both of its records and are the 60 of by_code.",
]

ONE_SEED_IS_NOT_ONE_EYE = [
    "An eye of a seed is another eye under another version of the generator. The seed fixes the anatomy (landmarks, traits) and, with "
    "one growth engine and one set of parameters, the tissue sites and the two trees of wide vessels. The capillaries are made by "
    "another code: the designs of round 1 (mesh, units, growth), the prototypes of round 2 (lobules, sprouts, fitted), the round 3 "
    "prototype 'combined' with its mends, and the port in the package each build other capillaries on the same trees, and the "
    "capillary specification says that seed 6001 of the package is another eye than seed 6001 of the prototype.",
    "The trees differ too where the engine differs: the candidate engines of the fundus tournament and of the panels 1 to 3, the earlier "
    "particle model, the variants of the closing stage (U, S, B*, the bounded forms) and the coarse plexus of the tests each grow "
    "another eye for the same seed. With the engine of the package at its defaults a seed has had the same trees since the fourth "
    "panel, but for the eyes in which the closing step was corrected (about one in a hundred).",
    "WHAT FOLLOWS FOR THE REGISTER: a seed that was only ever grown by prototype code, by a candidate engine or on a coarse plexus is "
    "still listed as seen. The anatomy and the wide vessels of an eye do not depend on the capillary code, the wide vessels are what "
    "a judge or a network recognises first (the raters of the first OCTA panels recognised two eyes by them), and nobody can show "
    "afterwards how much of an eye a new generator leaves unchanged. So 'unseen' is said of a NUMBER, not of an eye of one generator: "
    "a test eye is a seed that no entry of the kind eye holds. The field 'maker' says which generator an entry's eyes came from, for "
    "whoever has to judge a single case.",
    "The other way round holds as well: that a seed is free says nothing about its eye until one commit of the generator is named. A "
    "protocol names the seeds AND the commit, and the register lists the seeds under that commit once they are grown.",
]

CANNOT_KNOW = [
    "What lies in the closed folders: octa/round3 (the builders', judges' and checkers' own records of round 3: which eyes they built "
    "beyond those their tasks and the run notes name), octa/eval (the 2D harness and the few-label tests E27 to E35: their sets, draws "
    "and seeds), octa/data, three_d/exp1_kept, three_d/depth_forms, and in three_d/exp1/harness the folders cache, cache_few, "
    "runs_trial, kept_for_the_record, answers_own, test_answers_own and the file rules_trial.log. Copies of them in other places "
    "(the work tree of the branch claude/octa-prototypes, the backup) were not entered either.",
    "Seeds that were typed at a prompt, in an interactive session or in a command that no script, log or note kept; seeds of runs whose "
    "folders were deleted (the second null draw of E33 has left no folder; one name that a reader cited is gone already).",
    "Seeds inside files that the sweep did not read: pictures, arrays, pickles, weights, parquet tables, files above 5 MB, logs (.log), "
    "CSV tables, notebooks. A cached eye or network carries its seed in its name (read) and in its content (not read).",
    "Most of the 205 top folders of the scratch space (work folders of packages, reviews and merges, the other 46 work trees) by their "
    "CONTENT: they were searched by the names of their files alone. A seed that stands only inside a script there is not in the register.",
    "The contents of three_d/exp1/harness/runs (records, logs, weights) and the printed scores of 3D-1: only the names of the runs were read.",
    "What happened outside this machine and this scratch space: other sessions, the owner's own runs, readers of the public repository "
    "who followed an example command, the remote branches as they are on the server.",
    "Whether an example of a command in a document was ever run as written (the entries say 'published as an example').",
    "The scan seeds that a data set of octa_dataset derives from its seed through streams: they stand in the rows of data sets, which "
    "were not read, and they are numbers of a seed sequence, far from every range here.",
    "The numbers of seeds that are made by a formula from a text (the CRC-32 of 'name|k=..|draw=..' and the like) and never written.",
    "Whether a second judge of E37 ran on 7101 to 7112, whether tiles of round 2's panels were built on seeds from 6201 up, how far the "
    "second null draw 8501 to 8524 was built, which panel seeds the four fundus panels had, what the seed 20261204 seeded in E35.",
    "What changes after it was written. The register is a file of one hour ('written_utc'): a seed that is used afterwards is in it only if "
    "somebody adds it. Its line numbers are those of the time of the build.",
]

DISCLOSURES = [
    "The scan of hunt A passed over two folders named shadow/eval that the verifiers of the pilot and of round 2 made as copies of the "
    "2D harness inside their own folders (octa/pilot/verify/shadow/eval, octa/round2/judging/transfer/verify/shadow/eval). They are "
    "not the closed octa/eval, and by_code cites a name in one of them; the scan read their lines with a seed word and printed "
    "'\"seed\": 100', 101 and 102 from run records. After that, folders named eval were left out of every search.",
    "Lines that were read for their seeds carry other numbers beside them, and some were printed with them: a copy of the 2D harness's "
    "protocol in octa/round2 (scores of development parts of real label sets, in lines with the word seed), one line of the log of "
    "E33's checker, old commit messages and the changelog (scores of the earlier model), two rows of a table of report.md of 3D-1 "
    "(numbers drawn for a scan), lines of the protocol of 3D-1. None is quoted or used here, no file of scores, picture or array was "
    "opened, and nothing of 3D-1's test scores was looked for.",
    "A first pattern for numbers of the 6200s over octa/round2 printed coordinates out of network files; nothing was taken from it.",
    "git was run in the repository /home/user/vivarium_eye_vessels only (git --no-optional-locks log --all and branch -a, reading), "
    "never in the two work trees. Nothing was written outside three_d/seeds; no eye was grown, nothing rendered, trained or scored.",
]

IN_SHORT = [
    "SPENT: the eyes 6007 and 6008, the test eyes of 3D-1. Both seeds had been used before 3D-1 as well: in the pilot's 2D training "
    "sets, as shaping eyes of the prototypes of rounds 2 and 3, as reference networks of the port; the fundus eye of seed 6007 was a "
    "tile of blind panel 4.",
    "NEARLY EVERY BLOCK FROM 6001 TO 7124 IS USED: 6001 to 6032, 6101 to 6104, 6201, 6202, 6301 to 6324, 6401 to 6424, 6501 to 6524, "
    "6701, 6702, 6801 to 6804, 6901 to 6916, 6921 to 6936, 7113 to 7124 grown; 7001 to 7020 anatomy drawn (7008, 7009 grown); "
    "7101 to 7112 and 'seeds from 6201 up' set aside in writing.",
    "THE PROPOSALS ARE NOT CLEAN. Of 6201 to 6208, the eyes 6201 and 6202 were built. The ranges 8101 to 8452 of two designs overlap "
    "each other (8101 to 8108 train in both; 8201 to 8204 are development eyes in one and test eyes in the other), and beside them lie "
    "8000 to 8099 (field numbers of a test), 8141 and 8272 (calibration eyes) and 8501 to 8524 (keys of capillary beds).",
    "RESERVED BUT NOT UNTOUCHED: 9000 to 9023 are kept for the fit and the calibration of the instrument; 9001 to 9004 were grown and "
    "rendered on 3 December to fit the prototype renderer of round 2.",
    "BELOW 4001 NOTHING IS FREE: the anatomy of every seed from 0 to 4000 was drawn for statistics, and hundreds were grown (1 to 208, "
    "101 to 108, 2001 to 2014, 3001 to 3024, the thirty seeds, the panels' seeds).",
    "SCATTERED ABOVE: 5001 to 5040, the 60 seeds of the second calibration set between 5319 and 95847, 10000 to 10299, 30000 to 30599, "
    "40000 to 40399, and single seeds of panels up to 15485863.",
    "THE SAME DIGITS, OTHER MEANINGS: 7001 to 7009 and 7101 to 7103 are stream numbers; 7001 to 7006 tube fields of 3D-1; 7001 to 7004 "
    "scenes of straight lumens of another experiment; 7001 to 7020 eye seeds; 10301 to 10500 real eyes of OCTA-500.",
    "SCAN SEEDS IN USE: 100 e + q (600100 to 600805, 700100 to 700605, 200100), 10 x seed + a (60010 to 60323, 63010 to 63244, 65010 "
    "to 65244, 75010 to 75244), 4101 + i with raised seeds to 4726, 4001 to 4003, 5000 to 5399, 6401 to 6424, 7001 to 7004 and small ones.",
    "TRAINING SEEDS: 0, 1, 2 trained (3D-1 and the 2D work); 3 and 4 reserved by 3D-1 and never trained; 100 to 102 few-label runs of "
    "the 2D harness; 10 to 17 proposed and unused.",
    "FREE: test eyes 444001 to 444100, development eyes 385001 to 385100, training eyes 558001 to 558200, tube fields 366001 to 366050, "
    "scan seeds 100 e + q of these fields (last section).",
]

FOR_THE_COORDINATOR = [
    "TO DECIDE: take the four ranges (test eyes 444001 to 444100, development eyes 385001 to 385100, training eyes 558001 to 558200, "
    "tube fields 366001 to 366050) and the scan seeds 100 e + q of these fields, or others. The rule of 3D-1 is kept on purpose, so "
    "that its volume maker runs unchanged; 1000 e + q is free too if a rule that looks different is wanted.",
    "TO DECIDE: whether the protocol names its test seeds or works them out from its digest, as the memo's judgement says. For a "
    "digest the whole thousand 444001 to 444999 passes the same checks as the first hundred.",
    "TO DO BEFORE THE PROTOCOL IS FIXED: whoever may open the closed folders runs three_d/seeds/register_work/search_range.sh there "
    "for the four patterns and the scan seeds (it takes seconds). The register cannot say that octa/round3 or octa/eval holds none of them.",
    "TO DECIDE: the reservation 9000 to 9023. The eyes 9001 to 9004 were grown and rendered for the prototype renderer of round 2 "
    "(other capillaries, the same trees and anatomy). Either the reservation stands and its sentence says so, or the fit and "
    "calibration eyes move to a block that nothing has touched; the merged tree's docs/validation.md (line 1622) and the instrument "
    "specification (lines 2384, 3227, 5942) name the range.",
    "TO DECIDE: who keeps the register and where. It is true of the hour in which it was written. A rule would keep it true: a protocol enters its seeds "
    "here on the day it is fixed, with the commit of the generator, and a builder who needs fresh eyes takes them from the register "
    "and not from a search of his own (twice such a search called used seeds fresh: 3001 to 3006 for a checker of E28, and 6201 "
    "to 6208 in a design for the second 3D experiment).",
    "TO DECIDE: how strict 'seen' is to be. The register counts as seen the seeds whose anatomy alone was drawn for a statistic (0 to "
    "4000, 5001 to 5040, 7001 to 7020, 10000 to 10299), seeds that keyed a capillary generator on other trees (7501 to 7524, 8501 to "
    "8524) and seeds of published example commands. Nothing proposed here depends on it.",
    "TO LOOK AT: the test eyes of 3D-1 were prototype networks of seeds that had long been in use (both lists say it; entries of 6007, "
    "6008). Whatever is written about 3D-1's test should not call their seeds unseen.",
    "TO LOOK AT: the two designs on package eyes say that a search met none of their numbers as a seed. That holds for the numbers "
    "they name; 8141 and 8272 are calibration eyes by a record that no document lists, and the scan seed 200100 of a package eye "
    "exists already (contact run B).",
    "NOT DETERMINED, and worth a question to whoever knows: whether a second judge of E37 ran on 7101 to 7112; whether tiles of round "
    "2's panels were built on seeds from 6201 up; how far the second null draw 8501 to 8524 was built; which simulated sets and seeds "
    "E27 to E35 used by their own records; what the seed 20261204 seeded in E35.",
    "FOR THE NEW TEXT: training seeds are small numbers that are eye seeds too. 10 to 17 have no use of any kind as training seeds; "
    "0, 1, 2 start from first weights that 3D-1 has seen; 3 and 4 were reserved by 3D-1 for a step that never ran.",
    "DISCLOSED: the scan passed over two shadow copies of the 2D harness inside the pilot's and round 2's folders, and lines with "
    "scores of old experiments were printed while seeds were read (see 'disclosures'). No score, picture or array was opened.",
]

G, L, TR, DV, SC, HT, PU, RS, PR = ("grown", "looked at", "trained on", "used for development or validation", "scored as a test eye",
                                    "held in a test of the package", "published", "reserved", "proposed")
KEYED = "used as the key of a capillary generator on the trees of other eyes (no eye of the seed grown)"
EXAMPLE = "published as an example of a command (not known to have been run)"

# What was done, in the task's words, where the build would read it wrongly off the text: (numbers, start of the use) -> words.
DID = {
    ("0 to 99; 0 to 9; 3; 0, 1; 5, 6", "the package's documents"): [EXAMPLE],
    ("1 to 40, 77", "the package's documents"): [EXAMPLE],
    ("2001 to 2004; 11, 12", "the merge tree's documents"): [EXAMPLE],
    ("1 to 40 (coarse plexus); 15, 40 (defaults)", "the package's tests"): ["grown (the first steps only)", HT],
    ("1 to 7, 101, 102", "eyes of the tests"): [G, HT],
    ("1 to 200", "sites and demand"): ["tissue laid (grown to the end: not said)", DV, PU],
    ("11", "the package's tests and figures"): [G, L, DV, HT, PU],
    ("11, 57, 2001", "truth volume"): [G, DV],
    ("21 to 25", "the package's documents"): [EXAMPLE],
    ("12", "the port (E29)"): [G, L, HT],
    ("2001", "pictures for the owner"): [G, L],
    ("2001 to 2012", "the package's data set command"): [G, PU],
    ("6001", "pictures for the owner"): [G, L, PU],
    ("6001 to 6004", "E21"): [G, L, DV],
    ("6001 to 6005", "3D-1"): [G, L, TR],
    ("6001 to 6008", "3D-1, stage S"): [G, DV],
    ("6001 to 6008, 6101 to 6104, 6701, 6702, 6801 to 6804", "E32"): [G, DV],
    ("6005", "E36 and E37"): [G, L],
    ("6006", "3D-1"): [G, DV],
    ("6007, 6008", "3D-1: test eyes"): [G, L, SC],
    ("7501 to 7524", "E33"): [KEYED, TR],
    ("8501 to 8524", "E33"): [KEYED + "; a build begun, not trained"],
    ("8101 to 8108", "3D-2"): [PR], ("8101 to 8130", "3D-2"): [PR], ("8111, 8112", "3D-2"): [PR], ("8121 to 8124", "3D-2"): [PR],
    ("8201 to 8204", "3D-2"): [PR], ("8201 to 8224", "3D-2"): [PR], ("8301 to 8312", "3D-2"): [PR],
    ("9000 to 9023", "instrument: fit eyes"): [RS],
    ("9000 to 9023", "the eyes of a calibration record"): [HT],
    ("30000 to 30599; 40000 to 40399", "the engine"): [G, DV, PU],
    ("2^53 + 1, 10^30, 10^31 + 1, 10^218, 10^227, 10^400", "long seeds"): [HT],
    ("1 to 200; 1 to 12", "instrument"): ["used", DV, PU],
    ("100 + draw: 100, 101, 102", "the 2D harness"): ["used", TR],
}


STARTING_POINTS = [
    dict(said="eyes 6001 to 6008 of 3D-1 (6007 and 6008 were its test eyes and are spent)", found="confirmed",
         where="three_d/exp1/protocol/protocol.md:75 to 77; three_d/exp1/harness/places.py:56 to 58; octa/tools/wf/RUNS.md:5022",
         more="Incomplete: all eight seeds had been used before 3D-1 (pilot, rounds 2 and 3, the port's reference), and the fundus eye of "
              "seed 6007 was shown in blind panel 4."),
    dict(said="tube fields 7001 to 7006", found="confirmed", where="three_d/exp1/protocol/protocol.md:80; three_d/exp1/harness/places.py:59 and 60",
         more="The numbers 7001 to 7004 are also scenes of straight lumens of the twig experiment's verification."),
    dict(said="scan seeds 600100 to 600805 and 700100 to 700605", found="confirmed, with a limit",
         where="three_d/exp1/protocol/protocol.md:97; three_d/exp1/report/report.md:2295 and 2330",
         more="Not the whole ranges: 100 e + q with q from 0 to 5, 48 and 36 numbers. A 49th seed of the rule exists: 200100 (package eye 2001)."),
    dict(said="9000 to 9023 reserved for the fit of the instrument", found="confirmed, and not untouched",
         where="octa/design/instrument_v3/instrument_spec_v3.md:2384 and 3227; wt/merge_port/docs/validation.md:1622",
         more="9000 to 9007 are the fit eyes, 9000 to 9023 the calibration eyes. 9001 to 9004 were grown and rendered for round 2's renderer "
              "(octa/round2/judging/render/LOG.md:146)."),
    dict(said="the defaults of the command vessel_dataset (2001 to 2012)", found="confirmed",
         where="src/vivarium_eye_vessels/retina/dataset.py:96", more="2001 to 2014 were grown by the research stage, 2001 to 2008 as package eyes."),
    dict(said="the seed held in tests of the engine (11) and of the randomiser (779)", found="confirmed, and more",
         where="tests/test_retina_engine.py:35; tests/test_octa_randomise.py:644",
         more="Also held: the scans 70, 238, 7 and 319, the eyes 0 to 17, 23, 2, 204, 68, 5001 to 5040, and in the merge tree the eye 12 and the key of eye 6001."),
    dict(said="eyes looked at during design, among them 57, 5, 7, 3, 12, 31337, 123456, 6103, 6104", found="confirmed, every one",
         where="entries of these numbers", more="57 and 2001 (round 1 and the scouts), 5, 7, 3 (panels 2 and 3; small runs of the merge), 12 "
         "(the port's fixture eye, a picture sent), 31337 (two numerical environments; the tournament), 123456 (the default eye), 6103 and 6104 (E21's judge; a fault seen in 6104)."),
    dict(said="the anatomy of the seeds 0 to 1999 drawn for a statistic", found="confirmed, but it was a check and not the widest",
         where="merge_port/contact.json:284", more="A check of the named fields by the scouts of the merge. Anatomy alone was also drawn for "
         "0 to 2999, 1 to 4000 (twice), 1 to 1000, 0 to 999, 0 to 299, 0 to 219, 0 to 99, 5001 to 5040, 7001 to 7020 and 10000 to 10299."),
    dict(said="the seeds of the four blind panels of fundus drawings", found="confirmed, with ten seeds that the document does not name",
         where="docs/validation.md:1629 to 1632; judging_keys/round1 to round4", more="Panel 4 also showed 919, 5387, 86249, 7927, 104743 and "
         "1319, 6143, 99991, 7907, 15485863 (two other engines); panel 1 also 123456 for the legacy model."),
    dict(said="the eyes of the 2D training sets of the experiments E27 to E35", found="in part",
         where="octa/macula/transfer_by_trees/build/addendum.md:58; octa/tools/wf/few-labels-draws.js:32 and 34",
         more="6301 to 6324 and 6501 to 6524 by open texts; the experiments' own records are in a closed folder."),
    dict(said="designs for the second 3D experiment that proposed 6201 to 6208 and 8101 to 8452", found="confirmed",
         where="three_d/exp2_options/design_smallest/design.md:67; design_package/design.md:39 to 42; design_question/design.md:44 to 47",
         more="8101 to 8452 is no single range: eyes 8101 to 8130, 8201 to 8224, 8301 to 8312, tube fields 8401 to 8430, 8451, 8452. 6201 and 6202 are used."),
]
