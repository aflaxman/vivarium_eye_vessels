## 8. What was not done

- **No test part was opened**: Giarratano 31 to 55, the ROSE-1 test folder, OCTA-500. ROSE-1 was not read at all in
  this stage (the question was asked of the hand-traced regions, and the time went there), so nothing was written
  under `octa/restricted/`.
- Only the AngioVue. Nothing for the Triton or the PLEX Elite, and nothing for the deep slab.
- No number of the instrument was fitted or changed, and no measure was changed. The four instruments are
  stage 2's two fitted forms and the same with the published constant; the specification's log-normal form and the
  form that follows the light were not rendered.
- One seed for every region and case. The spread between acquisitions was not measured (the second seed was
  dropped when the variations were trimmed for time), so every standard error is the spread between regions.
- The standard errors treat the 24 regions as independent. They are cut from about six scans, five regions a
  scan; the files do not say which regions share an eye, and I did not correct for it. Intervals may be too narrow
  by a factor of up to two.
- Where Giarratano's regions lie in their scans is my reading of the pictures (a central region and its four
  neighbours), not a record. The network regions are placed by that reading.
- The variations of section 6 ran on the 17 fit regions beside the fovea and under D17 fitted only. Dropped for
  time: added lines of another length, removal of the dimmest stretches, the layouts with one lumen for every thin
  line. The reading under the floor without growth rests on two points of the grid.
- The second network phase (thinning to 15 and 10, and the family without the nerve-fibre bed) and the other slab
  borders ran on eyes 6001 and 6002 only; the networks under the floor without growth under the two fitted
  instruments only.
- Added lines were placed at random. Lines that follow the bed's own pattern (a second mesh between the first) were
  not tried; the networks stand in for that case.
- The merge distance of 30 um for "what a tracing can hold" is my choice (three pixels); I did not measure at what
  distance a hand, or the tracer, stops drawing two lines. The table gives 10 and 20 um beside it.
- The lumen classes of the hand layouts (19.2, 3.5, 4.2 mm/mm2) lean on stage 1's ridge-width rule, which reads
  11 to 22 % of planted capillaries fat.
- No floor between the export's and the one without growth was tried, and no other law of a cell.
- Published counts from histology were not looked up, and the raw volume was not opened: section 7 names them
  as what would decide, and that they can is a hypothesis.
- I looked at the real regions (the sheet) and at the chart; I made no sheet of renderings, so nothing here rests
  on how a rendering looks.

## 9. Files

All under `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/forms/content/`.

- `content_answer.md`: this answer. `log.md`: the running log (23:50 to the end, UTC).
- `sheets/curves.png`: the chart (numbers only). `sheets/real_regions_1_to_30.png`: the 30 development regions of
  Giarratano as pictures (no ROSE image anywhere).
- `code/content.py` (measures, added and doubled lines, the instruments), `run_regions.py`, `run_networks.py`,
  `thin.py` (thinning and its planted test), `merged.py`, `analyse.py`, `tables.py`, `chart.py`, `assemble.py`,
  `run.sh` and the queues. The colleagues' code in `octa/forms/code` and `octa/forms/fit/code` is imported and
  was not changed.
- `out/regions.jsonl` (one row per region, case, instrument, floor: real pictures, renderings, planted truths),
  `out/networks.jsonl` (one row per network region, variant and instrument, with what the region holds and the
  record of its thinning), `out/networks_whole_field_6001.jsonl` (the same regions cut from whole fields, for the
  test of the region method), `out/merged.json` (and `out/merged_grid_2p5um.json`, the first grid),
  `out/test_merged.json`, `out/hand_layout_lengths.json`, `out/test_thin.json`.
- `out/analysis_regions.md` / `.json` (every statistic, three parts, four instruments), `out/analysis_planted.md`
  / `.json`, `out/analysis_networks.md` / `.json`, `out/analysis_extras.md` / `.json`, `out/answer_tables.md`.
- Nothing was written under `octa/restricted/`: this stage read no ROSE-1 file.
