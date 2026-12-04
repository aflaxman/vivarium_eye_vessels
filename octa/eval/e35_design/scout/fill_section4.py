"""E35 scout: puts section 4 into facts.md (the tables come from tables.txt, which table.py wrote from the m_*.json files)."""
from pathlib import Path

S = Path(__file__).resolve().parent
t = (S / "tables.txt").read_text()
timing = t.split("\nPROBES", 1)[0].strip()
probes = "\n".join(t.split("\nPROBES", 1)[1].split("\nPRODUCTS", 1)[0].strip().splitlines()[1:])

SECTION = f"""## 4. What a larger network costs here

### 4.1 How each network was made

All with the harness's own class and nothing else changed (same blocks, same normalisation in 4 groups, PyTorch's own
initialisation under the seed); `scout/probe.py`.

| | made by | parameters |
|---|---|---|
| as it is | `models.SmallUNet((16, 32, 64))` | 118,305 |
| about 4 times | `models.SmallUNet((32, 64, 128))`: every width doubled | 471,617 (3.99 times) |
| about 10 times | `models.SmallUNet((48, 96, 192))`: every width tripled | 1,059,937 (8.96 times) |
| (nearer to 10, timed only) | `models.SmallUNet((52, 104, 208))` | 1,243,737 (10.51 times) |
| about 25 times | `models.SmallUNet((80, 160, 320))`: every width times five | 2,941,601 (24.86 times) |
| (depth instead of width, timed only) | one more pooling, widths 16, 32, 64, 128 (`DeeperUNet` in `probe.py`; not a class of the harness) | 487,713 (4.12 times) |

### 4.2 How it was measured

One process per run, one thread (`OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `OCTA_EVAL_THREADS=1`, `torch.set_num_threads(1)`),
`nice -n 5`, under `( ulimit -v 6000000; timeout 300 ... )`, one at a time (`drive.sh`, `drive2.sh`, `drive3.sh`, `drive4.sh`;
`driver.log` has every start and end with the load averages). Pictures: the 87 training pictures of the simulated set U with
its `large` label, read with the harness's `simset.load`. No real picture was loaded; the guard was installed in every
process. Windows, augmentation, loss, optimiser and schedule are the harness's own functions in the order of `train.fit`:
the loop is `fit` line for line with a stop, batch 4, peak rate 0.002, the schedule of a run of 2,000 steps (warm-up of
100 steps), seed 0. That it is the recipe: the small network's mean loss of the first 20 steps is 1.3323130071163178, the
number in the record of the saved network U_s0, to the last digit. A step is timed from the drawing of its four windows
to the end of the optimiser's step, as `fit` counts its time; the first five steps of a process are left out. Peak
memory is the largest resident size of the process; it holds the 87 pictures (384 to 387 MB before the first step).
The runs `p96_*` are the probes of 4.4 and give the time at 96 px as well. Every run ended with exit status 0; none came
near the limit of memory.

### 4.3 Seconds per step and peak memory

{timing}

To read it:
- **The machine was shared the whole time** (4.6), and the time of one step moves with it: within one run the tenth and
  the ninetieth percentile lie 20 to 50 % apart. The same network cost more when more other work ran (width 48 at 96 px,
  one thread: 0.579, 0.691, 0.617, 0.555 s in four runs).
- **Short runs read high.** The small network at 64 px: 0.082 s over 40 steps, 0.055 s over 295 steps (the experiments'
  own records: 0.043 to 0.075 s, section 1.2). The rows `*_long` are the ones to use at 64 px. At 96 px the small network's
  0.107 s is what its saved pre-trainings took (198 to 255 s for 2,000 steps: 0.099 to 0.128 s).
- **Width 52 against width 48**, back to back at 96 px: 0.823 and 0.833 s against 0.617 and 0.555 s: 1.3 to 1.5 times the
  time for 1.17 times the parameters. (A likely reason, not verified: the library computes in blocks of 16 channels, and
  48, 96 and 192 are whole blocks.) Width 48 is the cheaper 'about ten times'.
- **One more level instead of double width** (both about 4 times the parameters): 0.174 s at 96 px and 0.102 s at 64 px
  under a load of 3.4 to 3.6, against 0.285 s and 0.150 s for width 32.
- **Memory is no limit:** 0.52 to 0.85 GB at the peak, of which 0.38 GB is PyTorch and the 87 pictures. A set of 450
  pictures (the earlier simulator's) holds about 0.5 GB more in the harness's lists (an estimate from the size of a
  picture; not measured).

What the means make of the recipe (products, not measurements; one thread, this shared machine):

| network | one pre-training: 2,000 steps at 96 px | a cell at 64 px, training alone: k = 1 (500 steps) | k = 5 (600) | k = 20 (1,000) |
|---|---|---|---|---|
| as it is | 3.6 min (2000 x 0.107) | 28 s (x 0.055) | 33 s | 55 s |
| widths 32, 64, 128 (4 times) | 9.5 min (x 0.285) | 75 s (x 0.150) | 90 s | 150 s |
| widths 48, 96, 192 (9 times) | 19.3 min (x 0.579) | 143 s (x 0.287) | 172 s | 287 s |
| widths 80, 160, 320 (25 times) | 52.5 min (x 1.575) | 344 s (x 0.689) | 413 s | 689 s |

Beside the training a cell's job has a start and a scoring (the k trained images at 19 thresholds and the validation
part, each whole picture through the network): 6 to 8 s for the small network (38, 44, 69 s per job against 22 to 35, 26 to
41 and 43 to 75 s of training). For a larger network the scoring was not measured. The queues of the experiments end a job
after 600 s; the largest network's cell at k = 20 would pass that. A pre-training is needed for every size, set, test and
seed (section 1.1); the Giarratano pre-training uses windows of 88 px.

### 4.4 The probes: the first steps of the pre-training recipe

One probe per network: the recipe as the experiments used it (2,000 steps planned at 0.002, so the rate climbs to its peak
over the first 100 steps), stopped after 300 steps or 4 minutes. Every network sees the same pictures, windows and
augmentations in the same order (they come from the seed, not from the network). Mean loss per block of 20 steps:

{probes}

- **The loss falls for every size, and faster at the start the wider the network.** After 140 steps: 0.705 (as it is),
  0.548, 0.487, 0.463. The three networks that reached 300 steps are level there (steps 241 to 300: 0.40 to 0.41 as it is,
  0.42 to 0.47 for width 32, 0.40 to 0.41 for width 48).
- **Nothing unstable was seen:** no loss that is not finite; the largest rise from one block of 20 steps to the next is
  0.012, 0.026 and 0.026 for the first three and none for the largest; the gradient norm is largest in the first block (5.8
  to 16.4) and 0.7 to 1.6 from step 100 on.
- **The largest network got 153 steps into its 4 minutes**: 53 steps at the full rate. Its last 13 steps (141 to 153) have
  a mean loss of 0.526 after 0.463; the small network has 0.626 and width 48 has 0.512 over steps 141 to 160, on the same
  windows.
- **What a probe of this length cannot say:** where each size ends after 2,000 steps, how it scores, whether 2,000 steps
  on 87 pictures is too few or too many for a network of 1 to 3 million parameters, and anything about training further on
  real images (only simulated pictures were used here). The loss of the last steps is on training windows, not on held-out
  pictures.
- A second process with the same seed gave the same losses to the last digit for width 48 too (first 20 steps
  1.2438913851976394 in `p96_w48` and in `t96_w48_1thr_b`).

### 4.5 Two threads (width 48)

| window | one thread | two threads | factor | when |
|---|---|---|---|---|
| 96 px | 0.691 s | 0.502 s | 1.38 | back to back, 17:01 to 17:02, load 3.6 to 3.9 |
| 96 px | 0.579 s (the probe) | 0.481 s | 1.20 | six minutes apart, load 2.2 to 3.1 |
| 64 px | 0.326 s | 0.201 s | 1.62 | back to back, 17:02, load 3.6 to 3.8 |
| 64 px | 0.347 s | 0.189 s | 1.83 | one minute apart, load 2.6 to 2.7 |

- The second thread bought 1.2 to 1.8 times, not 2, while two or three other processes were busy on the four processors;
  on a free machine it was not measured. One step of the two-thread run at 96 px took 2.2 s (a process that was pushed aside).
- **Two threads give other numbers than one**: the mean loss of the first 20 steps is 1.2438981 against 1.2438914 at 96 px
  and 1.2460527 against 1.2460538 at 64 px. A two-thread training is not the one-thread training of the same seed, and
  every record and every saved network so far is one-thread. `train.py` allows at most two threads; the cell demands that
  the plan's number is the process's and, in the real folder, that it is 1.
- Peak memory is the same (0.59 and 0.69 GB).

### 4.6 What the machine was doing

Four processors (one thread per core), 15.7 GB, no swap. Load average 1.5 to 1.9 before the first run (16:45 to 16:48 UTC),
2.1 to 2.9 during the four probes (16:48 to 16:58), 2.3 to 3.9 during the timing runs (16:58 to 17:07), 3.5 at the end
(`machine_before.txt`, `machine_after.txt`, `driver.log`). The other work was another stage's test runs of the package
(`pytest`, one to three processes at nice 0 and nice 15, each about a full processor) and for a time a rendering script;
none of it loads PyTorch. No queue of trainings was on the machine at my looks (16:52, 17:02). My own processes had PyTorch
loaded from 16:48:47 to 17:07:29, so a queue that waits for a machine without PyTorch would have waited that long; none
was there to wait. Memory was never short (13 to 14 GB available).
"""

f = S / "facts.md"
text = f.read_text()
assert text.count("SECTION_4_PLACEHOLDER") == 1
f.write_text(text.replace("SECTION_4_PLACEHOLDER", SECTION.rstrip()))
print("section 4 written;", len(SECTION), "characters")
