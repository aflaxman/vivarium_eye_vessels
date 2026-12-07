## B. WHAT WAS DONE

**The question.** The protocol's own words (section 1): [[Q:P.question]] Stage S is the simulated half. The second half of the question, real volumes, is stage R, which has not begun.

**The volumes.** A volume holds 304 x 304 A-scans over 3 mm at the fovea and 16 samples of 12.5 um in depth: 1,478,656 voxels. It is made from the vessel network of an eye by the project's model of an OCTA instrument, with no motion, six scans an eye. The truth of every voxel is drawn from the same network as tubes in space. 222 volumes were made, on 5 December 2026 between 12:09 and 12:24 UTC (`COORDINATOR.md`, the record of 13:06 UTC). Three things more about the grid (protocol, 2.2 and 2.4). The top of a volume is flat: [[Q:P.flat]] Nearly all vessels lie inside the 16 samples: [[Q:P.outside]]. And a scan is taken twice, with crossed scan directions, and the two are merged, as the device merges two.

**Which device the volumes stand for.** Addendum 1 (B.2): [[Q:A1.B2.device]] The same passage says that [[Q:A1.B2.notpublished]]. So a volume of this experiment is a volume of the project's instrument model with assumed depth physics, and of no device.

**The families of depth physics.** How the signal of a vessel is shaped along depth is not known for a clinical device, so the experiment assumes it, in four families. *As built* is the stack of thin slabs as the instrument model computes them; it is a control. *Fixed* is one physics. *Random* draws its numbers anew for every scan. *Held* is kept for the test: it has forms that the random family never draws. The protocol says of the four (2.6): [[Q:P.families]] The ranges were held against one raw research volume and fitted to nothing: [[Q:A1.research]] [[Q:A1.nofit]] (addendum 1, its head). That volume is cited there: [[Q:A1.data]] [[Q:A1.onlynumbers]]

**What is assumed, family by family.** This is the table of addendum 1 (E.2) for the three formed families, copied from the fixed text by the script that builds this report. Every entry is assumed.

[[T:families]]

In plain words, row by row. *Gathering* is how the thin cells of the instrument model (5 um each) are gathered into a sample of 12.5 um: by the largest value or by a sum. *W* is the width of a vessel's signal along depth. *The law of a look* and *G* shape the grain of the signal and how far it reaches along depth. *The plateau gain* sets the unit V, in which free flow reads about 1. *The tail weight* is how strong the false signal below a vessel is, and *the tail along depth* how it fades. *Noise* and *noise along depth* are the law of the noise and how alike it is in neighbouring samples. *Composition* is how flow, tail and noise are put together in a voxel: by the largest value or by a sum. The letters (m, c, D, f, r, p) are the fixed text's own names for the numbers of a form (addendum 1, B.3 and E.2). The fourth family, the stack as built, has none of these forms: [[Q:P.asbuilt]] (protocol, 2.6).

**The eyes.** [[Q:P.eyes]] (protocol, its head). Eyes 6001 to 6005 train. Eye 6006 sets [[Q:P.split.threshold]]. Eyes 6007 and 6008 are the test: [[Q:P.split.read]] (protocol, 2.1; section D.6 says what 'read once' covers, and what was read before). Arm N is taught on six fields of random tubes in their place: tube fields 7001 to 7005 train it, tube field 7006 sets its thresholds.

**What a scan is.** The six scans of an eye are the same eye under six seeds of the instrument model (protocol, 2.3). In the random and in the held family the depth physics is drawn anew for every scan as well (2.6). So the twelve main test volumes are two eyes, six scans each.

**The arms, the network, the seeds.** Every 3D arm trains the same small network (a 3D U-Net of 88,869 weights) in the same way, on 30 volumes, for 2,000 steps; the arms differ in their volumes alone. The two 2D references train the network of the project's 2D experiments. Each arm has three seeds (0, 1, 2). The seven rules need no training; their numbers were set on the six held-family scans of eye 6006.

**The training, in the protocol's numbers** (4.2 and 12.6). A step shows the 3D network two windows of 16 x 64 x 64 voxels, drawn at random from the 30 volumes of the arm. The network has five outputs: lumen, the three kinds, and tail. The loss is cross-entropy plus soft Dice for lumen, with kind and tail at half weight. A window is flipped and turned in the plane, and its values are changed a little (gamma, blur, noise, gain and offset). The optimiser and the schedule: [[Q:P.schedule]] [[Q:P.lastweights]] The 2D references: [[Q:P.2D]]. By the records such a network has 118,356 weights (`harness/runs/2D-V_s0/record.json` -> `parameters`). So a step of a 2D reference holds 36,864 A-scans and a step of a 3D arm 8,192 (addendum 1, A.10): the 4.5 times of rows S4-K and S5.

