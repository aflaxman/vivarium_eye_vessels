# What the report of stage S of experiment 3D-1 must hold

A numbered list of 144 obligations, written 2026-12-06T03:18:29Z (UTC; the clock was read in the step that wrote this file). It is no report and tells no result beyond the word that the fixed reading gave. Each obligation names the file and the section that ask for it, quotes their words exactly, and says in one plain line what they ask of the report. Where a number of this run belongs to an obligation, it stands under 'In this run' with the file and the key.

**The state that the list is written for.** Making 1 gives every one of the seven rows the word
`not decided: not trained out`. The guard 'trained out' gave it: arm R, which every row reads,
was not trained out at 2,000 steps and not at 4,000 steps, and arm H not at 4,000. So the report
has no pass and no fail to tell. Its centre is part B.

**Kinds.** *states*: the report says it. *prints*: the report gives the numbers, in a table.
*beside a word*: a sentence that the word of a row carries. *must not*: what the report does
not say or do.

**How a quote was held.** Every quote was searched in its file by this step's script, after white space was collapsed and the marks of bold type (**) and of quoted blocks (>) were taken away; quotes of reading/fixed.json were searched in its texts. Quotes from the order for this report stand in no file and could not be searched.

**Files, with the names used below.**

| name below | file under `three_d/exp1` | SHA-256 when read |
|---|---|---|
| the protocol, version 2 | `protocol/protocol.md` | `6350e1276309ecc5f6e6af3c09d350fd52dddf910607eca6fa13faa300df6ba4` |
| addendum 1 | `protocol/addendum_1.md` | `be3203b755e4ecc4ba641551928ba8ef0b916cd0947114415d1069a1d71b578e` |
| addendum 2 | `protocol/addendum_2.md` | `afba01c66815823c2ad83b110c808fabd3af0ae383c7bc6da8fe045ff21c2007` |
| the coordinator's amendments | `COORDINATOR.md` | `d5600beac94f71cb065d82fdfb9e2dd5fa2a64c149dcedd4157c3271e67b97bc` |
| the format of the reading | `reading/records/FORMAT.md` | `146861b195f14acd77f23cd02c6777d971eb0f471aaef840dc14a58cfa7a736b` |
| the list of silences for the report | `reading/SILENCES.md` | `5ac3ca3d69054be342ac91c5c5a4f0c01063cd156b561cb9a1ce3f753793b16c` |
| the README of the reading | `reading/README.md` | `22456f78a96512d18e3db82427a4e1546d351cec4db8cc0f8eba22418ed26ebb` |
| how the reading was fixed | `reading/fixed.json` | `200a7776e2a81cbebcdd3e09ab54177fae006ebb6c4d7c6090274a8a1a8e9890` |
| the disclosures | `DISCLOSURES.md` | `61a22e97a884ab04c00e66374903cc58794749f3a921c8f92f7ebe91d9fc4aa2` |
| the order for this report | no file: the task text of this report | - |

**Parts.**

- A. What was asked, and how far any answer of stage S reaches: 1 to 15
- B. The guard 'trained out': the centre of the report: 16 to 27
- C. The words of the rows and the sentences that each word carries: 28 to 46
- D. What is printed beside the rows: the numbers of both sets of runs: 47 to 73
- E. Cuts, seeds 3 and 4, step 11: 74 to 78
- F. The word on 'anatomy': how arm N is named: 79 to 82
- G. That the queue, the two scorers, the freeze and the two makings ran as they were fixed: 83 to 97
- H. Where the texts did not decide: the silences: 98 to 104
- I. What was not as planned: every item of the disclosures: 105 to 131
- J. What the report must never do: 132 to 137
- K. What a 'not decided' leaves open, and what follows by the texts: 138 to 144

## A. What was asked, and how far any answer of stage S reaches

### 1. The whole before the parts

- Kind: states
- From (no file: the order for this report), this run writes the report: "[a description of the owner is left out] who wants the whole before the parts, in plain words and short sentences"
- From (no file: the order for this report), this run writes the report: "The report says what was asked, what the fixed rule answers, and how far the answer reaches"
- Asks: The report opens with the whole in a few sentences: what was asked; that the fixed rule gave every row the word 'not decided: not trained out' and why; and that this is a result on simulated volumes of eight prototype eyes with assumed depth physics. The parts follow.

### 2. The rule was fixed in writing before any training, in three texts that nobody changes

- Kind: states
- From `protocol/protocol.md`, the head: "From now on this file does not change. A later need for a change is an addendum file beside it"
- From `protocol/addendum_1.md`, the head: "No run of the experiment had been trained when this text was fixed, and no cache of volumes had been made"
- From `protocol/addendum_2.md`, the head: "No training of the experiment had run, no cache of volumes had been made and the whole gate had not run."
- From `protocol/addendum_2.md`, the head: "Where this text and one of them differ, this text holds."
- Asks: The report says that the rule by which the scores are read was written down before any network was trained, in a protocol and two addenda with fixed digests, and that the later text holds where they differ.
- In this run: The three files had the SHA-256 that their digest files name when this step read them (02:56 UTC on 6 December 2026): 6350e127...df6ba4, be3203b7...b578e, afba01c6...c2007. The protocol was fixed at 02:23 UTC, addendum 1 at 04:02 UTC and addendum 2 at 08:56 UTC on 5 December 2026; the queue was started at 13:05:20 UTC.
- File and key: protocol/protocol.sha256, protocol/addendum_1.sha256, protocol/addendum_2.sha256; harness/runs/queue_start.json -> written

### 3. The question of stage S

- Kind: states
- From `protocol/protocol.md`, section 1, 'Question': "Does a small 3D network that was taught the exact lumen and vessel kind of every voxel of simulated OCTA volumes find them better than rules without learning can, also when the depth physics of the test volumes is of a form it never saw?"
- Asks: The report says first, in plain words, what stage S asked. It says it as this question and adds no question of its own.
- In this run: Stage S is the simulated half. The second half of the question (real volumes) is stage R, which has not begun.

### 4. What no result of this experiment can show

- Kind: states
- From `protocol/protocol.md`, section 1, 'What no result can show': "No real volume has a label for its voxels. So no result can show that a voxel which a network calls lumen under a tail in a real eye is lumen."
- From `protocol/protocol.md`, section 1: "A pass is "not refuted", never "proven"."
- Asks: The report says that no result here, whatever its word, proves anything about the voxels of a real eye.

### 5. Stage S is simulated on both sides

- Kind: states
- From `protocol/protocol.md`, section 1: "Stage S is simulated on both sides: it says what our volumes teach, not what real scans hold."
- From `protocol/protocol.md`, section 1: "A pass in stage S says nothing about real scans."
- Asks: The report says that the result is one on simulated volumes and says nothing yet about real volumes.

### 6. The depth physics is assumed, in training and in the test

- Kind: states
- From `protocol/protocol.md`, section 1: "The depth physics of every volume here (axial shape, tail, grain, noise by depth) is assumed. The held family is of our own making too."
- From `protocol/protocol.md`, section 2.6: "All four are declared assumptions. None is a device's volume."
- From `protocol/protocol.md`, the head, 'Words': ""Assumed" marks a form or a number that nobody has measured on a clinical device."
- Asks: The report tells what is assumed from what is measured: every form of depth in these volumes is assumed, the test family too.

### 7. What the ranges of the depth physics were held against

- Kind: states
- From `protocol/addendum_1.md`, the head, 'The rule for every number of Part B': "The measured volume is a custom swept-source research system at 1040 nm, one healthy fovea. It is not a clinical device."
- From `protocol/addendum_1.md`, the head: "Nothing is fitted to them. A range stays a declared assumption that was held against one volume."
- From `protocol/addendum_1.md`, section F, 'Not checked': "Nothing here says what a clinical device does."
- Asks: Where the report names the ranges of the depth physics, it says that they are assumptions held against one raw research volume of one eye, and that this system is no clinical device.

### 8. The eyes are eight prototype networks, and their flow is not solved

