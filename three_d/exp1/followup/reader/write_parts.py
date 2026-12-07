"""The words of the reader's result, as data for write_result.py."""

from __future__ import annotations

import json
from pathlib import Path

R = Path(__file__).resolve().parent
P = str(R.parents[1])
V, H, F = f"{P}/volumes", f"{P}/harness", f"{P}/followup/reader"
SEEDS = "instrument seed 100 e + q, generators numpy.random.default_rng([e, q, family number, stream])"

parts = {
    "limits_of_every_number": "Every number is of the simulated prototype networks eye6001 to eye6006 (octa/round3/combined/networks, read through scene.legacy_network; not the package's; flow not solved) or of the tube fields 7001 and 7006 of harness/cache_few, scanned with the preset angiovue_3mm, which is under its notice: numbers only. Seeds: " + SEEDS + "; family numbers 0 as built, 1 fixed, 2 random (also the scans without tails), 3 held. No test eye was opened, nothing real was read, no score of any method on any eye was printed, written or read. Where a threshold's L was needed for the lift of C4 it stayed in memory.",
    "verdict": "The maker and the harness hold addendum 1's section E as far as stage S is made and trained, and nothing I found breaks a reading. 13 findings: 2 weaken a reading and are both settled by amendment A19 but not built (a cut by hand; C2 (c) fails by the letter on one drawn tube-field scan); 11 are wording or housekeeping. Before the cache: addendum 2 carries the sentences listed under 'for_whoever_fixes_addendum_2', the table names it, and the two points of A19 are built.",
    "in_three_sentences": "Line by line, every number of E.1 to E.3 stands once under the keys of the maker's table and in none of its code, the noise rule of B.5 and the checks of B.6 are built as the text has them, and nothing that the addendum removed is still read; E.4 is held by the harness but for the reading itself, seeds 3 and 4 and the three changes of scores, which are left to addendum 2 by the coordinator's word. My own checks, written from B.5 and B.6, agree with the maker's to 1e-15 on 64 made scans of eyes 6001 to 6006 and two tube fields: fixed, random, held and the scans without tails pass C1 to C4 on every scan of an eye, the stack as built fails C1, C2, C3 (by its second half) and C4 on every one, the corner r = 0.9, p = 1.75 reads C2 (c) at 0.9328 to 0.9645 on eyes 6002 to 6005, and one tube-field scan fails C2 (c) at 0.8975. All nine planted faults were noticed by a test or a check, all 87 and 84 + 12 tests of the two folders pass, the two scorers agree on 1,152 numbers with largest difference 0, and the dry run of the queue fits the addendum's cost table on a quiet machine and not under the load of this night.",
    "line_by_line_of_section_E": [
        "E, head (addenda in force): HELD. families.json names addendum_1 with file and SHA-256 be3203b7...1b578e; every scan carries it in physics; the harness's gate step 1b and make_cache.py hold the table against the digest files. READY_FOR_THE_CACHE.md does not exist; only its existence is asked (finding 4).",
        "E.1, order of the draws: HELD. draws.order is W, G, m, no fading, D, f, composition, c, noise anew, r, p; scan_numbers draws one uniform number a name in that order in every family. The first seven keep their places: the G of the twelve gate scans of eye 6006 comes out as B.6 lists it (random 15.7, 7.7, 31.0, 6.2, 12.7, 5.2; held 22.1, 7.2, 11.8, 14.1, 7.3, 16.8 um; followup/reader/drawn_numbers_eyes_6001_6006.json), and the maker's test against the copy of the old maker passes.",
        "E.1, volumes: HELD. places.needed_volumes gives 222: 204 and 18 of random_notail (eyes 6001 to 6006, q = 1, 3, 5; family number 2, the seeds and drawn numbers of random, m = 0; set that of the field). A scan without tails has the noise of the random scan: C2 and C3 read the same digits in all ten pairs I made.",
        "E.1, stream 4: HELD. Key (zone, sample) for e(s) and (zone, 16) for the zone's own field; the code takes 16 from the grid.",
        "E.2, table of the families: HELD, row by row (gathering, W, law of a look, plateau gain, G, tail weight, tail along depth, noise, noise along depth, composition), with W and m by family and no c for held.",
        "E.2, w(d) with its cap: HELD. tail_weight_by_calibre is min(most_tail_weight, 0.61 m (1 - exp(-d / c)) / (1 - exp(-35 / c))); the held family's one weight has no cap.",
        "E.2, noise along depth by B.5: HELD, sentence by sentence (K(s) = psi K; a zone without thickness in the sample that holds its place; the larger of two parts; e(s) mixed with the lower Cholesky factor of r^(|i - j|^p); Y, M and the part at M Y / largest Y; below the outer zone the count by the median thickness and a value of its own; the cut sample with the sum of its two counts). From outside the maker's parts: the largest of N over the samples that overlap a zone equals the larger of the two zones' own values at every A-scan (own_numbers). With r = 0 the maker runs version 2's rule itself (its reading 15; amendment A17, point 2).",
        "E.2, keys of the table: HELD, key by key (draws.order, W_um and m by family, D_um 15 to 3,000, c_um, noise_anew 0.2, noise_r 0 to 0.9, noise_p 1 to 1.75, most_tail_weight 1, the fixed row 30 / 12.8 / 1.6 / 12.5 / 930 / 0.6 / 1.25, least_voxels 500, C1 0.95, C2 0.85 and 0.5 three apart with least_a_scans 5,000, zone_noise_within 0.10, C3 0.25 and 0.10, C4 unchanged). noise_corr, noise_corr_length_um and constants.tail_by_calibre_um are gone. DIFFERS in one thing: the texts under 'assumed' repeat the numbers in words (finding 6). E.2 gives C4 a least number of voxels that C4 does not have (finding 9).",
        "E.3, physics: HELD. c_um, noise_r, noise_p stand in physics and in the cache's index; r = 0 where the noise is drawn anew.",
        "E.3, C1, C2, C3: HELD as the text has them; my own code gives the maker's digits. Two readings are not named (finding 5); a check that reads no pair passes (finding 13).",
        "E.3, what the gate asks: HELD in gate.verdict_of_the_checks (fixed, random, held pass C1 to C4 in every scan of eye 6006; as built fails C1, C2, C3 by its second half and C4 in every scan; C5 for the five families; the scans without tails printed and not asked). Not seen on the whole cache: there is none.",
        "E.3, what the gate prints: HELD for the share of zero bytes, the commoner kind and the Dice of every A-scan marked. One count of version 2's 2.7 is not printed (finding 10).",
        "E.4, arms and what R0 trains on: HELD (R 0, N 1, X 2, Z 3, H 4, 2D-V 5, 2D-P 6, R0 7; R0 on random at q = 0, 2, 4 and random_notail at q = 1, 3, 5; thresholds on eye 6006 in the same mix; its own family on R's four random test volumes).",
        "E.4, kind loss: HELD (train.targets_3d sets the kind to 'none' where the scan shows no class voxel; weight 0.5).",
        "E.4, thresholds of 2D-V and 2D-P: HELD (evaluate.set_thresholds; the harness's test with PyTorch passes).",
        "E.4, S3's rate e, U in bands, the prior by sample, the commoner kind: HELD as numbers in the records of both scorers (e.L, e.U with both parts; U.10_15, U.15_25, U.25_up; rules.prior_by_sample; rules.commoner_kind). The reading that uses them is not built, by amendment A15, point 5. The corrected e of amendments A16 and A19 is not built, by amendment A18, point 1.",
        "E.4, S5 and S4-K depth against 2D-V: HELD in places.READINGS (S5: R, 2D-V; S4-K: R, N, 2D-V); 2D-P enters no reading and is scored on the twelve pictures.",
        "E.4, seeds 3 and 4: NOT BUILT (step 11 is no command of the queue; harness reading 45).",
        "E.4, queue, cuts, budget: HELD in order (dry run below). DIFFERS: a cut by hand and a budget written after the start are taken (finding 1).",
        "E.5, stage R: NOT BUILT, and not asked of this run.",
        "E.6, the places of version 2: each is held or named above. 2.3: 222. 2.5: w(d) and the noise. 2.6 and 12.3: the rows. 2.7: C1, C2, C3 and what the gate asks. 3.6: U in bands, the prior, the floors of P (P.<label>.every_pixel_marked). 4.1: six arms. 4.2: kind loss. 4.3: thresholds of the references. 4.4: commoner kind. Section 5: the rows are the reading's, not built. Section 6: queue with R0, cuts, budget file. 12.2, 12.3, 12.5, 12.6, 12.7: as E.1 to E.4.",
    ],
    "removed_things": [
        "The keys of the shared-window noise (noise_corr, noise_corr_length_um): in no code, table, test or script of the maker or the harness. They stand only in noise_alike_by_the_formula.py with its number file (the form that was not taken, cited by B.5) and in the number files of version 2's forms, which the maker's README names as kept from before.",
        "The old constant of the tail by calibre (constants.tail_by_calibre_um, 37.5): not in the table; 37.5 stands in tests only, as one value of c.",
        "The old share of S3 as the deciding number: nothing in the harness decides by it. marks_in_tail_without_class is printed beside e.L and e.U and is not among the names that a test reads.",
        "2D-P in S5 and in S4-K depth: places.READINGS has S5 as (R, 2D-V) and S4-K as (R, N, 2D-V).",
        "Version 2's one bound of C2 (0.5 on neighbours) and its fixed numbers (18, 18, 1, 100): not in the table; a test makes version 2's volumes again from numbers of its own.",
    ],
    "named_departures": [
        "Maker 15 (a scan with r = 0 is version 2's rule itself; the border sample holds its centre's zone only; no inner noise at the pit): changes NO reading of section 5. It changes the noise of the scans with r = 0 (5 of 36 random and 8 of 36 held scans of eyes 6001 to 6006) at the border samples and at the pit, alike for every arm. Amendment A17, point 2, takes it; addendum 2 says it.",
        "Maker 16 (the cut sample takes part with psi K + K_b; M by the zone's own K), 17 (the sample that holds a zone's place), 18 (the mixing; nothing added to the diagonal), 19 (a family without a range draws the number and has no value), 20 (tail_by_calibre_um out of the table), 21 (the cap for the form by calibre only), 24 (random_notail as a row that names random), 25 (a second value of count_below_the_outer_zone known to the code, used by no family): change NO reading.",
        "Maker 22 (C1 and C2 read no pair below their least numbers and pass unread; C3 (ii) by the centre; C5 as a function; the L of a threshold not written): changes NO reading; see finding 13.",
        "Maker 23 (B.5's 1.38 is 1.328 by the rule) and 26 (C4 has no least number of voxels): change NO reading; both need a sentence of addendum 2 (finding 9; DISCLOSURES.md item 10).",
        "Harness 34 (the scans without tails printed and not asked) and 35 (as built must fail in every one of the six scans): change NO reading; A18, point 3, takes 34. Nothing yet says what follows if the control passes one check in one scan.",
        "Harness 36 (the old share also for the U marks): changes NO reading (finding 12).",
        "Harness 37 (a number of one scorer alone): decides whether the queue is called ended, not a reading; A18, point 2, and A19, point 6, change it; not built.",
        "Harness 38 (cuts stay once the test eyes are begun): CAN change which reading gets a word, because a cut by hand and a late budget are taken until then (finding 1; A19, point 5).",
        "Harness 39 (the word 'anatomy' by both counts): touches the WORDS of S4, not its test; A16, point 3, takes it.",
        "Harness 40 (two floors of the disk), 41 (an addendum is in force when its digest file stands), 42 (the hours of the dry run), 43 (a scan without tails teaches a tail label of 0), 44 (the first scans with r = 0), 45 (the test eyes for a job of the queue only): change NO reading. 41 is finding 4. By 44 the whole gate will read eye 6002, scan 1 (random) and eye 6001, scan 1 (held): both pass C1 to C4 by my code.",
    ],
}
(R / "parts_a.json").write_text(json.dumps(parts, indent=1))
print("parts a written")
