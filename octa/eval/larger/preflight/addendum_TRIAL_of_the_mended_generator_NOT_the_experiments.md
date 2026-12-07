# Fifth addendum to the protocol: the few-label test with a wider network (E35)

Fixed on 04 December 2026, 19:00 UTC, before the first training of this experiment. The SHA-256 of this file is taken by the queue when it starts and written into every record; a record made under another text is refused, not pooled. Above this text stand `eval/protocol.md`, the first addendum `eval/few_dev/addendum.md` (SHA-256 `83fdcc91976573661a42b2820d7e011448468e20cfe5a6aaf0f288628fb4c20b`), the second `eval/few_rate/build/addendum.md` (SHA-256 `0df52a6dc423f4b83f8d86eceacc6ae8dd3231bbbc20908c554cf5177daf6794`), the third `eval/few_equal/build/addendum.md` (SHA-256 `0bbb0227df0e2b64f8dcc6e97d91eaeacb7d30609126f7e50f2cd8149d365c3d`) and the fourth `eval/draws/build/addendum.md` (SHA-256 `a1f381caf6b2a68a956889b0ffd339c536c01fb4ca31c0e5db9772c6551881f0`); where this text differs from them it is said here. Its design is fixed: `eval/e35_design/judge/design.md` (SHA-256 `b2ee8f9c2059639549d698fcd0c3aa264a816c1ce660b73086b49b3f5e56c5cd`), sections 4.1 to 4.14 in the six-hour size, with the coordinator's decisions on its open points (decision D24, section 1.2 below). Sections 1.3, 4, 5, 7, 8 and 9 of this text are sections 4.1, 4.9, 4.10, 4.12, 4.13 and 4.14 of the design WORD FOR WORD; where the design left a choice to a builder, the choice is listed in section 10. Paths that start with `octa/` lie under `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/`. A point is 0.01 of Dice. Code: `octa/eval/larger/preflight/code/` (`fd_*.py` are changed copies of the fourth experiment's modules, `fd_guards.py` and `fd_machine.py` byte for byte the first test's; `lg_*.py` are this experiment's; they import the harness in `eval/code/` and change no file of it or of any earlier experiment). Records: `octa/eval/larger/preflight/runs/`. Networks pre-trained here on simulated pictures alone: `octa/eval/larger/preflight/weights/`. Tables: `octa/eval/larger/preflight/results.md`. Log: `octa/eval/larger/preflight/log.md`.

## 1. What is asked, and what had been seen when this was written

The four few-label experiments (`eval/few_dev/` E27, `eval/few_rate/` E27b, `eval/few_equal/` E27c, `eval/draws/` E27d) stand as they are. THIS IS A FURTHER EXPERIMENT with rules of its own. Its records are never pooled with theirs, and its tables stand beside them. Their biggest limit is one small network (118,305 parameters); this experiment asks whether a network of four times the parameters changes the picture.

### 1.1 It was designed after their numbers were seen

What was seen, by whom and when:

- By the judge who wrote the design (4 December 2026, 17:26 to 17:55 UTC), in the design's own words: both earlier designs in full, the scout's facts (`eval/e35_design/scout/facts.md`, SHA-256 `917c7276bcad933f7fd462ee4d3283d574a1a33a507d239d8d51790dbb0cf7fa`), `eval/FOR_THE_FINAL_COMPARISON.md` (items 1 to 17), the harness's `train.py` and `models.py`, the cell of E27d, the plan blocks of the addenda of E27c and E27d, THE VALIDATION-PART RECORDS OF E27d, and lines of the answers of E27c and E27d. The design 'was written knowing the validation numbers of E27, E27b, E27c and E27d: a further look at ten validation eyes that four experiments have looked at, not a replication'.
- By the coordinator: the design and the results of the four experiments and of their independent checks; from that decision D24 (1.2).
- By the builder of this stage, between 17:55 UTC and the time above: the design in full, with every number it quotes; `judge/starts.txt` (the six saved networks, their SHA-256 and the losses of their pre-trainings); the first lines of `judge/recompute.json` (the small network at 0.002: its means per draw from scratch and from the four project starts at one, five and twenty labels, the gains per draw and the end losses at one and five); the fourth addendum in full (with its table of what the kinds of starts differ by in the first test at one, five and twenty labels, its table of scores with no label, and the same numbers in its plan block); `FOR_THE_FINAL_COMPARISON.md` with the numbers its items quote; sections 1 and 2 of the scout's facts; the code of E27d and of the harness; the field names (no score) of four earlier validation-part records; the training-side fields (steps, rate, pictures, seed, threshold, the two mean losses) of the two development records of the saved curve networks. NOT opened by anyone at this stage: any file of a test part, `eval/runs`, `eval/results*`; `eval/code/check_protocol.py` was not run.

The numbers that the questions, the arms and the rules were chosen in view of (small network, OCTA-500 validation part, five labels; the plan block repeats them under `known_before`): the gain of the four starts of this project's kind over training from scratch at 0.002 is +0.0140, +0.0231, +0.0261 on the three draws of the labelled images (mean 0.0211, SD 0.0063); this project's four starts minus the first curve set is +0.0015 at 0.002 and +0.0165 at 0.0003 (E27c read +0.0136 to +0.0194 at 0.0003 in all four pairings, with one draw of each set); the two draws of this project's set lie at most 0.0016 apart after labels, the two seeds of the curves 0.0024 to 0.0058; training from scratch ends at a loss of 0.23 to 0.27 at 0.002 and of 0.64 to 0.83 at 0.0003; with no label the four small networks of this project's kind score 0.8663, 0.8664 (U) and 0.8714, 0.8715 (N) at their own thresholds. The validation eyes, the draws 0 to 2 of the labelled images, the steps and the rates are the earlier experiments': what this experiment finds is a further look at the same ten eyes, not an independent replication.

### 1.2 The coordinator's decisions on the design's open points (D24)

1. It is run now, in the six-hour size: 360 minutes of jobs. The twelve-hour part of the design's section 5 is NOT part of this experiment and not of this addendum; what would follow is decided as a new experiment when this one is read.
2. The size is four times the parameters (widths 32, 64, 128; 471,617 parameters), with both questions.
3. Draws 3, 4 and 5 of the labelled images may be used: they are new draws by the harness's own rule, all in the training part; one check of the cell's copy changes and the guard file `fd_guards.py` stays byte for byte.
4. The numbers that the judge set stand: 'trained out' as under 0.005 from twice the steps; the gate's limits (0.45 for the end loss of a wide from-scratch cell, 0.31 for the end loss of the first wide pre-training); the seeds 7000 + draw and 20261204; 95 % intervals with the draw as the unit; the floor of 0.010 of the earlier addenda.
5. Left out, as the design says: the earlier simulator of another group, the earlier set of other eyes at the wider size, one and twenty labels, the Giarratano and ROSE-1 tests.
6. No number of this experiment is quoted in a README of the package or of a data set: these are validation-part numbers of prototype sets. They go into the answer and the owner's log, each with 'validation part', the rate and the network size beside it.

### 1.3 The questions (the design's section 4.1, word for word)

- **Q1.** *After five real labels the gain of a network pre-trained on this project's set over the same network trained from
  scratch, both at 0.002, is the same for the wider network as for the small one.* Contradicted by rule R2.
- **Q2.** *After five real labels a network pre-trained on this project's pictures ends where one pre-trained on random
  curves ends, for the small network and for the wider one.* Contradicted, per size, by rule R4, at each rate.
- By-products with rules of their own and no extra training: two draws of one set after labels, per kind and size (R3); the
  reading with no label at both sizes (R5); whether training from scratch is trained out at 0.002 (R6); what two
  initialisations of the from-scratch arm lie apart.

Words. THE SMALL NETWORK is `unet` (118,305 parameters), THE WIDER NETWORK `unet_w32` (471,617). A KIND is 'this project' (the sets U and N) or 'random curves' (C1 and C2); a kind has two DRAWS (U and N; C1 and C2). A START is a network pre-trained on one set with one seed (`U_s0` ... `C2_s1`), or training from scratch with one of its two initialisations (`scratch`, `scratch_b`). A DRAW OF THE LABELLED IMAGES is one of six choices of the five real images (draw 0 to 5). A CELL is one training on real labels: a network, a start, a variant (rate and steps) and a draw of the labelled images.

## 2. What is trained and scored

### 2.1 The network of each size