- Kind: states
- From `protocol/protocol.md`, the head, 'Limits that hold for every number below': "The eyes are the eight prototype networks 6001 to 6008, read through `scene.legacy_network`. They are not the package's networks. Their flow is not solved, so every vessel renders at full signal and there is no label of speed."
- From `COORDINATOR.md`, A2: "Every report says so where a number stands."
- Asks: The report says, where its numbers stand, that the eyes are eight prototype networks (not the package's), with flow that is not solved.

### 9. Five eyes to train, one for thresholds, two to test

- Kind: states
- From `protocol/protocol.md`, section 2.1, the table: "scores; read once, after all trainings are done"
- From `protocol/protocol.md`, section 2.1, the table: "every threshold of a network and every number of a rule"
- Asks: The report gives the split: eyes 6001 to 6005 train, eye 6006 sets every threshold and every number of a rule, eyes 6007 and 6008 are the test and are read once.

### 10. No picture, array or label of the preset under the notice

- Kind: must not
- From `protocol/protocol.md`, the head, 'Limits that hold for every number below': "The preset `angiovue_3mm` is under a non-commercial notice of its own: its numbers may be reported; no picture, array or label rendered with it goes into anything for the owner or the public."
- From `COORDINATOR.md`, A3: "No picture, array or label rendered with it goes into anything meant for the owner or for the public"
- Asks: The report holds numbers only: no picture of a volume, no array and no label of this experiment, because every volume was rendered with that preset.

### 11. Stage S read nothing real, and stage R has not begun

- Kind: states
- From `protocol/protocol.md`, section 2: "Stage S reads nothing real: no picture, array, profile or label of any real data set (A5)."
- From `protocol/protocol.md`, section 7: "Stage R starts only after the freeze of section 6."
- Asks: The report says that no real data entered stage S and that the stage on real volumes has not begun. It claims nothing about real OCTA, clinical devices or pre-training on real data.

### 12. K is a reading on about 32 vessels of two eyes

- Kind: states
- From `protocol/protocol.md`, section 1: "K, the score of artery against vein, is a reading on about 32 vessels of two eyes."
- From `protocol/protocol.md`, section 1: "A difference in K says how these vessels were called. It says nothing beyond these two eyes."
- Asks: Wherever the report prints a score of artery against vein, it says on how few vessels it rests.

### 13. The truth of the test eyes was known when the rules were set

- Kind: states
- From `protocol/addendum_1.md`, A.17 (adds to section 11 of the protocol): "The truth of the test eyes 6007 and 6008 was read before any training: when the positive class was chosen (3.1), for the counts of 3.2 to 3.6, for the gates of R2 (7.3) and by the reader. The class rule, the bound of U, the size of the runs of K and the number of gate (i) were set by people who knew these counts."
- From `protocol/addendum_2.md`, 6.7 (replaces the last sentence of A.17): "Between 03:19 and 04:02 UTC volumes of them were made and read four times, before any training"
- From `protocol/addendum_2.md`, 6.7: "No threshold, no number of a rule and no training was set from a test eye, and by its builder's account no value of a score was printed from the trial."
- Asks: The report says, among the limits, that the truth of the two test eyes was known to those who set the rules, and that volumes of them were made and read four times before any training (the disclosures have the times).

### 14. What the fixed texts themselves list as not checked

- Kind: states
- From `protocol/protocol.md`, section 5: "The spread of a 3D training is not known."
- From `protocol/protocol.md`, section 11, 'Not checked': "The margins were not tested against a 3D training."
- From `protocol/addendum_2.md`, section 10, 'Not checked': "This text as fixed was read by nobody but its writer."
- Asks: Where it bears on the reading, the report says what the rule's own texts name as untried: the margins and the spread of a 3D training were not known when the rule was fixed.

### 15. The class, the scores and the arms, each explained once

- Kind: states
- From `protocol/protocol.md`, section 3.1: "In a draw, a voxel is a class voxel when at least half of its volume is lumen, or when the centre line of a piece passes through it"
- From `protocol/protocol.md`, section 3.4: "U is a score on about a tenth of the class, four fifths of it capillaries."
- From `protocol/protocol.md`, section 4.1, the table: "| R | random family, eyes 6001 to 6005 | the main arm |"
- From (no file: the order for this report), rules for what you write: "Plain words, short sentences, no jargon that is not explained once."
- Asks: Before its first table the report says once, in plain words, what a class voxel is, what L, U, K2 and P measure, and what each arm was trained on (R, N, X, Z, H, R0, the two 2D references) and what the seven rules are.

## B. The guard 'trained out': the centre of the report

### 16. What the guard asks, in plain words

- Kind: states
- From `protocol/protocol.md`, section 4.2, 'Trained out': "Trained out (amendment A10). A difference between two arms after the same number of steps can be a difference in how far each has come. So every arm from which a difference is read has a twin: seed 0 again, the same data and the same schedule stretched to 4,000 steps."
- Asks: The report explains the guard once in plain words: a network that is still learning cannot be held against another, because the gap may only be how far each has come; so each arm is trained a second time with twice the steps.

### 17. The line of the guard

- Kind: states
- From `protocol/protocol.md`, section 4.2: "The line, fixed now, reads the training side only: the lumen loss on a fixed set of 64 windows of the arm's own training volumes (drawn once with the generator seeded [arm, 99]; no changes of the values). An arm is trained out at 2,000 steps when the twin's loss on that set is not below 0.95 times the loss of seed 0."
- From `protocol/addendum_2.md`, 1.6: "The loss of "trained out" is the mean, over the batches in the order drawn (32 of two windows; 16 of four for a 2D reference), of the lumen loss as the training computes it. A run of 8,000 steps has the generator [arm, seed, 8000]."
- Asks: The report says what the guard measured: the loss on 64 fixed windows of the arm's own training volumes, after n steps and after 2 n steps, and their ratio. The arm is trained out when the ratio is 0.95 or more.
- In this run: The line stands in trained_out.json as 'line': 0.95.
- File and key: harness/runs/trained_out.json -> line

### 18. No score of a threshold or test field enters the guard

- Kind: states
- From `protocol/protocol.md`, section 4.2: "No score on a threshold or test field enters this decision."
- Asks: The report says that the guard was decided from the training side alone: nothing of eye 6006, 6007 or 6008 enters it.

### 19. Of which arms the guard is asked

- Kind: states
- From `protocol/protocol.md`, section 4.2: "This is asked of R, H, N, Z, X, 2D-V and 2D-P."
- From `protocol/addendum_1.md`, A.12 (entry 6 of 7.5): "R0 is held to "trained out" like every arm (4.2), by its twin."
- Asks: The report names the eight arms that have a twin, with one line on what each arm is.
- In this run: trained_out.json names all eight under at_2000: R, H, N, Z, X, R0, 2D-V, 2D-P.
- File and key: harness/runs/trained_out.json -> at_2000

### 20. What follows where an arm is not trained out at 2,000 steps

- Kind: states
- From `protocol/protocol.md`, section 4.2: "Where an arm of a reading is not trained out, the reading is not given a word from the runs of 2,000 steps: both of its arms are trained with 4,000 steps on three seeds, once, the rule of section 5 is applied to those, and the report gives both sets of numbers."
- From `reading/records/FORMAT.md`, 1.4: "Where an arm is not trained out at 2,000 steps, every arm of every reading that it enters is trained again"
- From `reading/records/FORMAT.md`, 1.4: "A twin of an arm that was not trained again has no scores."
- Asks: The report says which arms were trained again with 4,000 steps on three seeds and why, and that this was done once.
- In this run: R, N, Z and X were not trained out at 2,000 steps. R, H, N, Z, X and 2D-V were trained again (each enters a row with such an arm). R0 and 2D-P were trained out at 2,000 steps and were not trained again; their twins have no scores.
- File and key: harness/runs/trained_out.json -> at_2000, at_4000; harness/runs/scores.json -> runs (the names with _4000)

### 21. What follows where 4,000 steps were not enough: the word

- Kind: states
- From `protocol/protocol.md`, section 4.2: "A twin with 8,000 steps of seed 0 then says whether 4,000 was enough; if it was not, the word of the reading is "not decided: not trained out"."
- From `protocol/protocol.md`, section 5: "Three guards hold for every reading. (1) Trained out (4.2): no word from arms that were not."
- Asks: The report says that this is the case that arose: the second twin (8,000 steps) says that 4,000 steps were not enough for R and for H, so the rule gives the rows that read them no word of pass or fail.
- In this run: At 4,000 steps R and H are 'not trained out'; N, Z, X and 2D-V are 'trained out'.
- File and key: harness/runs/trained_out.json -> at_4000 -> {arm} -> word

### 22. How the guard gives the word of each row

- Kind: states
- From `reading/records/FORMAT.md`, 2.5: "`read_at_steps` is 4000 where an arm of the row has `not trained out` in `at_2000`, else 2000."
- From `reading/records/FORMAT.md`, 2.5: "Else, where the row is read at 4000 and an arm of the row has `not trained out` in `at_4000`: `word` is `not decided: not trained out`."
- Asks: The report says why all seven rows have the word: arm R is an arm of every row, and R is not trained out at 4,000 steps (H as well, in S1 and S2).
- In this run: Arms of the rows (FORMAT 2.4): S1: R, H. S2: H, R. S2x: R, X. S3: R, Z, X. S4: R, N. S4-K: R, N, 2D-V. S5: R, 2D-V. Each row of making 1 has read_at_steps 4000 and, under trained_out, R at_4000 'not trained out'.
- File and key: harness/runs/makings/making_1.json -> {row} -> read_at_steps, trained_out

### 23. Why the guard was fixed before any training

- Kind: states
- From `COORDINATOR.md`, A10: "In E35 a comparison of a pre-trained start with training from scratch could not be read, because the from-scratch arm was not trained out and its best rate differed with the size of the network."
- From `COORDINATOR.md`, A10: "'trained out' is asked of EVERY arm from which a difference is read, the pre-trained ones too (the same arm with twice the steps beside it), at every rate that is read, with the line fixed now"
- From `protocol/protocol.md`, the head: "Nothing was trained when this text was fixed: no training had been started and no volume had been made."
- Asks: The report says why the guard exists and when it was set: an earlier 2D experiment of the project could not be read for this very reason, and the line was written down before any network of this experiment was trained.

### 24. The losses, the ratios and the words of every arm at both steps, beside the line

- Kind: prints
- From `protocol/protocol.md`, section 10, blank 12: ""trained out" for each arm: the two losses and the word"
- From `protocol/protocol.md`, section 12.7: "for each arm the two losses on its 64 windows and the word"
- From `reading/records/FORMAT.md`, 1.4: "`ENTRY` has `word`: `trained out`, `not trained out` or `not checked` (no record of the run or of its twin), and beside it `loss_at_2000`, `loss_at_4000` (or `loss_at_4000`, `loss_at_8000`) and `ratio`."
- Asks: The report prints one table: for every arm at 2,000 steps (eight arms) and at 4,000 steps (six arms) the two losses, their ratio, the line 0.95, how far the ratio lies from the line, and the word. This table is the centre of the report.
- In this run: From trained_out.json (written 2026-12-06T01:48:27Z; the distance from the line is the ratio less 0.95, worked here from the file's two numbers): R at 2,000 steps: loss 0.33282647375017405 after 2,000 steps and 0.31531925220042467 after 4,000; ratio 0.9473983504001829; 0.0026 below the line; 'not trained out'. H at 2,000 steps: loss 0.3601369494572282 after 2,000 steps and 0.3464187793433666 after 4,000; ratio 0.9619084625042319; 0.0119 above the line; 'trained out'. N at 2,000 steps: loss 0.4092069584876299 after 2,000 steps and 0.38699973095208406 after 4,000; ratio 0.9457310608362562; 0.0043 below the line; 'not trained out'. Z at 2,000 steps: loss 0.33050209376960993 after 2,000 steps and 0.31132625695317984 after 4,000; ratio 0.941979681285174; 0.0080 below the line; 'not trained out'. X at 2,000 steps: loss 0.35051752533763647 after 2,000 steps and 0.33099993970245123 after 4,000; ratio 0.9443178037492279; 0.0057 below the line; 'not trained out'. R0 at 2,000 steps: loss 0.3276504399254918 after 2,000 steps and 0.313364963978529 after 4,000; ratio 0.9564002540322809; 0.0064 above the line; 'trained out'. 2D-V at 2,000 steps: loss 0.3761416133493185 after 2,000 steps and 0.36492042802274227 after 4,000; ratio 0.9701676577960673; 0.0202 above the line; 'trained out'. 2D-P at 2,000 steps: loss 0.28387477807700634 after 2,000 steps and 0.2756587229669094 after 4,000; ratio 0.9710574670784307; 0.0211 above the line; 'trained out'. R at 4,000 steps: loss 0.31531925220042467 after 4,000 steps and 0.2987372404895723 after 8,000; ratio 0.9474119908786526; 0.0026 below the line; 'not trained out'. H at 4,000 steps: loss 0.3464187793433666 after 4,000 steps and 0.32708294689655304 after 8,000; ratio 0.9441836482321644; 0.0058 below the line; 'not trained out'. N at 4,000 steps: loss 0.38699973095208406 after 4,000 steps and 0.3697679480537772 after 8,000; ratio 0.9554733982478133; 0.0055 above the line; 'trained out'. Z at 4,000 steps: loss 0.31132625695317984 after 4,000 steps and 0.2959224279038608 after 8,000; ratio 0.9505219084311427; 0.0005 above the line; 'trained out'. X at 4,000 steps: loss 0.33099993970245123 after 4,000 steps and 0.3210248169489205 after 8,000; ratio 0.969863671991911; 0.0199 above the line; 'trained out'. 2D-V at 4,000 steps: loss 0.36492042802274227 after 4,000 steps and 0.356586704030633 after 8,000; ratio 0.9771629008623492; 0.0272 above the line; 'trained out'. No entry at 4,000 steps for R0 and 2D-P: they were not trained again.
- File and key: harness/runs/trained_out.json -> at_2000 / at_4000 -> {arm} -> loss_at_2000, loss_at_4000, loss_at_8000, ratio, word; -> line

### 25. The ratios are not rounded across the line

- Kind: must not
- From (no file: the order for this report), what a report of this experiment must never do: "Report a number that is not in the frozen files, or round so that a comparison reads differently from its test."
- Asks: The report gives every ratio with at least four decimals, so that none reads as lying on the line or on its other side, and so that two ratios that differ do not read as one.
- In this run: Z at 4,000 steps: 0.9505219084311427 (trained out, 0.0005 above the line). R: 0.9473983504001829 at 2,000 and 0.9474119908786526 at 4,000 (two numbers that agree to four decimals). No ratio lies within 0.00001 of 0.95.
- File and key: harness/runs/trained_out.json

### 26. What the texts said beforehand about the line

- Kind: states
- From `protocol/protocol.md`, section 11, 'Not checked': ""Trained out" by the loss on 64 windows has not been tried; whether a line of 0.95 is too strict or too lax for a 3D training is not known."
- Asks: The report quotes this sentence as a limit that was written before any training. It does not argue that the line was too strict or too lax, and it does not soften the word with it.

### 27. The guard gives the scores of both sets of runs no word

- Kind: must not
- From (no file: the order for this report), what the reading gave: "The texts ask that the report gives the numbers of both sets of runs (2,000 and 4,000 steps): it gives them, in tables, each under a sentence that says that the guard gives these numbers no word."
- From (no file: the order for this report), what the reading gave: "NO SENTENCE of the report or of the summary reads a difference between two arms, or between an arm and a rule, as a finding, a trend, a hint or as what the word 'would have been'"
- Asks: Every table of scores or differences stands under one sentence that says that the guard gives these numbers no word. No sentence compares two arms, or an arm and a rule, and the arms are not put in an order by a score.

## C. The words of the rows and the sentences that each word carries

### 28. What each of the seven rows asks, in one plain line

- Kind: states
- From `protocol/protocol.md`, section 5, the table: "S1, truth against rules: R less the best rule, in L and in U"
- From `protocol/protocol.md`, section 5, the table: "S2, physics: H less R, in L and in U"
- From `protocol/protocol.md`, section 5, the table: "S2x, one physics: R less X, in L and in U"
- From `protocol/addendum_1.md`, A.9 (replaces the row S3): "S3, the shortcut: R less Z and X less Z, in L and in U."
- From `protocol/protocol.md`, section 5, the table: "S4, the eye model: R less N, in L and in U"
- From `protocol/protocol.md`, section 5, the table: "S4-K, wiring: K2 of R less K2 of N."
- From `protocol/addendum_1.md`, A.10, point 1: "S4-K, depth: K2 of R less K2 of 2D-V, in both forms of 3.6."
- From `protocol/addendum_1.md`, A.10, point 1: "S5, picture against volume: P of R less the same score of 2D-V, on each of the three 2D labels and on K2."
- Asks: The report says for each row what it asked, so that the owner sees what stays open. For S4 it says it without the words 'the eye model' (part F): R beside a network taught on tubes.

### 29. The word of every row, to the letter

- Kind: states
- From `reading/records/FORMAT.md`, 2.10: "| S1, S2, S4, S5 | `pass`, `fail`, `not decided`, `not decided: not trained out`, `trained out: not checked` |"
- From (no file: the order for this report), what a report of this experiment must never do: "Give a word (pass, fail, not decided, shortcut, anatomy) that the fixed reading did not give, or soften or sharpen one."
- Asks: The report gives for each of S1, S2, S2x, S3, S4, S4-K and S5 the word 'not decided: not trained out', exactly so, and no other word anywhere: no pass, no fail, no 'shortcut', no 'anatomy'.
- In this run: making 1: word and word_on_three_seeds are 'not decided: not trained out' in all seven rows; word_on_five_seeds is null; cut is 0; read_at_steps is 4000.
- File and key: harness/runs/makings/making_1.json -> {row} -> word, word_on_three_seeds, word_on_five_seeds

### 30. Under the guard no key of a row holds a word of the reading

- Kind: must not
- From `COORDINATOR.md`, A26, point 14: "UNDER A WORD OF THE GUARD 'trained out' NO KEY OF THE ROW HOLDS A WORD OF THE READING"
- From `COORDINATOR.md`, A26, point 14: "A row that is given no word shows no 'pass' anywhere."
- Asks: The report shows no 'pass' and no 'fail' anywhere: not for a row, not for a half of S4-K, not for N with the thresholds of eye 6006.
- In this run: In making 1 the keys wiring and depth (S4-K) and word_with_thresholds_from_eye_6006 (S4) hold the guard's word.
- File and key: harness/runs/makings/making_1.json -> S4-K -> extra -> wiring, depth; S4 -> extra -> word_with_thresholds_from_eye_6006

### 31. No summary word of a row under the guard: its differences as numbers only

- Kind: must not
- From `COORDINATOR.md`, A26, point 18: "the report gives no summary word of a row under the guard, only its differences as numbers"
- From `reading/SILENCES.md`, place 30: "For the report: no summary word of a row under the guard, only its differences as numbers."
- Asks: The report prints the differences that the making gives (each d_i, the mean, the standard deviation) as numbers. It carries none of the keys beside the word that are read from the differences, and no outcome of a test ('counts', 'stays', 'within') as a word.
- In this run: Keys of 'extra' that making 1 reads from the differences under the guard, and that the report does not carry as words: S1 fails_in, nothing_to_learn_in; S2 word_of_the_score; S2x counts_in, within_in; S3 pass_earned_in, shortcut, z_loss_not_told; S4 depends_on_where_the_threshold_was_set, tubes_teach_more; S4-K and S5 sign_against_2D-P_differs; S5 passes_on, stays_on.
- File and key: harness/runs/makings/making_1.json -> {row} -> extra; -> comparisons -> {name} -> d, mean, sd

### 32. Which sentences the guard's word carries

- Kind: states
- From `reading/records/FORMAT.md`, 2.9, below the table: "The words `trained out: not checked` and `not decided: not trained out` carry only the sentences marked "always", `2D-P_is_not_trained_out` and the last six."
- From `reading/records/FORMAT.md`, 2.9: "`sentences` holds the names that apply, in this order. The makings write no prose."
- Asks: The report carries for each row exactly the sentences that making 1 names for it (27 names in seven rows, 15 different ones; the twelve entries of this part headed 'Sentence'), each in the words of the fixed text that it stands for, and no other sentence of the reading.
- In this run: S1: 4 names. S2: 4. S2x: 2. S3: 4. S4: 6. S4-K: 4. S5: 3.
- File and key: harness/runs/makings/making_1.json -> {row} -> sentences

### 33. Whether a sentence applies is held by the two makings alone

- Kind: states
- From `COORDINATOR.md`, A26, point 21 (d): "THE ANSWERS BY CONSTRUCTION HOLD NO SENTENCES, and none are added"
- From `COORDINATOR.md`, A26, point 21 (d): "The report says so where it carries a sentence."
- Asks: Where the report carries the sentences of the rows, it says once that the worked answers of the made-up cases hold no sentences: that a sentence applies rests on the two makings agreeing in every name, and on the reader who held both against the format.

### 34. Sentence S1.rules_were_set_in_the_held_family (row S1)

- Kind: beside a word
- From `protocol/protocol.md`, section 5, the table, row S1, 'what follows': "Every sentence about S1 says that the rules' numbers were set in the held family and the network's thresholds were not."
- From `protocol/protocol.md`, section 4.2, 'Thresholds': "A network's threshold never sees the held family unless the arm is H; a rule's numbers do. That still favours the rules, and it is said beside every reading against a rule."
- Asks: Beside S1 the report says that the numbers of the rules were set in the test's own family (on eye 6006) and the thresholds of the networks were not, which favours the rules.
- In this run: The best rule of all four numbers is rule4, chosen on eye 6006 in the held family.
- File and key: harness/runs/makings/making_1.json -> S1 -> sentences, extra -> best_rule; harness/runs/rules/rules.json -> best_rule, field, family

### 35. Sentence S2.easier_to_pass_than_in_version_2 (row S2)

- Kind: beside a word
- From `protocol/addendum_1.md`, B.7: "So S2 is easier to pass than in version 2, and the report says so beside S2."
- Asks: Beside S2 the report says that addendum 1 moved the trained tails nearer to the test's, so that S2 became easier to pass than the first rule had it. It says so although S2 has no pass.
- File and key: harness/runs/makings/making_1.json -> S2 -> sentences

### 36. Sentence S2.rules_were_set_in_the_held_family (row S2)

- Kind: beside a word
- From `COORDINATOR.md`, A26, point 11: "d4: S2.rules_were_set_in_the_held_family (S2, always)"
- From `protocol/protocol.md`, section 4.2, 'Thresholds': "That still favours the rules, and it is said beside every reading against a rule."
- Asks: Beside S2 the report says the same of the rules as beside S1, because S2 holds arm H against the best rule.
- File and key: harness/runs/makings/making_1.json -> S2 -> sentences

### 37. Sentence S3.the_stack_as_built_is_not_written (row S3)

- Kind: beside a word
- From `protocol/protocol.md`, section 5, the table, row S3, 'what follows': "The stack as built is not written in any case: the checks of 2.7 are properties of the data."
- From `protocol/addendum_1.md`, A.9: "What follows is as in version 2: the stack as built is not written in any case."
- Asks: Beside S3 the report says that the stack as built (the control family) is not written as a product whatever the word of S3 is.
- File and key: harness/runs/makings/making_1.json -> S3 -> sentences

### 38. Sentences S4.words_by_the_gate and S4-K.wiring.words_by_the_gate (rows S4 and S4-K)

- Kind: beside a word
- From `protocol/addendum_2.md`, section 3, 'The words': "The report does not use the word "anatomy" for R against N anywhere. Every sentence that holds R against N (S4, S4-K wiring, and in stage R "from the eye model" and (b2)) names N as "tubes with x % more (or fewer) class voxels than the eyes", x being the percentage of the five fields that train N."
- From `reading/records/FORMAT.md`, 1.7, item 1: "A making does not read it and attaches the sentences `S4.words_by_the_gate` and `S4-K.wiring.words_by_the_gate`; the report takes the word and the percentage from the gate's file."
- Asks: Beside S4 and beside the wiring half of S4-K the report names arm N by the gate's count and never by the word 'anatomy' (part F of this list has the numbers and the wording).
- In this run: The gate says 'not matched'.
- File and key: gate/gate.json -> steps -> '7 tube fields beside the training eyes' -> fields_are, the_word_anatomy_may_be_used_for_R_against_N

### 39. Sentence S4.against_short_random_tubes (row S4)

- Kind: beside a word
- From `protocol/addendum_2.md`, 1.1: "Beside S4 the report gives the number of tubes of every tube field and the share of them at 30 um, and says that a pass of S4 is a pass against short random tubes."
- From `protocol/addendum_2.md`, section 3: "In both cases the sentence of 1.1 on short random tubes stands beside."
- Asks: Beside S4 the report gives the number of tubes of each of the six tube fields and the share of them that are exactly 30 um long, and says that the tubes of arm N are short random tubes. S4 has no pass; the sentence says what a pass would have been a pass against, and no more.
- In this run: By the gate: tube field 7001: 14,063 tubes, 0.2357 of them at 30 um (mean length 102.9 um); tube field 7002: 13,925 tubes, 0.2335 of them at 30 um (mean length 104.1 um); tube field 7003: 14,093 tubes, 0.2351 of them at 30 um (mean length 102.5 um); tube field 7004: 13,732 tubes, 0.2361 of them at 30 um (mean length 103.3 um); tube field 7005: 14,057 tubes, 0.2329 of them at 30 um (mean length 103.8 um); tube field 7006: 13,994 tubes, 0.2337 of them at 30 um (mean length 104.1 um).
- File and key: gate/gate.json -> steps -> '7 tube fields beside the training eyes' -> tubes_of_every_tube_field_printed_for_S4 -> fields -> {field} -> tubes, share_of_tubes_at_30_um

### 40. Sentence S4.arm_N_stays_in_stage_R (row S4)

- Kind: beside a word
- From `protocol/protocol.md`, section 5, the table, row S4, 'what follows': "Arm N stays in stage R either way."
- Asks: Beside S4 the report says that by the fixed text arm N stays an arm of the stage on real volumes whatever S4 says.
- File and key: harness/runs/makings/making_1.json -> S4 -> sentences

### 41. Sentences S4-K.on_about_32_vessels_of_two_eyes and S5.on_about_32_vessels_of_two_eyes

- Kind: beside a word
- From `protocol/protocol.md`, section 5, the table, row S4-K, 'what follows': "Every sentence about K says "on about 32 vessels of two eyes" and gives the share of the largest run."
- From `COORDINATOR.md`, A26, point 11: "d2: S5.on_about_32_vessels_of_two_eyes (S5, always), and extra of S5 gains runs and largest_run_share as S4-K has them."
- Asks: Beside S4-K and beside S5 the report says that the score of artery against vein rests on about 32 vessels of two eyes, and gives the share of the largest run of each kind.
- In this run: Making 1 gives, for the run of R's seed 0 that the rows read (mean over the twelve main test volumes): 9 artery runs and 7 vein runs; the largest artery run holds 0.20703867460676487 of the artery voxels of K and the largest vein run 0.35937969886556526 of the vein voxels.
- File and key: harness/runs/makings/making_1.json -> S4-K -> extra -> runs, largest_run_share (the same in S5)

### 42. Sentences S4-K.the_references_see_4.5_times_the_A-scans and S5.the_references_see_4.5_times_the_A-scans

- Kind: beside a word
- From `protocol/addendum_1.md`, A.10, point 3 (adds to 4.3): "A 2D reference is taught with the window and batch of its own harness and sees 4.5 times the A-scans of a 3D arm a step. This favours the references. Both sides are held to 'trained out' (4.2), so a difference is not how far each has come; the report says the 4.5 beside S5 and S4-K."
- Asks: Beside S4-K and beside S5 the report says that a 2D reference sees 4.5 times the A-scans of a 3D arm in every step, which favours the references. It does not repeat the half 'so a difference is not how far each has come' as if it held here: arm R is not trained out.
- File and key: harness/runs/makings/making_1.json -> S4-K -> sentences; S5 -> sentences

### 43. Sentence U.what_it_is_made_of_and_the_share_of_each_band (rows S1, S2, S2x, S3 and S4)

- Kind: beside a word
- From `protocol/addendum_1.md`, A.13 (adds to 3.6): "Every sentence about U says what it is made of: about a tenth of the class, four fifths of it capillaries (3.4), and the share of each band."
- From `reading/records/FORMAT.md`, 1.7, item 7: "is the report's, from `U.10_15.positives`, `U.15_25.positives` and `U.25_up.positives` of `scores.json`; the makings do not give it."
- Asks: Wherever the report prints U (the score under another vessel), it says what U is made of (about a tenth of the vessel voxels, four fifths of them capillaries) and gives the share of each of the three bands. The shares are worked by the report from the three counts.
- In this run: The shares are not in any making; they are not worked out in this list.
- File and key: harness/runs/scores.json -> runs -> {run} -> own -> main -> U.10_15.positives, U.15_25.positives, U.25_up.positives

### 44. Sentence rows_disagree_in_sign (rows S1, S3 and S4)

- Kind: beside a word
- From `protocol/protocol.md`, section 5, below the table: "elsewhere it reads the row "all", and if the rows disagree in sign the report says so in the same sentence as the reading."
- From `COORDINATOR.md`, A26, 'What fell or is left': "rows_disagree_in_sign stays carried under a word of the guard"
- From `reading/records/FORMAT.md`, 2.3: "`rows_disagree_in_sign` is `true` where the mean of the row "all" is above 0 and that of "wide" or "capillary" below 0, or the reverse; a mean of exactly 0 disagrees with nothing"
- Asks: Beside S1, S3 and S4 the report says, in the sentence that gives the word, that in the differences named the rows 'all', 'wide' and 'capillary' do not have one sign. It names the differences where the making says so and reads nothing from it.
- In this run: The making gives the key for every difference in L.all and U.all; which of them are true is in the file and is not listed here.
- File and key: harness/runs/makings/making_1.json -> {row} -> comparisons -> {name} -> rows_disagree_in_sign, rows

### 45. Sentence read_at_4000_steps (all seven rows)

- Kind: beside a word
- From `reading/records/FORMAT.md`, 2.9, the table: "| `read_at_4000_steps` | `read_at_steps` is 4000 |"
- From `reading/records/FORMAT.md`, 2.5: "At 4000 the comparisons read the runs `{arm}_s{seed}_4000` of every arm of the row."
- Asks: Beside every row the report says that the row was read from the runs of 4,000 steps, and that the numbers of the runs of 2,000 steps stand beside.
- In this run: read_at_steps is 4000 in all seven rows.
- File and key: harness/runs/makings/making_1.json -> {row} -> read_at_steps, comparisons, comparisons_at_2000_steps

### 46. The sentences that the guard's word does not carry

- Kind: must not
- From `reading/records/FORMAT.md`, 2.9, the table: "| `S1.not_decided.has_not_failed` | S1 `not decided` |"
- From `reading/records/FORMAT.md`, 2.9, the table: "| `S2.not_decided.as_fail` | S2 `not decided` |"
- From `reading/records/FORMAT.md`, 2.9, the table: "| `S5.not_decided.R1_is_read_as_it_falls` | S5 `not decided` |"
- From `reading/records/FORMAT.md`, 2.9, below the table: "A sentence of a pass, a fail or a `not decided` applies by `word`."
- From `reading/SILENCES.md`, place 58: "`S2x.X_was_cut` and `S3.X_less_Z_counts.X_was_taught_a_hard_physics` are not carried there"
- Asks: The report gives as a sentence of the reading none of the sentences of a pass, of a fail or of a plain 'not decided': not 'S1 has not failed', not 'as fail', not 'R1 is read as it falls', not 'one fixed physics does not carry', not 'drawing the physics at random bought nothing', not 'the loss of Z cannot be told', not 'tubes teach more', not 'depends on where the threshold was set', not '2D-P was tested in the physics it was taught in'. Making 1 names none of them.
- In this run: The sentence 2D-P_is_not_trained_out is not named either: 2D-P is 'trained out' at 2,000 steps.
- File and key: harness/runs/makings/making_1.json -> {row} -> sentences

## D. What is printed beside the rows: the numbers of both sets of runs

### 47. Both sets of numbers: the runs of 2,000 steps and the runs of 4,000 steps

- Kind: prints
- From `protocol/protocol.md`, section 4.2: "the rule of section 5 is applied to those, and the report gives both sets of numbers"
- From `reading/records/FORMAT.md`, 2.5: "The comparisons are given all the same."
- From `reading/records/FORMAT.md`, 2.3: "| `comparisons_at_2000_steps` | the same from the runs of 2,000 steps where `read_at_steps` is 4000, else `null` |"
- Asks: The report prints, for every run of both sets, the scores that the rows read, and for every difference of every row the d_i, their mean and their standard deviation, once from the runs of 4,000 steps and once from the runs of 2,000 steps. The table stands under the sentence that the guard gives these numbers no word, and no sentence compares two of its lines.
- In this run: 42 runs stand in scores.json (24 of 2,000 steps, 18 of 4,000 steps), each with its set 'own'; N has a second set 'eye6006'. Making 1 gives every row 'comparisons' and 'comparisons_at_2000_steps'; 'comparisons_on_five_seeds' is null. What was printed at 02:48 UTC holds nine names for every run and rule (report_printed_0248.txt, 95 lines).
- File and key: harness/runs/scores.json -> runs -> {run} -> own -> main; harness/runs/makings/making_1.json -> {row} -> comparisons, comparisons_at_2000_steps -> {name} -> d, mean, sd, n, margin, bound

### 48. L and U in three rows, each with its recall

- Kind: prints
- From `protocol/protocol.md`, section 5, below the table: "Every reading of L and U is given for the row "all" and, beside it, for the rows "wide" and "capillary" with their recall (3.6)."
- From `protocol/protocol.md`, section 3.6: "Beside each row its recall, h / (h + m), is printed."
- From `protocol/protocol.md`, section 3.1: "So every score on the class is reported three times: all, wide vessels, capillaries (3.6)."
- Asks: Every score of lumen (L) and of lumen under another vessel (U) is printed for the rows 'all', 'wide' and 'capillary', each with its recall, for every 3D run and for every rule. The table stands under the sentence that the guard gives these numbers no word, and no sentence compares two of its lines.
- File and key: harness/runs/scores.json -> runs -> {run} -> own -> main -> L.all, L.wide, L.capillary, U.all, U.wide, U.capillary, each also with .recall; -> rules -> main -> {rule}_{number}; making_1.json -> {row} -> comparisons -> {name} -> rows

### 49. K2 in both forms, with the share of the largest run; K3 and Kv beside

- Kind: prints
- From `protocol/protocol.md`, section 3.6, 'K without the largest vessel': "A difference in K counts only when it counts in both forms (section 5). Beside every K stands the share of its voxels that the largest run of each kind holds."
- From `protocol/protocol.md`, section 3.6, 'Kv': "It is printed with the number of runs; no rule reads it."
- From `protocol/addendum_2.md`, 1.5: "In the second form a pixel counts when it counts in the first form and its A-scan holds no voxel of the largest artery run or of the largest vein run of its eye."
- Asks: The report prints K2 in both forms (all vessels; without the largest run of each kind) for every run, and beside every K the share of the largest artery run and of the largest vein run and the number of runs. K3 in both forms and Kv are printed beside, marked as read by no row. The table stands under the sentence that the guard gives these numbers no word, and no sentence compares two of its lines.
- In this run: Making 1 gives, for the run of R's seed 0 that the rows read (mean over the twelve main test volumes): 9 artery runs and 7 vein runs; the largest artery run holds 0.20703867460676487 of the artery voxels of K and the largest vein run 0.35937969886556526 of the vein voxels.
- File and key: harness/runs/scores.json -> runs -> {run} -> own -> main -> K2, K2.without_largest, K3, K3.without_largest, Kv, largest_run_share.artery, largest_run_share.vein, runs.artery, runs.vein

### 50. The reference of K: every voxel of the commoner kind

- Kind: prints
- From `protocol/addendum_1.md`, A.15, point 7 (replaces the last sentence of 4.4): "For K the reference is the rule 'every voxel (K2: every pixel) is of the kind that is commoner among the K voxels (the K2 pixels) of the truth of eye 6006'. The gate prints which kind that is."
- Asks: Beside K the report prints what the rule 'every voxel is of the commoner kind' scores, and which kind that is.
- In this run: The gate: the commoner kind among the K voxels and among the K2 pixels of eye 6006 is 'vein' (6,001 artery and 6,605 vein voxels; 3,593 and 4,239 pixels).
- File and key: gate/gate.json -> steps -> '9 printed for the report' -> eye_6006; harness/runs/scores.json -> rules -> every_voxel_of_the_commoner_kind

### 51. Which kind is on top, at the pixels with both kinds

- Kind: prints
- From `protocol/protocol.md`, section 3.6, 'K2': "At the pixels with both kinds the 3D networks are asked which is on top; that share is reported."
- Asks: The report prints this share for the 3D runs, with the number of such pixels, marked as read by no row.
- File and key: harness/runs/scores.json -> runs -> {run} -> own -> main -> on_top.right, on_top.pixels

### 52. The rate e with its two parts, for Z, X and R

- Kind: prints
- From `protocol/addendum_1.md`, A.9: "Printed in every case, for Z, X and R: the two parts of e, e itself, and the old share of marks in voxels with tail and no class voxel (3.6 has it "reported beside")."
- From `protocol/addendum_2.md`, 6.3: "What is printed stands, with two rates more, each under a name of its own and read by no rule: e as addendum 1 worded it, and e with both parts pooled over the volume (the draft's form)."
- From `protocol/addendum_2.md`, 6.3: "A volume without such a sample has no e and is left out of the mean over the volumes (1.5)."
- Asks: The report prints for the runs of Z, X and R, for the L marks and for the U marks: the rate e (how much more of the empty voxels with a tail an arm marks than of the empty voxels without one), its tail part, its empty part, the samples it was read in, the old share of marks, e as addendum 1 worded it and e pooled. It says once what e is, that no word 'shortcut' was given, and that for U the second part lies outside the mask. The table stands under the sentence that the guard gives these numbers no word, and no sentence compares two of its lines.
- In this run: S3 has the guard's word; 'shortcut' is null in making 1.
- File and key: harness/runs/scores.json -> runs -> {run} -> own -> main -> e.L, e.L.tail_part, e.L.empty_part, e.L.samples, e_pooled.L, e_as_addendum_1.L (with .tail_part, .empty_part), marks_in_tail_without_class; the same with U, and marks_in_tail_without_class.U

### 53. The score without a threshold: the area under precision against recall

- Kind: prints
- From `protocol/protocol.md`, section 3.6: "for every network, and for the rules 1 to 3, a score that needs no threshold: the area under precision against recall of its lumen answer over the voxels outside I"
- From `protocol/protocol.md`, section 6: "The score without a threshold is computed once, by the harness, and is marked so."
- From `protocol/addendum_2.md`, 1.5: "No rule reads this number; it stays computed once, by the harness."
- Asks: The report prints this score for every 3D run and for rules 1 to 3, and marks it as computed once: it is the one score that the second scorer did not compute again. The table stands under the sentence that the guard gives these numbers no word, and no sentence compares two of its lines.
- In this run: The key ends in '.once'. Among the rules it stands under rule1_L.all, rule2_L.all and rule3_L.all.
- File and key: harness/runs/scores.json -> runs -> {run} -> own -> main -> area_under_precision_recall.once; -> rules -> main -> rule1_L.all (and rule2_L.all, rule3_L.all) -> area_under_precision_recall.once

### 54. P on the three 2D labels, each beside the Dice of 'every A-scan marked'

- Kind: prints
- From `protocol/addendum_1.md`, A.10, point 4 (adds to 3.6): "Beside every P stands the Dice of 'every A-scan marked' on that label"
- From `protocol/protocol.md`, section 3.6, 'P': "so a method that marks every pixel has a Dice of 0.80 to 0.85 on it; that number stands beside every P on "lumen""
- Asks: The report prints P on 'lumen', 'large' and 'capillary' for every run, and beside each the score that a method would have that marks every pixel, so that a high P on 'lumen' is not misread. The table stands under the sentence that the guard gives these numbers no word, and no sentence compares two of its lines.
- In this run: Making 1 gives the three floors of the run of R's seed 0 that the rows read: 0.8103 (lumen), 0.1647 (large), 0.7061 (capillary).
- File and key: harness/runs/scores.json -> runs -> {run} -> own -> main -> P.lumen, P.large, P.capillary, each also with .every_pixel_marked; making_1.json -> S5 -> extra -> every_pixel_marked

### 55. 2D-P beside 2D-V: on the twelve main scans, and R in its own family on four

- Kind: prints
- From `protocol/addendum_1.md`, A.10, point 1: "Beside both, with no rule reading them: the same differences against 2D-P on the pictures of the twelve main test scans, and R on its four own-family test volumes (eyes 6007 and 6008, q = 0 and 1) less 2D-P on the pictures of the same four scans."
- From `protocol/addendum_1.md`, A.10, point 1: "Where a sign against 2D-P differs from the sign against 2D-V, the report says so in the sentence of the reading, with the words "2D-P was tested in the physics it was taught in"."
- From `reading/records/FORMAT.md`, 2.4: "The own-family differences of K2 stand in the row S5 and belong beside the depth half of S4-K as well (addendum 1, A.10)."
- Asks: Beside S4-K (depth) and S5 the report prints the same differences against the second 2D reference, 2D-P, and R in its own family less 2D-P on the four pictures, as numbers. The sentence on the sign is not said: making 1 names it in neither row. The table stands under the sentence that the guard gives these numbers no word, and no sentence compares two of its lines.
- In this run: sign_against_2D-P_differs is [] in S4-K and in S5. 2D-P is read at 2,000 steps (it is 'trained out' there and was not trained again), R at 4,000.
- File and key: harness/runs/makings/making_1.json -> S4-K -> comparisons -> R-2D-P.K2, R-2D-P.K2.without_largest; S5 -> comparisons -> R-2D-P.*, R.own_family-2D-P.*

### 56. No 'counts' or 'within' for differences that no rule reads

- Kind: must not
- From `reading/records/FORMAT.md`, 2.4: "The margins, bounds and tests of the comparisons that no rule reads (`R-N.area_under_precision_recall.once`, every `R-2D-P.*` and `R.own_family-2D-P.*`) are this file's own: the report prints no "counts" or "within" for them as if a rule had read them."
- Asks: For the differences against 2D-P, for R in its own family and for the score without a threshold the report prints numbers only and no outcome of a test.

### 57. R0 beside R

- Kind: prints
- From `protocol/addendum_1.md`, A.12 (entry 6 of 7.5): "It enters no reading of stage S; its scores stand beside R's."
- Asks: The report prints the scores of arm R0 (R with no tail in half of its scans) beside R's and says that R0 enters no row of stage S. The table stands under the sentence that the guard gives these numbers no word, and no sentence compares two of its lines.
- In this run: R0 has three runs of 2,000 steps; it is 'trained out' at 2,000 steps and was not trained again.
- File and key: harness/runs/scores.json -> runs -> R0_s0, R0_s1, R0_s2 -> own -> main

### 58. N with the thresholds of eye 6006, beside N with its own

- Kind: prints
- From `protocol/protocol.md`, section 4.2: "The rule of section 5 reads N with the thresholds of tube field 7006. Beside it the report gives N with thresholds set on eye 6006 in the random family, and the score without a threshold (3.6) for R and for N."
- From `protocol/protocol.md`, section 4.2: "If a reading of R against N holds with the first thresholds and not with the second, the report says in the same sentence that it depends on where the threshold was set."
- Asks: Beside S4 the report prints the scores of N with both sets of thresholds and the score without a threshold for R and for N. The sentence 'it depends on where the threshold was set' is not said: no reading of R against N holds, with either set. The table stands under the sentence that the guard gives these numbers no word, and no sentence compares two of its lines.
- In this run: word_with_thresholds_from_eye_6006 is the guard's word.
- File and key: harness/runs/scores.json -> runs -> N_s{seed} and N_s{seed}_4000 -> own / eye6006 -> main; making_1.json -> S4 -> comparisons -> R-N.L.all.eye6006, R-N.U.all.eye6006, R-N.area_under_precision_recall.once

### 59. U in three bands

- Kind: prints
- From `protocol/addendum_1.md`, A.13 (adds to 3.6): "U is printed a second time in three bands, by the calibre of the widest thick voxel above the voxel in its A-scan that is not of its own run: from 10 to under 15 um, from 15 to under 25 um, 25 um and more. No rule reads the bands."
- Asks: The report prints U in the three bands for the 3D runs and the rules, with the recall and the number of voxels of each band, marked as read by no row. The table stands under the sentence that the guard gives these numbers no word, and no sentence compares two of its lines.
- File and key: harness/runs/scores.json -> runs -> {run} -> own -> main -> U.10_15, U.15_25, U.25_up, each also with .recall and .positives

### 60. The prior by sample, beside the rules

- Kind: prints
- From `protocol/addendum_1.md`, A.13 (adds to 3.6): "Beside the rules stands a floor that reads no volume: the prior by sample."
- Asks: Beside the seven rules the report prints the floor that looks at no volume at all (it marks whole depth samples by how often they hold vessel), for L and for U.
- File and key: harness/runs/scores.json -> rules -> main -> prior_L.all, prior_U.all

### 61. Which rule is the best rule of each number, and that no test eye chose it

- Kind: states
- From `protocol/protocol.md`, section 4.4: "The best rule for each number is the one with the highest score on eye 6006. No test eye chooses anything."
- From `reading/records/FORMAT.md`, 1.3: "The best rule is never chosen by a score on the test eyes: another rule may score higher there."
- Asks: The report names the best rule of each of the four numbers and says that it was chosen on eye 6006, so that another rule may score higher on the test eyes. It prints all seven rules.
- In this run: rule4 is the best rule of L.all, L.capillary, U.all and U.capillary.
- File and key: harness/runs/rules/rules.json -> best_rule; harness/runs/makings/making_1.json -> S1 -> extra -> best_rule

### 62. Each score per eye, each arm in its own family, and three more numbers beside

- Kind: prints
- From `protocol/protocol.md`, section 3.6: "Reported beside, with no rule reading them: each score per eye; each arm in its own family; L with a tolerance of one voxel (a mark counts when a voxel of P lies among its 26 neighbours or in it, a voxel of P as found likewise); the Dice of the tail label; the share of all marks that lie in voxels with tail and no lumen"
- Asks: The report prints, marked as read by no row: every score for eye 6007 and for eye 6008 apart; every arm on the test volumes of its own family; L with a tolerance of one voxel; the Dice of the tail label; the share of marks in voxels with tail and no class voxel. The table stands under the sentence that the guard gives these numbers no word, and no sentence compares two of its lines.
- In this run: H and 2D-P have no own-family part (own_family is empty for them).
- File and key: harness/runs/scores.json -> runs -> {run} -> own -> per_eye -> 6007, 6008; -> own_family; -> main -> L.tolerant, tail.dice, marks_in_tail_without_class

### 63. The three numbers of R2 on the simulated test eyes

- Kind: prints
- From `protocol/protocol.md`, section 7.3, R2: "Before the freeze the three numbers are computed for every arm and for rules 1 and 4 on the simulated test eyes 6007 and 6008 (held family; the 2D label "large" of 3.6 in the place of the official label) and printed, so that a gate which a method fails on its own simulated data is known before a real volume is read."
- From `protocol/addendum_2.md`, 1.5: "the numbers of R2 on simulated volumes are made from the marks at the L threshold, and of gate (ii) only the part that needs no 3D zone is made"
- Asks: The report prints the three depth numbers of R2 for every 3D arm and for rules 1 and 4, beside the three gates of the protocol (at most 0.293; at most 0.02; between 0.7 and 1.5), and says that of the second only a part could be made. The table stands under the sentence that the guard gives these numbers no word, and no sentence compares two of its lines.
- File and key: harness/runs/scores.json -> runs -> {run} -> own -> main -> R2.i.share_below_the_inner_plexiform_surface, R2.ii.share_more_than_a_sample_below_the_outer_plexiform, R2.ii.share_of_a_scans_read, R2.iii.depth_over_width, R2.iii.places; -> rules -> main -> rule1_L.all, rule4_L.all -> R2.*

### 64. In how many volumes a score was no number

- Kind: states
- From `protocol/addendum_2.md`, 1.5: "A score of a volume whose counts are all 0 is no number. It is left out of the mean over the volumes, and the report says in how many volumes that happened."
- From `reading/records/FORMAT.md`, 1.7, item 2: "It can be counted from `per_volume`; the makings do not give it."
- From `reading/records/FORMAT.md`, part 1, the head: "A score that was not made is an absent key."
- Asks: The report says in how many volumes a score was no number, counted from the scores of every volume. It does not mistake the 'nan' of the printed file for it: there 'nan' stands for a score that a run does not have (a 2D reference has no L, U or K3; a rule has only the names of its own number).
- In this run: By a count of this step: of 39,984 numbers of a volume of the runs and 6,920 of the rules in scores.json, none is NaN. The report makes the count itself.
- File and key: harness/runs/scores.json -> runs -> {run} -> {set} -> per_volume; -> rules -> per_volume

### 65. What a 'no' would have caught nine times in ten

- Kind: prints
- From `protocol/protocol.md`, section 5, 'What a "no" is worth': "Beside every "stays at or below", every "within" and every "not decided" the report prints the smallest true difference that the test "counts" would have caught nine times in ten at the spread that was measured."
- From `protocol/protocol.md`, section 5: "That is the plan's test and it is kept; the report says what it could see."
- From `reading/records/FORMAT.md`, 2.3: "`caught_nine_in_ten(sd, m, n)` where `counts_at_plus_margin` is false and `sd` is a number and the comparison has three or five d_i; else `null`."
- Asks: Beside the differences the report prints, where making 1 gives it, the smallest true difference that the test would have caught nine times in ten at the measured spread, and says that it is found by simulating the test with a normal form that is assumed. It says of it only how sharp the test was.
- In this run: Making 1 gives the number for some differences and null for the others, in both sets of runs.
- File and key: harness/runs/makings/making_1.json -> {row} -> comparisons / comparisons_at_2000_steps -> {name} -> caught_nine_in_ten, sd, margin, n

### 66. Every difference that lies at an edge

- Kind: prints
- From `COORDINATOR.md`, A26, point 7: "a comparison LIES AT AN EDGE where one of these is at most 0.00001 (1e-5, ten times what the two scorers may differ by)"
- From `COORDINATOR.md`, A26, point 7: "The report lists every comparison that lies at an edge, from the numbers that the makings give, and where a word of a row rests on one it gives the word that the other side of the edge would give beside it."
- Asks: The report works out, from the numbers of making 1, which differences lie within 0.00001 of an edge of a test, and lists them, or says that there is none. Under the guard no word of a row rests on a difference, so no other word is owed.
- In this run: Not worked out in this list.
- File and key: harness/runs/makings/making_1.json -> {row} -> comparisons -> {name} -> d, mean, sd, margin, bound

### 67. S2x and the other reading of 'within'

- Kind: states
- From `COORDINATOR.md`, A26, point 10: "the report says, from the d_i, mean and standard deviation that the makings give for R less X, whether the other reading of 'within' would say it"
- From `reading/SILENCES.md`, place 4: "A26 (10): for S2x the other reading is not built"
- Asks: The report says that this place decides nothing here: S2x has the guard's word, so neither reading of 'within' gives a sentence of S2x. It works out no 'would have said'.
- In this run: The sentences of S2x are named for no row by making 1.
- File and key: harness/runs/makings/making_1.json -> S2x -> word, sentences

### 68. The four places with two readings, and what they change here

- Kind: states
- From `protocol/addendum_2.md`, the head, 'How a choice was made': "Where two readings give "fail" and "not decided", the word is "not decided" and the report gives both."
- From `reading/records/FORMAT.md`, 2.8: "Four places where the texts can be read two ways and one reading gives `fail`, the other `not decided`: the word is `not decided`, and the other word is given."
- From `reading/records/FORMAT.md`, 2.8: "It is `[]` for every other row, and for a word of the guard "trained out"."
- Asks: The report names the four places (whether the ends count in 'within'; how the size is taken in 'within'; a fail of S2 without a ceiling; the fail of S5 on K2 in one form) with their two readings, and says that under the guard's word none of them changes a word: the list of other words is empty in every row.
- In this run: two_readings is [] in all seven rows.
- File and key: harness/runs/makings/making_1.json -> {row} -> two_readings

### 69. Beside S2x and S3: arm X was taught a hard physics

- Kind: states
- From `protocol/addendum_1.md`, B.4: "So arm X is taught where a plain threshold finds 0.43."
- From `protocol/addendum_1.md`, B.4: "The readings S2x and S3 say it beside their word (A.9, section C)."
- From `reading/records/FORMAT.md`, 1.7, item 4: "is a number of the text, not of a record. The sentence names carry it."
- Asks: Beside the words of S2x and S3 the report says that the one fixed physics of arm X is a hard one: in it a plain threshold finds lumen at L = 0.43, against 0.71 in the first version's. It gives the 0.43 as a number of the fixed text (one eye, one scan), not of a record.
- In this run: The two sentences that carry the 0.43 by name are not named by making 1 (they belong to a 'counts').
- File and key: protocol/addendum_1.md, B.4 and section C

### 70. Beside S4: the 36 numbers of the check C2 (c) on the tube fields

- Kind: prints
- From `protocol/addendum_2.md`, 8.2: "The report gives the 36 numbers beside S4 and says what they show: in a tube field the outer zone's largest noise lies in a sample centred outside the zone at about a quarter of the A-scans, where an eye has about a tenth, so the samples of the outer zone show less of the chain's zone noise in a tube field (0.90 to 0.94 of its mean in the six scans read so far) than in an eye (0.93 to 0.98)."
- From `protocol/addendum_2.md`, 8.2: "This was decided after the number 0.8975 was seen. It moves no rule, no range and no bound, and it is the reading of 2.7 as version 2 fixed it; the price is said here and in the report."
- Asks: Beside S4 the report gives the 36 numbers, says what they show (one more thing that parts the tube fields from the eyes: layers that do not bend), and says the price: that this check is printed and not asked in a tube field was decided after one number below the bound had been seen.
- In this run: The gate's rows of the tube fields hold C2c for each of the 36 scans; one scan lies outside the bound (tube field 7001, random, scan 1; room -0.0025).
- File and key: gate/gate.json -> steps -> '9 printed for the report' -> by_the_maker -> C1_to_C4_of_the_training_scans_printed_and_not_asked -> rows (field 7001 to 7006) -> C2c

### 71. The least room of each check over the training scans, and every scan outside a bound

- Kind: prints
- From `protocol/addendum_2.md`, 8.3: "The report gives the least room of each check over the training scans and names every scan that lies outside a bound, beside the readings of the arm that is trained on it."
- From `protocol/addendum_2.md`, 8.3: "No scan is drawn again and no range is moved for a training scan."
- Asks: The report gives the least room of C1, C2 (a), C2 (b), C2 (c), C3 (i), C3 (ii) and C4 over the 126 training scans, and names the one scan outside a bound beside the rows that read arm N (S4 and the wiring half of S4-K).
- In this run: By the gate, over 126 scans: C1 0.0183 (field 6005, random, scan 4); C2a 0.0814 (field 6004, held, scan 4); C2b 0.2615 (field 6001, random, scan 4); C2c -0.0025 (field 7001, random, scan 1; 96 scans read); C3i 0.3092 (field 7006, random, scan 4); C3ii 0.1 (field 6001, fixed, scan 0); C4_dice 0.2367 (field 7004, random, scan 0); C4_lift 0.0303 (field 7004, random, scan 0). Outside a bound: field 7001, random, scan 1 (instrument seed 700101), part C2c. That scan trains arm N.
- File and key: gate/gate.json -> steps -> '9 printed for the report' -> by_the_maker -> C1_to_C4_of_the_training_scans_printed_and_not_asked -> least_room_of_each_bound, scans_outside_a_bound

### 72. Among the limits of the assumed forms: signal that throws no tail

- Kind: states
- From `protocol/addendum_2.md`, 8.6: "The share of the gathered signal in sources without a piece in reach, which throw no tail (2.5, 2.7): 0.219 to 0.242 in the fixed family"
- From `protocol/addendum_2.md`, 8.6: "The report names it among the limits of the assumed forms (A17, point 6)."
- Asks: Among the limits of the assumed depth physics the report names the share of the signal that throws no tail, with the gate's numbers.
- File and key: gate/gate.json -> steps -> '8 C1 to C5 on eye 6006' -> share_of_gathered_signal_in_sources_without_a_piece

### 73. No score, sum of scores or ranking of its own

- Kind: must not
- From (no file: the order for this report), what a report of this experiment must never do: "Add a score, a sum of scores or a ranking that the protocol does not hold."
- Asks: The report prints the scores that the protocol names and nothing made of them: no mean over arms, no sum, no rank.

## E. Cuts, seeds 3 and 4, step 11

### 74. The cuts: none

- Kind: states
- From `protocol/addendum_2.md`, section 5, 'Cuts': "The queue writes at its first start whether `harness/budget.txt` stood, and its number."
- From `protocol/addendum_2.md`, section 5, 'Cuts': "The report gives with each cut its time and those seconds."
- From `protocol/addendum_2.md`, section 5, 'Hours': "No budget of hours is written with this addendum"
- Asks: The report says that no budget of hours stood when the queue started, so nothing was cut: every arm, every seed and every twin was trained.
- In this run: queue_start.json: budget_stood false. test_eyes_begun.json: cut 0. queue.log, first line: 'no harness/budget.txt stood: nothing is cut'. The log has one start of the queue, 50 trainings begun and 50 ended, and no job with another exit code than 0.
- File and key: harness/runs/queue_start.json -> budget_stood; harness/runs/test_eyes_begun.json -> cut; harness/runs/makings/making_1.json -> {row} -> cut; harness/runs/queue.log

### 75. Seeds 3 and 4: no row calls them

- Kind: states
- From `protocol/addendum_1.md`, A.15, point 3 (replaces a sentence of section 5): "if a reading comes out 'not decided' and, in at least one score that its row of the table names, the test is not decided and the standard deviation of that score's d_i is above half the margin"
- From `reading/records/FORMAT.md`, 2.5: "`seeds_3_and_4.called` is then false."
- From `reading/SILENCES.md`, place 11: "no call where an arm of the row was cut or lacks three seeds, nor under a word of the guard"
- Asks: The report says that the rule has a second try with two more seeds for a row that is 'not decided' by its tests, and that no row called it: a row under the guard's word calls none.
- In this run: seeds_3_and_4 is {called: false, arms: [], trained: false} in all seven rows of making 1.
- File and key: harness/runs/makings/making_1.json -> {row} -> seeds_3_and_4

### 76. Step 11 was not started, and its mend was not put in place

- Kind: states
- From `COORDINATOR.md`, A27, point 3: "If no row needs the mend, the harness stays as it was gated. The report says which it was, and whether each row that called had its seeds 3 and 4 trained at its steps (A26, point 5)."
- From `reading/records/FORMAT.md`, 1.7, item 6: "the report says for every row that called whether its seeds were trained at its steps."
- Asks: The report says that step 11 (seeds 3 and 4) was not started, that the harness stayed as it was gated, and that the mend of step 11, fixed by digest beforehand, was not put in place. No row called, so there is no row to say it of.
- In this run: step_11.json and scores_step_11.json do not stand in harness/runs.
- File and key: harness/runs (the names step_11.json, STEP_11_ENDED, scores_step_11.json are absent); DISCLOSURES.md, item 25

### 77. No margin is moved, and there is no third round

- Kind: states
- From `protocol/protocol.md`, section 5: "No margin is moved after a score is seen. No third round."
- Asks: The report says that the fixed rule moves no margin after a score was seen.

### 78. Five-seed numbers: there are none

- Kind: states
- From `protocol/addendum_1.md`, A.15, point 3: "Where an arm has five seeds for another reading, the five-seed numbers are printed beside and change no word."
- From `reading/records/FORMAT.md`, 1.7, item 5: "five-seed numbers are given where every arm of a row has seeds 3 and 4 (part 2.7)."
- Asks: The report says that no arm has seeds 3 and 4, so no five-seed number stands beside any row.
- In this run: comparisons_on_five_seeds is null in all seven rows of making 1.
- File and key: harness/runs/makings/making_1.json -> {row} -> comparisons_on_five_seeds

## F. The word on 'anatomy': how arm N is named

### 79. The bound of 10 % and what follows from it

- Kind: states
- From `protocol/protocol.md`, section 2.8: "If the mean number of class voxels of the tube fields lies more than 10 % from that of the training eyes (117,774 by the count), the report does not use the word "anatomy" for R against N; it says "tubes with so many more (or fewer) lumen voxels"."
- From `protocol/addendum_2.md`, section 3, 'The count': "The fields are matched when the mean over the six tube fields 7001 to 7006 lies within 10 % of M_R and the mean over the five that train arm N (7001 to 7005) does too."
- From `protocol/addendum_2.md`, section 3, 'The count': "The gate writes both percentages and "matched" or "not matched" into `gate/gate.json`. Nothing after the gate changes the word."
- Asks: The report gives the gate's word on the tube fields with both percentages, and the bound.
- In this run: By the gate: mean class voxels of the training eyes 6001 to 6005: 117773.8; of the tube fields 7001 to 7005: 130300.0 (0.1064 more, written 10.6 %; within 10 %: False); of 7001 to 7006: 130441.0 (0.1076 more, written 10.8 %; within 10 %: False). fields_are: 'not matched'. the_word_anatomy_may_be_used_for_R_against_N: False.
- File and key: gate/gate.json -> steps -> '7 tube fields beside the training eyes' -> mean_class_voxels, mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1, within_10_percent_of_the_training_eyes, fields_are, the_word_anatomy_may_be_used_for_R_against_N

### 80. Neither 'anatomy' nor 'the eye model' of R against N

- Kind: must not
- From (no file: the order for this report), what a report of this experiment must never do: "Say 'anatomy' or 'the eye model' of the comparison of R with N where the gate says the tube fields are not matched: the report then says 'tubes with more vessel voxels', as the texts ask."
- From `protocol/addendum_2.md`, section 3, 'The words': "names N as "tubes with x % more (or fewer) class voxels than the eyes", x being the percentage of the five fields that train N"
- Asks: Wherever the report holds R beside N (S4, the wiring half of S4-K) it names N as tubes with 10.6 % more class voxels than the eyes, and uses neither the word 'anatomy' nor 'the eye model' for it. A 'class voxel' is said once in plain words: a voxel that is at least half lumen, or that the centre line of a vessel passes through.
- In this run: x is 0.1064 (fields 7001 to 7005), written 10.6 %.
- File and key: gate/gate.json -> steps -> '7 tube fields beside the training eyes' -> mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1 -> 7001_to_7005

### 81. No tube field was drawn again, though the count was known to lie outside

- Kind: states
- From `protocol/addendum_2.md`, section 3: "No tube field is drawn again, and the rule of 2.8 by which tube fields are drawn does not move, although the count is known to lie outside"
- From `protocol/addendum_2.md`, section 3: "So the word will probably not be earned."
- Asks: The report says that the fields were known to lie outside the bound before any training (two of them had been counted), and that none was drawn again for it.

### 82. What arm N is without, all at once

- Kind: states
- From `protocol/protocol.md`, section 2.8: "What arm N is without, all at once: the wiring (trees, beds as sheets, the vessels between them), the pit and the zone, the bending of the layers."
- From `protocol/addendum_2.md`, 1.1: ""Cut to 30 to 600 um" is a clip"
- Asks: Where the report says what arm N is, it says what a tube field lacks, all of it together, that its tubes are short (a drawn length below 30 um was set to 30 um), and gives the tubes a field and the share at 30 um.
- In this run: By the gate: tube field 7001: 14,063 tubes, 0.2357 of them at 30 um (mean length 102.9 um); tube field 7002: 13,925 tubes, 0.2335 of them at 30 um (mean length 104.1 um); tube field 7003: 14,093 tubes, 0.2351 of them at 30 um (mean length 102.5 um); tube field 7004: 13,732 tubes, 0.2361 of them at 30 um (mean length 103.3 um); tube field 7005: 14,057 tubes, 0.2329 of them at 30 um (mean length 103.8 um); tube field 7006: 13,994 tubes, 0.2337 of them at 30 um (mean length 104.1 um).
- File and key: gate/gate.json -> steps -> '7 tube fields beside the training eyes' -> tubes_of_every_tube_field_printed_for_S4 -> fields

## G. That the queue, the two scorers, the freeze and the two makings ran as they were fixed

### 83. The gate passed before the queue was started

- Kind: states
- From `protocol/addendum_1.md`, B.6 (replaces 'The gate asks' of 2.7): "The gate asks: fixed, random and held pass C1 to C4; as built fails C1, C2, C3 and C4; C5 holds for all four families."
- From `protocol/protocol.md`, section 2.7: "If a family that must pass fails, or C5 does not hold, no training starts."
- Asks: The report says that the volumes were checked before any training: the three formed families passed the checks, the control family (the stack as built) failed them as it must, and no label writes the input.
- In this run: gate/report.md: 'Verdict: PASSES', written 2026-12-05T12:44:27Z, all 16 steps 'pass'.
- File and key: gate/report.md; gate/gate.json -> passes, steps

### 84. Nobody opened a score before the queue had ended

- Kind: states
- From `protocol/addendum_2.md`, section 4, point 5: "Until the file `QUEUE_ENDED` stands, no person and no process outside the queue opens the test part of a record, `scores.json`, `scores_second.json` or a file of answers on eye 6007 or 6008, with any tool"
- From `protocol/addendum_2.md`, section 4, point 5: "Nobody reads a score on the threshold fields before the freeze"
- Asks: The report says that no score was opened while the queue ran, and that the scores were first read by the command that printed them. The one direct look into the queue's folder is item 17 of the disclosures.
- In this run: QUEUE_ENDED holds 2026-12-06T02:41:15Z; the printing began at 02:48:06 UTC.
- File and key: harness/runs/QUEUE_ENDED; report_printed_0248.started; DISCLOSURES.md, item 17

### 85. The queue ran to its end, once, with every job done

- Kind: states
- From `protocol/protocol.md`, section 6, 'Queue': "(8) Thresholds on the threshold fields. (9) The test eyes, once. (10) The freeze."
- From (no file: the order for this report), what the coordinator says of the run: "The queue ended at 02:41:15 UTC on 6 December 2026 with every job done (50 trainings, the 2 jobs of the word 'trained out', 42 threshold jobs, 43 jobs on the test eyes, the second scorer on the threshold fields and on the test eyes, the comparisons, the freeze) and with no cut in force"
- Asks: The report says that the queue ran as it was fixed, from its start to its end, with the times, and what it did: how many trainings, the two decisions of the guard, the thresholds, the test eyes, the freeze.
- In this run: queue.log: started 2026-12-05T13:05:20Z; 'queue ended: every job is done' at 2026-12-06T02:41:15Z. QUEUE_ENDED holds 2026-12-06T02:41:15Z.
- File and key: harness/runs/queue.log; harness/runs/QUEUE_ENDED; harness/runs/queue_start.json

### 86. Every score that a test reads was computed twice, by separate code

- Kind: states
- From `protocol/protocol.md`, section 6, 'Twice by separate code': "Every score that a test of section 5 reads is computed by the harness and again by a second scorer that shares no code with it and reads only the saved answers and the truth files; the two must agree to 1e-6."
- From `protocol/addendum_2.md`, section 2: "They are held against each other twice: on the answers of the threshold fields before the first job of step 9 starts, and on all answers at the freeze."
- From `protocol/addendum_2.md`, section 2: "The queue does not read the test eyes while they disagree."
- Asks: The report says that two scorers that share no code computed the scores, that they were held against each other before the test eyes were read and again at the freeze, how many numbers were compared each time and the largest difference, and that they agreed. No disagreement arose, so nothing was left to the coordinator to decide.
- In this run: On the threshold fields, before the test eyes were read (written 2026-12-06T02:06:52Z): 7,974 numbers compared, largest difference 5.204170427930421e-18, disagreements 0, agree: True. At the freeze (written 2026-12-06T02:41:14Z): 23,748 numbers compared, largest difference 5.551115123125783e-17, disagreements 0, agree: True; the second scorer made what the scan could show itself: True.
- File and key: harness/runs/freeze.json -> two_scorers; harness/runs/scorers_on_the_threshold_fields.json -> two_scorers, agree, written; harness/runs/rules_against_the_scorers.json

### 87. The numbers by which the rules were chosen were held against both scorers

- Kind: states
- From `COORDINATOR.md`, A21, point 1: "THE NUMBERS BY WHICH THE RULES WERE CHOSEN ARE HELD AGAINST BOTH SCORERS BEFORE STEP 9."
- Asks: The report says that the search of the seven rules on eye 6006 was held against both scorers before any test eye was read, and that they agreed.
- In this run: rules_against_the_scorers.json (written 2026-12-06T02:09:14Z): 364 numbers compared, largest difference 1.1102230246251565e-16, agree. Before the start of the queue the coordinator's check compared 3,668 numbers, largest difference 0.0 (DISCLOSURES, item 18).
- File and key: harness/runs/rules_against_the_scorers.json -> numbers_compared, largest_difference, agree

### 88. The digest of the freeze, with its time

- Kind: states
- From `protocol/protocol.md`, section 6: "Each gets a SHA-256 in `harness/freeze.json`, and the digest of that file goes into the report with the time (UTC)."
- Asks: The report gives the SHA-256 of the freeze file and the time it was written, and says what it names: the weights, the answers, the thresholds and the scores, 1,798 files.
- In this run: freeze.json: SHA-256 b53cbca3f4061dc7b3e60b61f786c2af41a2afa3cb08c2c3d2f0f25e249fbd97 (taken by this step at 2026-12-06T03:18:29Z; the freeze's own log names the same digest), written 2026-12-06T02:41:14Z, 1,798 files named, queue_ended: True.
- File and key: harness/runs/freeze.json -> written, files; harness/runs/logs/the_freeze.log

### 89. The scores held against the freeze once more after they were printed

- Kind: states
- From `COORDINATOR.md`, A25, point 2: "the coordinator holds scores.json (and the scores of step 11) against the digests in the freeze's file once more right after the command that prints has run, and says the outcome in the report."
- From (no file: the order for this report), what the coordinator says of the run: "1,796 of them have the digest of the freeze, among them scores.json, scores_second.json, trained_out.json and test_eyes_begun.json; the two that differ are logs that gained lines after the freeze took their digests"
- Asks: The report says the outcome of that hold: 1,796 of the 1,798 files had the digest of the freeze, the score files among them, and the two that differ are logs that gained lines after the freeze had taken their digests.
- In this run: This outcome stands in the coordinator's words alone: this step found no file under the experiment that holds it.
- File and key: (no file: the coordinator's statement of 02:51 to 02:53 UTC on 6 December 2026)

### 90. The reading was fixed before any test eye was read

- Kind: states
- From `protocol/addendum_2.md`, section 4, point 3: "The SHA-256 of both makings and of the made-up records are written with the time into `harness/reading.sha256`"
- From `protocol/addendum_2.md`, section 4, point 3: "before the first job of step 9 starts. The queue refuses that job without the file"
- From `reading/README.md`, the head: "so the queue scored no run on a test eye before the reading stood."
- Asks: The report says that the code which turns scores into words was fixed by digests before the first test eye was read, with both times, and that the queue held the same digest when it began to read them and when it froze.
- In this run: reading.sha256 written 2026-12-05T21:05:08Z (SHA-256 dd39401a...ddbb2). The test eyes were read from 2026-12-06T02:09:14Z on (test_eyes_begun.json, with the same digest). freeze.json -> reading -> as_when_the_test_eyes_were_first_read: true.
- File and key: harness/reading.sha256; harness/runs/test_eyes_begun.json -> written, reading_sha256; harness/runs/freeze.json -> reading

### 91. The reading was made into code twice, and the two were first held against each other blind

- Kind: states
- From `protocol/addendum_2.md`, section 4, point 1: "is made into code twice, by two makers who share no code and do not read each other's."
- From `protocol/addendum_2.md`, section 4, point 5: "both are run on the real records and only this is printed: for each row, whether the two agree in the word and in every number to 1e-9. Where they differ, the coordinator decides in writing which making holds, from the names of what differs and from made-up records alone. Then scores and words are printed, in one step."
- Asks: The report says that two makings of the reading were run on the real record, that the first thing printed was 'agree' for each of the seven rows, that scores and words followed in the same step, and that making 1 is the one quoted. They agreed in every row, so the coordinator had nothing to decide between them.
- In this run: report_printed_0248.txt: 'agree' for S1, S2, S2x, S3, S4, S4-K and S5; the command ran once, 02:48:06 to 02:51:05 UTC on 6 December 2026, exit code 0, nothing on the error stream. making_1.json and making_2.json are the same bytes (SHA-256 57410f17...fbcbce).
- File and key: report_printed_0248.txt, lines 1 to 8 and 88 to 95; report_printed_0248.started, .exit, .err; harness/runs/makings/making_1.json, making_2.json

### 92. What the sameness of the two makings shows, and what not

- Kind: states
- From `DISCLOSURES.md`, item 25: "So the sameness says that both makings do what that format says on this record. It does not say by itself that the format reads the fixed texts rightly"
- From `DISCLOSURES.md`, item 24: "both makings were written by workers of one kind, from one task text and the same documents, so that their agreement is weaker evidence than the agreement of two people who work apart"
- Asks: The report says plainly how much the agreement of the two makings is worth: it shows that both do what the written format says; that the format reads the fixed texts rightly rests on the worked answers of 115 made-up cases and on the readers of the format.
- File and key: DISCLOSURES.md, items 24 and 25; reading/fixed.json -> for_the_coordinator (point 5)

### 93. A fault found after a score was seen is not mended in silence

- Kind: states
- From `protocol/addendum_2.md`, section 4, point 3: "A fault found after a score was seen is not mended in silence: the report gives the word by the code as fixed, and beside it the word by the mended code."
- Asks: If a fault of the reading is found before the report is written, the report gives the word by the code as fixed and beside it the word by the mended code. If none is known, it says that none is known.
- In this run: No such fault is named in the files that this step read.

### 94. From the printing on everything is open, and nothing is changed

- Kind: states
- From `protocol/addendum_2.md`, section 4, point 5: "From then on everything is open, and nothing is changed: no threshold, no number of a rule, no margin, no line of either making."
- Asks: The report says that since the scores were printed no threshold, no number of a rule, no margin and no line of the reading was changed.

### 95. The two test eyes were read once, and they are no longer unseen

- Kind: states
- From `protocol/addendum_2.md`, section 7, 'The rule': "Each run is read on the test eyes once."
- From (no file: the order for this report), what the reading gave: "that the two test eyes were read once and their scores printed, so that they are no longer unseen for whatever follows"
- Asks: The report says that every run was scored on eyes 6007 and 6008 once, by the queue's own step, that these scores were printed, and that the two eyes are therefore no longer unseen for anything that follows. The earlier reads of a test eye are in the disclosures (items 1, 5, 9, 12 and 13).
- In this run: The test eyes were read from 2026-12-06T02:09:14Z on.
- File and key: harness/runs/test_eyes_begun.json -> written, first_job; harness/runs/queue.log

### 96. What the step that fixed the reading could not settle

- Kind: states
- From `reading/fixed.json`, for_the_coordinator, point 5: "It did not stop the fixing; the coordinator may want a sentence on it in the report."
- From `reading/fixed.json`, for_the_coordinator, point 6: "ONE PLACE WHERE THE TWO MAKINGS STILL PART (place 50)"
- From `reading/fixed.json`, for_the_coordinator, point 7: "FOR THE REPORT, FROM THE LIST: the comparisons at an edge (place 1); the other reading of 'within' for S2x (4, 5); whether each row that called had its seeds trained at its steps (23); no summary word of a row under the guard (30); a helper that ends the process ends the making with the helper's exit code, 0 among them, and without a reading (47); a row whose helper failed in a call has the sentence of a record of another form though the record is as the harness writes it (57); the answers by construction hold no sentences (A26, point 21 (d))."
- Asks: The report has a sentence on the one function that came out alike in both makings (the test 'within'), names the one place where the two makings still part and says that it cannot arise under the harness, and holds each of the seven things that the list names for the report.
- In this run: Each of the seven is an entry of this list: the edges, 'within' for S2x, the seeds at the steps of the row, no summary word, the helper that ends the process, the helper that fails in a call, the answers without sentences.
- File and key: reading/fixed.json -> for_the_coordinator (points 5, 6 and 7); reading/SILENCES.md, places 50 and 64

### 97. The time of a making, and the room of the reading's folder

- Kind: states
- From `reading/fixed.json`, for_the_coordinator, point 8: "A real record with large spreads may need more than the hour"
- From `reading/fixed.json`, for_the_coordinator, point 9: "THE BOUND OF 30 MB ON reading/ WAS NOT KEPT FOR MOMENTS."
- From `DISCLOSURES.md`, item 25: "Each making ran once, in a process of its own (about 90 seconds each)"
- Asks: The report says that each making ran once and well within its hour, and it names, with the things that were not as planned, that the bound of 30 MB on the reading's folder was passed for moments while the reading was fixed. No item of the disclosures holds this last point.
- In this run: By the step that fixed the reading: 33,144 KB at 20:38 UTC for under a minute and 30,828 KB at 20:49 UTC; 27,712 KB afterwards.
- File and key: reading/fixed.json -> for_the_coordinator (points 8 and 9)

## H. Where the texts did not decide: the silences

### 98. The report lists every place where the texts did not decide

- Kind: prints
- From `protocol/addendum_2.md`, section 4, point 4: "Where section 5 is silent and the two makers read it differently, both take the harder reading (the tie rule of the head) before the digests are written, and the report lists every such place."
- From `reading/SILENCES.md`, the head, 'In short': "50 places of the records, 12 more from the makers' lists, and 2 that were found when the reading was fixed."
- Asks: The report lists all 64 places, each in a line or two: what the place is, the readings, and the one that holds.
- In this run: The list has 64 places (reading/SILENCES.md, SHA-256 5ac3ca3d...3b16c; fixed.json gives each in short).
- File and key: reading/SILENCES.md; reading/fixed.json -> silences_for_the_report -> in_short

### 99. The tie rule: the harder reading

- Kind: states
- From `protocol/addendum_2.md`, the head, 'How a choice was made': "Harder means that a word the project hopes for is harder to earn: a pass of S1, S2, S3, S4, S4-K and S5, the words "shortcut" and "anatomy", a gain of R1."
- Asks: The report says by which rule a silence was settled: the reading that makes a hoped-for word harder to earn.

### 100. Who decided the silences, and when

- Kind: states
- From `reading/SILENCES.md`, the head, 'Who decided': "Amendment A26 of the coordinator (`COORDINATOR.md`, 24 points, written between 13:55 and 19:09 UTC on 5 December 2026) decided the places, before the reading was fixed and before any score of a test eye existed."
- Asks: The report says that the coordinator decided the places in writing, before the reading was fixed and before any score of a test eye existed.
- File and key: COORDINATOR.md, A26 (24 points)

### 101. Where the two makers had first read differently, and where they still part

- Kind: states
- From `reading/SILENCES.md`, the head, 'In short': "In 11 places of the records the two makers had first read differently (11, 27, 29, 31, 32, 38, 42, 43, 44, 46, 50). In 3 places both had first taken the same reading and it was not the harder one (28, 35, 45); A26 turned all three. In one place the two makings still part (50); it cannot arise under the harness. Three places are no silences: the text decides (3, 17, 20; and 6 (a))."
- From `reading/SILENCES.md`, place 50: "The two makings part here and stay as they are"
- From `reading/SILENCES.md`, places 48, 49 and 50: "NOT DECIDED BY A26."
- Asks: The report gives these counts: 11 places first read differently, 3 where both first took the easier reading and were turned, 3 that the amendment does not decide (48, 49, 50), 1 where the makings still part (50), and says of the last that no record of the queue and no run under the harness can reach it.
- File and key: reading/SILENCES.md, the head and places 48 to 50

### 102. A making that ends without a reading

- Kind: states
- From `COORDINATOR.md`, A26, point 24 (c): "'An exit code that is not 0' of point 19 (d) does not hold in that one state; the report says so."
- From `reading/SILENCES.md`, place 47: "FOR THE REPORT, as A26 (24 (c)) asks: a making that ends with 0 and without a reading has not read; the harness refuses a making that wrote no file whatever its exit code; the frozen helper does neither."
- Asks: The report says, with the silences, that a making could end with exit code 0 and without a reading in one state that the frozen helper cannot bring about, and that the harness refuses a making that wrote no file. It says that this did not arise: both makings wrote their file.
- In this run: Both makings ended and wrote a file of 69,644 bytes; print_scores.py ended with exit code 0.
- File and key: harness/runs/makings/making_1.json, making_2.json; report_printed_0248.exit

### 103. A row whose helper fails in a call

- Kind: states
- From `reading/SILENCES.md`, place 57: "FOR THE REPORT (A26 (23)): that row has no word with the sentence "a record has a form that the harness does not write", though the record is as the harness writes it; the frozen helper cannot do this but where the machine fails."
- Asks: The report says, with the silences, that this state did not arise: every row of making 1 has a word and none has the key not_read_because.
- In this run: All seven rows of making 1 have the key word; none has not_read_because.
- File and key: harness/runs/makings/making_1.json -> {row}

### 104. Which scorer the reading reads

- Kind: states
- From `reading/records/FORMAT.md`, 1.1, below the table: "A reading reads the harness's scorer (`scores.json`), not the second scorer's file (SILENCES 1)."
- From `reading/SILENCES.md`, place 1: "(b) is the harder one, stands in no text and is not built (A26 (7))."
- Asks: The report says that the words were read from the harness's scorer alone, and that the harder way (a test must hold by the numbers of both scorers) stands in no text and was not built; the list of differences at an edge is what stands in its place.
- File and key: reading/SILENCES.md, place 1

## I. What was not as planned: every item of the disclosures

### 105. Every item, in one or two plain sentences, the gravest first

- Kind: states
- From `DISCLOSURES.md`, the head: "A list for the report of the experiment. Items are added, none is rewritten."
- From (no file: the order for this report), what a report of this experiment must never do: "Hide a departure: every item of DISCLOSURES.md is in the report, each in one or two plain sentences, the gravest first."
- Asks: The report has a section on what was not as planned that holds all 25 items, none left out and none softened, ordered by how grave each is.
- In this run: DISCLOSURES.md has 25 items (SHA-256 61a22e97...c4aa2, as read at 02:55 UTC on 6 December 2026).
- File and key: DISCLOSURES.md

### 106. What the report says of the trial on a test eye

- Kind: states
- From `protocol/addendum_2.md`, section 7, 'What the report says': "What the report says, in its section on what was not as planned: the sentences above; that the outputs are kept (`harness/runs_trial`, `harness/rules_trial.log`, `harness/kept_for_the_record`) and were opened for neither addendum and by no gate; that the scoring files were changed after 03:58 UTC for the reasons listed in H, parts 0a and F, and by this addendum; and that no copy of them as they stood at 03:58 UTC exists, so "no change follows a number of the trial" rests on their builder's word and on the reasons given. It does not say "opened by nobody" for 03:58 to 04:05 UTC."
- From `COORDINATOR.md`, A14, point 2: "they are kept as they are, for the record, and named in the report"
- Asks: The report tells the trial of 03:58 UTC on 5 December as addendum 2 words it: what was run, what its builder printed from the outputs until 04:05 UTC, that the outputs are kept and were opened by no gate, and that 'no change follows a number of the trial' rests on the builder's word. It does not say that the outputs were opened by nobody.
- File and key: protocol/addendum_2.md, section 7; DISCLOSURES.md, items 1, 5, 9 and 12

### 107. Item 1 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 1, its heading: "The test eyes were read once in a trial, before the trainings"
- Asks: The report holds this item in one or two plain sentences. In short: Before any training the builder of the scoring code tried it on one scan of test eye 6007, with a network of 20 steps and with the rules. The rule reads the test eyes once, after all trainings; every later trial on them was forbidden at 04:07 UTC.
- File and key: DISCLOSURES.md, item 1

### 108. Item 2 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 2, its heading: "A wording fault in addendum 1"
- Asks: The report holds this item in one or two plain sentences. In short: Two numbers of addendum 1 on the weight of a tail hold for a part of the range only. No range and no rule depends on the sentence.
- File and key: DISCLOSURES.md, item 2

### 109. Item 3 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 3, its heading: "The first nine findings of the protocol's first reader reached its author late"
- Asks: The report holds this item in one or two plain sentences. In short: A hand-over cut the first reader's text, so the protocol answers findings 1 to 8 and addendum 1 answers 8 to 17. Both were fixed before any training.
- File and key: DISCLOSURES.md, item 3

### 110. Item 4 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 4, its heading: "The harness and the volume maker were built from version 2"
- Asks: The report holds this item in one or two plain sentences. In short: The code was built from the protocol and brought to addendum 1 by a second pass.
- File and key: DISCLOSURES.md, item 4

### 111. Item 5 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 5, its heading: "Item 1 said too much"
- Asks: The report holds this item in one or two plain sentences. In short: Item 1 said that nobody opened the outputs of the trial. Between 03:58 and 04:05 UTC their builder printed thresholds, names, chosen numbers, times and loads from them; by its account no value of a score.
- File and key: DISCLOSURES.md, item 5

### 112. Item 6 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 6, its heading: "Trainings run at nice 5, where the protocol says nice 15"
- Asks: The report holds this item in one or two plain sentences. In short: The trainings ran at another priority on the shared machine than the protocol names. No result depends on it.
- File and key: DISCLOSURES.md, item 6

### 113. Item 7 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 7, its heading: "The bound on the experiment's disk space was raised from 0.5 GB to 1.0 GB"
- Asks: The report holds this item in one or two plain sentences. In short: The room for the experiment was doubled, because the volumes, answers and weights need 500 to 620 MB. Nothing was dropped.
- File and key: DISCLOSURES.md, item 7

### 114. Item 8 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 8, its heading: "Item 4 was written ahead of the fact"
- Asks: The report holds this item in one or two plain sentences. In short: When item 4 was written the volume maker had not yet been brought to addendum 1. The first gate said so and the trainings did not start then.
- File and key: DISCLOSURES.md, item 8

### 115. Item 9 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 9, its heading: "That no change to the four scoring files after 03:58 UTC follows a number of the trial rests on their builder's word"
- Asks: The report holds this item in one or two plain sentences. In short: No copy of the four scoring files as they were at the time of the trial exists. That no later change follows a number of the trial rests on their builder's word and listed reasons.
- File and key: DISCLOSURES.md, item 9

### 116. Item 10 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 10, its heading: "A second wording fault in addendum 1"
- Asks: The report holds this item in one or two plain sentences. In short: A count that addendum 1 gives as 1.38 is 1.328 by its own rule. No range and no bound depends on it.
- File and key: DISCLOSURES.md, item 10

### 117. Item 11 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 11, its heading: "An amendment of the coordinator was taken back within the hour"
- Asks: The report holds this item in one or two plain sentences. In short: The coordinator asked for a change of a check on the noise and took the request back within the hour, when the maker showed that the text had a reason. Nothing was changed and no training volume existed.
- File and key: DISCLOSURES.md, item 11

### 118. Item 12 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 12, its heading: "Three more reads of the test eyes before the rule of 04:07 UTC, none of them a score of a method"
- Asks: The report holds this item in one or two plain sentences. In short: Before 04:07 UTC on 5 December volumes of the test eyes were made and read three more times, for checks and for the inputs of the trial. None was a score of a method; since then no trial, check or timing has read a test eye.
- File and key: DISCLOSURES.md, item 12

### 119. Item 13 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 13, its heading: "Two checks on the control family were shaped with numbers of the test eyes in view"
- Asks: The report holds this item in one or two plain sentences. In short: Two checks that the control family must fail were worded with numbers of the test eyes in view. No threshold, no number of a rule, no range of a trained family and no training was set from a test eye.
- File and key: DISCLOSURES.md, item 13

### 120. Item 14 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 14, its heading: "The few volumes for building were made again after addendum 2"
- Asks: The report holds this item in one or two plain sentences. In short: Fourteen small volumes for building (no test eye) were made again, though the step's task said that no volumes are made, because their maker's digest had changed.
- File and key: DISCLOSURES.md, item 14

### 121. Item 15 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 15, its heading: "A hand-run of the scoring command of the test eyes was planned by the second gate and stopped before it ran"
- Asks: The report holds this item in one or two plain sentences. In short: The second gate planned to run the scoring command of the test eyes by hand, to see it refused, and stopped before it ran. The command never ran.
- File and key: DISCLOSURES.md, item 15

### 122. Item 16 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 16, its heading: "The check of the last build made two volumes of the threshold eye for its trial"
- Asks: The report holds this item in one or two plain sentences. In short: A check made two volumes of the threshold eye 6006 in its own folder for a trial. No test eye was touched.
- File and key: DISCLOSURES.md, item 16

### 123. Item 17 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 17, its heading: "At the start of the queue the coordinator looked into the queue's folder directly"
- Asks: The report holds this item in one or two plain sentences. In short: Right after the start the coordinator listed the names in the queue's folder and read two lines of its log, against the rule to look through one command only. No record and no score was opened.
- File and key: DISCLOSURES.md, item 17

### 124. Item 18 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 18, its heading: "The coordinator's check before the start ran twice"
- Asks: The report holds this item in one or two plain sentences. In short: A check before the start that was to run once ran twice, the second time with counts and a planted fault, because the first print could not tell agreement from two missing numbers. Neither prints a score.
- File and key: DISCLOSURES.md, item 18

### 125. Item 19 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 19, its heading: "Step 11 as it was built and gated could not give five seeds to some rows"
- Asks: The report holds this item in one or two plain sentences. In short: The second try with two more seeds was built so that some rows could never have got their runs. Two builds, two readings and two gates did not see it; it was found before any score existed and mended in a copy.
- File and key: DISCLOSURES.md, item 19

### 126. Item 20 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 20, its heading: "The format of the reading was amended after the two makers had begun"
- Asks: The report holds this item in one or two plain sentences. In short: The written format of the reading was amended after the two makers had begun from it: readers found four places where a hoped-for word could be earned too easily. All four were closed before any score existed.
- File and key: DISCLOSURES.md, item 20

### 127. Item 21 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 21, its heading: "A restart cut two of the checks in mid-work, and A26 grew while the makings were brought to it"
- Asks: The report holds this item in one or two plain sentences. In short: A restart of the session cut two checks in mid-work; each was begun again. The amendment on the silences grew from twelve points to twenty while the makings were brought to it. No score existed then.
- File and key: DISCLOSURES.md, item 21

### 128. Item 22 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 22, its heading: "The mend of step 11 is fixed by digest; its tests do not notice three planted faults"
- Asks: The report holds this item in one or two plain sentences. In short: The mend of step 11 was fixed by digest before any score of a test eye existed. Its tests do not notice three of five faults that a check planted; the mend itself has none of them, by reading and by wide checks.
- File and key: DISCLOSURES.md, item 22

### 129. Item 23 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 23, its heading: "When the two makings of the reading count as done was decided after four rounds of comparison"
- Asks: The report holds this item in one or two plain sentences. In short: The rule for when the two makings count as done was written after four rounds of comparison, each of which had found a finer place where the two parted that no record of the queue can reach.
- File and key: DISCLOSURES.md, item 23

### 130. Item 24 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 24, its heading: "One function of the two makings of the reading came out alike to its names, and the two makers are less apart than two people would be"
- Asks: The report holds this item in one or two plain sentences. In short: One function is alike in both makings down to its names, and both makings were written from one task text and the same documents: their agreement is weaker evidence than that of two people who work apart.
- File and key: DISCLOSURES.md, item 24

### 131. Item 25 of the disclosures

- Kind: states
- From `DISCLOSURES.md`, item 25, its heading: "On the real record the two makings of the reading wrote the same bytes"
- Asks: The report holds this item in one or two plain sentences. In short: On the real record the two makings wrote the same bytes. That shows that both do what the written format says; it does not show by itself that the format reads the fixed texts rightly.
- File and key: DISCLOSURES.md, item 25

## J. What the report must never do

### 132. No word that the fixed reading did not give

- Kind: must not
- From (no file: the order for this report), what a report of this experiment must never do: "The words are those of making 1, to the letter, with the sentences that FORMAT.md 2.9 names for them, and each sentence is quoted from the fixed text that it stands for."
- Asks: The report has no pass and no fail to tell. It does not write 'not decided' short for 'not decided: not trained out', and it does not call the word a failure of the networks or of the experiment.

### 133. No difference read as a finding

- Kind: must not
- From (no file: the order for this report), what the reading gave: "not 'R was ahead of N', not 'the networks beat the rules', not 'the pattern suggests', not 'as expected'"
- From (no file: the order for this report), what the reading gave: "A reader who wants to compare can read the tables; the report does not do it for them, and it does not order the arms by a score."
- Asks: No sentence of the report or of its summary says which arm, rule or reference scored higher, what a word 'would have been', or what the numbers suggest. Tables keep one fixed order of the arms that is no order by score.

### 134. Every number traced to a file and a key

- Kind: must not
- From (no file: the order for this report), what a report of this experiment must never do: "Every number in the report can be traced to a file and a key."
- From (no file: the order for this report), rules for what you write: "Invent nothing. Tell what is measured from what is assumed and from what is suggested."
- Asks: The report gives no number that is not in a frozen file or in a fixed text, and names the file and the key for each table. Where something is not known, it says that it is not known.

### 135. Nothing about real OCTA, clinical devices or pre-training on real data

- Kind: must not
- From (no file: the order for this report), what a report of this experiment must never do: "Claim anything about real OCTA, about clinical devices or about pre-training on real data. Stage R (real volumes) has not begun."
- Asks: The report claims nothing beyond simulated volumes of eight prototype eyes with assumed depth physics.

### 136. No next experiment designed

- Kind: must not
- From (no file: the order for this report), what the reading gave: "The report does NOT design a next experiment: where the texts are silent on what follows, it says that they are silent, and leaves the choice to the owner."
- Asks: The report proposes no further training, no other line, no other number of steps and no new arm. It says where the texts are silent.

### 137. No word about how the work was organised

- Kind: must not
- From (no file: the order for this report), rules for what you write: "No word about how the work was organised goes into the report: no 'agent', no 'workflow', no name of an AI product."
- Asks: The report speaks of 'a second reader', 'a maker of the reading' and 'the coordinator', in plain words and short sentences, and explains each term of the experiment once.

## K. What a 'not decided' leaves open, and what follows by the texts

### 138. What the word leaves open

- Kind: states
- From `protocol/protocol.md`, section 4.2: "if it was not, the word of the reading is "not decided: not trained out""
- From `protocol/protocol.md`, section 7.4: "In simulation: S1 fails. If S2 fails the expectation is not refuted. If none of these happens the expectation is not refuted; it is not proven (section 1)."
- Asks: The report says that the question of stage S is open for all seven rows: the rule gave no pass and no fail. The one refutation that stage S could give (S1 fails) was not given, and nothing was shown either: the guard gave S1 no word at all.

### 139. The defaults of the plan: which volume may be written

- Kind: states
- From `protocol/protocol.md`, section 5, the last paragraph: "The owner has answered none of the plan's ten questions yet, so its defaults hold: the truth is written now; a signal volume only once the checks of 2.7 pass and stage S has not failed S1; the stack as built never; OCTA-500 stays out of every fit."
- Asks: The report quotes the defaults: the truth volume is written whatever the words are; the stack as built is never written; nothing of the real data set enters a fit.
- In this run: The gate's checks of 2.7 on eye 6006 passed (gate/report.md: 'pass: 8 C1 to C5 on eye 6006').
- File and key: gate/report.md; gate/gate.json -> steps -> '8 C1 to C5 on eye 6006' -> passes

### 140. The signal volume: what S1 and S2 would have had to say

- Kind: states
- From `protocol/protocol.md`, section 5, the table, row S1, 'what follows': "Pass: a signal volume may be written, if S2 passes and the checks of 2.7 hold."
- From `protocol/protocol.md`, section 5, the table, row S1, 'what follows': "Not decided: S1 has not failed, so by step 9 of the plan a signal volume may still be written if S2 passes and the checks hold; its README then says that stage S did not show that it teaches more than a rule."
- From `protocol/protocol.md`, section 5, the table, row S2, 'what follows': "Pass: a volume with random physics may be written. Fail: the expectation is not refuted, but no volume with one fixed physics may be written, and the signal volume waits for measurements (step 8 of the plan). Not decided: as fail."
- Asks: The report quotes these cells and says what holds under any reading of them: S2 has no pass, so the leave that a pass of S2 gives (a volume with random physics) was not earned, and the condition 'if S2 passes' in both cells of S1 is not met. It sets this beside the sentence of defaults (the entry before), which names two conditions only, says that the texts do not settle it for the guard's word, and leaves the choice to the owner.
- In this run: No row of making 1 has a pass.
- File and key: harness/runs/makings/making_1.json -> S1, S2 -> word

### 141. The texts give the guard's word no sentence of its own on what follows

- Kind: states
- From `reading/records/FORMAT.md`, 2.9, the table: "| `S1.not_decided.has_not_failed` | S1 `not decided` |"
- From `reading/records/FORMAT.md`, 2.9, the table: "| `S2.not_decided.as_fail` | S2 `not decided` |"
- From `reading/records/FORMAT.md`, 2.10: "| S2x | `no pass and no fail`, `not decided: not trained out`, `trained out: not checked` |"
- Asks: The report says that the sentences 'S1 has not failed', 'as fail' and 'R1 is read as it falls' belong to the plain word 'not decided' and were not given for the guard's word; whether they hold for it the texts do not say. It leaves that to the owner.
- In this run: Making 1 names none of the three sentences.
- File and key: harness/runs/makings/making_1.json -> S1, S2, S5 -> sentences

### 142. No further training is named by the texts

- Kind: states
- From `protocol/protocol.md`, section 6, 'Queue': "(7b) Where an arm is not trained out: three seeds with 4,000 steps of both arms of every reading it enters, and the twin with 8,000 steps (4.2)."
- From `protocol/protocol.md`, section 4.2: "both of its arms are trained with 4,000 steps on three seeds, once"
- From `protocol/protocol.md`, section 6, 'Cut first': "Never done: fewer steps or a smaller window for some arms only."
- Asks: The report says that the fixed texts end here for stage S: they name one second training with twice the steps, once, and one twin of 8,000 steps, and nothing after the word 'not decided: not trained out'. What is done next is the owner's choice.

### 143. What the texts say of S4-K and S5 for the reading of real labels

- Kind: states
- From `protocol/protocol.md`, section 5, the table, row S4-K, 'what follows': "Decides how R1 on arteries and veins may be read: without a cue in simulation, a gain there is not expected."
- From `protocol/protocol.md`, section 5, the table, row S5, 'what follows': "Not decided: stage S did not show whether a projection can show what a volume adds; R1 is read as it falls, with that sentence beside it."
- Asks: The report says that stage S did not decide how the first reading on real labels (R1) may be read: S4-K and S5 have no word. It quotes what a word would have decided and gives no such word.

### 144. Stage R: what the texts fix, and where they are silent

- Kind: states
- From `protocol/protocol.md`, section 6: "Frozen before any real volume is read: the weights of every run, the answers of every run on the threshold and test volumes (packed bits), every threshold, every score."
- From `protocol/protocol.md`, section 7.2: "Thresholds are those frozen in stage S; no real label is used before scoring, except in R3."
- From `protocol/addendum_1.md`, A.12 (entry 6 of 7.5): "If it is not trained out, its three seeds are trained with 4,000 steps and a twin with 8,000 (queue, step 7b), and stage R reads those weights."
- Asks: The report says what the texts fix for the stage on real volumes (it starts only after the freeze; it reads the frozen weights and thresholds) and where they are silent: they say which weights of R0 that stage reads and do not say it for R, and the guard 'no word from arms that were not trained out' holds for every reading. It does not say that stage R may or may not start.
- In this run: The freeze stands (2026-12-06T02:41:14Z). R0 is 'trained out' at 2,000 steps (ratio 0.9564002540322809); R is not, at 2,000 and at 4,000 steps.
- File and key: harness/runs/freeze.json -> written, queue_ended; harness/runs/trained_out.json

## For the coordinator

1. THE GUARD'S WORD HAS NO SENTENCE OF ITS OWN ON WHAT FOLLOWS. The cells 'what follows' of section 5 speak of pass, fail and a plain 'not decided'. FORMAT 2.9 gives the word 'not decided: not trained out' only the sentences marked 'always', and making 1 names none of 'S1 has not failed', 'as fail' (S2) and 'R1 is read as it falls' (S5). So the fixed texts do not say whether the guard's word counts as 'has not failed' for the signal volume. What holds under any reading: no row has a pass, so the leave of S2's pass ('a volume with random physics may be written') was not earned and the condition 'if S2 passes' in both cells of S1 is not met; 'the truth is written now' and 'the stack as built never' hold whatever the words. The sentence of defaults at the end of section 5 names two conditions for a signal volume (the checks pass; S1 has not failed) and the table a third (S2 passes): the report quotes both and leaves the choice to the owner (obligations in part K).
2. KEYS BESIDE THE WORD THAT HOLD OUTCOMES OF TESTS. Under the guard making 1 still fills, from the differences, keys of 'extra' such as word_of_the_score (S2), counts_in (S2x), z_loss_not_told (S3), passes_on and stays_on (S5). A26, point 14, names the keys that hold the guard's word; word_of_the_score is not among them and holds a word of a test. Both makings agree in it, so it is no fault between them. By A26, point 18, the report carries none of these keys: 'only its differences as numbers'. The list does not give their values.
3. 'WHAT A NO WOULD HAVE CAUGHT' UNDER THE GUARD. Section 5 asks for this number beside every 'not decided', and making 1 gives it for every difference that does not count at +m, null for the others. A table that prints it shows by its empty cells which differences counted. The order for the report forbids reading a difference as a finding. This list asks: print the number as the making gives it and say nothing of the empty cells. If the coordinator wants the column left out, that is a departure from section 5 and belongs in the report's own words.
4. THE SENTENCE 'rows_disagree_in_sign' IS CARRIED UNDER THE GUARD in S1, S3 and S4 (A26: it 'stays carried under a word of the guard'). It speaks of the signs of differences between arms. The fixed reading gave it, so the report carries it in the protocol's words, names the differences where the key is true, and reads nothing from it.
5. TWO THINGS THAT A26 ASKS OF THE REPORT AND THAT THE GUARD EMPTIES. Point 10 (whether the other reading of 'within' would say the sentence of S2x): under the guard neither reading says a sentence of S2x, and the report says that instead of working out a 'would have'. Point 7 (the differences at an edge): no word rests on a difference here, so only the list is owed; it may be empty, and it was not worked out in this step.
6. THREE WORDINGS FOR ARM N. Protocol 2.8 and A16: 'tubes with so many more (or fewer) lumen voxels'. Addendum 2, section 3, the later fixed text: 'tubes with x % more (or fewer) class voxels than the eyes', x of the five fields that train N. The coordinator's record of 13:06 UTC and the order for this report: 'tubes with more vessel voxels'. The later fixed text holds, so the list asks for 'tubes with 10.6 % more class voxels than the eyes' (gate: 0.1064; 0.1076 with field 7006), with 'class voxel' said once in plain words. The order also forbids 'the eye model' of R against N; addendum 2 forbids 'anatomy' only. The list takes the stricter.
7. THE HOLD AFTER PRINTING STANDS IN NO FILE. A25, point 2, asks that the report says the outcome of the coordinator's hold of the scores against the freeze after print_scores.py had run. The outcome (1,796 of 1,798 files; two logs that gained lines) stands in the order for this report alone: no file under three_d/exp1 written after 02:41 UTC holds it (DISCLOSURES item 25 does not). The report either cites a file that the coordinator writes for it, or says that it rests on the coordinator's statement.
8. A DEPARTURE THAT THE DISCLOSURES DO NOT HOLD. reading/fixed.json, for_the_coordinator, point 9: the bound of 30 MB on reading/ was passed for moments while the reading was fixed (33,144 KB at 20:38 UTC, 30,828 KB at 20:49 UTC). DISCLOSURES.md has no item for it. The list asks the report to name it; an item 26 would be the coordinator's to add.
9. ITEM 3 OF THE DISCLOSURES: ITS HEADING AND ITS BODY. The heading reads 'The first nine findings of the protocol's first reader reached its author late'. The body, the protocol (appendix A) and addendum 1 (its head) say that findings 1 to 7 and the statement of 8 reached the author in time and that findings 9 to 17 and the fix proposed for 8 came late. Items are not rewritten; the report tells it as the body has it.
10. NO SCORE OF A VOLUME IS 'NO NUMBER'. By a count of this step on scores.json (39,984 numbers of a volume of the runs, 6,920 of the rules) none is NaN. The 'nan' of report_printed_0248.txt are names that a run does not have (the 2D references have no L, U and K3; a rule has only the names of its own number). The report makes the count itself and must not take the printed 'nan' for it.
11. THE NUMBERS OF THE GUARD THAT NEED CARE. Z at 4,000 steps has the ratio 0.9505219084311427: trained out by 0.0005. R has 0.9473983504001829 at 2,000 steps and 0.9474119908786526 at 4,000: two numbers that agree to four decimals. H is 'trained out' at 2,000 steps (0.9619084625042319) and 'not trained out' at 4,000 (0.9441836482321644). No file says why a ratio is what it is; the report gives the numbers and offers no cause.
12. THE SENTENCE ON THE 4.5 HOLDS A HALF THAT DOES NOT HOLD HERE. Addendum 1, A.10: "Both sides are held to 'trained out' (4.2), so a difference is not how far each has come; the report says the 4.5 beside S5 and S4-K." In this run R is not trained out. The report says the 4.5 and does not repeat the first half as if it held.
13. STAGE R: WHERE THE TEXTS ARE SILENT. They fix that stage R starts only after the freeze and reads the frozen weights and thresholds. They say which weights of R0 it reads when R0 was trained again (addendum 1, A.12) and do not say it for R (2,000 or 4,000 steps). Guard 1 holds 'for every reading', and R is not trained out at either step. R0 is 'trained out' at 2,000 steps. The report says that the texts are silent and designs nothing.
14. WHAT THE GUARD'S TABLE LEAVES OUT. R0 and 2D-P have no entry at 4,000 steps: both were trained out at 2,000 and enter no row with an arm that was not (R0 enters no row at all; 2D-P is an arm of no row). Their twins of 4,000 steps have no scores, and the printed file shows them at 2,000 steps only.
15. AN ORDER OF THE DISCLOSURES BY GRAVITY IS THE REPORT'S TO CHOOSE. A grouping that may help, not binding: reads of a test eye and what followed from them (items 1, 5, 9, 12, 13, 15); the reading and its two makings (19, 20, 21, 22, 23, 24, 25); the coordinator's own steps (11, 17, 18); the order of building (3, 4, 8, 14, 16); the machine (6, 7); wording faults (2, 10).
16. THE LIST WAS WRITTEN FOR ONE STATE. Every obligation that depends on a word was written for 'not decided: not trained out' in all seven rows, with no cut, no call of seeds 3 and 4 and no step 11. The obligations that a pass, a fail, a plain 'not decided', a cut or five seeds would bring are not in it.

## Not done

- No report was written and no table of the report was made: this step wrote the list alone.
- Not worked out, because they are the report's own: which differences lie at an edge (A26, point 7), the share of each band of U, and the order of the disclosures by gravity.
- The 1,798 files that the freeze names were not held against their digests again by this step.
- Not read: harness/README.md but for a search, harness/DEPARTURES.md, gate/gate.json beyond its steps 7 and 9 and the names of its other keys, reading/records/SILENCES.md (the frozen list of 50 places) and CHANGED_BY_A26.md, the answers and cases of the made-up records, and the code of the two makings and of the harness.

## Not checked

- The quotes from the order for this report stand in no file. They were held by eye against the task text, not by the script.
- That the list is complete rests on one reading of each text whole (the protocol, both addenda, COORDINATOR.md, FORMAT.md, reading/SILENCES.md, reading/README.md, DISCLOSURES.md and the named parts of fixed.json) and on a search of the fixed texts and the amendments for 'report', 'printed beside' and 'stands beside'. No second reader has held the list against the texts.
- The numbers that the script fills in (the table of the guard, the tubes a field, the runs of K, the room of the checks, the gate's count, the two scorers, the freeze) come straight from the files. The other numbers under 'In this run' were copied from prints of the files; a slip of the hand is possible there.
- making_1.json was read for its words, sentence names, guards, calls and the names of its differences. Its d_i, means and spreads were not held against scores.json.
- The count 'no score of a volume is no number' was made on scores.json alone, not on the second scorer's file.
- Whether the outcome of the coordinator's hold after printing is as stated (1,796 of 1,798) was not held here.
- The plain lines 'Asks' are this step's reading of the quoted words. Where a reading had to be chosen, the note for the coordinator says so; the choice is not the texts'.

## Refused by a safeguard

Nothing was refused by a tool or a safeguard. No file of the harness, the reading, the protocol or the gate was changed, and no Python file of the frozen folders was run.
