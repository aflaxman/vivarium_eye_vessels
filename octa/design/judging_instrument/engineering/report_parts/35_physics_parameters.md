### 3.5 Parameters

Counted from the code with `tools/parameters.py`, which checks my list against the fields of `Preset` (no field left out); the classes are my reading of the code and of the design's own table (`out/parameters_physics.json` has every entry).

| | numbers |
|---|---|
| in one preset (44 fields) | 42, plus 2 slab offsets of the device's rule |
| module and function constants that shape a picture (layer reflectances, reference reflectance, scan plan, shadows) | 23 |
| in `randomise` | 38 |
| in the labels | 7 |
| **all** | **112**, plus 11 numerical settings (bin 5 um, volume -45 to 205 um, fine grid, margins) |
| a published value used unchanged | 20 |
| arithmetic on published values | 10 |
| fitted on real pictures | 41, of which 28 on sets that include ROSE-1 and 25 on sets that include OCTAGON |
| assumed or set by eye | 41 (the ten layer reflectances, scan duty, blood attenuation, mask width, flow mask level, displacement, sizes of shadows, tilt, vignetting, defocus, doubling, the visibility threshold 0.08) |

Fitted parameters that the data cannot tell apart (several numbers fitted on one, or on fewer than their count):

- `tail_length_um` (50) and `blood_attenuation` (1.0): one measured number, the copy of wide vessels in the deep slab (0.50 of their contrast). `penetration_um` (40) describes the same loss of light a second time (its designer says so).
- `noise_static`, `noise_density`, `noise_exponent`, `mask_level`: four numbers per device on the mean and SD of the zone background in two or three slabs and the darkest 5 % outside it. The exponents come out 3, 0.5 and 0 for the three devices, with no physical account; `noise_zero_s` is measured for AngioVue only.
- `noise_line` and `line_gain_sd`: two numbers on one (the share of background variance in whole rows).
- `overlap_b` of Triton (0.75) and PLEX (0.6) was fitted while the reflectance of every layer is assumed; only the product B x reflectance of the layer / reference reflectance acts on a vessel.
- `display_lo`, `display_hi`, `display_gamma`: the grey of wide vessels and the black share of the zone, with gamma left at 1.
- `lines_per_volume`, the two ends of `line_strength` and `displacement_um`: fitted on the count of line events and their excess brightness; the displacement is constrained by neither.
