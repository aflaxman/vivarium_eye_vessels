### 5.9 The package's report on the seeds 101 to 108 (item i)

`./py.sh -m vivarium_eye_vessels.vnv.report specs/NAME.yaml --seeds 101,...,108 --output-dir work/reports/NAME`,
through Vivarium with my copy of the package, for U, S, B*, B- and B0 (`code/mkspec.py` writes the
specifications as the check's script does: the shipped one with the variant's parameters; 1.5 to 1.8
minutes each). `code/report_tables.py`; nothing is added up, the classes are those the report prints.

{{file:tables/report.md}}

- My reports of U and S are the check's in every number of the four tables, so its reading of S stands as
  it gave it: one anatomical quantity moves by more than half a tolerance (vessels over 40 um, 0.251 ->
  0.219 DFD, -0.75 tolerances, 7 of 8 eyes fall), and these eight seeds are a draw in which the fault does
  not show (no eye two tolerances too near before or after).
- B- and B0: the scorecards of U. No anatomical quantity moves by more than 0.07 (B-) or 0.18 (B0)
  tolerances, no image statistic by more than 0.38 or 0.32 real SDs, and 24 of the 49 anatomical quantities
  are equal to the last digit in every eye. (A drawing is drawn by another hand when the list of vessels
  changes, so image statistics move a little where the vessels do not; the check measured that floor.)
- B*: no anatomical quantity moves by more than 0.21 tolerances; one image statistic moves by more than half
  a real SD, the distance from the fovea to the nearest wide vessel of the drawing, 0.473 -> 0.518 DFD
  (+0.63 real SDs, inside the real range of 0.277 to 0.536; S: +0.41).
- The node tables that the reports kept (grown through Vivarium) are the node tables of the engine alone in
  every row and column, 8 of 8 eyes for each of the five variants (section 5.1).
