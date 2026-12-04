## 5. The two side by side

| | thin volume | export |
|---|---|---|
| **1. Unseen networks** (15 of three designs, every preset that fits) | 39 runs, none with an error | 42 runs, none with an error |
| cost on the designs' networks against the design's own figures (stand-ins) | acquisition 3 to 5 times, labels 2 to 5 times | scene and acquisition 2 to 5 times, labels about twice |
| takes a design's layer description | yes, through its `boundary(name, x, y)` interface, unchanged | no: two flat depths; depths of the nodes moved from outside |
| slabs of AngioVue, Triton, PLEX | each by its own rule | the same for all (the rule is a sentence that no code reads) |
| pictures finite, 8 bit, device size | yes | yes |
| what goes wrong without a message | disc: 8 to 18 % of segments below the floor of the volume; up to 62 % of a deep picture black | wide vessels in one slab only (up to 40 % of their length away from the fovea); trunks in pieces and a black disc on one design; what is below the deep slab dropped |
| CPU s per 3 mm scan: acquisition / labels | 19.3 / 6.0 (medians of 27) | scene 3.6 once; 2.2 / 7.8 |
| CPU s per 6 mm scan: acquisition / labels | 41 to 60 / 21 to 43 | scene 5 to 13; 2.1 to 6.6 / 11 to 28 |
| peak memory, 3 mm / 6 mm | 0.8 to 1.2 GB / 1.6 to 2.0 GB; response table 1.6 / 4.6 GB when not cached | 0.84 to 1.14 GB / 1.1 to 2.45 GB; cache of a scene grows (2.2 GB after 30 randomised acquisitions) |
| **2. Same bytes in two fresh processes** | yes (101 arrays) | yes (82 arrays) |
| same seed after other work | yes; another picture with `outer=True` | yes |
| different seeds independent | yes (background r 0.001 to -0.004; speckle 0.027) | yes (0.017 to -0.007; 0.021) |
| slabs of one acquisition share their background | yes (r 0.99) | no (r 0.002) |
| **3. Labels: offset from the picture** | strokes -0.05 to -0.10 px; one-pixel lines -0.46 to -0.60 px | +0.09 to +0.15 px; `visible_kind` 0.00 |
| follow displaced B-scans | no: 3.9 px in displaced rows; not stated | yes: 0.14 px; stated |
| "visible" against a threshold detector (Dice, superficial / deep) | 0.86 / 0.49 | 0.94 / 0.94 |
| picture and labels agree on the slab of a vessel | no (51 % of bright wide-vessel pixels unlabelled away from the fovea) | yes (both by the axis, both wrong for wide vessels) |
| policy labels, pixel fraction against public: Giarratano 0.453; OCTA-500 0.065; ROSE-1 thick 0.150, thin 0.079, both 0.204; deep 0.009 | 0.523; 0.086; 0.125, 0.108, 0.227; no deep policy | 0.662; 0.087; 0.239, 0.117, 0.336; 0.013 (not a ring) |
| stroke width, px: Giarratano 1.64; OCTA-500 2.35; ROSE-1 thick 2.55 | 2.07; 3.33; 3.05 | 2.70; 3.31; 2.98 |
| length, mm/mm2: Giarratano 28.0; OCTA-500 2.82; ROSE-1 thick 5.80, thin 9.36, deep 1.10 | 25.2; 2.61; 4.14, 12.4; - | 24.5; 2.62; 7.80, 12.4; 1.28 |
| harness layout, `--check-only` | passes (wide centre lines and a deep label added from outside) | passes (wide centre lines added from outside) |
| exact artery and vein labels; fine grid | no; no | yes; yes (four times finer) |
| **4. Code**: lines of the model | 1,806 (with the measuring code its labels import) | 1,394 and a JSON file of presets |
| functions with full type hints; lines over 94 characters | 56 of 58; 202 | 65 of 68; 281 |
| checks of input | none | four; unknown strengths pass |
| hidden state | response tables beside the code, stale without a word | presets twice (JSON over code); cache without bound; streams by a sum of character codes |
| restricted data stored | numbers only | numbers only (in the designer's working folder, not read by the model: per-picture histograms of ROSE-1 and UT-FSOCTA, and two pictures that show UT-FSOCTA images) |
| **5. Parameters** | 112: 20 published, 10 derived, 41 fitted, 41 assumed | 136: 18, 11, 47, 60 |
| fitted on sets with ROSE-1 / with OCTAGON or UT-FSOCTA | 28 / 25 | 42 / 39 |
| **6. Randomiser** | 19 things, changes the preset (labels then need a new table), no measure of how much | 10 things, strengths only, `amount`, `population`, `only`; its promise about seeds does not hold |
| spread against real pictures | AngioVue: brightness 1.6 to 4.2 times too wide, grain 1.7 times; sharpness and banding about right; line events along rows and columns near the real rates; zone core black in every picture | AngioVue: about right in 7 of 9 statistics; Triton and PLEX: brightness 2 and 6 times too wide, grain too narrow; line events along rows 2 to 4 times the real rate, none along columns |
| **7. Fit with the package** | a function of network, layers, preset and seed, like `observation.render`; dataclass presets in the code | the same, and the split into scene and acquisition; presets in a JSON file |
| tests | bench computations, nothing asserted | bench computations, nothing asserted |
| 10,000 scans of 3 mm with labels | 70 CPU hours (97 to 140 with a table per scan); 15 GB | 31 to 43 CPU hours; 19 GB, or 84 GB with the fine grid |
| what dominates | geometry of the eye computed again per acquisition (three quarters) | the labels (two thirds) |
| **8. Later**: a device whose export grid is not its acquisition grid | picture and labels fit | labels stay on the acquisition grid |
| a new device without real exports | preset by `replace`; noise, grain and display unfitted | no: 24 background numbers per device are fitted |
| mean projection; pattern that is not square | yes; no | no; no |
| capillaries without flow, slow flow | act on the picture (signal in the patch 0.21 to 0.14) | no effect: flow response off in all presets |
| a volume as output | inside `render` today | cannot be made |
