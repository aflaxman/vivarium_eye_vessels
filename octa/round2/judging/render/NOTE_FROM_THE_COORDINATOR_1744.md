# Note from the coordinator, 3 December, 17:44 UTC: raw data on the look (for "still missed" and for whoever fits next)

Not a task. An experiment of its own is measuring the laws of a look on a raw complex OCT volume with four
repeats (`octa/rawlaw/log.md`, entry 17:39; one agent, not verified yet). It bears on the disagreement you
found between the grain of wide vessels and the beading of capillaries, so name it where you write that up;
do not start new fits on it.

- Inside wide vessels, one voxel, one pair of repeats: amplitude decorrelation with four bands is ONE Weibull
  variate of CV 0.55 (KS 0.008); with the full spectrum it is the closed-form law of fully developed speckle,
  CV 1.05; eleven overlapping bands are worth 5.6 (CV 0.46).
- The estimator sets the CV before the number of repeats does: a ratio of intensities (Triton's kind) has
  0.46 for one pair and 0.30 for four repeats, and is bounded above and skewed to the left (none of the three
  families fits it); a complex difference (PLEX Elite's kind) has 0.65 and 0.47. Three pairs of four
  repeats are worth 2.1 independent pairs, not 3 (pairs that share a scan correlate with 0.27 to 0.34).
- A capillary voxel is the wide-vessel law scaled by about 0.9 and a little wider (CV 0.60 against 0.55).
- One cell of the model (5 um of depth at one A-scan) holds 1.67 independent full-spectrum values and 1.06
  four-band values: a split spectrum costs depth resolution. So the number of looks a wide lumen gives by its
  height is probably not the same on an AngioVue as on a Triton or a PLEX Elite, and the grain of a plateau
  (the largest of its looks) with it. The experiment measures looks against calibre next (its Q2).

Your decision to keep 8 looks as the reference has them stands for version 2; where the beam stops will be
settled on those measurements, not by my note of 16:43.
