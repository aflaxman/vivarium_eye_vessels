### 4.5 Parameters

Same count (`out/parameters_export.json`).

| | numbers |
|---|---|
| in one preset (33 fields: 25 scalars, 3 backgrounds of 8, a display of 5, a motion of 16) | 70 |
| module and function constants that shape a picture (pit profile, loss of flow with reflectance, depth cells, line texture, floaters) | 26 |
| in `randomise` (rates and distributions) | 29 |
| in the labels | 11 |
| **all** | **136**, plus 8 numerical settings |
| a published value used unchanged | 18 |
| arithmetic on published values, or counted on open grades | 11 |
| fitted on real pictures | 47, of which 42 on sets that include ROSE-1 and 39 on sets that include OCTAGON or UT-FSOCTA |
| assumed or set by eye | 60 (10 of the 16 motion numbers, the shapes and sizes of floaters, tilt, vignette and defocus, scan duty, shadow, the axial gate switched off, tail speckle, the unsharp option) |

The export prototype has more numbers because it fits what the thin volume derives: every slab of every device has a background of its own (8 numbers), where the thin volume has one noise rule for the volume. That is why its zone statistics meet the real ones and why a device without real exports on disk cannot be given a preset.

Fitted parameters that the data cannot tell apart:

- `removal_residue` and `removal_alpha`: set equal by assumption and fitted on one number (the grey on large superficial vessels in the deep slab).
- The beam (8.6 um), `overlap_b` and `smooth_px`: Mo's widening is met only if all blur beyond the bench beam is placed after the overlap law; that split is assumed. Triton's B (0.6) and smoothing (0.55 px) share two numbers (edge of wide vessels, brightness of the thinnest).
- A background: `scale`, `offset`, `cells`, `cells_tissue`, `tissue`, `tissue_power`, the family and two correlation lengths on the mean, SD, share of zeros and its fall towards the zone edge, skewness and two autocorrelations of one slab: just determined. For PLEX, `tissue` 0.05 and `tissue_power` 3 "only reproduce the observation" that gaps are darker than the pit.
- Motion: `line_rate`, the share of strong lines and the four ends of the two strength ranges on the count of bright rows and of row steps; AngioVue's line strengths on nothing, because its real pictures show no line to fit; `break_um` on nothing.
- `tail_weight` (0.61) is measured on AngioVue HD 6 mm without removal and carried to Triton and PLEX.
