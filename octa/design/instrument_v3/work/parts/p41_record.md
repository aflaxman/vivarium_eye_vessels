### 4.1 The record

`Preset` is a frozen dataclass (thin volume). Its fields, in the order of the chain; those marked C are
added by package C, with the value that leaves every picture as it is:

| Field | Type | Read in |
|---|---|---|
| `name`, `device` | str | record; `device` is the name the harness knows (section 7) |
| `field_mm`, `a_scans`, `b_scans`, `export_pixels` | float, int, int, int | 3.1, 3.11 |
| `volumes`, `repeats`, `interscan_ms` | int, int, float | 3.1, 3.3; `repeats` is recorded and not read |
| `beam_fwhm_um`, `scan_duty`, `overlap_b` | float | 3.4 |
| `scatter_inset_um` | float | 3.2 |
| `flow_alpha_per_ms`, `flow_v_ref`, `flow_coupling` | float | 3.3, 5.2 |
| `speckle_cv`, `speckle_corr`, `speckle_depth_um` | float | 3.7 |
| `look_law`, `speckle_pairs` (C) | str, int | 3.7: "lognormal" or "weibull"; 1, 2 or 3 |
| `looks_max` | float | 3.7 |
| `looks_rule` (C) | str | 3.2: "plus_one" or "at_least_one" |
| `tail_weight`, `tail_by_calibre_um` (C), `removal_residue`, `smooth_px` | float | 3.8, 3.9 |
| `slabs` | mapping of name to `SlabRule` | 3.9, 3.11 |
| `noise` | (`Noise`, `Noise`), each with `scale_per_um` (C) | 3.9 |
| `motion` | `Motion` | 3.5 |
| `display` | `Display` | 3.11 |
| `display_gain_sd` | float | 5.3 |

28 fields as built, 32 with package C. `EVIDENCE[name][place]` gives for each number its kind (P, D, F,
E, A, and from this version R: read on the raw volume, which names the form and never the number of a
device), its source or data set with the count of pictures and the part of the set and, for a fitted
number, the statistic it was fitted on; a place is a field or the way to a number inside a record
(`display.white`, `noise.0.scale`, `slabs.deep.gain`). As built an AngioVue or Triton preset has 74
entries and a PLEX Elite preset 78 (it has a fourth slab); package C adds six to each. A number that a
fit is to set says "start value"; a number that is carried from another preset names it; a number that
was measured on all 39 scans of ROSE-1 says so and that it stands until it is measured again on the
training folder. The numbers stand a second time in the tests (`SPECIFIED` in
`tests/test_octa_presets.py`): a change of a number is a change of two places. A preset reads no file:
the export prototype's JSON beside the code silently replaced 23 to 35 of 84 values (engineering judge).

Cells that the tables of section 3 leave empty hold, in the code, a value that is not read and says so in
its evidence: the Triton presets hold `display.white` 1.30; `white_grey` is 255 where `white_percentile`
is None; the PLEX presets hold the `bright_strength` and `dark_gain` of `angiovue_3mm`. One number of
version 2 is marked in the code as a possible fault: `interscan_ms` of `angiovue_6mm_hd` (5.0) and of
`plex_6mm` (3.5) are the values of the 3 mm patterns and do not follow from 400 and 500 A-scans in a
B-scan; the flow response of the two presets depends on it, and with saturated flow nothing does
(question 15).
