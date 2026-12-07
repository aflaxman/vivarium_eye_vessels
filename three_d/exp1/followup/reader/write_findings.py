"""The reader's findings, as data for write_result.py."""

from __future__ import annotations

import json
from pathlib import Path

R = Path(__file__).resolve().parent
P = str(R.parents[1])
V, H, F = f"{P}/volumes", f"{P}/harness", f"{P}/followup/reader"

findings = [
    {
        "severity": "weakens a reading",
        "where": f"{H}/run_queue.py, decided_cut (lines 456 to 491) and the option --cut of main; {H}/start_queue.sh; addendum 1, A.15 point 4 and E.4, row 'harness/budget.txt'",
        "what": "A cut can be decided in two ways that addendum 1 does not have. (a) run_queue.py --cut N cuts with no budget file, at a start or a restart, until the first job on the test eyes starts. (b) budget.txt is read before every job, so a file that is written or changed after the queue has started is taken, and its hours run from the moment the queue first sees it. Addendum 1 says: hours written by the coordinator before the queue, and 'Without that file nothing is cut'. A cut turns a word of S3 or S4 into 'not decided' (X cut: S3 cannot pass; seeds 1 and 2 of Z or of N cut: not decided). So a person who has seen the training losses and the word 'trained out' can still choose which readings get a word. No score is in view then, and a cut can earn no pass and no fail. The reader of the draft of addendum 2 found the same (its finding 7), and amendment A19, point 5 (07:21 UTC), has settled it: no cut by hand, a budget that appears or changes later is refused. It is not built yet.",
        "how_shown": "Read in the code: 'cut = max(least, held.get(\"cut\", 0))' takes --cut without the file; 'hours = float(BUDGET.read_text().split()[0])' is read at every call; 'started = held.get(\"queue_started_s\", time.time())' is first written when the file is first seen. harness/DEPARTURES.md, points 13 and 38, say 'before each job' and name --cut. Shown on the harness's own function, with no queue started and nothing written ({F}/cut_by_hand_shown.py, 07:43 UTC): run_queue.decided_cut gives 0 cuts with no budget file, 3 cuts when 3 are asked by hand with no budget file, and 6 cuts for a budget of 0.01 hours that appears afterwards.",
        "fix": "The stage that brings addendum 2 in builds A19, point 5: the queue writes at its first start whether budget.txt stood and its number, refuses a later file or change, and has no option to cut by hand; a test for each. Addendum 2 carries the sentence. Needs the protocol's word, and has it in A19.",
    },
    {
        "severity": "weakens a reading",
        "where": f"{V}/checks.py, c2, part (c); addendum 1, B.6 (C2 (c) and 'A family whose drawn scan fails a check is a fault of the range'); {H}/gate.py, verdict_of_the_checks, which reads eye 6006 only",
        "what": "A drawn training scan of arm N fails C2 (c) by the letter of B.6. Tube field 7001, scan 1, random family (instrument seed 700101, generator [7001, 1, 2, stream], r 0.877, p 1.325): the largest noise over the samples whose centre lies in the outer zone has 0.8975 of the mean of the chain's zone noise, where 0.90 is asked. Tube field 7006, scan 2, reads 0.9001. On the eyes the same check reads 0.933 to 0.982 (below). The cause is geometry, as the reader of the draft of addendum 2 says (its finding 2): in a tube field the lower border of the outer zone is one plane 1.1 um into the last sample, and the zone's largest part often lies in that sample, whose centre is outside. So the maker's sentence 'the formed families pass C1 to C4 in every scan' holds for the eyes it made and not for a tube field. The gate reads eye 6006 and would not see it. Amendment A19, point 8, has settled it: (c) is asked of the scans that the gate reads and printed, not asked, in a tube field; no rule and no range changes.",
        "how_shown": f"My own check, written from B.6 ({F}/reader_checks.py, run by {F}/run_reader_checks.py on the two tube fields of {H}/cache_few; output {F}/checks_by_the_reader_tube_fields.json): 0.8975 with SD 0.993 for field 7001 scan 1, 0.9001 with SD 0.9938 for field 7006 scan 2. The maker's own check on the same made scans gives the same digits (largest difference 3e-16) and says C2 (c) fails for the first.",
        "fix": "Needs the protocol's word: addendum 2 says what A19, point 8, decides, with the two numbers. The builder of the gate prints C2 (c) for one scan of every tube field beside the checks, so that the report can give it. Nothing is drawn again.",
    },
    {
        "severity": "wording or housekeeping",
        "where": "addendum 1, B.6 ('So the room at the long end of G is 0.01 to 0.03') and section F; the maker's twelve corners (volumes/corners.py), which hold no corner with the short end of D",
        "what": "C1 has less room at the long end of the grain than the fixed text says, at a point inside the ranges that is no corner. With G = 40 um, a fade of 15 um, W = 9 um and m = 0.3, every other number as drawn, C1 reads 0.9365 to 0.9482 on ten scans of eyes 6001, 6002, 6003, 6005 and 6006 and 0.935 to 0.939 on tube fields 7001 and 7006: the room is 0.002 to 0.015, not 0.01 to 0.03. The largest is eye 6005, scan 5 (generator [6005, 5, 2, stream]): 0.9482, on pairs of 62,000 to 90,000 voxels in samples 13 to 15, so it is a level and not chance. The gate's eye 6006 reads 0.011 lower than eye 6005 at the same numbers. Of the drawn scans the largest C1 is 0.9317 (eye 6005, scan 4, random, G = 35.7 um, D = 16 um), above the 0.918 that the maker reports for G = 39.1 um. No scan that I made fails. A scan of a test eye or of a tube field that draws G near 40 um with a short fade is checked by nobody.",
        "how_shown": f"{F}/c1_at_long_grain.py (the maker as it stands, its table changed in memory as corners.py does it; my own C1 beside the maker's, equal to four digits): outputs {F}/c1_at_long_grain.json, c1_at_long_grain_other_numbers.json, c1_at_long_grain_short_fade.json and c1_at_long_grain_tube_fields.json. The drawn scans: {F}/checks_by_the_reader_extra.json.",
        "fix": "Addendum 2: an erratum for the sentence on the room, with these numbers; no range is moved for it and nothing is drawn again. For the gate's builder: print from stream 0 the drawn numbers of all 222 scans (this opens no eye), so that a scan with G above 38 um and a fade under 30 um is seen before the trainings. Whether the rows of the test eyes may be printed is the coordinator's word (amendment A14).",
    },
    {
        "severity": "wording or housekeeping",
        "where": f"{H}/make_cache.py line 158; {H}/gate.py, step_protocol (lines 108 to 126) and step_cache (line 240); {H}/places.py, addenda_in_force (lines 207 to 226); amendment A12, point 3; the head of addendum 1",
        "what": "The cache maker and the gate ask only that READY_FOR_THE_CACHE.md exists. They do not read which addenda it names with their digests. For the harness an addendum is in force when its digest file stands (its reading 41); for A12, point 3, and for addendum 1's head it is in force when the coordinator's file names it. A READY file that names another set of addenda than the digest files and the maker's table would not be noticed.",
        "how_shown": "Read in the code: places.READY.exists() is the only use (gate.py lines 122, 124, 233, 240; make_cache.py line 158). The gate writes the file's SHA-256 into gate.json and holds it against nothing.",
        "fix": "Builder: the gate and make_cache.py read the digests that READY_FOR_THE_CACHE.md names and ask that they are exactly those of the addenda with digest files and of the maker's table. Addendum 2 says in one sentence which of the two makes an addendum 'in force'.",
    },
    {
        "severity": "wording or housekeeping",
        "where": f"{V}/checks.py, same_as_next (line 328) and c2 with volumes.chain (volumes.py lines 1054 to 1058)",
        "what": "Two readings of the checks that the maker's account does not name. (1) C4, 'the same value to within 2 %': the maker takes 2 % of the voxel's own value; rule 5 of the protocol's 4.4, the same rule turned round, says 'of the larger of the two'. (2) C2 (c), 'the chain's zone noise': the maker takes compose.static_noise on a slab that is the zone; at the A-scans where the inner zone has no thickness (the pit) the outer zone's value then also holds the inner zone's. Neither moves a verdict. With them my own checks and the maker's agree to 1e-15 on every number the maker prints.",
        "how_shown": f"{F}/checks_by_the_reader.json, 58 scans of eyes 6001 to 6006. (1) The two readings of 2 % differ by at most 0.0015 in the Dice on the tail label and 0.00015 in the lift of L (eye 6006, scan 0, fixed: 79,181 against 78,445 voxels marked; Dice 0.1533 against 0.1519). (2) Up to 128 of 92,416 A-scans differ; the ratio of C2 (c) moves by at most 0.0002 (eye 6006, scan 0, fixed: 0.9584 against 0.9583). By the chain's own function the maker is right in (2).",
        "fix": "A line each under 'Second pass: addendum 1' of volumes/DEPARTURES.md. If addendum 2 has room: '2 % of the voxel's own value'. No reading of section 5 changes.",
    },
    {
        "severity": "wording or housekeeping",
        "where": f"{V}/families.json, key 'assumed' (the texts W_um, G_um, tail_by_calibre, most_tail_weight, one_weight, D_um, noise_along_depth, f)",
        "what": "The table states its numbers twice. The texts under 'assumed' repeat in words about thirty numbers that stand under 'draws' and 'families' (30 um, 9 to 40, 9 to 27, 12.8, 5 to 40, 1.6, 12.5, 0.3 to 1.8, 7.5 to 100, 930, 15 to 3,000, 0.2, 0.6, 1.25, 0 to 0.9, 1 to 1.75, 0.5 to 2). No test holds a text against its key. When an addendum moves a number the text can stay behind, in the file whose digest every volume carries. Amendment A12, point 1, asks that each number stands once. In the code no number of a family or of a check stands: that part holds.",
        "how_shown": "Read in the table; no test of test_volumes.py or test_checks.py reads 'assumed'.",
        "fix": "Builder: the texts name the keys, as the texts of 'checks_read' do, or a test reads the numbers out of the texts. Before the table is next changed for addendum 2, since the change moves the maker's digest anyway.",
    },
    {
        "severity": "wording or housekeeping",
        "where": f"{V}/test_volumes.py, test_no_number_of_a_family_or_of_a_check_stands_in_the_code (lines 233 to 239)",
        "what": "The test that keeps numbers out of the code passes over twelve plain numbers (0, 0.5, 1, 2, 3, 4, 6, 16, 1980, 420, 1e-9, 1e-6). Some are also numbers of the table: 0.5 is the bound of C2 three apart, the limit of C4's Dice and the chance of a sum; 1 is the cap of the tail weight; 2 the top of f. A planted 0.5 in the place of the table's key for C2 (b) is noticed by none of the maker's 87 tests.",
        "how_shown": f"Planted in the copy {F}/planted/f2_plain_number_beside_the_table (checks.py: 'three_apart <= 0.5' and the printed limit): all 87 tests of the copy pass, test_checks.py and the test of the numbers in the code among them (07:38 to 07:41 UTC; {F}/logs/planted_f2_plain_number_beside_the_table_whole_suite.log). A planted 12.8 is noticed (planted faults, f).",
        "fix": "Builder: one test that changes every bound in a copy of the table and sees the verdict of the check follow.",
    },
    {
        "severity": "wording or housekeeping",
        "where": f"{P}/DISCLOSURES.md; {H}/gate.py, step_reads_of_a_test_eye (lines 436 to 459); addendum 1, A.17",
        "what": "Three reads of a test eye before amendment A14 stand in logs and scripts and in no item of DISCLOSURES.md, and the gate's list cannot hold them, because it reads the record of PyTorch processes only. (1) 03:19 UTC: the maker's as_built_c3.py made the stack as built of scan 0 of eyes 6007 and 6008 and read C1 to C3 on it; the numbers stand in amendment A13 and in addendum 1, B.6. (2) 03:46 UTC: make_cache.py --few made the truth, the held scan 0 and the picture of eye 6007, the inputs of the trial of 03:58. (3) Before 04:02 UTC: the second reader of addendum 1 ran the noise rule on the zones of eye 6007 (quoted in B.5). None is a score of a method. Addendum 1, A.17, gives section 11 the sentence 'No volume of these eyes existed'; by 03:19 UTC that was no longer so.",
        "how_shown": f"{V}/as_built_c3_eight_eyes_q0.log lines 7 and 8; {H}/make_cache_few.log lines 15 and 16; {P}/protocol/addendum_work/attack/noise_rule_attack.py lines 123, 146 and 165 (the script only; its outputs were not opened). torch_processes.log holds two reads, lines 7 and 8, and no other in its 74 lines.",
        "fix": "The coordinator adds one item to DISCLOSURES.md. Addendum 2: an erratum for A.17's sentence ('no volume of the held family and no score'). The gate's step 6b says in its output that it reads the record of PyTorch processes and names the three reads above as known.",
    },
    {
        "severity": "wording or housekeeping",
        "where": "addendum 1, E.2, row 'checks.least_voxels' ('for C1, for C3 (ii) and for C4'); volumes/DEPARTURES.md, point 26",
        "what": "E.2 gives C4 a least number of voxels. C4 as built, and as B.6 confirms it, has none. The maker names it (point 26); the fixed text is not settled.",
        "how_shown": "Read in checks.c4: no count is asked. A scan without tails reads a Dice of 0 and passes.",
        "fix": "Needs the protocol's word: one sentence in addendum 2 (C4 has no least number). The reader of the draft of addendum 2 lists it too (its finding 14).",
    },
    {
        "severity": "wording or housekeeping",
        "where": f"{H}/gate.py, step_printed; protocol version 2, section 2.7, last paragraph",
        "what": "One count that 2.7 has the gate print is not printed: for each field, how many voxels have a noise-free cell signal of half of free flow or more, and how many of them are class voxels. The harness's builder lists it as not done. The other printed numbers of 2.7 and of addendum 1, E.3, are there.",
        "how_shown": "Read in gate.py and in followup/harness.json, key not_done.",
        "fix": "Builder: add the count to step 9 of the gate, or addendum 2 drops it in one sentence. No rule reads it.",
    },
    {
        "severity": "wording or housekeeping",
        "where": f"{H}/train.py, targets_3d (line 85); {H}/run_torch_tests.py; {H}/gate.py",
        "what": "A kind loss over all class voxels is noticed only by the tests that load PyTorch. The 84 tests under pytest pass with that fault planted; gate.py does not run run_torch_tests.py.",
        "how_shown": f"Planted in the copy {F}/planted/e_kind_loss_over_all_class_voxels: pytest 83 passed and 1 skipped, as in the unplanted copy; run_torch_tests.py fails test_the_kind_is_taught_at_the_class_voxels_that_the_scan_could_show and test_a_window_and_its_targets.",
        "fix": "Whoever gates runs run_torch_tests.py (12 tests, about 90 s) and writes its line into gate.json, or the gate runs it as a step.",
    },
    {
        "severity": "wording or housekeeping",
        "where": f"{H}/scores.py, tail_scores (lines 309 to 336) and score_volume (lines 394 to 396): the one change of the four scoring files since the copy of before",
        "what": "The change adds one printed number, marks_in_tail_without_class.U: the old share for the U marks inside the mask of 3.4. Addendum 1, A.9, asks for 'the old share' and does not say on which marks when the pass was earned in U; the builder read it so (its reading 36). No formula that was there changed. The number is computed by the harness alone; no test of section 5 reads it and it is not among the names that the freeze compares. rules.py, scores_second.py and evaluate.py are the files of the copy, byte for byte.",
        "how_shown": f"diff of {H}/scores.py against {P}/harness_before_addendum_1/scores.py: lines 313 to 328 and 394 to 396 only. SHA-256 of the other three equal those of the copy (12a8e95c..., 3024a7dc..., 61af31c4...). My run of both scorers: it is one of 16 names that the harness alone gives, all of them numbers printed beside (the tolerant L, the floors of P, the recalls of the bands, the two parts of e, the two old shares, 'on top', the Dice of the tail label); the second scorer gives no name alone on 3D answers.",
        "fix": "One sentence in addendum 2: the old share is printed for the marks of each score, L and U. No reading changes. It follows no number of the trial: it changes no score that existed.",
    },
    {
        "severity": "wording or housekeeping",
        "where": f"{V}/checks.py, c1 and c2 (a), (b); {H}/gate.py, verdict_of_the_checks",
        "what": "A check that reads no pair passes unread. C1 passes when no pair of samples has 500 voxels with the tail label in both, C2 (a) and (b) when no pair has 5,000 A-scans. The gate takes 'passes' and does not ask that something was read. On the eyes something is always read (C1: 12 to 14 pairs; C2: 18 and 13 pairs), so no verdict is wrong today.",
        "how_shown": "Read in the code; the scans without tails pass C1 with 0 pairs read in all ten that I made.",
        "fix": "Builder of the gate: for fixed, random and held ask that C1 and C2 (a), (b) read at least one pair in every scan of eye 6006.",
    },
]
(R / "findings.json").write_text(json.dumps(findings, indent=1))
print(len(findings), "findings")
