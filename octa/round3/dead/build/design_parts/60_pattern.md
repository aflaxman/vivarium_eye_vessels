## 6. The pattern after the mend: what moved, what it costs, and where the cost comes from

Two things separate the mended copy from the delivered prototype, and they are measured apart wherever they can be:
**the order** (the bed of the nerve fibre layer is no longer in the graph of the removal: given by the task) and
**the bound** (1.0 mm for 0.5 mm: the mend). Three networks of the same field say which did what: *delivered* (bed 0
of round 1 in the graph, bound 0.5), *order alone* (no bed 0, bound 0.5) and *mended* (no bed 0, bound 1.0).

### 6.1 The rows of the pattern that the mend could move

The second judge's `measure_net.py` (parts basic and nasal) and solve, unchanged, on the 4 mm field about (0.5, 0)
of the eight eyes 6001 to 6008 (`code/q_rows.sh`, `rows/`, `work/rows.json`); mean and SD of the eyes:

@@rows_table@@

- **The two deeper beds do not move**: their amounts, loop areas and closedness are the same to the last digit
  (nothing of them hung on bed 0, and no dead part of them is wider than 0.5 mm in these fields).
- **The superficial bed** loses 0.1 mm/mm2 in the ring and 0.4 mm/mm2 at 2 mm nasal in the mean (1.7 mm/mm2 in one
  eye, 6006): that is the order (eye by eye the column "without bed 0, old removal" equals the mended one but in eye
  6911, `work/rows_table.txt`). Loop area +1 %, closedness -0.003, the share of the bed in its largest part +0.007.
- **The speeds** rise by 7 to 10 % in all three beds and the still share of the superficial bed from 0.145 to 0.152:
  the networks compared have no bed 0, so the blood that the judge's solve hands the roots passes three beds and not
  four. This is the absence of the bed, not the removal, and it will move again when the mended bed is laid.
- **Eye 6911**, where the bound takes most: still share of the superficial bed 0.133 delivered, 0.149 with the order
  alone (two dead parts standing, counted as still), 0.143 mended.

### 6.2 What goes: the order and the bound

From the census (one tree of blocks per field, every bound; `work/order_options.json`), length in the plane taken out
of what is saved, sums over the 24 fields of a kind:

| field | all beds: delivered / order alone / mended (mm; % of the length not drawn) | superficial bed: delivered / order alone / mended (mm) | the ORDER takes of the superficial bed, per field | the BOUND takes, per field (in how many fields of 24) |
|---|---|---|---|---|
| 3 mm at the fovea | 124.2 / 197.1 / 201.2 (0.49 / 0.78 / 0.79 %) | 73.9 / 146.5 / 150.6 | 3.0 mm (0.9 to 5.8) | 0.17 mm (3) |
| 4 mm about (0.5, 0) | 182.5 / 333.5 / 341.0 (0.45 / 0.83 / 0.84 %) | 97.4 / 247.9 / 255.3 | 6.3 mm (2.8 to 10.1) | 0.31 mm (4) |
| 6 mm at the fovea | 410.5 / 651.1 / 661.5 (0.53 / 0.84 / 0.85 %) | 210.3 / 450.2 / 460.5 | 10.0 mm (5.9 to 15.6) | 0.43 mm (7) |
| 4.5 mm about the nerve head | 153.9 / 274.9 / 280.5 (0.42 / 0.75 / 0.76 %) | 23.0 / 142.4 / 148.0 | 5.0 mm (2.1 to 8.7) | 0.23 mm (3) |

**The order takes twenty times what the bound takes, and it takes it in every field.** What goes with the order are
parts of the superficial bed of at most 0.5 mm across that lay on a way only through capillaries of round 1's bed of
the nerve fibre layer. Those that were drawn (section 6.3) lie in a place between arteries, as the nine wide parts do;
whether all of them are parts that sleeves cut off was not measured. With the bed laid after the removal they are
dead when the removal runs, and the DELIVERED bound takes them. The target of the specification (7.1, H3: at most 0.5 % of the length not drawn taken
out of what is saved) is met by the delivered pattern (0.42 to 0.53 %) and not by any network without the bed in the
graph (0.75 to 0.85 %), whatever the bound.
