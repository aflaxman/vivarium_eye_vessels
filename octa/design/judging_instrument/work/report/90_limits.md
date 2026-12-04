## 9. Limits of this measurement

- Slabs are cut by bed label for both prototypes (section 1.2). A design's own layer surfaces, its foveal pit and
  any vessel that crosses a slab boundary are therefore not tested here; the thickness of each bed is kept.
- The Zeiss whole-retina slab is compared with the thin-volume prototype's `retina` slab at 3 mm and with its
  slab of all beds at 6 mm (it renders no `retina` slab there), and with the export prototype's slab of all beds
  at both sizes.
- A real deep export is not on the display scale of the superficial export of the same scan (section 4.5), so
  every deep-slab number "against V" compares exports as they are. Both prototypes are judged by the same reading,
  but a prototype can only meet it if its preset has the device's scale for that slab.
- Real pictures of one device and slab differ between data sets by as much as the two prototypes differ from
  each other (section 4.4). The tables use ROSE-1, OCTAGON, AROMA and the Edmond controls as they are; the
  Edinburgh regions have a table of their own.
- AROMA: scans graded "Good" only. Edmond: the device is not named in the files. OCTAGON holds healthy and
  diabetic eyes; I did not separate them.
- Three noise seeds per network (nine and twelve on the 3 mm stand-ins for the rate of lines). Medians over 18 pictures
  (3 mm) or 9 pictures (6 mm) per prototype and device; the spread between seeds is small against every miss
  reported here, but the two eyes per design are not a sample of eyes.
- Widths are read by bilinear interpolation (adds one pixel / sqrt(6) of blur), ridges 3 to 5 % under their true
  peak, skeletons up to 8 % long. The same code reads real and rendered pictures, so these biases cancel in a
  comparison but not in an absolute number.
- The ridge reading stands for capillaries only while capillaries are bright enough to be found: in the
  thin-volume prototype below 6 um it reads arterioles and crossings instead (section 4.2). The reading by true
  lumen inside a rendered eye (section 5.9) does not have this fault, but exists for renderings only.
- Both prototypes show the exported grey level as a straight line of the signal. If a device's export bends
  that line, the lumen that a real ridge brightness stands for shifts with it; nothing in the pictures settles
  this, and the two real AngioVue sets cannot be told apart by it.
- The lumen of a capillary has two published meanings (the red-cell column seen with adaptive optics, 4.3 to
  5.8 um; the lumen of histology, 6.9 to 8.3 um; Mo's fluorescein lumens include the plasma). Which of them an
  instrument should be given is a decision for the interface between network and instrument, and the statements
  of section 4.3 are given for both.
- Speeds: no published link from the decay rate of the signal to a speed in mm/s (research file of this project).
  Both prototypes use the same linear rule; I varied the speeds, not the rule.
- Not measured: blink, vignetting, tilt, floaters, doubling and the randomised acquisition of either prototype
  (only the nominal acquisition, signal strength and defocus were rendered); labels; anything at 6 mm on phantoms
  beyond brightness against lumen.
