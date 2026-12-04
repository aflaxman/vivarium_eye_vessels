
As built, three things that version 2 left open. (1) Where `export_pixels` differs from `a_scans`,
`shot.linear` and `shot.clean` are resized bicubically like the picture and then cut to their range
(`linear` at 0, `clean` at 0 and 1): uncut they had 10 to 31 % of their pixels below 0. None of the six
presets resizes. (2) The white per picture takes its percentile from the superficial picture after the
row offsets and the local background are taken away; the slab has to be named `superficial`, and a preset
with a `white_percentile` and no such slab is refused. Where the white is not above the black (an empty
superficial picture on such a device) what lies above the black is shown white and the rest black.
(3) A preset with a number that the chain cannot compute with is refused by `acquire` by the name of
its field (`volumes` other than 1 or 2, a negative gain, `gamma` not above 0, `levels` outside 2 to 256,
`white_grey` outside 1 to 255, `jpeg_quality` outside 1 to 100 and the like).

**A white per export, not per device** (renderer update; unchecked). The same instrument is shown with
other displays in different data sets, and a preset holds the display of the export it was set on (A3:
ROSE-1; the Giarratano regions are the same device). Two findings of the update, neither checked by
anyone: the curve of the length of line against the cut (8.8) cannot set a white, because its cuts are
shares of the picture's own 99th percentile (none of the development exports clips that percentile: W is
210 on ROSE-1, 212 on the Giarratano regions, 239 on OCTAGON, 215 on AROMA Good); and the Giarratano
regions are not a display 1.25 times brighter than ROSE-1 (top and bottom of their grey scales agree,
the middle is fuller). So the white of a preset stays set on the plateau of wide vessels at its real
grey level (fit step 2), and what makes the regions fuller in the middle is open.
