# What the report of stage S leaves out: a list for the writer

Written at 05:06 UTC on 6 December 2026 (the clock was read in the step that wrote this line). By a reader who wrote none of the report and changed none of it.

Read for this list: `report/report.md` (sections A to H whole; of the annex 3.1, 3.2, 3.13, 4, 5, 7 and 8 and all its headings), `report/summary_for_the_owner.md`, `report/met.md`, `report/obligations.md` (its head, parts A and K, 'For the coordinator', 'Not done', 'Not checked', obligation 106 and all its headings), the two notes of the coordinator, `DISCLOSURES.md` (27 items, whole), `reading/SILENCES.md` (64 places, whole), the protocol (sections 1 to 7.5, 9 to 12.6, appendix A in part), addendum 1 (head, part A, B.1 to B.3, B.7, C, D, E.2, F), addendum 2 (head, sections 1 to 5, 6.3 to 8.9, 9 in part, 10), `COORDINATOR.md` (A1 to A11, A25, A26 points 5 to 12 and 21 to 24, A27, A28), `reading/records/FORMAT.md` (1.4 to 1.7, 2.5, 2.9 to 2.11), `reading/fixed.json` (its points for the coordinator), `gate/report.md`, `gate/gate.json` (steps 6b and 7), `harness/runs/trained_out.json`, `harness/runs/queue.log`, `harness/runs/makings/making_1.json` (words, sentence names and the names of its keys), and of fifteen training records the keys that are no score.

A finding marked **[CHANGES WHAT A READER TAKES AWAY]** is one after which the owner would say something else about the stage than before. There are 7 such findings among 39 (section 1: 7; section 2: 2; section 3: 7; section 4: 6 that stand in no other section; section 5: 4; section 6: 9; section 7: 4).

Words used below. 'The page': `summary_for_the_owner.md` (its source is `build/owner/for_the_owner.md`). 'The brief': section A of the report.

---

## 1. Findings that change what a reader takes away

### 1.1 What a twin is, is not said. The guard holds two whole trainings against each other, not one training watched for longer. [CHANGES WHAT A READER TAKES AWAY]

**Place.** THE GUARD, 'What the guard asks', second paragraph ("Each arm is trained a second time, as seed 0 again with the same data, but with twice the steps."). The brief ("was still learning when its training ended"). The page ("a network that is still learning", "was still learning after 2,000 steps and after 4,000", "trained twice as long").

**What is missing.** Three things that the fixed texts and the frozen records hold, and that no line of the report says.

1. A run of 4,000 steps is a new training from its first step. The protocol's "the same schedule stretched to 4,000 steps" (4.2) means the schedule of 4.2 and 12.6: "AdamW, weight decay 1e-4, rate 2e-3 with 5 % linear warm-up and cosine decay to 1 %." So every run ends with its rate at 1 % of its top, whatever its length. The harness is built so (`harness/train.py`, lines 276 to 280: "5 % linear warm-up, then a cosine down to 1 % of the rate", over the run's own number of steps). The words 'schedule', 'rate', 'warm-up' and 'decay' are explained nowhere in the report.
2. "The last weights are used: no early stopping, no choice among weights." (4.2). Not in the report.
3. A twin draws other windows than the run that it is held against. Protocol, 12.6: "generator of windows and changes | `numpy.random.default_rng([arm, seed])`; a run with 4,000 steps `[arm, seed, 4000]`". Addendum 2, 1.6: "A run of 8,000 steps has the generator [arm, seed, 8000]." The records say the same: `harness/runs/R_s0/record.json` -> `generator_seed` is `[0, 0]`, `R_s0_4000` has `[0, 0, 4000]`, `R_s0_8000` has `[0, 0, 8000]` (and so for H, N, X, 2D-V and R0, read for this list; `harness/train.py`, line 317). The report quotes the sentence on 8,000 steps inside a quote about the loss and does not say what it means.

**Why it changes the picture.** A reader of the brief and of the page sees one network whose loss had not yet flattened. What was measured is another thing: a training planned for twice the steps, with windows drawn anew, ended with a loss more than 5 % lower. Without this the reader cannot follow how arm H is 'trained out' at 2,000 steps and 'not trained out' at 4,000 (they are two pairs of runs), nor why the ratio differs between seeds (D.1). A reader from machine learning will ask this first.

