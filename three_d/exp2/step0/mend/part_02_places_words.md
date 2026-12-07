| the page that went to the owner | `S/for_the_owner/options_for_a_second_3d_test.md`: the three options and the three questions that the owner was given |
| the rulings | `S/three_d/exp2/step0/RULINGS_OF_THE_COORDINATOR_0959.md`; "ruling 5" names one of them |

The judged design, the page that went to the owner and the rulings are held by digest (2.5).

### 0.2 Words

- *Voxel*: one box of a volume. *A-scan*: one place in the plane with all its depths. *Sample*:
  one step of 12.5 um in depth. The grid is that of 3D-1 (its protocol, 2.2): 304 x 304 A-scans
  over 3 mm, 16 samples from the inner surface down to 200 um, 1,478,656 voxels.
- *Class voxel*: a voxel that counts as vessel: at least half of it is lumen, or a centre line
  passes through it (3D-1's protocol, 3.1). *The scan could show*: its 3.3.
- *L*: the Dice (an agreement from 0 to 1) of the voxels that a method marks with the class
  voxels that the scan could show. *U*: the same, counted only inside the mask "under another
  vessel" (its 3.4 and 3.6). *The base of U* of an eye: its class voxels inside that mask that
  the scan could show.
- *Level* and *move*: a level is the value of a score itself. A move is the difference of the
  same score between two sets of weights of arm R; it holds no level. *Sealed*: written into
  the folder `sealed/` of the step and opened by nobody (6.5).
- *Family*: one set of forms by which the volume maker turns a scan into a volume in depth.
  *Random*: every number of the depth physics is drawn anew for every scan. *Held*: other forms,
  which no training of arm R sees. Both are assumed forms; neither is a device's.
- *Arm R*: a network that is trained on volumes of the random family. *Rule*: a hand-written
  method without learning; 3D-1 had seven.
- *Tail*: the copy that a vessel leaves in the depths below it in a volume. *Grain*: the speckle
  of a signal. *Noise*: what a volume holds where nothing flows.
- *Step*: one change of a network's weights, made from two windows of 16 x 64 x 64 voxels.
  *Loss*: the number that a training lowers. *The short run* and *the long run*: the trainings
  of 8,000 and of 16,000 steps. *End*: the last weights of a run. *Look*: what is made of the
  weights that the long run kept after every 1,000 steps (6.2). *Seed*: a whole number that
  names an eye, a scan or a training. *Digest*: the SHA-256 of a file. *The digest of the
  weights* is another thing: one SHA-256 over the tensors of a network (6.4).
- *Threshold eye*: an eye on which the cuts of a network's answers are set. *Development eye*:
  an eye on which a network is scored before any test. *Test eye*: an eye that is scored once,
  for the answer of an experiment. The step has none.
- *The plan*: the judged design, carried out on eyes of the package with the unchanged maker of
  3D-1. *The longer form*: that design with trainings of 8,000 and 16,000 steps in the place of
  4,000 and 8,000.
- *Nice 5, nice 15*: how the machine shares its processors; the lower number goes first.
- *3D-1 decided nothing.* Where a number of its scores stands below, it is a spread, a time or
  a count: pilot information from an experiment that decided nothing.
