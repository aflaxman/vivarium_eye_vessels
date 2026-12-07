"""The short forms of what_follows.md: for its head, for texts.json and for the summary that is returned."""

TEXT = (
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/"
    "three_d/exp2_options/texts/what_follows.md"
)

IN_THREE_SENTENCES = (
    "The fixed texts of 3D-1 give the word 'not decided: not trained out' no consequence of its own: their "
    "column 'what follows' speaks of a pass, a fail and a plain 'not decided' only, and the reading that was "
    "fixed before the test eyes were read gives a row under the guard no word of the reading. "
    "So the truth volume may be written whatever the words are, the stack as built never, and a signal volume "
    "does not follow from 3D-1, because the table asks that S2 passes and S2 has no pass. "
    "For 3D-1 itself more steps, more seeds, a second read of the test eyes and a change of the rule are all "
    "closed, no text names a second experiment, and the guard that took every row was untried by the "
    "protocol's own words: arm R, which every row reads, lay 0.0026 below a line of 0.95 at both doublings."
)

FIVE_THINGS = [
    (
        "One arm took all seven rows. R is an arm of every row and missed the line twice: its ratio was 0.9474 "
        "from 2,000 to 4,000 steps and 0.9474 from 4,000 to 8,000, against a line of 0.95 (trained_out.json, "
        "at_2000.R.ratio and at_4000.R.ratio; losses on training windows, no scores). The texts foresaw an arm "
        "that is not trained out at 4,000 steps either (protocol, 4.2: 'if it was not, the word of the reading "
        "is \"not decided: not trained out\"') and ask nothing then but the word and both sets of numbers; they "
        "did not foresee it for the main arm, and say nothing for the case that no row has a word."
    ),
    (
        "The guard was untried, and its line has no stated source. Protocol, 11: '\"Trained out\" by the loss on "
        "64 windows has not been tried; whether a line of 0.95 is too strict or too lax for a 3D training is not "
        "known.' It holds seed 0 against a twin that is a new run with a stretched schedule and windows of its "
        "own; four of six arms changed their word from one doubling to the next (H one way; N, Z and X the "
        "other), and one arm's ratio moved by up to 0.026 (X: 0.9443, then 0.9699; trained_out.json, "
        "at_2000.X.ratio and at_4000.X.ratio). The same line stands a second time in the texts with "
        "another end: in R3 the steps are doubled up to a cap, and at the cap the arm is read all the same "
        "('4,000 is the most'; protocol, 7.3, R3, item 3)."
    ),
    (
        "Nothing of 3D-1 can be done again. 4,000 steps on three seeds 'once'; seeds 3 and 4 'once', and not "
        "under the guard; 'No third round'; 'No margin is moved after a score is seen'; an addendum 'never after "
        "a score was seen'; each run is read on the test eyes 'once'; 'No training is repeated'. The texts name "
        "no second experiment and no way to take 3D-1 up again, so a successor is a new protocol with test eyes "
        "that nobody has scored: eyes 6007 and 6008 were read and printed, and their truth was known when the "
        "scores were defined (addendum 1, A.17)."
    ),
    (
        "Of what may go into the package, only the signal volume hangs on 3D-1, and it does not follow from it. "
        "The truth volume: 'the truth is written now' (protocol, 5). The stack as built: never. A signal volume: "
        "the table of section 5 asks 'if S2 passes and the checks hold', and S2 has no pass; the default "
        "sentence beside the table ('stage S has not failed S1') holds to the letter, but the fixed reading does "
        "not say it of a row under the guard. A successor that is to decide about a signal volume has to earn "
        "words for S1 and for S2, and its text should have one place for the condition, not two."
    ),
    (
        "The limits that the texts name themselves are the list of what a successor could lift: two test eyes "
        "and 'about 32 vessels' for artery against vein; eight prototype eyes that are not the package's, with "
        "flow not solved; depth physics assumed in training and in test and held against one volume of a "
        "research system; 2D references that see 4.5 times the A-scans a step; tube fields that lack wiring, "
        "pit, zone and bending layers all at once and are not matched (10.6 % and 10.8 % more class voxels: "
        "gate.json, step 7), so that the word 'anatomy' may not be used; margins taken from 2D. Stage R of 3D-1 "
        "is withdrawn by no text, but with R not trained out it could, by my reading of addendum 1 (A.12) and of "
        "guard (1), at the most refute, on arm R0, and never show a gain."
    ),
]

