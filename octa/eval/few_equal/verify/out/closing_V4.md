### V4. The numbers

**From the records** (`code/v_audit.py`, `code/v_tables.py`, `code/v_rows.py`; `out/audit.txt`, `out/tables_mine.json`, `out/tables.txt`, `out/tables_compare.json`, `out/rows_compare.json`). My code is written from the addendum's sections 4.1 to 4.10; nothing of the colleague's table maker, of the first test's rule functions or of the two second computations is imported; a score is the mean of the per-image rows of a record.

| what | theirs | mine | agree |
|---|---|---|---|
| records, each a cell of the plan with the plan's images, steps, rate by the variant, seed 100 + draw, one thread, window 64, batch 4, the saved network by file and SHA-256, the validation part scored and nothing kept | 260 | 260 | 25 of 25 checks of my audit hold |
| cells that the first test also holds, as its records again | 75 of 75 | 75 of 75 (35 fields) | yes |
| leaves of `results.json` (8,668 numbers, 980 ranges without one image, 1,083 counts, 518 readings of a cell and 518 marks, 171 readings and 171 mark lists of a set or pair at a rate, 72 statements, 102 "carried", 132 sources, 27 lists) | 12,442 | 12,442 | 12,441; one count differs (image-draws with the sign of the mean, `g1_units_inner_t2` minus `kreitnerstroke`, k = 20, 0.002: 21 against my 20; one eye has exactly the same Dice in both arms and their count takes a tie for agreement). No reading hangs on it. |
| the reading of every cell by the rule (one sign; mean above spread; not under 0.010; the same on the wider grid), of every set from its two trainings, of every pair from all its pairings, the statement over both rates, carried over k, rule 7 | | written out again by me | every one the same |
| the tables that set three experiments side by side on ROSE-1 superficial and Giarratano (from the records of all three) | | | the same, with their sources |
| the 23 rows of the summary that was handed on (`return_rows.json`) | 23 | 23 | 678 numbers and 145 readings, marks and statements; 0 differ |
| the numbers of the prose (answer, sections 0, 6 and 9; `out/break.txt`, part F) | | | every one that I held against mine agrees: 89 of 90; 27 of 27; 24 of 24 pairings and 72 of 72 draws; 0.15 to 1.2; 2.3 of 2.9 and 2.0 of 2.2; within 1.1 and 2.4 points; seven eighths; 8 of 12; 0.812 / 0.872 / 0.822; the parts of the first test's differences |

**Trained again** (`code/v_queue.py`, in the manner of the colleague's queue: one process a job, nice 5, one thread, started only when no other process on the machine has PyTorch loaded, a second look 5 s and 10 s after the start, and after each job a wait until the other queue's job has started; `logs/queue.log`). "My loop" (`code/v_retrain.py`): the harness's network, windows, loss and forward pass behind the first test's guards; my own draw, my own training loop (AdamW, weight decay 1e-4, 5 % warm-up, cosine to 1 %; it gets the saved network, the steps and the rate and nothing else of a variant), my own choice of the threshold and my own Dice. "The colleague's function" (`code/v_their_cell.py`): `few_labels_equal()` from a byte copy of their modules, in a root of mine, under my watch.

