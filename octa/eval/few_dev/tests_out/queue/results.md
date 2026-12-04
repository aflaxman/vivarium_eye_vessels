# The few-label test in its development form: tables

Written 2026-12-04 02:26:06 UTC by `code/fd_tables.py` from the records in `runs/` that carry the SHA-256 of the addendum (`856ee0070d60e611e53dd0721b4e00196ce00f8783a332333f976c2770cc01e4`): 0 of 9 jobs of the plan have a record.

Development form: k real labelled images of the real TRAINING part, scored on the real VALIDATION part alone. No test image was opened. A table per test; there is no number across tests. How a cell is read is fixed in `addendum.md` and computed here, not chosen: **up / down** = the three per-draw differences have one sign, their mean is above their spread and not under the floor, and all of that holds with the wider threshold grid too; **nothing** = anything less. With three draws a cell passes the first two conditions by chance about once in 5 cells when there is no difference at all (addendum), so a single cell is weak: read what is CARRIED over two or more k. A gain over scratch of a point or two at equal steps is partly a saving of training time (protocol, end of section 7).

Records in `runs/` that are NOT used:

- fewdev__hand__unet__k1__d0__A: not a test or start of the plan
- fewdev__hand__unet__k1__d0__scratch: not a test or start of the plan
- fewdev__hand__unet__k1__d1__A: not a test or start of the plan
- fewdev__hand__unet__k1__d1__scratch: not a test or start of the plan
- fewdev__hand__unet__k5__d0__A: not a test or start of the plan
- fewdev__hand__unet__k5__d0__scratch: not a test or start of the plan
- fewdev__hand__unet__k5__d1__A: not a test or start of the plan
- fewdev__hand__unet__k5__d1__scratch: not a test or start of the plan
- fewdev__zero__hand__unet__A: not a test or start of the plan

## hand

Scored on the 2 validation images (v1 to v2); Dice, mean over those images. Three draws of the k training images (k = 1, k = 5); the same draw and the same seed for every start. Marks: * n = the threshold sits at an end of the grid in n draws; ^c n = n runs of the cell have a network with a ceiling; ^0 n = n runs mark nothing on a validation picture.

**1. Dice of every start** (mean ± SD over the draws; in brackets draw 0 / 1 / 2; * a threshold at an end of the harness's grid in that many draws)

| start | before any real label (its threshold) | k = 1 | k = 5 |
|---|---|---|---|
| from scratch | - | not run | not run |
| `A` | not read yet | not run | not run |

