# Code of the independent verification (rawlaw/verify)

Run every script with `sh vrun.sh SCRIPT.py ARGS`: the interpreter of `../../venv` isolated (`-I`), this folder alone
on the path, `nice -n 15`. Nothing is imported from the colleague's code or from the authors' code; nothing is
written into the data folder. `OUT` is `../out`, `RAW` the path of `tomRaw.mat`.

Order of a full run (about six minutes):

| Step | Call | What it does |
|---|---|---|
| 1 | `vtest_synth.py OUT/vtest_synth.json` | planted answers for `vlib.py` (33 checks) |
| 2 | `vpass1.py RAW OUT` | pass 1 over the raw volume: compact volumes of structure and four-band decorrelation (78 s) |
| 3 | `vsel.py OUT COLLEAGUE/out/vessels.npz` | surfaces, footprint of wide vessels from the tail, tops of the lumen, core, bed; the colleague's calibre is read as a label only |
| 4 | `vpass2.py RAW OUT` | pass 2: the aligned complex A-scans of the classes (34 s) |
| 5 | `vq1.py OUT OUT/vq1.json`, `vq1b.py OUT OUT/vq1b.json` | Q1: the law of one look, pairs, bands, channel, alignment, cropping, the cell; complex difference without phase removal |
| 6 | `vq2.py OUT OUT/vq2.json`, `vq2h.py OUT OUT/vq2h.json` | correlation along depth, gains by stretch, slabs of static tissue, the cell with pairs; profiles through wide vessels |
| 7 | `vq3.py OUT OUT/vq3.json`, `vq4.py OUT OUT/vq4.json`, `vq4b.py OUT OUT/vq4b.json` | tail by calibre, capillary class by threshold; own grain of the tail; outer band by signal |
| 8 | `vq5.py OUT OUT/vq5.json` | six pairs of four repeats; the synthetic pointer on thin lumens |
| 8b | `vq6.py OUT OUT/vq6.json`; `vpass3.py RAW OUT`, then `vq7.py OUT OUT/vq7.json` | the tail across vessels (weak or spread); Q5: a third pass (106 s) for single-pair en face projections, then change between pairs, line share, lifted lines |
| 9 | `vmodel.py OUT/vmodel.json` | the colleague's measures on volumes built by the model's own laws (needs no data) |
| 10 | `vsheet.py OUT ../sheets` | the sheet |

`vpass2.py` was run with a clean-up of `S01.npy` after it; `vsel.py` needs that file, so run the steps in this order.
The large intermediates (`S01.npy`, `S23.npy`, `D4a.npy`, `D4b.npy`, `ascans_wc.npy`, `ascans_bed.npy`; 0.3 GB) were
deleted at the end. Part H of `vq2.py` (extent between half heights) is a wrong measure of a lumen's height and is
kept only for the record; `vq2h.py` replaces it.

Data: Jie T, Ruiz Lopera S, Bouma BE, Uribe-Patarroyo N. OCTA mini-dataset: phase-unstable fovea. figshare 2026,
https://doi.org/10.6084/m9.figshare.30334420.v1 (the record states no licence; the project inventory first recorded MIT, which is
the licence of the authors' code: corrected 3 December).
