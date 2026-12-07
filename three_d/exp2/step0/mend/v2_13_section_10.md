## 10. Cost and pace

### 10.1 Machine hours, part by part

Arithmetic on times of 3D-1 and of the one eye of the package that was timed, counted again with
the second run and the second count (rulings 6 and 9). Sources: the queue log of 3D-1
(`harness/runs/queue.log`) as `S/three_d/exp2_options/memo/cost.json` reads it; the package
note, 1.2 and 3.3; the cache log of 3D-1 as that note quotes it.

| part | count | each | hours | at nice |
|---|---|---|---|---|
| growing the eyes, twice | 44 growths, and 12 of the six networks with every row drawn | 20 to 30 s (for a network with every row drawn an estimate) | 0.31 to 0.47 | 15 |
| the truth of the fields | 22, and 6 for the second count | 14.7 to 23.3 s | 0.11 to 0.18 | 15 |
| the volumes | 22 first scans of a field (the maker pays for a field once, whatever the family); 114 further scans | 3.9 to 11.3 s; 1.8 to 3.1 s | 0.08 to 0.17 | 15 |
| the checks: every scan made again in memory, and checked | 136 scans, and the control | the same seconds, and 1.6 s a check | 0.16 to 0.25 (an estimate) | 15 |
| the counts, with the second making of two masks | 22 eyes, and 6 networks with every row drawn | 10 to 20 s (not timed: an estimate) | 0.08 to 0.16 | 15 |
| the rehearsal | 3 runs of 200 steps, one of them at nice 15; 2 looks | 0.26 to 0.34 s a step at nice 5; 0.37 to 1.94 s at nice 15 | 0.11 to 0.26 | 5 and 15 |
| **the short run** | 8,000 steps | a run of 8,000 steps of 3D-1 took 2,161 to 2,482 s | **0.60 to 0.69** | 5 |
| **the long run** | 16,000 steps | twice that | **1.20 to 1.38** | 5 |
| the looks and the ends | 17 x (thresholds on 12 scans, and 16 volumes scored) | 25 to 30 s for six scans; 2.5 to 3.9 s a volume | 0.45 to 0.61 | 15 |
| the second scorer, the moves, the gate | | seconds to minutes (an estimate) | 0.05 to 0.13 | 15 |
| **sum** | | | **3.2 to 4.3** | |

No run of 3D-1 was 16,000 steps long; twice the time of 8,000 is worked out, not measured.

The judged design gives this step 1.7 to 2.2 machine hours, and the page that went to the owner
says "about 2 machine hours, after half a day of building". This count differs because it has a
second training, every eye grown twice, a second count, the thresholds set at every look, the
checks on every scan, the rehearsal and the second scorer. **The owner is told the hours that
this text counts, 3.2 to 4.3, in the place of "about two"** (ruling 15).

These are hours of the machine. The building of section 11.1 comes before them: half a day by
the judged design, which is a judgement that nobody has tested.

### 10.2 What the hours rest on, and what they become without priority

The time of the two runs is that of trainings that ran at nice 5 with two threads, one at a
time, ahead of the other work (3D-1, `COORDINATOR.md`, A15; rule 7). At nice 15 a step of 3D-1's
harness took 0.37, 1.67 and 1.94 s in three measurements, at loads of 5.4, 5.9 and 6.6
(`harness/timing.json`; `harness/README.md`, section 6, which names the niceness). What else ran
decided it, not the load: by that README the load average "says little of what a step costs". At
the slow end the two runs take 11.1 to 12.9 hours together. In the same record a scored volume
took 5.9 to 6.5 s in the two slow measurements and 2.3 s in the third: 2.6 to 2.8 times as
long. The looks then take 1.2 to 1.7 hours.

### 10.3 Pace

- The two runs and the rehearsal runs A and C: nice 5, two threads. Everything else: nice 15.
  One job of the step at a time.
- A training of the step starts only while no other training runs on the machine. That holds
  for the two runs and for each of the three runs of the rehearsal. The command that starts one
  lists every process of the machine with its command line and its niceness, and writes the
  list into the run's record. It takes for a training every process whose memory map names
  PyTorch (`libtorch`) or whose command line names a script whose name begins with `train`
  *(proposal: by what a training is told)*. It refuses while one of them is not the step's own.
  A command cannot tell every training by these two marks. So the coordinator also confirms in
  one written line in `LOG.md`, which names the time of that list.
- The record holds the niceness that the process had. If another training starts while a run of
  the step is under way, `beside.log` shows it and the result says so; the run is not stopped
  for it, because no weight depends on the pace.
- A run is started detached, so that it lives on when the shell that started it ends, as the
  queue of 3D-1 was.

### 10.4 Disk

| kept | size | from |
|---|---|---|
| 136 volumes | 150 to 190 MB | 1.1 to 1.4 MB a volume in 3D-1 |
| 22 truth files | 29 to 33 MB | 1.3 to 1.5 MB a file in 3D-1 |
| the networks of 22 fields | 169 to 198 MB | 7.7 to 9.0 MB a field (the package note, 1.2) |
| weights; marks, counted for four looks (those of the two ends are kept: 6.2); copies; records | 33 to 58 MB | 0.36 to 0.45 MB for one set of weights; 0.17 to 0.45 MB for the marks of a volume |
| **sum** | **about 380 to 480 MB** | arithmetic |

The six networks with every row drawn are removed once they are counted (3.3). The files that
were written before the step was built (9.1) add about 1 MB.

**The bound of the step's folder is 600 MB** *(proposal: the arithmetic with about a quarter of
room; a judgement)*. The machine's floor is 8 GB of free disk (rule 7). Before a job that writes
more than 50 MB, 8.3 GB must be free; before every other job, 8.1 GB; and before every job the
folder must hold less than 600 MB. These three numbers of gigabytes are 3D-1's (`COORDINATOR.md`,
A15; addendum 2, section 5).
@@DF_GB@@ GB were free at @@DF_TIME@@ (`df`, read with the clock in one
command).
