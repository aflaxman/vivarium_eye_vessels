# Pinned engine against the patched copy with every new parameter at its default

Leaves are the entries of the growth state (arrays by type, shape and bytes; floats in hexadecimal; the
random generator by its whole state) and of the node table (index, columns, attrs).

| eye | seed | sites | steps | nodes | leaves of the pinned state | equal in the patched | of them arrays | differ (other than lists of keys) | only pinned | only patched | node table: equal leaves | node table: differ | shared edges left |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 11c | 11 | 3359 | 201 | 40173 | 527 | 524 | 49 | 0 | 0 | 21 | 49 of 49 | 0 | 0 |
| 11 | 11 | 11664 | 217 | 60377 | 527 | 524 | 49 | 0 | 0 | 21 | 49 of 49 | 0 | 0 |
| 103 | 103 | 11764 | 230 | 61939 | 531 | 528 | 49 | 0 | 0 | 21 | 49 of 49 | 0 | 0 |
| 2001 | 2001 | 11606 | 212 | 59916 | 520 | 517 | 49 | 0 | 0 | 21 | 49 of 49 | 0 | 0 |
| 6001 | 6001 | 11838 | 234 | 61108 | 545 | 542 | 49 | 0 | 0 | 21 | 49 of 49 | 0 | 0 |
| 6003 | 6003 | 11865 | 215 | 61550 | 571 | 568 | 49 | 0 | 0 | 21 | 49 of 49 | 0 | 0 |
| 7009 | 7009 | 12103 | 218 | 60570 | 545 | 542 | 49 | 0 | 0 | 21 | 49 of 49 | 0 | 0 |
| 7008 | 7008 | 12090 | 235 | 61313 | 560 | 557 | 49 | 0 | 0 | 21 | 49 of 49 | 0 | 0 |
| 204c | 204 | 3456 | 186 | 40800 | 581 | 578 | 49 | 0 | 0 | 21 | 49 of 49 | 0 | 1 |
| 68c | 68 | 3476 | 195 | 41692 | 561 | 558 | 49 | 0 | 0 | 21 | 49 of 49 | 0 | 1 |
| 6002 | 6002 | 11650 | 211 | 59823 | 566 | 563 | 49 | 0 | 0 | 21 | 49 of 49 | 0 | 0 |
| 0 | 0 | 12128 | 244 | 61097 | 548 | 545 | 49 | 0 | 0 | 21 | 49 of 49 | 0 | 0 |
| 11c_cut | 11 | 3359 | 60 | 16952 | 526 | 523 | 49 | 0 | 0 | 21 | 49 of 49 | 0 | 0 |
| 6004 | 6004 | 11655 | 219 | 60086 | 575 | 572 | 49 | 0 | 0 | 21 | 49 of 49 | 0 | 0 |
| 6005 | 6005 | 12169 | 255 | 61953 | 531 | 528 | 49 | 0 | 0 | 21 | 49 of 49 | 0 | 0 |
| 6006 | 6006 | 11722 | 236 | 60669 | 526 | 523 | 49 | 0 | 0 | 21 | 49 of 49 | 0 | 0 |
| 6007 | 6007 | 11812 | 226 | 60867 | 556 | 553 | 49 | 0 | 0 | 21 | 49 of 49 | 0 | 0 |
| 6008 | 6008 | 11658 | 240 | 60871 | 553 | 550 | 49 | 0 | 0 | 21 | 49 of 49 | 0 | 0 |

Leaves that only the patched state has: /mesh/foveal_log, /params/fine_during, /params/fine_gain, /params/fine_power, /params/fine_q, /params/fine_reach/#len, /params/fine_reach/0, /params/fine_reach/1, /params/refine_below, /params/refine_carry/#len, /params/refine_carry/0, /params/refine_carry/1, /params/refine_carry/2, /params/refine_hold, /params/refine_rounds, /params/refine_template, /params/refine_touch, /params/template_q, /params/template_thin, /study, /study_closing

# The best variant in two fresh processes (PYTHONHASHSEED 101, with my wrapper round _refine; 20261203, without)

| eye | leaves of the state | equal | node table: equal leaves | differ |
|---|---|---|---|---|
| 11c | 634 | 634 | 49 of 49 | 0 |
| 11 | 634 | 634 | 49 of 49 | 0 |
| 103 | 638 | 638 | 49 of 49 | 0 |
| 2001 | 627 | 627 | 49 of 49 | 0 |
| 6001 | 652 | 652 | 49 of 49 | 0 |
| 6003 | 678 | 678 | 49 of 49 | 0 |
| 7009 | 652 | 652 | 49 of 49 | 0 |
| 7008 | 667 | 667 | 49 of 49 | 0 |
| 204c | 688 | 688 | 49 of 49 | 0 |
| 68c | 668 | 668 | 49 of 49 | 0 |
| 6002 | 673 | 673 | 49 of 49 | 0 |
| 0 | 655 | 655 | 49 of 49 | 0 |
| 11c_cut | 633 | 633 | 49 of 49 | 0 |
