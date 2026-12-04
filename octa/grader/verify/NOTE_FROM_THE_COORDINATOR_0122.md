# Note from the coordinator, 01:22 UTC, 4 December: the queue has ended, and one reading in its tables is wrong

- The queue of the grader's trainings ended at 01:20 UTC: 30 of 30 jobs have a record, and out/tables.md and
  out/results.json were written again at 01:20.
- Its last reading step failed once (logs/post__rescore_g1.log, 01:19:47: a TypeError in a print, the marks of a
  record being None). In the tables as written at 01:20 the two deep variants of block C (g1s_units_dvc and
  g1l_units_dvc on ROSE-1 deep) have 0.000 'at the graders' marked fraction', and the difference tables carry
  -68.2 and -59.1 points from it. That is a failed reading, not a result: find out what failed (the fraction, the
  grid, a None), say what the reading should be, and take no conclusion from those cells.
- The few-label test (octa/eval/few_dev/) started at 01:24 with sets chosen from these tables as they stood at
  01:20: OCTA-500 g1lumen_units_inner and g1_units_inner; Giarratano g1_units_svc and g1_sprouts_svc; ROSE-1
  superficial g1s_units_svc and r2_units_all_svc; ROSE-1 deep g1_units_dvc and g1old_units_dvc. If your check
  finds that one of these rows does not stand, say so plainly at the top of your answer. Its queue of trainings
  will run for hours: any reading of yours that loads PyTorch should be short.
