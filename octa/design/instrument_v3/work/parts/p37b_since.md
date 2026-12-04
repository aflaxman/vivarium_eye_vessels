
**What has been learned of this step since version 2**, each with its check; 3.15 says what follows.

*The law of one look.* On the raw volume the estimate of one voxel from one pair of repeats, in a wide
lumen, has the law of a Weibull variate where the spectrum is split (four bands: Kolmogorov distance 0.006
to a Weibull variate, 0.075 to a log-normal one; eleven overlapping bands: the mean of two Weibull variates
0.011, log-normal 0.047) and, without a split, the closed law of speckle; with four bands the mean of
the three neighbouring pairs of four repeats, and that of all six, has the law of the mean of two Weibull
variates (0.004 and 0.009; log-normal 0.046 and 0.047). The lower the CV, the less the form matters: at 0.31 the log-normal
is 0.02 further off than the best law, at 0.56 0.07, at 1.06 0.21. It holds at the model's cell as well
(a box of three depth samples at one A-line). The check derived all of this again with its own code and
classes. The CV of a look is a number of the estimator, to be fitted, with these ranges from that one
system: one pair with a split spectrum 0.37 to 0.77 by the number of bands that the split is worth (0.56
for four bands of a quarter, 0.455 for eleven overlapping); a ratio of intensities or amplitudes with
four repeats 0.25 to 0.39; a complex difference with four repeats 0.41 to 0.46. **Pictures do not show
the law** (forms check): the fit on real layouts chose it by the cost on the pictures the numbers were
fitted on, between forms of unequal freedom; on the check parts the order turned round (cost 5.5 for the
log-normal fit against 9.3 to 17.7 for the six fitted Weibull forms with D17 or I1), and on regions a
Weibull form reaches a planted log-normal truth to a cost of 0.000 by paying with the CV (0.66 for
0.50). Over all 30 scans of the ROSE-1 training folder the real grain of wide vessels (0.103) lies
between what the two laws render (0.093, and 0.114 to 0.121); which half of the scans is asked decides
the answer (0.097 on the 20 fit scans, 0.116 on the 10 check scans). And **a CV does not carry from one
law to the other**: at the same CV and constant the Weibull look beads 15 % less and is 0.03 W brighter.

*The count of looks.* 3.2 has the two rules. The raw volume does not decide between them: the largest
value over a stretch of depth depends on the length of the stretch alone ("under a wide vessel a stretch
of L holds 0.4 + L / 6.9 um draws of a four-band look, whatever the calibre"), and a capillary's count is
that of I1 at the height of its lumen (1.1 to 1.5 draws at 5 to 8 um) and that of D17 at the 9 to 16 um
over which its signal stands (1.6 to 2.5). By a synthetic of the check, which is a hypothesis and one
synthetic, a thin lumen reads 0.75 to 0.79 of the plateau when blood is five times as bright as the
tissue beside it and 0.57 to 0.67 when it is as bright: the answer may turn on the brightness of blood
against tissue and on the width of the bands, two things that the model does not hold and that a clinical
device may have otherwise. Pictures of real layouts do not decide either (forms check, with statistics
and planted answers of its own): at their fitted numbers the two rules differ by 0.38 um of ridge width
and 0.012 of ridge brightness on the regions of the AngioVue, less than what both miss alike and less
than what 1 um of the lumen given to a traced line does (0.025 of brightness); "the regions lean to I1"
does not survive 1 um more of lumen. What would decide: a width that is known beforehand (the point
response of the device, from its maker or from a line phantom), or a raw volume of a commercial band in
which the signal of a capillary can be followed through depth (unchecked: the fit's own list).

*The correlation of the looks along depth.* On the raw volume a look of the full spectrum is a new value
every 4.2 um of depth, with four bands of a quarter every 18.8 um, with bands of a third 13.8 um and of a
half 9.4 um; the same under a vessel (17.1 um) and in static tissue (16.5 um): a property of the band,
not of blood (checked). A Gaussian `speckle_depth_um` of 11 um makes the 15.7 um of that system (the
answer's reading; the split of a commercial device is not public). E3 of version 1 had found that a
correlation over 18 um fits ridges and beading of A3 better and the grain of wide vessels worse (below,
ii). Pictures of real layouts do not pin it: its interval is its box on both devices, and a planted 8 um
came back as 1 to 14 um (forms fit and check). It is not without effect: the CVs that the Triton fit
returned were fitted with 6 and 9 um, and without them the judge's beading on the check eyes falls by 0.7
to 1.2 SD.

*Numbers that fits returned and that are not entered* (4.3 says why; they are quoted so that the next fit
knows where the last ones stood). On real layouts, with the smoothing held at the preset's and the edge
of wide vessels out of the cost (forms fit; the check's wording): `angiovue_3mm`, Weibull, P 1: CV 0.52
[0.32, 0.60] together with a constant of 0.23 [0.12, 0.43] under D17, and 0.50 [0.30, 0.55] with 0.19
[0.11, 0.40] under I1; on the check parts these pairs cost more than the preset as it stands (12.8 and
14.8 for 10.9). `triton_3mm`, Weibull, P 3: 0.30 [0.23, 0.36] and 0.28 [0.20, 0.35], each together with
its own constant (0.59, 0.48) and 6 and 9 um along depth; those triples hold on the check eyes (1.14 and
0.72 for the preset's 2.12, without the edge of wide vessels); a fit on a tracer's layout reads the CV
0.04 to 0.1 low and this fit returned its own planted CVs 0.04 and 0.10 low, so the pictures allow 0.30
to about 0.45. `plex_3mm`: nothing (six scans; constant and CV run to the lower edges of their boxes in
six eyes of six). On networks with the drawn vessels under 15 um and the nerve-fibre bed left out (the
renderer update; unchecked, and conditional on that probe): AngioVue Weibull P 1, CV 0.60 with a constant
of 0.14 under I1; Triton P 3, 0.41 with 0.40; PLEX Elite P 1, 0.30 with 0.44. The two kinds of fit do not
agree in the CV, and the forms check says what may lie between them: on a real layout most of the
beading is the layout's own (with the speckle off the judge's beading keeps 58 % on the regions and 85 %
on Triton scans), a network has less of it, and a fit on networks puts it into the CV; a hypothesis as to
the cause, a finding as to the fact (with the real-layout numbers today's networks render capillaries
3.6 to 5.6 SD too smooth and beds 3.8 to 9.7 SD too closed).

*Red cells in single file* (the continuity experiment's I3: trains along a capillary, new at every
repeat) are not part of the chain. The raw volume has nothing at the voxel that needs them, and along a
capillary nothing could be measured; on an unseen eye they add 2 to 3 free ends per mm to the tracer's
drawing and open the deep slab at a fixed share of white, for about twice the time of an acquisition
(continuity check). `not_taken.md` has the entry.
