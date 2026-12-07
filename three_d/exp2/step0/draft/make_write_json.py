"""Stamp the draft of the text of step 0 with the time of the clock, once, and write write.json.

    /opt/vev/bin/python -I -B make_write_json.py

It reads the clock, puts the time into the draft where the mark of the time still stands, counts
the words, takes the SHA-256 of the draft and writes write.json beside it. It reads nothing else,
grows nothing, makes no volume, trains nothing and scores nothing.
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEXT = HERE / "text_of_step_0.md"
MARK = "@@WRITTEN_UTC@@"

S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad"
T = S + "/three_d"

NUMBERS = [
    {
        "number": "one run of 16,000 steps; a look after every 1,000 steps, sixteen looks",
        "kind": "decided rule; the judged design",
        "from": "rule 1 of the step; " + T + "/exp2_options/memo/judgement.md, section 3, 'First, before any protocol'; memo/cost.py, line 87 (looks = 16)",
    },
    {
        "number": "22 eyes: 16 train, 2 set thresholds, 4 serve development; the 24 test eyes of the design do not exist here",
        "kind": "the judged design",
        "from": "judgement.md, section 3, 'Eyes'; memo/cost.json, the_first_step.eyes",
    },
    {
        "number": "136 volumes in 22 fields = 96 (16 eyes x 6 random) + 12 + 12 (2 eyes x 6, random and held) + 16 (4 eyes x 4 held)",
        "kind": "the judged design; the addition is arithmetic",
        "from": "memo/cost.py, line 84 (16 * 6 + 2 * 6 * 2 + 4 * 4, 'random of the training eyes; both families; held'); memo/cost.json, the_first_step.volumes = 136",
    },
    {
        "number": "eyes 558001 to 558016 (training), 385001 and 385002 (thresholds), 385003 to 385006 (development)",
        "kind": "decided rule for the ranges and 'lowest numbers first'; which of the six numbers set thresholds is a proposal",
        "from": "rule 5 of the step; " + T + "/seeds/seeds_register.md, 'Free for a new experiment' (training eyes 558001 to 558200, development eyes 385001 to 385100)",
    },
    {
        "number": "385035 and 385090 left out; 366001 to 366050 not used; 444001 to 444999 not touched",
        "kind": "decided rule",
        "from": "rules 3 and 5 of the step; the register, 'Free for a new experiment'",
    },
    {
        "number": "scan seed 100 e + q: 55800100 to 55801605 (96), 38500100 to 38500205 (12), 38500300 to 38500603 (16); closed scan seeds 44400100 to 44499999",
        "kind": "decided rule; the numbers are arithmetic",
        "from": "rule 5; " + T + "/exp1/volumes/families.json, scan.seed_per_field = 100; 3D-1's protocol, 2.3",
    },
    {
        "number": "family numbers 2 (random) and 3 (held); streams 0 to 4",
        "kind": "measured (a file)",
        "from": T + "/exp1/volumes/families.json, families.random.number, families.held.number, scan.streams; 3D-1's protocol, 12.2",
    },
    {
        "number": "training seed 90 (long run); 91 (rehearsal); generators [0, 90, 16000], [0, 91, 200], [0, 99]",
        "kind": "90: decided rule. 91: proposal. The generators: read from the code",
        "from": "rule 5; " + T + "/exp1/harness/train.py (generator_seed: [number, seed, steps] where steps is not 2,000; FIXED_SEED = 99); places.py (ARMS['R']['number'] = 0); the register lists as training seeds 0 to 4, 10 to 17 and 100 to 102 (entries T001 to T009) and neither 90 nor 91",
    },
    {
        "number": "558017 to 558020 and 385007 to 385010 set aside for a seed that the package refuses",
        "kind": "proposal",
        "from": "the next free numbers of the two ranges of the register",
    },
    {
        "number": "commit 8afc4d219422b5534d9229383d21939077735e21, committed 2026-12-06T03:57:53+00:00; tree 4c88768bdacc122b58e5163e266c206faf5b9623",
        "kind": "measured",
        "from": "git --no-optional-locks -C " + S + "/wt/eyes_8afc4d2 rev-parse HEAD; log -1 --format='%H %cI %s'; rev-parse 'HEAD^{tree}'; status --porcelain printed nothing (read again at 2026-12-06T08:41:41Z with the clock in the same command)",
    },
    {
        "number": "grower source: 52 files, digest bdb2da4ae3ac68f5aa58a10e3a587bc3c5b38109fa9a80025b49bda78f5af57f",
        "kind": "measured",
        "from": "in " + S + "/wt/eyes_8afc4d2/src: LC_ALL=C find vivarium_eye_vessels -type f | LC_ALL=C sort | LC_ALL=C xargs sha256sum | sha256sum (2026-12-06T08:41:41Z); no __pycache__ stood there",
    },
    {
        "number": "instrument copy: 43 files, digest 2e89998caa01cfb86c77e9f07c30adc115585b7a08c6337ebeadc32fa2258c9f; branch at f02855b",
        "kind": "measured",
        "from": "the same command in " + T + "/exp1/src_octa/src (2026-12-06T08:41:41Z); f02855b: 3D-1's protocol, 'Places'",
    },
    {
        "number": "SHA-256 of volumes.py, families.json, checks.py, joined.py, field_truth.py, tubes.py, nets.py, data.py, scores.py, scores_second.py, selftest.py, places.py, train.py, evaluate.py, make_cache.py, protocol.md, addendum_1.md, addendum_2.md",
        "kind": "measured",
        "from": "sha256sum on the files under " + T + "/exp1 (volumes/, truth/, harness/, protocol/); the three texts agree with their digest files",
    },
    {
        "number": "the maker's digest da11a0aee90f98a8e08533f9c7507b0446be797f8a5a3f377f65213bbb7a3a2c",
        "kind": "measured, and made again by arithmetic",
        "from": "sha256 of the text 'volumes.py:<9ea73257...>\\nfamilies.json:<aff170e9...>\\n' as volumes.maker_digest() forms it; the same in " + T + "/exp2_options/package/contact_b.json (maker_digest) and in exp1/COORDINATOR.md, A21",
    },
    {
        "number": "grid: 304 x 304 A-scans over 3 mm, 16 samples of 12.5 um to 200 um, 1,478,656 voxels, pitch 3,000 / 304 um",
        "kind": "measured (a text and a file)",
        "from": "3D-1's protocol, 2.2; families.json, grid",
    },
    {
        "number": "network of 88,869 parameters; window 16 x 64 x 64, batch 2; AdamW, weight decay 0.0001, top rate 0.002; 5 % warm-up, cosine to 1 %; loss weights 1, 0.5, 0.5; log every 50 steps; 64 fixed windows in 32 batches of two",
        "kind": "measured (a text and the code)",
        "from": "3D-1's protocol, 4.2 and 12.6; addendum 2, 1.6; exp1/harness/train.py (constants) and nets.py (PARAMETERS_3D)",
    },
    {
        "number": "800 steps of warm-up; the rate at 1.00, 0.55 and 0.01 of its top at the looks after 1,000, 8,000 and 16,000 steps",
        "kind": "arithmetic",
        "from": "train.py, rate_factor(step, 16000): int(0.05 x 16000) = 800; rate_factor(999) = 0.9996, rate_factor(7999) = 0.546, rate_factor(15999) = 0.01 (worked out for this text)",
    },
    {
        "number": "14.8 passes over 96 volumes in 16,000 steps; 23.6 passes over 30 volumes in 8,000 steps of 3D-1",
        "kind": "arithmetic; measured (a note)",
        "from": "16,000 x 2 x 64 x 64 / (96 x 304 x 304) = 14.77; " + T + "/exp2_options/dynamics/how_they_trained.md, 5.1, the table (23.6)",
    },
    {
        "number": "thresholds 0.05 to 0.95 in steps of 0.05; tie 0.002; the higher of two equally near 0.5",
        "kind": "measured (a text and the code)",
        "from": "3D-1's protocol, 4.2; addendum 2, 1.2; places.py (THRESHOLDS, THRESHOLD_TIE); evaluate.py (choose)",
    },
    {
        "number": "the two scorers agree to 0.000001",
        "kind": "measured (a text)",
        "from": "3D-1's protocol, section 6 ('the two must agree to 1e-6')",
    },
    {
        "number": "bounds of the checks: C1 0.95; C2 0.85, 0.5 and 10 %; C3 a quarter and a tenth; C4 0.5 and 0.05; 500 voxels and 5,000 A-scans as least numbers",
        "kind": "measured (a file)",
        "from": "families.json, checks; addendum 1, B.6 and E.2",
    },
    {
        "number": "one scan in five has r = 0; the chance that none of 12 has it is 0.07, and that none of 28 has it 0.002",
        "kind": "measured (a file); arithmetic",
        "from": "families.json, draws.noise_anew.chance = 0.2; 0.8 ** 12 = 0.0687; 0.8 ** 28 = 0.0019 (the 12 asked held scans and the 16 held scans of the development eyes)",
    },
    {
        "number": "C1 at G = 40 um: 0.919 to 0.937 at the corners, up to 0.948 at a point inside the ranges; one scan in 27 draws G above 37 um (0.0375); 0.60 for at least one of 24",
        "kind": "measured (a text); arithmetic",
        "from": "addendum 2, 6.1 (0.9190 to 0.9374; 0.9365 to 0.9482); G is log-uniform from 5 to 40 um (families.json, draws.G_um): ln(40 / 37) / ln(40 / 5) = 0.0375; 1 - (1 - 0.0375) ** 24 = 0.600 (for 12 scans it is 0.37)",
    },
    {
        "number": "base of U: 8,900 to 12,823 on the eight prototype fields; 5,382 on eye 2001 of the package",
        "kind": "measured (counts of geometry)",
        "from": "3D-1's protocol, 3.4; " + T + "/exp2_options/package/contact_b.json, truth.class_voxels_under_another_vessel_shown; what_it_can_supply.md, 1.5",
    },
    {
        "number": "the plan ends below a median base of 2,225 voxels, or with more than two of 22 eyes below 500",
        "kind": "proposal; judgement",
        "from": "2,225 = 8,900 / 4. 500: families.json, checks.least_voxels, and scores.py, LEAST_OF_A_PART (addendum 2, 6.3). 'A quarter', 'the median' and 'more than two of 22' are judgements of this text",
    },
    {
        "number": "spreads of U (row all) in 3D-1: 0.0114 between seeds, 0.028 between the two eyes, 0.063 between the scans of an eye",
        "kind": "measured (pilot information: spreads, no sign)",
        "from": T + "/exp2_options/pilot/what_a_successor_must_see.md, section 1, the first table",
    },
    {
        "number": "a word nine times in ten only 0.018 to 0.028 from a line; doubled 0.036 to 0.056; 0.03 between the default lines",
        "kind": "a number of the judged design (simulated draws, untested); arithmetic",
        "from": "judgement.md, section 3, the table 'How this design can still end without a yes or a no'; 2 x 0.018 and 2 x 0.028; 0.05 - 0.02 (rule 6)",
    },
    {
        "number": "the longer form is called for when R's own U moves by more than 0.03 from 8,000 to 16,000 steps; 0.016 and 0.032",
        "kind": "the judged design's proposal, kept; the arithmetic is this text's; a judgement",
        "from": "judgement.md, section 3, 'First, before any protocol' ('my proposal, about what one seed can show'); sqrt(2) x 0.0114 = 0.0161, twice that 0.0322",
    },
    {
        "number": "default lines 0.05 and 0.02",
        "kind": "decided rule (a default that the owner was given)",
        "from": "rule 6 of the step; " + T + "/exp2_options/memo/options_for_the_owner.md, question 2",
    },
    {
        "number": "hours: growing twice 0.24 to 0.37; truth 0.09 to 0.14; volumes 0.08 to 0.17; checks 0.16 to 0.25; counts 0.06 to 0.12; rehearsal 0.11 to 0.26; long run 1.20 to 1.38; looks 0.42 to 0.57; second scorer and gate 0.05 to 0.12; sum 2.4 to 3.4",
        "kind": "arithmetic on measured times; three parts are estimates and say so",
        "from": "growth 20 to 30 s (what_it_can_supply.md, 1.2); truth 14.7 s (contact_b.json, seconds_truth) to 23.3 s (exp1/harness/make_cache.log, field 6001); first scan 3.9 s (make_cache.log, last line) to 11.3 s (contact_b.json); further scan 1.8 to 3.1 s (the same two); check 1.6 s (contact_b.json, seconds_checks); a 3D step 0.26 to 0.34 s (how_they_trained.md, 'In short', 9); a training of 8,000 steps 2,161 to 2,482 s, thresholds 25 to 30 s for six scans, 30 to 47 s for twelve scored volumes (memo/cost.json, seconds_from_the_log, from exp1/harness/runs/queue.log)",
    },
    {
        "number": "1.7 to 2.2 machine hours by the judged design; 18 to 22 hours for its queue; 192,000 and 384,000 steps; half a day of building",
        "kind": "measured (a file); arithmetic; a judgement taken over",
        "from": "memo/cost.json, the_first_step.hours (1.67, 2.15), the_queue.hours (18.18, 22.18), the_queue.steps (192,000); 16 x (8,000 + 16,000) = 384,000; judgement.md, section 3, 'Built first'",
    },
    {
        "number": "without priority: a step 1.67 and 1.94 s, the long run 7.4 to 8.6 hours; a scored volume 5.9 to 6.5 s against 2.3 s (2.6 to 2.8 times), the looks 1.1 to 1.6 hours",
        "kind": "measured (a file); arithmetic",
        "from": T + "/exp1/harness/timing.json (earlier_measurements: step_3d_s_median 1.6694 and 1.9409, one_volume_s 6.524 and 5.906; evaluation.one_volume_s 2.308); 16,000 x 1.67 s and x 1.94 s",
    },
    {
        "number": "disk kept: volumes 150 to 190 MB, truth 29 to 33 MB, networks 169 to 198 MB, the rest 29 to 54 MB; sum about 380 to 475 MB; bound 600 MB",
        "kind": "arithmetic on measured sizes; the bound is a proposal and a judgement",
        "from": "1.1 to 1.4 MB a volume and 1.3 to 1.5 MB a truth file (memo/cost.py; exp1/harness/README.md, section 3); 7.7 to 9.0 MB a field (what_it_can_supply.md, 1.2); 88,869 x 4 bytes = 0.36 MB for the weights, 0.45 MB a run with its record (memo/cost.py); 0.17 to 0.45 MB for the marks of a volume (memo/cost.py; timing.json, bytes_of_the_answers_file 449,111)",
    },
    {
        "number": "8 GB floor; 8.3 GB before a job that writes more than 50 MB; 8.1 GB before every other job",
        "kind": "decided rule; numbers of 3D-1",
        "from": "rule 7; exp1/COORDINATOR.md, A15; addendum 2, section 5; exp1/harness/places.py (LEAST_FREE_GB_TO_WRITE, LEAST_FREE_GB_BEFORE_A_JOB)",
    },
    {
        "number": "11.4 GB free at 08:19:04 UTC on 6 December 2026",
        "kind": "measured",
        "from": "df -BM --output=avail / in one command with date -u: 11,392 MB at 2026-12-06T08:19:04Z",
    },
    {
        "number": "12 roles in the package at the commit, 13 in the frozen instrument",
        "kind": "measured (the code)",
        "from": "_ROLE_TABLE of retina/interchange.py in " + S + "/wt/eyes_8afc4d2/src (12 rows) and in " + T + "/exp1/src_octa/src (13 rows); the frozen octa/scene.py checks a role for its range and carries it, by a reading (grep for 'role')",
    },
    {
        "number": "1.6 %: a longer run at the step where a shorter one ended, in the loss of the batches",
        "kind": "measured (a note; training side)",
        "from": "how_they_trained.md, 'In short', 5, and section 3",
    },
    {
        "number": "rehearsal: three runs of 200 steps, weights kept after 100 and 200; the watcher every five minutes, processes above a fifth of a processor",
        "kind": "proposal",
        "from": "this text",
    },
    {
        "number": "4 processors, about 15 GB of memory",
        "kind": "decided rule",
        "from": "rule 7 (nproc gave 4 and free -m 16,087 MB in all at 2026-12-06T08:19:04Z)",
    },
]

PROPOSALS = [
    "An addendum to the text is written before the first look is made, or not at all (status). Reason: no rule may change once a level of R can be seen.",
    "nets.py and data.py stay byte copies; the step's scripts put the changed copy places_step0.py under the name 'places' in memory, and no file of the step is named places.py (2.3). Reason: rule 8 asks a new name for a changed copy, and both files import a module called places. The other way is to change the import line of both and give them new names too.",
    "385001 and 385002 set thresholds; 385003 to 385006 serve development (3.1). The rules give the range and the counts, not which number does what.",
    "Training seed 91 for the rehearsal (3.2). The register holds no training seed 91. Rule 1 asks a seed that the later test will not use; 91 is to be kept from it as 90 is.",
    "558017 to 558020 and 385007 to 385010 are set aside. A seed that the package refuses (no finished eye, or the field cannot be built) is replaced by the lowest of them and the refusal is written down; an eye that the package grows is never replaced (3.2, 3.3).",
    "Every one of the 22 eyes is grown twice, in two processes (3.4). The judged design says 'grown twice with the same digests' without saying how many.",
    "The checks are asked of the 24 scans of the two threshold eyes; printed and not asked for the 96 training scans (C1 to C4) and the 16 development scans (C1 to C3); each family must have a scan with r = 0 among the asked ones (4.3). 3D-1 asked the six scans of one threshold eye in each family and two scans with r = 0.",
    "A control: the six scans of eye 385001 in the family as_built, made in memory and not written, must fail C1, C2, C3 (ii) and C4, as 3D-1's gate asked of eye 6006 (4.3). Without it nothing shows that the checks can fail on eyes of the package. It adds a family to the step in memory; the coordinator should say whether rule 4 allows it.",
    "Check C4 and rule 2 (4.4): C4 is computed on threshold and training eyes only; its two inner numbers (the L of the best plain threshold, with and without the one-line rule) are dropped before anything is written or printed. If rule 2 is read to the letter, C4 goes out.",
    "The masks 'under another vessel' and 'the scan could show' are made a second time by the second scorer's own code and must be the same arrays (section 5); the count also holds numbers that the package note's table does not have (the base of U by kind, by band and by sample; class voxels without signal in any cell).",
    "With two threshold eyes the thresholds are set by the best mean over their twelve scans (6.2). 3D-1's protocol, 4.2, speaks of one threshold field.",
    "Printed beside the looks, read by no rule: the score without a threshold, the spreads of R's own U and L between eyes and between scans, the rate at each look, the ratios of the loss on the fixed windows at each doubling inside the run (6.2).",
    "Both scorers score every look; the rule of section 8 is not read while they disagree (6.2).",
    "The looks are made after the training has ended, from weights that the training kept after every 1,000th step; nobody opens a look before all sixteen are made (6.3).",
    "The rehearsal: three runs of 200 steps (A with weights kept, at nice 5; B without, at nice 15, which also says what a step costs without priority; C cut after step 100 and started again); the same digest of weights for all three; its scores sealed (6.4).",
    "The rule of 7.2: the plan ends when the median base of U over the 22 eyes is below 2,225 voxels, or when more than two eyes are below 500; between 2,225 and 8,900 the plan goes on with a fixed sentence. The numbers are judgements; the reasoning rests on an assumption that nobody has measured, and the rule was written with the one known count (5,382) in view.",
    "A list of faults that stop the step until the coordinator has decided in writing, and that do not end the plan by rule (7.4).",
    "The judged design's 0.03 is kept for the longer form, and its word 'moves by more than 0.03' is read as a rise of more than 0.03 from 8,000 to 16,000 steps. Added: the numbers p and d, four cases with fixed words, and what 'not monotone' means (the last look lies more than 0.03 below an earlier look from 8,000 steps on); a fall of more than 0.03 always stands in that case, and the run then calls for neither form by that sentence (section 8).",
    "A watcher writes the load and the busy processes every five minutes while the long run is under way (section 9, 10.3).",
    "The gate writes the lines of the later experiment as they stand in writing, with the time, before the long run starts; a line that changes after the first look is named as changed with a level in view (section 9).",
    "The bound of the step's folder is 600 MB (10.4).",
    "For the later protocol, which this text cannot fix: other development eyes than 385003 to 385006 for its own check of the move (section 12).",
]

DISAGREE = [
    {
        "place": "Check C4 of the maker and rule 2",
        "what": "Rule 2: no hand-written rule of 3D-1 is scored on any eye of the package. The step as decided runs the maker's checks C1 to C4. C4, as built (exp1/volumes/checks.py, c4), computes the L of 'rule 1 of the protocol' (the best of 40 levels on the signal) on the scan it checks and returns it as l_of_the_best_threshold and, per form, l_of_the_best_threshold_with_the_rule (families.json, checks_read.C4, names it so). The contact run on eye 2001 already wrote such a number into exp2_options/package/contact_b.json; it was not printed or read for this text.",
        "what_the_text_does": "Section 4.4: C4 only on threshold and training eyes, never on a development eye; the two numbers dropped before anything is written. Marked as a proposal for the coordinator to confirm; the other reading strikes C4.",
    },
    {
        "place": "The hours of the step",
        "what": "judgement.md and memo/cost.json: 1.67 to 2.15 machine hours. exp2_options/check.json (points_left, 4): 1.9 to 2.6 with a threshold at every look and the checks. This text: 2.4 to 3.4.",
        "what_the_text_does": "Section 10.1 gives its own count part by part and says why it differs: every eye grown twice, thresholds at every look, the checks on all 136 scans with the control, the rehearsal (one run at nice 15) and the second scorer. The owner was told 'about 2 machine hours'.",
    },
    {
        "place": "The commit and 'once the capillary code is merged'",
        "what": "The memo's default for its first question says the first step is taken 'once the capillary code is merged'. Rule 4 fixes the commit 8afc4d2 and a checkout that never moves. At 2026-12-06T08:41:41Z that commit was on the branch wip/merge-port, which had moved on (its checkout stood at 03bfb14), and it was no ancestor of the main checkout's HEAD (d450498).",
        "what_the_text_does": "Rule 4 wins: the eyes are those of the commit, whatever the development branch grows later (2.1); section 13 lists as not known whether that branch will grow the same bytes.",
    },
    {
        "place": "The words of the default lines",
        "what": "Rule 6: a gain of more than 0.05 is 'clearly more', one of 0.02 or less 'no more than a rule'. The memo that the owner has: '0.05 above the best method is \"clearly more\", within 0.02 \"no more\"'.",
        "what_the_text_does": "The text quotes rule 6. The two wordings differ in their words, not in their numbers.",
    },
    {
        "place": "One threshold field or two threshold eyes",
        "what": "3D-1's protocol, 4.2, sets a threshold by 'the best mean L on the threshold field' (one field, six scans). The judged design has two threshold eyes.",
        "what_the_text_does": "Section 6.2: the mean over the twelve scans of the two eyes. Marked as a proposal.",
    },
    {
        "place": "Amendment A10 and a rule that reads development scores",
        "what": "A10 asks that a rule for the number of steps reads the training side only. The judged design says that its own later check 'answers amendment A10 in writing', and in its section 1.4 that all three designs read scores of development eyes where A10 asked for the training side only and that 'none answers A10'. This step's rule for the longer form reads R's U on development eyes.",
        "what_the_text_does": "Section 12 says 'in part', names the clause that the step does not keep, and why.",
    },
    {
        "place": "Rule 8 and modules that are imported by name",
        "what": "Rule 8: a copy that has to be changed gets a new name. nets.py and data.py of the harness import a module called places, and places.py has to change (eyes, folders, bounds).",
        "what_the_text_does": "Section 2.3: places_step0.py is bound to the name 'places' in memory, so nets.py and data.py stay byte copies. Marked as a proposal.",
    },
    {
        "place": "The volumes name another experiment's protocol",
        "what": "Rule 4 keeps the maker unchanged. Its table names the protocol of 3D-1 and its two addenda, and the maker writes those digests into the physics of every volume. A new text cannot be named there without another maker's digest (what_it_can_supply.md, 4.4).",
        "what_the_text_does": "Section 2.2 says so; the step's own index and list of digests name this text.",
    },
    {
        "place": "The second scorer's own 'the scan could show'",
        "what": "exp1/harness/scores_second.py makes that mask through scene.legacy_network, the adapter for old networks; the maker reads a network of the package through the door of the format. The role tables differ (12 roles at the commit, 13 in the frozen instrument).",
        "what_the_text_does": "Section 5 uses the difference as a test: both makings must give the same array for every eye. It was not tried on an eye of the package; by a reading of the frozen code it should run.",
    },
    {
        "place": "Rule 1 and the rehearsal",
        "what": "Rule 1: only arm R is trained, one run of 16,000 steps. The gate that the step was asked to have includes 'a short rehearsal run with two looks', and showing that a run with looks trains to the same weights needs more than one run.",
        "what_the_text_does": "Section 6.4: three runs of 200 steps with seed 91, called a trial of the code and no training of the step; their scores sealed.",
    },
    {
        "place": "The look at 8,000 steps",
        "what": "The judged design reads R's own U 'between 8,000 and 16,000 steps' in one run of 16,000. In 3D-1's training the schedule is stretched over the run (train.py, rate_factor), so the look at 8,000 steps is taken at 0.55 of the top rate and is not the end of a training of 8,000 steps, which is what the later experiment would read.",
        "what_the_text_does": "The rule is kept as judged (rule 1 allows one run); section 13, point 3, says what the look is not.",
    },
    {
        "place": "'Moves by more than 0.03'",
        "what": "The judged design's rule for the longer form says that R's own U 'moves by more than 0.03 between 8,000 and 16,000 steps'. Read to the letter, a fall of more than 0.03 would call for the longer form as a rise does. No rule of the step and no file decides between the two readings.",
        "what_the_text_does": "Section 8.1 reads 'moves' as a rise; a fall of more than 0.03 gets the words 'not monotone' and calls for neither form (8.2). Marked as a proposal.",
    },
]

NOT_KNOWN = [
    "How the spread of U between eyes and scans grows as the base of U shrinks. Nobody has measured it; the rule of 7.2 rests on an assumption (all spread is counting noise) that is the least favourable case and is marked so.",
    "How many voxels the base of U has on more than one eye of the package (one eye: 5,382), and whether the random and the held family pass C1 to C4 there (one random scan of one eye passed; no held scan was checked). The step measures both.",
    "Whether a scan with a long grain (G above 37 um; 0.60 chance that one of 24 asked scans draws it) fails C1 on an eye of the package. If it does, rule 7.1 ends the plan.",
    "Whether check C4 may be computed at all under rule 2 (the coordinator's to say).",
    "How near two looks of one run lie to each other in U. The 0.03 of section 8 is held against the spread between separate trainings of 3D-1 (0.0114), which is of other eyes, other lengths and separate runs.",
    "What a look at 8,000 steps inside a run of 16,000 says about the end of a training of 8,000 steps, for a score on new eyes. For the loss of the batches 3D-1 gives 1.6 %; for the loss on the fixed windows and for scores, nothing.",
    "Whether the second scorer's own making of 'the scan could show' runs on a network of the package (it was not tried), and whether it gives the maker's array.",
    "Whether the training and the looks give the same numbers to the last digit in two processes on package volumes (3D-1 showed the same weights twice on 30 steps of prototype eyes).",
    "The memory of a training that holds 96 volumes and the truth of 16 fields (3D-1 held 30 volumes of 5 fields; what_it_can_supply.md, 4.2, says it was not measured). The step records it.",
    "What a step costs today at nice 5 and at nice 15. The hours of section 10 are those of 3D-1's queue; no run of 16,000 steps was ever made.",
    "Whether the Python with PyTorch still stands where 3D-1 used it (S/octa/eval/venv/bin/python). That folder was closed to the writing of this text and was not listed or opened; the text takes the place from 3D-1's protocol and start script.",
    "Whether the folders that were closed to the register hold one of the step's numbers. The register asks that its search is run there before a text that takes the numbers is fixed.",
    "Whether the source of A10 holds a reason for 'the training side only'. What was passed on of it gives the reason for 'trained out' and none for the number 0.95.",
    "When the merge reaches the development branch and whether that branch then grows the bytes of 8afc4d2; whether the tests of that commit pass.",
    "Whether the eyes of the package differ from the prototype eyes in what a network can learn of them. The step shows R's level on four development eyes and nothing against a rule.",
    "The lines that the owner will set and the form that the owner will choose.",
]

RUN = [
    "Read only. Files read: judgement.md, cost.py, cost.json, options_for_the_owner.md and numbers.md (exp2_options/memo); check.json (keys points_left, for_the_coordinator); what_it_can_supply.md, contact_a.py, contact_b.py, contact_d.py and chosen keys of contact_a.json and contact_b.json (not the number of C4 there that is the score of a threshold); how_they_trained.md; what_a_successor_must_see.md (head and section 1); seeds_register.md, chosen keys of register.json, register_work/search_range.sh; of 3D-1: protocol.md (sections 1 to 6, 8 to 12, A.8 to A.11), addendum_1.md (head, A.11, A.13 to A.17, B.1 to B.4, B.6, B.7, C, D, E), addendum_2.md (head, 1, 4, 5, 6.1, 6.2, 7, 8, 9), COORDINATOR.md (A1 to A25 and the record of the start), DISCLOSURES.md, the code of volumes/ (volumes.py in parts, checks.py, joined.py, field_truth.py, trial_eyes.py, families.json), truth/tubes.py (head), harness/ (train.py, data.py, nets.py, places.py, evaluate.py, make_cache.py, scores.py and scores_second.py in parts, README.md sections 1 to 6, timing.json, time_step.log, start_queue.sh, first and last lines of make_cache.log), harness/runs/queue.log (start and end lines of jobs); of the frozen instrument octa/scene.py (the adapter) and retina/interchange.py (the role table); of the grower retina/capillaries.py (unfinished, the signature of network), retina/network.py, retina/interchange.py, docs/model.md (the four lines).",
    "Commands, all read only: sha256sum on the files named in section 2; find | sort | xargs sha256sum | sha256sum over the two sources; git --no-optional-locks rev-parse, log -1, status --porcelain, worktree list, merge-base --is-ancestor, branch --contains; df, uptime, nproc, free, du on code folders; a few lines of Python arithmetic (the rate at each look, the passes, 0.8 ** 12, the chance of a long grain). Every digest of section 2 was taken a second time at 2026-12-06T08:55:20Z, with the commit and the clean tree of the grower, and all agree with the text; the two quotes of section 12 and the quote of the note on the trainings were held against their sources with line breaks set aside.",
    "Not done: nothing of the step was built; no eye was grown; no volume was made; nothing was trained or scored; the drawn numbers of the step's scans were not worked out; no closed folder was opened, listed or searched; of harness/runs only queue.log was read; no file outside the folder of the draft was changed.",
]


def main() -> None:
    stamp = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
    written = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    text = TEXT.read_text()
    if MARK in text:
        text = text.replace(MARK, stamp)
        TEXT.write_text(text)
    words = len(text.split())
    result = {
        "written_utc": written,
        "text": str(TEXT),
        "words": words,
        "numbers_and_where_each_comes_from": NUMBERS,
        "proposals_of_mine": PROPOSALS,
        "places_where_sources_disagree": DISAGREE,
        "not_known": NOT_KNOWN,
        "text_sha256": hashlib.sha256(TEXT.read_bytes()).hexdigest(),
        "what_was_run_for_this_text": RUN,
    }
    (HERE / "write.json").write_text(json.dumps(result, indent=1) + "\n")
    print(written, words, result["text_sha256"])


if __name__ == "__main__":
    main()
