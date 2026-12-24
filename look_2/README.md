# The look of the fine vessels, second part: working material of 23 and 24 December 2026

The development branch at commit 87426e1 has the vessels and the simulated camera as they were pushed on 24 December, 02:52 UTC. This folder holds what was done on top of that and is not finished, so that it is not lost with the machine on which it is made:

- `package_in_progress/`: three working copies of the package as patches against commit 87426e1: `joined` (the two deeper capillary beds laid in lines, small trees about the feet of collecting venules), `camera` (the border between the slabs, two bounds for each slab) and `whole` (both joined, with three rules more for the larger vessels and the rim of the avascular zone). The numbers of all three are being set anew, their pins and the numbers of their documents are not measured yet, and tests fail for that reason. The changes of `tests/test_octa_presets_noncommercial.py` are left out of the patches. `commands_deep/`, `commands_camera/` and `join/` hold the scripts that set numbers, measure pins and join the copies;
- `measures/`: the scripts that searched the settings of the two layers, measured pictures (larger vessels, forks, threads, the rim, dark cells) and made the kits of the blind readings;
- `settings/`: the designs and the answers of the searches, and numbers of five published pictures that they aim at;
- `readings/`: the specifications, keys and words of the blind readings (AI vision models read them); the pictures are not here;
- `workflows/`: the texts that the readers were given;
- `reports/`: the orders for the work on the package and the reports on it, one of them unfinished.

No picture is here, simulated or real. The published pictures that are named are those of Sacconi et al. 2020 (doi:10.1038/s41598-019-57034-1), Singer et al. 2020 (doi:10.1371/journal.pone.0233871), Terheyden et al. 2020 (doi:10.1371/journal.pone.0230260), Kawai et al. 2021 (doi:10.1167/tvst.10.13.16) and Zheng et al. 2026 (doi:10.1167/iovs.67.10.16), all CC BY 4.0; only numbers read on them are here. The scripts hold the paths of the machine that they ran on. What a later report says holds.
Copied 2026-12-24T10:24Z.
