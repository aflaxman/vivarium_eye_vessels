## 2. The variants

Every variant is a parameter file (`variants/NAME.json`) for the copy of the engine (`src/`), grown on the
eyes 6001 to 6008 and measured by one code (`code/scan.py`, `code/macstats.py`; results `work/scan/NAME.json`;
every row of every variant: `tables/all_rows_parameters.md`, `tables/all_rows_rules_while_developing.md`,
`tables/all_rows_closing_stage.md`, and with the SD between eyes `tables/all_rows_best_with_sd.md`). With every new parameter at its default the copy grows the
eyes of the pinned engine to the last bit (state and node table of eye 6001, checked after every change of
the code, and of eye 6003 after the first: `code/same_as_pinned.py`); the code changes are `variants/engine_study.patch` (one file,
`retina/plexus.py`). Real values beside the rows are those of the task and of the verified experiments; a count
of rows of a node table is not a count of lines in a picture, and the published "pairs" are no counts on a
circle.

### 2.1 The parameters of the package (no code)

TABLE_2_1

No parameter of the package makes branching (2.5 to 3.5 side branches per mm in every row; the Strahler drop
stays at 1.04 to 1.12). The template is the one strong lever, on direction and straightness only,
and its strongest setting is no candidate: with `fgneg` 4.65 of the 14.2 mm of vessel of 20 um and more
between 0.8 and 1.5 mm of the fovea run ROUND the fovea (more than 60 degrees off the radius; unchanged
engine: 1.36 of 12.9 mm). A count of rows across circles rewards exactly that, so no count on circles is read
here without the rows "running round the fovea" (added to `code/macstats.py` after a first form of the
closing stage had laid a ring artery of about 30 um at 0.5 to 0.6 mm in eye 6001; seen on a drawing of the
node table by me, an AI vision model: `sheets/eye6001_base_tthinneg_ref.png`).

### 2.2 Three rules added to the copy (all off by default)

1. **The thin channels do not feel the template as the wide ones do** (`template_thin`, `template_q`).
   A channel below `template_q` = 0.485 mm2 feels the share `template_thin` of the foveal template, rising
   in proportion to its flow to the whole template at 0.485 mm2. With -1 a channel of capillary size
   prefers to run round the fovea, one of 0.24 mm2 has no direction, and every vessel that a photograph
   shows feels the template of the package. Acts while the eye develops.
2. **The fine law** (`fine_gain`, `fine_q`, `fine_power`, `fine_reach`, `fine_during`). Round the fovea
   (in full within 1.5 mm, none beyond 2.4 mm) the pressure gradient of a channel is multiplied by
   `1 + fine_gain / (1 + (flow / fine_q) ** 2)`, `fine_q` = 0.25 mm2: at a gain of 1.5 a channel that carries
   the blood of one patch has 2.5 times the gradient, one that has gathered 0.5 mm2 1.3 times and one of 1 mm2
   1.09 times.
   This gives the adaptation to flow the grip that rule 1 of section 1 lacks, at the scale of the macula,
   and leaves the law of every vessel of 1 mm2 and more as it is.
3. **A closing stage** (`refine_rounds`, `refine_below`, `refine_template`, `refine_touch`, `refine_carry`,
   `refine_hold`). When development has ended, and before the engine's own closing step, the channels within
   2.4 mm of the fovea that carry less than `refine_below` = 0.485 mm2 select again, whatever their age, for
   40 rounds, under rule 2 and with the template of rule 1 (`refine_template` -1); the touch penalty between
   the systems is off for them (`refine_touch` 0), so that they cross the vessels of the other system as
   freely as when the eye developed. Nothing else in the eye selects. Flows are the demand that hangs on a
   channel, as always, and the lumen is the engine's function of the flow: one rule for flow and lumen.
   The stage converges: 736 to 888 channels of an eye move in its first round, none in its fortieth.

TABLE_2_2

The same variants, the rows that are costs or that the stage cannot move (variants measured before these rows existed are left out):

TABLE_2_2_COSTS

What the rows say, each by itself:

- **Number of trunks**: with the share -1 of rule 1, or with rule 3 and the fine law, 16.6 to 19.2 vessels of
  20 um and more run into the 3 mm field instead of 23.4, 30 to 32 um wide at the entry instead of 27: fewer and wider. The blood is the
  same (9.9 to 10.6 mm2 of arterial flow across the 1.2 mm circle).
- **Branching**: 4.1 to 5.7 side branches per mm instead of 2.9, most with the closing stage. The Strahler drop
  stays at 1.1 to 1.3: the new branches are of the lowest order the table has (12 to 13 um in the median), as
  section 1 says they must be on this mesh.
- **Rows across circles**: on the 1.2 mm circle 27 to 34 instead of 48; of 15 um and more 16.8 to 21.5 instead
  of 25.4; on 0.8 and 1.0 mm the rows of 15 um and more are 10.6 to 12.9 and 13.6 to 15.6, where real pictures
  show 8.9 to 10.1 and 11.9 to 12.6 vessels that stand out. The rows of 25 um and more on the outer circle (9.8
  to 11.4) stay beside the 9.6 that look 26 um or wider. On the 0.6 mm circle nothing is gained (12.5 to 14.6
  rows, 5.0 to 6.2 of 15 um and more, against 4.5 to 5.3 that stand out).
- **Straight lines aimed at the fovea**: 4.9 to 7.1 on the 1.2 mm circle instead of 14.9 (spokes of real
  pictures: 4.0 by another counter, on pictures).
