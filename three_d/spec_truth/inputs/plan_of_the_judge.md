# The plan for three dimensions, as its judge wrote it (adopted as decision D28 on 5 December 2026)

## Verdict

Neither design should run as written. One plan can be made of both, with three things that neither has.

Design A is right to write the truth now and to fix the reading on real volumes before they arrive. Its 'stack as built' must not be written or trained on. I ran it (simulated eye 6001, one seed). The copy of a vessel is the same picture in every plane below it: correlation 0.997 to 1.000 from plane to plane, never fainter, where flow in place correlates -0.04 to 0.46. The noise of a zone is one pattern in all its planes (rank correlation 0.86 to 0.99). Below the inner retina a plane holds copies and exact zeros only. A rule of one line ('same value in the next plane') finds the copies at a Dice of 0.85. A 3D network would learn that rule, and real tails do not obey it.

Design B is right to keep truth and signal apart, to draw the unknown depth physics at random, and to ask whether the eye model is needed. But its first experiment stays inside the simulator, its tail families F1 to F3 carry the same kind of shortcut, and its gate fits depth physics on OCTA-500, which decision D18 of the instrument's specification keeps out of every fit.

Both designs take the voxel truth from the instrument's depth cells. The cells do not hold it for steep vessels. The raster draws every piece as a level tube, and a vertical piece as a disc at its start (raster.py of the snapshot, lines 56 to 59). For the vessels between beds the cells fill 87 to 91 % of the voxels that a true tube touches and 72 to 74 % of its height (three simulated fields). The truth has to be drawn from the graph.

The plan: (1) with every data set, write the graph, the surfaces and a label for every voxel, drawn from the graph; (2) write a signal volume only when it passes four checks against the shortcuts above, with its depth physics declared and drawn at random per scan; (3) one first experiment in two stages under one rule: a simulated stage now, a real stage on OCTA-500's volumes once the owner has asked for them. One limit holds throughout: real volumes can refute a method trained on simulated 3D truth; they cannot confirm its voxels.

CHECKED. I read the instrument's snapshot (acquire.py and compose.py whole; the parts of scene.py, raster.py, presets.py and labels.py that the designs lean on), the instrument's specification (section 0, 3.8, 3.13, 3.14, 7.3, 7.4, its questions), the capillary specification (1.3, 3.4, 3.5), the first 140 lines of the evaluation protocol, the inventory's text on volumes, the brief and the last update of the experiment log (read only), and both designers' scripts and number files. I ran five scratch scripts on simulated networks only, under nice, a memory limit and a timeout. The claims of the designs about the code that I checked and found right: a slab cut from the inner surface gets no tail (scene.py line 1332, acquire.py line 1452); a scan with tails off keeps its speckle; the picture is composed by the largest value; every preset holds 0 for the tail by calibre and for the speckle's depth; the format of the OCTA data set is version 1 and has not been reviewed yet.

NOT CHECKED. No source of the literature: I took the check of the sources as it stands. No picture, array or profile of any real data set; none of the closed folders; no training. Not read: dataset.py, motion.py, surfaces.py, the port's branch, E35's result. My runs are one or two simulated eyes of the prototype read through the legacy adapter, one seed, scratch code without tests. Efforts are estimates.

FILES (scripts and small files of numbers, 116 KB): /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/judge/check_stack.py ; /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/judge/check_stack_eye6001.json ; /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/judge/check_probe.py ; /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/judge/check_probe_eye6001_cal0.json ; /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/judge/check_probe_eye6001_cal37.5.json ; /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/judge/check_graph.py ; /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/judge/check_graph_eye6001_3mm.json ; /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/judge/check_graph_eye6005_3mm_fovea.json ; /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/judge/check_graph_eye6001_6mm_fovea.json ; /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/judge/check_raster.py ; /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/judge/check_raster.json ; /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/judge/check_zone.py ; /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/judge/check_zone_eye6001.json

## The plan

THE DATA PRODUCT. Two products on one grid, kept apart by name.

