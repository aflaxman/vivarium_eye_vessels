### 4.3 Labels

`labels.labels(scene, shot)` gives 67 arrays: on the acquisition grid and, for most, on the fine grid four times finer (110 MB raw, 8.1 MB as compressed npz; 45 arrays and 10.6 MB raw without the fine grid). Exact: `lumen_<slab>`, `lumen_artery`, `lumen_vein`, `lumen_capillary`, `bed_<n>`, `centreline_<slab>` (radius), `centreline_kind`, `calibre`, `zone_<slab>`. As a grader would draw: `visible_<slab>`, `visible_kind_<slab>`, `zone_visible_<slab>`. Policies: `policy_octa500_large`, `policy_rose_thick`, `policy_rose_thin`, `policy_rose`, `policy_rose_deep`, `policy_giarratano`. Artifacts: `replica`, `replica_left`, `removed_flow`, `shadow`, `white_lines`, `row_raise`, `blink`, `band_gain`, `displacement_um`, `doubling_um`, `reflectance_log10` and its parts.

**Registration** (same tool; `out/registration_export.json`).

- Orientation is right: correlation 0.28 to 0.92 at the true orientation, 0.03 to 0.15 at the best of the others.
- Every label that is reduced from the fine grid lies +0.09 to +0.15 px below and right of the picture, in both axes, on both presets; `visible_kind`, the one label taken by subsampling, lies at 0.00. Cause read in the code: the picture is sampled at the third of the four fine pixels of an A-scan, the labels average all four: 1/8 px (1.2 um at 3 mm). Constant and harmless, and easy to remove.
- **The labels follow displaced B-scans, as the design says.** Triton (one volume), steps enlarged to 30 um SD: 253 of 320 rows displaced by 2.7 px on average; offset between label and picture 0.14 px in the displaced rows and 0.14 px in the others (largest block 0.19 px), for lumen, visible, centre line, ROSE thick and ROSE thin.
- Two merged volumes with displacement (AngioVue): the lumen label is the mean of the two displaced maps and keeps r = 0.93 with the picture; centre lines and policies are drawn in the geometry of the first volume only (stated in `labels.py`), and `doubling_um` says where the two disagree (mean 20 um, largest 39 um in this draw).
- Artifact maps: no row of the picture changed under motion without being marked (all 320 changed and all are marked, since a displacement step lasts to the end of the scan; not a sharp test).
- **Size.** Labels are on the acquisition grid; the picture is resampled to `export_pixels`. A preset with 245 A-scans exported at 1,024 px gives a picture of 1,024 px and labels of 245 px (980 on the fine grid): they have to be resampled by the user for every device whose export grid is not its acquisition grid.
- **Artery and vein.** `lumen_artery` and `lumen_vein` are exact. `visible_kind` is not: arteries and veins share a layer and are told apart "by the nearer lumen", ties going to the artery. Of the pixels that are more than half artery lumen 94 % are labelled artery and 6 % capillary; of the vein pixels 82 % vein, 13 % artery, 5 % capillary; where both overlap, 97 % artery (`out/av_export.json`).

**Is "visible" what is above the noise?** (same detector; 20 noise seeds.) The label's threshold is the 97.5th percentile of the slab's background at the signal strength of the scan, computed from the preset: 35.9 and 60.0 grey, where my renders without vessels give 37 and 61.

| | superficial | deep |
|---|---|---|
| share of pixels above the noise / labelled visible | 0.60 / 0.53 | 0.59 / 0.59 |
| Dice | 0.94 | 0.94 |
| labelled pixels that are above the noise | 0.995 | 0.94 |
| centre-line pixels labelled visible but not above the noise | 0.000 | 0.004 |
| centre-line pixels above the noise but not labelled | 0.000 | 0.000 |

The label is what a threshold detector finds, a little narrower (it is drawn at half height). In this scene every vessel is visible, because the prototype draws every capillary bright (the measuring judge finds it too bright), so the test does not show the rule near its limit.

**Policies against the public labels** (same six scenes, same measures).

| label | measure | public | export |
|---|---|---|---|
| Giarratano, every visible vessel (91 px regions) | pixel fraction | 0.453 (0.326 to 0.479) | 0.662 |
| | length mm/mm2; stroke px | 28.0; 1.64 | 24.5; 2.70 |
| OCTA-500 3 mm, large vessels | pixel fraction | 0.065 (0.060 to 0.073) | 0.087 |
| | length mm/mm2; stroke px | 2.82; 2.35 | 2.62; 3.31 |
| ROSE-1 superficial, thick | pixel fraction | 0.150 (0.133 to 0.167) | 0.239 |
| | length mm/mm2; stroke px | 5.80; 2.55 | 7.80; 2.98 |
| ROSE-1 superficial, thin | pixel fraction; length mm/mm2 | 0.079; 9.36 (7.65 to 12.3) | 0.117; 12.4 |
| ROSE-1 superficial, gt (thick or thin) | pixel fraction | 0.204 (0.172 to 0.215) | 0.336 |
| share of the thin label inside the thick one | | 0.50 | 0.20 |
| ROSE-1 deep (lines round the zone) | pixel fraction; length mm/mm2 | 0.009; 1.10 | 0.013; 1.28 |
| ROSE-1 deep, distance from the picture centre: 5th, 50th, 95th percentile (px) | | 25, 47, 63 | 60, 121, 179 |

Lengths are near; strokes are too wide, so every pixel fraction is 34 to 65 % above the public one. The thin label is chosen to have 10.0 mm/mm2 (the widest capillaries until that length is reached, whatever the picture shows) and measures 12.4: reduced from the fine grid with "any", the line is two pixels thick at steps. It lacks the wide vessels' centre lines. The deep label is the widest deep segments anywhere in the field, not a ring round the zone, as its designer says. The large-vessel label is the same as the thin volume's (right length, strokes a pixel too wide).

**Folder layout of the harness.** The three sets (`out/policy/simset_export_{svc,inner,dvc}`) pass `evaluate_simulated.py --check-only`. Added from outside: the wide vessels' centre lines in `labels/thin`.
