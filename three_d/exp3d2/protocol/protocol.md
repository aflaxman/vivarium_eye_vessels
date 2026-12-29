# Second 3D training test (3D-2): protocol

In force from the time that its digest stands in `protocol/fixed.json` (29 December 2026).
Everything here is simulated. No real scan, label or picture is read by any part of it.

## 1. The two questions

A small network is taught on simulated 3D scans in which every point is known to be vessel or not.
It is then tried on simulated eyes that it never saw. The place that matters most is where one
vessel lies under another: nobody can label that by hand on a real scan.

1. **Does the network find vessels under other vessels better than the best method that needs no
   training?** The network has seen many made-up kinds of blur, noise and false signal along depth,
   but never the kind of the test. The method without training has its numbers set on that very kind,
   and it is told, as the network learns, at which depths vessels lie.
2. **What does it cost that the depth effects of the test are not those of the training?** A second
   network, alike in all else, is taught on the kind of the test.

## 2. Eyes

All eyes are grown by one frozen copy of the package (`pkg/src`; digest in `fixed.json`), 3 mm at the
fovea with all capillary beds.

| use | seeds | eyes | scans of each |
|---|---|---|---|
| training | 558021 to 558044 | 24 | 24 in each of two families |
| development | 385011 to 385014 | 4 | 4 in each of two families |
| test | 24 of 444001 to 444999 | 24 | 2 in the family of the test |

The test seeds follow from the digest of this text that stands in `fixed.json` (a later note in this
file does not change them): the numbers 444001 to 444999 in the order of the SHA-256 of
`digest/number`, the first 24 of them (`code/grow.py`). They are derived and grown after everything
else is fixed. An eye that the package refuses, or whose vessels leave the volume, is replaced by the
next in that order, and the result says so. Nobody looks at a test eye, its scans or an answer on them
before the reading of section 7 has been made.

## 3. Volumes (`code/maker.py`)

300 x 300 A-scans 10 um apart, 24 samples of 10 um from the inner surface of the retina downward, one
byte each. From the package: the vessels, the beam of the preset `plex_3mm_matched`, the looks, the
gaps of thin vessels, the uneven brightness of the small deep vessels, the law of the speckle.
**Assumed, all of it:** what happens along depth. Nobody has measured that on a clinical device, so it
comes in families:

- `random` (training of question 1): every scan draws anew the width of the blur (9 to 40 um), the
  grain of the speckle (5 to 40 um), the strength of the false signal below a vessel (0.3 to 1.8 times
  the published 0.61, by the calibre of the vessel), how it fades (over 15 to 3,000 um, or in a fifth
  of the scans not), the noise (0.02 to 0.10 V), its likeness along depth, and whether signals add up
  (in half of the scans) or the largest counts;
- `held` (the test, the development scans of the method without training, and the second network): four
  FORMS that `random` never draws. The blur trails downward and sums what it covers, so that a vessel
  stands up to half a sample too deep; the false signal has one weight for every vessel and is as
  bright as its layer; the speckle has another law; the noise is normal. Its false signal never fades
  and its signals add up, which some scans of `random` have as well. Its numbers are drawn anew for
  every scan. **Under thin vessels its false signal is also stronger** than `random` has it as a rule: a
  vessel 7 um wide throws down 0.49 of its signal in a bright layer (0.33 to 0.64 in the middle 80 % of
  the scans), in `random` 0.21 (0.10 to 0.38). So the cost in question 2 is one of strength as well as
  of form.

## 4. Truth and score (`code/maker.py`, `code/score.py`)

A voxel is vessel where, in its upper or its lower half (5 um), at least half of its area is lumen, or
where the axis of a vessel passes through it: a rule applied to the network of the eye alone. A vessel
voxel that the scan cannot show counts neither for nor against anybody: the vessel is in a gap, or no
A-scan sees it, or its signal stays below 0.05 V before any noise.

**Region "under" (the main one):** the voxels that lie below another vessel of their A-scan with at
least one sample free of vessels between. **"under wide":** below a vessel of 10 um or more. **"all":**
the whole volume.

A mark is a voxel whose answer reaches a threshold. It is right where a shown vessel of the region
lies within one voxel in any direction, left out where only another vessel does, else wrong. A vessel
voxel is found where a mark of the region lies within one voxel. **The score is 2PR / (P + R)** with P
the share of right marks and R the share of vessel voxels found, from 0 to 1, for each scan; the score
of an eye is the mean of its scans. Marking everything gives 0.37 to 0.39 in "under".

