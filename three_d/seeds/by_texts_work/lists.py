"""The lists that stand beside the entries: what was heard of and not found, numbers that look
like seeds and are none, what was searched and what was not, and what could not be determined."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import E1, E2, REPO, S, s  # noqa: E402

O = S + "/octa"
TT = O + "/macula/transfer_by_trees"
PROT = E1 + "/protocol/protocol.md"

HEARD_OF_NOT_FOUND = [
    {
        "numbers": "2013, 2014",
        "kind": "eye",
        "said_by": "the log of experiment E33: 'Searched the scratchpad for every four-digit eye seed in logs, "
        "code and file names: ... 3001 to 3006, 2001 to 2014 and scattered others are in use'",
        "sources": [s(TT + "/build/log.md", 57, "3001 to 3006, 2001 to 2014 and scattered others are in use; no file names an eye 65xx and the only")],
        "why_not_found": "No text that I opened says what used the eyes 2013 and 2014 (2001 to 2012 are the "
        "data set's default seeds). The builder searched code and file names as well, and folders that are "
        "closed to this reader.",
    },
    {
        "numbers": "'scattered others' (four-digit eye seeds)",
        "kind": "eye",
        "said_by": "the same sentence of E33's log",
        "sources": [s(TT + "/build/log.md", 57, "3001 to 3006, 2001 to 2014 and scattered others are in use")],
        "why_not_found": "Not named. Single four-digit eye seeds that the texts name are entries of this list "
        "(3011, 4242, 2718, 1234, 4096, 5387, 6143, 7907, 7927, 1013, 2237, 4099, 1319 and others).",
    },
    {
        "numbers": "the eyes of E27, E27b, E27c, E27d and E35's own records",
        "kind": "eye",
        "said_by": "the task (the eyes of the 2D training sets of the experiments E27 to E35)",
        "sources": [s(O + "/tools/wf/RUNS.md", 126, "the best by test were r2_sprouts_loss_inner_large2 / r2_units_loss_inner_large2 (OCTA-500)")],
        "why_not_found": "The folders of these experiments (octa/eval/few_dev, few_rate, few_equal, draws, "
        "larger) are closed to this reader. From open texts: their simulated sets are round 2's and the "
        "grader's sets on the eyes 6301 to 6324 (entry '6301 to 6324'); E27d's task text names the set U of "
        "E33, 'eyes 6501 to 6524'; for E35 the run notes name 'U + null and random curves + a second draw "
        "(seed 20261204)' (entries '6501 to 6524', '7501 to 7524', '8501 to 8524', '20261204'). No open text "
        "lists the sets of E35 by eye, and its task text is not among the workflow scripts.",
    },
]

NOT_SEEDS = [
    {
        "numbers": "7001 to 7009",
        "what": "stream numbers of the instrument's random numbers (randomise.STREAMS: plan, strips, speckle, "
        "tail, noise, texture, floaters, randomise, plateau), not seeds. THE SAME NUMBERS ARE SEEDS ELSEWHERE: "
        "7001 to 7006 are the tube fields of 3D-1, 7001 to 7020 had their planned zone computed in the check of "
        "E21, and the eyes 7008 and 7009 were grown there.",
        "sources": [
            s(REPO + "/src/vivarium_eye_vessels/octa/randomise.py", 91, "\"plan\": 7001,"),
            s(REPO + "/CLAUDE.md", 90, "`STREAMS` numbers the nine streams of random numbers of the whole instrument (7001 to 7009:"),
        ],
    },
    {
        "numbers": "7101 to 7103",
        "what": "stream numbers of the command octa_dataset (DATASET_STREAMS: scan 7101, fixation 7102, side "
        "7103), not seeds. THE SAME NUMBERS ARE EYES ELSEWHERE: 7101 to 7112 were set aside and 7113 to 7124 "
        "grown as eyes by the judge and checkers of E37.",
        "sources": [s(REPO + "/src/vivarium_eye_vessels/octa/dataset.py", 225, "DATASET_STREAMS: dict[str, int] = {\"scan\": 7101, \"fixation\": 7102, \"side\": 7103}")],
    },
    {
        "numbers": "1000",
        "what": "acquire.CELL_KEY, added to the number of a depth cell in the key of its random numbers; a key, not a seed",
        "sources": [s(REPO + "/src/vivarium_eye_vessels/octa/acquire.py", 220, "CELL_KEY = 1000")],
    },
    {
        "numbers": "0 to 46",
        "what": "stream numbers of the tissue's randomness (tissue.STREAMS: 47 names numbered from 0), not seeds",
        "sources": [s(REPO + "/CLAUDE.md", 74, "`STREAMS`: 47 names numbered from 0")],
    },
    {
        "numbers": "10301 to 10500",
        "what": "identifiers of real eyes of OCTA-500 (3 mm set; 10301 to 10440 training part of the 2D harness, "
        "10441 to 10450 its validation part, 10451 to 10500 kept for the end; stage R of 3D-1 names 10301 to "
        "10310 as settling eyes and 10311 to 10450 for its first reading). Not seeds, and no eye of the model.",
        "sources": [
            s(E1 + "/protocol/addendum_1.md", 283, "Eyes 10311 to 10450 for the first reading. Eyes 10301 to"),
            s(REPO + "/docs/validation.md", 179, "10301 to 10440"),
        ],
    },
    {
        "numbers": "the words of keys: [e, q, family, stream] with family 0 to 3 and stream 0 to 4; [arm, seed] "
        "with arm numbers 0 to 6; [arm, seed, 4000] and [arm, seed, 8000]",
        "what": "keys of the generators of 3D-1 beside a seed: the numbers of a family, a stream, an arm and a "
        "number of steps are no seeds",
        "sources": [
            s(PROT, 101, "`numpy.random.default_rng([e, q, family, stream])`, with family 0 as built, 1 fixed, 2 random,"),
            s(PROT, 1229, "| arm numbers | R 0, N 1, X 2, Z 3, H 4, 2D-V 5, 2D-P 6 |"),
        ],
    },
    {
        "numbers": "01 to 15 (HRF photographs, frames 01_h to 15_h); 1 to 55 (traced regions of Giarratano et "
        "al.); 01 to 39 (pictures of ROSE-1)",
        "what": "numbers of real pictures and regions in the answer keys of the panels, the label sets and the "
        "documents; not seeds",
        "sources": [
            s(S + "/judging_keys/round4/bw_key.json", 3, "\"source\": \"hrf:02_h\","),
            s(REPO + "/CLAUDE.md", 184, "the pictures 01 to 25 of the training folder of ROSE-1, the regions 1 to 21 of the traced regions of Giarratano et al. 2020"),
        ],
    },
    {
        "numbers": "159, 47 and rows of scores such as 102/81/108/100/159/95/90/203",
        "what": "scores of the earlier model that the changelog writes after the word 'seed' ('Spec seed 159 -> "
        "15', 'per seed 102/81/...'): scores of a seed, not seeds",
        "sources": [
            s(REPO + "/CHANGELOG.rst", 1597, "percentile (thick share 0.087 -> 0.055). Spec seed 159 -> 15"),
            s(REPO + "/CHANGELOG.rst", 1612, "117.3 -> 25.6 (per seed 102/81/108/100/159/95/90/203 ->"),
        ],
    },
    {
        "numbers": "7315828, 8894286 and other numbers of seven digits in the run notes",
        "what": "commit ids that happen to hold digits alone (wip/octa-instrument at 7315828; commit 8894286), not seeds",
        "sources": [
            s(O + "/tools/wf/RUNS.md", 201, "- **Small fixes of the capillary base: MERGED AND PUSHED.** Branch wip/cap-small-fixes, commits 8894286 and"),
        ],
    },
    {
        "numbers": "hash seeds 0, 4242, 11, 77, 3, 97, 1234, 101, 20261203",
        "what": "values of the hash seed of fresh Python processes (to show that a build does not depend on "
        "it), in the judge of E21's two designs and the check of the engine study; they seed nothing of the model",
        "sources": [
            s(O + "/macula/judge/judge_answer.md", 571, "the two 3 mm fields against each other (hash seeds 0, 4242, 11)"),
            s(O + "/macula/judge/judge_answer.md", 573, "| **An eye neither builder used, 6103**: the same three fields (hash seeds 3, 97, 1234)"),
            s(O + "/macula/engine_verify/log.md", 48, "instrumented == plain (hash seeds 101 and 20261203)."),
        ],
    },
    {
        "numbers": "OCTAGON eye 0, eye 5, eye 11 and the like",
        "what": "numbers of real eyes of a public set beside which builders held their pictures; not seeds",
        "sources": [
            s(O + "/round2/lobules/log.md", 75, "R (through the instrument, beside OCTAGON eye 0): superficial slab crowded with long straight lines"),
            s(O + "/round2/lobules/log.md", 242, "beside OCTAGON eye 11 the real superficial slab shows rows of parallel capillaries"),
        ],
    },
    {
        "numbers": "41011 to 41013, 41101 to 41124, 51001 to 51033, 52001 to 52012, 777",
        "what": "stream numbers and a key of the capillary prototypes (design 'units', the round 3 pattern, the "
        "macula design 'branches', the nerve-fibre bed), which the package replaced by tissue.STREAMS; not seeds",
        "sources": [
            s(O + "/design/v3/log.md", 31, "the numbers 51001 to 51033, and 777 for the key of a bed."),
            s(O + "/design/units/design.md", 94, "one number per tissue site (`[seed, 41011..41013]`)"),
            s(O + "/design/v3/port_map.md", 86, "| `STREAMS` (41101 to 41124) | `tissue.STREAMS`"),
            s(O + "/macula/branches/design.md", 185, "| hashes | streams 52001 to 52006 | end, priority, feed, drain, vortex, wave |"),
        ],
    },
    {
        "numbers": "9000 in 'PLEX Elite 9000'",
        "what": "the name of a device (Zeiss PLEX Elite 9000) in the specifications, not the seed 9000",
        "sources": [s(O + "/design/instrument_v3/instrument_spec_v3.md", 107, "Elite 9000, CC BY 4.0), the Edmond controls (taken to be AngioVue HD 6 mm; CC0), the Edinburgh regions of")],
    },
    {
        "numbers": "30334420",
        "what": "the number of a figshare record (the raw research volume), not a seed",
        "sources": [s(O + "/tools/wf/RUNS.md", 113, "the raw volume (figshare 30334420) states no licence")],
    },
]

COULD_NOT_DETERMINE = [
    "3D-2, the memo's judgement: 'The test seeds are worked out from the digest of the fixed protocol' and '16 "
    "eyes train ... 2 eyes set thresholds, 4 serve development, 24 test': no seed is named (" + E2 + "/memo/judgement.md, "
    "lines 184 to 188). The first step ('the 22 eyes that are no test eyes are grown', line 213) names none either.",
    "3D-2, design 'on the package's own eyes', Stage 0: 'one run of R with 16,000 steps on a seed of its own' "
    "names no seed (" + E2 + "/design_package/design.md, line 103); the run notes ask that 'the long run takes a seed "
    "that the test will not use' (RUNS.md, line 5375).",
    "3D-1, stage R (not run): the draws of real volumes are seeded with the CRC-32 of texts ('3d1|r1|', "
    "'3d1|k=..|draw=..'), whose numbers no text gives (protocol.md, lines 847 and 890).",
    "Which eyes are 'the 120 eyes of the calibration' of the caliber trait: 60 are the seeds 1001 to 1060; seed "
    "45234 is another; the rest is not said (docs/model.md, lines 519 and 520; docs/validation.md, line 1229).",
    "Which 'four other eyes' the twig anchor and the spread of couples were set on before panel 4 "
    "(docs/validation.md, line 1915), and which 'twelve eyes' were grown with AVX-512, AVX2 and SSE4.2 "
    "(docs/model.md, line 1066).",
    "Which '300 eyes that are not grown' the attacker of capillary specification 2 counted "
    "(octa/design/judging/spec_attack.md, line 22).",
    "Which 14 eyes 'of the default plexus' the check of the engine study put on the anatomy card "
    "(octa/macula/engine_verify/engine_verify.md, line 38).",
    "Whether the builders and judges of round 3's stages (E20, E25, E32, E36, E37) kept to the eyes that their "
    "task texts and the run notes name, and which further eyes they built: their logs and reports lie in "
    "octa/round3, which is closed to this reader.",
    "Whether a second judge of E37 ran on the eyes 7101 to 7112 that the coordinator set aside for it (RUNS.md, "
    "lines 1379 and 1386).",
    "Which acquisition (noise) seeds E28's checker and E21's builders used beyond what the texts say ('one "
    "acquisition each', 'seeds 2 and 3'), and the noise seeds of the pictures of E36 and E37.",
    "Which tiles of the instrument designs' panel were rendered again with a raised noise seed (the record "
    "renders.json was not opened; the texts give two cases and counts).",
    "What E35's 'second draw (seed 20261204)' seeds, and the seeds of the null set and of the random curves of "
    "E27 to E35 (their folders are closed).",
    "Whether anybody ran the documents' example commands as written (vessel_dataset --seeds 1-40,77; "
    "octa_dataset --eyes 0-99; vnv_blind_panel tiles --seeds 21,22,23 --av-seeds 24,25).",
]

SEARCHED = [
    "The run notes octa/tools/wf/RUNS.md: every line with the word seed (93), every line with an eye number, "
    "and every bare number from 100 up tallied and read where it could be a seed; the sections of each experiment "
    "that names eyes were read.",
    "3D-1 (three_d/exp1): protocol.md, addendum_1.md, addendum_2.md, COORDINATOR.md, DISCLOSURES.md, "
    "report/report.md, truth/README.md, volumes/README.md, the notes of gate/, followup/ and reading/README.md "
    "(by seed and eye mentions); of the harness the top-level constants of places.py, run_queue.py and train.py.",
    "3D-2 options (three_d/exp2_options): the three designs, memo/judgement.md, numbers.md, "
    "options_for_the_owner.md, package/what_it_can_supply.md, texts/what_follows.md, "
    "pilot/what_a_successor_must_see.md, dynamics/how_they_trained.md, review_feasibility/findings.md.",
    "three_d/spec_truth (all .md by seed and eye mentions; three scripts that the specification's counts point to), "
    "three_d/design_t, design_u, judge, scope, pictures (scripts, by seed mentions), the records of the "
    "truth-volume build run under scratchpad/truth_volume (top level).",
    "octa/design (capillary and instrument specifications v1 to v3, the three capillary designs, the judges and "
    "panels of both), octa/pilot, octa/grader, octa/macula (harness, dissolve, branches, judge, engine, "
    "engine_verify, bounded with its two checkers, transfer_by_trees), octa/twigs, octa/continuity, octa/forms, "
    "octa/round2: every .md and .txt by a map of seed and eye mentions (scan.py), then the lines read.",
    "The repository (development branch): CLAUDE.md, README.rst, CHANGELOG.rst, docs/model.md, "
    "docs/validation.md, docs/comprehensive_review.md, the default seeds of the commands, and the named "
    "constants of the tests that the documents point to.",
    "The worktree wt/merge_port (read only, no git command): docs/model.md, docs/validation.md, CHANGELOG.rst, "
    "CLAUDE.md, README.rst; the worktree wt/truth_volume: the same files (they name no seed beyond the "
    "development branch's).",
    "Three hunts for misses over the .md files of these places, with the first version of this list in hand: "
    "every number beside the words seed, eye, field or a seed option; every bare number from 5000 to 9999; every "
    "range 'a to b' of numbers of equal length written across a line break. The last found the numbers 8501 "
    "to 8524; the others found only counts, real identifiers and stream numbers.",
    "The task texts of the experiments, as the workflow scripts hold them (octa/tools/wf/*.js and "
    "from_session/*.js, without the copies of before a restart): by a map of seed and eye mentions, the lines read.",
    "The scouts' record of the port merge (scratchpad/merge_port/contact.json), the answer keys of the four "
    "fundus panels (scratchpad/judging_keys), the deck's slides (deck_brief/project/slides/*.html) and its "
    "picture scripts (deck_brief/pics/code/grow_eyes.py, render_field.py).",
]

NOT_SEARCHED = [
    "The closed places: octa/round3, octa/eval, octa/data, three_d/exp1_kept, three_d/depth_forms, and in "
    "three_d/exp1/harness the folders cache, cache_few, runs_trial, kept_for_the_record, every answers_own and "
    "test_answers_own, and rules_trial.log. Nothing in them was opened, listed or searched.",
    "three_d/exp1/harness/runs (the records of the queue), three_d/exp1_moved_out and torch_processes.log: not "
    "read (the texts say what the queue ran). To be exact about one thing: the three hunts for misses passed a "
    "pattern over every .md, .txt and .rst file under three_d/exp1 outside the closed folders, and the hunt for "
    "ranges over its .json files of up to 2 MB as well, the records of the queue among them if they are of that "
    "kind; it printed seven lines of three_d/exp1, all of the protocol, addendum 1 and followup/step11, and none "
    "of harness/runs or report. No score was looked at.",
    "octa/restricted (arrays derived from real pictures), octa/research, octa/dl_imaging, octa/rawlaw, "
    "octa/licences, octa/tools_depth_flow, octa/tools_imaging: literature and real data, not searched for seeds.",
    "The other folders of the scratchpad (work folders of packages, reviews and merges: port_*_work, octa_*_work, "
    "wp*, fix_*, review_*, check*, docs_*, dataset, dsw, ds10, nasal, closing, tournament, judging/round*, "
    "rater_*, backup, the other worktrees under wt/): not searched. They hold the records of builders and "
    "reviewers, where a seed may stand that no text of the places above names.",
    "JSON records of results (the *_result.json and *_from_journal.json files, the args/ of the workflow "
    "scripts): not searched, but for the files named above. The task text of E35 (the larger network) is not "
    "among the workflow scripts of octa/tools/wf.",
    "Code as such: the reader by the code has it. Scripts were opened only where a text gave a count of eyes "
    "without their numbers.",
    "No picture, array, weight or score was opened.",
]
