"""Every sentence that the read of the format quotes, with its file and its section.
``found()`` searches each in its file, with runs of white space read as one space and
the mark of a quoted block ("> " at the start of a line) left out, and names those it
does not find."""

from __future__ import annotations

import re
from pathlib import Path

EXP = Path(__file__).resolve().parents[3]
FILES = {
    "protocol": EXP / "protocol" / "protocol.md",
    "addendum 1": EXP / "protocol" / "addendum_1.md",
    "addendum 2": EXP / "protocol" / "addendum_2.md",
    "FORMAT": EXP / "reading" / "records" / "FORMAT.md",
    "SILENCES": EXP / "reading" / "records" / "SILENCES.md",
    "harness DEPARTURES": EXP / "harness" / "DEPARTURES.md",
    "run_queue.py": EXP / "harness" / "run_queue.py",
    "COORDINATOR": EXP / "COORDINATOR.md",
}

# key: (file, section, words)
Q: dict[str, tuple[str, str, str]] = {
    "tie": (
        "addendum 2",
        "head, 'How a choice was made'",
        """The tie rule: where two readings are equally the text's, the harder one is taken. **Harder means that a word the project hopes for is harder to earn: a pass of S1, S2, S3, S4, S4-K and S5, the words "shortcut" and "anatomy", a gain of R1. Where two readings give "fail" and "not decided", the word is "not decided" and the report gives both.**""",
    ),
    "a2_4_1": (
        "addendum 2",
        "section 4, point 1",
        """Each gives for every row of the table the d_i, their mean and standard deviation, the outcome of every test, the guards, the word, whether seeds 3 and 4 are called, and what a "no" would have caught.""",
    ),
    "a2_4_4": (
        "addendum 2",
        "section 4, point 4",
        """The rate e of S3 calls no seeds 3 and 4: it decides a word inside a pass, and a reading that was decided on three seeds stands (addendum 1, A.15, point 3); where seeds 3 and 4 were trained for S3, the tests on e read five d_i too. The arms of a reading, for seeds 3 and 4, are all arms that a test of its row reads: S1: R and H; S2: H and R; S3: R, Z and X; S4: R and N; S4-K: R, N and 2D-V; S5: R and 2D-V. S2x has no pass and no fail and calls none.""",
    ),
    "a2_4_4_head": (
        "addendum 2",
        "section 4, point 4",
        """Where section 5 is silent and the two makers read it differently, both take the harder reading (the tie rule of the head) before the digests are written, and the report lists every such place.""",
    ),
    "a2_15_nan": (
        "addendum 2",
        "1.5",
        """A score of a volume whose counts are all 0 is no number. It is left out of the mean over the volumes, and the report says in how many volumes that happened.""",
    ),
    "a2_15_aupr": (
        "addendum 2",
        "1.5",
        """No rule reads this number; it stays computed once, by the harness.""",
    ),
    "a2_63": (
        "addendum 2",
        "6.3",
        """The word "shortcut" needs the tests on e (e of Z less e of X counts at +0, and e of Z less e of R counts at +0) on the L marks in every case, and on the U marks as well where the pass was earned in U.""",
    ),
    "a2_3_names": (
        "addendum 2",
        "section 3",
        """Every sentence that holds R against N (S4, S4-K wiring, and in stage R "from the eye model" and (b2)) names N as "tubes with x % more (or fewer) class voxels than the eyes", x being the percentage of the five fields that train N.""",
    ),
    "a2_3_gate": (
        "addendum 2",
        "section 3",
        """The gate writes both percentages and "matched" or "not matched" into `gate/gate.json`. Nothing after the gate changes the word.""",
    ),
    "a2_11_tubes": (
        "addendum 2",
        "1.1",
        """Beside S4 the report gives the number of tubes of every tube field and the share of them at 30 um, and says that a pass of S4 is a pass against short random tubes.""",
    ),
    "a2_14_best": (
        "addendum 2",
        "1.4",
        """Of equal rules the one with the lower number is the best rule.""",
    ),
    "a2_2": (
        "addendum 2",
        "section 2",
        """The two scorers disagree when, in any volume, a score that a test reads differs by more than 1e-6""",
    ),
    "p5_d": (
        "protocol",
        "section 5",
        """For two arms and a score, d_i is the score of seed i of the first less the score of seed i of the second (against a rule: less the rule's score). With n seeds, mean and standard deviation (n - 1) of the d_i:""",
    ),
    "p5_counts": (
        "protocol",
        "section 5",
        """**Counts at +m**: every d_i is above 0, the mean is above m, and the mean is above twice the standard deviation. "Counts at -m" is the same with the signs turned.""",
    ),
    "p5_stays": (
        "protocol",
        "section 5",
        """**Stays at or below b**: every d_i is at or below b, and the mean plus twice the standard deviation is at or below b. "Within b of 0": every d_i lies between -b and +b, and the size of the mean plus twice the standard deviation is at or below b.""",
    ),
    "p5_nd": ("protocol", "section 5", """**Not decided**: anything else."""),
    "p5_seeds": (
        "protocol",
        "section 5, 'Where the margins come from'",
        """seeds 3 and 4 are trained for the two arms of that reading, once, and the same tests are applied to the five d_i. If it is still not decided, that is the result, and the report prints the mean and the spread. No margin is moved after a score is seen. No third round.""",
    ),
    "p5_no": (
        "protocol",
        "section 5, 'What a \"no\" is worth'",
        """Beside every "stays at or below", every "within" and every "not decided" the report prints the smallest true difference that the test "counts" would have caught nine times in ten at the spread that was measured.""",
    ),
    "p5_guards": (
        "protocol",
        "section 5",
        """Three guards hold for every reading. (1) Trained out (4.2): no word from arms that were not. (2) The largest vessel: a difference in K counts only when it also counts with the largest run of each kind left out of each eye (3.6). (3) The rows: every reading of L and U is given for the row "all" and beside it for the rows "wide" and "capillary" with their recall; where a test names the capillary row, that row has to pass it too.""",
    ),
    "p5_rows": (
        "protocol",
        "section 5, below the table",
        """elsewhere it reads the row "all", and if the rows disagree in sign the report says so in the same sentence as the reading.""",
    ),
    "p5_S1_pass": ("protocol", "section 5, row S1, pass", """all four count at +0.05"""),
    "p5_S1_fail": (
        "protocol",
        "section 5, row S1, fail",
        """in the row "all" of L, or of U, the difference stays at or below +0.02, and in that score H less the best rule counts at +0.05 (there was something to learn)""",
    ),
    "p5_S1_nd": (
        "protocol",
        "section 5, row S1, not decided",
        '''Where the row "all" of a score stays at or below +0.02 and H does not count there, the report says "the held family leaves nothing to learn in this score"''',
    ),
    "p5_S2_pass": (
        "protocol",
        "section 5, row S2, pass",
        """both stay at or below 0.05, and in both H less the best rule counts at +0.05 (H is a ceiling worth the name)""",
    ),
    "p5_S2_fail": ("protocol", "section 5, row S2, fail", """either counts at +0.05"""),
    "p5_S2_nd": (
        "protocol",
        "section 5, row S2, not decided",
        '''anything else; where H is no ceiling in a score, the word for that score is "not read: H is no ceiling"''',
    ),
    "p5_S2x": (
        "protocol",
        "section 5, row S2x",
        """Counts at +0.05 in either: one fixed physics does not carry to another form, said in the report. Both within 0.02 of 0: drawing the physics at random bought nothing here.""",
    ),
    "p5_S4_pass": (
        "protocol",
        "section 5, row S4, pass",
        """either counts at +0.02: the eye model helps to find lumen""",
    ),
    "p5_S4_fail": (
        "protocol",
        "section 5, row S4, fail",
        """both within 0.02 of 0: the eye model is not needed to find lumen, as in 2D""",
    ),
    "p5_S4_nd": (
        "protocol",
        "section 5, row S4, not decided",
        """anything else; if N counts above R, the report says that tubes teach more""",
    ),
    "p5_S4_follows": (
        "protocol",
        "section 5, row S4, what follows",
        """Beside it stand N with thresholds from eye 6006 and the score without a threshold (4.2). Arm N stays in stage R either way.""",
    ),
    "p5_S4K_wiring": (
        "protocol",
        "section 5, row S4-K",
        """wiring: counts at +0.05 in both forms: the simulated wiring carries a cue for artery and vein.""",
    ),
    "p5_S4K_wiring_fail": (
        "protocol",
        "section 5, row S4-K, fail",
        """wiring: stays at or below +0.02 in both forms: no cue beyond calibre and depth.""",
    ),
    "p5_S4K_follows": (
        "protocol",
        "section 5, row S4-K, what follows",
        """Every sentence about K says "on about 32 vessels of two eyes" and gives the share of the largest run.""",
    ),
    "p42_N": (
        "protocol",
        "4.2",
        """The rule of section 5 reads N with the thresholds of tube field 7006.""",
    ),
    "p42_depends": (
        "protocol",
        "4.2",
        """If a reading of R against N holds with the first thresholds and not with the second, the report says in the same sentence that it depends on where the threshold was set.""",
    ),
    "p42_out": (
        "protocol",
        "4.2",
        """Where an arm of a reading is not trained out, the reading is not given a word from the runs of 2,000 steps: both of its arms are trained with 4,000 steps on three seeds, once, the rule of section 5 is applied to those, and the report gives both sets of numbers.""",
    ),
    "p42_8000": (
        "protocol",
        "4.2",
        """A twin with 8,000 steps of seed 0 then says whether 4,000 was enough; if it was not, the word of the reading is "not decided: not trained out".""",
    ),
    "p42_asked": (
        "protocol",
        "4.2",
        """This is asked of R, H, N, Z, X, 2D-V and 2D-P.""",
    ),
    "p42_rule": (
        "protocol",
        "4.2",
        """That still favours the rules, and it is said beside every reading against a rule.""",
    ),
    "p44_best": (
        "protocol",
        "4.4",
        """The best rule for each number is the one with the highest score on eye 6006. No test eye chooses anything.""",
    ),
    "p6_twice": (
        "protocol",
        "section 6",
        """Every score that a test of section 5 reads is computed by the harness and again by a second scorer that shares no code with it and reads only the saved answers and the truth files; the two must agree to 1e-6.""",
    ),
    "p6_cut": (
        "protocol",
        "section 6",
        """Cut first if time runs out, in this order: the own-family test volumes; 2D-P; arm X (it has no pass or fail); seeds 1 and 2 of Z (S3 is then "not decided"); seeds 1 and 2 of N (S4 likewise).""",
    ),
    "p6_twin": (
        "protocol",
        "section 6",
        """A reading whose arm has no twin says "trained out: not checked" and is given no word.""",
    ),
    "p127": (
        "protocol",
        "12.7",
        """The tests of section 5 take three (or five) runs of an arm.""",
    ),
    "a1_A8": (
        "addendum 1",
        "A.8",
        """(3) S2 is read only where H beats the best rule.""",
    ),
    "a1_A9_pass": (
        "addendum 1",
        "A.9",
        """Pass: in L or in U, R less Z counts at +0.05 and X less Z counts at +0.05, both in that one score.""",
    ),
    "a1_A9_fail": (
        "addendum 1",
        "A.9",
        """Fail: R less Z stays at or below +0.02 in L and in U. Arm X is not read by the fail.""",
    ),
    "a1_A9_nd": (
        "addendum 1",
        "A.9",
        """Not decided: anything else, among it "R less Z counts and X less Z does not": then the report says that Z's loss cannot be told from that of any one fixed physics.""",
    ),
    "a1_A9_cut": (
        "addendum 1",
        "A.9",
        """If arm X is cut, S3 cannot pass. Where R less Z counts at +0.05 the word is then 'not decided: X was cut'. A fail stands without X.""",
    ),
    "a1_A9_seeds": (
        "addendum 1",
        "A.9",
        """Seeds 3 and 4 of S3, where section 5 asks for them, are trained for R, Z and X.""",
    ),
    "a1_A10_depth": (
        "addendum 1",
        "A.10, point 1",
        """**S4-K**, depth: K2 of R less K2 of 2D-V, in both forms of 3.6. Pass: counts at +0.02 in both forms: depth helps. Fail: counts at -0.02 in both forms: depth hurts. Else not decided.""",
    ),
    "a1_A10_S5": (
        "addendum 1",
        "A.10, point 1",
        """Pass: counts at +0.02 on at least one of the four (K2: in both forms). Fail: on every one of the four the difference stays at or below +0.02. Else not decided.""",
    ),
    "a1_A10_beside": (
        "addendum 1",
        "A.10, point 1",
        """Beside both, with no rule reading them: the same differences against 2D-P on the pictures of the twelve main test scans, and R on its four own-family test volumes (eyes 6007 and 6008, q = 0 and 1) less 2D-P on the pictures of the same four scans. Where a sign against 2D-P differs from the sign against 2D-V, the report says so in the sentence of the reading, with the words "2D-P was tested in the physics it was taught in".""",
    ),
    "a1_A10_wiring": (
        "addendum 1",
        "A.10, point 1",
        """The "wiring" half of S4-K is unchanged.""",
    ),
    "a1_A10_3": (
        "addendum 1",
        "A.10, point 3",
        """Both sides are held to 'trained out' (4.2), so a difference is not how far each has come; the report says the 4.5 beside S5 and S4-K.""",
    ),
    "a1_A13": (
        "addendum 1",
        "A.13",
        """Every sentence about U says what it is made of: about a tenth of the class, four fifths of it capillaries (3.4), and the share of each band.""",
    ),
    "a1_A15_3": (
        "addendum 1",
        "A.15, point 3",
        '''"if a reading comes out 'not decided' and, in at least one score that its row of the table names, the test is not decided and the standard deviation of that score's d_i is above half the margin". Added: "A reading that was decided on three seeds stands. Where an arm has five seeds for another reading, the five-seed numbers are printed beside and change no word."''',
    ),
    "a1_C_S2x": (
        "addendum 1",
        "section C",
        """"One fixed physics does not carry" then speaks of that physics, and the report gives the 0.43 beside it.""",
    ),
    "h66": (
        "harness DEPARTURES",
        "part O, point 66",
        """A run of step 11 has the steps with which the three seeds of its arm were scored: 4,000 where the arm was trained again because an arm of its readings was not trained out, else 2,000.""",
    ),
    "rq_steps": (
        "run_queue.py",
        "steps_of_the_three_seeds",
        """return TWIN if arm in trained_again(late, ORDER_3D + places.ARMS_2D) else STEPS""",
    ),
    "rq_again": (
        "run_queue.py",
        "trained_again",
        """with_them = {arm for arms in places.READINGS.values() if late & set(arms) for arm in arms}""",
    ),
    "a25_harness": (
        "COORDINATOR",
        "A25, point 1",
        """THE HARNESS STAYS AS IT WAS CHECKED.""",
    ),
    # FORMAT.md
    "f_scorer": (
        "FORMAT",
        "1.1",
        """A reading reads the harness's scorer (`scores.json`), not the second scorer's file (SILENCES 1).""",
    ),
    "f_own": (
        "FORMAT",
        "1.2",
        """**The reading reads the set `own`**; N's `eye6006` stands beside S4 only.""",
    ),
    "f_16": (
        "FORMAT",
        "1.6",
        """(`{arm}_s3`, `{arm}_s4`, or with `_4000` where the arm's three seeds were scored at 4,000 steps)""",
    ),
    "f_17_1": (
        "FORMAT",
        "1.7, point 1",
        """A making does not read it and attaches the sentence `S4.words_by_the_gate`; the report takes the word and the percentage from the gate's file.""",
    ),
    "f_17_2": (
        "FORMAT",
        "1.7, point 2",
        """It can be counted from `per_volume`; the makings do not give it.""",
    ),
    "f_17_5": (
        "FORMAT",
        "1.7, point 5",
        """five-seed numbers are given where every arm of a row has seeds 3 and 4 (part 2.7).""",
    ),
    "f_22_exact": (
        "FORMAT",
        "2.2",
        """A score is the decimal number that the file holds: `Fraction(repr(x))` of the float that `json.loads` gives.""",
    ),
    "f_22_missing": (
        "FORMAT",
        "2.2",
        """A seed whose run is missing is not among the seeds of a comparison.""",
    ),
    "f_22_two": (
        "FORMAT",
        "2.2",
        """With fewer than two seeds `sd` is `null` and every test is `false`""",
    ),
    "f_22_three": (
        "FORMAT",
        "2.2",
        """The seeds of a comparison "on three seeds" are those of 0, 1, 2 for which both runs stand in `scores.json`""",
    ),
    "f_22_nan": (
        "FORMAT",
        "2.2",
        """**A seed whose score is no number gives the d_i `null`; then `mean` and `sd` are `null` and every test of the comparison is `false`** (SILENCES 3).""",
    ),
    "f_23_nd": (
        "FORMAT",
        "2.3, COMPARISON, `not_decided`",
        """none of these holds: `counts_at_plus_margin`, `counts_at_minus_margin`, and the "no" of the comparison in 2.4 (`stays` or `within`; none where 2.4 has "-")""",
    ),
    "f_23_caught": (
        "FORMAT",
        "2.3, COMPARISON, `caught_nine_in_ten`",
        """`caught_nine_in_ten(sd, m, n)` where `counts_at_plus_margin` is false and `sd` is a number; else `null`.""",
    ),
    "f_24_S1": (
        "FORMAT",
        "2.4, row S1",
        """| S1 | R, H | `R-rule.L.all`, `R-rule.L.capillary`, `R-rule.U.all`, `R-rule.U.capillary` | R, best rule of the number, the number | 0.05 | 0.02 | stays | yes |""",
    ),
    "f_24_S3": (
        "FORMAT",
        "2.4, row S3",
        """| S3 | R, Z, X | `R-Z.L.all`, `R-Z.U.all`, `X-Z.L.all`, `X-Z.U.all` | | 0.05 | 0.02 | stays | yes |""",
    ),
    "f_24_S2": (
        "FORMAT",
        "2.4, row S2",
        """| S2 | H, R | `H-R.L.all`, `H-R.U.all` | H, R | 0.05 | 0.05 | stays | yes |""",
    ),
    "f_24_2dp": (
        "FORMAT",
        "2.4, below the table",
        """A comparison with 2D-P reads the runs of 2,000 steps on both sides, whatever `read_at_steps` is, on seeds 0, 1, 2 only (SILENCES 8).""",
    ),
    "f_25_arms": (
        "FORMAT",
        "2.5",
        """**The arms of a row** are those of 2.4, less the arms that a cut took whole (X from cut 3).""",
    ),
    "f_25_steps": (
        "FORMAT",
        "2.5",
        """`read_at_steps` is 4000 where an arm of the row has `not trained out` in `at_2000`, else 2000.""",
    ),
    "f_26_S2": (
        "FORMAT",
        "2.6, S2",
        """`extra`: `word_of_the_score`: `{"L": w, "U": w}` with w `not read: H is no ceiling` where H is no ceiling in s, else `counts`, `stays` or `not decided` by `H-R.s.all`.""",
    ),
    "f_26_S2x": (
        "FORMAT",
        "2.6, S2x",
        """**S2x.** `word` is always `no pass and no fail`.""",
    ),
    "f_26_S4K": ("FORMAT", "2.6, S4-K", """`word` is `wiring: <w>; depth: <w>`."""),
    "f_26_S5": (
        "FORMAT",
        "2.6, S5",
        """fail: the three `R-2D-V.P.*` stay and both forms of K2 stay (SILENCES 10).""",
    ),
    "f_27_called": (
        "FORMAT",
        "2.7",
        """`seeds_3_and_4.called` is `true` where `word_on_three_seeds` is exactly `not decided` (S4-K: a half is `not decided`), no arm of the row was cut and every arm has seeds 0, 1 and 2, and at least one comparison marked "calls" in 2.4 (S4-K: of a half that is `not decided`) has `not_decided` true and `sd` above half its margin m (exactly: `4*variance > m*m`).""",
    ),
    "f_27_five": (
        "FORMAT",
        "2.7",
        """A row has five seeds where `STEP_11_ENDED` stands and every arm of the row has the runs of seeds 3 and 4 at `read_at_steps` in `scores_step_11.json`.""",
    ),
    "f_27_rule": (
        "FORMAT",
        "2.7",
        """`word_on_five_seeds` is the rule of 2.6 on five seeds; else both are `null`.""",
    ),
    "f_27_word": (
        "FORMAT",
        "2.7",
        """**`word` is `word_on_five_seeds` where `called` and `trained`; else `word_on_three_seeds`.** A word that was decided on three seeds stands whatever five seeds say.""",
    ),
    "f_28_list": (
        "FORMAT",
        "2.8",
        """`two_readings` lists, in this order, each place where reading that one place the other way (all else as in this file) changes `word`""",
    ),
    "f_28_rows": (
        "FORMAT",
        "2.8",
        """It is `[]` for every other row, and for a word of the guard "trained out". It is worked on the seeds that give `word`.""",
    ),
    "f_29_S4": ("FORMAT", "2.9", """| `S4.words_by_the_gate` | S4, always |"""),
    "f_29_S4K": (
        "FORMAT",
        "2.9",
        """| `S4-K.on_about_32_vessels_of_two_eyes` | S4-K, always |""",
    ),
    "f_29_S2x": (
        "FORMAT",
        "2.9",
        """| `S2x.drawing_the_physics_at_random_bought_nothing` | `within_in` is `["L", "U"]` |""",
    ),
    "f_29_S1": (
        "FORMAT",
        "2.9",
        """| `S1.rules_were_set_in_the_held_family` | S1, always |""",
    ),
    # SILENCES.md
    "s_1": (
        "SILENCES",
        "1",
        """the freeze has held the two to 1e-6. The tie rule does not choose.""",
    ),
    "s_2": (
        "SILENCES",
        "2",
        """The tie rule does not choose; (a) is no reading of the sentence, because its answer changes with the order of a sum.""",
    ),
    "s_3": (
        "SILENCES",
        "3",
        """Taken: (b), the harder one: no pass, and "not decided" before "fail". The word by (a) is not computed by the makings; the comparison shows the `null`.""",
    ),
    "s_4": (
        "SILENCES",
        "4",
        """Taken: without. Fail against not decided: `two_readings`, place `within_ends`.""",
    ),
    "s_5": ("SILENCES", "5", """Taken: |mean| + 2 sd. Place `within_size`."""),
    "s_6": (
        "SILENCES",
        "6",
        """Given: beside every comparison that does not count at +m, which holds all three. The tie rule does not choose; no word depends on it.""",
    ),
    "s_7": (
        "SILENCES",
        "7",
        """a mean of exactly 0 disagrees with nothing. No word depends on it.""",
    ),
    "s_8": ("SILENCES", "8", """Taken: always 2,000 steps. No word depends on it."""),
    "s_9": (
        "SILENCES",
        "9",
        """Taken: (b), by the second sentence of the tie rule. Place `S2_fail_without_ceiling`.""",
    ),
    "s_10": (
        "SILENCES",
        "10",
        """Taken: both forms. Place `S5_fail_K2_first_form`.""",
    ),
    "s_11a": (
        "SILENCES",
        "11 (a)",
        """Taken: the row's own differences (addendum 2, section 4, settles the rate e the same way).""",
    ),
    "s_11b": (
        "SILENCES",
        "11 (b)",
        """Taken: of "counts" (the larger wherever they differ).""",
    ),
    "s_11c": (
        "SILENCES",
        "11 (c)",
        """(c) "The test is not decided" for one difference: it neither counts, with either sign, nor stays or is within.""",
    ),
    "s_11d": (
        "SILENCES",
        "11 (d)",
        """(d) S4-K: a half that is not decided calls, for all three arms of the row.""",
    ),
    "s_11e": (
        "SILENCES",
        "11 (e)",
        """(e) No seeds where an arm of the row was cut or lacks three seeds (the queue refuses them too), nor for a word of the guard "trained out". Every choice gives fewer second tries: harder.""",
    ),
    "s_12": (
        "SILENCES",
        "12",
        """Taken: an arm that a cut took whole is no arm of the row for the guard. Else S3 could not keep its fail.""",
    ),
    "s_13": ("SILENCES", "13", """Taken: wherever it holds. No word depends on it."""),
    "s_14": (
        "SILENCES",
        "14",
        """At which margin: taken as S4's own, R less N counts at -0.02, in L or in U, and said where S4 is not decided.""",
    ),
    "s_15": (
        "SILENCES",
        "15",
        """Taken: the word with N's own thresholds is pass or fail, and the word with those of eye 6006 is another.""",
    ),
    "s_16": (
        "SILENCES",
        "16",
        """The guard "trained out" and the steps hold for the row (the queue trains all three arms again). A cut of N's seeds leaves the wiring half "not decided" (one d_i has no standard deviation) and the depth half as it reads.""",
    ),
    "s_17": (
        "SILENCES",
        "17",
        """With one seed of Z, R less Z cannot count: the word is "not decided", not "not decided: X was cut".""",
    ),
    "s_18": (
        "SILENCES",
        "18",
        """Given: for a row all of whose arms have seeds 3 and 4. A five-seed number of one arm alone is left to the report.""",
    ),
    "s_19": (
        "SILENCES",
        "19",
        """Taken: the sign of the mean of the d_i; said where both means are numbers and one is above 0, the other below.""",
    ),
    "s_20": (
        "SILENCES",
        "20",
        """Not silent: U is needed whenever U is among the scores of the pass.""",
    ),
}


def as_one_line(text: str) -> str:
    without_marks = re.sub(r"(?m)^[ \t]*>[ \t]?", "", text)
    return re.sub(r"\s+", " ", without_marks).strip()


def found() -> list[str]:
    texts = {name: as_one_line(path.read_text()) for name, path in FILES.items()}
    return [
        key for key, (file, _, words) in Q.items() if as_one_line(words) not in texts[file]
    ]


def cited(key: str) -> dict[str, str]:
    file, section, words = Q[key]
    return {"file": file, "section": section, "words": as_one_line(words)}


if __name__ == "__main__":
    missing = found()
    print(len(Q), "quotes;", "not found:", missing)
