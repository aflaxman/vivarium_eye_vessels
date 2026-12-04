# Note from the coordinator, 3 December, 16:02 UTC

Not part of your task as written; one thing you may not know is on disk, and one fact from a colleague.

1. **A raw complex OCT volume of a healthy fovea lies on disk and nobody in this project has looked into
   it**: `octa/data/mgh_fc_octa_fovea/` (figshare 30334420; no licence stated, the "MIT" first written here is the licence of the
   authors' code, corrected 3 December; `octa/data/inventory_checked.md`,
   lines 79 and 126: `tomRaw` of shape (2, 960, 448, 300) in file order, two channels x 960 B-scans x 448
   A-lines x 300 depth samples, and `tomDark`; a custom swept-source system, 9.2 x 9.2 degrees at the fovea).
   If its B-scans are repeated at each place, the two changes of the instrument that the model part proposes
   can be held against real data instead of against a rendered picture:
   - I2, the law of one look: the decorrelation estimate of ONE pair of repeats at a voxel, in capillaries,
     in wide vessels and in static tissue: its distribution (is it the mean of P Weibull variates with the
     CV the answer gives, 0.60 for one pair and 0.35 for three; how many low values has it against a
     log-normal variate of the same CV; how does the CV fall with the number of pairs?);
   - I1, the looks of a lumen: over how many depth samples (and micrometres) the decorrelation of a
     capillary extends, against that of a vessel of 15 to 30 um;
   - the ratio of the frame-to-frame variation of capillaries to that of large vessels (the answer cites 2.1).
   A custom system is not an AngioVue or a Triton, so this tests the form of the law, not a preset's number.
   If you have room for one experiment beyond the task, this is the one I would choose; if not, say in your
   answer that it was not done, and a later experiment will do it. One process, low priority (nice -n 15),
   and read the file in pieces: it holds several GB.
2. **The thin-twigs experiment has been verified independently** (`octa/twigs/verify/verify_answer.md`): the
   count of drawn vessels on circles that the model answer leans on in its points N1 and (13) holds (48.0
   rows cross the circle of 1.2 mm radius; 25.4 of 15 um and more by the lumen the eyes have, not 27.6); "9
   pairs across the circle" is not a count on a circle (Yu 2010 describes nine pairs that supply the
   parafovea, each arteriole with about ten generations within 1.2 mm of its length); and the judging
   renderer draws a lumen of 12 um 19.5 um wide at 0.57 of the plateau and gives no widening from 25 um up,
   so how many thin vessels stand out is partly the instrument's doing (none to half of that excess).
