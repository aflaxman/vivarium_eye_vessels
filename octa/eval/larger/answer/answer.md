# Does a network of four times the size gain more from pre-training on simulated pictures, and does it matter which simulated pictures it saw? The few-label test with a wider network (E35)

Stage `octa/eval/larger/answer`, 4 December 2026, 23:56 UTC, to 5 December 2026, 00:38 UTC. Rules: `larger/build/addendum.md` (fixed 19:07 UTC on 4 December, before the first training of the experiment at 19:09:51 UTC; SHA-256 `57f770944a18e30c2d8f92f94cb9c12a718804e15a4ca3db566fe05d07c2c927`, in every one of the 190 records). Records: `larger/build/runs/`. The build's tables: `larger/build/results.md` and `results.json`, written by `code/lg_tables.py` (SHA-256 `eaae0ac0f91e4a89384cb42a3b9fbbaad64830eec985e05b0a1956f0fee7d39c`) when the queue ended. Made by this stage, all in `larger/answer/`: the table maker run again (`table_maker_again/`), the second computation by separate code (`an_second.py`, `second.json`), the two held against each other (`an_compare.py`, `compare.json`), the corrected tables (`table_maker_corrected/results.md`; the second computation's own: `tables.md`), the check of the records (`an_records.py`, `records_check.json`), one cell trained again (`code_run/`, `runs/`) and the log with its clock times (`log.md`). This stage, which computed the tables twice and wrote the sentences below, is the work of an AI model; so, as far as their logs show, are the earlier stages of this experiment (the judge who wrote the design, the builder, the reader of the preflight, the stage that ran the gate and started the queue). The independent check of this stage has not been made. No test part was opened, read, listed or scored; `eval/runs` and `eval/results*` were not opened; `check_protocol.py` was not run. The scored images are the ten validation eyes of OCTA-500 3 mm (10441 to 10450); the labelled images come from its training part. OCTA-500 here is a provisional third-party copy (protocol, section 11), and about a fifth of its eyes are diseased. EVERY NUMBER BELOW IS A VALIDATION-PART NUMBER OF PROTOTYPE PICTURES, with five labels and the large-vessel label, for networks of 0.12 and 0.47 million parameters; none of them goes into a README of the package or of a data set. A point is 0.01 of Dice. This is a further experiment with rules of its own; its records are not pooled with those of E27, E27b, E27c or E27d.

## In short