- **Courses**: the thin rows are as crooked as real thin lines in every one of these variants (15 to 20 um:
  5.0 to 5.8 um rms; real lines that look 20 to 26 um wide 4.4 to 5.7). The WIDE rows are not mended by the
  closing stage, which holds them: of the rows of 20 um and more on the three outer circles 77 to 80 % are
  straight over 200 um as in the unchanged engine (81 %; real vessels that stand out: 52 %), and 49 to 51 %
  lie within 20 degrees of the radius (47 %; real 38 to 40 %). The rules that act while the eye develops
  bring these to 66 to 70 % and 43 to 44 %: part of the way, and only they can.
- **Labels** (what a cut at 15 um of average lumen would mark in a 3 mm field): kept length 4.13 mm/mm2 and
  20.8 artery-vein crossings in the unchanged eyes (graders: 4.4 mm/mm2 and 17.2 +- 8.4). Rule 1 alone keeps
  both (4.14 and 21.0). With the fine law the length falls to 3.3 to 3.5 mm/mm2 and the crossings to 12 to
  16: fewer rows of 15 to 20 um are left, which is the aim, and the labels lose them. The closing stage
  WITH the touch penalty leaves 4.9 crossings (`ref40_f3_tm1`): the thin channels then keep away from vessels
  that were not yet vessels when they first settled; this is why `refine_touch` is 0.
- **Wide vessel at the zone, and round the fovea** (the costs at OCTA scale): the closing stage brings
  vessels of 30 um to 0.59 mm of the fovea instead of 0.81 and lays 2.3 mm of vessel of 20 um and more within
  0.8 mm instead of 1.4 mm, as it must when fewer trunks carry the same blood to the zone; rows of 25 um and
  more on the 0.45 mm circle 0.6 (unchanged 0.8; 0.47 look 26 um or wider there in a real picture). The
  two variants with the fine law while the eye develops have none there (0.0) and 1.7 to 1.8 mm within
  0.8 mm; rule 1 alone 0.4 and 2.1 mm. In every
  variant with rule 1 the share of the wide vessel between 0.8 and 1.5 mm that runs round the fovea rises
  from 10.5 % to 15 to 20 % (1.8 to 2.5 of 12 mm): the real share is not known to me; drawings of two eyes
  are in `sheets/` (section 2.3).
- **A dial for the last point**: `template_q`, the flow from which a channel feels the whole template. With
  0.25 mm2 instead of 0.485 (`ref40_f15_tm1_nt_hold_tq25`) the share of the wide vessel at 0.8 to 1.5 mm that
  runs round the fovea is 12 % (1.52 of 12.7 mm), near the unchanged 10.5 %, and the stage gives up a part of
  its gain (31.1 rows across 1.2 mm, 20.6 of 15 um and more, 19.2 supplying vessels, 4.71 branches per mm,
  11.1 crossings).
- **The stage without the fine law** (`ref40_f0_tm1_nt`) is no candidate: 12.9 supplying vessels, but 3.3 of
  13.3 mm of wide vessel between 0.8 and 1.5 mm run round the fovea and 2.1 mm of vessel of 25 um and more lie
  within 0.8 mm.

### 2.3 What the trees look like

Drawings of the node tables of two eyes, 3.2 mm at the fovea, lumens to scale (`code/draw.py`):
`sheets/eye6001_finalists.png` and `sheets/eye6002_finalists.png` (unchanged, `ref40_f15_tm1_nt`,
`tthinneg_f15`, `tthinneg_ref40`) and `sheets/eye6001_base_tthinneg_ref.png` (unchanged, `tthinneg`, and the
first form of the stage with its ring). My reading, an AI vision model's, of two eyes, seen by nobody else:

- unchanged: a sunburst; pale straight twigs of similar length converge on the zone from every side;
- closing stage: the trunks of the unchanged eye are there, the twigs are short branches along them (combs),
  few twigs aim at the zone; in eye 6001 a vein of about 25 um runs along the upper rim of the zone for about
  1 mm, in eye 6002 nothing of that kind;
- rules while the eye develops: fewer spokes and bent trunks; in both eyes a trunk or a pair of trunks runs
  round the fovea for a millimetre at 0.6 to 1.0 mm from it.

No drawing of the stage that holds the vessels of a photograph was made; its rows in the tables above are
close to those of the stage as first built.

### 2.4 Which variant is the best, and why (each reason is a row above; nothing is added up)

`ref40_f15_tm1_nt_hold`: the closing stage with the fine law at a gain of 1.5, the thin template turned by
flow, no touch penalty in the stage, and every vessel of 0.485 mm2 held. Of the forms of the stage it is the
one that holds every course a photograph shows, at rows that are, within the spread between eyes, those of
the stage without the hold (28.5 against 28.1 rows across 1.2 mm, 5.02 against 5.25 branches per mm, 17.8
supplying vessels in both); it keeps the artery-vein crossings of the labels within the graders' range (14.2;
17.2 +- 8.4); and a closing stage is the only kind of change that leaves the rest of the eye alone (section
3). Against it stand the
straight trunks, the wide vessel near the zone and the lost label length (the three costs of the second
table); the rules that act while the eye develops (`tthinneg_f15`) do better on the first two and cost every
eye. `tthinneg` alone is the mildest change of all (labels kept, 4.14 branches per mm, 34 rows across 1.2 mm).
