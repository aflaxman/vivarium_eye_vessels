# Experiment 3D-1, stage S: the report

Written at [[V:now]], for the owner of the project. The clock was read when this file was built.

This is the report of stage S, the simulated half of the first experiment in three dimensions. Its rule was fixed in writing before any run of the experiment was trained: a protocol (version 2) and two addenda. Where they differ, the later text holds. One thing came before two of the three texts: a trial of the scoring code, with a network of 20 steps, had read one scan of a test eye four minutes before addendum 1 was fixed (section F, item 1). Every number below comes from a file of the experiment or from a fixed text, and each table names its file and its keys. The scores and the losses come from files that were frozen by digests when the training queue ended; the words were made from them by code that had been fixed by digests beforehand. The report holds numbers only: no picture of a volume, no array and no label.

## A. IN BRIEF

**What was asked.** Does a small 3D network, taught the lumen (the inside of a vessel) and the vessel kind of every voxel of simulated OCTA volumes, find them better than rules without learning, also under depth physics of a form it never saw?

**What the rule answers.** All seven rows have the same word: `not decided: not trained out`. One reason: arm R, the main network, which every row reads, was not trained out. In plain words it was still learning. That is short for what was measured: a new training of R from its first step, with twice the steps, its schedule stretched and its windows drawn anew, ended with a loss more than 5 % lower (5.26 %), from 2,000 to 4,000 steps and again from 4,000 to 8,000. The rule, fixed before any training, gives no word from such an arm. There is no pass and no fail. How many steps would be enough is not known; the guard did not measure it.

**The five questions.**

- S1: whether the network finds more than the best rule is open.
- S2 (with S2x): whether physics that it never saw costs the network is open.
- S3: whether the stack as built teaches a shortcut is open.
- S4 (with S4-K): whether eyes teach more than tubes with 10.6 % more class voxels than the eyes is open.
- S5: whether a volume shows more than a picture is open.

**What ran as it was fixed.** The training queue ran once, to its end, and nothing was cut. Two separate scorers agreed on every score that a test reads. The results were frozen by digests. The code that makes the words was fixed before the queue's first job on the test eyes; it was written twice, and the two wrote the same file (sections D.6 to D.9).

**What is spent.** The queue scored 42 of the 50 trained networks on the two test eyes, each once, and the scores are printed (the eight others are twins that only the guard reads; they have no scores). The two eyes are no longer unseen for anything that follows. A trial of the scoring code had read one scan of a test eye before any training (section F).

**What follows by the texts.** The fixed texts name no further training. The truth volume may be written in any case; the stack as built, never. A volume with random physics and a signal volume are not earned: the rule's table asks a pass of S2 for both, and S2 has no pass. On the stage on real volumes the texts can be read two ways. The coordinator has ruled that the harder reading holds until the owner decides: no stage on real volumes is started on the weights of this experiment (section H).

**Reach.** Simulated volumes with assumed depth physics, on eight prototype eyes. Nothing about real volumes.

## THE WORDS OF THIS REPORT

Each word is said once here. Section B says how the experiment was built.

- **Volume, A-scan, sample, voxel.** A volume is a block of 304 x 304 places in the plane (A-scans) and 16 steps of 12.5 um in depth (samples). A voxel is one sample of one A-scan: [[Q:P.voxel]] (protocol, 3.1). The 16 samples are counted from the inner surface of the retina down to 200 um.
- **Lumen.** The inside of a vessel, where the blood is.
- **Class voxel.** A voxel that counts as vessel: [[Q:P.classvoxel]] (protocol, 3.1). In plain words: a voxel that is at least half lumen, or that the centre line of a vessel passes through. A class voxel that the scan could not show is left out of every count.
- **Depth physics, family, tail.** How a vessel looks along depth in a scan: how wide its signal is, the false signal that it leaves below itself (its tail), the grain, the noise. A family is one set of forms for this. All forms are assumed: nobody has measured them on a clinical device.
- **Arm.** One way of teaching the network: which volumes it is taught on. There are eight. R, the main arm, is taught on eyes in the random family, where the depth physics is drawn anew for every scan. H is taught on eyes in the held family, the family of the test; it is the ceiling. N is taught on tube fields in place of eyes (section C, row S4, says what a tube field is). Z is taught on eyes in the stack as built, the control family. X is taught on eyes in the fixed family, one physics. R0 is R with no tail in half of its scans. 2D-V and 2D-P are networks in two dimensions, the 2D references: 2D-V sees the largest value over the 16 samples of R's volumes, 2D-P the instrument's own picture of the same scans.
- **Seed.** One training of an arm. Three seeds (0, 1, 2) are three trainings that differ in their random numbers alone.
- **Step, loss, rate, schedule.** A step is one change of the network's weights in training. The loss is the number that training makes small; a lower loss means that the network fits its training volumes better. The rate is the size of a change. It rises over the first 5 % of a training and then falls to 1 % of its top; that course is the schedule. So every training ends with its rate at 1 % of the top, whatever its length.
- **Twin.** A new training of an arm from its first step: seed 0 again, the same volumes, twice the steps, the schedule stretched over them, and windows drawn anew. It is not the first training watched for longer (section THE GUARD says more).
- **L.** How well a method's marks agree with the class voxels of a volume, as a Dice score from 0 to 1. It is given in three rows: all vessels, wide vessels (arteries and veins), capillaries.
- **U.** The same score, counted only in the voxels that lie under another vessel: where the tail of the vessel above may lie.
- **K2 (and K3, Kv).** Artery or vein. At the places of wide vessels a method must choose one of the two; K2 scores that choice at the pixels of the plane, in two forms (all vessels; without the largest vessel of each kind). K3 is the same at voxels and Kv gives every vessel one vote; no row reads them.
- **P.** The answers of a method projected to a picture, scored against three 2D labels (lumen, large vessels, capillaries).
- **The seven rules.** Seven methods without learning that mark lumen: a threshold; a smoothing and a threshold; a vessel filter; 'stands out from the largest value above'; 'not the same as the sample below'; a rule with two levels; a rule that thins. Their numbers were set on eye 6006. Beside them stands a floor that reads no volume, the prior by sample.
- **Row.** One question of the rule's table, with its test: S1, S2, S2x, S3, S4, S4-K, S5. The fixed texts also call it a reading.
- **Difference, d_i, margin, bound.** For two arms and a score, d_i is the score of seed i of the first less the score of seed i of the second. A test asks whether the three d_i count at a margin m (all above 0, their mean above m and above twice their standard deviation), stay at or below a bound b, or lie within b of 0. Anything else is not decided.
- **The making.** The code that turns the frozen scores into the words of the rows. It was written twice. Making 1 is the one that is quoted; making 2 wrote the same bytes.
- **The gate, the queue, the freeze.** The gate checked the volumes and the code before any training. The queue ran every training and every scoring in a fixed order. The freeze wrote the digest of every result when the queue ended.