| # | cell | by | steps at rate | Dice in the record | Dice now | the record again | files opened below the real sets: training / validation / test / other |
|---|---|---|---|---|---|---|---|
| 1 | OCTA-500, k = 1, draw 1, `scratch` | my loop | 500 at 0.002 | 0.8606225260503854 | 0.8606225260503854 | IDENTICAL | 560 / 40 / 0 / 0 |
| 2 | OCTA-500, k = 1, draw 1, `scratch` | my loop | 500 at 0.0003 | 0.8412482775907602 | 0.8412482775907602 | IDENTICAL | 560 / 40 / 0 / 0 |
| 3 | OCTA-500, k = 1, draw 1, `g1lumen_units_inner_t2` | my loop | 500 at 0.002 | 0.8947089535339877 | 0.8947089535339877 | IDENTICAL | 560 / 40 / 0 / 0 |
| 4 | OCTA-500, k = 1, draw 1, `g1lumen_units_inner_t2` | my loop | 500 at 0.0003 | 0.8918041338316233 | 0.8918041338316233 | IDENTICAL | 560 / 40 / 0 / 0 |
| 5 | OCTA-500, k = 20, draw 0, `kreitner_t2` | the colleague's function, my watch | 1000 at 0.0003 | 0.897071939960389 | 0.897071939960389 | IDENTICAL (0 fields differ) | 560 / 40 / 0 / 0 |
| 6 | Giarratano, k = 5, draw 2, `g1_sprouts_svc` | the colleague's function, my watch | 600 at 0.0003 | 0.8741873812215748 | 0.8741873812215748 | IDENTICAL (0 fields differ) | 42 / 18 / 0 / 0 |
| 7 | Giarratano, k = 5, draw 2, `scratch` | my loop | 600 at 0.0003 | 0.8127185660011517 | 0.8127185660011517 | IDENTICAL | 42 / 18 / 0 / 0 |
| 8 | ROSE-1 superficial, k = 1, draw 0, `scratch` | the colleague's function, my watch | 500 at 0.0003 | 0.7333219898524947 | 0.7333219898524947 | IDENTICAL (0 fields differ) | 75 / 15 / 0 / 0 |
| 9 | OCTA-500, k = 20, draw 0, `scratch` | my loop | 1000 at 0.0003 | 0.8846705464760127 | 0.8846705464760127 | IDENTICAL | 560 / 40 / 0 / 0 |
| 10 | OCTA-500, k = 20, draw 0, `g1lumen_units_inner` | my loop | 1000 at 0.0003 | 0.8987955405296699 | 0.8987955405296699 | IDENTICAL | 560 / 40 / 0 / 0 |
| 11 | OCTA-500, k = 20, draw 1, `scratch` | my loop | 1000 at 0.0003 | 0.8839018128952357 | 0.8839018128952357 | IDENTICAL (the mean on the 20 trained images differs by 2e-16; all else exact) | 560 / 40 / 0 / 0 |
| 12 | OCTA-500, k = 20, draw 1, `g1lumen_units_inner` | my loop | 1000 at 0.0003 | 0.8945459691515589 | 0.8945459691515589 | IDENTICAL | 560 / 40 / 0 / 0 |
| 13 | OCTA-500, k = 20, draw 2, `scratch` | my loop | 1000 at 0.0003 | 0.8866713715756877 | 0.8866713715756877 | IDENTICAL | 560 / 40 / 0 / 0 |
| 14 | OCTA-500, k = 20, draw 2, `g1lumen_units_inner` | my loop | 1000 at 0.0003 | 0.8965869128844071 | 0.8965869128844071 | IDENTICAL | 560 / 40 / 0 / 0 |
| 15 | OCTA-500, k = 20, draw 0, `scratch` | my loop | 1000 at 0.002 | 0.8981912452257493 | 0.8981912452257493 | IDENTICAL | 560 / 40 / 0 / 0 |
| 16 | OCTA-500, k = 20, draw 0, `g1lumen_units_inner` | my loop | 1000 at 0.002 | 0.9041059268998621 | 0.9041059268998621 | IDENTICAL (the mean on the 20 trained images differs by 2e-16; all else exact) | 560 / 40 / 0 / 0 |
| 17 | Giarratano, k = 5, draw 2, `g1_sprouts_svc` | my loop | 600 at 0.0003 | 0.8741873812215748 | 0.8741873812215748 | IDENTICAL | 42 / 18 / 0 / 0 |
| 18 | OCTA-500, k = 1, draw 0, `scratch` | my loop | 500 at 0.0003 | 0.8534764054622963 | 0.8534764054622963 | IDENTICAL | 560 / 40 / 0 / 0 |
| 19 | OCTA-500, k = 1, draw 2, `scratch` | my loop | 500 at 0.0003 | 0.8573776679538015 | 0.8573776679538015 | IDENTICAL | 560 / 40 / 0 / 0 |
| 20 | OCTA-500, k = 1, draw 0, `scratch` | my loop | 500 at 0.002 | 0.8786517687938928 | 0.8786517687938928 | IDENTICAL | 560 / 40 / 0 / 0 |
| 21 | OCTA-500, k = 1, draw 2, `scratch` | my loop | 500 at 0.002 | 0.8626702289158901 | 0.8626702289158901 | IDENTICAL | 560 / 40 / 0 / 0 |

21 of 21 cells are their records again (19 to the last digit of every compared number).

