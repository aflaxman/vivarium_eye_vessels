### 1.4 The rule in numbers (development eyes 6001 to 6008; `code/territories.py`, `work/territories.json`)

- **How many.** Within 2.4 mm of the fovea an eye has 324 to 385 held channels (both systems; 50 to 59 of
  them are *tips*, held sites without a held child) and 1,851 to 2,119 thin sites in 281 to 317 territories.
  Within 1.5 mm: 97 to 113 held channels, 802 to 957 thin sites, 108 to 137 territories.
- **How large.** A territory that reaches into the 2.4 mm has 5 to 7 sites in the median (0.17 to 0.24 mm2
  of demand; a site of the macula stands for 0.0346 mm2), 16 to 18 at the 90th percentile and 24 to 33 at
  most (0.83 to 1.14 mm2). Seven thin sites of ten lie in territories of ten sites and more; one in ten in
  territories of three sites or fewer. Half of the thin sites hang on a tip (65 % within 1.5 mm): the bush
  beyond the end of a photographed vessel. The other half hang on sites along a trunk, in small bushes.
- **Thin channels that hang directly on a held channel** (their own parent is held): 3,197 of the 15,856 thin
  sites of the eight eyes (20 %). They may take another parent only inside their bush.
- **Thin channels whose held channel lies beyond the reach**: 1,935 of 15,856 (12 %; 20 of the 7,109 within
  1.5 mm). They select; the part of their territory beyond 2.4 mm does not.
- **Thin channels that hang on no held channel**: none within the reach in any eye (the root would stand
  for them).
- **Why the bound bites.** Under the studied stage 51 to 58 % of the thin sites within 2.4 mm (59 to 71 %
  within 1.5 mm) end on ANOTHER held channel than the one they hang on in the unchanged eye (S0: 41 to
  54 %). More than half of what the studied stage does is to move tissue from one photographed vessel to
  another. That is what makes fewer and wider vessels with short branches, and it is what the bound forbids.
- **Exactly, or within a bound?** As a set, exactly. As a number: on the eight development eyes 35,689 of
  the 37,478 held channels of the whole eye carry a flow equal to the last bit under B-, and the largest
  relative difference of the others is 4.4e-16; on the judging eyes 98,321 of 103,281 and 5.6e-16
  (section 5.3). Under B* the largest relative change is 0.300, as set.
- **Does the stage converge?** The moves fall from 216 to 296 channels in the first round to single ones by
  about the eighth; the last round with a move is the 18th in the median eye and the 39th at worst (judging
  eyes, B-; section 5.1). It is not the convergence of the studied stage ("nothing wants to move"): from
  then on about 30 moves a round are still proposed and taken back by the cap (with a slack 350 to 420 a
  round by the limits), and now and then one of them becomes possible when the draw lets it move alone.
  Three times the rounds (120) change no row of the summary (trial `Y_r120`). The stage costs 1.7 s of
  processor time per eye bounded and 2.6 s with the slack, against 1.1 s for S and 6.1 s for the growth of
  the eye.

### 1.5 The free choices: each with its value, the alternatives tried and their numbers

All on the eyes 6001 to 6008, before a judging eye was grown. Mean of the eight eyes unless said;
`tables/dev_choices.txt` has every column of every trial, `variants/trials/` the parameter files.