**To add.** In 'What the guard asks': the two quotes of 4.2 above, the line of 12.6 on the generators, and three plain sentences: each number of steps is a training of its own, from the start; its rate falls to 1 % over its own length; its windows are drawn anew. Then: 'So the guard holds two whole trainings against each other.' No cause is offered for any ratio, as now. In the brief and on the page: not 'was still learning when its training ended' but what was measured, for example 'a training with twice the steps ended with a loss more than 5 % lower'.

### 1.2 The first words of the guard existed four hours before the reading was fixed, and the report does not say so. [CHANGES WHAT A READER TAKES AWAY]

**Place.** B, the table 'What was fixed beforehand, and when' (it has 01:48 UTC for the words at 4,000 steps and no line for the words at 2,000 steps). D.9, 'Fixed before any test eye was read'. G, 'Who decided, and when' ("before the reading was fixed and before any score of a test eye existed").

**What is missing.**

- The word 'trained out' at 2,000 steps was written at 16:54:34 UTC on 5 December 2026 (`harness/runs/queue.log`, lines 44 and 45; `COORDINATOR.md`, A27, its head: "the word 'trained out' at 2,000 steps was written at 16:54 UTC"). From then on it stood that R, N, Z and X were not trained out, and so that every row would be read at 4,000 steps. From 18:55 UTC the queue's log shows six arms being trained again.
- After that time: points 22, 23 and 24 of amendment A26 were written (17:08, 17:40, 19:09 UTC), both makings were changed again (point 23: "making B has this to change", "making A has these two to change"; point 24: "both makings change one pattern"), and the reading was fixed by digests (21:05 UTC).
- Addendum 2 allows the words to be seen (section 4, point 5): "What may be seen while the queue runs: the losses of the training side, times, counts, names, the word "trained out", the largest difference of the two scorers. The makers of the reading see names and made-up records only." This sentence is not in the report.

**What holds all the same, and should be said beside it.** The text of the guard was fixed at 02:23 UTC. The harness that computes the word passed the gate at 12:44 UTC. The format's rule for the guard (2.5) was written at 12:45 UTC, and the points of A26 on the guard are of 14:20 (point 14), 15:05 (point 18) and 15:49 UTC (point 20): all before 16:54. Points 22 to 24 are on the name of a rule and on the helper, not on the guard. The words at 4,000 steps, which gave every row its word, were written at 01:48 UTC, after the reading was fixed.

**To add.** One line in the table of B (16:54 UTC, the words at 2,000 steps, `queue.log`). In D.9 or in G: the quote of addendum 2 on what may be seen, the order of the times above, and what the files hold on who had seen the words at 2,000 steps before 21:05 UTC. A27 shows that the coordinator knew at 17:06 UTC that the word had been written. I found no file that says who read which arm had which word; if none says it, the report says 'not known'.

### 1.3 The trial on a test eye is told without the sentence that it came before two of the three fixed texts. [CHANGES WHAT A READER TAKES AWAY]

**Place.** The head of the report ("Its rule was fixed in writing before any network was trained: a protocol (version 2) and two addenda."). B, the table of times (it has 02:23, 04:02 and 08:56 UTC for the three texts, and no line for 03:19, 03:46 and 03:58 UTC). F, item 1.

**What is missing.** Addendum 2, section 7, says what the report says of the trial: "the sentences above", and those sentences begin: "At 03:58 UTC on 5 December 2026, before any training and four minutes before addendum 1 was fixed, the builder of the harness tried the scoring code on the held scan 0 of test eye 6007, a volume of version 2's forms: a network of 20 steps (03:58:07) and the rules with numbers searched on scan 0 of eye 6006 (03:58:46)." The report's item 1 has the network of 20 steps and the rules. It leaves out:

- 'four minutes before addendum 1 was fixed';
- 'a volume of version 2's forms' (the volume that was scored had the depth physics that addendum 1 then changed);
- that the rules' numbers of that trial were searched on scan 0 of eye 6006.