T, the truth in depth. Written with every data set from now on. (a) The four files of the network, always; today they are written only on request. 9.5 MB a 3 mm field. (b) One file per scene on the model's own grid: A-scans x A-scans x depth cells of 5 um, counted from the inner limiting membrane, so flat at its top. It holds: the share of the voxel's volume that is lumen, drawn from the graph as true tubes in space; the en face share that the instrument's cells hold (its largest value over a slab is today's 2D lumen label); kind; bed; calibre; the number of the vessel piece; the layer. Where two pieces claim a voxel (about 2 % of the lumen voxels) the wider has it. Per scan a small array says what that scan could show. (c) The crossings of an artery and a vein with which is on top, from the network's description. About 3 to 4 MB a 3 mm scene, by the scope reader's prototype.

V, the signal in depth. A second product beside the pictures. It is never called a device's volume. First device: the AngioVue 3 mm on its true depth step of 12.5 um. Every voxel has three parts (flow in place, tail, noise) and their composition. What nobody has measured on a clinical device (the axial shape, how a tail fades and how its grain changes along depth, noise by depth) are declared forms. They are drawn at random for every scan inside stated ranges and written as columns of the scan. V is written only when it passes four checks, each of which the stack as built fails today:
C1. The tail in two neighbouring depth samples is not the same picture (as built: 0.997 to 1.000).
C2. The noise of two samples of one zone is not one pattern (as built: 0.86 to 0.99), while the largest value over the zone stays the noise of today's picture.
C3. No sample inside the retina is exactly 0 where today's stack is (94 to 100 % of the pixels below the inner retina), or the volume ends at the outer plexiform layer and says so.
C4. A rule of one line on a voxel and its neighbours finds copies at a Dice below 0.5 and lifts a threshold's Dice on lumen by less than 0.05 (as built: 0.85, and +0.14 to +0.34).
The README of V says what it is not: no structural OCT, flat at its top, no weaker signal for vessels along the beam, nothing under the deep bed but tail and noise, depth physics assumed. It prints how far the projection of V lies from the picture.

The pictures and the 2D labels stay as they are. No number of a preset moves.

THE PIECES, IN ORDER (the list of steps has what each depends on and when it is done). 1 The owner's request for OCTA-500. 2 The protocol of the first experiment, fixed in writing. 3 The voxel truth from the graph. 4 A scratch volume maker with the four checks, and a 3D harness. 5 Stage S of the experiment. 6 The truth in the data set's format, and the first data set. 7 The faults of depth in the eyes, counted or mended. 8 The forms of depth, measured where they can be measured now. 9 V in the package. 10 A reader for real volumes, and stage R. 11 Later pieces.

THE FIRST EXPERIMENT, 3D-1: lumen and kind in depth. One rule for both stages, written down and attacked by an independent reader before any training.

