# Note from the coordinator, 3 December, 17:45 UTC: looks against calibre on raw data, and one bounded test if you are still fitting

The raw-volume experiment has its entry on the looks of a lumen (`octa/rawlaw/log.md`, 17:44; one agent, not
verified yet). It names a cause for the disagreement between grain and beading that your fits found on every
device:

- A lumen holds one independent full-spectrum value per 4.1 um of its height (I1's form, max(1, h / l), not
  1 + h / l). With the spectrum split in four: one per 18 to 20 um by the variance, and one per 6.5 um by
  what the largest value over the lumen is worth, which is what a maximum projection uses. So the model's
  "5 um per look" lies between a split-spectrum device (about 6.5 um) and a full-spectrum device (2 to 4 um).
- There is no ceiling: the largest value over the lumen keeps growing with the calibre up to 47 um (four
  bands: 2.6 / 4.5 / 5.9 / 7.3 draws at 19 / 29 / 37 / 47 um), where the model stops at 8 looks.
- A capillary holds one four-band value, or two to four full-spectrum values.

What that would do in the model: on a full-spectrum device (Triton, PLEX Elite) a wide vessel has two to
three times the looks the model gives it, so its plateau is less grainy at the same CV, and a larger CV can
then serve the beading of capillaries; on the AngioVue a little fewer.

**One bounded test, only if `fit_core` is still at hand and you have the time (it is not owed):** for Triton
and PLEX Elite, at your best overlap constant, the grid of CVs once more with a depth per look of 3 um and no
ceiling of looks (or the highest ceiling the module takes), and for the AngioVue with 6.5 um: do the grain of
wide vessels and the beading of ridges then agree on one CV? Report the two CVs each statistic asks for,
before and after. If the module does not take a depth per look without a rebuild of scenes that costs more
than half an hour, say so and leave it: a later stage will do it.
