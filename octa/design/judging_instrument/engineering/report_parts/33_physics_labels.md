### 3.3 Labels

`labels.make` gives, per slab, 21 arrays on the export grid (63 for three slabs, 10.3 MB raw, 1.15 MB as compressed npz): `lumen` (share of the pixel, 0 to 255), `centreline` (line, diameter, kind, bed), `visible`, the policies `grader`, `octa500_large`, `giarratano_all`, `rose_thick`, `rose_thin`, `kind` and `bed` of the visible vessel on top, `zone_network` and `zone_graded`, and artifact maps (`replica_signal`, `replica`, `motion_lines`, `displacement_um`, `blink`, `signal_strength`, the event and shadow lists). There is no policy for the ROSE-1 deep label, no artery or vein label that is independent of visibility, and no fine grid.

**Registration** (`tools/registration.py`: the noise-free picture against each label at shifts of -6 to 6 px in both axes, peak refined by a parabola; the label also flipped and transposed in seven ways; `out/registration_physics.json`).

- Orientation is right: correlation 0.22 to 0.90 at the true orientation, 0.03 to 0.08 at the best of the others.
- Labels drawn as strokes (lumen, visible, the stroke policies, kind, bed): -0.05 px in both axes on Triton, -0.09 to -0.10 px on AngioVue (label above and left of the picture). Two causes, both read in the code and matching the numbers: Pillow cuts line coordinates down to whole numbers (half a pixel of the 8-times finer drawing grid), and AngioVue's scan box is an even number of samples wide.
- **The one-pixel line labels (`centreline.line`, `rose_thin`) lie -0.46 to -0.60 px off in both axes**, on both presets and all slabs: they are drawn straight on the label grid with "position minus one half", and Pillow then cuts down. Every centre line is half a pixel (5 um) up and left of its vessel. Not stated; it matters for any centre-line score with a tolerance of one pixel.
- **The labels do not follow displaced B-scans, and the design does not say so.** Triton (one volume), displacement enlarged to 40 um, 6 events: in the 42 displaced rows the lumen label lies 3.9 px from the picture on average (largest block 5.0 px) and its measured offset equals the planted one to 0.1 px; in the other rows 0.07 px. The label stays where the vessel is in the eye. A map `displacement_um` is given (design: "offset of every scan line"), with which the labels of a one-volume device could be shifted afterwards; for two merged volumes the map is the mean of both and cannot be used so. At nominal settings about 6 lines per volume are off by up to 1 px (Triton) or 3 px (AngioVue).
- The artifact maps mark the rows that changed: the picture with motion differs from the one without in 46 rows, and exactly those 46 are marked.
- The zone labels cannot be placed by this method (a round dark zone correlates 0.11 to 0.22 at every orientation).
- **A wide vessel whose axis lies below a slab is missing from that slab's labels although the picture shows it.** `labels.in_slab` sorts a segment by the middle of its axis; the picture comes from the lumen in the volume. In the field 6 mm from the fovea (units network, AngioVue rule) 51 % of the pixels whose noise-free signal is above 0.6 of the plateau in the superficial picture have no lumen label, 52 % no visible label and 61 % no thick label (`out/misc_physics.json`). At the fovea no wide vessel lies that deep (section 4.1 has the shares per field).
- **Artery and vein.** `kind` is the kind of the visible vessel on top. Of the pixels that are more than half artery lumen, 78 % are labelled artery and 22 % capillary (a capillary passes above); veins 80 % and 19 %; where an artery and a vein overlap, 58 % artery and 33 % vein (`out/av_physics.json`). A label of arteries and veins for the large vessels has to come from the lumens by kind, which this prototype does not give.

**Is "visible" what is above the noise?** (`tools/visible_check.py`: 8 noise seeds of one scene; a pixel is found in a scan when it is above the 97.5th percentile of the same slab rendered without vessels, and counts as above the noise when found in at least half of the scans.) The label asks for a peak of 0.08 of the plateau, one number for every slab and scan.

| | superficial | deep complex |
|---|---|---|
| threshold of the detector (grey) | 27 | 73 |
| share of pixels above the noise / labelled visible | 0.49 / 0.52 | 0.18 / 0.57 |
| Dice | 0.86 | 0.49 |
| labelled pixels that are above the noise | 0.83 | 0.32 |
| centre-line pixels labelled visible but not above the noise | 0.16 | 0.59 |
| centre-line pixels above the noise but not labelled | 0.006 | 0.000 |

In the deep complex the label marks three times what a threshold finds: the background of that slab reaches 0.46 of the plateau at its 97.5th percentile, and the label does not know it. Its designer compared the label with the noise-free signal only (Dice 0.91). A caveat in the prototype's favour: its noise is sparse bright voxels, through which an eye or a network sees better than a threshold does.

**Policies against the public labels** (six scenes: the two foveal 3 mm fields of each capillary design, AngioVue 3 mm; measures of `tools/label_measures.py` on both sides; median over scenes; public values measured by me, `out/public_labels.json`).

| label | measure | public | thin volume |
|---|---|---|---|
| Giarratano, every visible vessel (91 px regions; n = 55) | pixel fraction | 0.453 (0.326 to 0.479) | 0.523 |
| | length mm/mm2; stroke px | 28.0; 1.64 | 25.2; 2.07 |
| OCTA-500 3 mm, large vessels (n = 200; provisional copy) | pixel fraction | 0.065 (0.060 to 0.073) | 0.086 |
| | length mm/mm2; stroke px | 2.82; 2.35 | 2.61; 3.33 |
| ROSE-1 superficial, thick (n = 39) | pixel fraction | 0.150 (0.133 to 0.167) | 0.125 |
| | length mm/mm2; stroke px | 5.80; 2.55 | 4.14; 3.05 |
| ROSE-1 superficial, thin | pixel fraction; length mm/mm2 | 0.079; 9.36 (7.65 to 12.3) | 0.108; 12.4 |
| ROSE-1 superficial, gt (thick or thin) | pixel fraction | 0.204 (0.172 to 0.215) | 0.227 |
| share of the thin label inside the thick one | | 0.50 | 0.15 |
| ROSE-1 deep (lines round the zone) | pixel fraction; length mm/mm2 | 0.009; 1.10 | none (its thin rule on the deep slab: 0.122; 14.3) |

The large-vessel label has the right length and strokes one pixel too wide (it draws the apparent width where the public label is a pen stroke), so a third too many pixels. The thick label is short (its cut at a lumen of 15 um is too high for these networks). The union that the ROSE-1 test scores is near (0.23 against 0.20). The thin label lacks the centre lines of the wide vessels that ROSE-1 has. All of it depends on networks and capillary brightness that are not final.

**Folder layout of the harness.** The three sets written from these labels (`out/policy/simset_physics_{svc,inner,dvc}`) pass `evaluate_simulated.py --check-only`. Two things had to be added from outside: the wide vessels' centre lines in `labels/thin`, and a deep label (I used its thin rule on the deep slab, which is not the ROSE-1 policy).
