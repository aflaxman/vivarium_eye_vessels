# Pilot training sets: capillary prototypes x instrument prototypes

Made in the night of 3 December 2026 for the pilot of the pre-training test. Code: `code/` (start with
`code/README.md`). Trail of the work, with every experiment and what came out: `log.md`. All numbers
below were measured on this machine by the scripts of `code/`; the per-sample records are in
`work/records/`.

In short: 18 sets of 128 pictures each are made and pass the harness's check. Their labels come from the
networks, never from the pictures. Four things a user of the sets must know before training (sections 4
and 8): the labels of "every visible vessel" are wider than the real rater's marks; the picture-plane
instrument's thick label marks much more than ROSE-1's; the deep label traces three times the length
that the ROSE-1 graders traced (twice their pixel fraction); and the two trees-only deep sets have
empty labels in every picture.

## 1. The sets

18 folders under `sets/`, each one slab of one combination, each with 128 pictures (32 eyes x 4
acquisitions) of 304 x 304 px at 9.87 um per pixel, 8-bit grey PNG, in the layout of the harness
(protocol section 6):

| capillaries | instrument "physics" (thin volume) | instrument "export" (picture plane) |
|---|---|---|
| design mesh | `mesh_physics_svc`, `mesh_physics_dvc` | `mesh_export_svc`, `mesh_export_dvc` |
| design units | `units_physics_svc`, `units_physics_dvc` | `units_export_svc`, `units_export_dvc` |
| design growth | `growth_physics_svc`, `growth_physics_dvc` | `growth_export_svc`, `growth_export_dvc` |
| ablation a, trees only: the drawn arterioles and venules, no capillary | `trees_physics_svc`, `trees_physics_dvc` | `trees_export_svc`, `trees_export_dvc` |
| ablation b: mesh built on a node table without the twigs thinner than 12 um | `meshnotwigs_physics_svc`, `meshnotwigs_physics_dvc` | not made (the task asks for one instrument) |

- `*_svc`: the superficial slab; `labels/all`, `labels/large`, `labels/thick`, `labels/thin`. Meant for the
  tests `giarratano`, `rose1_svc` and `octa500_3m`. For the last the harness warns that the slab is not
  the inner-retina projection of OCTA-500; the vessels of the label lie in the superficial slab all the
  same (outside it: 0.0001, 0.004 and 0.007 mm/mm^2 of the 2.5 mm/mm^2 in mesh, units and growth).
- `*_dvc`: the deep slab that the AngioVue shows (the deep complex); `labels/thin` only. Meant for
  `rose1_dvc`.
- A superficial folder also satisfies the harness's policy `thin`, so `evaluate_simulated.py` without
  `--tests` would train it for ROSE-1 deep as well. Pass `--tests giarratano,rose1_svc,octa500_3m` for a
  superficial set and `--tests rose1_dvc` for a deep one.
- Names: `e<seed>_a<acquisition>.png`, seeds 6001 to 6032, acquisitions 0 to 3. Sorted by name an eye
  stays together, and the last tenth (12 names) are the eyes 6030, 6031 and 6032: the harness's
  validation part is three whole eyes, its training part the other 29.
- Eyes with an even seed are mirrored left to right (picture and labels), so half of the eyes are "left"
  eyes.
- `meta.json` of each folder: the keys the harness requires (`"device": "optovue_rtvue_xr"`, `"slab"`:
  `svc` or `dvc`, one sentence per label) and, free, what the set is, the mean label fractions and the
  real ones.

| set | MB | mean grey of the pictures |
|---|---|---|
| `mesh_physics_svc`, `_dvc` | 12.8, 9.4 | 42, 50 |
| `mesh_export_svc`, `_dvc` | 14.6, 10.6 | 86, 87 |
| `units_physics_svc`, `_dvc` | 12.6, 9.3 | 41, 51 |
| `units_export_svc`, `_dvc` | 14.2, 10.5 | 83, 87 |
| `growth_physics_svc`, `_dvc` | 12.5, 9.3 | 41, 47 |
| `growth_export_svc`, `_dvc` | 14.2, 10.6 | 84, 86 |
| `trees_physics_svc`, `_dvc` | 9.3, 7.9 | 24, 28 |
| `trees_export_svc`, `_dvc` | 11.4, 8.6 | 42, 30 |
| `meshnotwigs_physics_svc`, `_dvc` | 12.8, 9.4 | 41, 50 |

## 2. How they were made

One chain, `code/run_all.sh`, one process at a time; every stage skips what exists.

1. **Eyes.** Seeds 6001 to 6032 with `plexus.run` and `network.vessel_network` of the package at commit
   c632059 (the commit of the working tree when the pilot began). 59,800 to 62,000 node-table rows per
   eye; caliber trait 0.905 to 1.104; planned avascular zone 0.35 to 0.53 mm in radius.