`unet`: the harness's own `models.SmallUNet((16, 32, 64))`, 118,305 parameters. `unet_w32`: the same class with the widths 32, 64, 128, `models.SmallUNet((32, 64, 128))`, 471,617 parameters (3.99 times; both counts are 459 c^2 + 50 c + 1). The wider network is added under its name in the experiment's own process (`models.NETWORKS["unet_w32"]`, `fd_core.register_networks`), with a check of the parameter count against the plan block; the harness's file `models.py` is not touched. The small network runs in every cell beside the wider one under the same text and code. The network's name stands in every record and in its name (`larger__<variant>__octa500_3m__<network>__k5__d<draw>__<start>`). One thread, one process at a time. Nothing about depth or another architecture belongs to this experiment.

### 2.2 The test and the guard

One test: OCTA-500 3 mm (`octa500_3m`), Dice against the large-vessel strokes, scored on the validation eyes 10441 to 10450, all ten in their order and nothing else. The TEST parts (OCTA-500 eyes 10451 to 10500, Giarratano regions 31 to 55, the ROSE-1 test folders) are not opened, read, listed or scored by anything here; no record of `eval/runs` and no `eval/results*` is opened; no ROSE image is loaded. The guard is the first test's file `fd_guards.py`, unchanged (SHA-256 `b35c036aaeb1206f73e45a917bd506f3bcd95fd7710e908c75aaf9af94c8334a`, the same in all five experiments), installed in every process that loads PyTorch. No network that saw a real label is written to disk. OCTA-500 is a provisional copy (protocol, section 11); about a fifth of its eyes are diseased.

### 2.3 The simulated sets, the starts, and the pre-trainings to make

| set | what | folder | pictures (training + threshold) | fingerprint (`simset.fingerprint`, label policy `large`) |
|---|---|---|---|---|
| U | this project's set U of the tree experiment (engine as it is, 24 eyes 6501 to 6524, large-vessel label cut by lumen) | `octa/macula/transfer_by_trees/build/sets/U/g1lumen_units_inner` | 87 + 9 | `c2d8ab1401a39b90cbe8a239f6cc761a` |
| N | this project's null set: the same eyes and trees as U; capillary bed, added traits and noise drawn again (the tree experiment's check) | `octa/macula/transfer_by_trees/verify/work/null2/sets/U/g1lumen_units_inner` | 87 + 9 | `2b2e93b027b02dcaf248d7402cd27f41` |
| C1 | random curves, seed 20261203 (the harness's null set, make_null_set.py) | `octa/eval/simsets/null_curves` | 270 + 30 | `28e5347a35c0a5c411b57ba482437c3c` |
| C2 | random curves, second draw, seed 20261204, made by this experiment with the same function | `octa/eval/larger/preflight/sets/null_curves_b` | 270 + 30 | `cd197f011a37e12ce63b9c7237c84c29` |

Label policy `large` for all four. U and N are the two draws of this project's kind, C1 and C2 the two draws of the random curves. C2 was made by this stage before this text was fixed (`code/lg_make_c2.py`: the harness's `make_null_set.make(sets/null_curves_b, 300, seed=20261204)`, 163 s, no PyTorch); picture i of the curves comes from a generator seeded with [seed, i], and no file of pictures or of large-vessel labels of C2 has the bytes of a file of C1 (300 against 300, by SHA-256; `sets/c2_check.json`). The fingerprints stand in the plan block; a pre-training refuses a set whose fingerprint is another. The development records of the two saved curve networks carry no fingerprint (they are from before the harness wrote one), so that C1 as it lies is the set those two were trained on rests on its folder, its seed in `meta.json` and the harness's own check of its first five pictures.

Seeds of the pre-training: 0 and 1 for every set at both sizes. Eight starts per size: `U_s0, U_s1, N_s0, N_s1, C1_s0, C1_s1, C2_s0, C2_s1`. Their seed 2 is not used.

**Small network, saved by earlier stages and used by SHA-256** (the files their addenda name: U and N as in the fourth addendum, where N is called `null`; C1 as in the third, where it is called `nullcurves` and `nullcurves_t2`). A run refuses a file whose SHA-256 is another.

| start | file | SHA-256 | record for the reading with no label | threshold of that record |
|---|---|---|---|---|
| `U_s0` | `octa/macula/transfer_by_trees/build/weights/tbt__tbt_U_g1lumen_units_inner__octa500_3m__unet__s0.pt` | `930f7e7ff8309e8f6742cbb902296e80a9c3b5f285d9ad5ef03004b36530d01c` | `octa/macula/transfer_by_trees/build/runs/tbt__tbt_U_g1lumen_units_inner__octa500_3m__unet__s0.json` (`tree_builder`) | 0.1 |
| `U_s1` | `octa/macula/transfer_by_trees/build/weights/tbt__tbt_U_g1lumen_units_inner__octa500_3m__unet__s1.pt` | `7e0a5730f328da9ae17a9b47142719fde271b5967cfa0fc16acaf472f7a94709` | `octa/macula/transfer_by_trees/build/runs/tbt__tbt_U_g1lumen_units_inner__octa500_3m__unet__s1.json` (`tree_builder`) | 0.1 |
| `N_s0` | `octa/macula/transfer_by_trees/verify/work/trainings/null2_octa500_3m_s0.pt` | `cf06242062317491bfc9d1e7794295d56a4a765d4d2df7d8e1ce1edd1a35bf5b` | `octa/macula/transfer_by_trees/verify/work/trainings/null2_octa500_3m_s0.json` (`tree_check`) | 0.2 |
| `N_s1` | `octa/macula/transfer_by_trees/verify/work/trainings/null2_octa500_3m_s1.pt` | `918e8beb730e8735a38a69edad356edb34e2b4a3454e55133ec0fd48a30e5080` | `octa/macula/transfer_by_trees/verify/work/trainings/null2_octa500_3m_s1.json` (`tree_check`) | 0.2 |
| `C1_s0` | `octa/eval/weights/nullcurves__octa500_3m__unet__s0.pt` | `c9d013eb79b65d70d31870cdb7c5375c695b4b60908d500490a11e5379acf951` | `octa/eval/runs_dev/dev__sim__nullcurves__octa500_3m__unet__s0.json` (`harness_dev`) | 0.45 |
| `C1_s1` | `octa/eval/weights/nullcurves__octa500_3m__unet__s1.pt` | `7a794b8c4a77cb64ca06eb80c1d55187fc339eb4b5f62d7a63c92deee373e627` | `octa/eval/runs_dev/dev__sim__nullcurves__octa500_3m__unet__s1.json` (`harness_dev`) | 0.45 |

The record of the two curve networks is the harness's DEVELOPMENT record in `eval/runs_dev`; NEVER the record of that tag in `eval/runs`, which holds test-part scores (the cell refuses a record path inside `eval/runs` without opening it).

**To make** (block P1; the harness's recipe unchanged: 2,000 steps, peak rate 0.002, batch 4, windows of 96 px, the first nine tenths of the sorted pictures to train on and the last tenth for the threshold, the pre-training's seed, one thread): the wider network on all four sets with the seeds 0 and 1 (8), the small network on C2 with the seeds 0 and 1 (2). Route: the harness's `train.run_and_score` with `train.save_record` replaced for the time of the call by a function that keeps the record in memory, and `save_weights` in this experiment's folder (`fd_core.pretrain`, inside `fd_core.harness_call`, as the tree builder's `tt_core.train_one` does it); never `experiments.simulated`, which opens the records of its tag in `eval/runs`. Nothing is written into `eval/runs`, `eval/runs_dev` or `eval/weights`, and nothing is read from `eval/runs`. The threshold comes from the set's own threshold pictures; the pictures scored at the end are the ten validation eyes through the guard and no others (the 140 real training eyes are read in block Z, for a threshold alone). Records `larger__pre__<set>__octa500_3m__<network>__s<seed>.json` in `runs/`, networks of the same name with `.pt` in `weights/`, each with its SHA-256 in its record; these networks have seen simulated pictures only. A cell that starts from one of them refuses a file that is not the one its record names, a record made under another addendum, and a record of another set (by fingerprint), seed or recipe. An eleventh pre-training, the small network on U with seed 0, belongs to the gate (3.2): it is made to be held against the saved network and no cell starts from it (`larger__precheck__U__...`).

### 2.4 Training from scratch and its two initialisations

Two initialisations for every draw of the labelled images, per size:

- `scratch`: the harness's own, under the seed 100 + draw (for the small network on draws 0 to 2 the earlier experiments' run);
- `scratch_b`: an untrained network of that size built under the seed 7000 + draw (`train.set_seed`, `models.build`, the state dict saved; `code/lg_make_untrained.py`, made before this text was fixed), handed in as a start at the variant's rate. It has seen no picture; the seed of the training, and so its windows and augmentations, stay those of the seed 100 + draw (`train.fit` makes its generator from the seed alone, so every arm and both sizes of a draw see the same windows).

