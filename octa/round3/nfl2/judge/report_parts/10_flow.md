## 10. Flow, by the specification's solve

Judge B's `flow_solve.py`, unchanged (case A: the specification's boundary conditions), on the delivered 3 mm fields of
all eight development eyes (the task asks for two; the solve takes seconds). Round 1's bed and the first rebuild are the
first judge's files of the same solve; `code/jc_flow.py` and `code/jc_flow_summary.py` put the three side by side. Mean
+- SD over the eight eyes.

@@include work/flow_summary.md@@

**Read.**

- **Speed in the bed**: 0.66 +- 0.24 mm/s by length (first rebuild 0.63, round 1's bed 0.83), median 0.41 mm/s; the
  superficial bed has 1.38 mm/s in the same ring. The bed runs at half the speed of the bed it hangs on, as in the
  first rebuild.
- **The share nearly at rest**: 0.106 +- 0.027 of the bed's length below a tenth of its mean speed (0.094 +- 0.011;
  0.085 +- 0.079), by eye 0.081, 0.064, 0.092, 0.134, 0.122, 0.100, 0.143, 0.109; below 0.1 mm/s 16.4 % of its length
  (15.7 %; 11.8 %). Not better than the first rebuild, as the builder says; a little worse in the mean and inside the
  spread between eyes. F5 asks at most 0.06 "of the other beds"; in this solve the superficial bed has 0.129, the
  intermediate 0.098 and the deep 0.096, so the bed is no worse than the pattern's own beds and none of them meets F5.
- **The other beds: no flow row got worse.** Against the first rebuild's: F5 superficial 0.129 (0.126), intermediate
  0.098 (0.097), deep 0.096 (0.097): moved by at most 0.003, where the eyes differ by 0.008 to 0.014; F4 superficial 1.48
  (1.47), intermediate 1.10 (1.11), deep 1.05 (1.05); F6 0.646 (0.649); F8 0.042 (0.040); the speed and the flow per
  capillary within 0.75 mm (F3) the same to the third digit. The pressure the solve needs at the arterial roots is 64.3 mmHg (64.0; round 1's bed 67.8), the highest single
  root 327 mmHg (317; 392). Nothing is left unsolved.
- **Where the solve does show a fault of the mended bed, it is outside these eight fields**: the patches of the
  superficial bed that live only through the bed in the 4 mm fields of the judging eyes 6801 and 6803 run at 0.024 and
  0.157 mm/s against 0.69 and 0.67 mm/s for the superficial bed around them, with 91 % and 47 % of their length below a
  tenth of that mean (section 5). The rows of this section are means over a ring about the fovea and cannot see a patch
  2 mm away.

### 10.1 Blood on the nerve head (nobody had solved a disc field)

The same solve runs on a disc field (its rows about the fovea are empty there; its solve and the flow it saves per piece
are not). I ran it on the delivered disc fields of eyes 6001 to 6004 and, for comparison, on the first rebuild's
delivered disc field of eye 6001, and read the saved flow by where a piece lies (`code/jw_head_flow.py`,
`code/jw_head_inflow.py`; `work/headflow/`). Speeds are of red cells, weighted by length. No target exists for any of
these rows; they are given as measured.

| | first rebuild, eye 6001 | mended, eyes 6001, 6002, 6003, 6004 |
|---|---|---|
| the bed on the head (0.55 to 1.0 disc radii): mean speed (mm/s); median | 3.12; 0.31 | 1.84, 1.50, 1.74, 1.39; 1.21, 0.90, 1.06, 0.91 |
| share of its length below 0.1 mm/s; above 3 mm/s | 30 %; 21 % | 3 to 6 %; 16, 10, 14, 9 % |
| the same bed in the band of 0.75 mm beyond the margin: mean speed; share below 0.1 mm/s | 0.72; 20 % | 0.33, 0.35, 0.42, 0.36; 28, 29, 22, 29 % |
| the superficial bed in that band: mean speed; share below 0.1 mm/s | 1.13; 14 % | 0.58, 0.64, 0.82, 0.69; 24, 18, 15, 18 % |
| the ties: mean speed (mm/s); fastest piece | 5.20; 17.9 (2.4 mm of ties) | 1.31, 0.95, 1.09, 0.87; 26.8, 10.0, 13.5, 8.3 |
| share of the field's whole inflow that enters through the arterial ties | not taken | 20.2, 21.3, 18.5, 20.2 % (242, 288, 267, 238 ties) |
| flow in one arterial tie (pL/s): median; 95th percentile; the most | not taken | 23, 16, 21, 19; 129, 93, 121, 96; 651, 229, 349, 215 |
| pressure the solve needs at the arterial roots, weighted by inflow (mmHg); the tree has 52 to 56 | 97.6 | 55.4, 57.8, 69.5, 74.7 |

**Read.** By this solve the mended head is the better one: the bed on the head is no longer half at rest, and the
pressures the solve needs are much nearer to the tree's own (55 to 75 mmHg where the first rebuild needed 98), because the head's tissue is now fed where it lies and not through the
superficial bed beyond the margin (which is why that bed's speed halves: it carried the head's demand before). Two things
stay. First, a step of four to five times in speed at the disc margin within one bed, and a quarter of the peripapillary
bed just beyond the margin below 0.1 mm/s: the bed has ties on the head and only links off it. Second, a fifth of a disc
field's blood runs through the ties, a single tie carries up to 215 to 651 pL/s where a capillary carries about 17, and
9 to 16 % of the bed's length on the head runs faster than 3 mm/s. The solve hands every arterial root the demand of the
tissue nearest to it, a reading that judge B added for delivered networks and that was not written for ties; the
specification gives blood to the roots of its plan, and a tie is in no plan. Whether a tie may be a root at all is the
decision of section 14, item 2.
