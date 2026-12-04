# Every table of the development eyes (8 eyes; variants U, S, S0, Bm, B0, Bs)

**The invariants of the package**: eyes in which each holds, of the eyes grown

| invariant | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| each system one tree with one root (state and node table) | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 |
| the flow of a channel is the demand that hangs on it (largest relative error under 1e-9) | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 |
| no vessel crosses a vessel of its own type (0 proper crossings) | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 |
| no row wider than its parent | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 |
| the radius a function of flow and type alone, rising with the flow | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 |
| venous vessels in the edge of an arterial vessel: my count equals the engine's `shared_edges_left` | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 |
| eyes with a venous vessel left in the edge of an arterial one (`shared_edges_left`) | none | none | none | none | none | none |
| largest relative error of a flow against my own sum from the leaves | 2.5e-15 | 2.5e-15 | 2.7e-15 | 2.5e-15 | 2.5e-15 | 2.7e-15 |

**The rounds of the stage** (channels of both systems that have another parent at the end of a round than at its beginning)

| | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|
| moved in the first round: mean (least to most) | 793 (737 to 878) | 624 (568 to 698) | 259 (232 to 314) | 179 (158 to 221) | 452 (397 to 496) |
| moved in all rounds: mean | 1411 | 1165 | 359 | 242 | 747 |
| last round with a move: median (least to most) | 10 (8 to 22) | 16 (8 to 23) | 21 (9 to 36) | 10 (5 to 35) | 38 (31 to 39) |
| eyes in which a channel still moves in the last round | 0 of 8 | 0 of 8 | 0 of 8 | 0 of 8 | 0 of 8 |
| moved in the last five rounds: mean per eye | 0.0 | 0.0 | 0.1 | 0.0 | 0.8 |
| moves taken back by the bound, all rounds: mean per eye |  |  | 1675 | 1088 | 16671 |
| processor seconds of the closing of development: mean | 1.09 | 1.15 | 1.85 | 1.73 | 2.57 |

**Nearest row of 40 um and more: distance from the fovea (mm)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 1.29 | 0.84 | 0.81 | 1.29 | 1.29 | 1.02 |
| 6002 | 1.50 | 1.50 | 1.50 | 1.51 | 1.50 | 1.51 |
| 6003 | 1.87 | 1.58 | 1.66 | 1.87 | 1.87 | 1.86 |
| 6004 | 2.03 | 1.57 | 1.26 | 2.03 | 2.03 | 1.96 |
| 6005 | 1.49 | 0.99 | 1.01 | 1.49 | 1.49 | 1.27 |
| 6006 | 1.65 | 1.44 | 0.58 | 1.65 | 1.65 | 1.65 |
| 6007 | 1.07 | 0.70 | 0.68 | 1.07 | 1.07 | 0.91 |
| 6008 | 1.26 | 0.44 | 0.46 | 1.26 | 1.26 | 0.92 |
| **mean** | 1.52 | 1.13 | 0.99 | 1.52 | 1.52 | 1.39 |
| SD between eyes | 0.32 | 0.45 | 0.44 | 0.32 | 0.32 | 0.42 |
| **worst eye** (least) | 1.07 (eye 6007) | 0.44 (eye 6008) | 0.46 (eye 6008) | 1.07 (eye 6007) | 1.07 (eye 6007) | 0.91 (eye 6007) |
| **eyes with such a row within 0.6 mm** | 0 of 8 | 1 of 8 | 2 of 8 | 0 of 8 | 0 of 8 | 0 of 8 |
| **eyes with such a row within 0.85 mm** | 0 of 8 | 3 of 8 | 4 of 8 | 0 of 8 | 0 of 8 | 0 of 8 |
| **eyes in which it lies more than 0.05 mm nearer than in U** | 0 of 8 | 7 of 8 | 7 of 8 | 0 of 8 | 0 of 8 | 5 of 8 |

**Nearest row of 60 um and more: distance from the fovea (mm)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 3.00 | 2.75 | 3.02 | 3.00 | 3.00 | 3.00 |
| 6002 | 2.79 | 2.79 | 2.79 | 2.79 | 2.79 | 2.79 |
| 6003 | 2.88 | 2.88 | 2.88 | 2.88 | 2.88 | 2.88 |
| 6004 | 3.22 | 3.22 | 3.22 | 3.22 | 3.22 | 3.22 |
| 6005 | 2.13 | 2.13 | 2.13 | 2.13 | 2.13 | 2.13 |
| 6006 | 2.41 | 2.40 | 2.39 | 2.41 | 2.41 | 2.41 |
| 6007 | 2.52 | 2.66 | 2.55 | 2.52 | 2.52 | 2.52 |
| 6008 | 2.23 | 2.13 | 1.21 | 2.23 | 2.23 | 2.24 |
| **mean** | 2.65 | 2.62 | 2.52 | 2.65 | 2.65 | 2.65 |
| SD between eyes | 0.39 | 0.38 | 0.63 | 0.39 | 0.39 | 0.38 |
| **worst eye** (least) | 2.13 (eye 6005) | 2.13 (eye 6005) | 1.21 (eye 6008) | 2.13 (eye 6005) | 2.13 (eye 6005) | 2.13 (eye 6005) |
| **eyes with such a row within 0.85 mm** | 0 of 8 | 0 of 8 | 0 of 8 | 0 of 8 | 0 of 8 | 0 of 8 |
| **eyes with such a row within 1.5 mm** | 0 of 8 | 0 of 8 | 1 of 8 | 0 of 8 | 0 of 8 | 0 of 8 |
| **eyes in which it lies more than 0.05 mm nearer than in U** | 0 of 8 | 2 of 8 | 1 of 8 | 0 of 8 | 0 of 8 | 0 of 8 |

**Widest row within 0.8 mm of the fovea (um)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 30.3 | 33.9 | 39.5 | 30.3 | 30.3 | 31.9 |
| 6002 | 29.3 | 32.2 | 32.2 | 29.3 | 29.3 | 30.5 |
| 6003 | 25.0 | 30.8 | 27.7 | 25.0 | 25.0 | 26.3 |
| 6004 | 26.9 | 33.2 | 35.4 | 27.2 | 26.9 | 27.9 |
| 6005 | 28.8 | 35.5 | 35.5 | 28.8 | 28.8 | 30.9 |
| 6006 | 28.0 | 34.7 | 46.2 | 28.0 | 28.0 | 29.7 |
| 6007 | 38.0 | 41.2 | 46.9 | 38.0 | 38.0 | 38.9 |
| 6008 | 35.6 | 45.6 | 56.5 | 35.6 | 35.6 | 37.7 |
| **mean** | 30.2 | 35.9 | 40.0 | 30.3 | 30.2 | 31.7 |
| SD between eyes | 4.4 | 5.0 | 9.4 | 4.4 | 4.4 | 4.4 |
| **worst eye** (greatest) | 38.0 (eye 6007) | 45.6 (eye 6008) | 56.5 (eye 6008) | 38.0 (eye 6007) | 38.0 (eye 6007) | 38.9 (eye 6007) |
| **eyes with a row of 40 um and more within 0.8 mm** | 0 of 8 | 2 of 8 | 3 of 8 | 0 of 8 | 0 of 8 | 0 of 8 |
| **eyes in which it is more than 10 % wider than in U** | 0 of 8 | 6 of 8 | 7 of 8 | 0 of 8 | 0 of 8 | 0 of 8 |

