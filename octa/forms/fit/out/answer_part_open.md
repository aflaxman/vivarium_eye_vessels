## 9. Still open, and what would close it

1. **D17 or I1.** Not decided by en face pictures with these layouts, and by the planted cases not decidable
   by them: the fits of the two differ by 0.6 to 1.2 um of ridge width, and 0.05 px of smoothing or 1 um of
   beam is as much. It needs either a width that is known beforehand (the point response of the device, from
   the makers or from a line phantom) or a raw volume of a commercial band in which a capillary's signal can
   be followed through depth. The one fit that answered differently for the two (14 um along depth: D17 yes, I1
   no) rested on the grain of wide vessels of the fit scans, and the check parts took it back (4.6).
2. **The width that is missing on tracer layouts** (ROSE-1 1.4 to 2.7 um, OCTAGON 1.6 to 1.9 um at the preset's
   smoothing). 1.3 um of it is the tracer's layout (measured on the AngioVue's regions). The rest: beam or
   smoothing; the beam is the cheaper place on the Triton (probe). A fit with the beam free, on hand layouts
   or on tracer layouts corrected for their bias, is stage 3's.
3. **The edge of wide vessels** (2 to 4 um too sharp under every form on the AngioVue and, at the preset's
   smoothing, on the Triton; 4 to 6 um on the PLEX Elite): the layout of a wide vessel as pieces
   of one lumen (ROSE-1's hand strokes give 1.6 to 2.0 um more), a wide lumen's own soft edge, or blur. Not
   separated.
4. **Beading of capillaries against grain of wide vessels on the AngioVue.** On ROSE-1's fit scans nearly every
   fit leaves capillaries too smooth for wide vessels that are too grainy (the renderer update's finding on
   networks), and no number of the model gives both. On the check scans, whose wide vessels are grainier (0.116
   against 0.097), that miss is gone or turned round (section 6). Why the two halves differ was not looked at;
   until it is, this is no finding on the device. What both halves share under nearly every label:
   capillaries too dim (ridges over V 0.3 to 2.1 SD low on the check scans) and wide vessels with too sharp an
   edge. Not explained.
5. **What every form misses alike on the Triton's check eyes**: beds too open at equal length, 2 to 4 SD too
   many free ends, runs a fifth too short, beading along strands 3 to 6 SD too high while the judge's beading
   is met. Layout (lumens that step from stretch to stretch; capillaries the tracer does not find) or
   instrument (a tail under capillaries, which the light's form has and which brings the free ends to the
   real number)? Not separated.
6. **The correlation along depth and the limit of looks**: the pictures do not pin them (planted). A design
   four times as large would halve the surfaces' share of the intervals; the grain of wide vessels would
   still differ by 0.02 between two halves of ROSE-1.
7. **The floor on the AngioVue**: what law of a cell gives a spread that grows with the tissue where there is
   no vessel (a cut does not, in the family of 3.9). And on both devices: what between the lines of the ring is
   vessel.
8. **PLEX Elite**: see section 3.3; six scans.

## 10. Not done

- No fit used more than 10 scans of a device (10 of 20 ROSE-1 fit scans, 10 of 24 OCTAGON fit eyes, 6 of 73 AROMA fit
  scans); the other fit scans were not rendered. The surfaces are polynomials through 80 renderings a form
  on scans (504 on regions): their noise is in every interval, and at the planted points the surface of the
  grain of wide vessels read 1.1 to 1.5 SD high four times of four (a response that bends more than its
  polynomial).
- The deep slab: nothing rendered; the tail that D8 casts into the slab below was not held against a deep
  picture; the tail's weight by calibre was not fitted.
- The beam was probed (two runs), not fitted; no fit has it as a free number.
- The planted test of the choice was run on the Giarratano check regions and the OCTAGON check eyes, not on
  ROSE-1's check scans and not for the PLEX Elite. No planted truths were made for the PLEX Elite at all.
- P was a free number with three levels in every fit; no separate run tested a planted P other than the
  start value.
- The lumen nuisance on scans was probed on 4 ROSE-1 scans at the fitted numbers, not carried through a fit.
  The tracer's bias was measured on the AngioVue's regions only and carried to scans and to the Triton by
  assumption.
- The floor: variants compared, nothing fitted; one seed; no mask with another law of a cell than Laplace.
- Two real acquisitions of one eye were not compared; the spread between acquisitions in every table is
  the model's.
- The makers' lateral resolutions (15 um, 20 um) are from memory and were not looked up.
- The fit code has no unit test of the bootstrap's coverage beyond the two planted truths per device and
  `test_surface.py`.