| choice | value | alternatives tried | what decided it |
|---|---|---|---|
| what a territory is | the thin sites whose way to the root meets the held SITE first | (not built: the territory of a whole photographed vessel, in which a twig could leave its trunk at another place) | Only this keeps the flow of every held channel. If a twig may leave its trunk further in, the trunk carries its blood further in and grows there; further out, the pieces between thin. Section 1.2, point 4. |
| may a thin channel become a vessel of a photograph | no (`refine_bound` 2) | yes (`refine_bound` 1: trials `Bm1`, `B01`) | With 1, 23.0 (template -1) and 15.1 (template 0) channels per eye become photograph-wide that were not, and in eye 6006 (`B01`) one of them was left in the plexus edge of a vessel of the other system (`shared_edges_left` 1; the unchanged eye has 0). The rows are the same (across 1.2 mm 44.5 against 44.9; straight rows 13.9 both). |
| where the stage stands | after the engine's closing step | before it, as the studied stage (not run for the bound) | What is held is then the unchanged eye itself: tested, every held parent of the variant is the unchanged eye's (section 5.3). |
| other numbers of the stage under the strict bound | none moved | `fine_gain` 3 (`Y_g3`), `fine_q` 0.1 (`Y_q10`), both (`Y_g3q10`), 120 rounds (`Y_r120`), no cap with `fine_gain` 6 (`Y_g6_b1`) | Nothing moves: rows across 1.2 mm 44.1 to 45.6 (strict bound as it is: 44.9; unchanged 48.0; S 28.5), straight rows 13.9 to 14.3 (13.9; 14.9; 7.1), supplying vessels 24.9 to 25.9 (24.9; 23.4; 17.8). |
| a slack for the bound, and how much (B*) | `refine_slack` 0.3, template -1 | 0.1, 0.2, 0.3, 0.5 with template -1 (`Xm2_s10` ... `Xm2_s50`) and with template 0 (`X02_s10` ... `X02_s50`) | The table below. 0.3 is the largest slack tried at which no development eye has a row of 40 um and more within 0.85 mm and none is two tolerances too near on the card; at 0.5 one eye has such a row within 0.85 mm (with either template) and, with template 0, one eye is two tolerances too near. |
| the template under the slack | -1 | 0 | With the slack, -1 leaves the thin rows near no direction (0.29 of their length within 30 degrees of the radius, 0.40 more than 60 degrees off; none would be 0.33 each) and gains more (rows across 1.2 mm 37.6 against 39.8); 0 leaves them radial (0.39 / 0.28). |

**The slack as a dial** (development eyes; template -1; every row one quantity, nothing added up):

| | U | slack 0 (B-) | 0.1 | 0.2 | 0.3 (B*) | 0.5 | S (no bound) |
|---|---|---|---|---|---|---|---|
| rows across the 1.2 mm circle | 48.0 | 44.9 | 44.3 | 40.1 | 37.6 | 34.4 | 28.5 |
| of 15 um and more | 25.4 | 26.8 | 25.4 | 24.5 | 23.6 | 22.9 | 17.0 |
| straight rows aimed at the fovea on 1.2 mm | 14.9 | 13.9 | 13.8 | 12.3 | 11.1 | 10.3 | 7.1 |
| vessels of 20 um and more into the 3 mm field | 23.4 | 24.9 | 24.9 | 24.1 | 24.0 | 22.9 | 17.8 |
| side branches per mm | 2.86 | 2.49 | 2.53 | 2.77 | 3.08 | 3.51 | 5.02 |
| nearest row of 40 um: mean / least eye (mm) | 1.52 / 1.07 | 1.52 / 1.07 | 1.48 / 0.96 | 1.42 / 0.91 | 1.39 / 0.91 | 1.34 / 0.75 | 1.13 / 0.44 |
| eyes with such a row within 0.85 mm | 0 | 0 | 0 | 0 | 0 | 1 | 3 |
| widest row within 0.8 mm, greatest eye (um) | 38.0 | 38.0 | 38.0 | 38.4 | 38.9 | 40.0 | 45.6 |
| held channels with their flow within 10 % | all | all | 99.5 % | 61 % | 48 % | 40 % | 17 % |
| held channels that fall below 0.485 mm2 | none | none | none | none | none | none | 23.5 % |
| thin rows more than 60 degrees off the radius | 0.17 | 0.22 | 0.25 | 0.32 | 0.40 | 0.46 | 0.65 |
| drawn length per area at 1.5 to 2 mm (mm/mm2) | 8.18 | 7.92 | 7.49 | 6.99 | 6.80 | 6.59 | 6.36 |
| label crossings at 15 um | 20.8 | 22.3 | 18.4 | 16.8 | 17.1 | 16.3 | 14.3 |

What the stage gains and what it costs go together along this row of columns: both are the blood that
changes hands between photographed vessels.

### 1.6 How the rule that was built differs from the idea as stated

B- and B0 are the idea as stated, with one thing added (the cap of point 5, so that the vessels of a
photograph are the same set, not only the same flows) and one thing placed (the order of point 6). B* is
not the idea: it lets the flow of a held channel change by up to 30 %. Nothing else was built.
