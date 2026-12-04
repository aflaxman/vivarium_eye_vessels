## 11. Limits

- Every cut is relative to the 99th percentile of the picture. Where an export clips its wide vessels at
  white, W is the white of the display and says nothing about the signal; two exports of one instrument then
  differ by a gain (OCTAGON and Cardiff). The comparisons at equal length of line are free of that gain; the
  fixed cuts are not.
- The real sets are not matched to each other or to the simulated eyes: OCTAGON spans ages, Cardiff is women
  of 23 years on average and the best of two scans, AROMA is graded Good by its authors, ROSE-1 holds eyes
  of people with Alzheimer's disease beside controls, and the Giarratano regions are fuller than regions cut
  from ROSE-1 by the same rule (15.6 against 11.8 mm/mm2 at 0.4 W). "Real" is a range here, and the tables
  give each set by itself.
- The tracer draws one line for two that run nearer than 30 um, on both sides alike; a crest on a pixel grid
  is up to 8 % longer than its line; noise alone gives 2.7 mm/mm2 of line at 0.2 W. Lengths are therefore
  comparable between pictures of one sampling and not anatomical lengths.
- The judge's rule for wide vessels takes only the widest 2 to 3 % of a picture; arterioles and venules
  below it are in "the bed" on both sides. If a simulated eye has another share of such vessels in its ring
  than real eyes have, that enters every number of the line.
- Two acquisitions: the reach of the matching (15 um) is not far above the error of registration (the
  centre lines of the wide vessels lie 9.5 um apart after registration, 4.0 to 4.5 um where nothing had to
  be registered). The share of the length "in one and not in the other" holds that error; the statement on
  whole stretches is made after it is taken out (best place within 19 um), and it is a share of the
  stretches of 60 um and more at 0.4 W, which are the well seen part of the bed. OCTAGON's two scans differ
  in sampling, Cardiff's lie weeks apart; no set on disk has two scans of one eye at one sampling minutes
  apart. AROMA's 3 and 6 mm scans come nearest (10 and 12 um per pixel, a minute apart), but they are two
  different exports, and only 30 of its 62 pairs were run (25 for the whole stretches; OCTAGON: 18 of 36
  eyes for the whole stretches).
- The chain was used as it is in E6, every capillary drawn; no setting of it was changed or fitted here. The
  two experiments of section 6 put a floor or a further speckle on its slabs before its own display and
  change nothing else; they ran on two networks (the fit), on all (the fitted floor) and on eight (the
  stated floors and speckles), on the Triton and the AngioVue only for the last.
- Kept in reserve and not used: the raw volume of MGH (four repeated B-scans; this Python has no h5py) and
  the overlapping fields of OCTA-Mosaicking (health of the eyes not stated).
- The reader of the sheets was an AI vision model. No clinician or trained grader has looked at any of it.

## 12. Files

| what | where |
|---|---|
| running log | `log.md` |
| measures and their tests | `code/cont_measures.py`, `code/spread.py`, `code/tracer.py`, `code/pairs.py`, `code/pairs_local.py`; `code/test_cont_measures.py`, `code/test_spread.py`, `code/test_pairs.py`, `code/test_pairs_local.py`; results `out/test_*.json` |
| the chain (a copy of E6's, checked pixel for pixel) and its renders | `code/chain.py`, `code/render_all.py`; `work/renders/<device>/` |
| real pictures and regions | `code/pictures.py` (reads the judge's `realdata.py` and `measures.py`) |
| runs | `code/run_measure.py`, `run_beads.py`, `run_pairs.py`, `run_pairs_extra.py`, `run_pairs_local.py`, `run_tracer.py`, `floor_experiment.py`; one line of JSON per picture or pair in `out/*.jsonl` |
| tables | `code/tables.py` -> `out/tables.md`, `out/summary.json`; `code/pairs_tables.py` -> `out/pairs_tables.md`, `out/pairs_summary.json`; `code/tracer_table.py`; `code/report_fragments.py`; `code/build_report.py` -> this report and `out/report_tables.json` |
| charts (numbers only) | `sheets/chart_closed_share.png`, `chart_closed_share_closing.png`, `chart_line.png`, `chart_equal_length.png`, `chart_pairs.png` (`code/charts.py`) |
| sheets with crops (no ROSE picture) | `sheets/cuts_triton_3mm.png`, `cuts_plex_3mm.png`, `lines_triton_3mm.png`, `lines_plex_3mm.png`, `tracer_beside_hand.png`, `pairs_octagon.png`, `pairs_cardiff.png`, `pairs_aroma.png` (`code/sheets.py`) |

Nothing was written to `octa/restricted/_sheets/continuity/`: no picture of this part shows a ROSE image.
