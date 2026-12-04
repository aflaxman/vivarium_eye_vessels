## 4. Device presets

### 4.1 The record

`Preset` is a frozen dataclass (thin volume). Its fields, in the order of the chain:

| Field | Type | Read in |
|---|---|---|
| `name`, `device` | str | record; `device` is the name the harness knows (section 7) |
| `field_mm`, `a_scans`, `b_scans`, `export_pixels` | float, int, int, int | 3.1, 3.11 |
| `volumes`, `repeats`, `interscan_ms` | int, int, float | 3.1, 3.3; `repeats` is recorded and not read |
| `beam_fwhm_um`, `scan_duty`, `overlap_b` | float | 3.4 |
| `scatter_inset_um` | float | 3.2 |
| `flow_alpha_per_ms`, `flow_v_ref`, `flow_coupling` | float | 3.3, 5.2 |
| `speckle_cv`, `speckle_corr`, `speckle_depth_um`, `looks_max` | float | 3.7 |
| `tail_weight`, `removal_residue`, `smooth_px` | float | 3.8, 3.9 |
| `slabs` | mapping of name to `SlabRule` | 3.9, 3.11 |
| `noise` | (`Noise`, `Noise`) | 3.9 |
| `motion` | `Motion` | 3.5 |
| `display` | `Display` | 3.11 |
| `display_gain_sd` | float | 5.3 |

About 75 numbers. `EVIDENCE[name][field]` gives for each its kind (P, D, F, E, A), its source or data set
with the count of pictures and, for a fitted number, the statistic it was fitted on. A preset reads no
file: the export prototype's JSON beside the code silently replaced 23 to 35 of 84 values (engineering
judge).

### 4.2 The six presets: pattern

| | A3 | A6 | T3 | T6 | P3 | P6 |
|---|---|---|---|---|---|---|
| `name` | `angiovue_3mm` | `angiovue_6mm_hd` | `triton_3mm` | `triton_6mm` | `plex_3mm` | `plex_6mm` |
| `device` | `optovue_rtvue_xr` | `optovue_rtvue_xr` | `topcon_triton` | `topcon_triton` | `zeiss_plex_elite` | `zeiss_plex_elite` |
| `field_mm` | 3 | 6 | 3 | 6 | 3 | 6 |
| `a_scans` = `b_scans` = `export_pixels` | 304 | 400 | 320 | 320 | 300 | 500 |
| pitch (um) | 9.87 | 15.0 | 9.375 | 18.75 | 10.0 | 12.0 |
| `volumes` | 2 | 2 | 1 | 1 | 1 | 1 |
| `repeats` | 2 | 2 | 4 | 4 | 4 | 2 |
| `interscan_ms` | 5.0 | 5.0 | 3.7 | 3.7 | 3.5 | 3.5 |
| `flow_coupling` | 0 | 0 | 0 | 0 | 1 | 1 |
| real pictures a fit may read (4.3) | ROSE-1 training folder, 30 scans, three slabs (restricted); Edinburgh regions 1 to 30 | Edmond controls, 80 and 79 | OCTAGON, 36 eyes, two slabs | OCTAGON, 36 eyes | AROMA graded Good, 109 scans, three slabs | AROMA graded Good, 95 |

{{V1 852 861}}

### 4.3 On which pictures a number is fitted, and how the fit is repeated

**Development parts only.** A network that is trained on pictures from a preset that was fitted on
statistics of the test pictures has seen the test part, however faintly. So every fit of a preset, and
every target that a fit aims at, uses of the sets that are in the harness (`eval/protocol.md`, section 2;
`eval/splits.json`) the development parts only: the ROSE-1 training folder (30 scans: the harness's
training and validation parts), the Edinburgh regions 1 to 30, and OCTA-500 not at all. The label rules of
6.5 stay with the training parts proper (ROSE-1 01 to 25, regions 1 to 21, OCTA-500 10301 to 10440).
OCTAGON, AROMA and the Edmond controls are in no test and are used whole. `vnv/octa_fit.py` holds the list
of the files of each set that a fit may read and raises for any other file of a set that is in the
harness, whatever the caller passes (T-F1). **Every real number of AngioVue 3 mm that this text quotes
without saying otherwise was measured by the judges and the designers on all 39 ROSE-1 scans and all 55
Edinburgh regions, 9 and 25 of which are test parts.** Such numbers are start values and descriptions;
before a number of A3 is frozen, its statistic is measured again on the development parts (work package
9), and the tables of section 8 are then written again from that measurement. The one real AngioVue 3 mm
number that this version measured itself (the plateau against the width, 3.11) is of the training folder
alone. This leak was found by the attack and by the coordinator independently; it is closed here and
named under the risks (R18).