**The thresholds.** A network's answer is a number from 0 to 1 for every voxel, and a threshold cuts it. How a threshold is set (protocol, 12.6): [[Q:P.thresholds.how]]

**The scores.** Every run is scored on the twelve main test volumes: eyes 6007 and 6008, held family, six scans each. The score of a run is the mean over the twelve. Each score that a test reads was computed twice, by separate code.

**The rule of reading.** For every row the rule takes the three differences d_i of two arms and asks three tests of one form: counts at a margin, stays at or below a bound, lies within a bound of 0. The margins are 0.02 and 0.05. Three guards hold for every row: the arms must be trained out; a difference in artery against vein must count with and without the largest vessel; scores of lumen are given for all vessels, for wide vessels and for capillaries. If a row is not decided by its tests and its spread is wide, two more seeds are trained, once.

**What was fixed beforehand, and when.** The rule by which the scores are read was written down in three texts with fixed digests: the protocol before anything was trained, the two addenda before any run of the experiment was trained. The protocol (its head): [[Q:P.head.fixed]] [[Q:P.head.nochange]]. Addendum 1 (its head): [[Q:A1.head]]. Addendum 2 (its head): [[Q:A2.head]] [[Q:A2.head.holds]] The three files had the SHA-256 that their digest files name when this report was built (Annex 7.7).

One thing has to be said beside this. When the protocol was fixed, no volume of a test eye existed (addendum 2, 6.7: [[Q:A2.6.7.novolume]]); the truth of the test eyes had been read for its counts (section E, limit 7). The two addenda were fixed after volumes of a test eye had been made and read four times, between 03:19 and 04:02 UTC, among them a trial of the scoring code with a network of 20 steps on one scan of test eye 6007 (section F, items 1 and 12). Addendum 1 names the trial runs in its head and says: [[Q:A1.head.trial]] Addendum 2 (its head): [[Q:A2.head.trial]] The two addenda change rows S3, S4-K and S5, the rate e and the depth physics.

All times below are UTC; the files named hold them.

| when | what | file |
|---|---|---|
| 5 December 2026, 02:23 | the protocol, version 2, is fixed; nothing is trained and no volume is made | `protocol/protocol.sha256` |
| 5 December, 03:19 to 04:02 | volumes of a test eye are made and read four times, before any training of the queue; at 03:58 a trial of the scoring code reads one scan of test eye 6007 (section F, items 1 and 12) | `DISCLOSURES.md`, items 1 and 12; addendum 2, 6.7 and section 7 |
| 5 December, 04:02 | addendum 1 is fixed | `protocol/addendum_1.sha256` |
| 5 December, 08:56 | addendum 2 is fixed | `protocol/addendum_2.sha256` |
| 5 December, 12:44 | the gate passes: all 16 steps | `gate/gate.json` -> `written`, `passes` |
| 5 December, 13:05 | the queue starts; no budget of hours stands, so nothing can be cut | `harness/runs/queue_start.json` |
| 5 December, 13:55 to 19:09 | the coordinator decides the places where the texts are silent on the reading (amendment A26) | `COORDINATOR.md` |
| 5 December, 16:54 | the guard's words for 2,000 steps are written (section D.9 says who knew what of them) | `harness/runs/queue.log` |
| 5 December, 21:05 | the two makings of the reading are fixed by digests | `harness/reading.sha256` |
| 6 December, 01:48 | the guard's words for 4,000 steps are written | `harness/runs/trained_out.json` -> `written` |
| 6 December, 02:09 | the queue's first job on the test eyes starts (the reads before any training are in section F) | `harness/runs/test_eyes_begun.json` -> `written`, `first_job` |
| 6 December, 02:41 | the freeze; the queue has ended with every job done | `harness/runs/freeze.json` -> `written`; `harness/runs/QUEUE_ENDED` |
| 6 December, 02:48 to 02:51 | the scores and the words are printed, once | `report_printed_0248.started` |

**What the queue ran.** 143 jobs, none with another exit code than 0 (`harness/runs/queue.log`, counted in Annex 7.6). Of them 50 were trainings: 24 runs of 2,000 steps (eight arms, three seeds), 8 twins of 4,000 steps, 12 more runs of 4,000 steps (seeds 1 and 2 of the six arms that were trained again) and 6 twins of 8,000 steps. The runs whose scores stand in the frozen scores:

[[T:runs]]

Keys: `harness/runs/scores.json` -> `runs` (the names of the runs); the words are those of the guard's table. A twin of 8,000 steps has no scores.

**How long a training took.** No text asks for these numbers; they are counted here from the lines of `harness/runs/queue.log` ('end train ... after ... s'). [[V:times]] A step's time hangs on what else ran on the machine (addendum 2, section 5), so these are times of this run and promise nothing.