**The package's anatomy card, nearest vessel over 40 um (DFD; target 0.2295, tolerance 0.0425, so two tolerances too near is below 0.1445)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 0.287 | 0.185 | 0.178 | 0.287 | 0.287 | 0.227 |
| 6002 | 0.320 | 0.320 | 0.319 | 0.321 | 0.320 | 0.320 |
| 6003 | 0.410 | 0.346 | 0.364 | 0.410 | 0.410 | 0.409 |
| 6004 | 0.383 | 0.295 | 0.236 | 0.383 | 0.383 | 0.370 |
| 6005 | 0.326 | 0.216 | 0.220 | 0.326 | 0.326 | 0.278 |
| 6006 | 0.365 | 0.317 | 0.124 | 0.364 | 0.364 | 0.364 |
| 6007 | 0.218 | 0.142 | 0.137 | 0.218 | 0.218 | 0.184 |
| 6008 | 0.259 | 0.087 | 0.090 | 0.259 | 0.259 | 0.188 |
| **mean** | 0.321 | 0.238 | 0.208 | 0.321 | 0.321 | 0.293 |
| SD between eyes | 0.065 | 0.095 | 0.096 | 0.065 | 0.065 | 0.087 |
| **worst eye** (least) | 0.218 (eye 6007) | 0.087 (eye 6008) | 0.090 (eye 6008) | 0.218 (eye 6007) | 0.218 (eye 6007) | 0.184 (eye 6007) |
| **eyes more than two tolerances too near** | 0 of 8 | 2 of 8 | 3 of 8 | 0 of 8 | 0 of 8 | 0 of 8 |
| **eyes more than one tolerance too near** | 0 of 8 | 3 of 8 | 4 of 8 | 0 of 8 | 0 of 8 | 1 of 8 |

**The package's anatomy card, nearest vessel over 60 um (DFD; target 0.3461, tolerance 0.0658, so two tolerances too near is below 0.2146)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 0.673 | 0.618 | 0.677 | 0.673 | 0.673 | 0.673 |
| 6002 | 0.594 | 0.594 | 0.594 | 0.594 | 0.594 | 0.594 |
| 6003 | 0.633 | 0.633 | 0.633 | 0.633 | 0.633 | 0.633 |
| 6004 | 0.607 | 0.607 | 0.607 | 0.607 | 0.607 | 0.607 |
| 6005 | 0.467 | 0.467 | 0.467 | 0.467 | 0.467 | 0.467 |
| 6006 | 0.530 | 0.529 | 0.529 | 0.530 | 0.530 | 0.530 |
| 6007 | 0.516 | 0.546 | 0.523 | 0.516 | 0.516 | 0.516 |
| 6008 | 0.462 | 0.441 | 0.248 | 0.462 | 0.462 | 0.463 |
| **mean** | 0.560 | 0.554 | 0.535 | 0.560 | 0.560 | 0.560 |
| SD between eyes | 0.078 | 0.072 | 0.134 | 0.078 | 0.078 | 0.078 |
| **worst eye** (least) | 0.462 (eye 6008) | 0.441 (eye 6008) | 0.248 (eye 6008) | 0.462 (eye 6008) | 0.462 (eye 6008) | 0.463 (eye 6008) |
| **eyes more than two tolerances too near** | 0 of 8 | 0 of 8 | 0 of 8 | 0 of 8 | 0 of 8 | 0 of 8 |

**Held vessels under S studied stage**: the channels of 0.485 mm2 and more of the unchanged eye within 2.4 mm of the fovea, both systems, one by one in the variant

| eye | such channels in U | keep their parent | flow within 1 % | flow within 10 % | fall below 0.485 mm2 | fall below 0.07 mm2 (no row any more) | channels that become 0.485 mm2 and were not |
|---|---|---|---|---|---|---|---|
| 6001 | 370 | 370 | 4 (1 %) | 35 (9 %) | 105 (28.4 %) | 34 (9.2 %) | 60 |
| 6002 | 333 | 333 | 10 (3 %) | 67 (20 %) | 77 (23.1 %) | 18 (5.4 %) | 50 |
| 6003 | 324 | 324 | 16 (5 %) | 71 (22 %) | 63 (19.4 %) | 16 (4.9 %) | 53 |
| 6004 | 332 | 332 | 6 (2 %) | 41 (12 %) | 105 (31.6 %) | 25 (7.5 %) | 71 |
| 6005 | 369 | 369 | 14 (4 %) | 95 (26 %) | 63 (17.1 %) | 12 (3.3 %) | 72 |
| 6006 | 385 | 385 | 19 (5 %) | 70 (18 %) | 91 (23.6 %) | 27 (7.0 %) | 50 |
| 6007 | 378 | 378 | 6 (2 %) | 47 (12 %) | 91 (24.1 %) | 22 (5.8 %) | 58 |
| 6008 | 339 | 339 | 6 (2 %) | 51 (15 %) | 69 (20.4 %) | 17 (5.0 %) | 43 |
| **all eyes** | 2830 | 2830 (100.00 %) | 81 (2.9 %) | 477 (16.9 %) | 664 (23.5 %) | 171 (6.0 %) | 457 |
| **worst eye** (largest share without a row) | | | | | | 9.2 % (eye 6001) | |

**Held vessels under S0 studied stage, template 0**: the channels of 0.485 mm2 and more of the unchanged eye within 2.4 mm of the fovea, both systems, one by one in the variant

| eye | such channels in U | keep their parent | flow within 1 % | flow within 10 % | fall below 0.485 mm2 | fall below 0.07 mm2 (no row any more) | channels that become 0.485 mm2 and were not |
|---|---|---|---|---|---|---|---|
| 6001 | 370 | 370 | 6 (2 %) | 56 (15 %) | 98 (26.5 %) | 23 (6.2 %) | 75 |
| 6002 | 333 | 333 | 3 (1 %) | 55 (17 %) | 63 (18.9 %) | 10 (3.0 %) | 54 |
| 6003 | 324 | 324 | 18 (6 %) | 83 (26 %) | 53 (16.4 %) | 12 (3.7 %) | 67 |
| 6004 | 332 | 332 | 6 (2 %) | 51 (15 %) | 72 (21.7 %) | 17 (5.1 %) | 61 |
| 6005 | 369 | 369 | 20 (5 %) | 93 (25 %) | 52 (14.1 %) | 10 (2.7 %) | 75 |
| 6006 | 385 | 385 | 12 (3 %) | 78 (20 %) | 115 (29.9 %) | 23 (6.0 %) | 82 |
| 6007 | 378 | 378 | 11 (3 %) | 98 (26 %) | 79 (20.9 %) | 13 (3.4 %) | 57 |
| 6008 | 339 | 339 | 6 (2 %) | 52 (15 %) | 80 (23.6 %) | 21 (6.2 %) | 78 |
| **all eyes** | 2830 | 2830 (100.00 %) | 82 (2.9 %) | 566 (20.0 %) | 612 (21.6 %) | 129 (4.6 %) | 549 |
| **worst eye** (largest share without a row) | | | | | | 6.2 % (eye 6001) | |

**Held vessels under B- bounded, template -1**: the channels of 0.485 mm2 and more of the unchanged eye within 2.4 mm of the fovea, both systems, one by one in the variant