Obligation 106 is so met in part only. And nowhere does the report say in one plain sentence what follows from its own table: addendum 1 (04:02 UTC) and addendum 2 (08:56 UTC), which change rows S3, S4-K and S5, the rate e and the depth physics, were fixed after a network of 20 steps and the rules had been scored once on one scan of a test eye, and after the reads of 03:19 and 03:46 UTC. Both addenda say that their writers opened no output of the trial; the report can say that too (it does, below item 15).

**To add.** The three clauses to item 1. The lines 03:19, 03:46 and 03:58 UTC to the table of B, with 'F, items 1 and 12' beside them. One sentence in the head or in B: 'The protocol was fixed before any test eye had been read as a volume; the two addenda were fixed after the reads of section F, items 1 and 12, and before any training.'

### 1.4 Stage R: section H.6 is cut short, and the page narrows it to 'which weights'. [CHANGES WHAT A READER TAKES AWAY]

**Place.** H.6. The page, 'Next' ("on which weights the stage on real volumes reads, the texts are silent for this word"). The brief (nothing on stage R).

**What is missing.**

1. Which arm stage R reads is settled on arrival, by entry 6 of 7.5 as addendum 1 has it (A.12): "Tails are there (above 0.15): (a) to (c), R1, R2 and R3 read R, and R0 stands beside." "Removed (below 0.05): the refutations (a), (b1) and (c) and the sentence (b2) are read on R0." "Unclear: R1 and R2 are computed for R and for R0." And of R0: "The words "a gain" (R1) and "from the eye model" (R above N) are not given on R0". H.6 says only "Stage R reads arm R, or arm R0 in its place". So the reader does not learn that one of the three cases reads the arm that was trained out (R0, ratio 0.956400), that this case can refute and cannot show a gain (A.12: "with tails removed, stage R can refute and cannot show a gain"), and that the other two cases read arm R.
2. The same silence holds for arm N, and H.6 does not name it. Stage R reads R against N (7.3, R1; R3 starts 'from N'). N is `not trained out` at 2,000 steps and `trained out` at 4,000. The texts name the weights for R0 alone ("stage R reads those weights"). For N they say nothing: not whether its weights of 2,000 or of 4,000 steps are read. 2D-V has two frozen sets of weights as well (both trained out); which is read is not said either.
3. R3 has a line of its own, which H.6 does not quote: "So every arm is trained out by one line, the starts from R and from N as well" (7.3, R3, item 3).
4. H.6 quotes guard (1), "Three guards hold for every reading", and says that the texts are silent. The page and the brief do not carry this. An owner who reads the page takes away a choice between two sets of weights. H.6 itself says more: it is open whether stage R can give a word from arm R at all.

**To add.** The three cases of entry 6 in H.6, in the texts' words, each with the word of the guard for the arm that it reads; the sentence on N and on 2D-V; the quote on R3. On the page (it has room for one sentence if another is shortened) and in the brief: 'Whether the stage on real volumes may read the main network at all, the texts do not say.' Nothing is designed by this: it is what the texts hold.

### 1.5 The page says that the texts are silent on a signal volume. H.3 says more, and the page drops it. [CHANGES WHAT A READER TAKES AWAY]

**Place.** The page, 'Next'. H.3 has it right.

**What is missing on the page.** H.3: "What holds under any reading: ... S2 has no pass, so the condition 'if S2 passes' is not met." And: the leave for a volume with random physics "was not earned". The page says only: "On a signal volume ... the texts are silent for this word." So the owner does not learn that the table of the rule asks a pass of S2 for a signal volume in both of its cells on S1, that S2 has no pass, and that only the sentence of defaults names fewer conditions.

**To add (the page, within its 250 words).** For example: 'A volume with random physics needed a pass of S2: not earned. For a signal volume the rule's table asks that pass too; one sentence of the protocol names fewer conditions. Which holds is the owner's choice.'

### 1.6 The page says that the guard 'measured how long these networks need'. It did not, and the report does not say what is not known. [CHANGES WHAT A READER TAKES AWAY]

**Place.** The page, 'What stands all the same' ("The guard measured how long these networks need"). H.4.

