{DETERMINISM} Across thread
counts a run is not reproduced bit for bit: the deep-complex U-Net on all labels was trained twice
with seed 0, once with two threads and once with one, and scored 0.600 and 0.627 (cl-F1@3). That
difference, about a quarter of the spread between the nine test images, is the size of the training
noise that the test tables do not show, because their runs on all labels and on simulated sets were
made once. For the rows "simulated set only" the check of the harness measured it (records in
`eval/check/out/extra_runs/`; test parts, U-Net on the earlier simulator's set): with seeds 0, 1 and 2
the Dice is {CHECK_SEEDS_OCTA} on OCTA-500 and {CHECK_SEEDS_GIA} on Giarratano, a standard deviation of
{CHECK_SEED_SD_MIN} to {CHECK_SEED_SD_MAX}; and with 6,000 steps instead of 2,000 it is {CHECK_STEPS_OCTA} on OCTA-500
({CHECK_STEPS_OCTA_DIFF} points) and {CHECK_STEPS_GIA} on Giarratano ({CHECK_STEPS_GIA_DIFF}). The number of steps moves such a row
more than the seed does, and not in one direction: 2,000 steps is a setting of the test, not a
converged state, and simulated sets are to be compared at the same number of steps.
