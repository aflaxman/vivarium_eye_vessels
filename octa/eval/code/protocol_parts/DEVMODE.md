How to read it.

- The filter is optimistic on the whole development part: its parameters were searched on images of
  the training part ({DEV_FILTER_SEARCHED}). Its number on the validation part is clean, but that
  part is small (9 regions, 5 images, 10 eyes). Read a simulated set against the filter on the
  validation part, and against the null set and the earlier simulator on the whole development part.
- The network trained on all real labels has no development score, because it was trained on the
  training part. Its primary score on the validation part, where its threshold was chosen, is the last
  column.
- {DEV_SEEDS} The trainings of the null set differ more from each other than those of the earlier
  simulator wherever both have several seeds: a row of the null set is a floor known to a point or so,
  and a set is clear of it only by more than that.
- The development parts give the same picture as the test parts for the methods of the bar (primary
  score; for a row with several seeds the seed-0 network, which is the one the test part has):

{DEV_TEST_TABLE}

  {DEV_TEST_GAP}
