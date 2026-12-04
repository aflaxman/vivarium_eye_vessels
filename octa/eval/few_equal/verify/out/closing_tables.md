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
