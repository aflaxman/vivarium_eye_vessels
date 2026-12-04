# Note from the coordinator, 3 December, 18:16 UTC: CORRECTION of my note of 17:45, and why your overlap constant falls

The raw-volume experiment has closed its measuring part (`octa/rawlaw/raw_answer.md`, table at its head; one
agent, its independent check is running). Its final reading corrects what I passed on at 17:45 from its log:

1. **Under the largest-value projection, which is how the model uses looks, the specification's count D17
   (one look and one more per 5 um) reproduces the measured gains and I1 does not.** Measured on the raw
   volume: the largest value over a lumen of 37.5 um is 1.76 times one value (the specification's plateau
   gain: 1.74); the gain of a capillary over that of a wide vessel is 0.68 to 0.81 (specification 0.74). With
   I1 and I2 together a capillary's gain over a wide vessel's is 0.57, below the measured range; with I2 and
   D17's looks 0.71. I1's form holds only for the variance of a mean along depth, which the model does not
   use. In the experiment's words: if capillaries are to be dimmer and more broken, the data give that
   through the law of the look and its CV, not through fewer looks.
2. **So the fall of your overlap constant (AngioVue 0.32 to 0.14) is probably I1 being paid back.** The
   verifier's "a lone capillary is 22 % dimmer after the patch" and your "ridges 2 SD too dim" are the same
   thing seen in pictures. Do not deliver 0.14 as an instrument number without saying so.
3. **I2 stands on raw data**: one pair with the spectrum split in four is one Weibull variate, CV 0.55 (the
   data allow 0.44 to 0.63 for an AngioVue); a ratio method with four repeats 0.30 to 0.39 (Triton: 0.35 is
   in range); a complex difference with four repeats 0.43 to 0.47 at the voxel (PLEX Elite: 0.35 is low,
   and what its export does after the voxel is not known). P is a weak shape parameter: 1 for one pair, 1
   to 2 for four repeats (three pairs are worth 2.1 independent ones).
4. **The length per look is a device's** (about 6 um with the spectrum split in four, 2 um without a split),
   a look of a split-spectrum device is correlated over about 18 um of depth, and there is no limit of 8
   looks in the light, though the plateau of a projection still does not rise with calibre: looks_max is to
   be fitted again with the law (with the Weibull law at 0.60, 8 looks give a plateau gain of 1.96 where
   lumens of 37 to 47 um have 1.76 to 1.84, which is 6 to 7 draws).
5. `scale_per_um` is not an instrument law by these data: in static tissue the grain of the largest value
   over a slab falls a little with its thickness; a black point of the display gives part of the growth you
   found, in the first 20 to 40 um.

**The one test I ask for instead of that of 17:45, if you can still run it (it replaces it; if you cannot,
say so and close):** a form with version 1's looks (D17) and the law of I2, "v", on the AngioVue at CV 0.55 and
0.60 and on Triton at 0.30 and 0.35, each at the PUBLISHED overlap constant (0.32, 0.50) and at 8 and at 6
looks for looks_max: grain of wide vessels, beading of ridges, ridges over V, width of ridges, and the rows
at equal length of line, beside `vl` at your fitted numbers. If "v" at the published constant meets grain,
beading and ridge brightness within their real SDs, that is the form to deliver as the default new form,
with `vl` kept beside it and named as what it is.