| start | network | draw | built under the seed | file | SHA-256 |
|---|---|---|---|---|---|
| `scratch_b` | `unet` | 0 | 7000 | `octa/eval/larger/build/untrained/untrained__unet__seed7000.pt` | `bf0174387b94ed49bf153752e014fcafa14d30bef9fd00047c6de84f44368a1f` |
| `scratch_b` | `unet` | 1 | 7001 | `octa/eval/larger/build/untrained/untrained__unet__seed7001.pt` | `34b0caa5bec84d104d04ce6c4e87a5cc06630eaf38a8d23453c0e3df9f3bfeb3` |
| `scratch_b` | `unet` | 2 | 7002 | `octa/eval/larger/build/untrained/untrained__unet__seed7002.pt` | `ee658ff44b112b38e60cebc7aad6e4a6dd8392bd5429151dbd698fbaf4fc8540` |
| `scratch_b` | `unet` | 3 | 7003 | `octa/eval/larger/build/untrained/untrained__unet__seed7003.pt` | `fb48446a1175a6aa4256187819c6799b5b9017d267c6ea4802cafec7197873b1` |
| `scratch_b` | `unet` | 4 | 7004 | `octa/eval/larger/build/untrained/untrained__unet__seed7004.pt` | `f534f19e2fa1d0d523c1db3105f3b69e4b32bd93d98b42319e079a5e0f9c41e7` |
| `scratch_b` | `unet` | 5 | 7005 | `octa/eval/larger/build/untrained/untrained__unet__seed7005.pt` | `7a357f9d95995f776b1d7cb1ef78fe0c0acb4b89e487b352ffef45ba786a8aa0` |
| `scratch_b` | `unet_w32` | 0 | 7000 | `octa/eval/larger/build/untrained/untrained__unet_w32__seed7000.pt` | `c0df6ffa2805a3897dfa5ef25b32e607f047b7e9508f76713884661cc6926042` |
| `scratch_b` | `unet_w32` | 1 | 7001 | `octa/eval/larger/build/untrained/untrained__unet_w32__seed7001.pt` | `ed3220553941a5e58adafe94ee84d50a4b7e4b2cb180decea317b6e0be824268` |
| `scratch_b` | `unet_w32` | 2 | 7002 | `octa/eval/larger/build/untrained/untrained__unet_w32__seed7002.pt` | `9c7608a300d2bafb5884cd91ff2a9558699bd16d6c065569ccb6b3b8d722b9d2` |
| `scratch_b` | `unet_w32` | 3 | 7003 | `octa/eval/larger/build/untrained/untrained__unet_w32__seed7003.pt` | `79a19fb66208ea39d9ecf7e8c19d32bc286d48f8477d5915dbf50cee287ed768` |
| `scratch_b` | `unet_w32` | 4 | 7004 | `octa/eval/larger/build/untrained/untrained__unet_w32__seed7004.pt` | `c06e8fd2003aa96682c0dea28dd3fb92dc3cf1e6e88250ea39d4a214d0ca749f` |
| `scratch_b` | `unet_w32` | 5 | 7005 | `octa/eval/larger/build/untrained/untrained__unet_w32__seed7005.pt` | `d54818d836c8839f7c0b23b0bb7992f61184991f68df1b3350663343a034463c` |
| `scratch_as_file` (the gate's cell alone) | `unet` | 0 | 100 | `octa/eval/larger/build/untrained/untrained__unet__seed100.pt` | `903d865144c2344c7499a215faadf43c98d2112ac6250e1ac2dc8aa9425d6539` |

A run refuses a file whose SHA-256 is another, and a file that is no network of the job's size (by the shapes of its tensors, before any training). Every `scratch_b` file differs from the native initialisation of its draw in all eleven convolutions (the weights of the normalisation start at 1 and 0 under every seed); the gate's file IS the native initialisation of draw 0 (`untrained/manifest.json`; the planted tests build both again).

### 2.5 Labels, draws, rates, steps; what is new and what is a record made again

**k = 5 and no other.** Draws of the labelled images 0 to 5 by the harness's own `datasets.few_label_draw("octa500_3m", 5, d)`; the identifiers stand in the plan block, all of the training part 10301 to 10440 (draws 0 to 2 are those of `eval/splits.json` and of the four earlier experiments; draws 3 to 5 have been used by no experiment):

| draw | eyes |
|---|---|
| 0 | 10304, 10314, 10360, 10375, 10405 |
| 1 | 10301, 10313, 10357, 10395, 10435 |
| 2 | 10348, 10353, 10370, 10390, 10405 |
| 3 | 10314, 10357, 10363, 10382, 10431 |
| 4 | 10400, 10407, 10409, 10416, 10440 |
| 5 | 10306, 10353, 10384, 10421, 10434 |

Four eyes stand in two draws (10314 in 0 and 3, 10353 in 2 and 5, 10357 in 1 and 3, 10405 in 0 and 2; 26 different of 30): the six draws are not quite independent, and the tables say so.

| variant | rate, every arm | steps | who |
|---|---|---|---|
| `fast` | 0.002 | 600 | every arm |
| `slow` | 0.0003 | 600 | every arm |
| `fastlong` | 0.002 | 1,200 (the harness's schedule over 1,200 steps: warm-up over the first 5 %, cosine to 1 %) | `scratch` only |

Batch 4, windows of 64 px, AdamW (weight decay 1e-4), warm-up and cosine as the harness has them, seed 100 + draw, a fixed number of steps, the last weights, no early stopping, no model selection. The threshold of a run comes from its five trained images by the harness's rule on its own grid (0.05 to 0.95; of the thresholds within 0.002 of the best the one nearest 0.5); every record also holds the reading with the wider grid (0.002 to 0.998). A run from a saved, a made or an untrained network and a run from scratch differ in their starting weights and in nothing else at one rate, size and draw.

**New, and made again.** For the small network on draws 0 to 2 these cells are trainings that E27c or E27d hold and must come out to the last digit: `scratch` (fast, slow), `U_s0, U_s1, N_s0, N_s1` (fast, slow), `C1_s0, C1_s1` (fast, slow): 42 cells. They are made again under this addendum (records of two addenda are not pooled) and each is compared with the earlier record when it is written (`made_again` in the record: 28 fields, among them the threshold, the scores of every validation eye on both grids and the loss of every step; the earlier records are named in the plan block and none lies in `eval/runs`); A DIFFERENCE ENDS THE QUEUE, and the record that differs is kept and says where. New for the small network: the second curve set, `scratch_b`, twice the steps, draws 3 to 5, the counts per threshold. Everything of the wider network is new. So Q2 for the small network is three known set means against one new one: a test of the curves' second draw.

## 3. The blocks, their order, the minutes; the gate, the cut, the queue

### 3.1 Blocks and planned minutes

Planned seconds per job (one process, one thread, nice 5): small cell 46 (E27d's median), with twice the steps 80, small pre-training 240; wider cell 108, with twice the steps 205, wider pre-training 630 (the wider figures are the scout's means per step, 0.150 s at 64 px and 0.285 s at 96 px, the judge's scoring time, 5 s for the start and 8 % for the load). The readings of block Z are planned at 120 s (small) and 360 s (wider), the planted tests with PyTorch at 122 s.

| block | what | trainings | planned min | sum |
|---|---|---|---|---|
| G0 | THE GATE. The planted tests that load PyTorch (no training). Small `scratch`, fast, draw 0 (must be the fourth experiment's record). The same cell from the untrained file built under the seed 100, `scratch_as_file` (must be that record again). The small network pre-trained on U with seed 0 again (must be the saved network bit for bit: every entry of its file, section 10, point 17). Wider `scratch` and `scratch_b`, fast, draw 0 (stop rules of 3.2). Then the gate's check. | 1 pre-training, 1 cell (and 3 cells of A5) | 6.80 | 6.80 |
| P1 | Wider network: U_s0 (then its stop rule), C1_s0, N_s0, C2_s0, U_s1, C1_s1, N_s1, C2_s1. Small network: C2_s0, C2_s1. | 10 | 92.00 | 98.80 |
| Z | no label: the 16 networks on the ten validation eyes, each at its own threshold (it must give its record's scores again) and at a threshold from the 140 real training eyes; two jobs, one per size | 0 | 8.00 | 106.80 |
| A5 | fast, draws 0-2, both sizes: `scratch`, `scratch_b`, the eight starts | 60 | 77.00 | 183.80 |
| L5 | fastlong, draws 0-2, both sizes: `scratch` | 6 | 14.25 | 198.05 |
| A5b | fast, draws 3-5, both sizes: `scratch`, `scratch_b`, `U_s0, U_s1, N_s0, N_s1` | 36 | 46.20 | 244.25 |
| S5q | slow, draws 0-2, both sizes: the eight starts | 48 | 61.60 | 305.85 |
| S5s | slow, draws 0-2, both sizes: `scratch`, `scratch_b` | 12 | 15.40 | 321.25 |

**174 trainings: 11 pre-trainings and 163 on real labels; 321.25 planned minutes (the design's 321.3) of a budget of 360** (11 % in hand). Q1 is complete after A5b, Q2 after S5q. The order is the order of what is kept. Within a block of trainings: draw by draw, the cells of one draw together, the wider and the small network of a cell side by side (the wider first). The three cells of the gate that are cells of A5 are trained once, in the gate, and their planned minutes stand in A5.

**The clock.** The budget counts job seconds. E27d's queue took 1.70 times its job minutes because queues take turns; so about 5.5 hours alone on the machine and up to 10 hours beside another queue.

### 3.2 The gate (block G0) and the stop rules

All on training-side numbers and on records made again, none on a validation score of the wider network. THE QUEUE ENDS and the coordinator is told when:

- a planted test fails (`code/lg_tests.py guards plan queue` before the queue starts; `code/lg_tests_torch.py` as the gate's first job);
- the small `scratch` cell (fast, draw 0) is not E27d's record `octa/eval/draws/build/runs/draws__fast__octa500_3m__unet__k5__d0__scratch.json` (the loss of every step, the threshold, the scores of every validation eye on both grids);
- the same cell from the untrained file built under the seed 100 (`scratch_as_file`) is not that record again (then `scratch_b` would not be the harness's training with other weights);
- the small network pre-trained on U with seed 0 by this experiment's route is not the saved network bit for bit: an entry of its file's archive (the pickled structure, one of the 32 tensors, the version or byte-order entries) has other bytes than the same entry of the saved file (SHA-256 `930f7e7ff8309e8f6742cbb902296e80a9c3b5f285d9ad5ef03004b36530d01c`); the two files themselves cannot have one SHA-256 (section 10, point 17);
- a wider from-scratch gate cell (`scratch` or `scratch_b`, fast, draw 0) has a loss that is not finite, a ceiling by the record's own check (`output_check`), or a mean loss of its last 50 steps above 0.45 (the small network ends at 0.23 to 0.27 there; an arm that does not train ends at 0.6 to 0.9);
- the wider network's first pre-training (U, seed 0; the first job of block P1) has a loss that is not finite or a mean loss of its last 50 steps above 0.31 (the small network ends at 0.256 on U);
- later: a cell that an earlier experiment holds is not that record again (2.5); a reading of block Z does not give its record's scores again; three jobs in a row fail.

The gate's check is `code/lg_tests.py gate` (no PyTorch; it reads the five records and the one file), the stop rule of the first wide pre-training `code/lg_tests.py pregate`. No rate, step count or recipe is changed inside the experiment: if the gate ends the queue, the result is that sentence.

### 3.3 The cut, fixed here

Budget 360 minutes of jobs: the wall seconds of every process of the queue that loaded PyTorch, whatever its end (`logs/queue_jobs.jsonl`, all calls of the queue, the gate's among them; the checks without PyTorch, the tables, and a job that found the machine busy and loaded nothing are not counted). Before the first job of a block the planned minutes of its jobs that have no record are added to the minutes spent; over the budget, that block and every later one are NOT run. Nothing is run in another order, nothing is added. A reading needs three whole draws at both sizes, and the number of draws stands beside every number. Nothing is said by this experiment about what was not run.

### 3.4 The queue

`code/lg_queue.py`, E27d's `dr_queue.py` with this plan: one job at a time at nice 5, one thread, 6 GB of address space; a job starts only while no other process on the machine has PyTorch loaded; it kills nothing that is not its own and LEAVES THE WEIGHT OF ITS SCHEDULING GROUP ALONE (item 16 of `FOR_THE_FINAL_COMPARISON.md`; E27d's queue wrote into `/proc/self/autogroup`, this one does not). A time limit per kind of job: 600 s for a cell, 1,200 s for a cell with twice the steps, 1,800 s for a pre-training, 1,200 s for the readings of one network size, 900 s for the planted tests; a job that passes its limit is ended and counts as failed. It is resumable (a record that is there is not made again; a job that was cut is run again from its start and gives the same record), and never runs as two copies. **No second thread and no second process.** A file `STOP` in the folder ends it after its running job, `PAUSE` holds it.

## 4. The rules of reading (the design's section 4.9, word for word)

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

## 5. What is kept (the design's section 4.10, word for word)

The harness's record and what E27d's cell adds (the loss of every step, the output check, the wider grid, code and addendum
hashes), and new: for each of the ten validation eyes and of the five trained images, **the pixels marked, labelled and both
at every threshold** of the harness's grid, of the wider grid and of 0.01 to 0.99 in steps of 0.01 (103 thresholds; numbers,
no picture, no array of outputs; the counts must give the record's Dice at the chosen threshold again); the network's name
and parameter count, in the record and in its name; the kind of initialisation, its seed and the SHA-256 of its file; seconds
per step and the load average at start and end. For a pre-training: its record, the loss of every step, the network and its
SHA-256. The untrained files of `scratch_b`. No network that saw a real label.

In the record these are `counts` (`thresholds`: the 103 thresholds; `scored`: per validation eye its pixels, its labelled pixels and, per threshold, the pixels marked and the pixels both mark; `trained`: the same for the five trained images; `check`: what the counts gave when they were held against the record), `net`, `net_channels`, `parameters`, `initialisation` (kind, seed, SHA-256 of the file), `init_weights`, `losses`, `loss_not_finite`, `s_per_step`, `load_average_at_start`, `load_average_at_end`, `made_again`. A record is not written unless its counts give the harness's own numbers again: the Dice of every validation eye at the chosen threshold on both grids, and the harness's choice of the threshold with its score on the trained images on both grids.

## 6. The cell's copy and the planted tests (the design's section 4.11)

The code is a copy of `eval/draws/build/code` with the seven declared changes of the design: (1) the network is a field of the job and of the plan (`nets`), registered by name with its parameter count; (2) record names hold the network; (3) the check 'draws 0 to 2' becomes 'the draws and identifiers of the plan block', each still held against `datasets.few_label_draw` and, by the guard, against the training part; (4) the variant `fastlong` (steps factor 2, `scratch` only) and its check; (5) a start of the kind 'untrained' (file, SHA-256, seed, no set, no record); (6) the counts per threshold; (7) the pre-training job and its stop rule. The guard is not changed. Every change is in `log.md` with a diff against E27d's file (`logs/diff_*.txt`); what else differs is said there too (the queue's time limits and its scheduling group; the comparison of the cells made again; block Z's second reading).

Planted tests, each written down with its result in `tests_out/results.json` and `log.md`: the guard refuses a test part, a validation eye in training (also with the new draws) and a moved split; cells, draws, variants, starts, networks and pre-trainings that the plan does not have are refused; a record of another addendum is refused; a start file of another size is refused by its shape; every saved network and every untrained file that is used loads and has the SHA-256 of this text; C2 shares no picture with C1; each `scratch_b` file differs from the native initialisation of its draw; the kept counts give the harness's own two readings again on made-up outputs; the plan has the counts and minutes of section 3.1; the cut rule cuts whole blocks from the end on made-up minutes; in the real folder every job of the plan passes the strict checks of the cell, and the gate's five trainings run up to the harness's first training step and are stopped there (`code/lg_tests_strict.py`: nothing trained, nothing written); the table maker gives the words of section 4 on made-up records with a known truth (`code/lg_tests_tables.py`).

## 7. What it should resolve (the design's section 4.12, word for word; from the small network, known before)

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

## 8. The items of `FOR_THE_FINAL_COMPARISON.md` (the design's section 4.13, word for word)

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

## 9. What it cannot say (the design's section 4.14, word for word)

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

Beside these: it was designed after four experiments on the same ten validation eyes were seen (1.1); and whatever it shows is to be confirmed once, on the test parts, with rules fixed first.

## 10. Where the design left a choice to the builder

Each of these is a choice of the builder of this stage, made before any training and listed for the reader who checks the stage. None adds an arm, a cell, a draw, a rate or a rule.

1. **Block Z as two jobs** (one per network size, eight readings each; planned 120 s and 360 s = the design's 8.0 minutes; limit 1,200 s). The design gives the block and its minutes, not its jobs.
2. **The threshold 'from the 140 real training eyes'** (R5's second reading) is taken as the tree experiment took its reading 2: the harness's own `choose_threshold` on the 140 training eyes with the grid widened by this cell's twelve thresholds (0.002 to 0.998); no validation eye has a say in it.
3. **A network that this experiment pre-trains is read with no label against its own pre-training record** (its threshold, and the demand that the file gives that record's ten scores again), as the saved networks are read against theirs.
4. **A time limit of 1,200 s for a cell with twice the steps** (the design says 600 s for a cell; a wider cell with 1,200 steps is planned at 205 s and a shared machine has run jobs at twice their plan and more). A limit ends a job that hangs; it changes no number.
5. **The cut on a restart inside a block**: when a call of the queue comes back into a block that it left unfinished, the same sum is formed for the jobs of the block that have no record, and the rest of the block is not run if it is over the budget. The design's words ('its jobs that have no record') are read so.
6. **What counts as spent**: every line of the queue's job log but the tables, the checks without PyTorch and a job that found the machine busy before it loaded PyTorch (E27d's queue counted those waits; the design counts 'every process of the queue that loaded PyTorch').
7. **The planted tests with PyTorch are planned at 122 s**, which with the gate's pre-training (240 s) and its one cell of its own (46 s) is the design's 6.8 minutes for G0.
8. **'Each run's best threshold'** (the mark OTHER WORD AT EACH RUN'S BEST THRESHOLD, and 'what each run loses to' its threshold): the threshold of the 103 kept thresholds at which the run's mean Dice over the ten validation eyes is highest. It is read on the scored eyes themselves, so it is a bound and a mark, never a reading; no word is formed from it.
9. **THIN and NEAR** are formed for the words of R1, R2, R3, R4 and R6 by computing the rule ten times, each time with every score taken over the nine other validation eyes (the threshold of a run comes from its five trained images and does not move); they are formed in the same way for the word on D(wider) - D(small) of R4. For R5 no mark is formed: the range of 'the lowest of this project's four minus the highest of the curves' four' without one validation eye is printed (at the networks' own thresholds). **OTHER WORD ON THE WIDER GRID** is the same rule with every score read at the threshold of the wider grid.
10. **Details of the rules where the words leave more than one reading**: in R1 and R2 a draw counts when every cell that the number needs is there at BOTH sizes (the design: 'a draw with a missing cell does not count for either size'), n is the number of such draws and t that of n; G2 is formed with P(n, fast, d). In R3 'the two differences seed by seed' are the means over the draws of the labelled images of S(second draw, seed s) - S(first draw, seed s) for s = 0 and 1. In R4 'the smallest of them' is the smallest of the four across in absolute value; 'with seed 0 alone' is D formed from the four starts of seed 0 (one per set), and likewise seed 1; D(wider) - D(small) is 'larger than each of the four differences inside a kind' in absolute values, and the word is 'larger' where D(wider) - D(small) is above zero and 'smaller' where it is below, D being this project's kind minus the curves'. In R5 'stands apart' is asked of each size by itself, and the two readings of 'scores higher / lower' must have one sign. Every interval over three draws uses t = 4.303.
11. **The made-again comparison uses 28 fields** of the record (the design names per-image Dice and the loss of every step; the others are numbers of the same training: threshold, score on the trained images, both mean losses, the wider grid's reading, the output check, the identifiers).
12. **The harness's `simset.py` is added to the files whose SHA-256 every record carries** (a pre-training reads its set through it).
13. **Where a rule of section 4 names a word for one outcome only**, the other outcome is worded as the rules of evidence of the project ask ('no difference shown', never 'does not'): in R5, 'not shown to stand apart from random curves with no label at that size', with both gaps beside it; for D(wider) - D(small) of R4, 'no change of the difference between the kinds shown with the wider network at that rate', with the largest of its half width, 0.010 and the four differences inside a kind beside it. Where fewer than three whole draws have the cells a number needs, the tables say 'not read' and which draws are whole.
14. **The planted tests with PyTorch are the gate's first job, and a job that has its record is not run again**: where they hold on the code and the addendum as they lie (the builder ran them under this text), the gate does not run them a second time; a change to any file of the code makes them run again. What the builder ran by hand (about two minutes of processes with PyTorch loaded, nothing trained) was no process of the queue and is not counted in the budget.
15. **The gate is the queue's first block.** `lg_queue.py --gate` runs block G0 alone and ends; the whole queue runs the jobs of G0 that have no record before anything else, and nothing after G0 unless the gate's check holds on the code and the addendum as they lie.
16. **Not copied from E27d's folder**: its table maker, its second computation, its answer and recount scripts (`dr_tables.py`, `dr_check.py`, `dr_answer.py`, `dr_finish.py`, `dr_recount*.py`, `dr_tests_tables.py`, `fd_tables.py`) and its start script: they compute E27d's rules, which are not this experiment's. This experiment's table maker is `code/lg_tables.py`; it writes its own SHA-256 into its output. The second computation by separate code is the work of the stage that reads the records.
17. **The gate holds the saved NETWORK, not the SHA-256 of the saved file.** The design's stop rule reads 'is not the saved file (SHA-256 930f7e7f…)'. `torch.save` writes the name of the file, without its ending, as the folder of every entry of the archive that it makes, so a network written as `larger__precheck__U__octa500_3m__unet__s0.pt` cannot have the SHA-256 of `tbt__tbt_U_g1lumen_units_inner__octa500_3m__unet__s0.pt`, whatever its weights. The reader of this stage tried it before this text was fixed: the saved network, loaded and saved again under the gate's file name, has another SHA-256 (`7eccc42a…`) and the same 38 entries. The gate's check (`lg_tests.archive_entries`) therefore holds every entry of the archive, without that folder name, against the same entry of the saved file, byte for byte; a network with one weight moved by one step of float32 is refused (two planted checks in the section `weights`). This corrects a rule that no file of another name could have met; it widens nothing: a network that differs from the saved one in any bit of any tensor ends the queue as before.

## 11. What was known, and what was run, before this text was fixed

- Known: everything in section 1 and the design.
- Run by this stage before the text was fixed: NO TRAINING of any kind, no timing run, no pilot. Without PyTorch: the making and the check of the second curve set (`code/lg_make_c2.py`); this file's generator (`code/lg_make_addendum.py`: the draws, the fingerprints of the four sets, the SHA-256 of the files); listings of field names of four earlier validation-part records and of the training-side fields of the two development records of the curve networks. With PyTorch loaded and nothing trained: `code/lg_make_untrained.py` (thirteen untrained networks built under their seeds and saved; no picture opened); and the planted tests of the next point, against earlier copies of this text (five, written between 18:22 and 18:38 UTC to try the code against its plan block and to correct the text; `log.md` names each by its SHA-256 with the tests that ran under it; no training has run under any, and this text replaces them). Two of those tests read real pictures through the guard and train on none: the refusals of `lg_tests_torch.py` load the training and the validation part, as E27d's did, and ONE of them runs the saved small network `C1_s0` over the ten validation eyes to show that the reading is refused against the record of `C1_s1` (the scores are held against that record inside the function; none was printed or kept); `lg_tests_strict.py` loads the five images of draw 0 and the validation part for the gate's jobs and stops each job at the harness's first training step. No score of a validation eye was printed or kept by any of this.
- Run by the independent reader of this stage before this text was fixed (`larger/preflight/`, 4 December 2026, 18:43 to 19:05 UTC), in a copy of the code: the planted tests without PyTorch; `lg_tests_torch.py` and `lg_tests_strict.py` (PyTorch loaded, NOTHING TRAINED; they read the real TRAINING and VALIDATION pictures through the guard as the builder's runs did, and one of them runs the saved network `C1_s0` over the ten validation eyes for a refusal; no score of a validation eye was printed or kept); the saved small network `U_s0` loaded and saved again under two file names (no picture); the gate's check on made-up records. The text that this one replaces (SHA-256 `0c179ff333b52a3e059f7c7611a88f6d58252c3776559f4eff3515782a502a18`, fixed at 18:40 UTC) differs from it in the wording of the gate's third stop rule (sections 2.3, 3.1 and 3.2, and section 10, point 17) and in this point; no training ran under it.
- Run after the text was fixed and before any training, the PLANTED TESTS of this copy of the code: `lg_tests.py guards plan queue` (no PyTorch), `lg_tests_tables.py` (no PyTorch, made-up records), `lg_tests_torch.py` and `lg_tests_strict.py` (PyTorch loaded, `train.fit` replaced by a function that raises: no training; they read real TRAINING and VALIDATION pictures through the guard, as said above, and train on none; nothing is written into `runs/` or `weights/`). Their results are in `tests_out/results.json` and in `log.md`.
- NOT run by the builder: the gate (its five trainings, among them the first trainings of this experiment on real images) and everything after it. The gate is run by a colleague after an independent reader has seen this text: `code/lg_gate.sh`; the whole queue: `code/lg_start.sh`.

## 12. The plan block

The queue (`code/lg_queue.py`), the functions that run a job (`code/fd_core.py`) and the table maker (`code/lg_tables.py`) take the jobs, their order and every number below from this block and from nowhere else. Start of the gate alone, and of the whole queue (each detached, in a session of its own, with its own log; `bash code/lg_gate.sh` and `bash code/lg_start.sh` look for notes from the coordinator, run the planted tests without PyTorch and then one of these two lines; the second does not start before the gate holds):

    cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/larger/preflight
    setsid nohup /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python -I -B code/lg_queue.py --gate >> logs/queue.out 2>&1 < /dev/null &
    setsid nohup /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python -I -B code/lg_queue.py >> logs/queue.out 2>&1 < /dev/null &

(`--dry-run` lists the jobs, the blocks and their minutes; a file `STOP` in the folder ends the queue after its running job, `PAUSE` holds it; started again it goes on from its records; a second copy is refused.) `known_before` repeats, for the tables, numbers that were known when this text was fixed (section 1.1); nothing of it is a result of this experiment.

<!-- PLAN-JSON-BEGIN -->
```json
{
 "experiment": "E35",
 "design": {
  "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/e35_design/judge/design.md",
  "sha256": "b2ee8f9c2059639549d698fcd0c3aa264a816c1ce660b73086b49b3f5e56c5cd",
  "facts": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/e35_design/scout/facts.md",
  "facts_sha256": "917c7276bcad933f7fd462ee4d3283d574a1a33a507d239d8d51790dbb0cf7fa"
 },
 "first_addendum_sha256": "83fdcc91976573661a42b2820d7e011448468e20cfe5a6aaf0f288628fb4c20b",
 "second_addendum_sha256": "0df52a6dc423f4b83f8d86eceacc6ae8dd3231bbbc20908c554cf5177daf6794",
 "third_addendum_sha256": "0bbb0227df0e2b64f8dcc6e97d91eaeacb7d30609126f7e50f2cd8149d365c3d",
 "fourth_addendum_sha256": "a1f381caf6b2a68a956889b0ffd339c536c01fb4ca31c0e5db9772c6551881f0",
 "tests": [
  "octa500_3m"
 ],
 "k": 5,
 "nets": {
  "unet": {
   "channels": [
    16,
    32,
    64
   ],
   "parameters": 118305,
   "what": "the harness's small U-Net, models.SmallUNet((16, 32, 64))"
  },
  "unet_w32": {
   "channels": [
    32,
    64,
    128
   ],
   "parameters": 471617,
   "what": "the same class with twice the widths, models.SmallUNet((32, 64, 128)); registered by name in the experiment's process"
  }
 },
 "net_order": [
  "unet_w32",
  "unet"
 ],
 "inits": [
  "scratch",
  "scratch_b",
  "U_s0",
  "U_s1",
  "N_s0",
  "N_s1",
  "C1_s0",
  "C1_s1",
  "C2_s0",
  "C2_s1"
 ],
 "sim_sets": {
  "U": {
   "kind": "project",
   "draw_of_its_kind": 1,
   "folder": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/build/sets/U/g1lumen_units_inner",
   "fingerprint": "c2d8ab1401a39b90cbe8a239f6cc761a",
   "n_train": 87,
   "n_select": 9,
   "what": "this project's set U of the tree experiment (engine as it is, 24 eyes 6501 to 6524, large-vessel label cut by lumen)"
  },
  "N": {
   "kind": "project",
   "draw_of_its_kind": 2,
   "folder": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/verify/work/null2/sets/U/g1lumen_units_inner",
   "fingerprint": "2b2e93b027b02dcaf248d7402cd27f41",
   "n_train": 87,
   "n_select": 9,
   "what": "this project's null set: the same eyes and trees as U; capillary bed, added traits and noise drawn again (the tree experiment's check)"
  },
  "C1": {
   "kind": "curves",
   "draw_of_its_kind": 1,
   "folder": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/simsets/null_curves",
   "fingerprint": "28e5347a35c0a5c411b57ba482437c3c",
   "n_train": 270,
   "n_select": 30,
   "what": "random curves, seed 20261203 (the harness's null set, make_null_set.py)"
  },
  "C2": {
   "kind": "curves",
   "draw_of_its_kind": 2,
   "folder": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/larger/preflight/sets/null_curves_b",
   "fingerprint": "cd197f011a37e12ce63b9c7237c84c29",
   "n_train": 270,
   "n_select": 30,
   "what": "random curves, second draw, seed 20261204, made by this experiment with the same function"
  }
 },
 "starts": {
  "octa500_3m": {
   "unet": {
    "U_s0": {
     "origin": "saved",
     "set": "U",
     "seed": 0,
     "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/build/weights/tbt__tbt_U_g1lumen_units_inner__octa500_3m__unet__s0.pt",
     "sha256": "930f7e7ff8309e8f6742cbb902296e80a9c3b5f285d9ad5ef03004b36530d01c",
     "record": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/build/runs/tbt__tbt_U_g1lumen_units_inner__octa500_3m__unet__s0.json",
     "record_kind": "tree_builder",
     "zero_threshold": 0.1
    },
    "U_s1": {
     "origin": "saved",
     "set": "U",
     "seed": 1,
     "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/build/weights/tbt__tbt_U_g1lumen_units_inner__octa500_3m__unet__s1.pt",
     "sha256": "7e0a5730f328da9ae17a9b47142719fde271b5967cfa0fc16acaf472f7a94709",
     "record": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/build/runs/tbt__tbt_U_g1lumen_units_inner__octa500_3m__unet__s1.json",
     "record_kind": "tree_builder",
     "zero_threshold": 0.1
    },
    "N_s0": {
     "origin": "saved",
     "set": "N",
     "seed": 0,
     "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/verify/work/trainings/null2_octa500_3m_s0.pt",
     "sha256": "cf06242062317491bfc9d1e7794295d56a4a765d4d2df7d8e1ce1edd1a35bf5b",
     "record": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/verify/work/trainings/null2_octa500_3m_s0.json",
     "record_kind": "tree_check",
     "zero_threshold": 0.2
    },
    "N_s1": {
     "origin": "saved",
     "set": "N",
     "seed": 1,
     "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/verify/work/trainings/null2_octa500_3m_s1.pt",
     "sha256": "918e8beb730e8735a38a69edad356edb34e2b4a3454e55133ec0fd48a30e5080",
     "record": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/verify/work/trainings/null2_octa500_3m_s1.json",
     "record_kind": "tree_check",
     "zero_threshold": 0.2
    },
    "C1_s0": {
     "origin": "saved",
     "set": "C1",
     "seed": 0,
     "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/weights/nullcurves__octa500_3m__unet__s0.pt",
     "sha256": "c9d013eb79b65d70d31870cdb7c5375c695b4b60908d500490a11e5379acf951",
     "record": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/runs_dev/dev__sim__nullcurves__octa500_3m__unet__s0.json",
     "record_kind": "harness_dev",
     "zero_threshold": 0.45
    },
    "C1_s1": {
     "origin": "saved",
     "set": "C1",
     "seed": 1,
     "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/weights/nullcurves__octa500_3m__unet__s1.pt",
     "sha256": "7a794b8c4a77cb64ca06eb80c1d55187fc339eb4b5f62d7a63c92deee373e627",
     "record": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/runs_dev/dev__sim__nullcurves__octa500_3m__unet__s1.json",
     "record_kind": "harness_dev",
     "zero_threshold": 0.45
    },
    "C2_s0": {
     "origin": "made",
     "set": "C2",
     "seed": 0
    },
    "C2_s1": {
     "origin": "made",
     "set": "C2",
     "seed": 1
    }
   },
   "unet_w32": {
    "U_s0": {
     "origin": "made",
     "set": "U",
     "seed": 0
    },
    "U_s1": {
     "origin": "made",
     "set": "U",
     "seed": 1
    },
    "N_s0": {
     "origin": "made",
     "set": "N",
     "seed": 0
    },
    "N_s1": {
     "origin": "made",
     "set": "N",
     "seed": 1
    },
    "C1_s0": {
     "origin": "made",
     "set": "C1",
     "seed": 0
    },
    "C1_s1": {
     "origin": "made",
     "set": "C1",
     "seed": 1
    },
    "C2_s0": {
     "origin": "made",
     "set": "C2",
     "seed": 0
    },
    "C2_s1": {
     "origin": "made",
     "set": "C2",
     "seed": 1
    }
   }
  }
 },
 "untrained": {
  "unet": {
   "scratch_b": {
    "0": {
     "seed": 7000,
     "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/larger/build/untrained/untrained__unet__seed7000.pt",
     "sha256": "bf0174387b94ed49bf153752e014fcafa14d30bef9fd00047c6de84f44368a1f"
    },
    "1": {
     "seed": 7001,
     "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/larger/build/untrained/untrained__unet__seed7001.pt",
     "sha256": "34b0caa5bec84d104d04ce6c4e87a5cc06630eaf38a8d23453c0e3df9f3bfeb3"
    },
    "2": {
     "seed": 7002,
     "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/larger/build/untrained/untrained__unet__seed7002.pt",
     "sha256": "ee658ff44b112b38e60cebc7aad6e4a6dd8392bd5429151dbd698fbaf4fc8540"
    },
    "3": {
     "seed": 7003,
     "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/larger/build/untrained/untrained__unet__seed7003.pt",
     "sha256": "fb48446a1175a6aa4256187819c6799b5b9017d267c6ea4802cafec7197873b1"
    },
    "4": {
     "seed": 7004,
     "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/larger/build/untrained/untrained__unet__seed7004.pt",
     "sha256": "f534f19e2fa1d0d523c1db3105f3b69e4b32bd93d98b42319e079a5e0f9c41e7"
    },
    "5": {
     "seed": 7005,
     "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/larger/build/untrained/untrained__unet__seed7005.pt",
     "sha256": "7a357f9d95995f776b1d7cb1ef78fe0c0acb4b89e487b352ffef45ba786a8aa0"
    }
   },
   "scratch_as_file": {
    "0": {
     "seed": 100,
     "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/larger/build/untrained/untrained__unet__seed100.pt",
     "sha256": "903d865144c2344c7499a215faadf43c98d2112ac6250e1ac2dc8aa9425d6539"
    }
   }
  },
  "unet_w32": {
   "scratch_b": {
    "0": {
     "seed": 7000,
     "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/larger/build/untrained/untrained__unet_w32__seed7000.pt",
     "sha256": "c0df6ffa2805a3897dfa5ef25b32e607f047b7e9508f76713884661cc6926042"
    },
    "1": {
     "seed": 7001,
     "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/larger/build/untrained/untrained__unet_w32__seed7001.pt",
     "sha256": "ed3220553941a5e58adafe94ee84d50a4b7e4b2cb180decea317b6e0be824268"
    },
    "2": {
     "seed": 7002,
     "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/larger/build/untrained/untrained__unet_w32__seed7002.pt",
     "sha256": "9c7608a300d2bafb5884cd91ff2a9558699bd16d6c065569ccb6b3b8d722b9d2"
    },
    "3": {
     "seed": 7003,
     "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/larger/build/untrained/untrained__unet_w32__seed7003.pt",
     "sha256": "79a19fb66208ea39d9ecf7e8c19d32bc286d48f8477d5915dbf50cee287ed768"
    },
    "4": {
     "seed": 7004,
     "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/larger/build/untrained/untrained__unet_w32__seed7004.pt",
     "sha256": "c06e8fd2003aa96682c0dea28dd3fb92dc3cf1e6e88250ea39d4a214d0ca749f"
    },
    "5": {
     "seed": 7005,
     "file": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/larger/build/untrained/untrained__unet_w32__seed7005.pt",
     "sha256": "d54818d836c8839f7c0b23b0bb7992f61184991f68df1b3350663343a034463c"
    }
   }
  }
 },
 "draws": [
  0,
  1,
  2,
  3,
  4,
  5
 ],
 "steps": {
  "5": 600
 },
 "window_px": 64,
 "batch": 4,
 "lr_scratch": 0.002,
 "lr_finetune": 0.0003,
 "seed_base": 100,
 "threads": 1,
 "pretraining": {
  "steps": 2000,
  "lr": 0.002,
  "window_px": 96,
  "batch": 4,
  "seeds": [
   0,
   1
  ],
  "threshold_from": "the last tenth of the set's sorted pictures",
  "scored": "the ten validation eyes"
 },
 "variants": {
  "fast": {
   "what": "every arm at 0.002, the harness's rate of training from scratch; 600 steps",
   "steps_factor": 1,
   "lr_scratch": 0.002,
   "lr_pretrained": 0.002,
   "inits": "all"
  },
  "slow": {
   "what": "every arm at 0.0003, the harness's rate of training further; 600 steps",
   "steps_factor": 1,
   "lr_scratch": 0.0003,
   "lr_pretrained": 0.0003,
   "inits": "all"
  },
  "fastlong": {
   "what": "training from scratch at 0.002 with twice the steps: the harness's schedule over 1,200 steps",
   "steps_factor": 2,
   "lr_scratch": 0.002,
   "lr_pretrained": 0.002,
   "inits": [
    "scratch"
   ]
  }
 },
 "blocks": [
  {
   "name": "G0: the gate",
   "group": "G0",
   "kind": "gate",
   "test": "octa500_3m",
   "jobs": [
    {
     "kind": "few",
     "variant": "fast",
     "draw": 0,
     "init": "scratch",
     "net": "unet"
    },
    {
     "kind": "few",
     "variant": "fast",
     "draw": 0,
     "init": "scratch_as_file",
     "net": "unet"
    },
    {
     "kind": "pre",
     "set": "U",
     "seed": 0,
     "net": "unet"
    },
    {
     "kind": "few",
     "variant": "fast",
     "draw": 0,
     "init": "scratch",
     "net": "unet_w32"
    },
    {
     "kind": "few",
     "variant": "fast",
     "draw": 0,
     "init": "scratch_b",
     "net": "unet_w32"
    }
   ]
  },
  {
   "name": "P1: the pre-trainings",
   "group": "P1",
   "kind": "pre",
   "test": "octa500_3m",
   "jobs": [
    [
     "U",
     0,
     "unet_w32"
    ],
    [
     "C1",
     0,
     "unet_w32"
    ],
    [
     "N",
     0,
     "unet_w32"
    ],
    [
     "C2",
     0,
     "unet_w32"
    ],
    [
     "U",
     1,
     "unet_w32"
    ],
    [
     "C1",
     1,
     "unet_w32"
    ],
    [
     "N",
     1,
     "unet_w32"
    ],
    [
     "C2",
     1,
     "unet_w32"
    ],
    [
     "C2",
     0,
     "unet"
    ],
    [
     "C2",
     1,
     "unet"
    ]
   ]
  },
  {
   "name": "Z: no label, eight networks of each size",
   "group": "Z",
   "kind": "zero",
   "test": "octa500_3m",
   "nets": [
    "unet_w32",
    "unet"
   ],
   "inits": [
    "U_s0",
    "U_s1",
    "N_s0",
    "N_s1",
    "C1_s0",
    "C1_s1",
    "C2_s0",
    "C2_s1"
   ]
  },
  {
   "name": "A5: fast, draws 0-2, both sizes: scratch, scratch_b, the eight starts",
   "group": "A5",
   "test": "octa500_3m",
   "k": 5,
   "draws": [
    0,
    1,
    2
   ],
   "nets": [
    "unet_w32",
    "unet"
   ],
   "cells": [
    [
     "fast",
     "scratch"
    ],
    [
     "fast",
     "scratch_b"
    ],
    [
     "fast",
     "U_s0"
    ],
    [
     "fast",
     "U_s1"
    ],
    [
     "fast",
     "N_s0"
    ],
    [
     "fast",
     "N_s1"
    ],
    [
     "fast",
     "C1_s0"
    ],
    [
     "fast",
     "C1_s1"
    ],
    [
     "fast",
     "C2_s0"
    ],
    [
     "fast",
     "C2_s1"
    ]
   ]
  },
  {
   "name": "L5: fastlong, draws 0-2, both sizes: scratch",
   "group": "L5",
   "test": "octa500_3m",
   "k": 5,
   "draws": [
    0,
    1,
    2
   ],
   "nets": [
    "unet_w32",
    "unet"
   ],
   "cells": [
    [
     "fastlong",
     "scratch"
    ]
   ]
  },
  {
   "name": "A5b: fast, draws 3-5, both sizes: scratch, scratch_b, U_s0, U_s1, N_s0, N_s1",
   "group": "A5b",
   "test": "octa500_3m",
   "k": 5,
   "draws": [
    3,
    4,
    5
   ],
   "nets": [
    "unet_w32",
    "unet"
   ],
   "cells": [
    [
     "fast",
     "scratch"
    ],
    [
     "fast",
     "scratch_b"
    ],
    [
     "fast",
     "U_s0"
    ],
    [
     "fast",
     "U_s1"
    ],
    [
     "fast",
     "N_s0"
    ],
    [
     "fast",
     "N_s1"
    ]
   ]
  },
  {
   "name": "S5q: slow, draws 0-2, both sizes: the eight starts",
   "group": "S5q",
   "test": "octa500_3m",
   "k": 5,
   "draws": [
    0,
    1,
    2
   ],
   "nets": [
    "unet_w32",
    "unet"
   ],
   "cells": [
    [
     "slow",
     "U_s0"
    ],
    [
     "slow",
     "U_s1"
    ],
    [
     "slow",
     "N_s0"
    ],
    [
     "slow",
     "N_s1"
    ],
    [
     "slow",
     "C1_s0"
    ],
    [
     "slow",
     "C1_s1"
    ],
    [
     "slow",
     "C2_s0"
    ],
    [
     "slow",
     "C2_s1"
    ]
   ]
  },
  {
   "name": "S5s: slow, draws 0-2, both sizes: scratch, scratch_b",
   "group": "S5s",
   "test": "octa500_3m",
   "k": 5,
   "draws": [
    0,
    1,
    2
   ],
   "nets": [
    "unet_w32",
    "unet"
   ],
   "cells": [
    [
     "slow",
     "scratch"
    ],
    [
     "slow",
     "scratch_b"
    ]
   ]
  }
 ],
 "gate": {
  "scratch_loss_last_max": 0.45,
  "pretraining_loss_last_max": 0.31,
  "first_wide_pretraining": [
   "U",
   0,
   "unet_w32"
  ],
  "pretraining_check": {
   "set": "U",
   "seed": 0,
   "net": "unet",
   "sha256": "930f7e7ff8309e8f6742cbb902296e80a9c3b5f285d9ad5ef03004b36530d01c"
  },
  "planted_cell_record": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/draws/build/runs/draws__fast__octa500_3m__unet__k5__d0__scratch.json"
 },
 "made_again": {
  "net": "unet",
  "draws": [
   0,
   1,
   2
  ],
  "variants": [
   "fast",
   "slow"
  ],
  "records": {
   "octa500_3m": {
    "scratch": {
     "folder": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/draws/build/runs",
     "name": "draws__{variant}__octa500_3m__unet__k5__d{draw}__scratch"
    },
    "U_s0": {
     "folder": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/draws/build/runs",
     "name": "draws__{variant}__octa500_3m__unet__k5__d{draw}__U_s0"
    },
    "U_s1": {
     "folder": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/draws/build/runs",
     "name": "draws__{variant}__octa500_3m__unet__k5__d{draw}__U_s1"
    },
    "N_s0": {
     "folder": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/draws/build/runs",
     "name": "draws__{variant}__octa500_3m__unet__k5__d{draw}__null_s0"
    },
    "N_s1": {
     "folder": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/draws/build/runs",
     "name": "draws__{variant}__octa500_3m__unet__k5__d{draw}__null_s1"
    },
    "C1_s0": {
     "folder": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_equal/build/runs",
     "name": "fewequal__{variant}__octa500_3m__unet__k5__d{draw}__nullcurves"
    },
    "C1_s1": {
     "folder": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_equal/build/runs",
     "name": "fewequal__{variant}__octa500_3m__unet__k5__d{draw}__nullcurves_t2"
    }
   }
  }
 },
 "primary": {
  "octa500_3m": "dice"
 },
 "scored_ids": {
  "octa500_3m": [
   "10441",
   "10442",
   "10443",
   "10444",
   "10445",
   "10446",
   "10447",
   "10448",
   "10449",
   "10450"
  ]
 },
 "draw_ids": {
  "octa500_3m": {
   "5": [
    [
     "10304",
     "10314",
     "10360",
     "10375",
     "10405"
    ],
    [
     "10301",
     "10313",
     "10357",
     "10395",
     "10435"
    ],
    [
     "10348",
     "10353",
     "10370",
     "10390",
     "10405"
    ],
    [
     "10314",
     "10357",
     "10363",
     "10382",
     "10431"
    ],
    [
     "10400",
     "10407",
     "10409",
     "10416",
     "10440"
    ],
    [
     "10306",
     "10353",
     "10384",
     "10421",
     "10434"
    ]
   ]
  }
 },
 "floors": {
  "octa500_3m": 0.01
 },
 "budget_minutes": 360,
 "planned_seconds": {
  "cell": {
   "unet": 46,
   "unet_w32": 108
  },
  "cell_fastlong": {
   "unet": 80,
   "unet_w32": 205
  },
  "pre": {
   "unet": 240,
   "unet_w32": 630
  },
  "zero": {
   "unet": 120,
   "unet_w32": 360
  },
  "tests": 122
 },
 "time_limit_s": {
  "cell": 600,
  "cell_fastlong": 1200,
  "pre": 1800,
  "zero": 1200,
  "tests": 900
 },
 "reading": {
  "t": {
   "6": 2.571,
   "5": 2.776,
   "4": 3.182,
   "3": 4.303
  },
  "floor": 0.01,
  "trained_out_below": 0.005,
  "small": "unet",
  "wider": "unet_w32",
  "scratch_starts": [
   "scratch",
   "scratch_b"
  ],
  "project_starts": [
   "U_s0",
   "U_s1",
   "N_s0",
   "N_s1"
  ],
  "curve_starts": [
   "C1_s0",
   "C1_s1",
   "C2_s0",
   "C2_s1"
  ],
  "kinds": {
   "project": [
    "U",
    "N"
   ],
   "curves": [
    "C1",
    "C2"
   ]
  },
  "q1_draws": [
   0,
   1,
   2,
   3,
   4,
   5
  ],
  "q2_draws": [
   0,
   1,
   2
  ],
  "every_sentence": "five labels, OCTA-500 validation part, large-vessel label, 0.12 and 0.47 million parameters"
 },
 "thresholds_kept": {
  "harness_grid": [
   0.05,
   0.1,
   0.15,
   0.2,
   0.25,
   0.3,
   0.35,
   0.4,
   0.45,
   0.5,
   0.55,
   0.6,
   0.65,
   0.7,
   0.75,
   0.8,
   0.85,
   0.9,
   0.95
  ],
  "wider_grid_adds": [
   0.002,
   0.005,
   0.01,
   0.02,
   0.03,
   0.04,
   0.96,
   0.97,
   0.98,
   0.99,
   0.995,
   0.998
  ],
  "fine_grid": "0.01 to 0.99 in steps of 0.01",
  "number": 103
 },
 "known_before": {
  "what": "numbers that were known when this text was fixed (the design quotes them from the validation-part records of E27c and E27d); nothing of it is a result of this experiment",
  "small_network_gain_per_draw_fast_k5": [
   0.014,
   0.0231,
   0.0261
  ],
  "small_network_gain_mean_and_sd_fast_k5": [
   0.0211,
   0.0063
  ],
  "small_network_scratch_per_draw_fast_k5": [
   0.8864,
   0.878,
   0.8686
  ],
  "small_network_four_project_starts_per_draw_fast_k5": [
   0.9004,
   0.9011,
   0.8948
  ],
  "small_network_project_minus_C1_k5": {
   "fast": 0.0015,
   "slow": 0.0165
  },
  "third_experiment_project_minus_curves_slow_k5": [
   0.0136,
   0.0194
  ],
  "small_network_two_draws_of_the_project_set_after_labels_at_most": 0.0016,
  "small_network_two_seeds_of_the_curves_after_labels": [
   0.0024,
   0.0058
  ],
  "small_network_end_loss": {
   "scratch_fast_k5": [
    0.23,
    0.27
   ],
   "scratch_slow": [
    0.64,
    0.83
   ],
   "pretraining_on_U_s0": 0.2563,
   "pretraining_on_C1_s0": 0.5884,
   "pretraining_on_C1_s1": 0.5785
  },
  "zero_label_small_network": {
   "U_s0": {
    "threshold": 0.1,
    "dice": 0.8662933887468542,
    "reading_2_threshold": 0.4,
    "reading_2_dice": 0.8711717101698799
   },
   "U_s1": {
    "threshold": 0.1,
    "dice": 0.8664228448982259,
    "reading_2_threshold": 0.3,
    "reading_2_dice": 0.867951667879382
   },
   "N_s0": {
    "threshold": 0.2,
    "dice": 0.8713833117316128,
    "reading_2_threshold": 0.5,
    "reading_2_dice": 0.8729516396036617
   },
   "N_s1": {
    "threshold": 0.2,
    "dice": 0.8714751313137364,
    "reading_2_threshold": 0.5,
    "reading_2_dice": 0.8738585906739103
   }
  }
 }
}
```
<!-- PLAN-JSON-END -->