- **What was run.** All 174 trainings of the plan and the 16 readings with no label: 190 records, no block cut, no job failed, 275.3 of the 360 minutes of the budget (the gate 19:09 to 19:18 UTC, the queue 19:18 to 23:46 UTC on 4 December). One network at two sizes (`unet`, 118,305 parameters; `unet_w32`, 471,617), each trained on five real labelled images of OCTA-500 for 600 steps: from scratch with two initialisations, and from eight pre-trained starts (two draws of this project's pictures, U and N; two draws of random curves, C1 and C2; two seeds of each), at the rate 0.002 and at 0.0003; training from scratch also with 1,200 steps at 0.002. Six draws of the five images for Q1, three for Q2.
- **Q1, by rule R2: the gain changes with the size, and so does what twice the steps give training from scratch: not told apart.** At 0.002 and 600 steps the gain of this project's four starts over training from scratch is +0.0243 for the small network and +0.0357 for the wider one; the wider minus the small is +0.0113 (half width 0.0083: +0.0030 to +0.0196; six draws), which by itself would be 'worth more with the wider network'. But twice the steps move training from scratch by +0.0176 (small) and +0.0243 (wider), and that difference, +0.0067, is more than half of +0.0113 (0.0057): the rule replaces the word. Mark: OTHER WORD AT EACH RUN'S BEST THRESHOLD ('worth more with the wider network' there). Neither 'worth more' nor 'no change of the gain shown' is the reading.
- **The gain at each size, by rule R1.** Small network: **a gain over training from scratch at the same steps that twice the steps close** (+0.0243 at the same steps, +0.0035 against training from scratch with twice the steps). Wider network: **gain** (+0.0357; +0.0119 against twice the steps, which is not under the floor of 0.010). Both carry, by R6, 'AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY E': training from scratch is not trained out at 0.002 at either size. Four times the steps were not run.
- **Q2, by rule R4: at both sizes 'it depends on the rate'.** At 0.002: **no difference shown between the kinds at that rate** (this project's minus the curves' +0.0017 small, +0.0026 wider; the experiment would have caught 0.0100). At 0.0003: **the kinds differ at that rate (this project's above)** (+0.0175 small, +0.0169 wider). The size changes neither: **no change of the difference between the kinds shown with the wider network at that rate**, at both rates (resolution 0.0100). As R4 asks, these carry: one second draw of each kind; this project's second draw keeps eyes and trees, the curves' is all new pictures; 87 pictures against 270.
- **By-products.** R3: two draws of one set after labels, ten cases, each **no difference shown between the draws** (means -0.0026 to +0.0012; resolution 0.0100 in each). R5: at each size this project's kind **stands apart from random curves with no label at that size** (by +0.2374 to +0.2822), and **no change with size shown with no label**. R6: not trained out (above). Two initialisations of the from-scratch arm lie 0.0084 (small) and 0.0116 (wider) apart at 0.002 (root mean square over six draws).
- **Two computations.** The table maker run again gives the build's tables to the last digit. A second computation by separate code agrees with it in 2,772 numbers (largest difference 5.6e-16) and 443 words; they differ in one place: the table maker prints marks beside R6 (THIN at both sizes, OTHER WORD AT EACH RUN'S BEST THRESHOLD at the small one) that do not stand by the rule, because its code compares a sentence with a number in it. A corrected table is in this folder. No word of a rule is touched by it.
- **What it cannot say** (section 10): anything about networks of the size the field uses, about capillaries, about one or twenty labels, about another test; whether the wider network's larger gain at equal steps is a gain that stays or only a saving of training time; anything on a test part. It was designed after four experiments on the same ten validation eyes were seen.
- **It is a 2D test** on en face pictures with labels that people drew. It says nothing about 3D tasks.

## 1. The two questions

The four earlier few-label experiments (E27, E27b, E27c, E27d) used one small network of 118,305 parameters. On OCTA-500 with one to five real labelled images they found a gain of pre-training on simulated pictures over training from scratch that by their rule is a saving of training time, and that pictures of random curves give most of. Their biggest limit is that one small network. E35 asks, with five labels, in the words of its addendum (section 1.3):

- **Q1.** *After five real labels the gain of a network pre-trained on this project's set over the same network trained from scratch, both at 0.002, is the same for the wider network as for the small one.* Contradicted by rule R2.
- **Q2.** *After five real labels a network pre-trained on this project's pictures ends where one pre-trained on random curves ends, for the small network and for the wider one.* Contradicted, per size, by rule R4, at each rate.
- By-products with rules of their own and no extra training: two draws of one set after labels, per kind and size (R3); the reading with no label at both sizes (R5); whether training from scratch is trained out at 0.002 (R6); what two initialisations of the from-scratch arm lie apart.

The small network is `unet` (`models.SmallUNet((16, 32, 64))`, 118,305 parameters), the wider one `unet_w32` (the same class with the widths 32, 64, 128; 471,617 parameters, 3.99 times). A kind is 'this project' (the sets U and N: 24 simulated eyes, N the same eyes and trees with the capillary bed, added traits and noise drawn again) or 'random curves' (C1 and C2: two draws of the harness's null set). A start is a network pre-trained on one set with one seed, or training from scratch with one of two initialisations.

## 2. What was known before, and when the rules were fixed

**It was designed after numbers were seen** (addendum, section 1.1). The judge who wrote the design (4 December, 17:26 to 17:55 UTC) had seen the validation-part records of E27d and the answers of E27c and E27d; the coordinator the results of all four experiments and their checks; the builder the design with every number it quotes. In the design's words it 'was written knowing the validation numbers of E27, E27b, E27c and E27d: a further look at ten validation eyes that four experiments have looked at, not a replication'. The numbers that the questions, the arms and the rules were chosen in view of (small network, five labels, validation part): the gain of this project's four starts over training from scratch at 0.002 is +0.0140, +0.0231, +0.0261 on the three draws of the labelled images (mean 0.0211); this project's four starts minus the first curve set is +0.0015 at 0.002 and +0.0165 at 0.0003; the two draws of this project's set lie at most 0.0016 apart after labels; training from scratch ends at a loss of 0.23 to 0.27 at 0.002 and of 0.64 to 0.83 at 0.0003; with no label the four small networks of this project's kind score 0.8663 to 0.8715. The validation eyes, the draws 0 to 2 of the labelled images, the steps and the rates are the earlier experiments'. For the small network, 42 of the cells are trainings that E27c or E27d hold. What it should resolve was written down too (addendum, section 7): for Q1 a half width of 0.0066 to 0.0094 on six draws, so that 'a change of two thirds of the gain is seen, one of a third is not'; for Q2 about a point, the floor; for R6 nothing was known ('no experiment has given the from-scratch arm more steps on OCTA-500').

**When the rules were fixed.** The design: `eval/e35_design/judge/design.md` (SHA-256 `b2ee8f9c...`). The addendum's sections 1.3, 4, 5, 7, 8 and 9 are the design's sections 4.1, 4.9, 4.10, 4.12, 4.13 and 4.14 word for word (held again here, section by section, with spaces and line ends set aside). The builder fixed the addendum at 18:40 UTC; an independent reader (18:43 to 19:03 UTC) asked for two mends of the gate's third stop rule (a file written under another name cannot have the SHA-256 of the saved file, so the gate holds the saved network entry for entry); the text was fixed again at 19:07 UTC with no training under any earlier copy, and the planted tests ran under it (328 checks, all hold). The first training on real images started at 19:09:51 UTC (the gate). The table maker `code/lg_tables.py` was last written at 18:36:53 UTC and its SHA-256 was written into the log at 19:09 UTC, before the gate; it had been tested on made-up records only.

**What the rules are** (addendum, section 4; R1 to R6 are quoted where they are read, in section 6): S of a cell is its mean Dice over the ten validation eyes at the threshold that the harness's rule chooses from the five trained images; Scr, P and C are the means over the two from-scratch initialisations, over this project's four starts and over the curves' four; over the draws of the labelled images a mean m, a standard deviation s and a half width h = t s / root n (t = 2.571 for six draws, 4.303 for three); the floor is 0.010. Marks stand beside a word and decide nothing. No composite, and no number across rates or sizes other than those the rules name.

## 3. The design as run

| block | what | planned min (addendum) | jobs with PyTorch that ran in it | wall min |
|---|---|---|---|---|
| G0 | the gate: small `scratch` (fast, draw 0), the same from the untrained file of seed 100, the small network pre-trained on U again, wider `scratch` and `scratch_b` (fast, draw 0) | 6.80 | 5 | 8.2 |
| P1 | pre-trainings: the wider network on U, N, C1, C2 with seeds 0 and 1; the small network on C2 with seeds 0 and 1 | 92.00 | 10 | 91.5 |
| Z | no label: the 16 networks on the ten validation eyes, two readings each | 8.00 | 2 | 6.3 |
| A5 | 0.002, draws 0 to 2, both sizes: `scratch`, `scratch_b`, the eight starts | 77.00 | 57 | 59.4 |
| L5 | 0.002 with 1,200 steps, draws 0 to 2, both sizes: `scratch` | 14.25 | 6 | 12.5 |
| A5b | 0.002, draws 3 to 5, both sizes: `scratch`, `scratch_b`, this project's four starts | 46.20 | 36 | 37.2 |
| S5q | 0.0003, draws 0 to 2, both sizes: the eight starts | 61.60 | 48 | 48.5 |
| S5s | 0.0003, draws 0 to 2, both sizes: `scratch`, `scratch_b` | 15.40 | 12 | 11.8 |
| all | 174 trainings (11 pre-trainings on simulated pictures alone, 163 on five real labels) and 2 jobs of readings | 321.25 | 176 | 275.3 |

(Three cells of A5 were trained once, in the gate, and stand there in the two right-hand columns; their planned minutes stand in A5.)

**Nothing was cut and nothing failed.** The queue's own last line (23:46:19 UTC): 'queue ended (every job has a record): 172 jobs run in this call in 267.4 min, 0 failed, 0 jobs of the plan without a record; waited 0.1 min for the machine in all; 275.3 min of jobs in all calls'. Before each block the sum of the minutes spent and of the block's planned minutes stayed under the budget of 360 (the largest, before the last block: 263.6 + 15.4). The gate held, 18 of 18 checks (19:18:03 UTC): the small `scratch` cell is E27d's record number for number, the same cell from an untrained file is that record again, the small network pre-trained on U again is the saved network bit for bit, and both wide from-scratch cells train (mean loss of the last 50 steps 0.2508 and 0.2482, limit 0.45). The first wide pre-training passed its stop rule, 3 of 3 checks (its end loss 0.2537, limit 0.31).

**Every cell**: batch 4, windows of 64 px, AdamW, warm-up and cosine as the harness has them, seed 100 + draw (so every arm and both sizes of a draw see the same windows), a fixed number of steps, the last weights, no early stopping, no model selection; the threshold from the run's five trained images by the harness's rule. One process at a time, one thread, nice 5. A small cell took 33 s (median at 0.002), a wider one 85 s; no arm is matched for time.

**The records, checked before any score was read** (`an_records.py`, by names formed from the plan block; `log.md`): 190 records, exactly those the plan asks for (163 cells, 10 pre-trainings and the gate's one, 16 readings with no label); 190 of 190 carry the addendum's SHA-256; all carry one set of fourteen code hashes (seven files of the build, seven of the harness), each the hash of the file as it lies now; the 19 files of `build/code` are those listed before the gate; `fd_guards.py` is the first test's guard (`b35c036a...`). Per record: network and parameter count, the five labelled images of its draw, the ten scored eyes in their order, steps, rate, seed, one thread, finite losses, the start file by its SHA-256 (30 files hashed again), the kept counts with their own check at 0. The 42 cells that an earlier experiment holds are equal to the earlier records, also by a comparison of my own (threshold, the Dice of each of the ten eyes on both grids, every loss). No network trained on a real image is on disk: the one call that saves a network is the pre-training on simulated pictures; `build/weights` holds the eleven networks of the pre-trainings, each with the SHA-256 of its record. By the kept counts (a check made after the tables were read) every one of the 190 records scores the same ten eyes with the same labels (one pair of pixels and labelled pixels per eye in all records), and every cell of a draw is trained on the same five images, all of the training part. The eleven pre-trainings (2,000 steps at 0.002 on simulated pictures alone) end at a loss of 0.253 to 0.259 on this project's sets and of 0.561 to 0.593 on the curves.

**Odd, and said before any score was read:** (1) one cell had company: another process with PyTorch loaded was seen beside the wider network's slow cell of draw 2 from `C1_s0` (ended 23:27:40 UTC; not a process of the queue; the queue then waited 7 s). To close this I trained that one cell again in a byte-for-byte copy of the code, alone on the machine (00:33 to 00:35 UTC on 5 December; `code_run/`, `runs/`): of the 4,386 values of its record 14 differ, all of them clock, seconds, load average or folder paths; the 600 losses, the Dice of each of the ten eyes, the counts at 103 thresholds and the threshold are the same. The record is taken as it is (it enters the wider network's numbers at 0.0003 of R3 and R4). The new record lies in this stage's folder and is no record of the experiment; no network was kept. (2) One record has a ceiling (Table 7). (3) `logs/tables.log` carries the table maker's one-line word for Q1 after every block; I read it while confirming that the queue had ended, before I had read the table maker. The word below is not taken from there.

## 4. The two computations

**The table maker again.** A byte-for-byte copy of `code/lg_tables.py` and of the three modules it imports, run on a byte-for-byte copy of the 190 records and of the addendum (`table_maker_again/`), under the queue's interpreter: its `results.json` has 4,910 values (2,772 of them decimal numbers), and 2 differ from the build's, the clock and the path of the script. The SHA-256 of the table maker in both is `eaae0ac0...`. `results.md` differs in the line with the clock. Under the package's interpreter (the same numpy) the output is the same again.

**Read against section 4 before a word of it was trusted** (`log.md`, entry of 00:07 UTC): R1 to R6 are computed as the rules say, with the readings that section 10 declares: point 8 (each run's best threshold is the best of the 103 kept thresholds on the ten validation eyes: a bound and a mark, never a reading), point 9 (THIN and NEAR from ten computations of the rule without one validation eye, the threshold unmoved; no mark for R5 but the range of its gap; the wider grid is the same rule at the wider grid's threshold), point 10 (which draws count; G2 with P at 600 steps; 'seed by seed' in R3; 'the smallest' and 'with seed 0 alone' in R4; absolute values and the sign of 'larger / smaller' for D(wider) - D(small); R5 per size, both readings with one sign; t = 4.303 over three draws) and point 13 (the wording of the outcome that a rule does not name: 'not shown to stand apart', 'no change of the difference between the kinds shown', 'not read'). Choices that section 10 does NOT declare and that I found in the code: (a) which outcomes count as 'the word' for THIN and NEAR (every word but the rule's 'otherwise'; in R2 the replaced word counts as a word); (b) in R6 the carried sentence is treated as the word and 'trained out' as no word, the other way round from the rule's grammar; (c) 'after five labels' gets no marks of its own, and two rates with two signs would print 'it depends on the rate'; (d) the curves' gain of R1 and DD for each start and initialisation are printed as means without intervals. None of (a) to (d) changes a word or a mark on these records.

**The second computation** (`an_second.py`): written from the words of sections 4 and 10 before the table maker was read and before any score was seen (its first form is kept, `an_second_as_first_written.py`); standard library only, nothing of the build or of the harness imported. It takes the Dice of each validation eye from the record itself where the table maker forms it from the kept counts, and each rule is one function that is run on the harness's grid, on the wider grid, at the best thresholds and ten times without one eye.

| held against each other (`an_compare.py`) | compared | equal |
|---|---|---|
| numbers (S, Scr, P, C, means, standard deviations, half widths, G, G2, DD, E, set means, w, D, h_K, gaps, spreads, thresholds, shares, end losses) | 2,772 | 2,772 within 1e-12 (2,148 to the last bit; largest difference 5.6e-16) |
| words (of R1 to R6, of every rule on the wider grid, at the best thresholds and without each eye; 'made again' of every cell) | 443 | 443 |
| flags, lists and marks (conditions of R4, draws that count, ceilings, the marks beside each word) | 758 | 756 |

Of the 4,910 values of the table maker's output 4,690 are held against the second computation; the other 220 are texts without a number, its inner flag for a word, the block name of a cell and the head (clock, paths, hashes). One note on a number that decides nothing: the records keep each step's loss rounded to six decimals, so an end loss formed from the 50 kept losses differs from the harness's own by up to 1.2e-07; the tables print the harness's own.

**Where they differ: the marks beside R6. The table maker is wrong there.** It prints for the small network 'marks: OTHER WORD AT EACH RUN'S BEST THRESHOLD, THIN' and for the wider one 'marks: THIN'. Its code writes the value of E into the carried sentence ('... MOVE BY +0.0176') and compares whole sentences, so a reading in which E is +0.0175 counts as another word. By the rule the outcome is 'trained out to within half a point' or the carried sentence, and in all twelve other readings of each size the arm is not trained out, as in the reading (Table 2: E of the small network +0.0162 to +0.0201, of the wider +0.0219 to +0.0256; the line is 0.005). A mark stands beside a word where the word is another; here it is the same: **no mark stands beside R6.** I had expected this from reading the code, before it was run. The corrected table is written here, and neither the records nor the build's code are changed: `code_corrected/lg_tables.py` (a copy with one function added and three comparisons changed; `lg_tables_correction.diff`; SHA-256 `d12c04c4f7b7...`) writes `table_maker_corrected/results.md`, in which the two lines of R6 lose their marks and nothing else differs from the build's tables; against it the second computation agrees in every number, word and mark (2,772, 443, 758). The build's planted tests of the tables (25 checks on made-up records) hold on the corrected copy as they do on the unchanged one: none of them is a check of the marks beside R6, which is why they did not show the error. The marks of R6 decide nothing, and R1 and R2 use E as a number: no word is touched.

## 5. The tables

All from the second computation (`second.json`), which agrees with the table maker as said above; validation part of OCTA-500, five labels, large-vessel label. The same tables alone: `tables.md`.

### Table 1. S of every cell that a rule reads: mean Dice over the ten validation eyes at the threshold of the harness's rule

162 cells (the 163rd, the gate's `scratch_as_file`, is the small `scratch` cell of draw 0 again and no rule reads it). Draws 0 to 2 are the labelled images of the four earlier experiments, draws 3 to 5 are new; four eyes stand in two of the six draws (26 different of 30): the draws are not quite independent.

**Small network (`unet`), rate 0.002, 600 steps (`fast`); validation part, five labels**

| start | draw 0 | draw 1 | draw 2 | draw 3 | draw 4 | draw 5 |
|---|---|---|---|---|---|---|
| `scratch` | 0.8864 | 0.8780 | 0.8686 | 0.8797 | 0.8676 | 0.8724 |
| `scratch_b` | 0.8708 | 0.8867 | 0.8759 | 0.8840 | 0.8652 | 0.8778 |
| **Scr** (their mean) | 0.8786 | 0.8823 | 0.8722 | 0.8818 | 0.8664 | 0.8751 |
| `scratch`, 1,200 steps (`fastlong`) | 0.8964 | 0.8988 | 0.8907 |  |  |  |
| `U_s0` | 0.9001 | 0.9011 | 0.8939 | 0.9025 | 0.9014 | 0.9000 |
| `U_s1` | 0.8993 | 0.9004 | 0.8958 | 0.9035 | 0.9014 | 0.9033 |
| `N_s0` | 0.8999 | 0.9006 | 0.8921 | 0.9000 | 0.9003 | 0.9009 |
| `N_s1` | 0.9022 | 0.9025 | 0.8974 | 0.9039 | 0.9022 | 0.9049 |
| **P** (the four of this project) | 0.9004 | 0.9011 | 0.8948 | 0.9025 | 0.9013 | 0.9023 |
| `C1_s0` | 0.8951 | 0.8968 | 0.8926 |  |  |  |
| `C1_s1` | 0.9012 | 0.9012 | 0.8970 |  |  |  |
| `C2_s0` | 0.8950 | 0.8960 | 0.8934 |  |  |  |
| `C2_s1` | 0.8999 | 0.9001 | 0.8967 |  |  |  |
| **C** (the four of the curves) | 0.8978 | 0.8985 | 0.8949 |  |  |  |
| **G = P - Scr** (R1) | +0.0218 | +0.0188 | +0.0225 | +0.0206 | +0.0349 | +0.0272 |
| P - `scratch` with 1,200 steps (the draws of G2) | +0.0040 | +0.0023 | +0.0041 |  |  |  |
| C - Scr (printed, no second finding) | +0.0192 | +0.0162 | +0.0227 |  |  |  |
| `scratch`, 1,200 steps, minus `scratch`, 600 steps (the draws of E, R6) | +0.0100 | +0.0208 | +0.0221 |  |  |  |
| P - C (R4) | +0.0026 | +0.0026 | -0.0002 |  |  |  |

**Small network (`unet`), rate 0.0003, 600 steps (`slow`); validation part, five labels**

| start | draw 0 | draw 1 | draw 2 |
|---|---|---|---|
| `scratch` | 0.8637 | 0.8699 | 0.8660 |
| `scratch_b` | 0.8612 | 0.8752 | 0.8772 |
| **Scr** (their mean) | 0.8624 | 0.8726 | 0.8716 |
| `U_s0` | 0.8944 | 0.8972 | 0.8885 |
| `U_s1` | 0.8964 | 0.8962 | 0.8924 |
| `N_s0` | 0.8952 | 0.8970 | 0.8863 |
| `N_s1` | 0.8961 | 0.8985 | 0.8949 |
| **P** (the four of this project) | 0.8955 | 0.8972 | 0.8905 |
| `C1_s0` | 0.8759 | 0.8771 | 0.8730 |
| `C1_s1` | 0.8815 | 0.8820 | 0.8777 |
| `C2_s0` | 0.8764 | 0.8767 | 0.8728 |
| `C2_s1` | 0.8765 | 0.8776 | 0.8754 |
| **C** (the four of the curves) | 0.8776 | 0.8783 | 0.8747 |
| P - Scr (no word: AGAINST A FROM-SCRATCH ARM THAT IS NOT TRAINED OUT AT 0.0003) | +0.0331 | +0.0247 | +0.0189 |
| C - Scr (no word: the same sentence) | +0.0151 | +0.0058 | +0.0031 |
| P - C (R4) | +0.0180 | +0.0189 | +0.0158 |

**Wider network (`unet_w32`), rate 0.002, 600 steps (`fast`); validation part, five labels**

| start | draw 0 | draw 1 | draw 2 | draw 3 | draw 4 | draw 5 |
|---|---|---|---|---|---|---|
| `scratch` | 0.8613 | 0.8796 | 0.8563 | 0.8633 | 0.8762 | 0.8620 |
| `scratch_b` | 0.8700 | 0.8641 | 0.8637 | 0.8687 | 0.8673 | 0.8803 |
| **Scr** (their mean) | 0.8657 | 0.8718 | 0.8600 | 0.8660 | 0.8718 | 0.8712 |
| `scratch`, 1,200 steps (`fastlong`) | 0.8864 | 0.8971 | 0.8866 |  |  |  |
| `U_s0` | 0.9021 | 0.9048 | 0.8983 | 0.9037 | 0.9021 | 0.9048 |
| `U_s1` | 0.9049 | 0.9047 | 0.9004 | 0.9069 | 0.9062 | 0.9048 |
| `N_s0` | 0.9011 | 0.9031 | 0.8974 | 0.9028 | 0.9021 | 0.9038 |
| `N_s1` | 0.9044 | 0.9043 | 0.8980 | 0.9077 | 0.9065 | 0.9063 |
| **P** (the four of this project) | 0.9031 | 0.9042 | 0.8985 | 0.9053 | 0.9042 | 0.9049 |
| `C1_s0` | 0.8993 | 0.9008 | 0.8974 |  |  |  |
| `C1_s1` | 0.8995 | 0.8996 | 0.8976 |  |  |  |
| `C2_s0` | 0.8998 | 0.9005 | 0.8959 |  |  |  |
| `C2_s1` | 0.9011 | 0.9017 | 0.8990 |  |  |  |
| **C** (the four of the curves) | 0.8999 | 0.9006 | 0.8975 |  |  |  |
| **G = P - Scr** (R1) | +0.0375 | +0.0324 | +0.0386 | +0.0393 | +0.0325 | +0.0338 |
| P - `scratch` with 1,200 steps (the draws of G2) | +0.0167 | +0.0071 | +0.0119 |  |  |  |
| C - Scr (printed, no second finding) | +0.0343 | +0.0288 | +0.0375 |  |  |  |
| `scratch`, 1,200 steps, minus `scratch`, 600 steps (the draws of E, R6) | +0.0251 | +0.0176 | +0.0304 |  |  |  |
| P - C (R4) | +0.0032 | +0.0036 | +0.0010 |  |  |  |

**Wider network (`unet_w32`), rate 0.0003, 600 steps (`slow`); validation part, five labels**

| start | draw 0 | draw 1 | draw 2 |
|---|---|---|---|
| `scratch` | 0.8764 | 0.8825 | 0.8838 |
| `scratch_b` | 0.8811 | 0.8786 | 0.8830 |
| **Scr** (their mean) | 0.8787 | 0.8805 | 0.8834 |
| `U_s0` | 0.8977 | 0.9032 | 0.8978 |
| `U_s1` | 0.8992 | 0.9031 | 0.8978 |
| `N_s0` | 0.8959 | 0.9008 | 0.8919 |
| `N_s1` | 0.8990 | 0.9022 | 0.8937 |
| **P** (the four of this project) | 0.8979 | 0.9023 | 0.8953 |
| `C1_s0` | 0.8816 | 0.8855 | 0.8810 |
| `C1_s1` | 0.8783 | 0.8821 | 0.8777 |
| `C2_s0` | 0.8816 | 0.8843 | 0.8797 |
| `C2_s1` | 0.8826 | 0.8842 | 0.8810 |
| **C** (the four of the curves) | 0.8810 | 0.8840 | 0.8798 |
| P - Scr (no word: AGAINST A FROM-SCRATCH ARM THAT IS NOT TRAINED OUT AT 0.0003) | +0.0192 | +0.0218 | +0.0119 |
| C - Scr (no word: the same sentence) | +0.0023 | +0.0035 | -0.0036 |
| P - C (R4) | +0.0169 | +0.0183 | +0.0155 |

### Table 2. R6, R1 and R2 (Q1): the gain at 0.002 per size, and the gain of the wider network minus that of the small one

| | small network (`unet`) | wider network (`unet_w32`) |
|---|---|---|
| **R6** E, mean over draws 0 to 2 (n = 3) | +0.0176 (+0.0100, +0.0208, +0.0221) | +0.0243 (+0.0251, +0.0176, +0.0304) |
| R6, by the rule (line: under 0.005) | AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY +0.0176 | AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY +0.0243 |
| E in the twelve other readings (wider grid; best thresholds; without one eye) | +0.0176; +0.0201; +0.0162 to +0.0184 | +0.0243; +0.0243; +0.0219 to +0.0256 |
| end loss of `scratch`, 600 steps, draws 0 to 2 (decides nothing) | 0.260, 0.229, 0.269 | 0.251, 0.214, 0.261 |
| end loss of `scratch`, 1,200 steps, draws 0 to 2 | 0.177, 0.193, 0.185 | 0.190, 0.190, 0.188 |
| **R1** G per draw (draws 0 to 5) | +0.0218, +0.0188, +0.0225, +0.0206, +0.0349, +0.0272 | +0.0375, +0.0324, +0.0386, +0.0393, +0.0325, +0.0338 |
| G: mean m, standard deviation s, half width h (n = 6, t = 2.571) | +0.0243, 0.0059, 0.0062 | +0.0357, 0.0031, 0.0033 |
| m - h to m + h | +0.0181 to +0.0305 | +0.0324 to +0.0389 |
| G2, mean over draws 0 to 2 of P - S(`scratch`, 1,200 steps) (n = 3) | +0.0035 (+0.0040, +0.0023, +0.0041) | +0.0119 (+0.0167, +0.0071, +0.0119) |
| **word of R1** | **a gain over training from scratch at the same steps that twice the steps close** | **gain** |
| it carries (R6) | AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY +0.0176 | AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY +0.0243 |
| marks beside the word of R1 | none | none |
| G and G2 in the twelve other readings | G +0.0230 to +0.0254; G2 +0.0023 to +0.0039 | G +0.0333 to +0.0366; G2 +0.0114 to +0.0129 |
| the curves' gain against the same from-scratch runs, C - Scr, draws 0 to 2 (printed; no second finding) | +0.0194 (+0.0192, +0.0162, +0.0227) | +0.0335 (+0.0343, +0.0288, +0.0375) |
| G on the same three draws, for the eye | +0.0210 | +0.0361 |

| R2, Q1: DD(d) = G(wider, d) - G(small, d) | |
|---|---|
| DD per draw (draws 0 to 5) | +0.0157, +0.0136, +0.0160, +0.0186, -0.0025, +0.0066 |
| mean m, standard deviation s, half width h (n = 6, t = 2.571) | +0.0113, 0.0079, 0.0083 |
| m - h to m + h | +0.0030 to +0.0196 |
| the word before the replacement (m - h > 0 and m >= 0.010) | worth more with the wider network |
| E(wider) - E(small) of R6; half of \|m\| | +0.0067; 0.0057 |
| **word of R2** (\|E(wider) - E(small)\| is half of \|m\| or more) | **the gain changes with the size, and so does what twice the steps give training from scratch: not told apart** |
| mark | OTHER WORD AT EACH RUN'S BEST THRESHOLD ('worth more with the wider network' there: DD +0.0104, +0.0021 to +0.0186; E(wider) - E(small) +0.0043 against 0.0052) |
| without one validation eye (ten readings) | the same word in 10 of 10: DD +0.0103 to +0.0127, lower end +0.0025 to +0.0038, E(wider) - E(small) +0.0057 to +0.0084 against half of \|m\| 0.0052 to 0.0063 |
| printed beside it and deciding nothing: draws 0 to 2 alone (n = 3) | +0.0151, half width 0.0033 (+0.0118 to +0.0184) |
| draws 3 to 5 alone, the labelled images no experiment has used (n = 3) | +0.0076, half width 0.0263 (-0.0187 to +0.0339) |
| each start by itself (n = 6; agreeing counts are not confirmations) | `U_s0` +0.0112, `U_s1` +0.0124, `N_s0` +0.0111, `N_s1` +0.0107 |
| each initialisation by itself (n = 6; agreeing counts are not confirmations) | `scratch` +0.0120, `scratch_b` +0.0107 |
| DD at 0.0003 on draws 0 to 2 (n = 3), no word | -0.0079, half width 0.0138 (-0.0139, -0.0029, -0.0070); AGAINST A FROM-SCRATCH ARM THAT IS NOT TRAINED OUT AT 0.0003 |

### Table 3. R4 (Q2): this project's pictures against random curves, draws 0 to 2 (n = 3); one second draw of each kind; this project's second draw keeps eyes and trees, the curves' is all new pictures; 87 pictures against 270

| | small, 0.002 | small, 0.0003 | wider, 0.002 | wider, 0.0003 |
|---|---|---|---|---|
| m(U), two seeds and three draws | 0.8984 | 0.8942 | 0.9025 | 0.8998 |
| m(N), two seeds and three draws | 0.8991 | 0.8947 | 0.9014 | 0.8972 |
| m(C1), two seeds and three draws | 0.8973 | 0.8779 | 0.8990 | 0.8810 |
| m(C2), two seeds and three draws | 0.8968 | 0.8759 | 0.8997 | 0.8822 |
| inside a kind: w_P = m(N) - m(U) | +0.0007 | +0.0005 | -0.0011 | -0.0026 |
| inside a kind: w_C = m(C2) - m(C1) | -0.0005 | -0.0020 | +0.0006 | +0.0012 |
| across: m(U) - m(C1) | +0.0011 | +0.0163 | +0.0035 | +0.0188 |
| across: m(U) - m(C2) | +0.0016 | +0.0183 | +0.0028 | +0.0176 |
| across: m(N) - m(C1) | +0.0018 | +0.0168 | +0.0023 | +0.0162 |
| across: m(N) - m(C2) | +0.0022 | +0.0188 | +0.0017 | +0.0150 |
| **D**, their mean | **+0.0017** | **+0.0175** | **+0.0026** | **+0.0169** |
| P - C per draw | +0.0026, +0.0026, -0.0002 | +0.0180, +0.0189, +0.0158 | +0.0032, +0.0036, +0.0010 | +0.0169, +0.0183, +0.0155 |
| h_K, the half width of P - C (t = 4.303) | 0.0040 | 0.0039 | 0.0034 | 0.0035 |
| D with seed 0 alone; with seed 1 alone | +0.0031; +0.0002 | +0.0178; +0.0173 | +0.0022; +0.0030 | +0.0156; +0.0182 |
| conditions (1) (2) (3) (4) (5) | holds holds FAILS FAILS holds | holds holds holds holds holds | holds holds FAILS FAILS holds | holds holds holds holds holds |
| **word of R4 at that rate** | **no difference shown between the kinds at that rate** | **the kinds differ at that rate (this project's above)** | **no difference shown between the kinds at that rate** | **the kinds differ at that rate (this project's above)** |
| beside 'no difference shown': the largest of \|w_P\|, \|w_C\|, h_K and 0.010 | 0.0100 |  | 0.0100 |  |
| marks | none | none | none | none |
| D in the twelve other readings | +0.0009 to +0.0035 | +0.0159 to +0.0192 | +0.0017 to +0.0043 | +0.0155 to +0.0181 |
| D at each run's best threshold (a bound, no reading) | +0.0035 | +0.0192 | +0.0043 | +0.0181 |

| after five labels, at a size | |
|---|---|
| small network | **it depends on the rate** (D +0.0017 at 0.002, +0.0175 at 0.0003) |
| wider network | **it depends on the rate** (D +0.0026 at 0.002, +0.0169 at 0.0003) |
| D(wider) - D(small) at 0.002 (n = 3) | +0.0009, half width 0.0008 (+0.0001 to +0.0017; per draw +0.0006, +0.0010, +0.0012); **no change of the difference between the kinds shown with the wider network at that rate**; beside it the largest of its half width, 0.010 and the four differences inside a kind: 0.0100; no mark |
| D(wider) - D(small) at 0.0003 (n = 3) | -0.0007, half width 0.0009 (-0.0016 to +0.0002; per draw -0.0011, -0.0006, -0.0003); **no change of the difference between the kinds shown with the wider network at that rate**; beside it the largest of its half width, 0.010 and the four differences inside a kind: 0.0100; no mark |

### Table 4. R3: two draws of one set after labels (the second draw's two trainings minus the first draw's two, per draw of the labelled images)

| kind | network | rate | draws | per draw | mean | half width | m - h to m + h | seed by seed (seed 0; seed 1) | word | beside it: the larger of h and 0.010 |
|---|---|---|---|---|---|---|---|---|---|---|
| this project (N minus U) | small | 0.002 | 0 to 2 (n = 3) | +0.0013, +0.0007, -0.0001 | +0.0007 | 0.0018 | -0.0011 to +0.0025 | -0.0009; +0.0022 | **no difference shown between the draws** | 0.0100 |
| this project (N minus U) | small | 0.0003 | 0 to 2 (n = 3) | +0.0002, +0.0010, +0.0001 | +0.0005 | 0.0012 | -0.0007 to +0.0017 | -0.0005; +0.0015 | **no difference shown between the draws** | 0.0100 |
| curves (C2 minus C1) | small | 0.002 | 0 to 2 (n = 3) | -0.0007, -0.0010, +0.0002 | -0.0005 | 0.0015 | -0.0020 to +0.0011 | -0.0001; -0.0009 | **no difference shown between the draws** | 0.0100 |
| curves (C2 minus C1) | small | 0.0003 | 0 to 2 (n = 3) | -0.0022, -0.0025, -0.0013 | -0.0020 | 0.0016 | -0.0036 to -0.0004 | -0.0000; -0.0039 | **no difference shown between the draws** | 0.0100 |
| this project (N minus U) | small | 0.002 | 0 to 5 (n = 6) | +0.0013, +0.0007, -0.0001, -0.0011, -0.0001, +0.0013 | +0.0003 | 0.0010 | -0.0006 to +0.0013 | -0.0009; +0.0015 | **no difference shown between the draws** | 0.0100 |
| this project (N minus U) | wider | 0.002 | 0 to 2 (n = 3) | -0.0007, -0.0010, -0.0017 | -0.0011 | 0.0012 | -0.0023 to +0.0000 | -0.0012; -0.0011 | **no difference shown between the draws** | 0.0100 |
| this project (N minus U) | wider | 0.0003 | 0 to 2 (n = 3) | -0.0011, -0.0017, -0.0050 | -0.0026 | 0.0053 | -0.0078 to +0.0027 | -0.0034; -0.0018 | **no difference shown between the draws** | 0.0100 |
| curves (C2 minus C1) | wider | 0.002 | 0 to 2 (n = 3) | +0.0011, +0.0009, -0.0000 | +0.0006 | 0.0014 | -0.0008 to +0.0021 | -0.0004; +0.0017 | **no difference shown between the draws** | 0.0100 |
| curves (C2 minus C1) | wider | 0.0003 | 0 to 2 (n = 3) | +0.0021, +0.0005, +0.0009 | +0.0012 | 0.0021 | -0.0009 to +0.0033 | -0.0009; +0.0032 | **no difference shown between the draws** | 0.0100 |
| this project (N minus U) | wider | 0.002 | 0 to 5 (n = 6) | -0.0007, -0.0010, -0.0017, -0.0000, +0.0002, +0.0002 | -0.0005 | 0.0008 | -0.0013 to +0.0003 | -0.0009; -0.0001 | **no difference shown between the draws** | 0.0100 |

No mark stands beside any of the ten (the same word on the wider grid, at the best thresholds and in all ten readings without one validation eye).

### Table 5. R5: no label (the same recipe at both sizes, 2,000 steps on 87 pictures, not tuned to the size)

| network | start | threshold of its own record | Dice there | threshold from the 140 real training eyes | Dice there |
|---|---|---|---|---|---|
| small | `U_s0` | 0.1 | 0.8663 | 0.4 | 0.8712 |
| small | `U_s1` | 0.1 | 0.8664 | 0.3 | 0.8680 |
| small | `N_s0` | 0.2 | 0.8714 | 0.5 | 0.8730 |
| small | `N_s1` | 0.2 | 0.8715 | 0.5 | 0.8739 |
| small | `C1_s0` | 0.45 | 0.6040 | 0.1 | 0.6306 |
| small | `C1_s1` | 0.45 | 0.5873 | 0.1 | 0.6139 |
| small | `C2_s0` | 0.5 | 0.5720 | 0.1 | 0.5995 |
| small | `C2_s1` | 0.5 | 0.5685 | 0.1 | 0.5936 |
| wider | `U_s0` | 0.15 | 0.8677 | 0.45 | 0.8692 |
| wider | `U_s1` | 0.1 | 0.8692 | 0.45 | 0.8731 |
| wider | `N_s0` | 0.2 | 0.8706 | 0.5 | 0.8714 |
| wider | `N_s1` | 0.25 | 0.8727 | 0.5 | 0.8740 |
| wider | `C1_s0` | 0.45 | 0.5855 | 0.1 | 0.6088 |
| wider | `C1_s1` | 0.45 | 0.5849 | 0.15 | 0.6035 |
| wider | `C2_s0` | 0.5 | 0.5604 | 0.1 | 0.5846 |
| wider | `C2_s1` | 0.5 | 0.5645 | 0.15 | 0.5852 |

| | small network | wider network |
|---|---|---|
| lowest of this project's four minus highest of the curves' four, own thresholds | +0.2623 | +0.2822 |
| the same at the thresholds from the 140 training eyes | +0.2374 | +0.2605 |
| **word of R5** | **stands apart from random curves with no label at that size** | **stands apart from random curves with no label at that size** |
| the first gap without one validation eye (printed; no mark is formed for R5) | +0.2511 to +0.2672 | +0.2702 to +0.2876 |

Wider minus small, start by start for this project's four (n = 4, t = 3.182): at their own thresholds +0.0012, half width 0.0024 (+0.0014, +0.0028, -0.0008, +0.0012); at the thresholds from the training eyes +0.0005, half width 0.0052 (-0.0019, +0.0052, -0.0015, +0.0001): **no change with size shown with no label**.

### Table 6. What two initialisations of the from-scratch arm, and two seeds of a pre-training, lie apart after five labels

| network | rate | draws | `scratch` minus `scratch_b`, per draw | root mean square | mean |
|---|---|---|---|---|---|
| small | 0.002 | 0 to 5 (n = 6) | +0.0156, -0.0086, -0.0072, -0.0043, +0.0024, -0.0054 | 0.0084 | -0.0013 |
| small | 0.0003 | 0 to 2 (n = 3) | +0.0024, -0.0053, -0.0111 | 0.0072 | -0.0047 |
| wider | 0.002 | 0 to 5 (n = 6) | -0.0086, +0.0155, -0.0074, -0.0054, +0.0089, -0.0182 | 0.0116 | -0.0026 |
| wider | 0.0003 | 0 to 2 (n = 3) | -0.0047, +0.0039, +0.0008 | 0.0035 | +0.0000 |

| set | network | rate | draws | seed 0 minus seed 1: root mean square | mean | largest |
|---|---|---|---|---|---|---|
| U | small | 0.002 | 0 to 5 (n = 6) | 0.0017 | -0.0008 | 0.0032 |
| N | small | 0.002 | 0 to 5 (n = 6) | 0.0034 | -0.0032 | 0.0053 |
| C1 | small | 0.002 | 0 to 2 (n = 3) | 0.0050 | -0.0050 | 0.0062 |
| C2 | small | 0.002 | 0 to 2 (n = 3) | 0.0042 | -0.0041 | 0.0049 |
| U | small | 0.0003 | 0 to 2 (n = 3) | 0.0026 | -0.0016 | 0.0038 |
| N | small | 0.0003 | 0 to 2 (n = 3) | 0.0051 | -0.0037 | 0.0086 |
| C1 | small | 0.0003 | 0 to 2 (n = 3) | 0.0051 | -0.0051 | 0.0056 |
| C2 | small | 0.0003 | 0 to 2 (n = 3) | 0.0016 | -0.0012 | 0.0025 |
| U | wider | 0.002 | 0 to 5 (n = 6) | 0.0026 | -0.0020 | 0.0041 |
| N | wider | 0.002 | 0 to 5 (n = 6) | 0.0032 | -0.0028 | 0.0048 |
| C1 | wider | 0.002 | 0 to 2 (n = 3) | 0.0007 | +0.0003 | 0.0012 |
| C2 | wider | 0.002 | 0 to 2 (n = 3) | 0.0020 | -0.0018 | 0.0031 |
| U | wider | 0.0003 | 0 to 2 (n = 3) | 0.0009 | -0.0005 | 0.0015 |
| N | wider | 0.0003 | 0 to 2 (n = 3) | 0.0022 | -0.0021 | 0.0031 |
| C1 | wider | 0.0003 | 0 to 2 (n = 3) | 0.0033 | +0.0033 | 0.0034 |
| C2 | wider | 0.0003 | 0 to 2 (n = 3) | 0.0010 | -0.0007 | 0.0013 |

### Table 7. Thresholds, what a run loses to its threshold, the loss at the end, ceilings (printed for every cell; they decide nothing)

| network | arm | rate, steps | cells | thresholds chosen | lost to the threshold rule: mean (largest) | loss at the end (mean of the last 50 steps) |
|---|---|---|---|---|---|---|
| small | from scratch (two initialisations) | 0.002, 600 | 12 | 0.45 to 0.5 | 0.0008 (0.0033) | 0.205 to 0.328 |
| small | from scratch (`scratch` alone) | 0.002, 1,200 | 3 | 0.5 | 0.0040 (0.0056) | 0.177 to 0.193 |
| small | from scratch (two initialisations) | 0.0003, 600 | 6 | 0.45 to 0.6 | 0.0011 (0.0048) | 0.641 to 0.828 |
| small | this project's four starts | 0.002, 600 | 24 | 0.25 to 0.5 | 0.0018 (0.0057) | 0.168 to 0.232 |
| small | this project's four starts | 0.0003, 600 | 12 | 0.25 to 0.4 | 0.0031 (0.0065) | 0.185 to 0.203 |
| small | the curves' four starts | 0.002, 600 | 12 | 0.5 | 0.0011 (0.0032) | 0.184 to 0.203 |
| small | the curves' four starts | 0.0003, 600 | 12 | 0.4 to 0.5 | 0.0014 (0.0031) | 0.222 to 0.244 |
| wider | from scratch (two initialisations) | 0.002, 600 | 12 | 0.4 to 0.5 | 0.0015 (0.0055) | 0.214 to 0.340 |
| wider | from scratch (`scratch` alone) | 0.002, 1,200 | 3 | 0.4 to 0.5 | 0.0026 (0.0039) | 0.188 to 0.190 |
| wider | from scratch (two initialisations) | 0.0003, 600 | 6 | 0.5 | 0.0006 (0.0011) | 0.374 to 0.466 |
| wider | this project's four starts | 0.002, 600 | 24 | 0.4 to 0.5 | 0.0015 (0.0064) | 0.165 to 0.230 |
| wider | this project's four starts | 0.0003, 600 | 12 | 0.3 to 0.5 | 0.0030 (0.0069) | 0.177 to 0.196 |
| wider | the curves' four starts | 0.002, 600 | 12 | 0.5 | 0.0009 (0.0022) | 0.180 to 0.198 |
| wider | the curves' four starts | 0.0003, 600 | 12 | 0.4 to 0.5 | 0.0018 (0.0041) | 0.209 to 0.230 |

The wider grid (0.002 to 0.998) chooses the threshold of the harness's grid in 163 of 163 cells, so every number above is the same on both grids. 'Each run's best threshold' is the best of the 103 kept thresholds on the ten validation eyes themselves (a bound, never a reading): a run loses 0.0000 to 0.0069 to its threshold, 0.0017 on average. One cell has a ceiling by its record's own check: the small network from scratch at 0.0003, draw 0 (S 0.8637, end loss 0.797); it is named and its score stands; it is E27d's cell made again. No loss is not finite. Small network, draws 0 to 2: 'made again: equal' stands beside each of the 42 cells that E27c or E27d hold. The labelled share of the five trained images is 0.0605 to 0.0716 by draw; every run marks 0.92 to 1.03 times the labelled share on its five images. Every cell with all these columns: `table_maker_corrected/results.md`, section 'Every cell' (163 rows).

## 6. The reading: what the tables say by the rules that were fixed beforehand, and nothing more

Every sentence of this section carries: five labels, OCTA-500 validation part, large-vessel label, 0.12 and 0.47 million parameters. The words in bold are the words that the rules give; each was printed by both computations.

**R6 first, because R1 and R2 use it.** Rule: 'E(n) = the mean over draws 0 to 2 of S(n, `scratch`, fastlong, d) - S(n, `scratch`, fast, d). Trained out to within half a point if |E| < 0.005; otherwise every gain at that size carries AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY E.'
- Small network: E = +0.0176 (three draws: +0.0100, +0.0208, +0.0221). Not under 0.005: every gain at that size carries **AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY +0.0176**.
- Wider network: E = +0.0243 (three draws: +0.0251, +0.0176, +0.0304): every gain at that size carries **AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY +0.0243**.
- Four times the steps were not run. The loss at the end is printed and decides nothing (Table 2). No mark (section 4). (five labels, OCTA-500 validation part, large-vessel label, 0.12 and 0.47 million parameters; rate 0.002.)

**R1, the gain at one size, at 0.002.** Rule: 'G(n, d) = P(n, fast, d) - Scr(n, fast, d), six draws. gain if m - h > 0 and m >= 0.010; cost if m + h < 0 and m <= -0.010; otherwise no gain or cost shown [...]. Beside it G2(n) = the mean over draws 0 to 2 of P - S(n, `scratch`, fastlong, d): where the word is 'gain' and G2 is under 0.010 the word is a gain over training from scratch at the same steps that twice the steps close, with both numbers.' The four starts against the same from-scratch runs are ONE finding.
- Small network (0.12 million parameters): G = +0.0243, half width 0.0062 (+0.0181 to +0.0305; six draws). m - h is above zero and m is 0.010 or more, and G2 = +0.0035 (three draws) is under 0.010: **a gain over training from scratch at the same steps that twice the steps close**, with both numbers: +0.0243 at the same steps, +0.0035 against training from scratch with twice the steps. It carries AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY +0.0176. No mark. The curves' gain against the same runs is printed and is no second finding: +0.0194 (three draws). (five labels, OCTA-500 validation part, large-vessel label, 0.12 and 0.47 million parameters; rate 0.002.)
- Wider network (0.47 million parameters): G = +0.0357, half width 0.0033 (+0.0324 to +0.0389; six draws); G2 = +0.0119 (three draws) is not under 0.010: **gain**. It carries AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY +0.0243. No mark. The curves' gain against the same runs, printed and no second finding: +0.0335 (three draws). (five labels, OCTA-500 validation part, large-vessel label, 0.12 and 0.47 million parameters; rate 0.002.)

**R2, Q1.** Rule: 'DD(d) = G(wider, d) - G(small, d), six draws, the same labelled images and windows at both sizes. Worth more with the wider network if m - h > 0 and m >= 0.010; worth less with the wider network if m + h < 0 and m <= -0.010; otherwise no change of the gain shown [...]. Where the word is 'more' or 'less' and |E(wider) - E(small)| of R6 is half of |m| or more, the word is replaced by the gain changes with the size, and so does what twice the steps give training from scratch: not told apart.'
- DD = +0.0113, standard deviation 0.0079, half width 0.0083: +0.0030 to +0.0196 (six draws: +0.0157, +0.0136, +0.0160, +0.0186, -0.0025, +0.0066). m - h is above zero and m is 0.010 or more: the word would be 'worth more with the wider network'. |E(wider) - E(small)| = |+0.0243 - +0.0176| = 0.0067, and half of |m| is 0.0057: it is half of |m| or more, and the word is replaced. **Q1, by R2: the gain changes with the size, and so does what twice the steps give training from scratch: not told apart.** Mark: OTHER WORD AT EACH RUN'S BEST THRESHOLD (there DD is +0.0104 and E(wider) - E(small) +0.0043, under half of it: 'worth more with the wider network'; a bound read on the scored eyes themselves, which decides nothing). Not THIN: all ten readings without one validation eye give the same word. (five labels, OCTA-500 validation part, large-vessel label, 0.12 and 0.47 million parameters; rate 0.002.)
- So of the three outcomes that R2 has, the one that leaves Q1 standing ('no change of the gain shown') is not the reading, and the one that would contradict it outright ('worth more with the wider network') is not the reading either: the gain at equal steps changes with the size, and the rule does not tell that change apart from the change of what twice the steps give training from scratch. The addendum does not say which words of R2 count as 'contradicted'; I give the word and do not turn it into a yes or a no. Because the word is not 'no change of the gain shown', the rule forms no sentence 'this design could tell a change of X from none'; the half width of DD is 0.0083 (the addendum's section 7 expected 0.0066 to 0.0094).
- Printed beside it and deciding nothing: DD from draws 0 to 2 alone +0.0151 (half width 0.0033); from draws 3 to 5 alone, the labelled images no experiment has used, +0.0076 (half width 0.0263); for each start by itself +0.0112, +0.0124, +0.0111, +0.0107 and for each initialisation by itself +0.0120, +0.0107 (agreeing counts are not confirmations); DD at 0.0003 on draws 0 to 2: -0.0079 (half width 0.0138), AGAINST A FROM-SCRATCH ARM THAT IS NOT TRAINED OUT AT 0.0003, and no word.

**R4, Q2.** Rule: 'per size and rate, draws 0 to 2. Each set gets ONE number: m(X) = the mean of S over its two seeds and the three draws. Inside a kind: w_P = m(N) - m(U), w_C = m(C2) - m(C1). Across: m(U) - m(C1), m(U) - m(C2), m(N) - m(C1), m(N) - m(C2); D their mean; h_K the half width of P - C over the three draws. The kinds differ at that rate (this project's above, or below) if (1) the four across have one sign, (2) the smallest of them is larger than both |w_P| and |w_C|, (3) |D| >= 0.010, (4) |D| > h_K, (5) D has that sign with seed 0 alone and with seed 1 alone. Otherwise no difference shown between the kinds at that rate, with the largest of |w_P|, |w_C|, h_K and 0.010 beside it. After five labels, at a size: 'the kinds differ' only where both rates give the word with one sign; it depends on the rate where one does, with both numbers; 'no difference shown between the kinds' where neither.'
- Small network, 0.002: D = +0.0017 (across +0.0011, +0.0016, +0.0018, +0.0022; inside w_P +0.0007, w_C -0.0005; h_K 0.0040; seed 0 alone +0.0031, seed 1 alone +0.0002; three draws). Conditions (1), (2) and (5) hold, (3) and (4) fail: **no difference shown between the kinds at that rate**; beside it the largest of |w_P|, |w_C|, h_K and 0.010: 0.0100, which is how large a difference between the kinds this experiment would have caught at that size and rate. No mark. At 0.0003: D = +0.0175 (across +0.0163, +0.0183, +0.0168, +0.0188; inside w_P +0.0005, w_C -0.0020; h_K 0.0039; seed 0 alone +0.0178, seed 1 alone +0.0173; three draws). All five conditions hold: **the kinds differ at that rate (this project's above)**. No mark. **After five labels, small network: it depends on the rate** (D +0.0017 at 0.002, +0.0175 at 0.0003). (five labels, OCTA-500 validation part, large-vessel label, 0.12 and 0.47 million parameters; one second draw of each kind; this project's second draw keeps eyes and trees, the curves' is all new pictures; 87 pictures against 270.)
- Wider network, 0.002: D = +0.0026 (across +0.0035, +0.0028, +0.0023, +0.0017; inside w_P -0.0011, w_C +0.0006; h_K 0.0034; seed 0 alone +0.0022, seed 1 alone +0.0030; three draws). Conditions (1), (2) and (5) hold, (3) and (4) fail: **no difference shown between the kinds at that rate**; beside it the largest of |w_P|, |w_C|, h_K and 0.010: 0.0100, which is how large a difference between the kinds this experiment would have caught at that size and rate. No mark. At 0.0003: D = +0.0169 (across +0.0188, +0.0176, +0.0162, +0.0150; inside w_P -0.0026, w_C +0.0012; h_K 0.0035; seed 0 alone +0.0156, seed 1 alone +0.0182; three draws). All five conditions hold: **the kinds differ at that rate (this project's above)**. No mark. **After five labels, wider network: it depends on the rate** (D +0.0026 at 0.002, +0.0169 at 0.0003). (five labels, OCTA-500 validation part, large-vessel label, 0.12 and 0.47 million parameters; one second draw of each kind; this project's second draw keeps eyes and trees, the curves' is all new pictures; 87 pictures against 270.)
- The two sizes side by side, D(wider) - D(small) with its interval over the three draws: at 0.002 +0.0009 (half width 0.0008), at 0.0003 -0.0007 (half width 0.0009). Neither is 0.010 or more: **no change of the difference between the kinds shown with the wider network at that rate**, at 0.002 and at 0.0003; beside each the largest of its half width, 0.010 and the four differences inside a kind: 0.0100 and 0.0100. No mark. (five labels, OCTA-500 validation part, large-vessel label, 0.12 and 0.47 million parameters; one second draw of each kind; this project's second draw keeps eyes and trees, the curves' is all new pictures; 87 pictures against 270.)
- **Q2, by R4:** at 0.002 Q2 is not contradicted at either size (no difference shown; resolution 0.0100); at 0.0003 it is contradicted at both sizes (the kinds differ, this project's above); after five labels the rule's word at each size is 'it depends on the rate'.

## 7. The by-products, each by its rule

**R3, two draws of one set.** Rule: 'per kind, size and rate, draws 0 to 2 (for this project's kind at 0.002 also on six): the second draw's two trainings minus the first draw's two, per draw of the labelled images. The draws differ if the interval excludes zero, |m| >= 0.010 and the two differences seed by seed have one sign; otherwise no difference shown between the draws, with the larger of h and 0.010. Never 'washed out', never 'one draw is enough'.'
- All ten cases (Table 4): **no difference shown between the draws**. N minus U and C2 minus C1 lie between -0.0026 and +0.0012, with half widths of 0.0008 to 0.0053; no |m| reaches 0.010. Beside each word the larger of h and 0.010: 0.0100 in all ten, which is how large a difference between two draws this experiment would have caught. (In one case, the curves with the small network at 0.0003, the interval excludes zero, -0.0036 to -0.0004; the mean -0.0020 is under the floor.) No mark. (five labels, OCTA-500 validation part, large-vessel label, 0.12 and 0.47 million parameters; one second draw of each kind.)

**R5, no label.** Rule: 'per size: each of the eight networks at its own threshold and at the threshold from the 140 real training eyes. Stands apart from random curves with no label at that size if the lowest of this project's four lies 0.010 or more above the highest of the curves' four in both readings. The wider network minus the small one, start by start for this project's four (t = 3.182): scores higher / lower with no label if |m| >= 0.010 and the interval excludes zero in both readings; otherwise 'no change with size shown with no label'.'
- Small network: the lowest of this project's four minus the highest of the curves' four is +0.2623 at their own thresholds and +0.2374 at the thresholds from the training eyes: **stands apart from random curves with no label at that size**. Wider network: +0.2822 and +0.2605: **stands apart from random curves with no label at that size**. (This project's eight networks score 0.8663 to 0.8740, the curves' eight 0.5604 to 0.6306; Table 5.) (five labels, OCTA-500 validation part, large-vessel label, 0.12 and 0.47 million parameters, read here with no label; the same recipe at both sizes, 2,000 steps on 87 pictures, not tuned to the size.)
- Wider minus small, this project's four starts: +0.0012 (half width 0.0024) at their own thresholds, +0.0005 (half width 0.0052) at the thresholds from the training eyes: **no change with size shown with no label**. The rule names no number to stand beside this word; by its own conditions (0.010 or more and an interval that excludes zero, in both readings) a change of 0.010 would have been caught, the half widths being 0.0024 and 0.0052. (the same recipe at both sizes, 2,000 steps on 87 pictures, not tuned to the size.)

**R6, is training from scratch trained out at 0.002?** Read in section 6: not at either size (E +0.0176 and +0.0243; the line is 0.005). At 0.0003 the rule forms no word: the arm is not trained out there (end loss 0.64 to 0.83 for the small network, 0.37 to 0.47 for the wider, where the pre-trained arms end at 0.18 to 0.24 and 0.18 to 0.23).

**What two initialisations of the from-scratch arm lie apart** (printed; no rule gives it a word; Table 6). `scratch` minus `scratch_b`, root mean square over the draws: at 0.002 0.0084 for the small network and 0.0116 for the wider (six draws; single draws up to 0.0156 and 0.0182); at 0.0003 0.0072 and 0.0035 (three draws). Two seeds of one pre-training lie 0.0007 to 0.0051 apart after labels (root mean square, by set, size and rate; sixteen cases).

## 8. A description: what I would add (not a reading)

Everything in this section is a description. Points marked **(printed)** are numbers that the addendum said would be printed beside a word; points marked **(after the numbers)** were chosen by me after the numbers of this experiment were seen, and weigh less for that. None of them makes or unmakes a word of sections 6 and 7. No number is formed across sizes or rates other than those the rules name: where two sizes are held together, their numbers stand side by side.

1. **(after the numbers) How near the word of Q1 lies to its two neighbours.** Three lines decide the word of R2, and DD lies close to each. The floor: m = +0.0113 is 0.010 or more by 0.0013 (without one validation eye +0.0103 to +0.0127); under it the word would be 'no change of the gain shown'. Zero: the lower end of the interval is +0.0030 (without one eye +0.0025 to +0.0038). The replacement: E(wider) - E(small) = +0.0067 against the line 0.0057 (without one eye the smallest margin is 0.0005, without 10447: +0.0057 against 0.0052); at each run's best threshold it is under the line, and the word there is 'worth more with the wider network'. The rule's own marks say this as far as they go: not THIN, one OTHER WORD AT EACH RUN'S BEST THRESHOLD. I would not lean on the difference between this word and either neighbour: a tenth of a point of Dice separates them.
2. **(printed; the intervals of the last two are after the numbers) The three new draws, and one initialisation alone.** On draws 3 to 5, the labelled images that no experiment had used, DD is +0.0076 with a half width of 0.0263 (+0.0186, -0.0025, +0.0066); on draws 0 to 2 it is +0.0151 with 0.0033. The six-draw word rests on six draws; the three new ones alone would not have shown a change. With one initialisation of the from-scratch arm alone, as the four earlier experiments had it, the interval of DD includes zero: `scratch` +0.0120 (-0.0008 to +0.0248), `scratch_b` +0.0107 (-0.0005 to +0.0219). The second initialisation is what made the interval of DD exclude zero.
3. **(after the numbers) Where the change of the gain sits: in the from-scratch arm.** Side by side, per draw (Table 1): after 600 steps at 0.002 the four project starts end at 0.8948 to 0.9025 for the small network and at 0.8985 to 0.9053 for the wider; training from scratch ends at 0.8664 to 0.8823 (small) and at 0.8600 to 0.8718 (wider); with 1,200 steps it ends at 0.8907 to 0.8988 (small) and at 0.8864 to 0.8971 (wider; three draws). The pre-trained arms of the two sizes end in ranges that overlap, the wider a little higher; training from scratch after 600 steps ends in a lower range for the wider network (draw by draw: Table 1), and twice the steps move it more (R6). That is what the word of R2 says in the rule's terms, and it is why I would read the larger gain at the wider size as a statement about 600 steps before I read it as a statement about the size.
4. **(after the numbers) Against training from scratch with twice the steps** the lead of the four starts (which had 600 steps) is G2 = +0.0035 for the small network (+0.0040, +0.0023, +0.0041) and +0.0119 for the wider (+0.0167, +0.0071, +0.0119). The rule asks only whether G2 is under 0.010 and gives it no interval. Over the three draws, with t = 4.303, the intervals would be +0.0010 to +0.0059 (small) and -0.0001 to +0.0239 (wider). So for the small network the gain closes, as the four earlier experiments read it by their rule (a saving of training time). For the wider network the word stays 'gain' because G2 is 0.0019 above the line, on three draws that spread from +0.0071 to +0.0167: whether a gain is left for the wider network once training from scratch is trained out is NOT settled here. Four times the steps were not run, and no pre-trained arm was given twice the steps.
5. **(printed, with its sentence; item 7 of section 9 below) At 0.0003, AGAINST A FROM-SCRATCH ARM THAT IS NOT TRAINED OUT AT 0.0003.** No word is formed. The four project starts minus training from scratch: +0.0256 (half width 0.0177) for the small network, +0.0176 (half width 0.0127) for the wider; the curves' four: +0.0080 (half width 0.0157) and +0.0007 (half width 0.0094); three draws each. DD at 0.0003 is -0.0079 (half width 0.0138): its interval includes zero and its sign is the other way round from 0.002. At that rate it is the wider network whose from-scratch arm has got further (end loss 0.37 to 0.47 against 0.64 to 0.83 for the small). So at 0.002 the larger gain is at the size whose from-scratch arm twice the steps move more (the wider), and at 0.0003 at the size whose from-scratch arm ends at the higher loss (the small). That fits point 3; it is a description of two rates side by side, the interval at 0.0003 includes zero, and it proves nothing.
6. **(after the numbers) Q2: what five labels leave of the difference between the kinds.** With no label the networks that saw this project's pictures score 0.8663 or more and those that saw random curves 0.6306 or less (Table 5). After five labels at 0.002 the two kinds end +0.0017 (small) and +0.0026 (wider) apart: under the floor, and so not read; at each run's best threshold the same differences are +0.0035 and +0.0043, still under it. The curves' gain over the same from-scratch runs at 0.002 is +0.0194 beside this project's +0.0210 on the same three draws (small), and +0.0335 beside +0.0361 (wider): at that rate pictures of random curves give most of what this project's pictures give, at both sizes, as the earlier experiments found for the small one. At 0.0003 this project's pictures keep a lead of +0.0175 and +0.0169, in every one of the four pairings of sets, with both seeds and on every draw of the labelled images; E27c had read +0.0136 to +0.0194 there with one draw of each set. The second draw of the curves (all new pictures) lies within 0.0020 of the first after labels, and this project's second draw within 0.0026 of its first (Table 3, w_C and w_P). The kinds differ in more than anatomy: 87 pictures against 270, and the label rule.
7. **(after the numbers) The from-scratch arm is the noisy one.** Two initialisations of training from scratch lie about a point apart at 0.002 (0.0084 and 0.0116), as much as the floor and as DD itself; two seeds of a pre-training lie 0.0007 to 0.0051 apart. By these numbers a comparison with training from scratch would gain more from a further initialisation of scratch per draw than from a further seed of the start; the four earlier experiments had one initialisation per draw.
8. **(printed) Thresholds.** The harness's rule (of the thresholds within 0.002 of the best on the five trained images, the one nearest 0.5) costs a run 0.0000 to 0.0069 of Dice against the best of the 103 kept thresholds on the validation eyes, 0.0017 on average (by arm, size and rate 0.0006 to 0.0040 on average: Table 7). The wider grid chooses the same threshold as the harness's grid in every cell. Taking the threshold rule out (each run at its best threshold, a bound and no reading) changes one word, that of Q1, which is its mark; it changes no other word of R1 to R6.
9. **(after the numbers) What I would do next, if this line of 2D tests is continued at all.** The one thing this experiment leaves open that a small run could close is point 4: a from-scratch arm and a pre-trained arm with two and four times the steps, both sizes, six draws, two initialisations, with the rule for 'trained out' fixed first. It would say whether the wider network keeps a gain or only saves steps. The addendum (decision D24, point 1) leaves what follows to a new experiment; I would weigh it against the owner's steer towards 3D tasks before spending the machine on it: on this 2D task five labels and 1,200 steps already bring training from scratch to within 0.35 of a point (small) and 1.2 points (wider) of this project's pre-trained arms, so little is left to be decided here.

## 9. The items of `FOR_THE_FINAL_COMPARISON.md` that the addendum (section 8) says it has to meet

- **Item 7** (the kinds at both rates, with 'it depends on the rate'; a gain gets its word at 0.002 only; at 0.0003 it is printed against an arm that is not trained out, with that sentence). MET for the kinds: R4 is read at 0.002 and at 0.0003 and gives 'it depends on the rate' at both sizes, with both numbers. MET for the gain as the addendum says, as a description and not as a reading: the words of R1 and R2 are formed at 0.002 only; at 0.0003 DD and the gains are printed with the sentence (section 8, point 5). One gap in the build's tables: the table maker prints DD at 0.0003 and not the gain of each size at 0.0003; the second computation gives both (Table 1). Also of item 7: the range without one validation eye stands beside the words (Tables 2 and 3), every start has two trainings, and per-draw values and both threshold grids are given (the two grids choose the same threshold in every cell).
- **Item 10** (a null set for each kind; U never alone; the floor from differences inside a kind). MET: each kind has two draws (U and N; C1 and C2), U stands nowhere alone, and condition (2) of R4 holds the differences across the kinds against those inside a kind. NOT MET, as the addendum says: 'better three' (one second draw per kind, and of two different kinds of re-draw: N keeps eyes and trees, C2 is all new pictures); the earlier set of other eyes does not stand beside U at the wider size.
- **Items 12 and 13** (two initialisations of scratch on every draw, the difference read against its spread over draws; 'no difference shown'; counts at every threshold; scratch tested for being trained out at the rate at which a gain is read). MET: `scratch` and `scratch_b` on all six draws at 0.002 and on three at 0.0003, at both sizes, and every difference to scratch is read against its spread over the draws (and Table 6 gives what the two lie apart); every 'otherwise' is worded 'no ... shown'; the pixels marked, labelled and both are kept at 103 thresholds for each of the ten validation eyes and the five trained images of every cell, and give the record's Dice again; R6 tests the from-scratch arm at 0.002 and finds it NOT trained out at either size, so every gain carries the sentence. Giarratano is not used, so the parts of item 13 that speak of it do not apply.
- **Items 15 and 16** (the resolution beside every 'no difference shown'; two seeds for every start, the same for all sets and both sizes; a mean over draws against the standard error of that mean, one set against one set; one finding, not several; the table maker's SHA-256; scheduling weights untouched). MET: 0.0100 stands beside each 'no difference shown' of R3 and R4 and beside D(wider) - D(small); every start has the seeds 0 and 1 at both sizes; R4 gives each set one number and reads means over draws against intervals with the draw as the unit; the four starts against the same from-scratch runs are one finding and the curves' gain is printed as no second one; `results.json` and `results.md` carry the table maker's SHA-256; the queue's log says twice 'the weight of the queue's scheduling group is left as it is'. NOT MET in one place, by the rule itself: R5's 'no change with size shown with no label' has no resolution beside it in the rule or the tables (section 7 gives the half widths and what follows from the rule's conditions).
- **Item 18** (added to the list for this experiment): it reads the ten validation eyes a fifth time and uses three new draws of the labelled images; its numbers are validation-part numbers of prototype pictures and are quoted in no README. Held: nothing here goes into a README, and the final comparison has to say that its network, rate and number of labels were chosen in view of this validation part.

## 10. What the experiment cannot say

From the addendum's section 9, with what this run adds:

- **Networks of the size the field uses, depth, another architecture.** One step in width, four times the parameters, of one small U-Net. The word of Q1 is not 'no change shown', but it is not 'worth more' either: 'small networks only' still stands as a limit of the four earlier experiments.
- **Capillaries.** The one clean validation part asks for large vessels.
- **One label or twenty; Giarratano or ROSE-1; the earlier simulator.** One test, five labels.
- **Whether the small network's pre-training recipe suits the wider one.** Nothing is tuned (2,000 steps on 87 or 270 pictures at both sizes).
- **A gain at 0.0003** (described only), **or training from scratch with four times the steps.** At 0.002 the from-scratch arm is not trained out at either size, so no gain here is a gain over a finished from-scratch arm.
- **The scatter between draws of a set.** One second draw per kind, of two different kinds of re-draw; and the kinds differ in the number of pictures and the label rule as well as in anatomy.
- **More than ten validation eyes give**, of a provisional copy with about a fifth diseased eyes, seen four times before; draws 0 to 2 are known cells for the small network; the six draws share four eyes; five labelled images per draw.
- **What the final pictures will do.** The comparison of kinds and the no-label readings are of prototype sets.
- **Anything about time.** A wider cell took 2.6 times as long as a small one here (the addendum planned 2.3) and no arm is matched for it.
- **Anything on a test part.** Nothing was scored there. Whatever this shows is to be confirmed once, on the test parts, with rules fixed first; and it was designed after four experiments on the same ten validation eyes were seen.
- **Anything about 3D tasks.** Every picture here is a 2D en face projection and every label a 2D drawing by a person.

## 11. What was changed after a number of this experiment was seen

- **The rules: nothing.** The addendum is the file that was fixed at 19:07 UTC, read-only since, before the first training (19:09:51 UTC); its SHA-256 is in every one of the 190 records. In the queue no run was repeated, no start, seed, draw, rate, rule or cell exchanged or added, no block run out of its order, and no job failed or was run again.
- **The code that makes a number of a run: nothing.** All 190 records carry one set of code hashes, and they are the hashes of the files as they lie now and as they were listed before the gate.
- **The table maker: nothing.** `code/lg_tables.py` is the file of 18:36:53 UTC (SHA-256 `eaae0ac0...`), written before the first training. It was called after every block, so its one-line word for Q1 stood in `logs/tables.log` from 21:56 UTC on ('worth more with the wider network' after the blocks A5 and L5, on three draws; the replaced word from the block A5b on, on six). The queue ran on by itself in the order and with the cut rule of the addendum; no job, rule or file was changed between those lines (the addendum's hash and the code hashes are the same in every record).
- **Written during the queue by the stage that started it:** `build/lg_progress.py` (19:11 to 19:21 UTC), which prints the state of the queue and reads no score; it lies beside `code/` and is not among the hashed files.
- **By this stage, before any score was seen:** `an_records.py` and the first form of `an_second.py`. I had read the lines of `logs/tables.log` with the table maker's word for Q1 after each block (words, no number) while confirming that the queue had ended; the second computation was written from the addendum after that and before the table maker was read.
- **By this stage, after the numbers were seen:** (1) `an_compare.py`, written once both outputs existed, and after its first run changed to hold the end loss against the record's own number and to cover more of the table maker's output; (2) three additions to `an_second.py` (the fields of a cell that the table maker passes through; the numbers of every rule under the twelve other readings): all 6,268 values that the first form wrote are unchanged in the output of the final form; (3) the corrected copy of the table maker (the marks of R6); (4) `an_answer.py` and every sentence of this answer; the descriptions of section 8 say which of them the addendum had named. The intervals in section 8 for G2 and for one initialisation alone are mine and after the numbers.
- **Trained by this stage, after the numbers were seen:** ONE cell again, the one that had another PyTorch process beside it (section 3), in a copy of the code and into this stage's own folder; it came out as the build's record. No cell was added to the experiment, and no other cell was trained again.
- **Not changed, but a reader should know:** the undeclared choices of the table maker listed in section 4.

## 12. For the owner, in plain words

**Does a network of four times the size gain more, less or the same from pre-training on simulated pictures?** With the same amount of training on five real labelled images (600 steps), more: the wider network ended 3.6 points of Dice above training from scratch, the small one 2.4 points, a difference of 1.1 points (0.3 to 2.0 over six choices of the five images; a point is 0.01 of Dice). But the rule that was fixed beforehand does not let that be called 'worth more', and the numbers show its reason. Training from scratch was not finished after 600 steps at either size, and less so for the wider network: with twice the steps it improved by 2.4 points (wider) and 1.8 points (small). That difference is more than half of the 1.1 points, so the rule's word is: the gain changes with the size, and so does what twice the steps give training from scratch, and the two are not told apart. In other words, the experiment cannot say whether simulated pre-training is worth more to a bigger network, or whether a bigger network simply takes longer to train from scratch and the pre-training saves it more of that time. Against training from scratch with twice the steps, the small network's lead shrinks to 0.35 of a point (by the rule: a gain that twice the steps close, which is what the four earlier experiments found), and the wider network keeps 1.2 points, which is barely over the one-point line on three choices of images. Whether anything is left for the wider network after still longer training was not run.

**Does it matter whether the pictures were this project's eyes or random curves?** It depends on the learning rate, in the same way at both sizes. At the higher rate (0.002) no difference is shown: 0.2 and 0.3 of a point, where the experiment would have caught one point. At the lower rate (0.0003) the networks that had seen this project's eyes end 1.8 points (small) and 1.7 points (wider) above those that had seen random curves, with both training seeds and both draws of each kind of picture. Before any real label the two kinds are far apart: 0.87 against 0.56 to 0.63. So this project's pictures do teach a network what large vessels look like and random curves do not; five real labels at the higher rate erase nearly all of that lead, and at the lower rate under two points of it are left. Making the network four times larger changed none of this.

**This is a 2D test, and it says nothing about 3D tasks.** Every picture is a flat en face projection of a 3 mm scan, every label a drawing of the large vessels that a person made, and the score is taken on ten validation eyes of a provisional copy of OCTA-500. On this test real labels go a long way: five labelled images take training from scratch to a Dice of 0.86 to 0.90, and the whole gain at stake is 1.9 to 3.9 points. That is why the room for a gain is small here, at either size. It is no evidence for or against the expectation that simulated data are worth most where the truth is hard for people to label, as in 3D: nothing in E35 touches a volume, a voxel label or depth, and I would not carry any of its numbers over. What I would carry over is a way of working, not a number: a comparison with training from scratch has to say how long the from-scratch arm was trained, and give it more than one initialisation, or a saving of training time is read as a gain.

**How far to trust it.** Validation part only; ten eyes that four experiments had already looked at; five labels; two sizes of one small network; prototype pictures; rules written after the earlier numbers were known. The tables were computed twice with separate code and agree (wrong marks of the table maker beside one rule are corrected and touch no word), and the one cell that I trained again came out to the last digit. The word of Q1 lies within about a tenth of a point of both of its neighbours. This stage and, as far as their logs show, the earlier ones were done by AI models, and the independent check of this stage has not been made.