Stage S, simulated, now. Nothing real is read. Eyes 6001 to 6005 train, 6006 sets thresholds, 6007 and 6008 test. Volumes of 304 x 304 A-scans x 16 depth samples of 12.5 um from the inner surface, six scans an eye, made in memory. Four families of depth physics, all declared assumptions: 'as built' (design A's stack, a control), 'fixed' (one form: a tail by calibre with a grain of its own that fades over 100 um, noise per depth band), 'random' (per scan: axial width 9 to 27 um, fade 15 to 400 um or none, tail weight 0.6 to 1.4 times, grain alike over 5 to 40 um, noise 0.5 to 2 times, composed by the largest value or by a sum), and 'held' (other forms, for testing: a plain blur, tails that follow an assumed brightness of the layers). Five arms, three seeds each, one small 3D network of about 89 thousand parameters, 2,000 steps: R (random, simulated eyes), N (random, on random tubes of the same calibres and depths), X (fixed), Z (as built), H (trained on the held family, as a ceiling). Each gives every voxel a lumen, a kind (artery, vein, capillary) and 'more tail than flow'. Beside them the 2D network of the harness on the picture of both complexes. Five rules without learning, tuned on eye 6006 in the family they are tested on: a threshold; smoothing, then a threshold; a 3D vessel filter; 'stands out from the largest value above'; 'not the same as the sample below'.
Scores on the test eyes, in the held family: L, the Dice of lumen (voxels that are at least half lumen by volume and that the scan could show); U, the same under another vessel of 10 um or more; K, the Dice of artery against vein on vessels of 15 um or more; P, the 2D Dice of the projected answers.
The rule of reading:
S1, truth against rules: R minus the best rule, in L and in U. Both at least +0.05: it passes. Either at most +0.02: it fails.
S2, physics: H minus R, in L and in U. Both at most 0.05: it passes.
S3, the shortcut: R minus Z. Expected above 0.05. If it is not, my objection to the stack as built is wrong and the report says so.
S4, anatomy: N within 0.02 of R in L and in U means that the eye model is not needed to find lumen, as in 2D. K says whether the simulated wiring lets a network tell arteries from veins at all, and whether depth helps: K of the 3D network against K of the 2D network on the projection, margin 0.02.
S5, picture against volume: if P of R is not 0.02 above the 2D network on any 2D label, projections cannot show what a volume adds, and the projections of stage R can only show that depth does no harm.
A difference counts when the three seeds agree in sign and their mean passes the margin and twice the spread between seeds. Every number is computed twice by separate code. Weights and scores are frozen with digests before any real volume is read.
Cost: 15 trainings of 15 to 25 minutes by design B's measured step, 4 to 11 hours with the load of the last nights. Under 0.2 GB of disk.

Stage R, real, when OCTA-500's 3 mm volumes are in reach. Each volume is brought to the same grid on arrival: flattened at the release's inner surface, its 160 true depth samples, the top 16, bytes only. Nothing real enters a training of stage S or sets a number of the simulation, so decision D18 holds. Eyes 10301 to 10450 first; 10451 to 10500 once, at the end. Healthy eyes are read apart by the official table.
R1, against human 2D labels by projection: large vessels, and with the official labels arteries and veins. R against the 2D network trained on the same simulated eyes, and against N.
R2, depth against the release's own surfaces, each number beside the same number for two rules run on the same real volumes: the share of large-vessel marks below the surface under the inner plexiform layer; the share of lumen marks below the outer plexiform surface or inside the 3D zone; the depth over the width of marked vessels of 25 um or more, to lie between 0.7 and 1.5.
R3, few labels: 0, 1, 5 and 20 real volumes with their 2D labels, three draws, starting from R, from N and from scratch.

WHAT WOULD REFUTE THE OWNER'S EXPECTATION. On real volumes: (a) R more than 0.02 below the 2D network on every projected label: depth as we simulate it does not carry over. (b) In R3, at 1 and at 5 volumes, starting from R is not better than from scratch, or N is as good as R: the simulated truth is not what helps, as in 2D. (c) R fails a gate of R2 that a rule passes. In simulation: S1 fails: our volumes teach a network nothing that a rule cannot read, and no signal volume is written (T still is). If S2 fails the expectation is not refuted, but no volume with one fixed physics may be written, and V waits for measurements.
WHAT NO RESULT CAN SHOW: that a voxel which a network calls lumen under a tail in a real eye is lumen. A pass is 'not refuted', never 'proven'. The one reading that can show a gain against human labels is R1 on arteries and veins, where the cue is said to lie in depth.

THE ORDER OF 3D TASKS. First: lumen and kind per voxel, with the three parts of the signal. With stage R: arteries and veins from the volume. Later: beds and the vessels between them (after steep vessels are drawn right, and dimmed if that can be measured), the graph in depth, true measures per eye. The zone as a volume needs a rule of its own. Speed and motion in depth wait.

THE RUNNING WORK. Goes on unchanged: the reading of the few-label test with the larger network (E35), reported as a 2D test, which closes the 2D line; the port of the capillary pattern (E29), which is the source of every label in depth; the instrument's branch with its notice (E34), to its merge. Changes: the first data set gains the graph and the truth volume, about a week more; the faults of depth in the eyes move from 'after the port' to 'before voxel labels are drawn from the package's eyes'; the instrument's fit step on the tail by calibre moves forward. Waits: the 2D experiment on labels with the graders' choice (E30); more 2D pre-training variants; volumes for PLEX Elite, Triton and 6 mm; speed labels; a structural volume; motion, pit and tilt in depth; the nerve head. Dropped: a first data set that is 2D only; design A's stack as a product; the aim of showing with 2D large-vessel labels that anatomy matters.

## Steps

- 1. The owner asks for the full release of OCTA-500 and names a place for its 10.5 GB (3 mm set).
  - depends on: The owner alone: the mail must carry their name and organisation (decision 1).
  - effort: One e-mail; days to weeks of waiting.
  - done when: The password is there and the 3 mm set lies somewhere with room. Until then nothing real is read and nothing is claimed about real volumes.
- 2. Fix the protocol of experiment 3D-1 in writing, both stages: arms, families, scores, margins, what refutes.
  - depends on: This plan, as the owner amends it.
  - effort: Half a day, plus an independent reader who tries to break it.
  - done when: The file has a digest, the reader's findings are answered in it, and no training has started.
- 3. The voxel truth from the graph: a raster of true tubes in space (share of volume, kind, bed, calibre, piece, layer). First as scratch code for the experiment, then in the package (octa/raster.py, octa/labels.py).
  - depends on: Nothing for the scratch form. The merge of the instrument's branch (E34) for the package form.
  - effort: About 2 days as scratch code; 4 to 6 days in the package with tests.
  - done when: Per bed, the shares times the voxel volume give the volume of the tubes within 2 %, the vessels between beds included (a height rule in today's cells gives 50 to 57 % there). Planted tubes (level, 45 degrees, vertical) give known voxels. The largest en face share over a slab is today's 2D lumen label, exactly. A displaced scan reads through its shifts. Peak memory stays under 2 GB at 6 mm.
- 4. A scratch volume maker for the four families with the checks C1 to C4 as functions, and a 3D harness beside the 2D one: loader, small 3D network, the five rules, the scores, random tubes in 3D, a self-test, a gate before the queue.
  - depends on: Steps 2 and 3 (scratch form).
  - effort: 3 to 5 days.
  - done when: The self-test passes on planted cases. C1 to C4 fail for the stack as built and pass for the fixed and the random family. One real training step is timed. The gate passes.
- 5. Stage S of 3D-1: 15 trainings and the 2D reference, the reading by the rule, an independent check.
  - depends on: Step 4; a free processor once E35's reading is done.
  - effort: 4 to 11 hours of trainings; a day to read and to check.
  - done when: Weights and scores are frozen with digests, every number is computed twice, the readings S1 to S5 are written down as they fell, and the log reports them as a simulated result.
- 6. The truth in the data set: the network's files always, the truth volume per scene, the crossings, their entries in the data dictionary and the README, before the review of format version 1. Then the first data set: AngioVue 3 mm with pictures, 2D labels, graph and truth volume.
  - depends on: Step 3 (package form); the merges of the instrument's branch and of the port; decision 2.
  - effort: 3 to 5 days after the merges.
  - done when: The check of the dictionary passes, the README's sentences on the truth volume are held by tests, and a pilot of 8 scenes is written, read back, and its size on disk measured.
- 7. Count or mend the faults of depth in the eyes before voxel labels are drawn from the package's eyes: walls of drawn vessels below the inner retina, lumens through each other at crossings, junctions nanometres apart.
  - depends on: The port (E29) and its list of work after the port.
  - effort: Days; it is the port's own work.
  - done when: Each fault is 0, or is a column of the eye's row and a sentence of the README. Volumes at 6 mm wait for it: in the prototype's 6 mm network 3.6 % of the length of wide vessels has its lower wall below the inner plexiform layer and 0.6 % below the outer plexiform layer.
- 8. Measure the forms of depth where they can be measured now. On the raw research volume, numbers only: how alike a tail's grain is from depth to depth, its strength at 25, 50, 100 and 150 um below a vessel by calibre, noise by depth. And move the instrument's fit step for the tail by calibre (on the 80 pairs without removal) forward.
  - depends on: Decision 4.
  - effort: 1 to 2 days each.
  - done when: A second reader has checked the numbers and they set the ranges of V's forms. No number of a preset has moved without its own fit and check (the specification's D20).
- 9. The signal volume V in the package: the cells of a scan kept as flow in place, a tail and a noise that change along depth, the AngioVue's depth grid, C1 to C4 as tests, the forms as columns of the scan.
  - depends on: Step 5 with S1 not failed; steps 6 and 8; decision 3.
  - effort: 1 to 2 weeks.
  - done when: C1 to C4 pass on 8 eyes. The largest flow in place over a slab's cells is the chain's own map (to 1e-7). The README prints how far the projection of V lies from the picture.
- 10. A reader that brings real volumes to the grid of V, outside the package, and stage R of 3D-1.
  - depends on: Steps 1 and 5.
  - effort: 1 to 2 days for the reader; 1 to 2 days and nights for the reading.
  - done when: R1 to R3 are written down by the rule, the eyes 10451 to 10500 were read once, and the report says what was refuted and what cannot be shown.
- 11. Later, each a piece of its own: a structural volume with brightness by layer; weaker signal for vessels along the beam; the pit, tilt and motion along depth; speed per voxel; volumes for PLEX Elite, Triton and 6 mm.
  - depends on: Decisions 6 and 10; the mend of the flow solve; real volumes to fit on.
  - effort: A week or more each.
  - done when: Not planned yet.

## Decisions for the owner (each with what holds if they do not answer)

[Left out of this copy: a passage written for the owner of the project.]

## Not settled

- What OCTA-500's volumes are: whether they were exported after the device's own removal of projections, their grey scale, which border each of its six surfaces is, whether its artery and vein labels for the 3 mm eyes are made by hand, and whether its archive can be read as a stream. Nobody here has seen the files.
- How a tail fades along depth, how its grain changes, the noise by depth and the axial shape of a capillary's signal on a clinical device. No number was found in print in what was searched; the one raw research volume gives forms, not numbers.
- Whether the cells' rule for steep vessels should also be mended in the picture chain. It would change the looks of steep vessels and so the pictures. This plan mends it for the truth and for V only, and counts the voxels where truth and signal part.
- Whether a vessel along the beam should be dimmer. The only number is from three rats at 1300 nm. Until it is settled the vessels between beds are easier to see in V than in a scan.
- The spread between seeds of a 3D training. The margins (0.02 and 0.05) come from the 2D harness and from two designers' probes on two simulated eyes.
- The depth step of the PLEX Elite's angiography export (about 2 um in one source, 19.5 um in another) and of the Triton (second-hand).
- The licence of the raw research volume: MIT by DataCite, none stated by the project's earlier reading; the page itself was not seen.
- What the port's networks will give. My counts are from the prototype's networks through the legacy adapter. Flow is not solved, so there is no label of speed.
- Whether the simulation's cues for artery and vein in depth (the capillary-free zone, the drainage of the deep bed, the order at crossings) are those of real eyes. They are the capillary specification's; stage R asks it and nothing has measured it.
- The zone as a volume. The label per thin plane floods, so a zone volume needs a rule of its own. OCTA-500's rule (the 2D outline between two surfaces, by the second researcher's reading) was not checked against the release.
- E35's answer. I did not read it; that it closes the 2D line is the plan's intent, not a result.
- The literature. I verified no source myself. The chapter on the Muenster volumes and the full text of Luo et al. 2026 are unread by anyone in this run.
- My own checks: one or two simulated eyes of the prototype, one seed, scratch code without tests; the stack check was run at 3 mm only. Efforts and timings are estimates.
