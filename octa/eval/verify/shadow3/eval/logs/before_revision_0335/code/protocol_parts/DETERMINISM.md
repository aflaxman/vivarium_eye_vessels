{DETERMINISM} Across thread
counts a run is not reproduced bit for bit: the deep-complex U-Net on all labels was trained twice
with seed 0, once with two threads and once with one, and scored 0.600 and 0.627 (cl-F1@3). That
difference, about a quarter of the spread between the nine test images, is the size of the training
noise that the tables do not show, because runs on all labels and on simulated sets were made once.