In each cell that my loop trained: both thresholds, the Dice of every validation image on both grids, the first and the last loss and every step's loss (500, 600 or 1,000 of them) are the record's to the digits written, and the score on the k images to the last digit in 16 cells of 18 (in two cells of k = 20 my mean of twenty Dice values, summed in order, differs from numpy's by 2.2e-16; my comparison asked for exact equality, my queue ended itself on the first of the two, I looked, and that one comparison is to 1e-12 since 15:07; nothing was trained twice). In each cell through the colleague's function: 0 fields differ but clock, path and the flag of the root. Among the 21 are both rates at k = 1 (all three draws of the from-scratch arm), three cells from a second training, all three tests, and the complete pair "from scratch / `g1lumen_units_inner`" at 0.0003 at twenty labels. The harness is seeded and repeats to the last digit on this machine with one thread, so a cell trained again checks the record AND what went into it.

**The 17 saved networks, and planted refusals** (`code/v_zero.py`, one job of 17 s, no training; `out/retrain__zero__*.json`). Each saved network, read by me on the validation part of its test with my own Dice at the threshold of its development record, gives that record's validation rows again (largest difference 0 in 17 of 17) and the colleague's reading (0); each loads with every key (118,305 parameters) and is the addendum's file by SHA-256. The two trainings of each of the four OCTA-500 sets are different networks (32 of 32 tensors differ; the largest difference of a weight is 1.0 to 1.3). 18 of 18 things that the colleague's own function must refuse before any training were refused by a guard, with the training function replaced by one that raises (a variant, a k, a draw, a test, a start, a third training, a network and two cells that the plan does not have; a reading of a start that the plan does not have; the test part through the guarded loader; a record of another addendum in the runs folder; a saved network whose SHA-256 is not the addendum's): no training started, no record written. The watch: 560 opens of training files and 113 of validation files, 0 test, 0 other, no folder listed.

The second table (the outputs themselves) belongs to V5.1:


| arm (my loop) | Dice at the threshold the k images chose | best Dice over every threshold of the wider grid (a diagnostic: it uses validation labels) | soft Dice (no threshold) | marked share (labelled) | highest output |
|---|---|---|---|---|---|
| OCTA-500, k = 1, draw 1, `scratch` at 0.002 | 0.8606 (at 0.5) | 0.8628 (at 0.7) | 0.824 | 0.0681 (0.0623) | 0.9999 |
| OCTA-500, k = 1, draw 1, `scratch` at 0.0003 | 0.8412 (at 0.5) | 0.8584 (at 0.65) | 0.471 | 0.0757 (0.0623) | 0.9884 |
| OCTA-500, k = 1, draw 1, `g1lumen_units_inner_t2` at 0.002 | 0.8947 (at 0.45) | 0.8959 (at 0.6) | 0.880 | 0.0637 (0.0623) | 1.0000 |
| OCTA-500, k = 1, draw 1, `g1lumen_units_inner_t2` at 0.0003 | 0.8918 (at 0.5) | 0.8918 (at 0.5) | 0.873 | 0.0625 (0.0623) | 1.0000 |
| Giarratano, k = 5, draw 2, `scratch` at 0.0003 | 0.8127 (at 0.5) | 0.8249 (at 0.65) | 0.709 | 0.4550 (0.3713) | 0.9913 |
| OCTA-500, k = 20, draw 0, `scratch` at 0.0003 | 0.8847 (at 0.45) | 0.8847 (at 0.45) | 0.474 | 0.0611 (0.0623) | 0.5379 |
| OCTA-500, k = 20, draw 0, `g1lumen_units_inner` at 0.0003 | 0.8988 (at 0.35) | 0.9011 (at 0.2) | 0.879 | 0.0586 (0.0623) | 1.0000 |
| OCTA-500, k = 20, draw 1, `scratch` at 0.0003 | 0.8839 (at 0.5) | 0.8845 (at 0.45) | 0.658 | 0.0597 (0.0623) | 0.9971 |
| OCTA-500, k = 20, draw 1, `g1lumen_units_inner` at 0.0003 | 0.8945 (at 0.35) | 0.8989 (at 0.2) | 0.875 | 0.0577 (0.0623) | 1.0000 |
| OCTA-500, k = 20, draw 2, `scratch` at 0.0003 | 0.8867 (at 0.5) | 0.8872 (at 0.55) | 0.569 | 0.0644 (0.0623) | 0.9924 |
| OCTA-500, k = 20, draw 2, `g1lumen_units_inner` at 0.0003 | 0.8966 (at 0.35) | 0.9007 (at 0.15) | 0.877 | 0.0582 (0.0623) | 1.0000 |
| OCTA-500, k = 20, draw 0, `scratch` at 0.002 | 0.8982 (at 0.5) | 0.8990 (at 0.35) | 0.882 | 0.0599 (0.0623) | 1.0000 |
| OCTA-500, k = 20, draw 0, `g1lumen_units_inner` at 0.002 | 0.9041 (at 0.25) | 0.9055 (at 0.2) | 0.880 | 0.0598 (0.0623) | 1.0000 |
| Giarratano, k = 5, draw 2, `g1_sprouts_svc` at 0.0003 | 0.8742 (at 0.5) | 0.8749 (at 0.45) | 0.830 | 0.3920 (0.3713) | 1.0000 |
| OCTA-500, k = 1, draw 0, `scratch` at 0.0003 | 0.8535 (at 0.45) | 0.8536 (at 0.5) | 0.350 | 0.0659 (0.0623) | 0.5425 |
| OCTA-500, k = 1, draw 2, `scratch` at 0.0003 | 0.8574 (at 0.55) | 0.8589 (at 0.6) | 0.348 | 0.0638 (0.0623) | 0.9520 |
| OCTA-500, k = 1, draw 0, `scratch` at 0.002 | 0.8787 (at 0.5) | 0.8788 (at 0.55) | 0.828 | 0.0626 (0.0623) | 0.9969 |
| OCTA-500, k = 1, draw 2, `scratch` at 0.002 | 0.8627 (at 0.5) | 0.8633 (at 0.4) | 0.808 | 0.0594 (0.0623) | 0.9983 |
