# The look of the fine vessels, third part: working material of 24 December 2026

This folder goes on where `look_2/` ended. It holds what was done after that snapshot and is not on the development branch yet, so that it is not lost with the machine on which it is made:

- `package_in_progress/whole_against_87426e1.patch`: the package as it stands, as one patch against commit 87426e1 of the development branch: the two deeper capillary beds laid in lines, the border between the slabs, larger vessels that turn at their branches, lumens that are shared along a line, noise that grows with the tissue. The numbers are not the last ones: `settings/final1_params.json` and `settings/final1_camera.json` are to be set, and one test waits for them. The changes of `tests/test_octa_presets_noncommercial.py` are left out. `commands_larger/` and `commands_pull/` hold the scripts that set numbers, measure pins and bring the documents up to date;
- `measures/`: the scripts that searched the settings and measured pictures (parallel neighbours, followed lengths, the grain of the dark middle by the distance to its rim);
- `settings/`: the designs and the answers of the searches;
- `readings/`: the specifications, keys and words of the blind readings (AI vision models read them); the pictures are not here;
- `workflows/`: the texts that the readers were given;
- `reports/`: the orders for the work on the package and the reports on it, one of them unfinished.

**Added at 23:04 UTC (seventh snapshot).** The package work that was in progress above is on the development branch since commit b4fcbb0. New here:

- `package_in_progress/whole_against_b4fcbb0.patch`: the package as it stands now, against that commit: the numbers of the vessels of `settings/final2_params.json`; a deep slab that loses a share of itself under vessels above it (`removal_loss`); what a review of commit 49e8130 found, mended. Nine tests wait for numbers that are measured last; `reports/REPORT_I.md` names them. The changes of `tests/test_octa_presets_noncommercial.py` are left out again.
- `package_in_progress/trial_code_of_the_deep_picture.patch`: trial code, not the package: a grey veil under wide upper vessels, a loss with a power, a grain of what is left of a vessel, lines of the intermediate bed that begin farther out, lumens that fade at a rim. `measures/larger_vessels/` has the scripts that searched with it (`vs_runs.py`, `tw_runs.py`, `es.py`, `veil_score.py`), `settings/` their designs and answers (`final3_params.json`, `final3_x.json` are those of the deep reading 7).
- `readings/`: the readings `whole_15` (upper layer, eyes 132 to 140), `deep_6` (the same eyes) and `deep_7` (eyes 141 to 149, three readers).
- `reports/`: the orders and reports of the two last pieces of package work, and what the readers of commit 49e8130 found, with the verdicts of those who tried to refute it.

No picture is here, simulated or real. The published pictures that are named are those of Sacconi et al. 2020 (doi:10.1038/s41598-019-57034-1), Singer et al. 2020 (doi:10.1371/journal.pone.0233871), Terheyden et al. 2020 (doi:10.1371/journal.pone.0230260), Kawai et al. 2021 (doi:10.1167/tvst.10.13.16) and Zheng et al. 2026 (doi:10.1167/iovs.67.10.16), all CC BY 4.0; only numbers read on them are here. The scripts hold the paths of the machine that they ran on. What a later report says holds.
Copied 2026-12-24T17:48Z.
Seventh snapshot copied 2026-12-24T23:04Z.