THE_POINTS = {
    "1_what_follows_from_the_word": {
        "in_the_text": TEXT + ", section 1",
        "answer": (
            "The column 'what follows' of the table of section 5 has no line for the guard's word. The "
            "coordinator's amendment A26 (points 14 and 18) and the format of the reading that was fixed with it "
            "give a row under the guard no word of the reading; the frozen record carries none of the sentences "
            "that belong to 'not decided' (S1: has not failed; S2: as fail; S5: R1 is read as it falls). Three "
            "lines hold whatever the word is: the stack as built is not written; arm N stays in stage R; the "
            "sentences that every statement about a row must carry. The truth volume hangs on no word. A signal "
            "volume needs, by the table, a pass of S2, which was not earned. 'Stage S has not failed S1' holds "
            "to the letter; S1 was not tested. Addendum 1 foresees an arm that is not trained out at 4,000 "
            "steps for R0 only ('nothing is read from R0'); R0 was trained out at 2,000 steps. Addendum 2 says "
            "nothing on what follows from the word."
        ),
        "quotes": [
            "p_42_not", "p_5_guard1", "p_5_S1_follows", "p_5_S2_follows", "p_5_S2x_follows", "p_5_S3_follows",
            "p_5_S4_follows", "p_5_S4K_follows", "p_5_S5_follows", "p_5_defaults", "p_9_8", "plan_dec3",
            "plan_step9", "c_a26_14", "c_a26_18", "c_a26_19a", "f_29_guard", "a1_a12_r0_trained",
        ],
    },
    "2_never_done_and_done_again": {
        "in_the_text": TEXT + ", section 2",
        "answer": (
            "Never: a change of the fixed texts, of a margin or of the reading after a score was seen; a choice "
            "among weights; a trial on a test eye; fewer steps for some arms; a cut after the test eyes are "
            "begun; a scan or a field drawn again; a repeated training; the stack as built as a product; real "
            "data in the simulation; weights trained after real files were read. More steps: 4,000 on three "
            "seeds 'once', the twin of 8,000 is a judge and no rung; nothing beyond. More seeds: seeds 3 and 4 "
            "'once', 'No third round', and none under the guard. The test eyes: each run 'once'; silent on a "
            "later experiment. A change of the rule: never for 3D-1."
        ),
        "quotes": [
            "p_5_seeds34", "p_6_addendum", "p_42_last_weights", "a2_4_5_open", "a2_4_3", "a2_7_once",
            "a2_2_norepeat", "a1_a15_3", "a1_a15_4", "a2_4_6", "p_21_test",
        ],
    },
    "3_a_later_stage": {
        "in_the_text": TEXT + ", section 3",
        "answer": (
            "The only later stage that the texts know is stage R on OCTA-500. It takes over the frozen weights "
            "and thresholds, the share that rules 1 and 4 mark on eye 6006, the tests and margins of section 5 "
            "with its guards, and the gate's words about arm N. No text says what it reads where arm R is not "
            "trained out; by guard (1), which holds for every reading, no word could come from R, and on R0 the "
            "texts allow refutations and never a gain. No text names a second experiment or says what it may "
            "take over."
        ),
        "quotes": [
            "p_7_start", "p_6_frozen", "p_72_thresholds", "p_73_tests", "p_73_r2_rules", "p_73_r3_init",
            "a1_a12_there", "a1_a12_removed", "a1_a12_unclear", "a1_a12_r3_start", "a1_a12_gain", "plan_order",
        ],
    },
    "4_the_limits_that_the_texts_name": {
        "in_the_text": TEXT + ", section 4",
        "answer": (
            "Eighteen limits, each with the text's words: the two test eyes and about 32 vessels; the largest "
            "vessel; the truth of the test eyes seen when the scores were defined; prototype eyes; assumed "
            "physics on both sides; one research volume; a random family that leans away from what was measured; "
            "a held family nearer to the random one than in version 2; 2D references with 4.5 times the A-scans; "
            "tube fields that differ in everything at once, are not matched and are short; rules that are "
            "favoured; margins from 2D and a test of twice the spread; the untried guard; a preset under a "
            "notice; no motion, a flat top, sixteen samples; a thin class under a fat signal."
        ),
        "quotes": [
            "p_1_K", "p_35_runs", "a1_a17", "p_head_limits", "p_1_assumed", "a1_head_device", "a1_b3_corner",
            "a1_b7_easier", "a1_a10_45", "p_28_without", "p_28_anatomy", "a2_3_probably", "a2_11_short",
            "p_42_favours", "p_5_spread", "p_11_untried", "p_head_notice",
        ],
    },
    "5_the_guard_as_written": {
        "in_the_text": TEXT + ", section 5",
        "answer": (
            "It reads the lumen loss on 64 fixed windows of an arm's own training volumes, for seed 0 and for "
            "its twin with twice the steps, and calls the arm trained out when the twin's loss is not below 0.95 "
            "times the other. It came with amendment A10 at 01:20 UTC on 5 December 2026 and stands in version 2 "
            "of the protocol, fixed at 02:23 UTC, before any training. The finding behind it: in the last 2D "
            "experiment a comparison could not be read because one arm was not trained out. The texts foresaw an "
            "arm that is not trained out at 4,000 steps either and ask then for the word alone. They say that "
            "the line was untried and give no source for 0.95."
        ),
        "quotes": [
            "p_42_line", "a2_16", "hd_26", "c_a10_head", "c_a10_every", "c_a10_rule", "p_9_27", "a1_a11",
            "p_11_untried", "p_8_cost", "p_73_r3_steps",
        ],
    },
}

