### 6.3 Lines

A centre line is drawn piece by piece. Both ends of a piece (at most 15 um, so at most two pixels) are
taken to the picture through the offset of the B-scan and the strips each falls in; the pixels are those
that hold the points of the straight line between them at steps of a quarter pixel (`raster.lines`,
built). When all pieces are drawn, the mask is thinned to lines one pixel wide with
`skimage.morphology.skeletonize(mask, method="lee")`; the values are kept on the pixels that remain. A
stroke of width w is the set of pixels whose centre lies within w / 2 of such a line before thinning
(`raster.strokes`, built).

**The thinning method (as built, and other than version 2).** Version 2 named `skeletonize` without a
method. Its default (Zhang's) is not a thinning of drawn lines: it removes pixels from the free end of a
line that runs along one diagonal (drawn at 45 degrees, 11 of 16 placements of a line lose half of the
line or more), and what it leaves depends on which diagonal. Lee's method keeps the ends. The measures
are another matter and keep the default: `label_measures` of `vnv/octa_measures.py` reads the skeleton
of a label of pixels, the public labels were measured with it, and their numbers stand with it (a stroke
of width w reads 0.93 to 0.985 w by area over that skeleton).

The **length** of a line label is counted as the engineering judge's `line_length_px` counts it: a step
between 4-neighbours is 1 pixel, a diagonal step sqrt(2); the length of a pixel label is that of its
skeleton; a stroke width is area over length. Public and rendered labels are measured by this one
function (`vnv/octa_measures.py`, built). The count is not the true length: a straight line at an angle
a to the grid counts cos a + (sqrt 2 - 1) sin a per unit of length, which is 8.2 % too much at 22.5
degrees and right along the axes and the diagonals; T-L5 allows for it. And where an **amount** of a line
label is fitted or compared (6.5, V4), it is the area that the harness scores, the lines grown by a pixel,
not a length that counts links between pixels: a broken line looks shorter by its links and not by its
area (grader check: lines 1.24 times the graders' by pixels where the fit, by length, had 1.03).
