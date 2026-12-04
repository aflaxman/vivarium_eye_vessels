4. Every random field has a generator of its own, `randomise.generator(seed, stream, *key)`, which is
   `numpy.random.default_rng(numpy.random.SeedSequence([seed, STREAMS[stream], *key]))`. `STREAMS` is a
   table of stream numbers in `randomise.py` that are never reused: `plan` 7001, `strips` 7002, `speckle`
   7003, `tail` 7004, `noise` 7005, `texture` 7006, `floaters` 7007, `randomise` 7008 (built), and new in
   this version `plateau` 7009 (3.7). The data set command has a table of its own, `DATASET_STREAMS` in
   `dataset.py`: `scan` 7101, `fixation` 7102, `side` 7103 (7.1). **A stream number is never 0 and lies
   above everything that a volume or an index can be**, because numpy takes a seed in words of 32 bits:
   `SeedSequence([2^64 + 5, n])` is `SeedSequence([5, 0, 1, n])`, so after a long seed a small stream number
   would spell the stream, volume and index of another seed. The key of a field of an acquisition is its
   volume and an index: for the field of a depth cell the absolute number of the cell plus
   `acquire.CELL_KEY` = 1000 (cell 0 begins at the ILM of the layer model; a cell above it has a number
   below 0, and a key holds none), else 0. Generators are made for the cells that hold lumen (and, where
   `speckle_depth_um` is above 0, for the cells about them that their series reaches), not for every cell
   of the depth axis: a scene without lumen under surfaces far above the layer model has cells whose number
   plus 1000 is below 0, and none of them needs a random field. No stream is named by a hash of text (the
   export prototype sums character codes), and no field is drawn for "the volume as a whole": the speckle
   of cell k does not depend on how many cells the scene has (in the thin volume a taller volume gives
   another picture for the same seed).
