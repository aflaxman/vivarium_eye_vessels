# Code of the raw-volume experiment

Run everything with `sh run.sh SCRIPT.py ARGS` (isolated Python of `../venv`, this folder on the path, `nice -n 15`).
Nothing is imported from the authors' code; nothing is written into the data folder. Order of a full run: test_synth,
stage1 (without maps), stage2, stage1 (with maps), stage2, stage3, then the question scripts.

| Script | What it does |
|---|---|
| `run.sh` | runs one script isolated and at low priority |
| `octlib.py` | reading a place (4 repeats, 2 channels), registration of the repeats, bulk phase per A-line, split spectrum, the estimators, speckle correlation, a synthetic complex place |
| `test_synth.py` | planted answers for octlib: speckle size (T1), estimator statistics (T2), static tissue at known SNR (T3), bulk shift and phase (T4), phase alignment on a retina with a thin bright band and a moving choroid (T5). 35 checks |
| `h5info.py` | structure of the two HDF5 files |
| `q0_look.py` | first look: repeats, intensity and dark level by depth, spectrum along depth |
| `q0_bscans.py` | first pictures of single places (used once; its sheet was replaced by those of stage 2) |
| `stage1_reduce.py` | one pass over the raw volume: registration, phase, compact volumes (structure, amplitude ratio, 4-band decorrelation, complex difference, noise-corrected complex decorrelation), motion and speckle record |
| `q0_stage1_stats.py` | speckle size, channels, noise, motion and phase from the record of stage 1 |
| `stage2_maps.py` | surfaces (inner limiting membrane, top of the ellipsoid zone), profiles by relative depth, en face pictures (sheets q0_*) |
| `stage3_vessels.py` | wide-vessel mask and calibre from the rows before and after, avascular core (sheet q2_wide_vessels) |
| `q0_levels.py` | noise-corrected complex decorrelation by region and depth (core, outside, wide vessels) |
| `q4_pedestal.py` | intensity in the vitreous over the pit; static decorrelation of the core by own signal (first version of Q4) |
| `q1_pass.py` | one pass over the raw volume: looks of all six pairs for classes chosen without the look, and depth profiles through wide vessels |
| `q1_analyse.py` | Q1: the law of one look, bands, pairs, neighbouring voxels, capillaries, time between repeats, three-pair means (sheet q1_one_look) |
| `q2_cap_pass.py` | one pass over the raw volume: depth profiles through capillaries (centre from the neighbouring places) and static controls |
| `q23_analyse.py` | Q2 and Q3 with their planted cases: extent, independent values, depth correlation, largest value, tail correlation (sheet q2_q3_depth_profiles) |
| `q3_cap_tail.py` | under a capillary, against static A-scans matched in depth and signal (sheet q3_capillary_tail) |
| `q2_cap_max.py` | what the largest value of a short stretch is worth at capillaries, in wide lumens, in static tissue |
| `q3_tail_share.py` | the tail of wide vessels on the bright outer band by calibre |
| `q23_sheets.py` | sheets q2_looks_by_calibre and q3_tail |
| `q2_gain_models.py` | the gain of the largest value under the specification's rules against the measured gains; lengths per look by band width on synthetic lumens |
| `q4_static.py` | Q4: static tissue and noise by signal, the authors' correction, slabs of static tissue by thickness, synthetic references (sheet q4_static_floor) |
| `q4_black_point.py` | the grain of the static floor by slab thickness after a black point |
| `q5_repeats.py` | Q5: change between pairs of en face values, share of the scan line, lifted lines, bulk motion |
| `q7_enface_extras.py` | plateau by calibre, correlation of the grain along the axes, grain of wide vessels |
| `q6_trains.py` | Q6 at the voxel: capillary looks against speckle of a static and moving mix |

Data: MGH FC-OCTA mini-dataset (Jie, Ruiz Lopera, Bouma, Uribe-Patarroyo; figshare 10.6084/m9.figshare.30334420.v1), for which the
record states no licence (the project inventory first recorded MIT, which is the licence of the authors' code;
corrected 3 December). The MIT notice of the authors' code (Copyright (c) 2025 Tianhui (Cindy) Jie) stays with
`data/_repos/cindy-jth__FC-OCTA/LICENSE`; no line of that code is copied here.