Every fit is a function of `vnv/octa_fit.py` and a step of the command `vnv_octa_fit PRESET --steps ...`.
It renders the fit eyes (seeds 9000 to 9007 of the capillary model, which no panel and no report of
section 8 uses; one field at the fovea each), measures real and rendered pictures with the same functions
of `vnv/octa_measures.py`, and writes `octa_fit_<preset>.json`: the numbers, each statistic before and
after, the data set, its citation and the count of pictures. A person then changes the preset in
`presets.py` and its line in `EVIDENCE`. Steps in this order; a later step leaves earlier numbers alone,
except where the table says "then ... again":

| Step | Numbers | Statistic matched (median over pictures) | How |
|---|---|---|---|
| 1 | `smooth_px` | width at half height of capillary ridges; 10 to 90 % edge of wide vessels (superficial slab) | search of one number on the two misses in real SDs |
| 2 | `speckle_cv`, `looks_max`, `speckle_corr`, `display.white` (or nothing, where the white is per picture); on the one-volume devices also `overlap_b` | capillary ridges over V; beading of capillary ridges (CV along the course); grain of wide vessels (CV along the centre line) and its autocorrelation at 1 px; 99th percentile of grey | grid over `speckle_cv` from 0.25 to 0.60 in steps of 0.05 and `looks_max` 6, 8, 12, 16 (and `overlap_b` 0.32 to 0.63 in steps of 0.05), least sum of the three squared misses in real SDs; `white` solved after each rendering (it is a scale). All three misses are reported: on the one-volume devices they cannot all be closed (3.7) |
| 3 | `SlabRule.gain` of the deep and of the combined slab | brightness of capillary ridges of the deep and of the combined slab over that of the superficial slab of the same scan | closed form after one rendering. Reported as a check, not fitted on: the grey level of the combined picture where one slab is the brighter (A3: 3.9) |
| 4 | `display.local_background`, `row_offset_removal`, `black` | share of black pixels of the picture and gap beside a ridge; plateau of wide vessels against their width (3.11); share of the variance in whole rows; 5th percentile of grey | grid; then `white` of step 2 again |
| 5 | the seven numbers of each noise zone | inside the avascular zone of the superficial and of the deep picture: mean, SD and share of black pixels; the share of black pixels in a ring from 1 to 2 inscribed radii of the zone and in the whole picture; skewness; autocorrelation at 1 px along rows and columns | least squares in real SDs from the start values. If core and ring cannot be met together, the law of K gets a saturating form (3.9) |
| 6 | `tail_weight`; `removal_residue` | copy of wide superficial vessels in the deep slab, grey level on them and beside them, and correlation of the two slabs outside the zone: without removal (Edmond) for the weight, with removal for the residue | one number each, by bisection |
| 7 | `motion` | first, with events and strips off, `raise_share` and `raise_mean` on the share of the variance in whole rows and on the bright lines that the detector finds from the raises alone; then `event_rate`, the shares and `strip_rate` on the line events per picture along rows and along columns, by kind, beyond those; from at least 200 nominal acquisitions | the raises by a search of two numbers; the rates by iteration (render, count, scale each rate by real over found), because the detector finds a share of what is planted that differs by kind and device (3.5) |

