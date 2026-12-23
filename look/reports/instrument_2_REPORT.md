# Report: the second step of the instrument (drift, second background, two forms out, the seventh preset anew)

Written as the work goes on; begun 23 December 2026, 15:59 UTC. State at 17:20 UTC:
- Done in the sources with tests: the drift (`motion.py`, `presets.Motion`), labels by tiles (`labels.py`, `raster.Windows`),
  `acquire.mostly_displaced`, `Display.background_wide`, `fast_share` / `streak` out, `row_offset_removal` 0 in the seventh
  preset, `_SET_ANEW` with 23 numbers set by `work/set_anew.py --write`, `octa_measures.line_wander`, the README lines.
- To do: the rest of the tests brought up to date (acquire, labels, data sets), documents and counts, taking rules out of
  copies, a copy with other numbers, the last runs.

## Seconds and megabytes measured (nice 10, a machine shared with other jobs)
- 3 mm stand-in, `plex_3mm`: old labels with a drift (144 parts) 66.1 s, 957 MB; new: without a drift acquisition 4.3 s,
  370 MB, labels 10.2 s, 556 MB; with it 2.8 s, 370 MB and 12.7 s, 548 MB.
- Largest pattern of a data set, the script of the memory test on the stand-in (three scans): with a drift 1,479 MB, 296 s;
  without 1,530 MB, 140 s. The grown nerve head of eye 2003 as the command writes it: with a drift 1,629 MB, 357 s;
  without 1,774 MB, 305 s.
