# Note from the coordinator, 3 December, 07:40 UTC: keep off the test parts

This one changes what you may fit on. It is my omission in your task, not a fault of yours.

The main test of the whole project trains a network on simulated pictures alone and scores it on real labels.
Its test parts must stay unseen by everything that shapes the simulator, a pattern's numbers included:

- Giarratano's traced regions: regions 1 to 30 are the development part (21 training, 9 validation),
  regions 31 to 55 are the TEST part (/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/splits.json, key splits.giarratano).
  Fit, calibrate and compare on regions 1 to 30 only. A glob over all 55 files reads the test part.
- ROSE-1 (restricted): only the pictures and labels of its training folders, never its test folders.
- OCTA-500: not for fitting at all.
- OCTAGON, AROMA and the reference figures are in no test: use them freely.

If a number of your generator, or a choice between two variants of it, came from a measurement that included
Giarratano regions 31 to 55 or ROSE-1 test pictures: measure again on the development part, set the number
from that, and say in design.md (one short section, "Data that shaped the pattern") which numbers came from
which regions, and which were first set on all regions and then set again. Looking at a test-part picture once
is not a disaster; a fitted number from it is a leak that has to be undone and named.