SILENT = [
    "What follows from 'not decided: not trained out' in the column 'what follows' of the table: it has no line.",
    "Which of the two places of section 5 holds for a signal volume where they differ: the default sentence, or "
    "the table with 'if S2 passes'.",
    "Whether the measurement on the one raw research volume is the one that 'the signal volume waits for'.",
    "How R1 on arteries and veins is read where S4-K decided nothing.",
    "What stage R reads, which weights (2,000 or 4,000 steps) it takes for R and for N, and whether it may give a "
    "word, where arm R is not trained out; the texts foresee the case for R0 only.",
    "What follows where every row of the rule ends under the guard.",
    "Whether a later experiment may read eyes 6007 and 6008; the texts speak of the runs of 3D-1 only.",
    "A second experiment: no text names one, or says what it may take over from 3D-1.",
    "Where the number 0.95 of the line comes from.",
    "Why the same line ends in no word in stage S and in '4,000 is the most' in R3, where the arm is read all the same.",
    "8,000 steps on three seeds, training an arm on from its saved weights, any number of steps above 8,000.",
]

FOR_THE_COORDINATOR = [
    (
        "A row under the guard has no word of the reading (amendment A26, points 14 and 18; format, 2.9). Nothing "
        "that the column 'what follows' ties to a plain 'not decided' is said of 3D-1: not 'S1 has not failed', "
        "not 'as fail' for S2, not 'R1 is read as it falls'. Whoever writes about 3D-1 for the owner should not "
        "write them as results."
    ),
    (
        "The two places of section 5 on a signal volume differ. The default sentence asks that the checks pass "
        "and that stage S has not failed S1; the table adds 'if S2 passes'. By the table no signal volume follows "
        "from 3D-1. The owner alone answers the plan's question 3; the options should say in one sentence that a "
        "signal volume is not earned, and a new protocol should have one place for the condition."
    ),
    (
        "A successor that keeps the guard as it is can end as 3D-1 did, at any number of steps. Five things about "
        "it are open in the texts and need a written answer before a new rule is fixed (what_follows.md, 5.7): "
        "what follows at the last rung; what allowance the line has for the spread between two trainings; whether "
        "the longer run is a new run or the same run trained on; whether one arm may take every row; where the "
        "number of the line comes from."
    ),
    (
        "The texts hold two ends for the same line: no word (stage S, protocol 4.2) and 'the count before is "
        "taken, and 4,000 is the most' (R3, protocol 7.3, item 3). Neither is a proposal of mine; both are "
        "before a designer in the fixed texts."
    ),
    (
        "Stage R of 3D-1 is withdrawn by no text, and no text says what it reads where arm R is not trained out. "
        "Read to the letter it could at the most refute, on arm R0, and never give the word 'a gain'. If the "
        "owner asks for OCTA-500, somebody has to decide in writing whether a stage R is run on the frozen "
        "weights of 3D-1 or waits for a successor's."
    ),
    (
        "The source that amendment A10 names for the guard (octa/eval/FOR_THE_FINAL_COMPARISON.md, items 19 to "
        "30) lies in a folder that is closed to this run and was not opened. If it holds a reason for the line "
        "of 0.95, somebody who may read it should bring that reason to the designers."
    ),
    (
        "Numbers that are used beyond the eyes named in the brief: the tube fields 7001 to 7006 (a field n is "
        "drawn from the generator [n, 0]) and the instrument's scan seeds 100 e + q of every field (600100 to "
        "600805 and 700100 to 700605). A successor names other numbers for tube fields and scans as well."
    ),
    (
        "The conditions of section 1.5 rest on the plan's defaults. The last word of the texts on the owner's "
        "ten questions is of 00:34 UTC on 5 December 2026 ('has not answered any'). Whether that still holds is "
        "not in the texts that I read."
    ),
    (
        "The scores of 3D-1 were defined by people who knew counts of the truth of all eight eyes (addendum 1, "
        "A.17), and two checks on the control family were shaped with numbers of the test eyes in view (what was "
        "not as planned, item 13). A successor that keeps those definitions and takes new test eyes should say "
        "so in its text."
    ),
]