The display (steps 2 and 4) is fitted before the noise (step 5): the noise numbers are levels in units of
V behind a display, and version 1's start values were off by a known factor where the display had changed
under them (the attack's fault 12).

Two rules for every fit.

- A number of the instrument is fitted only on a statistic that the instrument decides: widths, edges,
  grain, beading, ridge brightness, the zone's noise, rows, lines, copies. **Vessel density, skeleton
  length, median grey, distance to the nearest vessel and the area of the zone are never fitted on**: they
  depend on network and instrument together (measuring judge: they move by 3 to 20 real SDs with the
  instrument and by 0.4 to 2 with the capillary design), they are the targets of the pair (section 8), and
  an instrument fitted on them would hide what the network gets wrong. (Ridge brightness over V is the
  instrument's as long as the lumens are the network's and are not fitted with it.)
- The same code reads real and rendered pictures, with the same field mask.

Which preset rests on what today:

| Preset | Run in the final chain (A2, A4, A5 to A7) | Not run |
|---|---|---|
| A3 | the core on three bed-coded networks (A2) and as the first checkpoint (A7); the whole composition with the start values on two eyes with real surfaces (A4); `visible` (A5); motion with strips (A6) | the policy labels, the randomiser, reflectance, blinks; nothing is fitted on the development parts |
| T3 | the whole composition on two eyes, with four pairs of speckle and B (A4) | motion in the final chain (the attacker's X6 ran version 1's), labels, JPEG against real files |
| P3 | the whole composition on two eyes, two pairs of speckle and B, with and without local background (A4) | row offsets against real pictures, motion in the final chain, labels |
| A6, T6, P6 | the whole composition on one 6 mm network with real surfaces, two settings each (A4) | everything else |

### 4.4 Restricted pictures: nothing but numbers

- No array, histogram, profile, texture or patch of a real picture is in the code, in a preset, in a test or
  in a fit report. A fit report holds statistics of a set (median, quartiles, count), never one entry per
  picture (the export designer's working files held three histograms for every real picture, 117 of them of
  ROSE-1: not to be repeated).
- Numbers measured on ROSE-1 that the presets and labels hold or will hold: for A3 `smooth_px`,
  `speckle_cv`, `speckle_corr`, `looks_max`, `white`, `levels`, the fourteen noise numbers,
  `removal_residue`, the gains of the deep and of the combined slab, the motion rates, `display_gain_sd`;
  for the labels the cut, levels and ring of the ROSE-1 policies (section 6). Each carries in `EVIDENCE`
  or in `labels.POLICY_EVIDENCE` the words "ROSE-1 (Ma et al. 2021, doi:10.5281/zenodo.12775880)", the
  part of the set ("training folder") and the count of pictures. Publishing them is within the terms of
  the data set (numbers, with a citation).
- The package never downloads ROSE. `vnv/octa_fit.py` and `vnv/octa_report.py` read real exports from
  `~/.cache/vivarium_eye_vessels` or `VEV_DATA_DIR`, with an image library only, and execute nothing found
  there; tests that need a set are skipped where it is absent.
- A sheet that shows a real picture is written only where the user names a directory, and the code refuses
  a directory inside the repository or the package.
- UT-FSOCTA: no picture of it was read for this specification. The export designer fitted the noise of A3 on
  ROSE-1 and UT-FSOCTA together, so those fourteen start values rest on both; when step 5 is repeated it
  uses the ROSE-1 training folder alone.
- OCTAGON is CC BY-NC 4.0 and AROMA CC BY 4.0. The Triton presets hold numbers fitted on OCTAGON.

### 4.5 Another device

`preset(name, **changes)` or a new entry of `PRESETS`. The law (3.2 to 3.4), the flow response and the tail
weight are carried; pattern and slab rule come from the maker's documents; steps 1, 2, 4, 5 and 7 need real
exports of the device. A preset without them takes the numbers of the nearest device (two volumes and two
repeats: A3; one volume and four repeats: T3) and says "carried from ..." in `EVIDENCE`. Because the noise
is given per zone and not per slab of the software, a device with other slabs needs no new noise (the
reason the engineering judge gave for the thin volume's form).