**What is missing.** The guard measured that 2,000 steps and 4,000 steps were not enough for arm R by the line. How many steps would be enough was asked of no arm: there is no twin of 16,000 steps, and no text names one. The report says in D.1 what is not known about seeds. It says nowhere: 'at how many steps arm R would be trained out is not known'. The first thing the owner will ask after the page is 'how long, then?'. The answer of the files is: not known. What the files do hold, and H.4 could say: the weights of the six twins of 8,000 steps are frozen and have no scores; arm R's loss fell by 5.26 % from 2,000 to 4,000 steps and by 5.26 % from 4,000 to 8,000 (the report has this in THE GUARD).

**To add.** On the page: 'The guard measured that 2,000 and 4,000 steps were not enough for the main network; how many would be is not known.' In H.4: the sentence 'not known', and that the twins of 8,000 steps are frozen without scores.

### 1.7 The brief does not hold the whole. [CHANGES WHAT A READER TAKES AWAY]

**Place.** A. IN BRIEF. It has four parts: what was asked, what the rule answers, the five questions, reach.

**What is missing.** What the page has and the brief has not: that the queue, the two scorers, the freeze and the two makings ran as fixed; that the two test eyes are spent; what the texts name next, what never, and where they are silent. The order for this report asks for 'the whole before the parts'. A reader who has the report and not the page finds these three things only in D and in H, after 800 lines of tables. Obligation 1 is met by the brief in what was asked and what was answered, and not in what stands and what follows.

**To add.** Three short paragraphs in A, with the words of D.6 to D.9, H.3 to H.6 and H.5, and with findings 1.4 to 1.6 above taken in.

---

## 2. The guard: smaller findings

### 2.1 The reading of 4.2 at 4,000 steps is named in THE GUARD and is missing in G

**Place.** G, 'What the silences change in this report: nothing in a word'.

THE GUARD says rightly ('One thing the text says shortly') that the text names the line for 2,000 steps only and that the queue held the twin of 8,000 steps to the same line, against the run of 4,000 steps of seed 0. This is the one short place on which every word of this run rests. It is none of the 64 places (they are the silences of the reading; this one is the harness's, as gated at 12:44 UTC), and `harness/DEPARTURES.md` has no entry for it (searched for 'enough', 'at_4000', '8,000'). **To add in G:** one sentence that this place is not in the list, where it is told (THE GUARD), who read it so (the builders of the harness; the third hand), and that the sentence 'nothing in a word' holds for the 64 places and not for this one.

### 2.2 Who read the rule of the guard before it was fixed

**Place.** E, limit 15 ('Who read the fixed texts'). It names addendum 2 only.

The protocol says of itself (section 11, 'Not checked'): "Version 2 has not been read by an independent reader." The rule of the guard came with version 2: amendment A10 "was added at 01:20 UTC, while the reader was at work" (appendix A.9), and the reader read version 1. The first reader had proposed another line (L on the threshold field; addendum 1, A.11). **To add in limit 15:** the protocol's sentence, and that the line of 0.95 on 64 windows was so attacked by no independent reader before it was fixed. The report already quotes that the line was untried.

---

## 3. Disclosures: told, but softened or cut short

All 27 items are in section F. None is missing. These are told with less than the list holds.

### 3.1 Item 12 (and E, limit 7): numbers read on the test eyes stand in a fixed text

Item 12 of the list: the numbers of the read of 03:19 UTC "stand in the coordinator's amendment A13 and in addendum 1, B.6", and the noise rule on the zones of eye 6007 is "quoted in its B.5". Addendum 2, 6.7: "Numbers of the first and the last stand in addendum 1 (B.5, B.6)." The report's item 12 and its limit 7 leave this out. **To add:** that sentence of 6.7, in item 12 or in limit 7.

### 3.2 Items 1 and 12: what the gate's search for a read can see

The report: "the gate lists every read of a test eye", "two readers and two gates looked for one and found none". The gate's own words (`gate/gate.json` -> `steps` -> `6b every read of a test eye in the record of processes` -> `what_this_step_reads`): "the record of the processes that load PyTorch (torch_processes.log) and nothing else: a read of a test eye by a process without PyTorch is not in it". Its step 6 reads the text of the code. **To add:** one clause with the gate's own limit.

### 3.3 Item 24: the consequence is left out

The list: "so that their agreement is weaker evidence than the agreement of two people who work apart, and a misreading that the documents invite could have been made by both alike." The report has the first half twice (F and D.9) and the second half nowhere. Under this outcome the second half is the one that matters: every word comes from one rule of the format (2.5) that both makings read alike. **To add:** the second half, in F, item 24.

### 3.4 Item 22: what the three unnoticed faults could touch

The list: "the tests notice two and not three, and two of the three act on records that the queue can write"; and "the coordinator decided that no further test is added" (A27, point 4: 'ACCEPTED IN WRITING'). The report says only that three are not noticed and that the mend has none of them. **To add:** both clauses. The mend was never put in place, and the report says so.

### 3.5 Items 4 and 8: 'the two files of departures' are named and not placed

The report: "What the pass changed is listed in the two files of departures." No path and no word on what kind of thing they hold. **To add:** the two paths (`volumes/DEPARTURES.md`, `harness/DEPARTURES.md`) and one clause.

### 3.6 Items 6 and 7: the later fixed text made both the rule

The report tells item 6 as "They ran at nice 5 where the protocol says nice 15" and item 7 by amendment A15. Addendum 2 (section 5) then made both the rule: "a training runs at nice 5 with two threads"; "The whole experiment may hold 1.0 GB". It also gives the ground for 'no result depends on it': "with two threads the same run gave the same weights twice". The report has neither sentence. Where the texts differ the later holds, so since 08:56 UTC on 5 December neither is a departure from the texts as they stand. **To add:** one clause to each item. Small.

### 3.7 D.6: 'Nobody opened a score while the queue ran' names no ground

**Place.** D.6, second paragraph: "it was the first outside the queue to read them".

No file can show that nobody opened a file. The report gives the rule and two times. **To add:** what the sentence rests on: the rule of addendum 2; that the harness's commands refuse the test part until `QUEUE_ENDED` stands (if the writer has read that in the harness's README); and the coordinator's statement. And one line that the list of obligations missed: amendment A28, point 5, says what the coordinator had read of the scores when the report was ordered (02:55 UTC): "the printed file, trained_out.json, freeze.json, and of making 1 the word, the sentence names, the guard, the steps, the call and the cut of each row". It is not in the report.

