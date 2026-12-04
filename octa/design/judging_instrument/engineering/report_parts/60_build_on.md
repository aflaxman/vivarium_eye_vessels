## 6. What to build on

Neither prototype can go into the package as it is, and neither should be thrown away. They fail in different places: the thin volume is right about depth and wrong about labels and organisation; the export prototype is right about labels and organisation and wrong about depth. The parts fit together, because the difference in cost between them is one of organisation and not of the model (section 3.7).

**From the thin volume: the model in depth.**

1. The layer interface: an object with `boundary(name, x_mm, y_mm)`. It took the layer descriptions of all three capillary designs through one adapter of 60 lines, unchanged (section 2). The specification of the capillary model should name this as the thing an eye hands to the instrument, and it must contain everything that moves a bed in depth (the growth design's `lowered` did not).
2. Slab rules as data in the preset (a named boundary and an offset for the top and the bottom of each slab), so that AngioVue, Triton and PLEX cut their own slabs, and `slab_bounds`, `slab_mask`, `project` (maximum or mean).
3. A vessel is in every slab that its lumen reaches: lumen per depth cell, not one slab per segment.
4. The flow response switched on, with speeds read (`flow_response`); with it, capillaries without flow and slow flow act on the picture without any change to the instrument.
5. All slabs of an acquisition cut from the same cells, so that their backgrounds and their speckle agree.
6. The preset as one frozen dataclass in the code and new devices by `replace`; pictures and labels on the export grid of the device, whatever its acquisition grid.
7. Later, when wanted: the volume as an output.

**From the export prototype: the organisation, the labels, the randomiser.**

1. `Scene` once per eye and preset, `render(scene, seed, strengths)` per acquisition, a `Shot` that records what acted where. Three quarters of the thin volume's 20 CPU s per acquisition is geometry that belongs in such a scene; what would be left is about 5 CPU s.
2. The fine grid (four times the A-scans) with exact lumen coverage, and the raster with its measured correction for Pillow (to be held by a test).
3. The label module: labels made in the geometry that was acquired, so that they follow displaced B-scans (0.14 px against 3.9 px); exact lumen per kind; "visible" as the noise-free signal against the noise level of the slab at the scan's signal strength (Dice 0.94 against 0.49 in the deep slab), which also needs no response table; the artifact maps with `doubling_um`.
4. `randomise.draw(preset, seed, amount, population, only)`, which returns strengths and leaves the preset alone, so that a scene serves all acquisitions of an eye and labels need nothing new.
5. Named random streams (with `numpy.random.SeedSequence` in place of the sum of character codes).
6. The display chain per device (grey levels, JPEG for Triton) and, if the measuring judge finds its backgrounds nearer to real pictures, their families and fitted numbers, drawn once per acquisition in depth cells that the slabs share.
7. Its `README.txt`, and its and the thin volume's bench computations as the start of a test file.

**From neither; to be written new.**

- Checks of input in the manner of the package (`parameters()` that refuses unknown names; messages that name the entry): units and ranges of the network columns, a field inside the network, a volume as tall as the layer object says, a count of what fell outside any slab, and a warning when a slab of a device holds almost no vessels.
- The depth axis of the volume. Today it is 50 bins of 5 um from the inner limiting membrane down to 205 um. It has to reach as deep as the layer object says (two of the three designs need 400 um and more round the disc), and what a slab shows where it has no thickness has to be decided: at the centre of the pit the thin volume leaves the core of the zone black in every picture, where real pictures have noise and the export prototype's fitted profile is near their level (section 3.6).
- Parameters as a table like `observation.PARAMS`, each number rounded, with its evidence and its data set beside it; one place, no JSON that overrides code.
- The label policies, against the public labels: stroke widths (0.4 to 1.1 px too wide in both), the thin label by what is visible with the wide vessels' centre lines in it, a ROSE-1 deep label that is a ring round the zone, a label of lumen without flow.
- Tests that assert (the lists in sections 3.7 and 4.7), the three determinism tests and the registration test of `engineering/tools` among them.
- No cache beside the code and none that grows without bound.

**If the measurements and the panel say that the export prototype's pictures are clearly the more real**, the same list holds with the trunk turned round: keep its code and replace its depth handling (items 1 to 5 of the first list). That is the shorter path. It was already half done from outside in this trial (the slab rule of each device and the designs' layers by moving nodes in depth), and it leaves three things for good: no volume, no projection other than the maximum, and a background of every slab of every device that can only be fitted on real exports of that device.
