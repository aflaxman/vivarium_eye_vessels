## B. WHAT WAS DONE

**The question.** The protocol's own words (section 1): [[Q:P.question]] Stage S is the simulated half. The second half of the question, real volumes, is stage R, which has not begun.

**The volumes.** A volume holds 304 x 304 A-scans over 3 mm at the fovea and 16 samples of 12.5 um in depth: 1,478,656 voxels. It is made from the vessel network of an eye by the project's model of an OCTA instrument, with no motion, six scans an eye. The truth of every voxel is drawn from the same network as tubes in space. 222 volumes were made, on 5 December 2026 between 12:09 and 12:24 UTC (`COORDINATOR.md`, the record of 13:06 UTC).

**The families of depth physics.** How the signal of a vessel is shaped along depth is not known for a clinical device, so the experiment assumes it, in four families. *As built* is the stack of thin slabs as the instrument model computes them; it is a control. *Fixed* is one physics. *Random* draws its numbers anew for every scan. *Held* is kept for the test: it has forms that the random family never draws. The protocol says of the four (2.6): [[Q:P.families]] The ranges were held against one raw research volume and fitted to nothing: [[Q:A1.research]] [[Q:A1.nofit]] (addendum 1, its head).

**The eyes.** [[Q:P.eyes]] (protocol, its head). Eyes 6001 to 6005 train. Eye 6006 sets [[Q:P.split.threshold]]. Eyes 6007 and 6008 are the test: [[Q:P.split.read]] (protocol, 2.1). Arm N is taught on six fields of random tubes in their place: tube fields 7001 to 7005 train it, tube field 7006 sets its thresholds.

**The arms, the network, the seeds.** Every 3D arm trains the same small network (a 3D U-Net of 88,869 weights) in the same way, on 30 volumes, for 2,000 steps; the arms differ in their volumes alone. The two 2D references train the network of the project's 2D experiments. Each arm has three seeds (0, 1, 2). The seven rules need no training; their numbers were set on the six held-family scans of eye 6006.

**The scores.** Every run is scored on the twelve main test volumes: eyes 6007 and 6008, held family, six scans each. The score of a run is the mean over the twelve. Each score that a test reads was computed twice, by separate code.

**The rule of reading.** For every row the rule takes the three differences d_i of two arms and asks three tests of one form: counts at a margin, stays at or below a bound, lies within a bound of 0. The margins are 0.02 and 0.05. Three guards hold for every row: the arms must be trained out; a difference in artery against vein must count with and without the largest vessel; scores of lumen are given for all vessels, for wide vessels and for capillaries. If a row is not decided by its tests and its spread is wide, two more seeds are trained, once.

**What was fixed beforehand, and when.** The rule by which the scores are read was written down before any network was trained, in three texts with fixed digests. The protocol (its head): [[Q:P.head.fixed]] [[Q:P.head.nochange]]. Addendum 1 (its head): [[Q:A1.head]]. Addendum 2 (its head): [[Q:A2.head]] [[Q:A2.head.holds]] The three files had the SHA-256 that their digest files name when this report was built (Annex 7.7). All times below are UTC; the files named hold them.

| when | what | file |
|---|---|---|
| 5 December 2026, 02:23 | the protocol, version 2, is fixed; nothing is trained and no volume is made | `protocol/protocol.sha256` |
| 5 December, 04:02 | addendum 1 is fixed | `protocol/addendum_1.sha256` |
| 5 December, 08:56 | addendum 2 is fixed | `protocol/addendum_2.sha256` |
| 5 December, 12:44 | the gate passes: all 16 steps | `gate/gate.json` -> `written`, `passes` |
| 5 December, 13:05 | the queue starts; no budget of hours stands, so nothing can be cut | `harness/runs/queue_start.json` |
| 5 December, 13:55 to 19:09 | the coordinator decides the places where the texts are silent on the reading (amendment A26) | `COORDINATOR.md` |
| 5 December, 21:05 | the two makings of the reading are fixed by digests | `harness/reading.sha256` |
| 6 December, 01:48 | the guard's words for 4,000 steps are written | `harness/runs/trained_out.json` -> `written` |
| 6 December, 02:09 | the test eyes are read for the first time, by the queue's own step | `harness/runs/test_eyes_begun.json` -> `written` |
| 6 December, 02:41 | the freeze; the queue has ended with every job done | `harness/runs/freeze.json` -> `written`; `harness/runs/QUEUE_ENDED` |
| 6 December, 02:48 to 02:51 | the scores and the words are printed, once | `report_printed_0248.started` |

**What the queue ran.** 143 jobs, none with another exit code than 0 (`harness/runs/queue.log`, counted in Annex 7.6). Of them 50 were trainings: 24 runs of 2,000 steps (eight arms, three seeds), 8 twins of 4,000 steps, 12 more runs of 4,000 steps (seeds 1 and 2 of the six arms that were trained again) and 6 twins of 8,000 steps. The runs whose scores stand in the frozen scores:

[[T:runs]]

Keys: `harness/runs/scores.json` -> `runs` (the names of the runs); the words are those of the guard's table. A twin of 8,000 steps has no scores.