---

## 4. Sentences of the fixed texts that ask something of the report and are not in the list of obligations

The list of 144 was written by one hand. These were found by reading the texts again.

| no. | the text | what it asks or holds | in the report? |
|---|---|---|---|
| 4.1 | addendum 2, section 7: "the sentences above" | the trial, with 'four minutes before addendum 1 was fixed' and 'a volume of version 2's forms' | in part (finding 1.3) |
| 4.2 | addendum 2, 6.7: "Numbers of the first and the last stand in addendum 1 (B.5, B.6)." | a limit on the fixed text itself | no (finding 3.1) |
| 4.3 | protocol, section 11: "Version 2 has not been read by an independent reader." | what the texts list as not checked (obligation 14 took three other sentences) | no (finding 2.2) |
| 4.4 | addendum 2, 8.3: "The scans of the test eyes are checked by nobody (section 7)."; section 10: "The 24 volumes of the test eyes are checked by nobody" | the checks C1 to C4 were never asked of the volumes that every score was read on | no |
| 4.5 | addendum 1, B.1: "Not measured at all: the level of a clinical device's noise, its mask on weak signal, its grey scale, vessels of 8 to 15 um, 840 nm, another eye" | what the one research volume could not give | no |
| 4.6 | addendum 1, B.2: "The plan's first device is the AngioVue at 3 mm on its depth step of 12.5 um. Its angiography value is a split-spectrum amplitude decorrelation"; "what the commercial device does inside is not published" | which device the volumes stand for | no: the report has the preset's name once, in limit 18 |
| 4.7 | addendum 1, its head: "Data: Jie T, Ruiz Lopera S, Bouma BE, Uribe-Patarroyo N. OCTA mini-dataset: phase-unstable fovea. figshare, 2026, doi:10.6084/m9.figshare.30334420.v1." | the citation of the one real volume behind the ranges | no: the report speaks of the research volume in three places (B, 'The families'; C, beside S2x; E, limit 4) and cites nothing |
| 4.8 | addendum 2, section 4, point 5: "What may be seen while the queue runs: ..." | who could see what, and when | no (finding 1.2) |
| 4.9 | addendum 1, A.12 (entry 6): the three cases 'tails are there', 'removed', 'unclear' | which arm stage R reads | no (finding 1.4) |
| 4.10 | protocol, 7.3, R2: "printed, so that a gate which a method fails on its own simulated data is known before a real volume is read" | the purpose of Annex 3.13 | the numbers and the gates are printed; that purpose is not said, and no line says which number lies outside a gate (for the coordinator, 7.3 below) |
| 4.11 | protocol, 3.3: "564 to 2,067 class voxels a field, 0.5 to 1.7 % of the class ... test eyes 6007 and 6008: 1.6 and 1.3 %"; why the scan cannot show them ("below the first 8 looks of blood") | how much is left out of every count, and why | limit 13 has the rule, not the share and not the reason |
| 4.12 | amendment A6; protocol, 3.7: the counts of the faults of depth (3,815 places; 21.6 % of the capillaries of the nerve fibre bed below their layer) | what the truth carries as it is | limit 13 has one clause and no number |
| 4.13 | amendment A28, point 5 | what the coordinator had read of the scores when the report was ordered | no (finding 3.7) |