NOT_KNOWN = [
    "Where the 0.95 of the line comes from. No text gives a source; the protocol says the line was untried.",
    "At how many steps arm R would meet the line, if at any. The record has two doublings with the same ratio.",
    "Whether the guard's word is the 'not decided' of the column 'what follows'. The three fixed texts do not "
    "say; amendment A26 and the fixed format say that it is no word of the reading.",
    "Which of the two places of section 5 holds for a signal volume, and whether the measurement on the one raw "
    "research volume is the one that the signal volume 'waits for'.",
    "What stage R reads where arm R is not trained out, which weights it takes for R and for N, and whether it "
    "is still to be run.",
    "Whether the owner has answered one of the plan's ten questions since 00:34 UTC on 5 December 2026.",
    "What the depth physics of a clinical device is. The texts say that nobody has measured it.",
    "What the package's own eyes will give in the place of the prototypes. The plan lists it as not settled.",
    "Whether a 2D reference taught with the 3D arm's A-scans a step is weaker or stronger (addendum 1: nobody "
    "has tried it), and whether the loss that addendum 2 added made the references stronger.",
    "What the source of amendment A10 says beyond the amendment's own sentence: its folder is closed to this "
    "run.",
]

REFUSED_BY_A_SAFEGUARD = "Nothing was refused. No tool and no safeguard stopped a step of this task."

# The words that the short forms above set in single quotes as words of a text. build.py searches each
# in the files before it writes anything.
QUOTED = [
    'if it was not, the word of the reading is "not decided: not trained out"',
    '"Trained out" by the loss on 64 windows has not been tried; whether a line of 0.95 is too strict or too '
    "lax for a 3D training is not known.",
    "4,000 is the most",
    "the count before is taken, and 4,000 is the most",
    "once",
    "No third round",
    "No margin is moved after a score is seen",
    "never after a score was seen",
    "No training is repeated",
    "the truth is written now",
    "if S2 passes and the checks hold",
    "if S2 passes",
    "stage S has not failed S1",
    "about 32 vessels",
    "S1 has not failed",
    "as fail",
    "R1 is read as it falls",
    "has not answered any",
    "nothing is read from R0",
    "the signal volume waits for",
    "waits for",
    "a gain",
]
