# E35, the judge's design: the few-label test with a wider network

Judge stage, 4 December 2026, 17:26 to 17:55 UTC. Folder: `octa/eval/e35_design/judge`. Paths that start with `octa/` lie under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/`. A point is 0.01 of Dice.
Nothing was trained for this text. Read: both designs in full, the scout's facts, `FOR_THE_FINAL_COMPARISON.md` (items 1 to 17),
`train.py`, `models.py`, the cell of E27d (`fd_core.py`, `fd_plan.py`, `fd_guards.py`), the draw rule of `datasets.py`, the seed of
`make_null_set.py`, the plan blocks of the addenda of E27c and E27d, the validation-part records of E27d, and lines of the answers
of E27c and E27d. Not opened: any file of a test part, `eval/runs`, `eval/results*`; `check_protocol.py` was not run. My own
checks are in section 8 and in this folder (`recompute.py`, `chance_of_a_false_word.py`, `starts.py`, `forward_time.py`).

It was written knowing the validation numbers of E27, E27b, E27c and E27d: a further look at ten validation eyes that four
experiments have looked at, not a replication. What is new and what is a record made again is said in 4.6.

## 0. In short

- **Verdict: run it now, in the six-hour size written here.** A result can change three things that have to be fixed before the
  final comparison and that do not hang on which prototype rendered the pictures (section 1).
- **One wider network: widths 32, 64, 128 (471,617 parameters, 3.99 times)**, the small network beside it in every cell. Not
  nine times: at nine times six hours hold the gain alone, and the part of the picture that concerns the owner's question (do
  the project's eyes matter, or any curve-like picture) would not be asked at all.
- **One test** (OCTA-500 3 mm, validation part), **five labels**, two questions:
  Q1, the gain over training from scratch at 0.002, on **six** draws of the labelled images, with an interval;
  Q2, this project's pictures against random curves, each kind with its second draw, at **both rates** (0.002 and 0.0003).
- 174 trainings (11 pre-trainings, 163 on real labels), 321 planned minutes of a budget of 360; 6 to 10 hours by the clock.
- **Twelve hours add** the nine-times network for Q1 at five labels (six draws) and twenty labels at four times (section 5).
  My advice: fix the six hours now and decide the second six as a new experiment when the first are read.

## 1. Should a larger-network experiment be run now? What each outcome would change

The sets that exist were rendered by prototypes; the project's own data set command with the instrument model is weeks away,
and the final comparison is run once, with that. So the test of 'run now' is whether a result changes something that must be
fixed BEFORE that comparison and that does not depend on the final pictures. Three things do:

1. **Which network the final comparison is planned with.** Its rules and claims are fixed in writing first, and its test parts
   'can confirm directions, not resolve a point'. Whether size changes the few-label gain is mostly a fact about the
   from-scratch arm and about pre-training on any curve-like picture (random curves give most of the gain), not about this
   renderer. It can be asked now and the answer keeps.
2. **Whether 'this project's pictures end above random curves at the low rate' survives a second draw of each kind.** E27c
   read it (five labels, 0.0003: +0.0136 to +0.0194 in all four pairings; nothing at 0.002) with ONE draw of each set, so no
   ranking was stated. The curves have never had a second draw. This decides whether the final comparison has such a claim to
   confirm and at which rate it must be fixed (item 7). The small network's half of this costs about 35 minutes.
3. **The words 'one small network' beside every sentence of a README.**

What will NOT keep: the numbers of the comparison of kinds and of the readings with no label. The final pictures are other
pictures; those two are asked again with them. E35 says how they move with size for the prototypes, no more.

| outcome | what may be said | the final comparison | the next experiment |
|---|---|---|---|
| Q1 **worth less with the wider network** | the small network inflated the gain: a README names the network beside every few-label gain; if the wider network's own gain is 'not shown', 'pre-training helps with few labels' is limited to the small one | both sizes are in its plan and the wider network's gain is the claim to confirm (a wider cell costs 2.3 times, a pre-training 2.6 times) | the nine-times step at five labels (section 5), to see whether it goes on falling |
| Q1 **worth more** | the few-label tables understate the gain for a network of half a million parameters | run with the wider network (or both) | the nine-times step |
| Q1 **no change of the gain shown** (with its interval) | the tables stand for 0.12 and 0.47 million parameters to within that interval | the small network carries it (more seeds and draws for the same hours), one block at the wider size | a nine-times step is the only thing left to ask about size |
| Q1 **not told apart** (rule R6) | nothing about the gain: what more steps give training from scratch differs between the sizes | scratch gets more steps there, or the sentence | training from scratch with more steps at both sizes, before anything else |
| Q2, small network, 0.0003: **the kinds differ** | E27c's reading holds against a second draw of each kind: at the low rate a network pre-trained on this project's pictures ends above one pre-trained on random curves after five labels (validation part, large vessels) | a claim to confirm, with a null set per kind; the rate is fixed beforehand | the same with the final pictures |
| Q2, small network, 0.0003: **no difference shown** | E27c's reading was one draw of the curves: no README says this project's pictures are a better start than random curves after labels at either rate | random curves stay the yardstick of every gain | none from this |
| Q2, wider network: **the same word as the small one** | size (four times) does not change the picture of the kinds | the comparison of kinds can be carried by the small network | none from this |
| Q2, wider network: **the kinds differ at 0.002 too** | the first sign after labels, at equal fast rate, that the eyes matter to a network with more room | the wider network is in the plan for the comparison of kinds | nine times, both kinds |
| Q2, wider network: **no difference shown where the small one has one** | the advantage at the low rate shrinks with size; a README limits it to the small network | both sizes | nine times, both kinds |
| no label: **stands apart at the wider size** / the wider network scores lower | the no-label claim (against random curves) holds at both sizes / the no-label number names its network, and the recipe (2,000 steps on 87 pictures) is suspect for a wider network | the no-label row is given per size | the pre-training recipe, on training-side data |
| the gate ends the queue (section 4.8) | the wider network does not train from scratch, or not on the simulated set, with the small network's numbers | not planned with it until a rate is fixed on training-side data | that rate |

No row is empty, so: run. Against it stand a step of only four times, a test that asks for large vessels only, and a fifth
look at the same ten eyes; they limit what a row is worth, they do not empty it.

## 2. The attack on the two designs

Checked for both: no test part can be reached through what they describe (the guard unchanged, pre-trainings not through
`experiments.simulated`); neither picks an arm, a rate or a threshold by a validation score; both count gains of several
starts against the same from-scratch runs as one finding; both leave out the earlier simulator for a sound reason (no second
draw of it can be made).

**Design A (nine times; six hours: the gain alone).**
1. **Six hours ask nothing about which pictures.** Q2 comes only with twelve hours. The four experiments' own finding is that
   the gain is not shown to be this project's eyes'; a six-hour result says nothing to that.
2. **The gate comes after 84 minutes.** The four pre-trainings run before the first wide from-scratch cell, and the only stop
   is a loss that is not finite. A wide network that trains badly but finitely (a ceiling, as from scratch on ROSE-1 deep)
   spends the whole budget, and 'worth less' is then the recipe's doing.
3. **One label is not resolved, and it takes a fifth of the budget.** Recomputed from E27d's records: the gain's SD over the
   draws at one label is 0.0110; the half width for the difference of two gains is 0.018 to 0.025 with four draws and 0.027 to
   0.039 with three, against a gain of 0.030. The margin of 5 % makes three draws likely (block A1b is the first cut).
   Twenty labels, where three draws resolve a change of the gain to under half a point, are left out.
4. **R6 (a) cannot fail where it matters.** 'The end loss of the large from-scratch run is at most 0.05 above the small one's':
   a wider network has the lower loss on the same windows, and with a cosine that ends at 1 % of the rate every run is flat at
   its end. Only more steps can say 'trained out' (design B says this).
5. **R2 (3) is not a second witness.** 'Each of the four starts by itself has that sign': the four share the from-scratch runs
   at both sizes.
6. **R4's interval is too narrow when the kinds scatter unequally.** 2.15 x root(N_P^2 + N_C^2) takes two degrees of freedom;
   with the curves three times as scattered as the project's set (the design's own guess is three times or more) it is 1.2,
   and the factor about 4.2.
7. The record that serves the small curve starts with no label is not named. It must be the development record in
   `eval/runs_dev`; the record of that tag in `eval/runs` holds test-part scores (the slip of item 11 was this).
8. Budget: 343 of 360 planned on times from a shared machine; E27d's jobs ran 15 % over their planned seconds (planned 32, 38,
   62 s; medians 38, 44, 69 s) and its queue took 232.5 minutes of clock for 136.7 of jobs (1.70). The design says the clock
   runs longer and gives no number.
9. Items: 7 not met for a gain (said); 10 in its least form, and the earlier set does not stand beside U (said).

**Design B (four times; both kinds; one rate).**
1. **Q2 is asked only where nothing is known to be, and not where something was read.** One rate, 0.002: there the small
   network shows +0.0015 between the kinds at five labels (E27d's records and E27c's tables). At 0.0003 it shows +0.0165. A
   comparison of two kinds has no from-scratch arm in it, so the reason for leaving 0.0003 out (scratch is not trained out
   there) does not touch Q2.
2. **Three draws for Q1, and the word by 'two standard errors'.** With two degrees of freedom that is no 95 % interval (the
   design says so and forms the word by it all the same). Simulated (`chance_of_a_false_word.py`): a false 'larger' or
   'smaller' in 0.6 to 3.8 % of cases at five labels, 7 to 13 % at one label; a true change of 1.5 points is found in 74 to
   89 % of cases, against 87 to 97 % for six draws with a 95 % interval and under 0.5 % false.
3. **The reading that Q1 resolves best is the first to be cut.** Twenty labels 'fit by one minute' (359 of 360).
4. **The twenty-label block pools records of another addendum** (E27d's stand in for the small network's cells), which the
   cell refuses and the earlier addenda forbid; those records hold no counts per threshold.
5. **No stop rule for the wider network at all**, and eight pre-trainings (81 minutes) before its first cell.
6. 'Trained out' also passes where twice the steps add less than twice the spread of the initialisations: a from-scratch arm
   that scatters widely would be called trained out.
7. Draws 3 to 5 are said to need 'the guard's list of draws widened'. The guard has no rule on draws; it is one check of the
   cell (`fd_core._check_numbers`: `set(plan["draws"]) <= set(range(ex.DRAWS))`). Design A has this right.
8. On draws 0 to 2 at 0.002 every small-network number but the new curve set and the new initialisations is a record made
   again; no labelled image is new.
9. 'Grows with size' (twelve hours) is formed from two means without an interval, the nine-times one on three draws.
10. Items: 7 not met at all; 10 in its least form (said).

**Both:** the two kinds differ in more than anatomy (87 pictures against 270, another label rule), and the project's second
draw keeps eyes and trees where the curves' is all new pictures. For the small network E27d answers the second in part: the
earlier set of OTHER eyes lies within 0.0025 of U and of the null set after labels in all six cells.

## 3. What I took and what I threw out

**From A:** six draws of the labelled images (draws 3 to 5 by the harness's rule) and 95 % intervals with the draw as the
unit; two initialisations of the from-scratch arm, the second an untrained network handed in as a file so that the windows
stay; the rule that Q1's word falls where what more steps give differs between the sizes; both rates for the kinds (its block
S5, moved from the twelve hours into the core); the planted cell that must be E27d's record; counts at every threshold on a
fine grid; the no-label reading with a threshold from the 140 real training eyes; the table of what follows from each
outcome; one order whose first part is the six hours; the marks (wider grid, each run's best threshold, THIN, NEAR).
**From B:** the four-times network as the size whose replicates fit six hours with both kinds; nine times as a further size
only with more hours; the kinds read one set against one set (four differences across against two inside); 'trained out' by
more steps alone, and the gain read against scratch with twice the steps as well; the small network's U seed 0 made again as
a test of the pre-training route; the development record for the small curve starts; the chance of the kinds' rule computed.
**Thrown out:** A's nine times in six hours, its one-label blocks, R6 (a), R2 (3), R4's factor, pre-trainings before a gate.
B's single rate, its three draws and two standard errors, three initialisations (two serve item 13), one and twenty labels in
the core, the pooled twenty-label block, its second way of being 'trained out', 'grows with size' without an interval.
**Added by me:** a gate before any pre-training with stop rules on training losses; a test that the untrained-file route is
the harness's own from-scratch training; the gain at 0.0003 as a description with its sentence; what is new and what is a
record made again.

## 4. The design (six hours)

### 4.1 The questions

- **Q1.** *After five real labels the gain of a network pre-trained on this project's set over the same network trained from
  scratch, both at 0.002, is the same for the wider network as for the small one.* Contradicted by rule R2.
- **Q2.** *After five real labels a network pre-trained on this project's pictures ends where one pre-trained on random
  curves ends, for the small network and for the wider one.* Contradicted, per size, by rule R4, at each rate.
- By-products with rules of their own and no extra training: two draws of one set after labels, per kind and size (R3); the
  reading with no label at both sizes (R5); whether training from scratch is trained out at 0.002 (R6); what two
  initialisations of the from-scratch arm lie apart.

### 4.2 The network

`models.SmallUNet((32, 64, 128))`, 471,617 parameters, name `unet_w32`, added in the experiment's process
(`models.NETWORKS["unet_w32"] = lambda: models.SmallUNet((32, 64, 128))`, with a check of the parameter count); the harness's
file is not touched. The small network (`unet`, 118,305) runs in every cell beside it under the same text and code. One
thread, one process at a time.

### 4.3 The test and the guard

OCTA-500 3 mm (`octa500_3m`), Dice against the large-vessel strokes, scored on the validation eyes 10441 to 10450, all ten in
their order and nothing else. `fd_guards.py` of the first test unchanged (same SHA-256), installed in every process that
loads PyTorch. No test part is opened, listed or scored; no record of `eval/runs` and no `eval/results*` is opened; no ROSE
image is loaded; no network that saw a real label is written to disk.

### 4.4 Sets, starts and the pre-trainings to make

| set | kind | folder | pictures |
|---|---|---|---|
| U | this project | `octa/macula/transfer_by_trees/build/sets/U/g1lumen_units_inner` | 87 + 9 |
| N | this project, the null set (same eyes and trees; bed, added traits and noise drawn again) | `octa/macula/transfer_by_trees/verify/work/null2/sets/U/g1lumen_units_inner` | 87 + 9 |
| C1 | random curves, seed 20261203 | `octa/eval/simsets/null_curves` | 270 + 30 |
| C2 | random curves, second draw: `make_null_set.make(<E35>/sets/null_curves_b, 300, seed=20261204)` | to be made first, about 3 minutes, no PyTorch | 270 + 30 |

Label policy `large` for all. Picture i of the curves comes from a generator seeded with [seed, i], so C2 shares no picture
with C1; the builder checks it by hashes. Seeds of the pre-training: **0 and 1 for every set at both sizes**. Eight starts per
size: `U_s0, U_s1, N_s0, N_s1, C1_s0, C1_s1, C2_s0, C2_s1`.

Small network, saved and used by SHA-256 (all six are the files their addenda name; checked now):

| start | file | SHA-256 | record for the reading with no label | threshold |
|---|---|---|---|---|
| U_s0 | `octa/macula/transfer_by_trees/build/weights/tbt__tbt_U_g1lumen_units_inner__octa500_3m__unet__s0.pt` | `930f7e7f…30d01c` | the record of the same name in `…/build/runs/` (`tree_builder`) | 0.1 |
| U_s1 | the same with `s1` | `7e0a5730…a94709` | as above | 0.1 |
| N_s0 | `octa/macula/transfer_by_trees/verify/work/trainings/null2_octa500_3m_s0.pt` | `cf062420…35bf5b` | `null2_octa500_3m_s0.json` beside it (`tree_check`) | 0.2 |
| N_s1 | the same with `s1` | `918e8beb…0e5080` | as above | 0.2 |
| C1_s0 | `octa/eval/weights/nullcurves__octa500_3m__unet__s0.pt` | `c9d013eb…acf951` | `octa/eval/runs_dev/dev__sim__nullcurves__octa500_3m__unet__s0.json` (`harness_dev`); NEVER the record of that tag in `eval/runs` | 0.45 |
| C1_s1 | the same with `s1` | `7a794b8c…73e627` | the same with `s1` | 0.45 |

The full hashes are in `judge/starts.txt` and in the plan blocks of `octa/eval/draws/build/addendum.md` (U, N) and
`octa/eval/few_equal/build/addendum.md` (C1); the builder copies them from there. Their seed 2 is not used.

**To make** (the harness's recipe unchanged: 2,000 steps, peak 0.002, batch 4, windows of 96 px, the first nine tenths of the
sorted pictures to train on and the last tenth for the threshold, the pre-training's seed, one thread): the wider network on
all four sets with seeds 0 and 1 (8), the small network on C2 with seeds 0 and 1 (2). Route: the harness's
`train.run_and_score` with `train.save_record` replaced for the call and `save_weights` in the experiment's folder, as the tree
builder's `tt_core.train_one` does it (inside `fd_core.harness_call`); never `experiments.simulated` (it opens the records of
its tag in `eval/runs`). The threshold comes from the set's own threshold pictures; the pictures scored at the end are the
ten validation eyes through the guard and no others (the 140 training eyes are read in block Z). Records and networks lie
under `<E35>`, the builder's folder; these networks have seen simulated pictures only.

### 4.5 Training from scratch

Two initialisations for every draw of the labelled images, per size:
- `scratch`: the harness's own under the seed 100 + draw (for the small network on draws 0 to 2 the earlier experiments' run);
- `scratch_b`: an untrained network of that size built under the seed 7000 + draw (`train.set_seed`, `models.build`, the state
  dict saved), its SHA-256 in the plan block, handed in as a start at the variant's rate. It has seen no picture; the windows
  stay those of the seed 100 + draw. (Checked in `train.py`: windows and augmentations come from a generator that `fit` makes
  from the seed alone, so every arm and both sizes of a draw see the same windows.)

### 4.6 Labels, draws, rates, steps; what is new

**k = 5 and no other.** Draws of the labelled images 0 to 5 by `datasets.few_label_draw("octa500_3m", 5, d)`, listed by
identifier in the plan block (computed from `eval/splits.json` alone, `judge/recompute.json`; my copy of the rule gives draws
0 to 2 as the splits file has them; all lie in the training part):

| draw | eyes |
|---|---|
| 0 | 10304, 10314, 10360, 10375, 10405 |
| 1 | 10301, 10313, 10357, 10395, 10435 |
| 2 | 10348, 10353, 10370, 10390, 10405 |
| 3 | 10314, 10357, 10363, 10382, 10431 |
| 4 | 10400, 10407, 10409, 10416, 10440 |
| 5 | 10306, 10353, 10384, 10421, 10434 |

Four eyes stand in two draws (26 different of 30): the six draws are not quite independent, and the tables say so.

| variant | rate, every arm | steps | who |
|---|---|---|---|
| `fast` | 0.002 | 600 | every arm |
| `slow` | 0.0003 | 600 | every arm |
| `fastlong` | 0.002 | 1,200 (the harness's schedule over 1,200 steps) | `scratch` only |

Batch 4, windows of 64 px, AdamW, warm-up and cosine as the harness has them, seed 100 + draw, threshold by the harness's rule
on the five trained images.

**New, and made again.** For the small network on draws 0 to 2 these cells are trainings that E27c or E27d hold and must come
out to the last digit: `scratch` (fast, slow), `U_s0, U_s1, N_s0, N_s1` (fast, slow), `C1_s0, C1_s1` (fast, slow). They are
made again under this addendum (records of two addenda are not pooled) and each is compared with the earlier record when it
is written (per-image Dice, the loss of every step); a difference ends the queue. New for the small network: the second curve
set, `scratch_b`, twice the steps, draws 3 to 5, the counts per threshold. Everything of the wider network is new. So Q2 for
the small network is three known set means against one new one: a test of the curves' second draw.

### 4.7 Blocks, order, minutes

Planned seconds per job (one process, one thread, nice 5): small cell 46 (E27d's median), with twice the steps 80, small
pre-training 240; wider cell 108, with twice the steps 205, wider pre-training 630. The wider figures are the scout's means
(0.150 s a step at 64 px, 0.285 s at 96 px), a scoring time from my own measurement (0.223 s for one whole picture against
0.071 s for the small network, so 2 to 3 s more per cell), 5 s for the start, and 8 % on top for the load.

| block | what | trainings | planned min | sum |
|---|---|---|---|---|
| G0 | the gate. Planted tests. Small `scratch`, fast, draw 0 (must be E27d's record). The same cell from an untrained file built under the seed 100 (must be that record again). The small network pre-trained on U with seed 0 again (must be the saved file bit for bit). Wider `scratch` and `scratch_b`, fast, draw 0 (stop rules of 4.8). | 1 pre-training, 1 cell (and 3 cells of A5) | 6.8 | 6.8 |
| P1 | C2 made (no PyTorch, not counted). Wider network: U_s0 (stop rule), C1_s0, N_s0, C2_s0, U_s1, C1_s1, N_s1, C2_s1. Small network: C2_s0, C2_s1. | 10 | 92.0 | 98.8 |
| Z | no label: the 16 networks on the ten validation eyes, each at its own threshold (the saved ones must give their record's scores again) and at a threshold from the 140 real training eyes | 0 | 8.0 | 106.8 |
| A5 | fast, draws 0-2, both sizes: `scratch`, `scratch_b`, the eight starts | 60 | 77.0 | 183.8 |
| L5 | fastlong, draws 0-2, both sizes: `scratch` | 6 | 14.3 | 198.1 |
| A5b | fast, draws 3-5, both sizes: `scratch`, `scratch_b`, `U_s0, U_s1, N_s0, N_s1` | 36 | 46.2 | 244.3 |
| S5q | slow, draws 0-2, both sizes: the eight starts | 48 | 61.6 | 305.9 |
| S5s | slow, draws 0-2, both sizes: `scratch`, `scratch_b` | 12 | 15.4 | **321.3** |

**174 trainings: 11 pre-trainings and 163 on real labels; 321 planned minutes of a budget of 360** (11 % in hand). Q1 is
complete after A5b (244 minutes), Q2 after S5q (306). The order is the order of what is kept. Within a block: draw by draw,
the cells of one draw together, wider and small side by side.

**The clock.** The budget counts job seconds. E27d's queue took 1.70 times its job minutes because queues take turns; so
about 5.5 hours alone on the machine and up to 10 hours beside another queue.

### 4.8 The gate, the cut, the queue

**Stop rules, all on training-side numbers, none on a validation score.** The queue ends and the coordinator is told when:
- a planted test fails; the small `scratch` cell is not E27d's record (losses, threshold, per-image scores); the cell from
  the untrained file built under the seed 100 is not that record again (then `scratch_b` is not the harness's training); the
  small network pre-trained on U with seed 0 is not the saved file (SHA-256 `930f7e7f…`);
- a wider from-scratch gate cell has a loss that is not finite, a ceiling by the record's own check, or a mean loss of its
  last 50 steps above 0.45 (the small network ends at 0.23 to 0.27 there; an arm that does not train ends at 0.6 to 0.9);
- the wider network's first pre-training (U_s0) has a loss that is not finite or a mean loss of its last 50 steps above 0.31
  (the small network ends at 0.256 on U).
No rate, step count or recipe is changed inside the experiment.

**The cut, fixed here.** Budget 360 minutes of jobs: the wall seconds of every process of the queue that loaded PyTorch,
whatever its end. Before the first job of a block the planned minutes of its jobs that have no record are added to the minutes
spent; over the budget, that block and every later one are NOT run. Nothing is run in another order, nothing is added. A
reading needs three whole draws at both sizes, and the number of draws stands beside every number.

**The queue** is E27d's (`dr_queue.py`) with this plan: one job at a time at nice 5, one thread, 6 GB of address space, 600 s
for a cell and 1,800 s for a pre-training; a job starts only while no other process has PyTorch loaded; it kills nothing that
is not its own and leaves the weight of its scheduling group alone. **No second thread and no second process**: a second
thread bought 1.2 to 1.8 times on the shared machine, takes a processor from the other work, and makes every small-network
cell another training than the records it must give again.

### 4.9 The rules of reading (to be fixed before the first training)

Computed by a table maker and a second time by separate code; the table maker writes its own SHA-256 into its output; every
word is printed by the code. No composite and no number across rates or sizes other than those named here.

**The numbers.** S(n, a, v, d): mean Dice over the ten validation eyes of the cell of network n (small, wider), start a,
variant v, draw d, at the threshold of the harness's rule on its own grid. Scr(n, v, d): the mean of S over `scratch` and
`scratch_b`. P(n, v, d): the mean over `U_s0, U_s1, N_s0, N_s1`. C(n, v, d): the mean over the four curve starts. For x_1 to x_n
over the draws of the labelled images: mean m, standard deviation s (n - 1), half width h = t s / root n, with t = 2.571 (six
draws), 2.776 (five), 3.182 (four), 4.303 (three). The floor is 0.010, as in the four addenda.

- **R1, the gain at one size, at 0.002.** G(n, d) = P(n, fast, d) - Scr(n, fast, d), six draws. **gain** if m - h > 0 and
  m >= 0.010; **cost** if m + h < 0 and m <= -0.010; otherwise **no gain or cost shown**, with m - h to m + h. Beside it
  G2(n) = the mean over draws 0 to 2 of P - S(n, `scratch`, fastlong, d): where the word is 'gain' and G2 is under 0.010 the
  word is **a gain over training from scratch at the same steps that twice the steps close**, with both numbers. The four
  starts against the same from-scratch runs are ONE finding; the curves' gain against those runs is printed and is no second
  one (the kinds are compared by R4, which has no scratch in it).
- **R2, Q1.** DD(d) = G(wider, d) - G(small, d), six draws, the same labelled images and windows at both sizes.
  **Worth more with the wider network** if m - h > 0 and m >= 0.010; **worth less with the wider network** if m + h < 0 and
  m <= -0.010; otherwise **no change of the gain shown**, with the interval and the sentence 'this design could tell a change
  of X from none' (X the larger of h and 0.010), and 'a change of a point or more is excluded' only where |m| + h < 0.010.
  Where the word is 'more' or 'less' and |E(wider) - E(small)| of R6 is half of |m| or more, the word is replaced by **the gain
  changes with the size, and so does what twice the steps give training from scratch: not told apart**. Printed beside it and
  deciding nothing: DD per draw; from draws 0 to 2 alone and from draws 3 to 5 alone (the labelled images no experiment has
  used); for each start and each initialisation by itself (agreeing counts are not confirmations); and DD at 0.0003 on draws
  0 to 2 with the sentence 'AGAINST A FROM-SCRATCH ARM THAT IS NOT TRAINED OUT AT 0.0003' and no word.
- **R3, two draws of one set**, per kind, size and rate, draws 0 to 2 (for this project's kind at 0.002 also on six):
  the second draw's two trainings minus the first draw's two, per draw of the labelled images. **The draws differ** if the
  interval excludes zero, |m| >= 0.010 and the two differences seed by seed have one sign; otherwise **no difference shown
  between the draws**, with the larger of h and 0.010. Never 'washed out', never 'one draw is enough'.
- **R4, Q2**, per size and rate, draws 0 to 2. Each set gets ONE number: m(X) = the mean of S over its two seeds and the
  three draws. Inside a kind: w_P = m(N) - m(U), w_C = m(C2) - m(C1). Across: m(U) - m(C1), m(U) - m(C2), m(N) - m(C1),
  m(N) - m(C2); D their mean; h_K the half width of P - C over the three draws. **The kinds differ at that rate** (this
  project's above, or below) if (1) the four across have one sign, (2) the smallest of them is larger than both |w_P| and
  |w_C|, (3) |D| >= 0.010, (4) |D| > h_K, (5) D has that sign with seed 0 alone and with seed 1 alone. Otherwise **no
  difference shown between the kinds at that rate**, with the largest of |w_P|, |w_C|, h_K and 0.010 beside it.
  **After five labels, at a size:** 'the kinds differ' only where both rates give the word with one sign; **it depends on the
  rate** where one does, with both numbers; 'no difference shown between the kinds' where neither. The two sizes stand side by
  side; D(wider) - D(small) is printed with its interval over the three draws and gets a word (**the difference between the
  kinds is larger / smaller with the wider network at that rate**) only where it is 0.010 or more, its interval excludes zero
  and it is larger than each of the four differences inside a kind at the two sizes. Every sentence carries 'one second draw
  of each kind; this project's second draw keeps eyes and trees, the curves' is all new pictures; 87 pictures against 270'.
- **R5, no label**, per size: each of the eight networks at its own threshold and at the threshold from the 140 real
  training eyes. **Stands apart from random curves with no label at that size** if the lowest of this project's four lies
  0.010 or more above the highest of the curves' four in both readings. The wider network minus the small one, start by start
  for this project's four (t = 3.182): **scores higher / lower with no label** if |m| >= 0.010 and the interval excludes zero
  in both readings; otherwise 'no change with size shown with no label'. Every sentence carries 'the same recipe at both
  sizes, 2,000 steps on 87 pictures, not tuned to the size'.
- **R6, is training from scratch trained out at 0.002?** E(n) = the mean over draws 0 to 2 of S(n, `scratch`, fastlong, d) -
  S(n, `scratch`, fast, d). **Trained out to within half a point** if |E| < 0.005; otherwise every gain at that size carries
  **AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY E**. 'Four times the steps were not run' stands beside it in any
  case. The loss at the end is printed and decides nothing. At 0.0003 the arm is not trained out (end loss 0.64 to 0.83 for
  the small network); no word is formed against it.

**Marks that stand beside a word and decide nothing:** OTHER WORD ON THE WIDER GRID; OTHER WORD AT EACH RUN'S BEST THRESHOLD
(from the kept counts: it takes the threshold rule out of a difference); THIN (one of the ten readings without one validation
eye does not give the word); NEAR (no word, but one of those ten gives it).

**Printed for every cell:** the values per draw; what the two initialisations lie apart (root mean square over the draws, per
size and rate); what the two seeds of a pre-training lie apart; the threshold chosen and what each run loses to it; the loss
at the end; the labelled share of the five images and the share each run marks; ceilings; for the small network 'made again:
equal' beside every cell that an earlier experiment holds.

**Unchanged from the earlier addenda:** nothing is mended after the fact (a failed run is run again from its start and gives
the same record; no seed, start, draw, rate, rule or cell is exchanged or added); a network with a ceiling is named and its
score stands; a draw with a missing cell does not count for either size; every sentence carries 'five labels, OCTA-500
validation part, large-vessel label, 0.12 and 0.47 million parameters'.

### 4.10 What is kept

The harness's record and what E27d's cell adds (the loss of every step, the output check, the wider grid, code and addendum
hashes), and new: for each of the ten validation eyes and of the five trained images, **the pixels marked, labelled and both
at every threshold** of the harness's grid, of the wider grid and of 0.01 to 0.99 in steps of 0.01 (103 thresholds; numbers,
no picture, no array of outputs; the counts must give the record's Dice at the chosen threshold again); the network's name
and parameter count, in the record and in its name; the kind of initialisation, its seed and the SHA-256 of its file; seconds
per step and the load average at start and end. For a pre-training: its record, the loss of every step, the network and its
SHA-256. The untrained files of `scratch_b`. No network that saw a real label.

### 4.11 The cell's copy: declared changes, and the planted tests

A copy of `octa/eval/draws/build/code` with these changes, each in the log with a diff: (1) the network is a field of the
job and of the plan (`nets`), registered by name with its parameter count; (2) record names hold the network; (3) the check
'draws 0 to 2' becomes 'the draws and identifiers of the plan block', each still held against `datasets.few_label_draw` and,
by the guard, against the training part; (4) the variant `fastlong` (steps factor 2, `scratch` only) and its check; (5) a
start of the kind 'untrained' (file, SHA-256, seed, no set, no record); (6) the counts per threshold; (7) the pre-training
job and its stop rule. The guard is not changed. Planted tests beside the earlier ones: the guard refuses a test part and a
validation eye in training with the new draws; a start file of another size is refused by its shape; a record of another
addendum is refused; C2 shares no picture with C1; each `scratch_b` file differs from the native initialisation of its draw.

### 4.12 What it should resolve (from the small network; what the wider one scatters is not known)

- **Q1.** The gain per draw at five labels and 0.002 is +0.0140, +0.0231, +0.0261 (E27d's records, the four starts against
  scratch): mean 0.0211, SD 0.0063. For the difference of two gains on six draws that gives a half width of 0.0066 (if the SD
  is that of one gain) to 0.0094 (if the sizes scatter independently). A true change of 1.5 points is found in 87 to 97 % of
  cases, one of a point in under half; a false word in under 0.5 %. So: a change of two thirds of the gain is seen, one of a
  third is not. Two initialisations per draw may tighten it; nobody has measured what they lie apart.
- **Q2.** Inside this project's kind the small network's two draws lie at most 0.0016 apart after labels; the curves' two
  seeds lie 0.0024 to 0.0058 apart, their draws were never measured. If the curves' second draw lies under a point from the
  first, the floor binds: about a point. For scale, small network, five labels: this project's four starts minus C1 is
  +0.0015 at 0.002 and +0.0165 at 0.0003. If kind made no difference at all, conditions (1) and (2) of R4 alone would hold
  once in eleven times; with (3) and a scatter between sets of 0.004, in under 1 % (0.006: 3.5 %).
- **R6.** Not known: no experiment has given the from-scratch arm more steps on OCTA-500.

### 4.13 The items of `FOR_THE_FINAL_COMPARISON.md`

- **7:** the kinds at both rates, with 'it depends on the rate'. A gain gets its word at 0.002 only; at 0.0003 it is printed
  against an arm that is not trained out, with that sentence: met as a description, not as a reading.
- **10:** a null set for each kind; U never alone; the floor from differences inside a kind. NOT met: 'better three' (one
  second draw per kind); the earlier set of other eyes does not stand beside U at the wider size (for the small network E27d
  has it within 0.0025 after labels).
- **12, 13:** two initialisations of scratch on every draw, the difference read against its spread over draws; 'no difference
  shown'; counts at every threshold; scratch tested for being trained out at the rate at which a gain is read. Giarratano is
  not used.
- **15, 16:** the resolution beside every 'no difference shown'; two seeds for every start, the same for all sets and both
  sizes; a mean over draws against the standard error of that mean, one set against one set; one finding, not several; the
  table maker's SHA-256; scheduling weights untouched.

### 4.14 What it cannot say

- Anything about networks of the size the field uses, about depth or another architecture: one step in width, four times.
  'No change shown' leaves 'small networks only' standing.
- Anything about capillaries: the one clean validation part asks for large vessels.
- Anything at one label or at twenty, on Giarratano or ROSE-1, or about the earlier simulator.
- Whether the small network's pre-training recipe suits the wider one: nothing is tuned; 'worth less' can be the recipe's.
- A gain at 0.0003 (described only), or training from scratch with four times the steps.
- The scatter between draws of a set: one second draw per kind, of two different kinds of re-draw; and the kinds differ in
  the number of pictures and the label rule as well as in anatomy.
- More than ten validation eyes of a provisional copy with a fifth diseased eyes give, seen four times before; draws 0 to 2
  are known cells for the small network; the six draws share four eyes.
- What the final pictures will do: the comparison of kinds and the no-label readings are of prototype sets.
- Anything about time: the wider cell costs 2.3 times the small one and no arm is matched for it.

## 5. What twelve hours would add

Budget 720. The six hours above unchanged, then, in this order:

| block | what | trainings | planned min | sum |
|---|---|---|---|---|
| G1 | the gate for `unet_w48` (widths 48, 96, 192; 1,059,937 parameters; 8.96 times): `scratch`, `scratch_b`, fast, draw 0 | (2 cells of W5) | | 321.3 |
| P2 | nine-times network pre-trained on U and N, seeds 0 and 1 (U_s0 first, same stop rule) | 4 | 86.0 | 407.3 |
| Z2 | no label: these four | 0 | 6.0 | 413.3 |
| W5 | fast, draws 0-2, nine times: `scratch`, `scratch_b`, `U_s0, U_s1, N_s0, N_s1` | 18 | 58.5 | 471.8 |
| WL5 | fastlong, draws 0-2, nine times: `scratch` | 3 | 18.8 | 490.5 |
| W5b | fast, draws 3-5, nine times: the same six arms | 18 | 58.5 | 549.0 |
| T20 | twenty labels (1,000 steps), fast, draws 0-2 of the splits file, small and four times: `scratch`, `scratch_b`, `U_s0, U_s1, N_s0, N_s1` | 36 | 73.5 | 622.5 |
| TL20 | twenty labels, fastlong (2,000 steps), draws 0-2, small and four times: `scratch` | 6 | 23.3 | **645.8** |

Planned seconds: nine-times cell 195, with twice the steps 375, pre-training 1,290; twenty labels: small 70 and 125, four
times 175 and 340. In all 259 trainings, 646 of 720 minutes; 11 to 20 hours by the clock.

It adds: **Q1 at nine times on six draws** by R1, R2 and R6 against the small network, and a word for a trend, **the change
of the gain grows with the size**, only where both sizes have the same word of R2 and DD(nine times) - DD(four times), paired
over the six draws, has an interval that excludes zero on that side; the no-label reading of this project's sets at nine
times (R5's second part); **Q1 at twenty labels** at four times on three draws (t = 4.303; the gain's SD there is 0.0012, so
the floor binds and a change of a point is seen), with its own R6. It does NOT add the kinds at nine times: four more
pre-trainings and the slow cells are 164 minutes, the first block of a third six hours.

## 6. Decisions for the coordinator before a builder starts

1. **Run it now** (my verdict), and with which budget: 360 minutes of jobs (as written) or 720; the clock is 5.5 to 10
   hours, or 11 to 20, on a machine that other work shares.
2. **The size for the six hours: four times with both questions (as written), or nine times with the gain alone** (design
   A's blocks; I would then run them under 4.8 and 4.9 of this text and put twenty labels where its one label is). This is the
   one real choice between the two designs. My reason for four times is section 1, point 2, and fault 1 of design A.
3. **Draws 3 to 5 of the labelled images**: new draws by the harness's own rule, all in the training part, one check of the
   cell's copy changed, the guard untouched. Without them block A5b falls, Q1 stands on three draws and resolves 1.6 to 2.2
   points: then only the loss or the doubling of the gain could be told.
4. **Whether the second six hours are fixed now** (section 5) **or decided as a new experiment** with its own addendum when
   the first six are read (my advice: what they should hold depends on what the first show).
5. **The numbers that are mine:** 'trained out' as under 0.005 from twice the steps; the gate's 0.45 and 0.31; the seeds
   7000 + draw and 20261204; 95 % intervals with the draw as the unit. The floor of 0.010 is the earlier addenda's; whether a
   point is the difference that matters is the owner's call.
6. **Left out, to be confirmed:** the earlier simulator (it can have no null set; two halves of 250 pictures as two draws
   would be about two hours at both sizes and rates); the earlier set of other eyes at the wider size (two pre-trainings and
   its cells, about 50 minutes); one label and twenty labels in the six hours.
7. Whether a result may be quoted in a README before the final comparison; if so, with 'validation part' and the network.

## 7. Risks

- The wider network's scatter is not known; every resolution above is the small network's.
- The gate can end the experiment in its first ten minutes or after the first pre-training; then the result is that sentence.
- A slower machine cuts from the end: first the from-scratch arm at 0.0003 (S5s), then the kinds at 0.0003 (S5q).
- Seven declared changes to the cell's copy: a slip there is what the planted tests and the 'made again' comparison are for.
- A step of four times may be too small to show what a real size would.
- Twelve hours: the nine-times recipe is the least tested thing here (the scout's probe saw 300 of its 2,000 steps).

## 8. What I checked myself, and what not

- **Parameters:** 459 c^2 + 50 c + 1 gives 471,617 and 1,059,937; the class itself reports the same (`forward_time.py`).
- **Scoring time** (nobody had measured it): one whole picture of 304 px through the network, one thread, random numbers,
  load 1.3: 0.071 s (small), 0.223 s (four times), 0.456 s (nine times). A cell scores 15 pictures: both designs' 15 to 23 s
  for start and scoring are on the safe side.
- **The same windows for every arm and size of a draw:** `train.fit` makes its generator from the seed alone (design A
  listed this as not checked).
- **The draws:** as in 4.6. **The guard and the draws:** as in fault 7 of design B.
- **The saved small networks:** the six files have the SHA-256 their addenda name (`starts.txt`); the development records of
  the curve starts exist in `eval/runs_dev` and say 'no test image'.
- **The second curve set:** `make(out, n, seed)` takes a seed; picture i is seeded with [seed, i].
- **Spreads:** recomputed from E27d's records (`recompute.json`); they agree with the scout's ranges. The kinds at the two
  rates: from E27d's records and the tables of `few_equal/build/answer.md`.
- **Budget history:** E27d's planned seconds, medians and clock, as in fault 8 of design A.
- **Chances of a false word** for both designs' rules and for mine: `chance_of_a_false_word.txt`.
- **Not checked:** the scout's times per step (taken as they are; the machine was quieter at my look, load 0.6 to 1.4);
  anything on a real picture; how the wider network trains on real labels; that `tt_core.py`'s route opens nothing in
  `eval/runs` (the scout's reading); the full plan-block format a builder needs (E27d's is the model); what the overlap of
  four eyes among the six draws does to the interval; whether another queue will be on the machine.
- Nothing was refused by a safeguard of the service during this stage.
