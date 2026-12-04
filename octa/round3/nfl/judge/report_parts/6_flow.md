## 6. Flow, by the judge's solve (flow_solve.py unchanged; case A, the specification's boundary conditions; all eight eyes)

"Before" are judge B's own solves of the delivered prototype (his files), "now" the same code on my builds. Nothing is left unsolved in any of the eight (before: 0.0002 % of the length in one eye).

| Quantity | Target or real | Before (judge B) | Now | Reading |
|---|---|---|---|---|
| The bed, ring 0.5 to 1.4 mm: red-cell speed, mean by length (mm/s); seven eyes with a number in both (eye 6008 had 14 vessels of the bed in the ring before) | none for this bed | 0.83 +- 0.46 (0.36 to 1.78) | 0.61 +- 0.25 (0.35 to 1.13) | no target: slower by a quarter in the mean, the same in eyes 6001, 6002, 6005 |
| Its evenness: SD over mean of the speed per vessel | none (0.50 measured for capillaries, Bedggood and Metha 2012) | 1.14 +- 0.38 (0.61 to 1.85) | 1.18 +- 0.12 (1.02 to 1.35) | no target: as uneven as the superficial bed |
| Share of its length below a tenth of its mean speed | at most 0.06 is asked of beds 1 to 3 (F5) | 0.085 +- 0.079 (0.019 to 0.237) | 0.094 +- 0.012 (0.082 to 0.119) | outside what F5 asks of the other beds; now the same in every eye |
| Share of its length with red cells below 0.1 mm/s | none | 0.118 +- 0.091 | 0.165 +- 0.061 (0.079 to 0.268) | no target: more of it nearly at rest |
| Flow per vessel of the bed (pL/s) | none | 17.3 +- 9.6 | 10.8 +- 3.1 | no target |
| F3 speed within 0.75 mm, three beds, mean per vessel (mm/s) | 1.0 to 1.6 | 0.927 +- 0.244 | 0.929 +- 0.243 | unchanged |
| F3 flow per capillary within 0.75 mm (pL/s) | 19.9 +- 25 % | 17.34 +- 4.05 | 17.37 +- 4.04 | unchanged |
| F4 SD over mean of the speed per vessel, superficial / intermediate / deep | at most 0.90 / 0.90 / 0.95 | 1.41 +- 0.12 / 1.10 +- 0.05 / 1.04 +- 0.06 | 1.47 +- 0.20 / 1.11 +- 0.06 / 1.05 +- 0.07 | outside as before; the superficial bed moves in two eyes (6002: 1.69 to 1.95; 6004: 1.41 to 1.54), within 0.03 in the other six. Its vessels are now cut at every landing of a link (2,352 to 2,533 vessels in the ring), which is part of a number taken per vessel |
| F5 share of length below a tenth of the mean speed, superficial / intermediate / deep | at most 0.06 | 0.130 / 0.096 / 0.096 | 0.126 / 0.097 / 0.097 | unchanged, outside |
| F6 deep bed over the two beds above | 0.7 +- 0.15 | 0.642 +- 0.067 | 0.649 +- 0.067 | unchanged, inside |
| F7 pressure the solve needs at the arterial roots, weighted by inflow (mmHg); the highest root | reported; the tree has 46.8 | 67.8 +- 15.7; 392 +- 235 | 64.0 +- 13.3; 317 +- 135 | the weighted pressure is lower in every eye (by 0.6 to 8.7 mmHg), still 17 mmHg more than the tree has; the highest single root falls in six eyes and rises in two (6005: 142 to 151; 6006: 416 to 542) |
| F8 share of venous roots that give blood | at most 0.01 | 0.045 +- 0.017 | 0.040 +- 0.013 | unchanged, outside |
| Roots, arterial / venous | - | 481 / 456 | 478 / 449 | a few fewer (eye 6001: 550 to 543 venous roots; ties that went to round 1's bed) |

The new bed changes no flow row of the other beds beyond what cutting the superficial vessels at the landings does to a per-vessel number, and lowers the pressure the solve needs a little. The builder's own table for eyes 6001 and 6005 is reproduced to the last digit he gives. Inside the bed a tenth of the length stands nearly still in every eye: a part is "on a way" as soon as two links hang it on bed 1, wherever they land, and two landings on one vessel of bed 1 a few tens of um apart are a way with next to no pressure across it. The builder says the same and built no rule of sides; that is sound for this stage (the places and pathways of the grown beds are not settled), and it is where the bed's flow has to be taken up again.