| eye | such channels in U | keep their parent | flow within 1 % | flow within 10 % | fall below 0.485 mm2 | fall below 0.07 mm2 (no row any more) | channels that become 0.485 mm2 and were not |
|---|---|---|---|---|---|---|---|
| 6001 | 370 | 370 | 370 (100 %) | 370 (100 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6002 | 333 | 333 | 333 (100 %) | 333 (100 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6003 | 324 | 324 | 324 (100 %) | 324 (100 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6004 | 332 | 332 | 332 (100 %) | 332 (100 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6005 | 369 | 369 | 369 (100 %) | 369 (100 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6006 | 385 | 385 | 385 (100 %) | 385 (100 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6007 | 378 | 378 | 378 (100 %) | 378 (100 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6008 | 339 | 339 | 339 (100 %) | 339 (100 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| **all eyes** | 2830 | 2830 (100.00 %) | 2830 (100.0 %) | 2830 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| **worst eye** (largest share without a row) | | | | | | 0.0 % (eye 6001) | |

**Held vessels under B0 bounded, template 0**: the channels of 0.485 mm2 and more of the unchanged eye within 2.4 mm of the fovea, both systems, one by one in the variant

| eye | such channels in U | keep their parent | flow within 1 % | flow within 10 % | fall below 0.485 mm2 | fall below 0.07 mm2 (no row any more) | channels that become 0.485 mm2 and were not |
|---|---|---|---|---|---|---|---|
| 6001 | 370 | 370 | 370 (100 %) | 370 (100 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6002 | 333 | 333 | 333 (100 %) | 333 (100 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6003 | 324 | 324 | 324 (100 %) | 324 (100 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6004 | 332 | 332 | 332 (100 %) | 332 (100 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6005 | 369 | 369 | 369 (100 %) | 369 (100 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6006 | 385 | 385 | 385 (100 %) | 385 (100 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6007 | 378 | 378 | 378 (100 %) | 378 (100 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6008 | 339 | 339 | 339 (100 %) | 339 (100 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| **all eyes** | 2830 | 2830 (100.00 %) | 2830 (100.0 %) | 2830 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| **worst eye** (largest share without a row) | | | | | | 0.0 % (eye 6001) | |

**Held vessels under B* bounded with a slack of 0.3**: the channels of 0.485 mm2 and more of the unchanged eye within 2.4 mm of the fovea, both systems, one by one in the variant

| eye | such channels in U | keep their parent | flow within 1 % | flow within 10 % | fall below 0.485 mm2 | fall below 0.07 mm2 (no row any more) | channels that become 0.485 mm2 and were not |
|---|---|---|---|---|---|---|---|
| 6001 | 370 | 370 | 48 (13 %) | 165 (45 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6002 | 333 | 333 | 42 (13 %) | 176 (53 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6003 | 324 | 324 | 47 (15 %) | 187 (58 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6004 | 332 | 332 | 39 (12 %) | 162 (49 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6005 | 369 | 369 | 53 (14 %) | 179 (49 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6006 | 385 | 385 | 60 (16 %) | 189 (49 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6007 | 378 | 378 | 34 (9 %) | 172 (46 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| 6008 | 339 | 339 | 26 (8 %) | 129 (38 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| **all eyes** | 2830 | 2830 (100.00 %) | 349 (12.3 %) | 1359 (48.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 |
| **worst eye** (largest share without a row) | | | | | | 0.0 % (eye 6001) | |

**Largest relative change of the flow of a channel of 0.485 mm2 and more of the unchanged eye, anywhere in the eye**

| eye | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|
| 6001 | 3.8e+00 | 3.4e+00 | 4.4e-16 | 4.4e-16 | 3.0e-01 |
| 6002 | 1.7e+00 | 1.3e+00 | 4.4e-16 | 4.4e-16 | 3.0e-01 |
| 6003 | 2.3e+00 | 1.8e+00 | 4.4e-16 | 3.3e-16 | 3.0e-01 |
| 6004 | 2.3e+00 | 3.5e+00 | 4.4e-16 | 3.3e-16 | 3.0e-01 |
| 6005 | 2.1e+00 | 2.1e+00 | 4.4e-16 | 4.4e-16 | 3.0e-01 |
| 6006 | 1.9e+00 | 8.8e+00 | 4.4e-16 | 4.4e-16 | 3.0e-01 |
| 6007 | 2.1e+00 | 1.7e+00 | 3.3e-16 | 3.3e-16 | 3.0e-01 |
| 6008 | 3.3e+00 | 5.6e+00 | 3.3e-16 | 4.4e-16 | 3.0e-01 |
| **mean** | 2.4e+00 | 3.5e+00 | 4.2e-16 | 4.0e-16 | 3.0e-01 |
| SD between eyes | 7.3e-01 | 2.5e+00 | 5.1e-17 | 5.7e-17 | 1.7e-03 |
| **worst eye** (greatest) | 3.8e+00 (eye 6001) | 8.8e+00 (eye 6006) | 4.4e-16 (eye 6006) | 4.4e-16 (eye 6008) | 3.0e-01 (eye 6007) |

**Rows under 15 um between 0.8 and 1.5 mm: share of their length within 30 degrees of the radius (no direction: 0.33)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 0.51 | 0.13 | 0.39 | 0.44 | 0.53 | 0.25 |
| 6002 | 0.50 | 0.12 | 0.26 | 0.41 | 0.44 | 0.34 |
| 6003 | 0.48 | 0.09 | 0.20 | 0.51 | 0.50 | 0.36 |
| 6004 | 0.48 | 0.07 | 0.24 | 0.43 | 0.47 | 0.30 |
| 6005 | 0.49 | 0.10 | 0.28 | 0.38 | 0.42 | 0.24 |
| 6006 | 0.42 | 0.05 | 0.23 | 0.40 | 0.44 | 0.29 |
| 6007 | 0.51 | 0.14 | 0.27 | 0.46 | 0.47 | 0.32 |
| 6008 | 0.45 | 0.10 | 0.23 | 0.39 | 0.40 | 0.20 |
| **mean** | 0.48 | 0.10 | 0.26 | 0.43 | 0.46 | 0.29 |
| SD between eyes | 0.03 | 0.03 | 0.06 | 0.04 | 0.04 | 0.06 |
| **worst eye** (greatest) | 0.51 (eye 6001) | 0.14 (eye 6007) | 0.39 (eye 6001) | 0.51 (eye 6003) | 0.53 (eye 6001) | 0.36 (eye 6003) |

**Rows under 15 um between 0.8 and 1.5 mm: share of their length more than 60 degrees off the radius (no direction: 0.33)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 0.15 | 0.60 | 0.35 | 0.19 | 0.13 | 0.37 |
| 6002 | 0.17 | 0.67 | 0.43 | 0.23 | 0.18 | 0.34 |
| 6003 | 0.20 | 0.72 | 0.51 | 0.15 | 0.19 | 0.35 |
| 6004 | 0.18 | 0.63 | 0.46 | 0.23 | 0.22 | 0.42 |
| 6005 | 0.16 | 0.64 | 0.35 | 0.20 | 0.21 | 0.39 |
| 6006 | 0.20 | 0.71 | 0.40 | 0.25 | 0.23 | 0.44 |
| 6007 | 0.12 | 0.57 | 0.34 | 0.21 | 0.19 | 0.42 |
| 6008 | 0.18 | 0.66 | 0.38 | 0.29 | 0.24 | 0.47 |
| **mean** | 0.17 | 0.65 | 0.40 | 0.22 | 0.20 | 0.40 |
| SD between eyes | 0.03 | 0.05 | 0.06 | 0.04 | 0.04 | 0.05 |
| **worst eye** (greatest) | 0.20 (eye 6006) | 0.72 (eye 6003) | 0.51 (eye 6003) | 0.29 (eye 6008) | 0.24 (eye 6008) | 0.47 (eye 6008) |
| **eyes above 0.50** | 0 of 8 | 8 of 8 | 1 of 8 | 0 of 8 | 0 of 8 | 0 of 8 |

**Drawn length per area between 0.8 and 1.5 mm (mm/mm2)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 8.21 | 7.30 | 6.67 | 7.65 | 7.88 | 7.02 |
| 6002 | 7.96 | 6.62 | 6.30 | 7.45 | 7.59 | 6.69 |
| 6003 | 7.91 | 6.68 | 6.34 | 7.44 | 7.51 | 6.99 |
| 6004 | 8.15 | 7.04 | 6.65 | 7.77 | 7.93 | 7.44 |
| 6005 | 8.49 | 7.13 | 6.66 | 8.10 | 7.99 | 7.25 |
| 6006 | 7.79 | 6.69 | 6.41 | 7.34 | 7.42 | 7.17 |
| 6007 | 7.57 | 6.67 | 6.65 | 7.14 | 7.24 | 6.67 |
| 6008 | 7.98 | 6.66 | 6.73 | 7.24 | 7.29 | 7.35 |
| **mean** | 8.01 | 6.85 | 6.55 | 7.52 | 7.61 | 7.07 |
| SD between eyes | 0.28 | 0.27 | 0.17 | 0.31 | 0.29 | 0.29 |
| **worst eye** (least) | 7.57 (eye 6007) | 6.62 (eye 6002) | 6.30 (eye 6002) | 7.14 (eye 6007) | 7.24 (eye 6007) | 6.67 (eye 6007) |
| **eyes more than 5 % below the unchanged eye** | 0 of 8 | 8 of 8 | 8 of 8 | 6 of 8 | 3 of 8 | 8 of 8 |
| **eyes more than 10 % below** | 0 of 8 | 8 of 8 | 8 of 8 | 0 of 8 | 0 of 8 | 5 of 8 |

**Drawn length per area between 1.5 and 2 mm (mm/mm2)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 8.96 | 6.60 | 5.83 | 8.67 | 8.66 | 7.28 |
| 6002 | 7.70 | 6.13 | 5.81 | 7.42 | 7.42 | 6.61 |
| 6003 | 7.83 | 6.32 | 6.12 | 7.36 | 7.43 | 6.72 |
| 6004 | 7.58 | 6.37 | 5.80 | 7.46 | 7.41 | 6.50 |
| 6005 | 8.30 | 6.85 | 6.36 | 8.22 | 8.29 | 6.99 |
| 6006 | 8.57 | 6.00 | 5.96 | 8.19 | 8.19 | 6.55 |
| 6007 | 8.88 | 6.49 | 6.02 | 8.47 | 8.56 | 7.38 |
| 6008 | 7.64 | 6.10 | 5.36 | 7.56 | 7.53 | 6.35 |
| **mean** | 8.18 | 6.36 | 5.91 | 7.92 | 7.94 | 6.80 |
| SD between eyes | 0.57 | 0.28 | 0.29 | 0.52 | 0.54 | 0.38 |
| **worst eye** (least) | 7.58 (eye 6004) | 6.00 (eye 6006) | 5.36 (eye 6008) | 7.36 (eye 6003) | 7.41 (eye 6004) | 6.35 (eye 6008) |
| **eyes more than 5 % below the unchanged eye** | 0 of 8 | 8 of 8 | 8 of 8 | 1 of 8 | 1 of 8 | 8 of 8 |
| **eyes more than 10 % below** | 0 of 8 | 8 of 8 | 8 of 8 | 0 of 8 | 0 of 8 | 8 of 8 |

**Tissue farther than 150 um from any drawn vessel, 0.8 to 1.5 mm (% of the tissue outside the planned zone)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 0.21 | 1.06 | 2.46 | 0.32 | 0.24 | 0.81 |
| 6002 | 1.04 | 3.45 | 1.79 | 0.84 | 0.84 | 1.61 |
| 6003 | 1.01 | 3.20 | 4.10 | 1.29 | 1.39 | 2.33 |
| 6004 | 0.93 | 3.87 | 2.49 | 1.35 | 1.20 | 1.30 |
| 6005 | 0.40 | 3.91 | 3.58 | 0.54 | 0.40 | 0.78 |
| 6006 | 1.20 | 3.15 | 4.95 | 2.10 | 1.86 | 2.34 |
| 6007 | 0.59 | 2.72 | 2.30 | 0.83 | 0.47 | 0.77 |
| 6008 | 0.85 | 2.52 | 2.71 | 1.01 | 1.04 | 1.22 |
| **mean** | 0.78 | 2.98 | 3.05 | 1.03 | 0.93 | 1.39 |
| SD between eyes | 0.34 | 0.92 | 1.06 | 0.55 | 0.55 | 0.65 |
| **worst eye** (greatest) | 1.20 (eye 6006) | 3.91 (eye 6005) | 4.95 (eye 6006) | 2.10 (eye 6006) | 1.86 (eye 6006) | 2.34 (eye 6006) |
| **eyes above 3 %** | 0 of 8 | 5 of 8 | 3 of 8 | 0 of 8 | 0 of 8 | 0 of 8 |

**Tissue farther than 150 um from any drawn vessel, 1.5 to 2 mm (%)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 1.45 | 4.01 | 2.73 | 0.87 | 0.99 | 2.56 |
| 6002 | 0.71 | 3.36 | 4.71 | 0.95 | 0.89 | 0.93 |
| 6003 | 1.08 | 4.33 | 4.97 | 0.95 | 1.43 | 2.07 |
| 6004 | 0.50 | 2.97 | 3.51 | 0.53 | 0.48 | 1.77 |
| 6005 | 1.52 | 3.07 | 3.55 | 1.56 | 1.45 | 2.76 |
| 6006 | 0.28 | 3.98 | 3.63 | 0.79 | 0.55 | 2.55 |
| 6007 | 0.97 | 4.73 | 4.24 | 1.03 | 1.03 | 2.89 |
| 6008 | 1.77 | 6.23 | 5.58 | 1.56 | 1.48 | 4.12 |
| **mean** | 1.04 | 4.08 | 4.11 | 1.03 | 1.04 | 2.46 |
| SD between eyes | 0.52 | 1.06 | 0.93 | 0.36 | 0.40 | 0.93 |
| **worst eye** (greatest) | 1.77 (eye 6008) | 6.23 (eye 6008) | 5.58 (eye 6008) | 1.56 (eye 6008) | 1.48 (eye 6008) | 4.12 (eye 6008) |
| **eyes above 3 %** | 0 of 8 | 7 of 8 | 7 of 8 | 0 of 8 | 0 of 8 | 1 of 8 |

**Vessels of 20 um and more that run into the 3 mm field (described: 14 to 18)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 25 | 17 | 15 | 26 | 27 | 25 |
| 6002 | 22 | 18 | 19 | 22 | 24 | 23 |
| 6003 | 18 | 17 | 20 | 19 | 18 | 20 |
| 6004 | 22 | 16 | 18 | 26 | 23 | 23 |
| 6005 | 25 | 18 | 18 | 28 | 28 | 23 |
| 6006 | 25 | 18 | 19 | 26 | 26 | 26 |
| 6007 | 24 | 18 | 18 | 24 | 24 | 25 |
| 6008 | 26 | 20 | 19 | 28 | 28 | 27 |
| **mean** | 23 | 18 | 18 | 25 | 25 | 24 |
| SD between eyes | 3 | 1 | 1 | 3 | 3 | 2 |
| **worst eye** (greatest) | 26 (eye 6008) | 20 (eye 6008) | 20 (eye 6003) | 28 (eye 6008) | 28 (eye 6008) | 27 (eye 6008) |
| **eyes within 14 to 18** | 1 of 8 | 7 of 8 | 4 of 8 | 0 of 8 | 1 of 8 | 0 of 8 |
| **eyes with fewer than in U** | 0 of 8 | 8 of 8 | 7 of 8 | 0 of 8 | 0 of 8 | 1 of 8 |

**Side branches per mm of a supplying vessel (about 8 by one reading of Yu 2010)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 3.20 | 5.68 | 4.61 | 2.67 | 2.71 | 3.16 |
| 6002 | 3.01 | 4.56 | 3.42 | 2.63 | 2.90 | 2.93 |
| 6003 | 3.20 | 5.26 | 4.46 | 2.82 | 2.93 | 3.41 |
| 6004 | 2.74 | 5.55 | 4.59 | 2.51 | 2.42 | 3.01 |
| 6005 | 3.17 | 4.93 | 4.54 | 2.74 | 2.70 | 3.34 |
| 6006 | 2.79 | 5.66 | 4.75 | 2.44 | 2.51 | 3.47 |
| 6007 | 2.35 | 4.99 | 4.12 | 2.36 | 2.32 | 2.98 |
| 6008 | 2.55 | 3.72 | 3.53 | 1.87 | 2.19 | 2.40 |
| **mean** | 2.88 | 5.04 | 4.25 | 2.51 | 2.59 | 3.09 |
| SD between eyes | 0.32 | 0.67 | 0.51 | 0.30 | 0.27 | 0.35 |
| **worst eye** (least) | 2.35 (eye 6007) | 3.72 (eye 6008) | 3.42 (eye 6002) | 1.87 (eye 6008) | 2.19 (eye 6008) | 2.40 (eye 6008) |
| **eyes with more than in U** | 0 of 8 | 8 of 8 | 8 of 8 | 1 of 8 | 0 of 8 | 5 of 8 |

**Rows across the circle of 0.8 mm, all**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 31 | 21 | 25 | 33 | 31 | 28 |
| 6002 | 34 | 22 | 30 | 24 | 33 | 26 |
| 6003 | 29 | 22 | 24 | 28 | 28 | 29 |
| 6004 | 30 | 16 | 26 | 26 | 29 | 24 |
| 6005 | 34 | 24 | 28 | 31 | 33 | 30 |
| 6006 | 31 | 22 | 22 | 25 | 27 | 25 |
| 6007 | 32 | 16 | 25 | 29 | 32 | 26 |
| 6008 | 31 | 22 | 30 | 23 | 26 | 23 |
| **mean** | 32 | 21 | 26 | 27 | 30 | 26 |
| SD between eyes | 2 | 3 | 3 | 4 | 3 | 2 |
| **worst eye** (greatest) | 34 (eye 6005) | 24 (eye 6005) | 30 (eye 6008) | 33 (eye 6001) | 33 (eye 6005) | 30 (eye 6005) |
| **eyes with fewer than in U** | 0 of 8 | 8 of 8 | 8 of 8 | 7 of 8 | 6 of 8 | 7 of 8 |
| **eyes with at least a fifth fewer than in U** | 0 of 8 | 8 of 8 | 2 of 8 | 2 of 8 | 0 of 8 | 3 of 8 |

**Rows of 15 um and more across the circle of 0.8 mm (vessels that stand out in real pictures: 8.9 to 10.1)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 10 | 13 | 15 | 15 | 13 | 15 |
| 6002 | 9 | 10 | 13 | 11 | 9 | 10 |
| 6003 | 10 | 9 | 9 | 11 | 12 | 11 |
| 6004 | 8 | 12 | 13 | 11 | 10 | 12 |
| 6005 | 15 | 16 | 19 | 17 | 17 | 15 |
| 6006 | 12 | 11 | 14 | 14 | 14 | 13 |
| 6007 | 16 | 11 | 15 | 14 | 16 | 13 |
| 6008 | 13 | 17 | 14 | 13 | 11 | 14 |
| **mean** | 12 | 12 | 14 | 13 | 13 | 13 |
| SD between eyes | 3 | 3 | 3 | 2 | 3 | 2 |
| **worst eye** (greatest) | 16 (eye 6007) | 17 (eye 6008) | 19 (eye 6005) | 17 (eye 6005) | 17 (eye 6005) | 15 (eye 6005) |
| **eyes with fewer than in U** | 0 of 8 | 3 of 8 | 2 of 8 | 1 of 8 | 1 of 8 | 1 of 8 |

**Rows across the circle of 1.0 mm, all**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 37 | 27 | 27 | 33 | 36 | 26 |
| 6002 | 33 | 19 | 24 | 32 | 33 | 29 |
| 6003 | 35 | 17 | 22 | 36 | 35 | 30 |
| 6004 | 39 | 27 | 31 | 38 | 35 | 31 |
| 6005 | 40 | 27 | 34 | 37 | 38 | 35 |
| 6006 | 39 | 21 | 28 | 37 | 38 | 35 |
| 6007 | 36 | 29 | 35 | 34 | 36 | 36 |
| 6008 | 41 | 24 | 32 | 36 | 36 | 32 |
| **mean** | 38 | 24 | 29 | 35 | 36 | 32 |
| SD between eyes | 3 | 4 | 5 | 2 | 2 | 3 |
| **worst eye** (greatest) | 41 (eye 6008) | 29 (eye 6007) | 35 (eye 6007) | 38 (eye 6004) | 38 (eye 6006) | 36 (eye 6007) |
| **eyes with fewer than in U** | 0 of 8 | 8 of 8 | 8 of 8 | 7 of 8 | 5 of 8 | 7 of 8 |
| **eyes with at least a fifth fewer than in U** | 0 of 8 | 7 of 8 | 6 of 8 | 0 of 8 | 0 of 8 | 3 of 8 |

**Rows of 15 um and more across the circle of 1.0 mm (vessels that stand out in real pictures: 11.9 to 12.6)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 19 | 14 | 14 | 20 | 19 | 19 |
| 6002 | 17 | 13 | 17 | 17 | 17 | 16 |
| 6003 | 22 | 13 | 16 | 21 | 21 | 21 |
| 6004 | 18 | 13 | 16 | 21 | 20 | 19 |
| 6005 | 25 | 16 | 20 | 23 | 25 | 24 |
| 6006 | 22 | 16 | 15 | 21 | 22 | 16 |
| 6007 | 18 | 14 | 18 | 17 | 17 | 18 |
| 6008 | 27 | 15 | 20 | 28 | 27 | 24 |
| **mean** | 21 | 14 | 17 | 21 | 21 | 20 |
| SD between eyes | 4 | 1 | 2 | 4 | 4 | 3 |
| **worst eye** (greatest) | 27 (eye 6008) | 16 (eye 6006) | 20 (eye 6008) | 28 (eye 6008) | 27 (eye 6008) | 24 (eye 6008) |
| **eyes with fewer than in U** | 0 of 8 | 8 of 8 | 6 of 8 | 4 of 8 | 2 of 8 | 5 of 8 |

**Rows across the circle of 1.2 mm, all**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 52 | 32 | 35 | 47 | 47 | 43 |
| 6002 | 50 | 25 | 34 | 45 | 47 | 35 |
| 6003 | 47 | 30 | 37 | 45 | 44 | 42 |
| 6004 | 45 | 29 | 26 | 42 | 43 | 38 |
| 6005 | 53 | 26 | 31 | 51 | 50 | 40 |
| 6006 | 48 | 32 | 40 | 45 | 44 | 35 |
| 6007 | 42 | 27 | 34 | 40 | 40 | 32 |
| 6008 | 47 | 27 | 36 | 44 | 46 | 36 |
| **mean** | 48 | 28 | 34 | 45 | 45 | 38 |
| SD between eyes | 4 | 3 | 4 | 3 | 3 | 4 |
| **worst eye** (greatest) | 53 (eye 6005) | 32 (eye 6006) | 40 (eye 6006) | 51 (eye 6005) | 50 (eye 6005) | 43 (eye 6001) |
| **eyes with fewer than in U** | 0 of 8 | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 |
| **eyes with at least a fifth fewer than in U** | 0 of 8 | 8 of 8 | 6 of 8 | 0 of 8 | 0 of 8 | 5 of 8 |

**Rows of 15 um and more across the circle of 1.2 mm (vessels that stand out in real pictures: 13.7 to 15.5)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 26 | 16 | 19 | 29 | 28 | 27 |
| 6002 | 25 | 19 | 22 | 27 | 25 | 24 |
| 6003 | 25 | 16 | 20 | 23 | 25 | 24 |
| 6004 | 22 | 15 | 18 | 24 | 23 | 22 |
| 6005 | 27 | 18 | 17 | 31 | 31 | 22 |
| 6006 | 28 | 17 | 19 | 27 | 27 | 24 |
| 6007 | 22 | 15 | 18 | 23 | 23 | 20 |
| 6008 | 28 | 20 | 25 | 30 | 29 | 26 |
| **mean** | 25 | 17 | 20 | 27 | 26 | 24 |
| SD between eyes | 2 | 2 | 3 | 3 | 3 | 2 |
| **worst eye** (greatest) | 28 (eye 6008) | 20 (eye 6008) | 25 (eye 6008) | 31 (eye 6005) | 31 (eye 6005) | 27 (eye 6001) |
| **eyes with fewer than in U** | 0 of 8 | 8 of 8 | 8 of 8 | 2 of 8 | 1 of 8 | 6 of 8 |

**Straight rows aimed at the fovea on the circle of 1.2 mm (spokes of real pictures, by another counter: 4.0)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 13 | 7 | 10 | 13 | 12 | 11 |
| 6002 | 17 | 6 | 10 | 15 | 16 | 11 |
| 6003 | 11 | 6 | 9 | 11 | 11 | 7 |
| 6004 | 13 | 8 | 9 | 14 | 15 | 13 |
| 6005 | 14 | 6 | 5 | 13 | 13 | 10 |
| 6006 | 17 | 7 | 8 | 15 | 17 | 11 |
| 6007 | 17 | 7 | 13 | 14 | 15 | 14 |
| 6008 | 17 | 10 | 11 | 16 | 16 | 12 |
| **mean** | 15 | 7 | 9 | 14 | 14 | 11 |
| SD between eyes | 2 | 1 | 2 | 2 | 2 | 2 |
| **worst eye** (greatest) | 17 (eye 6008) | 10 (eye 6008) | 13 (eye 6007) | 16 (eye 6008) | 17 (eye 6006) | 14 (eye 6007) |
| **eyes with fewer than in U** | 0 of 8 | 8 of 8 | 8 of 8 | 5 of 8 | 5 of 8 | 7 of 8 |
| **eyes with at most two thirds of U** | 0 of 8 | 8 of 8 | 4 of 8 | 0 of 8 | 0 of 8 | 3 of 8 |

**How crooked thin rows are: rows under 15 um on the circles of 0.6 to 1.2 mm, median distance from a straight line over 200 um (um rms)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 4.78 | 5.28 | 5.30 | 4.82 | 5.42 | 5.67 |
| 6002 | 4.91 | 5.13 | 6.32 | 4.26 | 5.23 | 4.17 |
| 6003 | 4.11 | 5.76 | 6.35 | 4.08 | 3.81 | 4.41 |
| 6004 | 4.94 | 6.13 | 6.26 | 5.62 | 4.87 | 4.40 |
| 6005 | 4.29 | 6.36 | 4.23 | 5.01 | 3.92 | 2.86 |
| 6006 | 4.18 | 5.90 | 5.48 | 4.63 | 4.33 | 4.30 |
| 6007 | 3.74 | 5.87 | 5.05 | 5.05 | 3.20 | 4.94 |
| 6008 | 4.95 | 2.84 | 5.28 | 3.95 | 4.02 | 2.90 |
| **mean** | 4.49 | 5.41 | 5.53 | 4.68 | 4.35 | 4.20 |
| SD between eyes | 0.47 | 1.11 | 0.75 | 0.56 | 0.77 | 0.95 |
| **worst eye** (least) | 3.74 (eye 6007) | 2.84 (eye 6008) | 4.23 (eye 6005) | 3.95 (eye 6008) | 3.20 (eye 6007) | 2.86 (eye 6005) |

**The same for rows of 15 to 20 um (real lines that look 20 to 26 um wide: 4.4 to 5.7)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 3.86 | 3.89 | 4.82 | 3.36 | 3.64 | 3.59 |
| 6002 | 3.32 | 5.30 | 3.71 | 3.08 | 2.99 | 3.03 |
| 6003 | 3.49 | 6.36 | 2.87 | 2.37 | 3.19 | 2.41 |
| 6004 | 5.04 | 5.35 | 3.83 | 4.67 | 4.62 | 4.31 |
| 6005 | 4.57 | 6.70 | 5.90 | 3.39 | 3.81 | 4.48 |
| 6006 | 3.88 | 4.08 | 3.32 | 3.34 | 4.13 | 5.22 |
| 6007 | 2.54 | 4.73 | 2.70 | 2.64 | 2.54 | 2.57 |
| 6008 | 3.67 | 5.52 | 3.64 | 3.03 | 3.43 | 1.92 |
| **mean** | 3.80 | 5.24 | 3.85 | 3.24 | 3.54 | 3.44 |
| SD between eyes | 0.76 | 0.99 | 1.05 | 0.68 | 0.66 | 1.15 |
| **worst eye** (least) | 2.54 (eye 6007) | 3.89 (eye 6001) | 2.70 (eye 6007) | 2.37 (eye 6003) | 2.54 (eye 6007) | 1.92 (eye 6008) |

**Rows of the node table beyond the reach under S studied stage**: rows of tissue sites that both tables have, against the unchanged eye

| eye | 2.4 to 4 mm: rows | moved over 1 um | over 10 um | largest move (um) | lumen off by over 1 % | largest lumen change | rows only in U / only in the variant | beyond 4 mm: rows | moved over 1 um | over 10 um | largest move (um) | lumen off by over 1 % | largest lumen change | rows only in U / only in the variant | farthest row that moves over 1 um / over 10 um (mm from the fovea) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6001 | 1291 | 483 | 70 | 61.5 | 343 | 130.8 % | 16 / 14 | 9888 | 59 | 0 | 4.7 | 27 | 8.81 % | 0 / 0 | 4.84 / 2.96 |
| 6002 | 1182 | 377 | 68 | 63.2 | 255 | 144.5 % | 18 / 4 | 9859 | 29 | 0 | 8.4 | 21 | 12.75 % | 0 / 0 | 4.64 / 3.35 |
| 6003 | 1204 | 377 | 96 | 66.3 | 218 | 148.4 % | 19 / 14 | 10127 | 39 | 0 | 4.2 | 15 | 9.51 % | 0 / 0 | 4.97 / 3.36 |
| 6004 | 1188 | 445 | 81 | 62.8 | 337 | 58.4 % | 23 / 8 | 9768 | 140 | 0 | 9.9 | 72 | 11.26 % | 0 / 0 | 5.62 / 3.88 |
| 6005 | 1332 | 391 | 76 | 81.3 | 269 | 79.9 % | 17 / 5 | 10120 | 133 | 1 | 11.1 | 42 | 11.01 % | 0 / 0 | 5.40 / 4.25 |
| 6006 | 1233 | 398 | 87 | 86.7 | 262 | 79.9 % | 18 / 8 | 9833 | 31 | 0 | 2.9 | 4 | 7.67 % | 0 / 0 | 4.53 / 3.46 |
| 6007 | 1180 | 385 | 54 | 76.4 | 264 | 98.7 % | 17 / 10 | 9975 | 47 | 0 | 4.5 | 16 | 4.33 % | 0 / 0 | 4.82 / 3.12 |
| 6008 | 1186 | 425 | 73 | 122.0 | 265 | 96.4 % | 15 / 10 | 9958 | 66 | 0 | 5.4 | 25 | 5.96 % | 0 / 0 | 5.85 / 3.40 |
| **all eyes** | | | eyes with a row that moves over 10 um: 8 of 8 | worst 122.0 | | | | | eyes with a row that moves over 1 um: 8 of 8 | over 10 um: 1 of 8 | worst 11.1 | | | | farthest 5.85 / 4.25 |

**Rows of the node table beyond the reach under S0 studied stage, template 0**: rows of tissue sites that both tables have, against the unchanged eye

| eye | 2.4 to 4 mm: rows | moved over 1 um | over 10 um | largest move (um) | lumen off by over 1 % | largest lumen change | rows only in U / only in the variant | beyond 4 mm: rows | moved over 1 um | over 10 um | largest move (um) | lumen off by over 1 % | largest lumen change | rows only in U / only in the variant | farthest row that moves over 1 um / over 10 um (mm from the fovea) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6001 | 1291 | 451 | 65 | 60.3 | 313 | 130.8 % | 16 / 15 | 9888 | 30 | 0 | 3.4 | 24 | 8.30 % | 0 / 0 | 4.84 / 2.92 |
| 6002 | 1185 | 372 | 64 | 44.8 | 267 | 151.2 % | 15 / 6 | 9859 | 21 | 0 | 5.3 | 20 | 10.95 % | 0 / 0 | 4.64 / 3.35 |
| 6003 | 1204 | 366 | 86 | 70.5 | 223 | 154.6 % | 19 / 15 | 10127 | 37 | 0 | 4.0 | 16 | 9.08 % | 0 / 0 | 4.97 / 3.36 |
| 6004 | 1191 | 429 | 70 | 55.6 | 323 | 62.0 % | 20 / 5 | 9768 | 57 | 0 | 5.5 | 42 | 4.18 % | 0 / 0 | 5.02 / 3.60 |
| 6005 | 1333 | 367 | 63 | 81.3 | 248 | 79.9 % | 16 / 5 | 10120 | 132 | 1 | 11.3 | 39 | 11.32 % | 0 / 0 | 5.67 / 4.25 |
| 6006 | 1237 | 473 | 103 | 85.9 | 295 | 117.2 % | 14 / 10 | 9833 | 113 | 0 | 9.3 | 26 | 6.69 % | 0 / 0 | 5.82 / 3.91 |
| 6007 | 1181 | 385 | 64 | 76.4 | 243 | 76.9 % | 16 / 13 | 9975 | 7 | 0 | 2.3 | 4 | 2.46 % | 0 / 0 | 4.23 / 3.77 |
| 6008 | 1186 | 476 | 83 | 122.0 | 301 | 77.3 % | 15 / 8 | 9958 | 183 | 4 | 14.0 | 48 | 8.32 % | 0 / 0 | 6.32 / 5.22 |
| **all eyes** | | | eyes with a row that moves over 10 um: 8 of 8 | worst 122.0 | | | | | eyes with a row that moves over 1 um: 8 of 8 | over 10 um: 2 of 8 | worst 14.0 | | | | farthest 6.32 / 5.22 |

**Rows of the node table beyond the reach under B- bounded, template -1**: rows of tissue sites that both tables have, against the unchanged eye

| eye | 2.4 to 4 mm: rows | moved over 1 um | over 10 um | largest move (um) | lumen off by over 1 % | largest lumen change | rows only in U / only in the variant | beyond 4 mm: rows | moved over 1 um | over 10 um | largest move (um) | lumen off by over 1 % | largest lumen change | rows only in U / only in the variant | farthest row that moves over 1 um / over 10 um (mm from the fovea) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6001 | 1303 | 18 | 6 | 26.7 | 3 | 16.1 % | 4 / 3 | 9888 | 0 | 0 | 0.0 | 0 | 0.00 % | 0 / 0 | 2.82 / 2.70 |
| 6002 | 1199 | 34 | 14 | 32.7 | 6 | 50.6 % | 1 / 2 | 9859 | 0 | 0 | 0.0 | 0 | 0.00 % | 0 / 0 | 3.12 / 2.76 |
| 6003 | 1222 | 16 | 4 | 32.1 | 11 | 35.6 % | 1 / 2 | 10127 | 0 | 0 | 0.0 | 0 | 0.00 % | 0 / 0 | 2.88 / 2.59 |
| 6004 | 1206 | 30 | 12 | 39.5 | 23 | 43.5 % | 5 / 3 | 9768 | 0 | 0 | 0.0 | 0 | 0.00 % | 0 / 0 | 2.96 / 2.82 |
| 6005 | 1349 | 27 | 5 | 20.7 | 16 | 33.7 % | 0 / 4 | 10120 | 0 | 0 | 0.0 | 0 | 0.00 % | 0 / 0 | 3.10 / 2.62 |
| 6006 | 1248 | 17 | 4 | 53.4 | 9 | 55.3 % | 3 / 1 | 9833 | 0 | 0 | 0.0 | 0 | 0.00 % | 0 / 0 | 2.79 / 2.78 |
| 6007 | 1197 | 16 | 5 | 26.6 | 7 | 86.9 % | 0 / 4 | 9975 | 0 | 0 | 0.0 | 0 | 0.00 % | 0 / 0 | 2.87 / 2.70 |
| 6008 | 1200 | 19 | 7 | 25.3 | 13 | 55.3 % | 1 / 5 | 9958 | 0 | 0 | 0.0 | 0 | 0.00 % | 0 / 0 | 2.79 / 2.79 |
| **all eyes** | | | eyes with a row that moves over 10 um: 8 of 8 | worst 53.4 | | | | | eyes with a row that moves over 1 um: 0 of 8 | over 10 um: 0 of 8 | worst 0.0 | | | | farthest 3.12 / 2.82 |

**Rows of the node table beyond the reach under B0 bounded, template 0**: rows of tissue sites that both tables have, against the unchanged eye

| eye | 2.4 to 4 mm: rows | moved over 1 um | over 10 um | largest move (um) | lumen off by over 1 % | largest lumen change | rows only in U / only in the variant | beyond 4 mm: rows | moved over 1 um | over 10 um | largest move (um) | lumen off by over 1 % | largest lumen change | rows only in U / only in the variant | farthest row that moves over 1 um / over 10 um (mm from the fovea) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6001 | 1303 | 15 | 4 | 25.5 | 3 | 16.1 % | 4 / 3 | 9888 | 0 | 0 | 0.0 | 0 | 0.00 % | 0 / 0 | 2.82 / 2.70 |
| 6002 | 1199 | 34 | 14 | 32.7 | 6 | 50.6 % | 1 / 2 | 9859 | 0 | 0 | 0.0 | 0 | 0.00 % | 0 / 0 | 3.12 / 2.76 |
| 6003 | 1222 | 16 | 4 | 32.1 | 11 | 35.6 % | 1 / 3 | 10127 | 0 | 0 | 0.0 | 0 | 0.00 % | 0 / 0 | 2.88 / 2.59 |
| 6004 | 1206 | 28 | 12 | 39.5 | 23 | 43.5 % | 5 / 3 | 9768 | 0 | 0 | 0.0 | 0 | 0.00 % | 0 / 0 | 2.96 / 2.82 |
| 6005 | 1349 | 26 | 5 | 20.7 | 16 | 33.7 % | 0 / 4 | 10120 | 0 | 0 | 0.0 | 0 | 0.00 % | 0 / 0 | 3.10 / 2.62 |
| 6006 | 1248 | 17 | 4 | 53.4 | 9 | 55.3 % | 3 / 1 | 9833 | 0 | 0 | 0.0 | 0 | 0.00 % | 0 / 0 | 2.79 / 2.78 |
| 6007 | 1197 | 16 | 6 | 29.4 | 8 | 86.9 % | 0 / 4 | 9975 | 0 | 0 | 0.0 | 0 | 0.00 % | 0 / 0 | 2.87 / 2.70 |
| 6008 | 1200 | 17 | 8 | 25.3 | 10 | 55.3 % | 1 / 5 | 9958 | 0 | 0 | 0.0 | 0 | 0.00 % | 0 / 0 | 2.79 / 2.79 |
| **all eyes** | | | eyes with a row that moves over 10 um: 8 of 8 | worst 53.4 | | | | | eyes with a row that moves over 1 um: 0 of 8 | over 10 um: 0 of 8 | worst 0.0 | | | | farthest 3.12 / 2.82 |

**Rows of the node table beyond the reach under B* bounded with a slack of 0.3**: rows of tissue sites that both tables have, against the unchanged eye

| eye | 2.4 to 4 mm: rows | moved over 1 um | over 10 um | largest move (um) | lumen off by over 1 % | largest lumen change | rows only in U / only in the variant | beyond 4 mm: rows | moved over 1 um | over 10 um | largest move (um) | lumen off by over 1 % | largest lumen change | rows only in U / only in the variant | farthest row that moves over 1 um / over 10 um (mm from the fovea) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6001 | 1293 | 228 | 26 | 24.3 | 187 | 96.4 % | 14 / 10 | 9888 | 3 | 0 | 1.5 | 3 | 1.43 % | 0 / 0 | 4.37 / 2.82 |
| 6002 | 1187 | 237 | 41 | 63.2 | 183 | 69.1 % | 13 / 4 | 9859 | 2 | 0 | 1.4 | 8 | 1.37 % | 0 / 0 | 4.09 / 3.06 |
| 6003 | 1209 | 172 | 19 | 55.0 | 155 | 43.3 % | 14 / 9 | 10127 | 0 | 0 | 0.8 | 4 | 1.42 % | 0 / 0 | 4.00 / 2.89 |
| 6004 | 1197 | 229 | 25 | 34.6 | 215 | 43.5 % | 14 / 7 | 9768 | 2 | 0 | 1.3 | 6 | 1.11 % | 0 / 0 | 4.48 / 3.60 |
| 6005 | 1340 | 186 | 37 | 71.7 | 148 | 66.4 % | 9 / 5 | 10120 | 3 | 0 | 1.0 | 5 | 3.35 % | 0 / 0 | 4.47 / 3.10 |
| 6006 | 1238 | 205 | 39 | 82.7 | 155 | 55.3 % | 13 / 6 | 9833 | 0 | 0 | 0.9 | 1 | 2.84 % | 0 / 0 | 3.84 / 3.22 |
| 6007 | 1187 | 178 | 30 | 76.4 | 153 | 66.4 % | 10 / 6 | 9975 | 1 | 0 | 1.2 | 1 | 1.62 % | 0 / 0 | 4.14 / 2.90 |
| 6008 | 1190 | 267 | 44 | 120.6 | 211 | 105.4 % | 11 / 10 | 9958 | 4 | 0 | 1.9 | 2 | 1.99 % | 0 / 0 | 4.32 / 2.94 |
| **all eyes** | | | eyes with a row that moves over 10 um: 8 of 8 | worst 120.6 | | | | | eyes with a row that moves over 1 um: 6 of 8 | over 10 um: 0 of 8 | worst 1.9 | | | | farthest 4.48 / 3.60 |

**Artery-vein crossings among rows of 15 um and more (average lumen) in the 3 mm field (graders: 17.2 +- 8.4; the capillary specification tolerates 10 to 28)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 11 | 14 | 11 | 16 | 14 | 12 |
| 6002 | 20 | 16 | 11 | 24 | 22 | 19 |
| 6003 | 19 | 10 | 13 | 26 | 24 | 19 |
| 6004 | 28 | 19 | 15 | 29 | 29 | 17 |
| 6005 | 25 | 16 | 13 | 23 | 24 | 22 |
| 6006 | 24 | 12 | 12 | 21 | 20 | 14 |
| 6007 | 18 | 13 | 15 | 18 | 17 | 13 |
| 6008 | 21 | 14 | 17 | 21 | 22 | 21 |
| **mean** | 21 | 14 | 13 | 22 | 22 | 17 |
| SD between eyes | 5 | 3 | 2 | 4 | 5 | 4 |
| **worst eye** (least) | 11 (eye 6001) | 10 (eye 6003) | 11 (eye 6001) | 16 (eye 6001) | 14 (eye 6001) | 12 (eye 6001) |
| **eyes below 10** | 0 of 8 | 0 of 8 | 0 of 8 | 0 of 8 | 0 of 8 | 0 of 8 |
| **eyes above 28** | 0 of 8 | 0 of 8 | 0 of 8 | 1 of 8 | 1 of 8 | 0 of 8 |
| **eyes outside 10 to 28** | 0 of 8 | 0 of 8 | 0 of 8 | 1 of 8 | 1 of 8 | 0 of 8 |

**Kept length at the 15 um cut in the 3 mm field (mm/mm2; graders mark 4.4 thick, ROSE, Ma et al. 2021)**

| eye | U | S | S0 | B- | B0 | B* |
|---|---|---|---|---|---|---|
| 6001 | 4.19 | 3.71 | 3.51 | 4.31 | 4.27 | 3.91 |
| 6002 | 3.96 | 3.31 | 3.39 | 4.03 | 3.92 | 3.59 |
| 6003 | 4.09 | 3.37 | 3.27 | 4.28 | 4.21 | 3.87 |
| 6004 | 4.19 | 3.46 | 3.32 | 4.17 | 4.29 | 3.84 |
| 6005 | 4.43 | 3.84 | 3.62 | 4.53 | 4.49 | 3.86 |
| 6006 | 4.22 | 3.15 | 3.26 | 4.20 | 4.17 | 3.63 |
| 6007 | 3.91 | 3.34 | 3.42 | 4.09 | 3.90 | 3.64 |
| 6008 | 4.02 | 3.49 | 3.58 | 4.07 | 4.03 | 3.74 |
| **mean** | 4.13 | 3.46 | 3.42 | 4.21 | 4.16 | 3.76 |
| SD between eyes | 0.17 | 0.22 | 0.14 | 0.16 | 0.20 | 0.13 |
| **worst eye** (least) | 3.91 (eye 6007) | 3.15 (eye 6006) | 3.26 (eye 6006) | 4.03 (eye 6002) | 3.90 (eye 6007) | 3.59 (eye 6002) |
| **eyes more than 10 % below the unchanged eye** | 0 of 8 | 8 of 8 | 8 of 8 | 0 of 8 | 0 of 8 | 2 of 8 |