**To add:** 4.4 and 4.5 as limits in E (4.4 as a limit of its own: it holds for every score); 4.6 and 4.7 in B, 'The volumes' and 'The families'; 4.11 and 4.12 as numbers in limit 13. The others are placed in the findings named.

---

## 5. The silences and the four places of two readings

All 64 places are in G, in the order of the list, and the counts agree with `reading/SILENCES.md` (50, 12, 2; eleven first read differently; three turned; three not decided by the amendment; one where the makings still part). The four places of two readings (4, 5, 9, 10) are there with both readings, and the report says rightly that the list of other words is empty under the guard. What the list asks 'for the report' is met: places 1, 23, 30, 47, 57 and 62, and A26, point 21 (d). Four small things:

- **5.1 A silence that is no place of the 64.** H.2 says that the fixed texts do not say whether the sentences of a plain 'not decided' ('S1 has not failed', 'as fail', 'R1 is read as it falls') hold for the guard's word. That is a silence of section 5. The format settled it by not carrying those sentences (2.9); no place of the 64 lists it, and amendment A26 does not decide it. **To add in G or in H.2:** that this place is not in the list and was decided by nobody. And beside it the texts' own rule for a place that can be read two ways, which H does not name: the tie rule of addendum 2 ("the harder one is taken. Harder means that a word the project hopes for is harder to earn"), with the plain sentence that it is worded for words and for the reading of section 5, and that the texts do not say whether it reaches to what follows.
- **5.2 The place in THE GUARD** (finding 2.1).
- **5.3 Place 56** leaves out the last clause of the list: the two readings "part only where step 11 was started for S3 without a call, which the coordinator does not do" (A26, point 21).
- **5.4 Place 12** gives what holds and not the other reading ('trained out: not checked'). Place 27 leaves out its reason, which bears on H.3: "a "not decided" of S1 says that S1 has not failed, and a word read from no scores was not earned."
- **5.5 S2x and the other reading of 'within'** (A26, point 10). The report says that it works out no 'would have said'. That is a choice against the letter of point 10 and with the order for this report. The obligations name it for the coordinator (point 5), and the note of 03:39 UTC does not rule on it. The report should say in that paragraph that A26 asked for it and why it is not given.

---

## 6. What the owner and two reviewers would ask, and the report does not answer

### 6.1 A reviewer from machine learning

The report has: the 3D network's size (88,869 weights), the eyes, the seeds, 30 volumes, 2,000 steps, the seven rules by name. It lacks, and protocol 12.6 has it in one table:

- **The training.** Window 16 x 64 x 64, batch 2; AdamW, rate 2e-3, warm-up and cosine decay (finding 1.1); the loss (cross-entropy plus soft Dice for lumen; kind and tail with weight 0.5); the changes of a window; five outputs (lumen, three kinds, tail); the last weights, no early stopping.
- **The 2D network.** "the U-Net of the 2D harness, 16 / 32 / 64, windows 96 x 96, batch 4, 2,000 steps, 4 outputs". By the records it has 118,356 weights (`harness/runs/2D-V_s0/record.json` -> `parameters`). The report says "the network of the project's 2D experiments" and no size. Without the two windows the sentence 'sees 4.5 times the A-scans of a 3D arm a step' cannot be followed (36,864 against 8,192: addendum 1, A.10).
- **The thresholds.** Where they are set is said. How is not: "0.05 to 0.95 in steps of 0.05; the best mean score on the threshold field in the arm's own family; within 0.002 of the best the value nearest 0.5. One for L, one for U, one for each of the three labels of P" (12.6).
- **The rules.** Annex 4.3 prints 'q 1.0; level 20', 'beta 0.5; c 0.5', 'low 23; high 38' and no line says what q, r, beta, c and a level are. One line a rule from protocol 4.4 (rule 3 is Frangi's vessel filter; a level is one of 40 percentiles from 50 to 99.5 of the volume).
- **What a scan is.** 'Six scans each' is said and not what differs between the six: one eye, the instrument's seed 100 e + q, and in the random and held families a new draw of the depth physics for every scan (protocol, 2.3). So twelve test volumes are two eyes.
- **What a training cost.** Not in the report. From `harness/runs/queue.log` (worked out for this list): a 3D training of 2,000 steps took 534 to 695 s (18 runs), of 4,000 steps 1,113 to 1,369 s (16), of 8,000 steps 2,161 to 2,482 s (5); a 2D training 190 to 342 s, 320 to 328 s and 653 s. The 50 trainings took 12.7 of the queue's 13.6 hours, at a load of 1.9 to 7.6 on four processors. No text asks for these numbers. The owner will ask what 'longer' costs, and they are in a frozen file.

### 6.2 A reviewer from ophthalmic imaging

- **What the depth physics is.** B has one sentence a family. The fixed texts have a table of the families as they stood after addendum 1 (E.2: gathering, axial width W, law of a look, grain G, tail weight, tail along depth, noise, noise along depth, composition), and protocol 2.6 has the stack as built. No such table is in the report. 'Assumed' is said many times; what is assumed is not shown.
- **The device** (4.6 above), **what was not measured** (4.5), **the citation** (4.7).
- **The voxel.** The size in the plane is never said ("A voxel is 9.87 x 9.87 x 12.5 um", protocol, 3.1). That the 16 samples are counted from the inner limiting membrane down to 200 um, that the top of the volume is flat in these networks, and that 0.10 to 0.14 % of the capillary length lies outside them (2.2) is not said. That a scan merges two volumes with crossed fast axes (2.4) is not said.
- **The test volumes were checked by nobody** (4.4).

### 6.3 The owner

Answered in the report: why the guard is there; how near each arm lay to the line (table, figure, words); that the test eyes are spent (D.6, H.5, and A28, point 4, in H.4). Not answered, or answered only in part:

- 'How long would they need?' Not known, and not said (finding 1.6).
- 'Can the main network go on to real volumes?' Open, and said only in H.6 (finding 1.4).
- 'May any volume be written now?' H.3 answers; the page does not carry the answer (finding 1.5).
- 'What did we learn that is no comparison?' The report has the parts in four places and gathers them nowhere: the guard's fourteen ratios; that the two words of an arm can differ (H, N, Z, X); how sharp each test was at the spread that was measured ('caught nine times in ten', printed row by row); that the machinery ran as fixed. The brief is the place (finding 1.7). Care is needed with the third: for K2 the report prints 0.26 to 0.57 beside margins of 0.02 and 0.05. That is a number of the test, not of an arm. Whether the brief may say it in words is the coordinator's to rule.
- 'Was the outcome of the guard known when its reading was fixed?' In part, and not said (finding 1.2).

---

## 7. What stands in the report and a ruling touches (for the coordinator, not for the writer alone)

Nothing was found that the texts say is not to be given: no word of a row but the guard's; no number of a trial run; no score that is not in a frozen file; neither 'anatomy' nor 'the eye model' of R beside N (searched: 'anatomy' stands in six lines, each a key of the gate's file, the heading of the gate's table, a quote or the denial; 'the eye model' in one, the denial); no table ordered by a score; no sentence that reads a difference as a finding, a trend or a 'would have been' (searched for 28 such words and phrases in the report and on the page; every hit is the question of a row, a quote or the description of a test). Four things need an eye:

- **7.1 Place 6 of G tells what an empty cell means.** "It is given beside every difference that does not count at +m and has three or five d_i." With the `null` cells of the tables in C a reader can read which differences counted. The note of 03:39 UTC (point 3) says that the report "says nothing about which cells are empty". The sentence is the list's own (SILENCES, place 6). Either it is accepted, or place 6 is cut to its first sentence with a pointer to the list.
- **7.2 The table of seeds 1 and 2 in D.1 is the report's own** (met.md, note 2). It is of the training side, from frozen records, and no rule reads it. Beside 'R lies 0.0026 below the line' stands 'between the three seeds of an arm the ratio differs by 0.005 to 0.033'. The report draws nothing from it, and a reader will. If it stays, it needs finding 1.1 (a twin is another draw of windows), or nobody can tell why seeds differ. It has no pair for 4,000 to 8,000 steps, where the deciding word was given; the report says so.
- **7.3 The numbers of R2 on simulated eyes** (Annex 3.13). The protocol prints them "so that a gate which a method fails on its own simulated data is known". The report gives numbers and gates and no word, also for the two rules, which are not trained and which the guard cannot concern. By the printed numbers `rule1_L.all` has 0.3096 where gate (i) asks at most 0.293, and 2.9655 where gate (iii) asks 0.7 to 1.5; `rule4_L.all` has 0.0675, 0.002215 and 1.0333. Whether the report says in words which number of a rule lies outside a gate is the coordinator's to rule; for the arms the report's silence follows the guard.
- **7.4 Keys of making 1 that the report leaves out without saying so.** Under `extra` the frozen file holds keys that are read from the differences: `fails_in`, `nothing_to_learn_in` (S1), `word_of_the_score` (S2), `counts_in`, `within_in` (S2x), `pass_earned_in`, `z_loss_not_told` (S3), `depends_on_where_the_threshold_was_set`, `tubes_teach_more` (S4), `sign_against_2D-P_differs` (S4-K, S5), `passes_on`, `stays_on` (S5). The note of 03:39 UTC (point 5) rules that they are not carried. The report does not say that they exist. **To add in C, 'How to read':** their names, that the report does not print them, and by which rule (A26, point 18; SILENCES, place 30). An omission that is declared is none.

---

## 8. What was held and found in order

- All 27 items of the disclosures are in F; the order by gravity is the report's and is said to be.
- All 64 places are in G; the counts agree with the list.
- The words, the steps, the calls and the sentence names of the seven rows are those of making 1 (read again for this list: 27 names, 15 different).
- The guard's 28 losses and 14 ratios in the report are those of `trained_out.json` to six decimals; no ratio is rounded across the line.
- The figure holds the 14 ratios in the order of the file and no reading.
- The wording for arm N is that of addendum 2, section 3, throughout.

## 9. Not checked

- The annex was read in parts (3.1, 3.2, 3.13, 4, 5, 7, 8); its other tables were not held against their files. That is the other reader's task.
- `met.md` was held against the report for the obligations named in this list, not for all 144.
- The protocol's section 12.7 to 12.8 and appendix A.2 to A.7, addendum 1's B.4 to B.6, E.3 to E.6 and appendix G, and addendum 2's 6.1 to 6.3 in part and appendix A after A.5 were not read line by line; a sentence there that asks something of the report may have been missed. Each text was also searched for 'report'.
- `COORDINATOR.md` was read at the amendments named and searched for 'report'; A12 to A24 were not read whole.
- Whether the harness's README says that its commands refuse the test part until `QUEUE_ENDED` stands was not read (finding 3.7 leaves it to the writer).
- No file of the test eyes, no trial run and no real data was opened. No Python file of the frozen folders was run. Of the records under `harness/runs` only keys that are no score were printed.
