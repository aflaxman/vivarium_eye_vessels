"""Writes report/attack_missing.json: what the report of stage S leaves out.

Reads the report's three files and the list for the writer for their digests only.
Reads the clock itself. Changes no file but the result and the head line of the list.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import pathlib

EXP = pathlib.Path(__file__).resolve().parents[2]
REPORT = EXP / "report"
LIST = REPORT / "attack_missing" / "for_the_writer.md"
RESULT = REPORT / "attack_missing.json"


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def finding(
    number: str,
    title: str,
    place: str,
    missing: str,
    evidence: str,
    to_do: str,
    changes: bool = False,
    kind: str = "left out",
) -> dict[str, object]:
    return {
        "number": number,
        "title": title,
        "place_in_the_report": place,
        "what_is_missing": missing,
        "evidence": evidence,
        "what_to_add_or_take_out": to_do,
        "changes_what_a_reader_takes_away": changes,
        "kind": kind,
    }


FINDINGS = [
    finding(
        "1.1",
        "What a twin is, is not said: the guard holds two whole trainings against each other",
        "THE GUARD, 'What the guard asks', second paragraph; A. IN BRIEF ('was still learning when its "
        "training ended'); the page for the owner ('still learning', 'trained twice as long')",
        "A run of 4,000 steps is a new training from its first step, whose rate falls to 1 % over its "
        "own length (warm-up and cosine decay), with the last weights and no early stopping, and its "
        "windows are drawn from another generator than those of the run it is held against. The report "
        "explains none of it and lets a reader picture one training watched for longer. Without it the "
        "two words of arm H (trained out at 2,000 steps, not at 4,000) and the spread between seeds in "
        "D.1 cannot be followed.",
        "protocol 4.2 ('AdamW, weight decay 1e-4, rate 2e-3 with 5 % linear warm-up and cosine decay to "
        "1 %. The last weights are used: no early stopping, no choice among weights.'); protocol 12.6 "
        "('a run with 4,000 steps [arm, seed, 4000]'); addendum 2, 1.6 ('A run of 8,000 steps has the "
        "generator [arm, seed, 8000].'); harness/runs/R_s0/record.json -> generator_seed [0, 0]; "
        "R_s0_4000 -> [0, 0, 4000]; R_s0_8000 -> [0, 0, 8000]; harness/train.py, lines 276 to 280 "
        "('5 % linear warm-up, then a cosine down to 1 % of the rate', over the run's own steps) and "
        "line 317 (the generator of a run is seeded with arm, seed and steps)",
        "Add the two quotes and three plain sentences to 'What the guard asks'; reword the brief and "
        "the page to what was measured ('a training with twice the steps ended with a loss more than "
        "5 % lower'). No cause is offered.",
        changes=True,
    ),
    finding(
        "1.2",
        "The guard's words at 2,000 steps existed four hours before the reading was fixed",
        "B, the table 'What was fixed beforehand, and when'; D.9; G, 'Who decided, and when'",
        "The word 'trained out' at 2,000 steps was written at 16:54:34 UTC on 5 December 2026. After "
        "it: points 22 to 24 of amendment A26 (17:08, 17:40, 19:09 UTC), further changes to both "
        "makings, the fixing of the reading (21:05 UTC). Addendum 2 lets the losses of the training "
        "side and the word 'trained out' be seen while the queue runs. The report has only 01:48 UTC "
        "(the words at 4,000 steps) and 'before any score of a test eye existed'.",
        "harness/runs/queue.log, lines 44 and 45; COORDINATOR.md, A27, its head; COORDINATOR.md, A26, "
        "points 22 to 24 with their times; addendum 2, section 4, point 5 ('What may be seen while the "
        "queue runs: the losses of the training side, times, counts, names, the word \"trained out\", "
        "the largest difference of the two scorers.')",
        "One line in the table of B; in D.9 or G the quote, the order of the times, what was fixed "
        "before 16:54 UTC (the text 02:23, the gate 12:44, FORMAT 2.5 at 12:45, A26 points 14, 18 and "
        "20), and what the files hold on who had seen the words; where no file says it: 'not known'.",
        changes=True,
    ),
    finding(
        "1.3",
        "The trial on a test eye is told without the sentence that it came before two of the three "
        "fixed texts",
        "the head of the report; B, the table of times; F, item 1",
        "Addendum 2, section 7, names the sentences that the report says of the trial. Missing in item "
        "1: 'four minutes before addendum 1 was fixed', 'a volume of version 2's forms', and that the "
        "rules' numbers of the trial were searched on scan 0 of eye 6006. The table of times has no "
        "line for 03:19, 03:46 and 03:58 UTC, and no sentence says that addendum 1 (04:02) and "
        "addendum 2 (08:56) were fixed after these reads. Obligation 106 is met in part.",
        "addendum 2, section 7 ('At 03:58 UTC on 5 December 2026, before any training and four minutes "
        "before addendum 1 was fixed, ... a volume of version 2's forms: a network of 20 steps "
        "(03:58:07) and the rules with numbers searched on scan 0 of eye 6006 (03:58:46).')",
        "Add the three clauses to item 1, three lines to the table of B, and one sentence in the head "
        "or in B on which text was fixed before and which after those reads.",
        changes=True,
        kind="softened",
    ),
    finding(
        "1.4",
        "Stage R: section H.6 is cut short, and the page narrows it to 'which weights'",
        "H.6; the page, 'Next'; A. IN BRIEF",
        "(1) Which arm stage R reads is settled on arrival by entry 6 of 7.5: tails there, R with R0 "
        "beside; removed, R0, and then no 'gain' and no 'from the eye model' is given; unclear, R and "
        "R0 both. R0 was trained out, R was not. (2) The same silence holds for arm N (not trained out "
        "at 2,000 steps, trained out at 4,000) and for the two frozen sets of 2D-V: the texts name the "
        "weights for R0 alone. (3) R3 has a line of its own. (4) Neither the brief nor the page says "
        "that it is open whether stage R can give a word from arm R at all, though H.6 quotes the guard "
        "'for every reading'.",
        "addendum 1, A.12 (the three cases; 'with tails removed, stage R can refute and cannot show a "
        "gain'); protocol 7.3 (R1 reads R against N; R3: 'So every arm is trained out by one line, the "
        "starts from R and from N as well'); harness/runs/trained_out.json (N: at_2000 'not trained "
        "out', at_4000 'trained out'; R0: 0.9564002540322809)",
        "Add the three cases, the sentence on N and 2D-V and the quote on R3 to H.6; one sentence to "
        "the brief and to the page.",
        changes=True,
    ),
    finding(
        "1.5",
        "The page says the texts are silent on a signal volume; H.3 says more",
        "the page, 'Next'",
        "H.3 has: under any reading the table's condition 'if S2 passes' is not met, and the leave for "
        "a volume with random physics was not earned. The page drops both and says 'silent'.",
        "report.md, H.3; protocol, section 5, the table, rows S1 and S2, 'what follows'",
        "Carry the half that is not silent on the page, within its 250 words.",
        changes=True,
        kind="the page leaves out what the report has",
    ),
    finding(
        "1.6",
        "The page says the guard 'measured how long these networks need'; it did not, and the report "
        "does not say what is not known",
        "the page, 'What stands all the same'; H.4",
        "The guard measured that 2,000 and 4,000 steps were not enough for arm R by the line. At how "
        "many steps R would be trained out is not known: there is no twin of 16,000 steps and no text "
        "names one. No sentence of the report says 'not known'. The weights of the six twins of 8,000 "
        "steps are frozen and have no scores.",
        "harness/runs/trained_out.json (at_4000 is the last entry); harness/runs/freeze.json -> files "
        "(it names weights.pt of R_s0_8000, H_s0_8000, N_s0_8000, Z_s0_8000, X_s0_8000 and "
        "2D-V_s0_8000); report.md, B ('A twin of 8,000 steps has no scores.')",
        "Reword the page; add 'not known' and the state of the twins of 8,000 steps to H.4.",
        changes=True,
    ),
    finding(
        "1.7",
        "The brief does not hold the whole",
        "A. IN BRIEF",
        "The brief has what was asked, what the rule answers, the five questions and the reach. It "
        "lacks what the page has: what ran as fixed, that the test eyes are spent, what the texts name "
        "next and never, and where they are silent. A reader of the report alone finds them in D and H "
        "only.",
        "the order for the report ('the whole before the parts'); obligation 1; report.md, A",
        "Three short paragraphs in A, with findings 1.4 to 1.6 taken in.",
        changes=True,
    ),
    finding(
        "2.1",
        "The reading of 4.2 at 4,000 steps is named in THE GUARD and missing in G",
        "G, 'What the silences change in this report: nothing in a word'",
        "The text names the line for 2,000 steps only; that the twin of 8,000 steps is held to the same "
        "line against the run of 4,000 steps of seed 0 is the harness's reading. Every word of this run "
        "rests on it. It is none of the 64 places and harness/DEPARTURES.md has no entry for it.",
        "protocol 4.2; report.md, THE GUARD, 'One thing the text says shortly'; harness/DEPARTURES.md "
        "(searched)",
        "One sentence in G: the place is not in the list, where it is told, who read it so, and that "
        "'nothing in a word' holds for the 64 places and not for this one.",
    ),
    finding(
        "2.2",
        "Who read the rule of the guard before it was fixed",
        "E, limit 15",
        "Limit 15 names addendum 2 only. The protocol says of itself: 'Version 2 has not been read by "
        "an independent reader.' The rule of the guard came with version 2 (amendment A10 was added "
        "while the reader of version 1 was at work).",
        "protocol, section 11, 'Not checked'; appendix A.9; addendum 1, A.11",
        "Add the protocol's sentence to limit 15.",
    ),
    finding(
        "3.1",
        "Item 12 and limit 7: numbers read on the test eyes stand in a fixed text",
        "F, item 12; E, limit 7",
        "Left out: the numbers of the read of 03:19 UTC stand in amendment A13 and in addendum 1, B.6, "
        "and the noise rule on eye 6007 is quoted in its B.5.",
        "DISCLOSURES.md, item 12; addendum 2, 6.7 ('Numbers of the first and the last stand in addendum "
        "1 (B.5, B.6).')",
        "Add that sentence.",
        kind="softened",
    ),
    finding(
        "3.2",
        "Items 1 and 12: what the gate's search for a read of a test eye can see",
        "F, items 1 and 12",
        "The report says the gate lists every read. The gate's own step says that it reads the record "
        "of the processes that load PyTorch and nothing else.",
        "gate/gate.json -> steps -> '6b every read of a test eye in the record of processes' -> "
        "what_this_step_reads",
        "One clause with the gate's own limit.",
        kind="softened",
    ),
    finding(
        "3.3",
        "Item 24: the consequence is left out",
        "F, item 24; D.9",
        "'a misreading that the documents invite could have been made by both alike' is nowhere in the "
        "report. Under this outcome every word comes from one rule of the format that both makings "
        "read alike.",
        "DISCLOSURES.md, item 24",
        "Add the second half of the item's sentence.",
        kind="softened",
    ),
    finding(
        "3.4",
        "Item 22: what the three unnoticed faults could touch",
        "F, item 22",
        "Left out: 'two of the three act on records that the queue can write', and that the coordinator "
        "accepted in writing what the tests do not hold.",
        "DISCLOSURES.md, item 22; COORDINATOR.md, A27, point 4",
        "Add both clauses.",
        kind="softened",
    ),
    finding(
        "3.5",
        "Items 4 and 8: the two files of departures are named and not placed",
        "F, item 4",
        "No path and no word on what they hold.",
        "DISCLOSURES.md, item 4 (volumes/DEPARTURES.md, harness/DEPARTURES.md)",
        "Add the two paths and one clause.",
        kind="softened",
    ),
    finding(
        "3.6",
        "Items 6 and 7: the later fixed text made both the rule",
        "F, items 6 and 7",
        "Addendum 2, section 5, made nice 5 and the bound of 1.0 GB the rule and gives the ground for "
        "'no result depends on it'. The report tells item 6 as a departure from the protocol and gives "
        "neither sentence.",
        "addendum 2, section 5",
        "One clause to each item.",
        kind="cut short",
    ),
    finding(
        "3.7",
        "D.6: 'Nobody opened a score while the queue ran' names no ground; A28, point 5, is not in the "
        "report",
        "D.6, second paragraph",
        "No file can show that nobody opened a file. The report gives the rule and two times and not "
        "what the sentence rests on. What the coordinator had read of the scores when the report was "
        "ordered (A28, point 5) is not told.",
        "COORDINATOR.md, A28, point 5",
        "Say what the sentence rests on; add one line from A28, point 5.",
    ),
    finding(
        "4.4",
        "The volumes of the test eyes were checked by nobody",
        "E (no limit says it)",
        "The checks C1 to C4 were never asked of the volumes that every score was read on.",
        "addendum 2, 8.3 ('The scans of the test eyes are checked by nobody (section 7).'); section 10 "
        "('The 24 volumes of the test eyes are checked by nobody')",
        "A limit of its own in E.",
        kind="a sentence of the texts that the list of obligations missed",
    ),
    finding(
        "4.5",
        "What the one research volume could not give",
        "E, limit 4",
        "'Not measured at all: the level of a clinical device's noise, its mask on weak signal, its "
        "grey scale, vessels of 8 to 15 um, 840 nm, another eye'.",
        "addendum 1, B.1",
        "Add the sentence to limit 4.",
        kind="a sentence of the texts that the list of obligations missed",
    ),
    finding(
        "4.6",
        "Which device the volumes stand for",
        "B, 'The volumes'",
        "The report has the preset's name once, in limit 18. The texts name the device and its kind of "
        "angiography value.",
        "addendum 1, B.2 ('The plan's first device is the AngioVue at 3 mm on its depth step of 12.5 "
        "um. Its angiography value is a split-spectrum amplitude decorrelation'; 'what the commercial "
        "device does inside is not published')",
        "Two sentences in B.",
        kind="a sentence of the texts that the list of obligations missed",
    ),
    finding(
        "4.7",
        "The citation of the one real volume behind the ranges",
        "B, 'The families'; C, beside S2x; E, limit 4",
        "The report speaks of the research volume in three places and cites nothing.",
        "addendum 1, its head ('Data: Jie T, Ruiz Lopera S, Bouma BE, Uribe-Patarroyo N. OCTA "
        "mini-dataset: phase-unstable fovea. figshare, 2026, doi:10.6084/m9.figshare.30334420.v1.')",
        "Cite it once, in B.",
        kind="a sentence of the texts that the list of obligations missed",
    ),
    finding(
        "4.11",
        "How much the scan cannot show, and why",
        "E, limit 13",
        "Limit 13 has the rule and not the share (0.5 to 1.7 % of the class; test eyes 1.6 and 1.3 %) "
        "nor the reason (below the first 8 looks of blood).",
        "protocol, 3.3",
        "Add the share and the reason.",
        kind="a sentence of the texts that the list of obligations missed",
    ),
    finding(
        "4.12",
        "The counts of the faults of depth",
        "E, limit 13",
        "One clause and no number (3,815 places; 21.6 % of the capillaries of the nerve fibre bed "
        "below their layer).",
        "COORDINATOR.md, A6; protocol, 3.7",
        "Add the counts of 3.7.",
        kind="a sentence of the texts that the list of obligations missed",
    ),
    finding(
        "5.1",
        "A silence that is no place of the 64: what follows from the guard's word",
        "G; H.2",
        "H.2 says that the texts do not say whether the sentences of a plain 'not decided' hold for the "
        "guard's word. No place of the 64 lists it and A26 does not decide it. H does not name the "
        "texts' own rule for a place that can be read two ways (the tie rule of addendum 2) nor say "
        "that it is worded for words and for the reading of section 5.",
        "FORMAT 2.9; reading/SILENCES.md (no such place); addendum 2, its head ('the harder one is "
        "taken')",
        "Say in G or H.2 that the place is not in the list and was decided by nobody; name the tie "
        "rule and how far its wording reaches.",
    ),
    finding(
        "5.3",
        "Place 56 leaves out the last clause of the list",
        "G, place 56",
        "'part only where step 11 was started for S3 without a call, which the coordinator does not do'.",
        "reading/SILENCES.md, place 56; COORDINATOR.md, A26, point 21",
        "Add the clause.",
    ),
    finding(
        "5.4",
        "Places 12 and 27 are cut short",
        "G, places 12 and 27",
        "Place 12 gives what holds and not the other reading ('trained out: not checked'). Place 27 "
        "leaves out its reason, which bears on H.3: 'a \"not decided\" of S1 says that S1 has not "
        "failed, and a word read from no scores was not earned.'",
        "reading/SILENCES.md, places 12 and 27",
        "Add the reading and the reason.",
    ),
    finding(
        "5.5",
        "S2x and the other reading of 'within': the report does not say that A26 asked for it",
        "C, row S2, 'The other reading of within'",
        "The report works out no 'would have said'. That is against the letter of A26, point 10, and "
        "with the order for the report; the note of 03:39 UTC does not rule on it.",
        "COORDINATOR.md, A26, point 10; obligations.md, 'For the coordinator', point 5",
        "Say in that paragraph that A26 asked for it and why it is not given; the coordinator rules.",
    ),
    finding(
        "6.1a",
        "The training is not described",
        "B, 'The arms, the network, the seeds'",
        "Window 16 x 64 x 64, batch 2; AdamW, rate, warm-up, cosine decay; the loss; the changes of a "
        "window; five outputs; the last weights.",
        "protocol, 12.6, the table",
        "One paragraph or the table of 12.6.",
        kind="a reviewer from machine learning would ask",
    ),
    finding(
        "6.1b",
        "The 2D network has no size",
        "B",
        "'the U-Net of the 2D harness, 16 / 32 / 64, windows 96 x 96, batch 4'; 118,356 weights by the "
        "records. Without the two windows the '4.5 times the A-scans' cannot be followed (36,864 "
        "against 8,192).",
        "protocol, 12.6; harness/runs/2D-V_s0/record.json -> parameters, window, batch; addendum 1, A.10",
        "Add the size and the windows.",
        kind="a reviewer from machine learning would ask",
    ),
    finding(
        "6.1c",
        "How a threshold is set",
        "B",
        "Where is said; how is not (0.05 to 0.95 in steps of 0.05; the best mean score on the threshold "
        "field in the arm's own family; within 0.002 the value nearest 0.5; one for L, one for U, one "
        "for each label of P).",
        "protocol, 4.2 and 12.6",
        "Two sentences.",
        kind="a reviewer from machine learning would ask",
    ),
    finding(
        "6.1d",
        "The numbers of the rules cannot be read",
        "Annex 4.3; THE WORDS OF THIS REPORT",
        "Annex 4.3 prints q, r, beta, c, levels, low and high, and no line says what they are.",
        "protocol, 4.4; addendum 2, 1.4",
        "One line a rule.",
        kind="a reviewer from machine learning would ask",
    ),
    finding(
        "6.1e",
        "What a scan is",
        "B, 'The scores'",
        "'Six scans each' and not what differs between the six (the instrument's seed 100 e + q, and a "
        "new draw of the depth physics in the random and held families).",
        "protocol, 2.3",
        "One sentence.",
        kind="a reviewer from machine learning would ask",
    ),
    finding(
        "6.1f",
        "What a training cost",
        "B, 'What the queue ran'; H.4",
        "No time of a training. From the queue's log: 3D, 2,000 steps 534 to 695 s (18 runs), 4,000 "
        "steps 1,113 to 1,369 s (16), 8,000 steps 2,161 to 2,482 s (5); 2D, 190 to 342 s, 320 to 328 s "
        "and 653 s; 50 trainings in 12.7 of the queue's 13.6 hours, at a load of 1.9 to 7.6. No text "
        "asks for them; the owner will.",
        "harness/runs/queue.log (worked out for this list from its lines 'end train ... after n s')",
        "A small table in B, if the coordinator wants it.",
        kind="the owner would ask",
    ),
    finding(
        "6.2a",
        "What the depth physics is: no table of the families",
        "B, 'The families of depth physics'",
        "One sentence a family. The texts have the table as it stood after addendum 1.",
        "addendum 1, E.2; protocol, 2.6 (the stack as built)",
        "Add the table, as numbers of the fixed texts, marked assumed.",
        kind="a reviewer from ophthalmic imaging would ask",
    ),
    finding(
        "6.2b",
        "The voxel and the depth range",
        "THE WORDS OF THIS REPORT; B, 'The volumes'",
        "The size in the plane is never said ('A voxel is 9.87 x 9.87 x 12.5 um'); nor that the 16 "
        "samples are counted from the inner limiting membrane down to 200 um, that the top is flat, "
        "that 0.10 to 0.14 % of the capillary length lies outside, and that a scan merges two volumes.",
        "protocol, 2.2, 2.4 and 3.1",
        "Three sentences.",
        kind="a reviewer from ophthalmic imaging would ask",
    ),
    finding(
        "6.3",
        "What was learned that is no comparison is gathered nowhere",
        "A. IN BRIEF",
        "The fourteen ratios; that the two words of an arm can differ; how sharp each test was at the "
        "spread that was measured; that the machinery ran as fixed. They stand in four places.",
        "report.md, THE GUARD, C ('How sharp the test was'), D",
        "Gather them in the brief; whether the sharpness of a test may be said there in words is the "
        "coordinator's to rule.",
        kind="the owner would ask",
    ),
    finding(
        "7.1",
        "Place 6 of G tells what an empty cell of 'caught nine times in ten' means",
        "G, place 6; the tables of C",
        "With 'It is given beside every difference that does not count at +m' a reader can read from "
        "the null cells which differences counted. The note of 03:39 UTC says the report says nothing "
        "about which cells are empty.",
        "report.md, G, place 6; NOTE_FROM_THE_COORDINATOR_0339.md, point 3",
        "Accept it, or cut place 6 to its first sentence with a pointer to the list.",
        kind="for the coordinator",
    ),
    finding(
        "7.2",
        "The table of seeds 1 and 2 in D.1 is the report's own",
        "D.1",
        "No text asks for it. Beside 'R lies 0.0026 below the line' it invites the reading that the "
        "word turns with the seed. If it stays it needs finding 1.1.",
        "report.md, D.1; met.md, note 2",
        "The coordinator rules whether it stays; if so, with finding 1.1.",
        kind="for the coordinator",
    ),
    finding(
        "7.3",
        "The numbers of R2 on simulated eyes are printed and their purpose is not said",
        "E, limit 14; Annex 3.13",
        "The protocol prints them 'so that a gate which a method fails on its own simulated data is "
        "known'. No line says which number lies outside a gate, also not for the two rules, which the "
        "guard cannot concern (rule1_L.all: 0.3096 where gate (i) asks at most 0.293, and 2.9655 where "
        "gate (iii) asks 0.7 to 1.5).",
        "protocol, 7.3; report.md, Annex 3.13",
        "The coordinator rules whether it is said in words for the rules.",
        kind="for the coordinator",
    ),
    finding(
        "7.4",
        "Keys of making 1 that the report leaves out without saying so",
        "C, 'How to read this section'",
        "Under extra the frozen file holds fails_in, nothing_to_learn_in, word_of_the_score, counts_in, "
        "within_in, pass_earned_in, z_loss_not_told, depends_on_where_the_threshold_was_set, "
        "tubes_teach_more, sign_against_2D-P_differs, passes_on and stays_on. The report does not "
        "print them, by the coordinator's rule, and does not say that they exist.",
        "harness/runs/makings/making_1.json (the names of its keys); NOTE_FROM_THE_COORDINATOR_0339.md, "
        "point 5; A26, point 18",
        "Name them and the rule in C.",
        kind="for the coordinator",
    ),
]

GRAVEST = [
    "1.1 The report never says what a twin is. Each number of steps is a new training from its first "
    "step, with the rate falling to 1 % over its own length and with other windows (generator [arm, "
    "seed, 4000] and [arm, seed, 8000]). The brief and the page say 'still learning'; what was "
    "measured is that a training with twice the steps ended with a loss more than 5 % lower.",
    "1.2 The guard's words at 2,000 steps were written at 16:54 UTC on 5 December, four hours before "
    "the reading was fixed (21:05 UTC), and addendum 2 lets them be seen while the queue runs. The "
    "report gives only 01:48 UTC for the words at 4,000 steps.",
    "1.3 The trial on a test eye is told without 'four minutes before addendum 1 was fixed' and 'a "
    "volume of version 2's forms', which addendum 2 (section 7) names for the report; no sentence says "
    "that both addenda were fixed after those reads.",
    "1.4 Stage R: H.6 leaves out the three cases of entry 6 (one of them reads R0, which was trained "
    "out), the same silence for arm N, and R3's own line; the page narrows the open question to 'which "
    "weights'.",
    "1.5 and 1.6 The page says the texts are silent on a signal volume, where H.3 has that the table's "
    "condition 'if S2 passes' is unmet under any reading; and it says the guard 'measured how long these "
    "networks need', where how many steps would be enough is not known.",
    "1.7 The brief lacks what stands, what is spent and what follows; a reader of the report alone "
    "finds them after 800 lines.",
]

FOR_THE_COORDINATOR = [
    "Finding 1.2 asks for a fact that I did not find in a file: who had seen which arm had which word "
    "at 2,000 steps before the reading was fixed at 21:05 UTC. A27 shows that the coordinator knew at "
    "17:06 UTC that the word had been written. If no file holds more, the report says 'not known'.",
    "Finding 1.4 (2): the texts name the weights that stage R reads for R0 alone. For arm N (not "
    "trained out at 2,000 steps, trained out at 4,000) and for the two frozen sets of 2D-V they say "
    "nothing. This silence is not in the note of 03:39 UTC (point 8 speaks of arm R).",
    "Finding 5.1: what follows from the guard's word is a silence of section 5 that is none of the 64 "
    "places and that A26 does not decide. The texts' tie rule (the harder reading) is worded for words "
    "and for the reading of section 5; whether it reaches to what follows, no text says.",
    "Finding 2.1: the line at 4,000 steps (the same 0.95, the twin of 8,000 steps against the run of "
    "4,000 steps of seed 0) is the harness's reading of a short text. Every word rests on it. It is "
    "none of the 64 places and harness/DEPARTURES.md has no entry for it.",
    "Four rulings are asked (section 7 of the list): place 6 of G tells what an empty cell means; the "
    "table of seeds 1 and 2 in D.1 is the report's own; whether the report says in words which number "
    "of a rule lies outside a gate of R2; whether the keys of making 1 that the report leaves out are "
    "named.",
    "A28, point 5 (what the coordinator had read of the scores when the report was ordered) is not in "
    "the report, and D.6 says 'it was the first outside the queue to read them' with no ground named.",
    "Items 6 and 7 of the disclosures are told as departures; addendum 2, section 5, made both the "
    "rule at 08:56 UTC on 5 December.",
    "Nothing was found in the report that the texts say is not to be given.",
]

NOT_CHECKED = [
    "The annex was read in parts (3.1, 3.2, 3.13, 4, 5, 7, 8 and every heading); its other tables were "
    "not held against their files.",
    "met.md was held against the report for the obligations named in the list, not for all 144.",
    "Not read line by line: the protocol's 12.7 to 12.8 and appendix A.2 to A.7; addendum 1's B.4 to "
    "B.6, E.3 to E.6 and appendix G; addendum 2's 6.1 to 6.3 in part and its appendix after A.5; "
    "COORDINATOR.md, A12 to A24. Each text was also searched for 'report'. A sentence there that asks "
    "something of the report may have been missed.",
    "Whether the harness's README says that its commands refuse the test part of a record until "
    "QUEUE_ENDED stands (finding 3.7).",
    "The times of the trainings in finding 6.1f were worked out once, from the queue's log, and held "
    "by nobody else.",
    "No file of the test eyes, no trial run and no real data was opened. No Python file of the frozen "
    "folders was run. Of the records under harness/runs only keys that are no score were printed.",
]


def main() -> None:
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    text = LIST.read_text(encoding="utf-8")
    lines = text.split("\n")
    for index, line in enumerate(lines):
        if line.startswith("Written at "):
            lines[index] = (
                f"Written at {now[11:16]} UTC on 6 December 2026 (the clock was read in the step that "
                "wrote this line). By a reader who wrote none of the report and changed none of it."
            )
            break
    LIST.write_text("\n".join(lines), encoding="utf-8")
    changing = [f for f in FINDINGS if f["changes_what_a_reader_takes_away"]]
    result = {
        "what": "what the report of stage S of experiment 3D-1 leaves out: a reading by someone who "
        "wrote none of it and changed none of it",
        "written_utc": now,
        "result_file": str(RESULT),
        "list_for_the_writer": str(LIST),
        "read": {
            "report/report.md": sha256(REPORT / "report.md"),
            "report/summary_for_the_owner.md": sha256(REPORT / "summary_for_the_owner.md"),
            "report/met.md": sha256(REPORT / "met.md"),
            "report/obligations.md": sha256(REPORT / "obligations.md"),
            "DISCLOSURES.md": sha256(EXP / "DISCLOSURES.md"),
            "reading/SILENCES.md": sha256(EXP / "reading" / "SILENCES.md"),
            "protocol/protocol.md": sha256(EXP / "protocol" / "protocol.md"),
            "protocol/addendum_1.md": sha256(EXP / "protocol" / "addendum_1.md"),
            "protocol/addendum_2.md": sha256(EXP / "protocol" / "addendum_2.md"),
            "COORDINATOR.md": sha256(EXP / "COORDINATOR.md"),
        },
        "sha256_of_the_list_for_the_writer": sha256(LIST),
        "in_three_sentences": IN_THREE_SENTENCES,
        "findings": len(FINDINGS),
        "findings_that_change_what_a_reader_takes_away": len(changing),
        "the_gravest": GRAVEST,
        "the_findings": FINDINGS,
        "by_question_of_the_task": {
            "1 every obligation, and sentences of the texts that the list missed": "Of the "
            "obligations that this reading held against the report (those that the list for the "
            "writer names; not all 144 one by one), three are met in part: 106 (the trial on a test "
            "eye: finding 1.3), 1 (the whole before the parts: finding 1.7) and 144 (stage R: finding "
            "1.4). Obligation 14 took three of the texts' sentences on what is not checked and left "
            "others out (findings 2.2, 4.4, 4.5). Thirteen sentences of the texts that ask something "
            "of the report, or hold a limit, are not in the list of obligations (section 4 of the "
            "list for the writer).",
            "2 every item of the disclosures": "All 27 items are in section F. Seven are told with "
            "less than the list holds (findings 1.3, 3.1 to 3.6); none is missing.",
            "3 every silence and the four places of two readings": "All 64 places are in G and the "
            "counts agree; the four places are there with both readings. Two silences are no place of "
            "the 64 (findings 2.1 and 5.1); three places are cut short (5.3, 5.4).",
            "4 what the owner and two reviewers would ask": "Answered: why the guard is there, how "
            "near the arms lay, that the test eyes are spent. Not answered or only in part: what a "
            "twin is (1.1), how long the networks would need (1.6), whether the main network can go "
            "on to real volumes (1.4), what may be written now (1.5, on the page), what a training "
            "cost (6.1f), the training and the 2D network (6.1a, 6.1b), the thresholds and the rules "
            "(6.1c, 6.1d), the table of the families, the device and the voxel (6.2a, 4.6, 6.2b).",
            "5 anything that the texts say is not to be given": "Nothing found. Four things need a "
            "ruling of the coordinator (7.1 to 7.4).",
        },
        "held_and_found_in_order": [
            "all 27 items of the disclosures are in F",
            "all 64 places are in G, and the counts agree with reading/SILENCES.md",
            "the words, steps, calls and sentence names of the seven rows are those of making 1 "
            "(27 names, 15 different)",
            "the guard's 28 losses and 14 ratios are those of trained_out.json to six decimals; no "
            "ratio is rounded across the line",
            "the figure holds the 14 ratios in the order of the file and no reading",
            "the wording for arm N is that of addendum 2, section 3, throughout; 'anatomy' stands in "
            "six lines (keys of the gate, a heading, quotes, the denial) and 'the eye model' in one",
            "28 words and phrases of comparison were searched in the report and on the page; every hit "
            "is the question of a row, a quote or the description of a test",
        ],
        "for_the_coordinator": FOR_THE_COORDINATOR,
        "not_checked": NOT_CHECKED,
        "refused_by_a_safeguard": "Nothing was refused by a tool or a safeguard. No file of the "
        "harness, the reading, the protocol or the gate was changed; no Python file of the frozen "
        "folders was run; nothing was written outside report/attack_missing and "
        "report/attack_missing.json.",
    }
    RESULT.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(now, len(FINDINGS), len(changing), RESULT)


IN_THREE_SENTENCES = (
    "The report holds every item of the disclosures and every one of the 64 silences, gives no word "
    "that the reading did not give and reads no difference as a finding; what it leaves out lies "
    "mostly around the guard and around what follows. It never says what a twin is (a new training "
    "from its first step, with its rate schedule stretched and other windows), it does not say that "
    "the guard's first words existed four hours before the reading was fixed, it tells the trial on a "
    "test eye without the sentence that both addenda were fixed after it, and it cuts short what the "
    "texts hold for the stage on real volumes (the three cases of entry 6, arm N). The page for the "
    "owner drops two things that the report has (the unmet condition for a signal volume; that how "
    "long the networks need is not known), and the brief lacks what stands, what is spent and what "
    "follows."
)


if __name__ == "__main__":
    main()
