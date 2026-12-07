# Where the volume maker is not the protocol's text

Written with the maker, for whoever decides whether an addendum is needed before anything is
trained. The protocol (`../protocol/protocol.md`, SHA-256 6350e127...df6ba4) was not changed. No
addendum was in force when this was written. Every number below names its script; the eyes are the
simulated prototype networks, and the seeds are the protocol's (the instrument's seed 100 e + q).

## A. Points that need a decision

1. **C3 does not fail the stack as built on the grid of the protocol.** The gate asks that
   `as_built` fails C1, C2, C3 and C4 (2.7). By C3 as it is worded (every sample has a share of
   voxels with noise above 0 of at least a quarter of that of the fullest sample of the inner
   zone), `as_built` PASSES in 7 of 8 eyes at scan 0, eye 6006 (the gate's eye) among them, and in
   all four scans of eyes 6001 and 6005. Only eye 6003 fails. Numbers: `as_built_c3.py`,
   `as_built_c3_eight_eyes_q0.json`; README, section 5.2.
   Reason. The 16 samples end at 200 um. The outer noise zone of the preset ends 9 um below the
   outer plexiform layer, at 183 to 212 um in the middle of these fields. So the last sample still
   lies in the zone at 7 to 79 % of its A-scans, and no sample is without noise. The fault that the
   plan found (exact zeros in the planes below the zones) is in the stack all the same: of the
   voxels below the zones, 95 to 97 % have a noise of exactly 0 in `as_built` and none in the
   fixed family. It is not a fault of a whole sample on this grid.
   The limit was not changed and the stack was not changed. Two ways out, either by addendum:
   (a) the gate asks `as_built` to fail C1, C2 and C4, and says that the volume ends where the
   zones end (the plan's own alternative for C3: "or the volume ends at the outer plexiform layer
   and says so"); (b) C3 gets a second half on the voxels below the zones: the share with noise
   exactly 0 (the check prints it as `below_the_zones_share_with_noise_exactly_0`).
2. **C1 as worded does not fail the stack as built in every eye.** In eye 6007, scan 0, the largest
   correlation of the grain over the pairs of samples is 0.942 for `as_built`: a pass. In that eye
   the deep bed reaches the last samples, so in every pair some voxels get a new source. At the
   voxels where the tail stands above the flow in both samples it is 0.99 or more in all eight eyes
   (printed beside C1). In the gate's eye 6006 `as_built` fails C1 as asked (1.000). No limit was
   changed. Numbers: `as_built_c3.py`, `as_built_c3_eight_eyes_q0.json`.
3. **C1 at the long end of the grain.** At G = 40 um (the end of the range of the random and the
   held family) the grain of neighbouring samples correlates 0.91 to 0.94, against the limit of
   0.95 (eye 6001, scan 0, `corners.py`, `corners_eye6001_q0.json`; five corners, both families).
   All ten volumes pass. A wider range of G, or a longer grain by addendum, would cross the limit.

## B. Built by the coordinator's note of 02:26 UTC, not by the protocol's text

4. **C2 compares the noise divided by f.** The protocol holds the largest noise over a zone
   against the chain's zone noise as it is; with f between 0.5 and 2 no scan of the random family
   could lie within 10 %. `checks.c2` divides by the f of the scan first (`noise_over_f` in the
   table). In the held family the second half is printed and not asked, as the protocol says.
5. **Below the outer zone the outer zone goes on with a count.** The protocol's formula gives
   K(s) = 0 below the zone, its sentence says the zone goes on. Built: a sample below the zone has
   the count of the outer zone for 12.5 um of its thickness (count of the zone over its thickness,
   times 12.5).
6. **C1 prints the correlation of the tail itself beside the grain's** (0.91 to 0.99 in the three
   formed families, eyes 6001 and 6005, `run_checks.py`: the tail of two neighbouring samples has
   one shape; only its grain is new).
7. **The noise has the parameter `noise_corr`** with `noise_corr_length_um` (amendment A12). It is
   0 in every family, which is the protocol's noise. Above 0 the noise of one sample is no longer
   the largest of K(s) values but of more (README, section 3); the largest over a zone keeps the
   chain's law.

## C. Readings where the text leaves a choice

8. **C4 is read in two forms that must both pass.** As worded, two exact zeros are "the same
   value"; a second form marks a voxel only when its own value is above 0.02 V. The Dice is taken
   over the samples that have a sample below. "Added to a threshold": a voxel that the rule marks
   is not called lumen, and the level (rule 1 of 4.4: 40 levels, the percentiles 50 to 99.5) is
   searched again. C4 is computed on the composed signal in V, not on the bytes.
9. **C3, "the fullest sample of the inner zone"**: the fullest of the samples whose centre lies in
   the inner zone at more than half of the A-scans. Had it been the fullest of all samples, eye
   6001 would fail C3 as built (0.127 against 0.142) and eyes 6002 and 6004 to 6008 would still
   pass.
10. **The noise-free tail t is the mean of the two volumes, smoothed like T.** The protocol does
    not say whether t is smoothed; the grain T / t of C1 needs both alike.
11. **One generator of stream 3 serves the tail of both volumes**, volume 0 first. The flow has a
    stream for each volume (1 and 2), as the protocol says.
12. **The grain of a formed family is independent between A-scans**, as the protocol says. The
    chain's own speckle is correlated 0.15 along the fast axis; the formed families do not have
    that.

## D. Not built here

13. No cache of volumes (`volumes/{family}/...`, `pictures/`, `index.csv`): the file
    `../protocol/READY_FOR_THE_CACHE.md` did not exist. No tube field and no tube table (2.8).
    `../truth/arrays/field{e}.npz` does not exist yet; `field_truth.py` in this folder makes the
    same arrays in memory from the truth raster, and `joined.py` reads the files once they are
    there. The protocol gives the writing of those files to a script of `truth/`.
14. The door that returns a scan with its truth is `joined.scan`, not `volumes.scan`: the maker
    may not import the truth (C5).

## E. What was checked, and what was not

Checked: every number above against the file named beside it (`as_built_c3_eight_eyes_q0.json`,
`checks_eyes_6001_6005.json`, `checks_eye_6006_q0.json`, `corners_eye6001_q0.json`), each made by
the script named, on simulated prototype eyes with the protocol's seeds. Points 4 to 12 are held
by tests of `test_checks.py` and `test_volumes.py` where a test can hold them (4, 5, 7, 8, 10).
Not checked: the six scans of eye 6006 that the gate reads (scan 0 only); point 2 on any scan but
scan 0; point 3 on any eye but 6001; whether any of the readings of part C is the one that the
protocol's author meant. README.md, section 7, has the full list.