## 5. Methods

**Without training** (`code/rules.py`): one family of steps: smoothing; removal of the false signal in
three ways, among them the rule of projection-resolved angiography (a voxel is kept where it stands
out from everything above it), and with a share that may be read from the scan itself round every
place; subtraction of the surroundings; a peak along depth; a filter for lines, in the plane, in space
or in eight directions; a weight by depth, the share of vessel voxels in each of the 24 samples over
the training eyes, to a power; a scale by the scan's own noise; the removal of small pieces. All its
numbers and its threshold are set on the 16 development scans in the physics OF THE TEST for the best
score in "under", by a search from seven starts. That favours it. A reviewer whose task was to beat an
earlier form of this method added the share read from the scan, the eight directions, the scale and the
removal of pieces; together they raised its score by 0.04.

**The network** (`code/net.py`): a 3D U-Net of three levels (16, 32, 64 channels; 354,000 numbers).
It reads windows of the whole depth and 64 x 64 A-scans, two at a time, for 16,000 steps (AdamW, 0.002
with a warm-up, falling to a hundredth). Half of the windows are placed about a vessel that lies under
another. Voxels under another vessel weigh three times. Nothing is chosen during a training: the last
state is taken.

- arm R: taught on the 576 `random` scans, seeds 201 to 206;
- arm H: taught on the 576 `held` scans of the same eyes, seeds 201 to 206;
- both arms once more with 8,000 steps, seeds 201 to 203: they show what doubling the training still
  moves, and decide nothing.

**Thresholds.** A network gets the threshold with the best mean score in "under" over the 16
development scans of its OWN family: no number of arm R comes from the physics of the test.

**What was seen before this text was fixed.** One pilot network was taught on `random` for 2,000 steps
(seed 900) and scored on the development scans of both families, beside trial numbers of the method
without training: in "under" on `held` 0.83 for the pilot; 0.80 for that method in its earlier form,
0.84 with what the reviewer added and 0.85 with the weight by depth. No number of a network, of its
training or of the words of section 7 was chosen or changed after that. No test eye existed.

## 6. How far a mean can be trusted

For a difference of two means, two 90 % half-widths by Student's t: that of the eyes (24 differences,
eye by eye, each the mean over the seeds) and, for every arm, that of its seeds (6 means over the
eyes). The range is the difference plus and minus the root of the sum of their squares
(`code/evaluate.py`; on made-up data with a known difference it held the truth in 92 % of 2,000 trials).

## 7. The reading, made once

Both words are read from the score in "under" on the 48 test scans:

| question | difference | word |
|---|---|---|
| 1 | arm R less the method without training | **clearly better** if the whole range lies above 0.05; **better** if above 0; **worse** if below 0; **no better** if below 0.02; otherwise **open**, with the range |
| 2 | arm H less arm R | **small cost** if the whole range lies below 0.05; **large cost** if above 0.05; otherwise **open**, with the range |

Where two words of question 1 fit, the first in the table holds. No further condition is put before a
word. In particular none asks whether a network had stopped learning: longer training would most likely
make a "better" of question 1 stronger, and what doubling moved is told beside it.

Told beside the two words, and deciding nothing: the same differences in "under wide" and "all"; arm H
less the method without training (both know the physics of the test); the overlap voxel on voxel (Dice),
precision and recall; the 8,000-step networks; every eye by itself.

## 8. What the answer will not say

- Nothing about a real scan. The effects along depth are assumed, and the test's kind is one of many.
- Nothing about sick eyes, other devices or fields, or larger networks.
- The eyes of training and test are grown by one model: a network may learn its habits. How much that
  helps it is not measured here.

## 9. Order of work

1. This text and the code are read by reviewers who did not write them, and mended.
2. Both are fixed by digest in `fixed.json` (`code/fix.py`) and pushed.
3. The numbers of the method without training are set; the twelve and the six networks are trained;
   the thresholds are set on development scans. Weights and thresholds are pushed.
4. The test seeds are derived, the eyes are grown, the scans made, all answers counted.
5. The reading is made by `evaluate.py read`, once.

A training that is broken off is taken up again from its last state. A fault of the code that is found
after step 2 is mended, written down here with its time and with what had been seen by then, and what
it touched is done again, from files that are made anew.