2. **Networks.** The 3 x 3 mm field at the fovea, by each prototype as its own driver calls it, with its
   default parameters and its own margin: mesh `build.make_network` (network kept 0.4 mm beyond the field,
   built 0.9 mm beyond), units `assemble.make` with margin 0.6 mm (as its `make_networks.py`), growth
   `beds.Field(...).build()` (0.4 mm kept, built 1.55 mm beyond). Both instruments read at most 0.1 mm
   beyond the field. With each network the layer boundaries of the eye are stored on a grid of 10 um, from
   the layer model of the prototype that made the network (`e<seed>_bounds.npz`): both instruments take
   their slabs from it.
   - Ablation a, `trees`: the segments of role "tree" of the mesh network (the rows of the node table,
     with mesh's depths, speeds and layer model). Nothing else: no capillary, no connecting vessel.
   - Ablation b, `meshnotwigs`: the mesh prototype on a copy of the node table from which every tree end
     thinner than 12 um is taken away until none is left (the engineer's `run_variant.py`, "twigs"). Half
     of the tree ends of these eyes are thinner than 12 um; 5,300 to 17,300 rows go per eye.

   | network | segments per eye (median) | vessel length in the field, mm/mm^2: all / capillaries / lumen 19.8 um and more |
   |---|---|---|
   | mesh | 112,569 to 178,539 (145,339) | 76.6 / 61.7 / 2.48 |
   | units | 159,931 to 207,866 (187,308) | 84.2 / 64.6 / 2.50 |
   | growth | 70,172 to 108,109 (85,843) | 83.4 / 67.6 / 2.50 |
   | meshnotwigs | 114,289 to 180,356 (146,563) | 75.6 / 62.5 / 2.48 |
   | trees | 2,343 to 3,024 (2,750) | 7.19 / 0 / 2.48 |

3. **Pictures.** Preset AngioVue 3 mm of each instrument (304 x 304 A-scans, 9.87 um), four acquisitions
   per eye. Acquisition seed = 10 x seed + acquisition, the same for every network and both
   instruments; it seeds the instrument's own sampler for training data and the acquisition's noise.
   - physics: `octa_instrument.randomise(preset, default_rng([acquisition seed, 31]))` gives a changed
     preset and strengths; `render(..., seed=acquisition seed)`. Slabs `superficial` and `deep_complex`
     (the device's superficial and deep). What the sampler drew for the 128 acquisitions: 12 clean
     scans; projection removal "none" in 36 and "residual" in 92; motion or blink events in 67; defocus
     in 22; shadows in 20; a misregistered second volume in 4; beam 7.8 to 12.0 um.
   - export: `randomise.draw(preset, acquisition seed)` with its defaults (amount 1, population
     "clinic"); `render(scene, acquisition seed, strengths)`. Slabs `superficial` and `deep` (the deep
     complex after the device's projection removal). What the sampler drew: defocus in 21, tilt in 10,
     floaters in 20, a blink in 6; displaced B-scans in 84 (in the first volume in 53, up to 1.75 px in
     up to 7 bands; in the second in 69, up to 1.5 px); line artifacts in 40.
   - Slab rule of both: superficial from the inner limiting membrane to 9 um above the IPL/INL border,
     deep complex from there to 9 um below the OPL/ONL border (Lavia 2019, as both prototypes state it),
     on the layer boundaries of the eye.
4. **Labels**: section 3. **Meta and fractions**: `05_finish_sets.py`. **Check**: `06_check_sets.sh`.
   **Sheets**: `07_sheets.py`.

What had to be done so that the prototypes could be used together. No file of a prototype was changed
(`code/proto/`, sha256 in `code/proto_sha256_at_copy.txt`, compared again when the sets were finished:
all 110 files identical; the designers' model files are the ones the engineer copied, compared byte by
byte); everything is done from the calling scripts:

- **Layer model for physics** (`03_render_physics.py`, `DesignLayers`): the prototype asks an object for
  the depth of a boundary by name. It gets the eye's five inner boundaries and the pigment epithelium
  from the stored grid (bilinear); the boundaries in between (end of Henle's fibres, ELM, ellipsoid zone)
  at the shares of the outer retina that the prototype's own layer table has, Bruch's membrane 20 um
  below the epithelium. Those last four only set the reflectance of tissue below the deep slab.
- **Layer model for export** (`04_render_export.py`, `label_rules.Bounds.slab_coordinate`): the prototype
  takes two flat depths (0.091 and 0.200 mm). The scene is given a copy of the node table whose depth is
  re-expressed so that a node is below 0.091 exactly where it is below the superficial slab of the eye,
  and below 0.200 exactly where it is below the deep complex. The prototype uses depth for nothing else
  than the slab of a segment and the place where a segment is cut at a boundary. Checked: of 101,903
  uncut segments of one scene none is in another slab than the eye's layer model puts the middle of its
  axis, and the physics prototype's own slab rule agrees with the same model for all 105,385 segments.
  The share of the slab present at a place (the pit profile of the static background) is left as the
  prototype has it: its fitted profile round the outline of the avascular zone that each network's
  description carries.
- **Volume of physics deepened from 205 to 250 um** (module value `INNER_BOTTOM_UM`). The prototype's
  volume fits its stand-in layers, whose deep slab ends at 190 um. In the layer models of the three
  designs the deep slab reaches 187 to 233 um; it lies below 205 um in 25 (mesh), 20 (units) and 15
  (growth) of the 32 eyes, over 19 %, 16 % and 11 % of the field on average, and there the lower part of
  the slab was missing from the first test pictures (a dark crescent nasally). One value for all sets,
  so that an acquisition seed gives the same noise in every set.
- **Speed of physics**: what it computes from the network alone (the lumen on its fine canvas) is kept
  between the four acquisitions of an eye; the pictures are bit-identical with and without (checked on
  both slabs, three renders). Its labels need a response table per preset, and its sampler changes the
  preset in nine scans of ten (117 tables for 128 acquisitions): the table is made with the prototype's
  own `channels.widening` on a field of 100 x 100 A-scans at the same pitch instead of 304 x 304, which
  gives the same 15 rows within 0.2 um of width and 0.004 of peak signal (3 s instead of about 60 s
  each).
- **Package pinned**: at 01:37 the working tree of the repository moved from commit c632059 to 3c41a5f
  (another session merged its work). The growth prototype calls the private `plexus._faz_outline` with
  an argument that the new commit no longer takes, and stopped. From then on every stage runs a snapshot
  of c632059 (`code/package_c632059`, made with `git archive`; the repository is only read). Checked: the
  new commit grows the same eye (6001: node table, sites and trees identical), and networks built before
  the snapshot under either commit are byte-identical when built again with it (units, meshnotwigs,
  mesh, growth, one eye each).

## 3. Label rules

Every label is computed from the network and the acquisition; none is made from a picture. Each rule
below is given exactly. "The prototype's own code" means that the lines of its label function that make
this label are run unchanged from my script; the result was compared with the whole function on one
acquisition and is identical (`verify` of both render scripts).

What the real labels mark was measured first with the harness's loaders
(`code/measure_real_labels.py`, numbers in `work/real_labels.json`; training parts, test parts in
brackets):

| real label | pixel fraction | length | width of the marks |
|---|---|---|---|
| Giarratano, every visible vessel | 0.434 (0.389) | skeleton 26.1 mm/mm^2 (24.3) | area over skeleton length 1.69 px (1.62) |
| OCTA-500 3 mm, large vessels | 0.066 (0.068) | skeleton 2.81 mm/mm^2 (2.90) | 2.37 px (2.36); along the skeleton 71 % of the length is 1 to 2 px wide, 25 % 3 to 4 px, 3 % wider |
| ROSE-1 superficial `thick_gt` | 0.157 (0.138) | skeleton 6.2 mm/mm^2 (5.3) | 2.57 px (2.68); 59 % 1 to 2 px, 37 % 3 to 4 px, 4 % wider |
| ROSE-1 superficial `thin_gt` | 0.083 (0.084) | 9.9 mm/mm^2 (10.1), of which 4.6 on thick vessels and 4.5 off them (4.1 and 5.3) | one pixel |
| ROSE-1 superficial `gt` = thick or thin | 0.198 (0.185) | | |
| ROSE-1 deep, lines | 0.0094 (0.0087); grown by one pixel 0.036 (0.033) | 1.1 mm per mm^2 of image (1.0); 14.8 mm/mm^2 inside the ring (14.2) | one pixel |

"Training part" is the harness's training split (Giarratano 21 regions, OCTA-500 140 images, ROSE-1 25).
`meta.json` and `work/fractions.md` quote the protocol's number for the real training labels of ROSE-1
superficial, 0.197 (protocol section 5); my measurement gives 0.198 on the 25 images of the split and
0.197 with its five validation images.

ROSE-1 deep, the ring: about the centroid of the lines' convex hull, in 36 directions, the innermost
line lies at a median radius of 321 um (sd 75 um between images). Measured outward from the innermost
line of its direction (smoothed over three directions), half of the line pixels lie within 122 um, 90 %
within 245 um, 95 % within 275 um.

### 3.1 `labels/all` (policy of Giarratano): each prototype's own policy and code

- physics, `giarratano_all`: every segment whose middle lies in the superficial slab and whose peak
  signal (response table of the acquisition's preset at the segment's lumen, times the flow response of
  its speed) is at least 0.08 of the plateau (the default of `labels.make`), drawn as a stroke as wide
  as the instrument shows a vessel of that lumen at half height, at least 1.6 px; strokes are drawn
  eight times finer and a pixel is vessel when at least half of it is covered.
- export, `policy_giarratano` = `visible_superficial`: per layer of the superficial slab, a fine pixel
  is vessel when the noise-free signal there is at least half the signal on the nearest centre line of
  the layer and that ridge is above the visibility threshold of the scan (the 97.5th percentile of the
  static background at the edge of the avascular zone at the scan's signal strength); in the geometry
  of the first volume; a pixel is vessel when at least half of its 16 fine pixels are.

### 3.2 `labels/thick` (ROSE-1 `thick_gt`): each prototype's own policy and code

- physics, `rose_thick`: visible segments (as above) of the superficial slab with a lumen of 15 um or
  more, as strokes of the width the instrument shows, at least 2 px.
- export, `policy_rose_thick`: segments of the superficial slab that are not capillaries (kind artery or
  vein) with a radius of 4.5 um or more, as strokes 2.6 px wide joined with their footprint (lumen under
  beam, overlap law and smoothing, at half of the plateau).

### 3.3 `labels/thin` of the superficial slab (ROSE-1 `thin_gt`): the prototypes' choice of vessels, completed and drawn by the pilot

The harness's layout, like the real `thin_gt`, wants the centre lines of every labelled vessel, the wide
ones included (51 % of the real thin pixels lie on thick vessels). Both prototypes' thin policies leave
the wide vessels out. So the label is: one-pixel centre lines of

- the vessels of the prototype's own thin policy: physics `rose_thin` (visible segments of the
  superficial slab with a lumen under 15 um and a peak signal of 0.35 or more); export `policy_rose_thin`
  (of the capillaries of the superficial slab inside the field, the widest ones up to a length of
  10.0 mm per mm^2);
- and the vessels of its thick policy (3.2).

Which vessels are chosen is thus each prototype's rule (my use of its lines reproduces its own array of
capillary lines exactly). The drawing is the pilot's, the same for both (`label_rules.draw_lines`): each
end of a segment is put on the pixel that contains it and the two pixels are joined by a line one pixel
wide. Reason: the physics prototype's `centre_lines` takes half a pixel off a coordinate before Pillow
drops the fraction, so its lines sit half a pixel up and to the left; the export prototype reduces fine
lines with "any of 16", which gives lines that are not one pixel wide.

### 3.4 `labels/large` (OCTA-500): a rule of the pilot, the same for both instruments

Both prototypes have a policy (lumen of 19.8 um or more; a stroke of 2.25 px joined with the width the
instrument shows). On every vessel above the cut the instrument shows more than 2.25 px, so in effect
they draw the visible width: pixel fraction 0.089 (physics) and 0.081 (export) on the test acquisition,
against 0.066 to 0.068 real. The real label is strokes: 96 % of its length is 1 to 4 px wide whatever
the vessel (table above; protocol sections 5 and 9.3 found the same and measured what it costs). Rule
(`label_rules.large_vessels`, `draw_strokes`):

- every segment with a lumen of 19.8 um or more (radius 9.9 um: the cut of Kreitner et al. 2024 that the
  harness and both prototypes use) whose middle lies in the superficial slab. Vessels of that lumen
  outside the slab are left out; there are next to none: on average 0.0001 (mesh), 0.004 (units) and
  0.007 (growth) mm/mm^2 against 2.48 to 2.49 inside, at most 0.14 in one eye of units;
- drawn as a stroke 2.3 px wide along its centre line with round ends (the protocol's width; my
  measurement, area over skeleton length, is 2.37 px), ten times finer than the picture; a pixel is
  vessel when at least half of it is covered.

The rule does not ask whether the acquisition shows the vessel at a place (under a blink line or a
floater's shadow it is marked all the same).

### 3.5 `labels/thin` of the deep slab (ROSE-1 deep): a rule of the pilot, the same for both instruments

The physics prototype has no policy for the deep slab. The export prototype's `policy_rose_deep` takes
the widest segments of the deep slab anywhere in the field up to 1.07 mm per mm^2: scattered pieces, not
a ring. The real label is the ring of capillaries at the avascular zone and nothing else (protocol
section 2; measured above). Rule (`label_rules.deep_ring`):

- deep-slab segments: those whose middle lies in the deep complex, of every kind;
- about the fovea, in 36 directions of 10 degrees: the radius of the innermost point (ends and middles)
  of any deep-slab segment, smoothed over three directions, is the edge of the zone in that direction;
- a deep-slab segment is traced when its middle lies no more than 245 um beyond the edge of its
  direction (the reach inside which 90 % of the real line pixels lie, by the same construction);
- with deep-slab vessels in fewer than 18 of the 36 directions nothing is traced;
- drawn as one-pixel centre lines by the same drawer as 3.3.

The reach is measured; how much is traced inside it is not fitted. The rule traces every vessel of the
ring, whether or not the acquisition shows it; the graders traced 14.8 mm per mm^2 there, and the
networks hold 2.5 to 3.3 times as much (section 4).

### 3.6 Geometry of the labels

- physics: its labels are drawn in the geometry of the eye, as its own label code does. Two things in
  its acquisitions move the picture against that geometry in places. Motion: per volume a Poisson
  number of events (mean 0.9 times the motion strength; 0.98 events per volume in these acquisitions,
  the rare blinks included, and none at all in 61 of the 128); an event displaces 2 to 11 scan lines of
  one of the two merged volumes by up to 30 um times the motion strength; the other volume shows those
  lines in place, so the label lies on one of two half-strength copies there. Misregistration: in 4 of
  the 128 acquisitions the sampler shifted the whole second volume (e6003_a2 by 24 um, e6013_a2 by 32,
  e6015_a2 by 34, e6030_a0 by 35); every vessel is seen twice, 2.4 to 3.6 px apart, and the label lies
  on the first copy.
- export: its labels pass through the displacement of the B-scans of the first volume, as its own label
  code does for lines and strokes ("first volume's geometry: lines do not average"); the pilot's drawer
  does the same (bands of rows with one shift). Displaced B-scans of the second volume (69 of the 128
  acquisitions, 0.25 to 1.5 px, 1 px or more in 31) are not followed: there the picture is the mean of
  two copies and the label lies on the first.
- Mirroring is applied to the stored picture and labels together.
- Tested on the stored files of every set: section 5.

## 4. Label fractions, beside the real ones, and why they differ

Mean over the 128 pictures of a set, +- the standard deviation between pictures
(`code/05_finish_sets.py`; `work/fractions.md`, `work/fractions.json`; per picture in the records). No
rule was tuned towards a real fraction.

### 4.1 Superficial sets

| set | `all` | `large` | `thick` | `thin` | thick or thin |
|---|---|---|---|---|---|
| real, test part (training part) | Giarratano 0.39 (0.43) | OCTA-500 0.068 (0.066) | ROSE-1 0.138 (0.157) | ROSE-1 0.084 (0.083) | ROSE-1 0.185 (0.198) |
| `mesh_physics_svc` | 0.551 +- 0.051 | 0.057 +- 0.007 | 0.113 | 0.148 | 0.220 +- 0.018 |
| `mesh_export_svc` | 0.598 +- 0.061 | 0.057 +- 0.007 | 0.224 | 0.178 | 0.314 +- 0.017 |
| `units_physics_svc` | 0.542 +- 0.042 | 0.058 +- 0.008 | 0.130 | 0.137 | 0.219 +- 0.025 |
| `units_export_svc` | 0.573 +- 0.043 | 0.058 +- 0.008 | 0.240 | 0.176 | 0.320 +- 0.018 |
| `growth_physics_svc` | 0.547 +- 0.046 | 0.057 +- 0.007 | 0.116 | 0.107 | 0.181 +- 0.024 |
| `growth_export_svc` | 0.603 +- 0.052 | 0.057 +- 0.007 | 0.216 | 0.159 | 0.288 +- 0.019 |
| `trees_physics_svc` | 0.161 +- 0.014 | 0.057 +- 0.007 | 0.111 | 0.054 | 0.131 +- 0.013 |
| `trees_export_svc` | 0.185 +- 0.015 | 0.057 +- 0.007 | 0.191 | 0.062 | 0.191 +- 0.012 |
| `meshnotwigs_physics_svc` | 0.547 +- 0.053 | 0.057 +- 0.007 | 0.113 | 0.142 | 0.214 +- 0.019 |

What the marks are made of, by the estimators used on the real labels (length of the label's skeleton in
mm per mm^2; area over that length in px; length of the one-pixel lines):

| set | `all`: skeleton, width | `large`: skeleton, width | `thick`: skeleton, width | thin lines: all, off the thick label |
|---|---|---|---|---|
| real (training part) | 26.1, 1.69 px | 2.81, 2.37 px | 6.2, 2.57 px | 9.9, 4.5 (test part 10.1, 5.3) |
| `mesh_physics_svc` | 26.6, 2.10 | 2.59, 2.22 | 3.8, 3.02 | 17.3, 11.8 |
| `mesh_export_svc` | 27.4, 2.22 | 2.59, 2.22 | 7.7, 2.93 | 20.5, 8.9 |
| `units_physics_svc` | 24.2, 2.28 | 2.60, 2.26 | 4.2, 3.11 | 16.4, 9.9 |
| `units_export_svc` | 24.5, 2.37 | 2.60, 2.26 | 8.2, 2.96 | 21.1, 8.4 |
| `growth_physics_svc` | 26.7, 2.08 | 2.59, 2.22 | 3.9, 2.99 | 13.0, 7.3 |
| `growth_export_svc` | 28.5, 2.15 | 2.59, 2.22 | 7.6, 2.88 | 19.3, 7.7 |
| `trees_physics_svc` | 6.1, 2.67 | 2.59, 2.22 | 3.7, 3.01 | 6.5, 2.2 |
| `trees_export_svc` | 6.8, 2.76 | 2.59, 2.22 | 6.9, 2.80 | 7.5, 0.0 |
| `meshnotwigs_physics_svc` | 26.7, 2.08 | 2.59, 2.22 | 3.8, 3.01 | 16.5, 11.0 |

**`all`: 0.54 to 0.60 against 0.39 (0.43).** Two reasons, measured apart (`code/all_by_region.py`,
`work/all_by_region.json`).

First, the two numbers are not of the same kind of region. The real labels are regions of 91 x 91 px:
of all 55, 14 hold the avascular zone and 41 lie beside it (sorted by the largest disc without label:
3.6 to 10 px in the 41, 20 to 36 px in the 14, nothing in between). The fraction of a set is a mean over
whole pictures, of which the tile at the fovea is one eleventh. Like for like:

| | region with the zone / tile of 91 x 91 px at the fovea | region beside it / the four neighbouring tiles |
|---|---|---|
| real | 0.236 (sd 0.042); skeleton 14.5 mm/mm^2; marks 1.65 px wide | 0.460 (sd 0.040); 28.4 mm/mm^2; 1.64 px |
| mesh, physics / export | 0.266 / 0.299; 13.3 / 14.8; 2.04 / 2.06 px | 0.567 / 0.618; 27.7 / 28.4; 2.08 / 2.21 px |
| units, physics / export | 0.196 / 0.212; 9.2 / 9.6; 2.17 / 2.26 px | 0.546 / 0.576; 24.7 / 25.0; 2.24 / 2.34 px |
| growth, physics / export | 0.294 / 0.366; 15.4 / 19.0; 1.94 / 1.95 px | 0.546 / 0.599; 26.9 / 28.7; 2.06 / 2.12 px |

At the fovea the simulated labels cover about what the rater's do (0.20 to 0.37 against 0.24). The
designs differ there by the size of their zone: the largest disc without label has a radius of 32 px in
units, 25 in mesh, 23 in growth, 28 in the real regions.

Second, beside the fovea the labels cover 0.55 to 0.62 against 0.46, and that is the width of the
marks: the skeleton is as long as the rater's (25 to 29 against 28 mm/mm^2), the marks are a quarter to
two fifths wider (2.06 to 2.34 px against 1.64). Both prototypes mark a vessel as wide as the
instrument shows it at half height (physics: at least 1.6 px); the rater marked a capillary about
16 um wide. Export's labels are 0.03 to 0.06 above physics' on the same network. (The skeleton of a
label that covers more than half of a picture runs neighbouring vessels together, so it says that the
labels are as long as the rater's, not how much vessel lies under them.)

**`large`: 0.057 against 0.068 (0.066).** The label is 2.59 mm/mm^2 of skeleton times 2.22 px; the real
one 2.81 (test part 2.90) times 2.37. Length: the eyes hold 2.48 to 2.50 mm/mm^2 of vessel with a lumen
of 19.8 um or more in this field, a tenth less than the graders drew strokes along. Width: the 2.3 px
of the protocol comes out as 2.22 px by the estimator that gives 2.37 px on the real strokes; I kept
the protocol's number. The same for every network, because the wide vessels are the trees' (units:
0.058, it adds a few).

**`thick`, `thin`, thick or thin: physics 0.18 to 0.22, export 0.29 to 0.32, against 0.185 (0.198).**

- physics is near the real sum, but by another mixture. Its thick label is smaller (0.11 to 0.13 against
  0.138 to 0.157): strokes along 3.8 to 4.2 mm/mm^2 where the graders drew 5.3 to 6.2, because its
  policy counts a vessel as thick from a lumen of 15 um (the three networks of eye 6001 hold 3.7 to
  4.1 mm/mm^2 of those in the field, and 5.2 to 6.4 from 12 um), and wider (3.0 to 3.1 px against 2.6
  to 2.7: the width the instrument shows). Its thin lines are longer: 7.3 to 11.8 mm/mm^2 off the thick
  label where the graders traced 4.5 to 5.3, because its policy takes every vessel of the slab under
  15 um whose peak signal reaches 0.35.
- export marks more of both. Its thick label (0.22 to 0.24) is every artery or vein of the slab with a
  lumen of 9 um or more: strokes along 7.6 to 8.2 mm/mm^2 against 5.3 to 6.2, 2.9 px wide. Its thin
  policy takes 10.0 mm/mm^2 of capillaries, which is the real length of all thin lines, those on the wide
  vessels included (4.1 to 4.6 of the 9.9 to 10.1); with the wide vessels' own lines added the label
  holds 19 to 21 mm/mm^2, of which 7.7 to 8.9 off the thick label against 4.5 to 5.3.
- Trees only: physics 0.131, export 0.191 (in export every drawn vessel of the slab is "thick", so no
  thin line lies off the thick label).

### 4.2 Deep sets

| set | lines grown by one pixel | lines | lines, mm per mm^2 of picture | edge of the zone, um | vessel in the ring, mm/mm^2 | pictures with an empty label |
|---|---|---|---|---|---|---|
| real ROSE-1 deep, test part (training part) | 0.033 (0.036) | 0.0087 (0.0094) | 1.0 (1.1) | 321 (321) | 14.2 (14.8) traced | 0 |
| `mesh_physics_dvc`, `mesh_export_dvc` | 0.076 +- 0.010 | 0.0291 | 3.6 | 386 | 37.0 | 0 of 128 |
| `units_physics_dvc`, `units_export_dvc` | 0.060 +- 0.006 | 0.0238 | 3.1 | 281 | 44.5 | 0 of 128 |
| `growth_physics_dvc`, `growth_export_dvc` | 0.077 +- 0.008 | 0.0299 | 3.9 | 344 | 48.6 | 0 of 128 |
| `meshnotwigs_physics_dvc` | 0.076 +- 0.010 | 0.0290 | 3.6 | 386 | 36.8 | 0 of 128 |
| `trees_physics_dvc`, `trees_export_dvc` | 0 | 0 | 0 | none | none | 128 of 128 |

The label is the same for both instruments (same rule, same network; the instruments differ only by the
displaced B-scans of export).

**0.060 to 0.077 against 0.033 (0.036).** The reach of the ring is the measured one. Inside it the rule
traces every vessel of the deep complex, and the beds of all three designs keep their full density up
to the edge of the zone: 37, 44 and 49 mm of vessel per mm^2 of ring, where the graders traced 14.8 (one
row of large loops with spokes, as the restricted sheet shows). That is a factor of 2.5 to 3.3. Mesh's
zone is also wider than the real one (386 against 321 um), which makes its ring larger; units' is
narrower (281 um). Whether the designs hold too much vessel there or the graders traced a part of what
there is cannot be told from the labels; the rule was not thinned to fit.

**Trees only: empty.** A trees-only network has no vessel in the deep complex (at most one segment in
one direction in these eyes), so the rule traces nothing: both trees-only deep sets have 128 pictures
with empty labels. A network trained on them learns to mark nothing.

### 4.3 The ablations against mesh (same instrument, physics)

| | `all` | thin lines, mm/mm^2 | `thick` | `large` | deep, grown |
|---|---|---|---|---|---|
| mesh | 0.551 | 17.3 | 0.113 | 0.057 | 0.076 |
| mesh without twigs under 12 um | 0.547 | 16.5 | 0.113 | 0.057 | 0.076 |
| trees only | 0.161 | 6.5 | 0.111 | 0.057 | 0 |

The twigs under 12 um are a small part of what the labels hold (the mesh prototype puts its beds on the
tissue and does not redraw the removed twigs); the capillaries are 70 % of the `all` label.

## 5. Checks

- **The harness's check.** `evaluate_simulated.py --check-only` on every set, with the harness's own
  code and interpreter (`-I -B`), its folders pointed away by its own switch `OCTA_EVAL_ROOT`
  (`code/06_check_sets.sh`): all 18 exit 0. Full output per set in `work/check/<set>.txt`, one line each
  in `work/check/summary.txt`. A superficial set: "128 images, 9.87 um per pixel, device
  optovue_rtvue_xr, slab svc, label policies ['all', 'large', 'thick_thin', 'thin', 'thick']", with two
  warnings (it would also be used for ROSE-1 deep through `labels/thin`, slab svc against dvc; for
  OCTA-500 the slab is svc against inner_retina). A deep set: "slab dvc, label policies ['thin']"; the
  other three tests are skipped.
- **Nothing written under `eval/`.** The same call run under strace (`work/logs/check_strace.txt`): the
  only calls that create anything are the harness's five `mkdir`, and they land under
  `work/harness_root/eval`; no call opens for writing, creates, renames or removes anything under
  `octa/eval/`. So the harness's code is run as it stands, not a copy.
- **Labels lie on their pictures** (`code/label_registration_check.py`,
  `work/label_registration.json`). Whole-pixel test on every stored picture and label (mean grey under
  the label against the label moved by one pixel up, down, left, right): passes in 124 to 128 of 128
  per label and set. Every failure is a picture that shows its vessels twice (section 3.6): in the
  physics sets exactly the four acquisitions with a misregistered second volume; in the export sets
  five acquisitions with a B-scan of the second volume displaced by 1 to 1.25 px (e6001_a1, e6013_a0,
  e6016_a0, e6019_a3, e6030_a1). Fitted to a fraction of a pixel (parabola through the three grey
  values), the label would lie best moved by +0.04 px down and +0.05 px right (physics, the pilot's
  drawer), +0.10 and +0.11 px (physics, the prototype's strokes), -0.09 and -0.10 px (export, every
  label; sd between pictures 0.01 px for `all`). A tenth of a pixel is 1 um. Mirrored eyes show the
  same shift with the sign turned, so picture and label are mirrored together.
- **The pilot's use of the prototypes' label code** gives the arrays of the prototypes' own functions
  (`verify` of both render scripts, eye 6001; `work/logs/03_verify_mesh_6001_c.log`,
  `04_verify_mesh_6001.log`).
- **Slabs**: section 2 (no segment in another slab than the eye's layer model says, both instruments).
- **Pictures of physics with the kept lumen** are bit-identical with the prototype alone (three renders,
  both slabs).
- **Prototype files unchanged**: 110 files, sha256 as at the copy.
- **No ROSE image or label under `pilot/`**: the only pictures there are the sets and the five sheets;
  `work/real_labels.json` holds numbers. The one sheet that shows ROSE images is
  `restricted/_sheets/pilot/rose_beside_e6001_a1.png`.

## 6. Time, memory, disk

From the records (`code/08_summary.py`, `work/summary.json`). The machine was shared (load 3 to 11
from other jobs), so wall time says little; CPU time is the measure.

| stage | wall | CPU | peak memory of a process |
|---|---|---|---|
| 32 eyes | 7 min | 4 min | 259 MB |
| 160 networks: mesh 9 min, units 3, growth 14, meshnotwigs 7, trees 0 | 33 min | 19 min | 479 MB |
| export renders, 512 acquisitions (render and labels 6 to 7 s each; scene 4 to 8 s per eye; trees 1 s) | 56 min | 40 min | 954 MB |
| 117 response tables of physics (3 s each) | 6 min | | under 1 GB |
| physics renders, 640 acquisitions (first of an eye 25 to 28 s, the others 12 to 13 s; trees 9 s) | 2 h 45 min | 2 h 36 min | 1,282 MB |
| meta and fractions, harness check, sheets | 2 min | | |

Recorded stages together: 4.35 h wall, 3.64 h CPU. The whole night, with the reading, the experiments
and two starts that were thrown away: 00:32 to 05:54. One process at a time throughout.

Disk: the sets hold 200.0 MB of files (7.9 to 14.6 MB each; 207 MB on disk, 8,082 files). The whole of
`pilot/` is 285 MB: sets 207, sheets 10, code with the package snapshot and the prototype copies 2.5,
records, logs and checks 7, and 60 MB of the eye and the five networks of seed 6001, kept so that the
`verify` runs can be repeated. The other eyes (340 MB) and networks (1,515 MB) were intermediate and
were deleted when the sets were finished; `run_all.sh` makes them again (7 and 33 minutes). The
restricted sheet is 4 MB.

## 7. Choices

1. Field: 3 x 3 mm centred on the fovea; margin of each prototype's own driver (mesh 0.4 mm kept, units
   0.6 mm, growth 0.4 mm kept).
2. Acquisition seed 10 x seed + acquisition, the same for every network and both instruments, so that
   sets differ by network and instrument and not by the draw. Sampler of physics seeded
   `[acquisition seed, 31]`; export's sampler with its defaults.
3. Names `e<seed>_a<acquisition>`; the validation part is the eyes 6030 to 6032.
4. Mirror: even seeds, applied to picture and labels after rendering.
5. Ablation a: the tree segments of the mesh network (with mesh's depths and layer model), so that mesh,
   mesh without thin twigs and trees only are one series.
6. Ablation b with the design mesh: its beds are fixed in the tissue and do not follow flow, so taking
   the twigs away changes the capillaries least (the other two would change their beds together with
   the twigs). Rendered with physics only, as the task says.
7. Deep slab: the deep complex of the AngioVue rule (physics `deep_complex`, export `deep`), with the
   projection removal that each acquisition drew.
8. Each eye's layer model from the prototype that built its network; the same boundaries for both
   instruments (section 2).
9. Volume of physics 250 um for every set; response tables from a small field; the lumen kept between
   the acquisitions of an eye (section 2).
10. Package pinned to commit c632059 (section 2).
11. `labels/all` and `labels/thick`: the prototypes' own policies, although they differ from each other
    and from the real labels (section 4): they are what each designer proposes, and the pilot compares
    the designs as they are.
12. `labels/thin`: the prototypes' choice of vessels, the centre lines of the thick policy's vessels
    added (the harness and the real label hold them), drawn by one drawer of the pilot (3.3).
13. `labels/large`: a rule of the pilot; cut 19.8 um, stroke 2.3 px, both from the protocol (3.4).
14. Deep `labels/thin`: a rule of the pilot; reach 245 um (measured), 36 directions smoothed over three,
    about the fovea, at least 18 directions with vessels; every vessel inside is traced (3.5).
15. A segment belongs to the slab that holds the middle of its axis (as the physics prototype decides
    it).
16. Hard labels follow the first volume of an acquisition and not the second (the export prototype's
    rule; physics has no other).
17. The trees-only deep sets were made although their labels are empty: the task asks for every network
    through both instruments and both slabs, and an empty label is what the rule gives.
18. The harness's check is run with the harness's own code, which the strace showed to write nothing
    under `eval/` when its root is pointed away; no copy of the checking code was needed.
19. Real labels measured on the training parts with the harness's loaders; test-part numbers are given
    beside them where the task names them.
20. Sheets of eye 6001, acquisition 1 (what the sampler drew for it is printed on each sheet).
21. Kept after the work: records, logs, checks, the response tables, and the eye and networks of seed
    6001; deleted: the other eyes and networks.

## 8. Problems

1. **Memory.** At 01:08 to 01:17 a test render of physics reached 2.4 GB, over the limit of 2 GB for a
   process on this machine. Stopped; cause (response tables made inside the render process, and a dense
   copy of the lumen) removed; verified again. No process went over 1.3 GB afterwards.
2. **The thin-volume prototype's volume is too shallow for real layer models** (205 um; the deep slab
   of the designs reaches 233 um). Set to 250 um from the calling script. Whoever joins this instrument
   to a capillary design has to make the depth follow the eye.
3. **The repository changed while the pilot ran** (01:37, c632059 to 3c41a5f), and the growth prototype
   does not run on the new commit (it calls a private function whose argument changed). The pilot runs a
   snapshot of c632059. The line "stage 2 FAILED for growth" in `work/logs/run_all.log` is this event;
   it is the only failed stage of the night.
4. **The long run was stopped by the two-hour limit of a background command** (04:06:31, in the physics
   renders of units, eye 6024). It was not started again as the same run: the rest was run as two parts
   that each fit inside the limit (04:07 to 05:14, 05:15 to 05:54). Nothing was lost but one eye's
   started acquisitions; no half-written file.
5. **Label policies of the prototypes that do not match the real labels**, and what was done: both thin
   policies leave out the centre lines of the wide vessels (added); both large-vessel policies draw the
   visible width and not a stroke (rule of the pilot); physics has no deep policy and export's is not a
   ring (rule of the pilot). Faults in their drawing: physics' `centre_lines` sits half a pixel up and
   left; export's reduced lines are not one pixel wide (one drawer of the pilot for all centre lines).
   None of this is fixed in the prototypes' files.
6. **Fractions above the real ones** (section 4), none tuned away. `all`: 0.55 to 0.62 against 0.46
   beside the fovea, by marks a quarter to two fifths wider than the rater's. Thick or thin of export:
   0.29 to 0.32 against 0.185, by a thick label that takes every artery and vein from 9 um and thin
   lines of twice the traced length. Deep: 0.060 to 0.077 against 0.033, by tracing every vessel of the
   ring (three times the traced length). A network trained on such a label will mark more than the real
   graders did; this acts on
   every capillary design of an instrument alike, but not alike on the two instruments (export's
   superficial labels are the larger ones), so a difference between the instruments in the test may be
   a difference between their label policies.
7. **Fraction below the real one**: `large` 0.057 against 0.068; a tenth less vessel above the cut and a
   stroke that measures 6 % narrower.
8. **The trees-only deep sets have empty labels** in all 128 pictures of both instruments. They are of
   use only as the floor of the deep test.
9. **Pictures that show vessels twice with the label on one copy**: 4 of 128 acquisitions of physics
   (second volume misregistered by 24 to 35 um) and parts of 69 of 128 acquisitions of export (B-scans
   of the second volume displaced by up to 1.5 px). These are the pictures that fail the whole-pixel
   test of section 5. It is the prototypes' rule for hard labels; whether a grader would mark one copy,
   both or the middle is not settled.
10. **A tenth of a pixel between labels and pictures**, of opposite sign in the two instruments (physics
    +0.04 to +0.11 px, export -0.09 to -0.10 px). Far below what a pixel label resolves; noted because it
    is systematic and comes from the prototypes' sampling grids.
11. **The rules of the pilot do not ask whether the acquisition shows a vessel** (`large`, deep `thin`):
    under a blink, a shadow or strong defocus the label is drawn all the same. The acquisition enters
    them only by its geometry.
12. **Slabs against the tests.** OCTA-500's pictures are projections of the whole inner retina; the
    superficial sets are the superficial slab (the harness warns). A superficial set would also be
    trained for ROSE-1 deep unless `--tests` is given (section 1).
13. **What the sheets show beside real pictures**: physics pictures are darker than export's (mean grey
    41 against 84) and its capillaries faint against the wide vessels; export's capillaries are bright,
    smooth and regular; the deep pictures of physics carry faint contour lines (the 5 um depth bins of
    its volume). Beside the fovea the simulated `all` labels run together into patches where the rater
    kept capillaries apart.
14. **units**: one unit without a flow solution in one eye of the 32 (214 to 296 units per field); the
    prototype reports it and goes on.
15. **The deep ring depends on the zone of the design**: its edge lies at 386 um (mesh), 281 (units),
    344 (growth), so the amount of label differs between designs for a reason that is not the capillary
    bed alone.
16. **Projection removal "none" in 36 of 128 physics acquisitions** (its sampler's draw): those deep
    pictures carry the full replicas of the superficial vessels, and the deep label does not mark them.
17. **Two temporary files outside `pilot/`.** For the last comparisons (checksums of the prototype
    copies, the package snapshot against `git archive`) a list and a second copy of the snapshot (2 MB)
    were written into the session's scratch folder beside `octa/` and removed at once. Everything else
    was written under `pilot/` and `restricted/_sheets/pilot/` only.

## 9. Sheets

- `sheets/physics_e6001_a1.png`, `sheets/export_e6001_a1.png`: per instrument, one row per capillary
  design, trees only (and, for physics, mesh without twigs): superficial picture, `labels/all`,
  `labels/large`, `labels/thick` with `labels/thin`, deep picture, deep `labels/thin`, all laid over
  the pictures; the same eye and acquisition in every row.
- `sheets/giarratano_regions_e6001_a1.png`: six simulated superficial regions of 91 x 91 px (three at
  the fovea, three beside it; both instruments) beside six real Giarratano regions at the same
  magnification, each with its label.
- `sheets/acquisitions_physics.png`, `sheets/acquisitions_export.png`: eight eyes of the design mesh,
  each with another acquisition, both slabs, at native size.
- Restricted, not in `pilot/`: `restricted/_sheets/pilot/rose_beside_e6001_a1.png` (two ROSE-1 images
  with their labels above the simulated rows).
