# What a change of the growth engine would gain and cost near the macula

Written on 3 December 2026 between 19:47 and 22:00 UTC by one agent (an AI model), as a basis for the
owner's decision. Everything is under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/engine/`
(below: `engine/`): a copy of the package source (`src/`, from `wt/engine_pin/src`), the variants as parameter
files (`variants/*.json`), their model specifications (`variants/specs/`), the patch
(`variants/engine_study.patch`), the code of the study (`code/`), its results (`work/`, `tables/`, `sheets/`)
and the running log (`log.md`). Nothing outside `engine/` was written; nothing of this goes into the package.
Nobody checked this work. Every judgement of a picture in it is mine, an AI vision model's.

## 0. In short

1. **Why the macula of the node tables is a sunburst.** The adaptation to flow, which makes trunks elsewhere,
   has no grip on channels that carry 0.07 to 2 mm2 (`q0` = 6.93 mm2), so the tree round the fovea is a tree
   of shortest ways; and the foveal template (`foveal_gain`) makes the way towards the fovea 2.46 times
   cheaper than the way round it. Hence many straight vessels of middle width and 2.9 side branches per mm.
   No parameter of the package changes the branching; the template is the one strong lever, and turned
   for all vessels it lays rings of wide vessel round the fovea (section 1, 2.1).
2. **Three rules were added to a copy of the engine, all off by default** (the copy then grows the pinned
   engine's eyes to the last bit): thin channels that do not feel the foveal template as wide ones do; a law
   that lets flow gather at the scale of the macula; and a closing stage in which only the channels round the
   fovea below 0.485 mm2 (23.5 um, the thinnest vessel a photograph shows) select again (section 2.2).
3. **The best variant is the closing stage that holds every vessel a photograph shows**
   (`ref40_f15_tm1_nt_hold`). On the eyes 6001 to 6008, unchanged -> with the stage: vessels of 20 um and more
   into the 3 mm field 23.4 -> 17.8 (described: 14 to 18); side branches per mm 2.86 -> 5.02 (about 8 by one
   reading of Yu 2010); rows across the circles of 0.8 / 1.0 / 1.2 mm 31.5 / 37.5 / 48.0 -> 20.6 / 23.9 / 28.5,
   of 15 um and more 11.6 / 21.0 / 25.4 -> 12.4 / 14.2 / 17.0 (vessels that stand out in real pictures: 8.9 to
   10.1 / 11.9 to 12.6 / 13.7 to 15.5); straight rows aimed at the fovea on the 1.2 mm circle 14.9 -> 7.1;
   thin rows as crooked as real thin lines (15 to 20 um: 3.6 -> 5.2 um rms; real 4.4 to 5.7). Flow and lumen
   stay one rule: a channel carries the demand that hangs on it and has the lumen of that flow.
4. **At OCTA scale (two eyes, the harness's quick table on networks of the bed generator)** the long bright
   lines of the outer circles come down to the real numbers: bright lines at half of the plateau on the 1.2 mm
   circle 45 -> 28 (real 20.0 +- 4.1), at 0.60 of the plateau 28 -> 18 (real 14.9 +- 2.8), spokes 12.5 -> 5.5 (real 4.0 +- 2.0). **The layout of the bed does not change**: the closed share at equal
   length of line stays three times the real one (0.285 unchanged, 0.314 with the stage, against 0.089) and the alignment between strands
   stays negative. The trees still carry the blood of every tissue site down to rows of three sites, so the
   drawn length under 15 um is what it was; that part of the tell is not the growth engine's to mend
   (section 4).
5. **What the stage cannot do**: bend the trunks (77 % of the rows of 20 um and more are straight over 200 um;
   unchanged 81 %; real 52 %), reach the published orders (the Strahler drop stays at 1.2; a row is three tissue
   sites of 0.118 mm, so the table begins at histology's second order), or take the wide vessel from the rim
   of the zone (rows of 25 um and more on the 0.45 mm circle 0.6 against 0.8, the same within the spread between eyes; vessels of 30 um come to 0.58 mm
   of the fovea instead of 0.81, because fewer trunks carry the same blood to the zone).
6. **The cost at fundus scale of the stage** (the package's report, seeds 101 to 108): the scorecards barely
   move (anatomy 32 / 13 / 4 quantities within one / one to two / beyond two tolerances -> 33 / 13 / 3; no
   statistic with its mean outside the real range before or after; the largest shift is 0.75 tolerances:
   vessels over 40 um come 0.032 DFD nearer the fovea). But the macula of a drawing is another macula: 46 % of
   the vessel pixels within 1.5 mm of the fovea and 27 % at 1.5 to 2.4 mm have no partner within 42 um, 3 % at
   2.4 to 4 mm and 1.6 % beyond, which is the floor of the measure, although every channel of 0.485 mm2 keeps
   its course: lumens
   change, and labellers draw vessels below 23.5 um. Both eyes that the tests pin change. Development takes
   the same days; an eye costs 1.2 s more (section 3).
7. **A change of the rules while the eye develops gains no more on circles** (`tthinneg_f15`: 17.6 supplying
   vessels, 4.64 branches per mm, 33.6 rows across 1.2 mm) **and one thing the stage cannot**: the trunks bend
   (70 % straight; straight radial lines in the picture at the real number). It costs every eye (a third of
   the vessel pixels of a drawing differ 4 mm and more from the fovea) and, with the fine law, pushes the
   wide vessels of the fundus drawing away from the fovea, where the engine already misses (0.473 -> 0.581
   DFD, outside the real range).
8. **The middle way exists and is the best variant**; the engine's rules allow it because a tree is parent
   pointers with flows that are sums, and the engine already ends development with a step of this kind.
   Taken as a stage that is off by default it costs the package nothing at fundus scale (no eye changes, no
   panel is owed) and gives the OCTA networks other thin vessels at the macula than the fundus drawing of
   the same eye has. As the default it asks for the scorecards on thirty seeds, the calibration of the
   spread between eyes and a fifth panel (section 5).

**My reading, for the owner**: do not change the rules by which the eye develops for this stage of the work.
Take the closing stage into the engine switched off, use it for the OCTA networks, and decide about the
default when pictures of eight eyes have been measured with the fitted instrument and looked at: what it mends
is the number and the straightness of the thin vessels on the outer circles, not the closed look of the bed.

## 1. What decides how many vessels run toward the macula, how wide, how branched, how straight

Read in `plexus.py` and `geometry.py` of the pinned engine and in `docs/model.md`; every statement about an
effect is a probe on the eyes 6001 to 6008 (`variants/NAME.json`, `work/scan/NAME.json`; the table of the
probes is section 2.1). "Rows" are rows of the node table; lumens are the lumens the eyes have.

**The eyes as they are** (the unchanged copy; equal to the verified numbers of the thin-twigs experiment):
23.4 vessels of 20 um and more run into the 3 mm field (cross the 1.5 mm circle inwards), 12.0 of them
arterial, 27 um wide there in the median and 15 um after 1.2 mm of their course; they give off 2.86 side
branches per mm (13 um in the median) and fall by 1.12 Strahler orders, from 2.2 at the entry. Rows across the
circles of 0.6 / 0.8 / 1.0 / 1.2 mm: 15.4 / 31.5 / 37.5 / 48.0; of 15 um and more 4.5 / 11.6 / 21.0 / 25.4;
of 20 um and more 1.9 / 4.9 / 12.0 / 16.9; of 25 um and more on the outer circle 9.2. Of the 48 rows on the
outer circle 14.9 are straight over 200 um and aimed at the fovea (within 20 degrees of the radius; a real
picture has 4.0 such lines there by the spoke counter), 10.5 of them of 15 um and more. The rows lie 4.6 um
(under 15 um), 3.6 um (15 to 20 um), 3.3 um (20 to 25 um) and 2.7 um (25 um and more) rms off a straight line
over 200 um. Arteries carry 9.9 mm2 across the outer circle.

**Five things decide it, in this order of weight.**

1. **The tree of the macula is a tree of shortest ways, because the adaptation to flow has no grip there.**
   A channel's pressure gradient is `(1 + flow / q0) ** -alpha` with `q0` = 6.93 mm2: 0.99 at 0.07 mm2, 0.93
   at 0.485 mm2 (the thinnest vessel a photograph shows), 0.78 at 2 mm2. The twigs of the macula carry 0.07 to
   2 mm2, so a site gains nothing by joining a channel that already carries blood: it keeps its own way
   outward, and the blood of the macula (2.9 times the demand of the mid-periphery, `h_macula` 0.118 mm)
   leaves by as many parallel ways as the mesh has. That is why there are many vessels of middle width and
   few branches: a trunk passes 8.5 tissue sites per mm and 2.9 of their neighbours hang on it. `q0` = 3
   changes nothing here (rows on 1.2 mm 46.6, supplying vessels 24.4): the law is one power law for the
   whole eye and cannot be given a grip at 0.2 mm2 without changing every trunk.
2. **The foveal template aims the ways at the fovea and makes them straight.** `foveal_gain` 0.45 within
   `foveal_reach` (1.5 mm, fading to 2.4 mm): an edge towards the fovea has 0.64 of its hydraulic length, an
   edge round it 1.57 times, a ratio of 2.46. Without it (`fg0`) the straight rows aimed at the fovea on the
   1.2 mm circle fall from 14.9 to 8.5 and the rows of 15 to 20 um lie 4.4 um off a line instead of 3.6;
   turned (`fgneg`, -0.45) they fall to 2.8. The template also makes branching dearer: with it, a site joins
   a trunk beside it only when the hop is shorter than 0.06 of its way out; without it 0.15 (my arithmetic
   from the two factors and the gradients above).
3. **The demand sets how much blood, not how it is gathered.** With tissue sites 0.14 mm apart (`h_mac14`)
   7.1 mm2 cross the 1.2 mm circle instead of 9.9: supplying vessels 17.6, rows of 20 um and more on 1.2 mm
   11.1, and the side branches per mm fall to 2.5: fewer and thinner vessels, not fewer and wider ones.
4. **The order and the timing of the core matter little.** The foveal core fills last and from all sides
   (`macula_wave`), so every site first hangs outward; its channels settle after 1.3 mm of front advance in
   the median (`plastic_age_macula`). Three times that time (`pam4`) leaves the counts (rows on 1.2 mm 47.4,
   supplying 22.4): there is nothing better to select under rule 1. A core that opens at once (`wave0`)
   ends development on day 201 instead of 230 and puts more wide vessel at the zone (1.1 rows of 25 um and
   more on the 0.45 mm circle against 0.8).
5. **Width follows from flow alone, and straightness from the way on the plexus.** `geometry.diameter_um`:
   6 um at 0.035 mm2, 23.5 um at 0.485 mm2 (exponent 1/1.93 between them), then 1/3.69 for arteries and
   1/3.25 for veins, times the two calibre traits of the eye. In the macula a site stands for 0.0346 mm2, so
   a row of the table (`q_min` 0.07 mm2) has at least 3 sites (10.6 um in an eye of average calibre), 15 um
   are 6 sites, 20 um 10 sites, 25 um about 17. A vessel of 20 um has a bending length of 0.036 mm
   (`bend_100um` 0.40 mm, `bend_exponent` 1.5) and a straightening length of 0.08 mm
   (`straighten_diameters` 4): it keeps the corners of the plexus and is only pulled a little straighter.
   Halving the straightening (`geo_slack`, geometry only, the trees unchanged) moves the thin rows by 0.5 to
   1.0 um rms (15 to 20 um: 3.6 to 4.3 um) and leaves the straight rows aimed at the fovea at 13.6.

Two more rules act on what the labels count. The two systems avoid each other from `q_vessel` = 0.485 mm2
up, so thin twigs cross a vessel of the other system only where they had settled before it was a vessel:
of the 20.8 artery-vein crossings of a 3 mm field at the label cut of 15 um, 4.0 are left at a cut of 20 um.
And the look-ahead sweeps, which let a small trunk join a larger one, start at 0.5 mm2 (`carry_levels`):
below that nothing merges (not probed).

**What the node table cannot hold, whatever the rules**: a row is three tissue sites or more, and the sites
of the macula are 0.118 mm apart. Its thinnest rows (10.6 um) are the second order of histology (10.9 um
arterial, An 2020); the first order (8.4 um) and the capillaries are single sites and are not rows. A
supplying arteriole of the fourth order (31.5 um) can therefore have the order 3 in the table and drop two
orders at most along its course; "3.5 orders within 1.2 mm" (Yu 2010, abstract, counted up from the
capillaries by one reading) is out of reach of this mesh by one order and a half. And a trunk passes 8.5
sites per mm: about ten forks per 1.2 mm, the published number, are within reach of the mesh only if nearly
every site of a trunk bears a branch of three sites or more.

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

| variant | change | supplying vessels | side branches per mm | Strahler drop | rows across 0.6 / 0.8 / 1.0 / 1.2 mm | of 15 um and more on 1.2 mm | of 20 um and more on 1.2 mm | straight rows aimed at the fovea on 1.2 mm | rows of 15 to 20 um off a line (um rms) | arterial flow across 1.2 mm (mm2) | days of development |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `base` | none | 23.4 | 2.86 | 1.12 | 15.4 / 31.5 / 37.5 / 48.0 | 25.4 | 16.9 | 14.9 | 3.6 | 9.9 | 230 |
| `q0_3` | `q0` 3 (everywhere) | 24.4 | 3.05 | 1.10 | 14.4 / 28.0 / 38.5 / 46.6 | 26.6 | 16.6 | 14.1 | 3.5 | 9.9 | 230 |
| `pam4` | `plastic_age_macula` 4 | 22.4 | 3.00 | 1.04 | 16.0 / 31.9 / 37.0 / 47.4 | 23.6 | 15.2 | 13.6 | 3.4 | 10.1 | 230 |
| `wave0` | `macula_wave` 0 | 21.8 | 3.10 | 1.10 | 15.2 / 32.1 / 39.5 / 45.8 | 25.6 | 17.1 | 14.2 | 3.5 | 10.1 | 201 |
| `h_mac14` | `h_macula` 0.14 (less demand) | 17.6 | 2.50 | 1.05 | 9.0 / 23.1 / 31.2 / 40.6 | 19.2 | 11.1 | 14.1 | 3.9 | 7.1 | 227 |
| `fg0` | `foveal_gain` 0 | 22.0 | 3.06 | 1.07 | 13.6 / 25.5 / 32.4 / 42.9 | 22.1 | 14.8 | 8.5 | 4.4 | 9.9 | 228 |
| `fg0_pam4` | `foveal_gain` 0 and `plastic_age_macula` 4 | 19.2 | 3.47 | 1.04 | 14.6 / 27.9 / 30.9 / 39.1 | 19.9 | 14.2 | 6.6 | 4.5 | 10.1 | 228 |
| `fgneg` | `foveal_gain` -0.45 | 18.5 | 3.28 | 1.11 | 14.1 / 21.5 / 28.6 / 38.4 | 20.4 | 15.1 | 2.8 | 5.6 | 10.1 | 229 |
| `geo_slack` | geometry only: `straighten_diameters` 2, `straighten_min` 0.02 | 23.8 | 2.80 | 1.10 | 15.9 / 32.4 / 38.4 / 48.9 | 25.8 | 17.4 | 13.6 | 4.3 | 9.9 | 230 |
| real | | 14 to 18 described | about 8 (ten generations per 1.2 mm) | 3.5 (one reading) | stand out: 4.5-5.3 / 8.9-10.1 / 11.9-12.6 / 13.7-15.5 | | | spokes: 4.0 | lines that look 20 to 26 um: 4.4 to 5.7 | | |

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

| variant | rules | supplying vessels | lumen at entry / after 1.2 mm (um) | side branches per mm | Strahler drop | rows across 0.6 / 0.8 / 1.0 / 1.2 mm | of 15 um and more on the four circles | of 20 um and more | of 25 um and more on 1.2 mm | straight rows aimed at the fovea on 1.2 mm |
|---|---|---|---|---|---|---|---|---|---|---|
| `base` | none | 23.4 | 27.4 / 14.9 | 2.86 | 1.12 | 15.4 / 31.5 / 37.5 / 48.0 | 4.5 / 11.6 / 21.0 / 25.4 | 1.9 / 4.9 / 12.0 / 16.9 | 9.2 | 14.9 |
| `tthin0` | 1 with share 0 | 21.0 | 28.5 / 16.7 | 3.49 | 1.14 | 13.6 / 24.4 / 31.2 / 40.5 | 5.0 / 11.5 / 18.6 / 23.4 | 2.2 / 6.8 / 10.4 / 16.1 | 9.9 | 8.8 |
| `tthinneg` | 1 with share -1 | 19.2 | 30.0 / 17.0 | 4.14 | 1.21 | 13.9 / 21.9 / 29.4 / 34.0 | 5.6 / 12.0 / 15.1 / 21.5 | 2.9 / 7.6 / 10.4 / 15.4 | 9.8 | 5.4 |
| `fine3` | 2 (gain 3) while developing | 23.5 | 27.8 / 13.9 | 3.31 | 1.15 | 14.5 / 29.2 / 34.0 / 44.9 | 2.6 / 12.0 / 18.6 / 23.8 | 1.0 / 5.6 / 11.8 / 17.0 | 11.0 | 15.4 |
| `fine3_tthin0` | 1 (share 0) and 2 (gain 3) while developing | 22.0 | 28.2 / 15.2 | 3.73 | 1.13 | 13.6 / 24.1 / 28.2 / 35.1 | 4.1 / 10.8 / 16.0 / 20.6 | 2.0 / 7.0 / 10.6 / 15.9 | 10.9 | 8.5 |
| `tthinneg_f15` | 1 and 2 (gain 1.5) while developing | 17.6 | 30.5 / 16.8 | 4.64 | 1.24 | 14.4 / 20.1 / 26.5 / 33.6 | 5.0 / 11.4 / 14.1 / 18.9 | 2.8 / 6.6 / 10.4 / 14.9 | 10.4 | 5.4 |
| `fine3_tthinneg` | 1 and 2 (gain 3) while developing | 18.0 | 31.5 / 15.5 | 4.74 | 1.20 | 12.5 / 19.8 / 24.9 / 32.6 | 5.0 / 10.6 / 14.9 / 18.8 | 2.1 / 7.1 / 10.6 / 14.6 | 11.0 | 4.9 |
| `ref40_f15_tm1_nt` | 3 (gain 1.5) | 17.8 | 31.6 / 14.1 | 5.25 | 1.25 | 14.6 / 21.2 / 24.2 / 28.1 | 5.6 / 12.9 / 13.6 / 17.2 | 3.5 / 9.2 / 11.2 / 13.6 | 10.5 | 6.4 |
| `ref40_f3_tm1_nt` | 3 (gain 3) | 17.9 | 32.0 / 14.5 | 5.28 | 1.27 | 13.8 / 20.2 / 25.2 / 27.2 | 5.1 / 11.4 / 15.6 / 17.9 | 3.1 / 8.9 / 11.4 / 14.4 | 11.4 | 7.1 |
| `ref40_f15_tm1_nt_hold` | 3 (gain 1.5), every vessel of 0.485 mm2 held | 17.8 | 31.4 / 14.6 | 5.02 | 1.24 | 14.5 / 20.6 / 23.9 / 28.5 | 5.9 / 12.4 / 14.2 / 17.0 | 3.4 / 8.6 / 11.1 / 14.1 | 10.5 | 7.1 |
| `ref40_f15_tm1_nt_hold_b03` | 3 (gain 1.5), every vessel of 0.3 mm2 held | 18.9 | 30.5 / 13.9 | 4.75 | 1.19 | 14.6 / 21.8 / 24.8 / 30.4 | 5.6 / 12.5 / 14.5 / 18.2 | 3.4 / 9.0 / 11.1 / 14.5 | 11.4 | 6.6 |
| `ref40_f15_tm1_nt_hold_tq25` | 3 (gain 1.5), held, the whole template from 0.25 mm2 | 19.2 | 30.6 / 12.9 | 4.71 | 1.10 | 14.8 / 20.9 / 26.9 / 31.1 | 6.0 / 13.4 / 17.4 / 20.6 | 3.6 / 9.4 / 13.1 / 16.1 | 12.1 | 8.0 |
| `ref40_f15_tm1_nt_b03` | 3 (gain 1.5), limit 0.3 mm2, not held | 17.8 | 31.5 / 13.6 | 5.17 | 1.23 | 14.6 / 21.5 / 24.0 / 28.1 | 5.8 / 12.9 / 14.6 / 17.5 | 3.5 / 9.2 / 11.8 / 14.0 | 11.0 | 6.9 |
| `ref40_f3_tm1` | 3 (gain 3) with the touch penalty | 17.2 | 31.7 / 24.4 | 5.58 | 1.26 | 13.6 / 21.1 / 23.5 / 27.2 | 6.1 / 11.8 / 15.1 / 17.4 | 3.8 / 8.1 / 11.4 / 14.2 | 10.5 | 7.0 |
| `ref40_f0_tm1_nt` | 3 without the fine law | 12.9 | 32.4 / 16.3 | 5.45 | 1.28 | 14.6 / 22.0 / 31.1 / 32.4 | 7.2 / 12.2 / 16.6 / 19.8 | 4.9 / 8.5 / 12.6 / 15.5 | 11.2 | 5.0 |
| `tthinneg_ref40` | 1 while developing, and 3 (gain 3) | 16.6 | 31.2 / 16.1 | 5.66 | 1.19 | 14.1 / 19.2 / 23.0 / 30.0 | 6.2 / 12.1 / 14.0 / 16.8 | 3.1 / 8.9 / 10.6 / 13.4 | 10.8 | 5.6 |
| real | | 14 to 18 described | | about 8 | 3.5 (one reading) | stand out: 4.5-5.3 / 8.9-10.1 / 11.9-12.6 / 13.7-15.5 | | | 9.6 look 26 um or wider | spokes: 4.0 |

The same variants, the rows that are costs or that the stage cannot move (variants measured before these rows existed are left out):

| variant | rows off a line, um rms: under 15 / 15 to 20 / 20 to 25 / 25 um and more | rows of 20 um and more on 0.8 to 1.2 mm: within 20 degrees of the radius / straight over 200 um | kept length at the 15 um cut (mm/mm2) / artery-vein crossings | the same at a 20 um cut | rows of 25 um and more on 0.45 mm | vessel of 20 um and more within 0.8 mm (mm per eye) / of it round the fovea | the same at 0.8 to 1.5 mm | nearest vessel of 30 um (mm) |
|---|---|---|---|---|---|---|---|---|
| `base` | 4.6 / 3.6 / 3.3 / 2.7 | 0.47 / 0.81 | 4.13 / 20.8 | 2.42 / 4.0 | 0.8 | 1.38 / 0.39 | 12.93 / 1.36 | 0.81 |
| `tthinneg` | 5.3 / 5.1 / 4.7 / 3.4 | 0.43 / 0.70 | 4.14 / 21.0 | 2.41 / 2.8 | 0.4 | 2.12 / 0.59 | 12.41 / 2.16 | 0.78 |
| `tthinneg_f15` | 5.5 / 5.5 / 4.2 / 3.3 | 0.44 / 0.70 | 3.53 / 16.0 | 2.26 / 3.2 | 0.0 | 1.76 / 0.55 | 12.54 / 2.51 | 0.76 |
| `fine3_tthinneg` | 5.8 / 5.0 / 5.3 / 4.1 | 0.44 / 0.66 | 3.38 / 14.2 | 2.20 / 3.4 | 0.0 | 1.72 / 0.54 | 12.45 / 2.22 | 0.80 |
| `ref40_f15_tm1_nt` | 5.7 / 5.4 / 4.4 / 2.4 | 0.49 / 0.78 | 3.47 / 14.9 | 2.28 / 4.9 | 0.6 | 2.26 / 0.60 | 12.18 / 2.28 | 0.59 |
| `ref40_f3_tm1_nt` | 5.3 / 5.3 / 4.0 / 2.7 | 0.51 / 0.77 | 3.27 / 12.1 | 2.20 / 3.1 | 0.8 | 2.09 / 0.53 | 12.00 / 1.78 | 0.64 |
| `ref40_f15_tm1_nt_hold` | 5.6 / 5.2 / 4.3 / 2.6 | 0.51 / 0.77 | 3.46 / 14.2 | 2.27 / 4.2 | 0.6 | 2.36 / 0.65 | 12.03 / 2.12 | 0.58 |
| `ref40_f15_tm1_nt_hold_b03` | 5.2 / 5.5 / 4.0 / 2.6 | 0.47 / 0.79 | 3.43 / 14.6 | 2.27 / 3.5 | 0.9 | 2.21 / 0.55 | 12.02 / 1.80 | 0.59 |
| `ref40_f15_tm1_nt_hold_tq25` | 5.8 / 4.6 / 3.2 / 2.7 | 0.50 / 0.81 | 3.33 / 11.1 | 2.32 / 3.2 | 0.6 | 2.18 / 0.46 | 12.69 / 1.52 | 0.57 |
| `ref40_f15_tm1_nt_b03` | 5.2 / 5.2 / 4.3 / 2.7 | 0.51 / 0.80 | 3.47 / 14.0 | 2.28 / 4.2 | 0.6 | 2.25 / 0.56 | 12.27 / 2.22 | 0.59 |
| `ref40_f0_tm1_nt` | 5.7 / 5.1 / 4.5 / 2.8 | 0.39 / 0.77 | 4.42 / 26.0 | 2.51 / 6.2 | 1.1 | 3.17 / 1.20 | 13.30 / 3.29 | 0.55 |
| `tthinneg_ref40` | 5.0 / 5.8 / 5.1 / 3.6 | 0.41 / 0.69 | 3.39 / 13.5 | 2.24 / 4.6 | 0.5 | 2.28 / 0.62 | 11.95 / 2.26 | 0.67 |
| real | under 15 um: none; lines that look 20 to 26 um wide: 4.4 to 5.7; vessels that stand out: 5.3 | 0.38 to 0.40 / 0.52 (of those that stand out) | 4.4 marked thick (ROSE); 2.8 large vessel (OCTA-500) / 17.2 +- 8.4 | | 0.47 look 26 um or wider | | | |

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

## 3. The cost at fundus scale

The package's own report (`./py.sh -m vivarium_eye_vessels.vnv.report variants/specs/NAME.yaml --output-dir
work/reports/NAME`, run from the copy on the seeds 101 to 108; 4.5 to 6.5 minutes each on the loaded machine)
for the unchanged engine and for four variants, compared row by row (`code/report_diff.py`; every row of
both scorecards for every variant: `tables/report_diff__NAME.md`; the reports themselves: `work/reports/`).
The report of the unchanged copy gives the numbers of `docs/validation.md`, section 3.5 (17 of 49 quantities
beyond one tolerance, 4 beyond two, no statistic with its mean outside the real range). The report says of
itself how it is to be read: diagnostics, no score, a panel decides. Counts of rows are given below because the
report prints them; they add nothing up.

### 3.1 The scorecards

| | unchanged | closing stage `ref40_f15_tm1_nt` | the same holding every vessel of 0.485 mm2 `ref40_f15_tm1_nt_hold` | rule 1 while developing `tthinneg` | rules 1 and 2 while developing `tthinneg_f15` |
|---|---|---|---|---|---|
| anatomy, mean within one tolerance / one to two / beyond two (49) | 32 / 13 / 4 | 34 / 12 / 3 | 33 / 13 / 3 | 31 / 13 / 5 | 30 / 15 / 4 |
| quantities unchanged to the last digit (anatomy / statistics) | | 9 / 1 | 9 / 1 | 8 / 1 | 5 / 0 |
| image statistics with the mean outside the real range (31) | 0 | 1: junctions per DFD 4.298 (range to 4.295) | 0 (junctions per DFD 4.286) | 1: junctions per DFD 4.369 | 1: fovea to the nearest wide vessel 0.581 DFD (range to 0.536) |
| statistics outside the real range per eye (a real eye held out: 3.7) | 6.1 | 5.6 | 5.4 | 5.1 | 5.1 |

**The closing stage (`ref40_f15_tm1_nt`).** Nine anatomical rows move by 0.3 tolerances or more, or by more
than 2.5 standard errors of the difference eye by eye, or change their class:

| quantity | unchanged | variant | shift in tolerances | where the mean stands, before -> after (tolerances from target) |
|---|---|---|---|---|
| vessels over 40 um: distance from the fovea (DFD) | 0.251 | 0.213 | -0.90 | +0.50 -> -0.40 |
| vessels over 60 um: distance from the fovea (DFD) | 0.481 | 0.452 | -0.45 | +2.06 -> +1.61 (a known miss, smaller) |
| arteries over 31 um on the circle round the disc | 10.12 | 9.63 | -0.42 | +0.76 -> +0.33 |
| veins on the circle round the disc, all | 12.50 | 11.75 | -0.42 | +1.26 -> +0.84 |
| veins over 31 um on that circle | 10.38 | 10.00 | -0.34 | +1.81 -> +1.47 |
| labelled centreline per area (DFD per DFD2) | 10.78 | 10.57 | -0.26 (6 se) | +1.60 -> +1.35 |
| artery to nearest vein (DFD) | 0.0802 | 0.0821 | +0.22 (4 se) | +0.08 -> +0.31 |
| unbranched runs (DFD) | 0.1139 | 0.1163 | +0.19 | -1.84 -> -1.65 |
| arc over chord of thin vessels | 1.035 | 1.034 | -0.11 | +1.05 -> +0.94 |

No anatomical row moves by more than 0.6 of the SD between the eight eyes of the unchanged engine (of the
statistics the share of hairpins by 0.8: 0.0008 -> 0.0018, inside the real range). The circle round the
disc (0.4 DFD from its centre) reaches to 2.8 mm of the fovea: the vessels between disc and macula carry
other flows after the stage, and half a vessel per eye falls out of a calibre class there. Of the image
statistics seven move by 0.14 to 0.35 real SDs (centreline density -0.25, mean calibre +0.14, share of
one-pixel strokes -0.17, junctions per DFD +0.24, fovea to the nearest vessel -0.31, the 95th percentile of
the voids +0.21, hairpins +0.35); the mean of the junctions per DFD passes the upper end of the real range by
0.003 (4.212 -> 4.298; 5 of 8 eyes lie outside it before and after).

**The closing stage that holds every vessel of 0.485 mm2 (`ref40_f15_tm1_nt_hold`)** moves the same rows by
a little less: vessels over 40 um 0.251 -> 0.219 DFD from the fovea (-0.75 tolerances, from +0.50 to -0.25),
vessels over 60 um 0.481 -> 0.452 DFD (from +2.06 to +1.61), the counts on the circle round the disc by -0.34
to -0.42 tolerances, the labelled centreline 10.78 -> 10.59 (-0.23; 6 se). Nine statistics move by 0.10 to
0.41 real SDs (centreline density -0.24, mean calibre +0.15, one-pixel strokes -0.15, wide share +0.10,
terminal branches -0.33, fovea to the nearest vessel -0.32, fovea to the nearest wide vessel +0.41 (0.473 ->
0.502 DFD, inside the range), the 95th percentile of the voids +0.16, hairpins +0.34); the mean of none
leaves the real range (junctions per DFD 4.212 -> 4.286, range to 4.295).

**Rule 1 while the eye develops (`tthinneg`).** In the mean almost nothing moves: three anatomical rows
(veins over 31 um at the disc -0.34 tolerances; vessels across the raphe 3.75 -> 4.25, from +0.93 to +1.27;
unbranched runs 0.1139 -> 0.1116 DFD, from -1.84 to -2.02, across the second tolerance) and two statistics
(junctions per DFD 4.21 -> 4.37, the mean outside the real range; fovea to the nearest wide vessel 0.473 ->
0.531 DFD, +0.8 real SDs, at the upper end of the range). But no eye is the eye it was (3.2).

**Rules 1 and 2 while the eye develops (`tthinneg_f15`).** The wide vessels move away from the fovea, where the
engine already misses: nearest labelled vessel 0.107 -> 0.125 DFD (+0.89 tolerances, from +0.14 to +1.03),
vessels over 60 um 0.481 -> 0.538 DFD (from +2.06 to +2.91), and in the drawings the nearest wide vessel 0.473
-> 0.581 DFD (+1.5 real SDs; the mean leaves the real range of 0.277 to 0.536). The fine law makes the macula
dearer to enter for every channel that is still thin while the eye develops, the trunks included. This is a
cost of the fine law as a rule of development, not of the closing stage, which acts when the trunks stand.

### 3.2 The drawings and the vessels themselves

Three measures of how much of an eye is another eye, none of them a statistic of the scorecards.

**Drawings** (`code/render_diff.py`: the drawings that the two reports measured, the same seed in the same
frame; vessel pixels of either drawing without a vessel pixel of the other within 2 px, 42 um, over the vessel
pixels of the unchanged drawing; the tolerance is needed because the labeller's hand is drawn again when the
list of vessels changes):

| | within 1.5 mm of the fovea | 1.5 to 2.4 mm | 2.4 to 4 mm | beyond 4 mm |
|---|---|---|---|---|
| closing stage `ref40_f15_tm1_nt` | 0.49 | 0.29 | 0.039 | 0.015 (the floor of the measure) |
| the same holding every vessel of 0.485 mm2 `ref40_f15_tm1_nt_hold` | 0.46 | 0.27 | 0.033 | 0.016 |
| rule 1 while developing `tthinneg` | 1.10 | 0.73 | 0.37 | 0.35 |
| rules 1 and 2 while developing `tthinneg_f15` | 1.26 | 0.85 | 0.35 | 0.32 |

The vessel pixels within 2.4 mm of the fovea are 6 to 7 % of those of a drawing.

**The vessels a photograph shows** (`code/kept_courses_state.py`, read from the trees themselves of the two
eyes whose growth states were kept, 6001 and 6002: the channels of 0.485 mm2 and more of the unchanged eye,
23.5 um in an eye of average calibre; a channel is a tissue site with the site through which it is perfused):

| variant | distance of the site from the fovea | such channels (two eyes) | same parent site | same parent and still 0.485 mm2 and more | lumen of those with the same parent, variant over unchanged: median (5th to 95th percentile) | lumen within 1 % | channels of 0.485 mm2 and more that only the variant has |
|---|---|---|---|---|---|---|---|
| closing stage `ref40_f15_tm1_nt` | within 1.5 mm | 212 | 0.892 | 0.745 | 1.06 (0.62 to 1.35) | 0.016 | 65 |
| | 1.5 to 2.4 mm | 491 | 0.886 | 0.676 | 0.99 (0.34 to 1.24) | 0.069 | 66 |
| | 2.4 to 4 mm | 981 | 1.000 | 0.950 | 1.00 (0.76 to 1.07) | 0.559 | 26 |
| | beyond 4 mm | 7623 | 1.000 | 1.000 | 1.00 (1.00 to 1.00) | 0.994 | 0 |
| the same holding every vessel of 0.485 mm2 `ref40_f15_tm1_nt_hold` | within 1.5 mm | 212 | 1.000 | 0.788 | 1.04 (0.25 to 1.33) | 0.024 | 61 |
| | 1.5 to 2.4 mm | 491 | 1.000 | 0.721 | 0.97 (0.35 to 1.22) | 0.059 | 49 |
| | 2.4 to 4 mm | 981 | 1.000 | 0.959 | 1.00 (0.82 to 1.07) | 0.560 | 22 |
| | beyond 4 mm | 7623 | 1.000 | 1.000 | 1.00 (1.00 to 1.00) | 0.994 | 0 |
| rules 1 and 2 while developing `tthinneg_f15` | within 1.5 mm | 212 | 0.552 | 0.255 | 0.77 (0.19 to 1.30) | 0.034 | 156 |
| | 1.5 to 2.4 mm | 491 | 0.550 | 0.285 | 0.86 (0.16 to 1.47) | 0.026 | 244 |
| | 2.4 to 4 mm | 981 | 0.779 | 0.645 | 0.99 (0.21 to 1.46) | 0.131 | 337 |
| | beyond 4 mm | 7623 | 0.706 | 0.576 | 0.99 (0.22 to 1.44) | 0.247 | 2738 |

Three things follow.

- **The stage as first built does not leave the vessels of a photograph where they were**: it held a channel
  only while it carried 0.485 mm2, and one in nine within 2.4 mm of the fovea lost its blood to a neighbour and
  moved. `refine_hold` = 1 holds for the whole stage whatever carried 0.485 mm2 when it began: every such
  channel keeps its parent (all 9,307 of the two eyes), at no loss on the rows of section 2 (`..._hold` in the
  tables there). With `refine_below` = 0.3 mm2 as well (18 um; `..._hold_b03`) nothing moves that the most
  sensitive of the fifteen labellers draws at half visibility (19.4 um), and the rows of section 2 give a
  little (rows across 1.2 mm 30.4, supplying vessels 18.9, branches 4.75 per mm).
- **Holding the course is not holding the lumen, and the engine's rules do not allow both.** A lumen is the
  engine's function of the flow, and the flow is the demand that hangs on a channel: a held vessel whose
  tissue a neighbour takes over thins. Within 2.4 mm of the fovea a quarter of the held channels fall below
  0.485 mm2 (some to a tenth of their flow: the 5th percentile of the lumen ratio is 0.25 to 0.35), others
  widen by up to a third, and 110 channels of the two eyes become vessels of 0.485 mm2 that were none. This is
  why the drawing of the macula changes almost as much with the hold as without. Between 2.4 and 4 mm the
  feeders of the macula carry other flows (lumens within -18 to +7 %; 4 % fall below 0.485 mm2); beyond 4 mm
  no channel changes and 99.4 % of the lumens stay within 1 %.
- **Under a rule that acts while the eye develops** nearly half of the channels a photograph shows near the
  fovea are other channels, and 29 % beyond 4 mm as well: the same kind of eye, another eye.

(The same from the node tables of all eight eyes, `code/kept_courses.py`, `work/kept_courses__NAME.md`: there
the geometry moves the foot of a side branch along its trunk by the calibres, so a channel can read as another
although the tree is the same; those shares, 0.86 to 0.87 for the stage as first built and 0.91 to 0.95 for
the hold within 2.4 mm, are lower bounds. Beyond 4 mm they are 1.000 for every form of the stage, and 95 % of
the lumens are equal to the last digit.)

**The two eyes that the tests pin** (`tests/test_retina_engine.py`, seed 11 on the coarse plexus and with the
defaults; `code/pins.py`, `work/pins.json`). The unchanged copy gives both to the last digit. Under any
variant both change, as they must:

| | steps | branch points | terminals | nodes | vessel length (mm) | sums of parent sites (artery, vein) |
|---|---|---|---|---|---|---|
| coarse eye, pinned | 201 | 2750 | 2780 | 40173 | 2789.644 | 5567835, 5513037 |
| coarse eye, `ref40_f15_tm1_nt` | 201 | 2763 | 2794 | 40174 | 2790.574 | 5555715, 5511411 |
| coarse eye, `ref40_f15_tm1_nt_hold` | 201 | 2761 | 2792 | 40178 | 2790.587 | 5563480, 5512375 |
| coarse eye, `tthinneg_f15` | 201 | 2737 | 2778 | 40212 | 2791.911 | 5570664, 5577549 |
| default eye, pinned | 217 | 3499 | 3533 | 60377 | 3396.986 | (not pinned) |
| default eye, `ref40_f15_tm1_nt` | 217 | 3526 | 3562 | 59752 | 3373.657 | |
| default eye, `ref40_f15_tm1_nt_hold` | 217 | 3529 | 3565 | 59777 | 3375.076 | |
| default eye, `tthinneg_f15` | 217 | 3528 | 3564 | 60102 | 3386.612 | |

The landmarks, the tissue sites, the planned zone and the flow at the root do not change under any of the
rules of section 2.2 (the anatomy and the mesh are drawn before any rule of this study acts, and no rule draws a random number
while the eye develops; the stage draws its own after development has ended).

**How long development takes.** The closing stage changes no day of development (it follows the last step):
211 to 255 steps on the eyes 6001 to 6008, eye by eye as before. The rules that act while the eye develops leave the mean within three
days (227 to 230 on the eyes 6001 to 6008 against 230; `wave0`, a probe, 201). The stage costs 1.2 processor
seconds per eye (7.75 against 6.53 s for growth alone, two eyes grown in turn in one process:
`code/time_stage.py`), a fifth more.

## 4. The gain at OCTA scale

3 mm networks of the eyes 6001 and 6002 at the fovea, built by this study's copy of the bed generator
(`bed_proto/`, the snapshot, checksums equal) on the trees of the unchanged engine, of the closing stage as
first built (`ref40_f15_tm1_nt`), of the stage that holds every vessel of 0.485 mm2
(`ref40_f15_tm1_nt_hold`, the best variant) and of the rules that act while the eye develops
(`tthinneg_f15`), and measured by the harness's quick table (`harness/measure.py PREFIX --quick`: AngioVue
3 mm, form VL, one acquisition, the network part; no flow rows). `code/octa_step.sh`; the harness's own table
of every network is `work/harness_out/NAME_SEED.md`, all rows of all of them side by side in
`tables/octa_two_eyes.md`. The bed generator took the changed trees without a change (16 to 33 s a field).
Cells are the mean of the two eyes (each eye in brackets where it matters); "real" is the harness's (ROSE-1
training folders, 30 scans, numbers only; Ma et al. 2021). By the harness, one acquisition scatters by 1 to 3
per circle for the counts of lines, by 0.5 to 1.6 for spokes and by 0.010 to 0.023 for the closed share at
equal length, and in quick mode less than three such SDs between two networks is nothing.

**Pictures, lines on circles of 0.6 / 0.8 / 1.0 / 1.2 mm:**

| row | real | unchanged trees | closing stage `ref40_f15_tm1_nt` | the same holding every vessel of 0.485 mm2 `..._hold` | rules while developing `tthinneg_f15` |
|---|---|---|---|---|---|
| bright lines at or above 0.50 of the plateau | 9.5 / 15.2 / 18.2 / 20.0 (+- 2.7 to 4.1) | 7.5 / 23.0 / 25.5 / 45.0 | 9.0 / 19.5 / 16.0 / 24.0 | 10.0 / 18.0 / 18.5 / 28.0 | 6.0 / 17.5 / 17.5 / 26.0 |
| bright lines at or above 0.60 | 5.6 / 10.4 / 12.7 / 14.9 (+- 1.9 to 2.8) | 4.0 / 12.5 / 17.0 / 28.0 | 2.0 / 14.0 / 13.5 / 17.0 | 4.0 / 12.5 / 13.5 / 18.0 | 5.0 / 9.0 / 13.0 / 18.0 |
| spokes among all crossings (straight over 200 um, within 20 degrees of the radius) | 0.8 / 1.7 / 2.7 / 4.0 (+- 0.8 to 2.0) | 1.5 / 3.0 / 8.0 / 12.5 | 1.0 / 1.5 / 7.5 / 4.5 | 1.0 / 1.0 / 8.0 / 5.5 | 0.0 / 1.5 / 3.0 / 5.5 |
| straight radial lines (3 um rms from a line over 150 um) | 0.5 / 0.7 / 1.6 / 2.1 (+- 0.9 to 1.6) | 1.0 / 3.0 / 5.5 / 7.5 | 0.5 / 1.0 / 7.0 / 5.0 | 0.0 / 1.0 / 6.0 / 5.0 | 0.0 / 0.5 / 1.5 / 2.5 |
| vessels that stand out from the local bed | 5.3 / 10.1 / 12.4 / 13.7 (+- 2.3 to 3.1) | 3.5 / 11.5 / 15.0 / 23.5 | 4.5 / 15.5 / 15.0 / 17.5 | 5.5 / 12.5 / 12.5 / 17.0 | 3.5 / 14.5 / 15.5 / 21.0 |
| of those on 1.2 mm, 26 um and wider in apparent width | 9.6 | 9.0 | 9.5 | 10.5 | 12.0 |

**Pictures, the layout of the bed (the rows at equal length of line first):**

| row | real (SD between eyes) | unchanged trees | closing stage `ref40_f15_tm1_nt` | the same holding every vessel of 0.485 mm2 `..._hold` | rules while developing `tthinneg_f15` |
|---|---|---|---|---|---|
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.285 (0.260; 0.311) | 0.268 (0.282; 0.254) | 0.314 (0.332; 0.295) | 0.236 (0.261; 0.211) |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.405 (0.376; 0.435) | 0.368 (0.345; 0.392) | 0.400 (0.390; 0.410) | 0.395 (0.395; 0.394) |
| largest piece at 15 mm/mm2 | 0.110 (0.042) | 0.148 (0.124; 0.172) | 0.138 (0.132; 0.143) | 0.147 (0.140; 0.154) | 0.187 (0.174; 0.200) |
| alignment between strands | 0.187 (0.105) | -0.195 (-0.212; -0.178) | -0.183 (-0.208; -0.158) | -0.169 (-0.166; -0.173) | -0.178 (-0.167; -0.189) |
| length of line at 0.5 W (mm/mm2; a fixed share of white) | 7.6 (1.3) | 8.3 (8.8; 7.8) | 6.9 (7.0; 6.8) | 6.8 (6.8; 6.9) | 7.1 (7.7; 6.4) |
| rater's closed share (a fixed share of white; a switch) | 0.008 (0.006) | 0.191 (0.208; 0.174) | 0.117 (0.135; 0.098) | 0.115 (0.139; 0.090) | 0.076 (0.096; 0.056) |

**Network (the harness's counts on the three-dimensional network):**

| row | real, or what is published | unchanged trees | closing stage `ref40_f15_tm1_nt` | the same holding every vessel of 0.485 mm2 `..._hold` | rules while developing `tthinneg_f15` |
|---|---|---|---|---|---|
| drawn pieces across the circles of 0.6 / 0.8 / 1.0 / 1.2 mm, all | (stand out: 4.5-5.3 / 8.9-10.1 / 11.9-12.6 / 13.7-15.5) | 13.0 / 32.5 / 35.0 / 51.0 | 11.5 / 22.5 / 23.5 / 25.5 | 11.0 / 21.5 / 23.0 / 28.5 | 11.0 / 24.0 / 25.0 / 34.5 |
| of 15 um and more |  | 3.5 / 9.5 / 18.0 / 25.5 | 2.5 / 13.0 / 14.0 / 18.0 | 3.5 / 11.5 / 13.5 / 17.5 | 3.5 / 11.0 / 14.0 / 17.5 |
| supplying vessels; arterial | 14 to 18; 7 to 9 (two abstracts) | 23.5; 12.0 | 17.0; 7.5 | 17.5; 8.0 | 16.5; 8.0 |
| side branches per mm of a supplying arteriole: drawn; everything that leaves it | about 8 if a generation is a side branch | 3.0 / 9.3 | 5.3 / 12.2 | 4.6 / 11.9 | 5.2 / 9.9 |
| generations per 1.2 mm: forks with a drawn branch; of any kind | about 10 (Yu 2010, abstract) | 3.5 / 8.7 | 6.3 / 11.6 | 5.5 / 10.9 | 6.2 / 10.2 |
| Strahler: dropped among drawn vessels; at entry; at entry with the network's own arterioles | 3.5 (one reading) | 1.2 / 2.2 / 3.3 | 1.4 / 2.8 / 3.8 | 1.4 / 2.8 / 4.0 | 1.4 / 2.4 / 3.6 |
| drawn length in the ring of 0.5 to 1.4 mm: all; under 15 um; under 20 um (mm/mm2) | the experiment: 7 to 8 mm/mm2 of drawn vessel close the picture | 7.45 / 4.23 / 5.67 | 7.23 / 4.02 / 5.13 | 7.20 / 4.01 / 5.08 | 6.95 / 3.86 / 4.96 |
| labels at 15 um: kept length (mm/mm2) | 4.4 marked thick (ROSE); 2.8 large vessel (OCTA-500) | 4.06 (4.18; 3.95) | 3.53 (3.72; 3.34) | 3.51 (3.72; 3.30) | 3.42 (3.44; 3.40) |
| labels at 15 um: artery-vein crossings | 17.2 +- 8.4 | 16.0 (11; 21) | 16.0 (16; 16) | 15.0 (14; 16) | 14.5 (16; 13) |
| bifurcations: every branch kept; the parent kept | 80.5 +- 18.5 marked | 42.5 / 102.5 | 48.0 / 134.0 | 47.0 / 131.0 | 41.0 / 126.0 |
| crossings of drawn arteries and veins whose lumens overlap in depth | 0 (G4) | 0.0 (0; 0) | 0.5 (0; 1) | 0.0 (0; 0) | 0.0 (0; 0) |
| places on drawn arteries per mm2; share on arteries under 15 um; under 20 um | no measurement | 36.8; 0.889; 1.000 | 35.0; 0.883; 1.000 | 33.6; 0.885; 1.000 | 33.0; 0.911; 1.000 |
| shortest way from a drawn artery to a drawn vein through the superficial bed (mm): median / 95th percentile / longest | no whole way measured | 0.48 / 0.95 / 1.62 | 0.49 / 0.92 / 1.42 | 0.51 / 0.94 / 1.47 | 0.53 / 0.96 / 1.60 |

What this says, row by row:

1. **The long bright lines on the outer circles come down to the real numbers.** Bright lines at 0.50 of the
   plateau on the 1.2 mm circle: 45 on the unchanged trees, 24 to 28 on the changed ones, 20.0 +- 4.1 in real
   pictures; at 0.60: 28 against 17 to 18, real 14.9 +- 2.8; spokes there 12.5 against 4.5 to 5.5, real 4.0 +-
   2.0. These differences (17 to 21 and 10 to 11 lines against an SD of 1 to 3 for one acquisition, 7 to 8
   spokes against 0.5 to 1.6) are in both eyes. On the 1.0 mm circle the bright lines fall as well (25.5 ->
   16.0 to 18.5 at 0.50; real 18.2); on 0.6 and 0.8 mm little moves.
2. **The straightness of the trunks shows in the picture as the node tables said it would**: straight radial
   lines 5.5 / 7.5 on the two outer circles with the unchanged trees, 7.0 / 5.0 and 6.0 / 5.0 with the closing
   stage (which holds the trunks), 1.5 / 2.5 with the rules that act while the eye develops (real 1.6 / 2.1).
3. **The layout of the bed does not change**: the closed share at equal length stays three times the real one
   (0.285 on the unchanged trees; 0.268, 0.314 and 0.236 on the changed ones; real 0.089), and the alignment
   between strands stays negative (-0.17 to -0.20 against +0.19). With the stage it is 0.268 without the hold (0.282; 0.254) and
   0.314 with it (0.332; 0.295): in eye 6001 higher than on the unchanged trees by three SDs of an acquisition
   and more, in eye 6002 lower; nothing that points to a gain. For the rules while developing it is lower in
   one eye of two (0.311 -> 0.211) and equal in the other. The reason is in the network rows: the drawn length
   of the superficial ring is nearly what it was (7.45 -> 7.23, 7.20 and 6.95 mm/mm2; under 15 um 4.23 -> 4.02,
   4.01 and 3.86). A change of the trees moves the thin vessels from long ways towards the fovea into short
   branches; it does not take them away, because the trees still carry the blood of every tissue site down
   to rows of three sites. What the continuity experiment found to close the picture (the drawn length under
   15 to 20 um, with the bed of the nerve fibre layer) is therefore still there, and so is the bed's own
   pattern. This part of the tell is not the growth engine's to mend; it belongs to how the network draws the
   thin rows and lays the beds.
4. **Labels**: the kept length at the 15 um cut falls from 4.06 to 3.4 to 3.5 mm/mm2 (graders mark 4.4); the
   crossings stay (16; 16, 15 and 14.5; real 17.2 +- 8.4); bifurcations with a kept parent rise from 102 to 126
   to 134 (80.5 +- 18.5 marked, by another definition).
5. **Where the beds hang**: the share of feeding places on arteries under 15 um stays at 0.88 to 0.91 and the
   ways through the bed are as long as before (median 0.48 to 0.53 mm). The dependence of the bed generator
   on the thin twigs is neither helped nor hurt in these rows; its flow was not solved here.
6. **One fault, of the first form of the stage only**: in eye 6002 its network has one crossing of a drawn
   artery and a drawn vein whose lumens overlap in depth (the specification's G4 asks for none; the bed
   generator lays the depths). The stage that holds the vessels of a photograph has none in either eye.

## 5. What it would take to bring the closing stage into the package

**Code** (`variants/engine_study.patch`: one file, `retina/plexus.py`, 230 lines added, 22 removed; written for a study, not
yet in the form of the package):

- parameters: for the stage alone eleven (`fine_gain` 1.5, `fine_q` 0.25 mm2, `fine_power` 2, `fine_reach`
  (1.5, 2.4) mm, `refine_rounds` 40, `refine_below` 0.485 mm2, `refine_template` -1, `refine_touch` 0,
  `refine_carry` (0.1, 0.2, 0.4) mm2, `refine_hold` 1, and `template_q` 0.485 mm2); `fine_during` and
  `template_thin` only if the rules that act while the eye develops are to stay available. `PARAMS` grows
  from 124 to 135 or 137 entries; `refine_carry` joins `carry_levels` among the lists of any length;
- the foveal part of the template per edge, kept in the mesh (`_foveal_log`, `mesh["foveal_log"]`);
- `_edge_gradient` with two optional arguments, handed through `_flows_and_pressures`, `_update`, `_attach`
  and `_remodel` (with both None these are the functions of the package);
- `_refine(state)`, called first in `_finish`, before the engine's own closing step (so that a venous vessel
  that the stage has put into the plexus edge of an arterial one is taken out by the step that exists);
  the state gains `study`, `study_closing` and `refine_moved`, none of them part of the interface;
- nothing in `geometry.py`, `network.py`, `dataset.py` or the components: the defaults of `RetinalVasculature`
  are generated from `PARAMS`, and the reports of this study ran through Vivarium with the new parameters in a
  model specification (`variants/specs/`). The node table has the columns it had: the dataset format stays
  version 1.

To do before it is package code: names that say what the things are (not "study"), black and isort (not run on
the copy), the parameter comments checked against `docs/model.md`, and tests: with the stage off the two
pinned eyes as they are; with it on, every system one tree with one root, flows equal to the demand that hangs
on a channel, a channel of `refine_below` and more at the start of the stage with the parent it had
(`refine_hold` 1), every site beyond `fine_reach` with the parent it had, no vessel of 0.485 mm2 in the plexus
edge of one of the other system, the same eye through `simulate run` and `network.generate`, and a pinned eye
of the stage.

**Two ways to take it, and what each asks to be run again.**

*A. As a stage that is off by default* (`refine_rounds` 0 in `PARAMS` and in `model_spec.yaml`; the OCTA
pipeline switches it on). The engine of the package stays, to the last bit, the engine that the fourth panel
judged with the two changes that `CLAUDE.md` names: checked here on eyes 6001 and 6003 and on the two pinned
eyes (`work/pins.json`, rows "base"). To run again: the test suite (682 tests; the pins hold), `black` and
`isort`; and the documents get a paragraph (`docs/model.md` 4.7 and 6, `CLAUDE.md`: 124 parameters, the state).
Nothing of `docs/validation.md` changes, no panel is owed. The price: an eye then has two node tables that
differ within 2.4 mm of the fovea (section 3.2 says by how much), and a dataset must say which one its
pictures were made of; a fundus drawing and an OCTA field of one eye would not show the same thin vessels
at the macula.

*B. As the default* (every eye of the package changes within 2.4 mm of its fovea, and by a few per cent in
the lumens of the vessels that feed the macula out to 4 mm). To run again, in this order:

1. the two pinned eyes measured again (`THE_EYE_OF_THE_SEED`, `THE_DEFAULT_EYE_OF_THE_SEED`; section 3.2 has
   their new numbers for the stage as built here) and the whole test suite;
2. `vnv_report` on the seeds 101 to 108 and on the thirty seeds (`docs/validation.md` 3.5 and 3.6: every
   table of results; here only eight seeds were run), and the robustness of 3.4 (thirty eyes through Vivarium
   and through `network.generate`, no warning, `shared_edges_left`);
3. the screen for a vein left in the edge of an artery (two screens of 1,000 seeds, `docs/model.md` 4.7): the
   stage runs before that step and may hand it other edges; here none of the eyes 6001 to 6008 and neither
   pinned eye has one under any form of the stage, and the logs of the reports carry no warning;
4. the calibration of the spread between eyes (`docs/validation.md` 3.7, 120 eyes: `eye_caliber_sd` 0.055 was
   set so that the vessel area of drawings differs as between real masks; the stage moves twigs across the
   calibre at which a labeller stops near the macula) and the check of the twig anchor (23.5 um);
5. a fifth blind panel on fundus drawings, with seeds nobody has seen (`vnv_blind_panel`): the four panels
   judged the engine without the stage, and 46 to 49 % of the vessel pixels of a drawing within 1.5 mm of the
   fovea have no partner within 42 um (section 3.2), with the hold as without. The macula is the third thing the judges of panel 4
   named ("a sunburst of forked twigs, brooms and long ruler-straight twigs round a round free zone"), so a
   panel may also find a gain there; nothing here shows one. The judges of all four panels were AI vision
   models;
6. the documents and figures: `docs/model.md` (4.7, 6, 10 and every count of nodes, branch points and length
   in 5.1 and 8), `docs/validation.md` (3.4 to 3.8, 4.4 and 4.8: which engine was judged), `CLAUDE.md`
   ("the engine in the package is the one that the fourth blind panel judged, with two things changed": a
   third), the contact sheet and the growth film, and a note for datasets already given out (the seeds 2001
   to 2012 are other eyes at the macula);
7. everything of the OCTA work that was measured on the eyes as they are: the label table of section 4 of the
   capillary specification (4.1 mm/mm2 and 20.8 crossings at 15 um become 3.46 mm/mm2 and 14.2 crossings by the same count on the same eight eyes), the places where the
   beds hang on the trees and the flow solve of each bed generator, the harness's start table, and the
   experiments on the eyes 6001 to 6008.

**What could go wrong.**

1. *A wide vessel along the zone, or round the fovea.* The first form of the stage laid rings of 30 um at
   0.5 mm; the form kept here turns only thin channels, and still 18 % of the vessel of 20 um and more between 0.8 and 1.5 mm of the fovea run round it, against 10.5 % (2.1 of 12.0 mm against 1.4 of 12.9), and 2.4 mm of such vessel lie within 0.8 mm of the fovea against 1.4. A count across circles rewards a
   ring. This needs eyes on pictures before anything else: I looked at drawings of the node tables of two
   eyes (`sheets/eye6001_finalists.png`, `sheets/eye6002_finalists.png`; an AI vision model's reading, seen by
   nobody else): the sunburst is gone and the trunks carry combs of short branches; in eye 6001 a vein of
   about 25 um runs along the upper rim of the zone for about 1 mm under `ref40_f15_tm1_nt`. The dial is
   `template_q`: with 0.25 mm2 (`..._hold_tq25`) 12 % of the wide vessel at 0.8 to 1.5 mm run round the fovea,
   and a part of the gain is given up (31.1 rows across 1.2 mm, 4.71 branches per mm, 8.0 straight rows aimed
   at the fovea).
2. *Fewer trunks carry the same blood to the zone*, so vessels of 30 um come to 0.6 mm of the fovea instead
   of 0.8 mm. The tissue of the engine asks for as much blood beside the zone as 1.3 mm from it (the mesh of
   the macula is equally dense up to the zone); a real inner retina thins on the foveal slope. A demand that
   falls towards the zone would take the blood out of these vessels; it changes the tissue sites and with
   them every eye, and was not tried.
3. *The labels lose length*: the rows of 15 to 20 um are what the stage gathers into trunks, and they are a
   sixth of what a cut at 15 um marks (4.13 -> 3.46 mm/mm2; graders mark 4.4). The cut of the labels would
   have to be set again on the new trees (section 4 of the specification).
4. *The beds hang on the thin twigs* (nine tenths of the feeding places of the bed generator lie on arteries
   under 15 um). The stage moves those twigs: the flow rows of every bed generator are to be judged again
   (section 4 has what the harness's quick table shows on two eyes; it has no flow rows).
5. *Three numbers are not calibrated*: the gain (1.5 and 3 were run), `fine_q` (0.25 mm2 only), the reach
   (1.5 and 2.4 mm only). They were chosen by counts on node tables of eight eyes, not by pictures, as the
   coordinator's note 4 asks; a fit to picture rows is still to do, with the instrument that is being fitted.
6. *The seam at 1.5 to 2.4 mm.* Inside, thin vessels are combs on few trunks; outside they are the engine's.
   A 6 mm field shows both. The law fades smoothly; nobody looked at a 6 mm field.
7. *The straightness of the trunks stays* (77 % of the rows of 20 um and more straight over 200 um; unchanged 81 %; real 52 %):
   the stage holds them. Only a rule that acts while the eye develops bends them (66 to 70 %), at the price of
   section 3.

## 6. Limits

- **Eight eyes for the trees, eight other eyes for the fundus scorecards, two eyes for the OCTA step, one
  acquisition of one device.** The SD between eyes is in `work/scan/NAME.json` beside every mean (for the rows
  across the 1.2 mm circle 3.6 in the unchanged eyes; for the supplying vessels 2.6); differences of one or two between variants
  on one circle are within it. The thirty seeds of `docs/validation.md` were not run.
- **Counts on a node table are not counts on a picture.** The real numbers on circles are vessels that stand
  out from the bed in pictures, by a counter that depends on the bed and on the instrument; "14 to 18 supplying
  vessels" and "ten generations, 3.5 orders" are read from two abstracts, and neither is a count on a circle
  (the verification's statement). No row of this study was fitted to how bright a thin vessel looks.
- **The Strahler row cannot be met on this mesh** (section 1): every variant stays at 1.1 to 1.3.
- **The rules are devices.** That thin channels do not follow the foveal template, and that a capillary-level
  channel of the macula conducts worse than elsewhere, have no measurement behind them here; they stand beside
  the engine's other prescribed fields (`docs/model.md`, section 9). Their numbers are not calibrated
  (section 5, what could go wrong, 5).
- **Looked at by an AI vision model only**: three sheets of drawings of node tables (`sheets/`), two eyes. No
  person and no panel saw a picture of a changed eye, at fundus scale or at OCTA scale. The fault of the first
  form of the stage was found by such a look and by no count.
- **The measure "running round the fovea"** (a row more than 60 degrees off the radius) was made after that
  fault; what its real value is, I do not know. Real vessels that stand out lie within 20 degrees of the
  radius in 38 to 40 % of the crossings (the verification), so most real vessels of that size are oblique; a
  share that runs round the fovea is not published in what I read.
- **The OCTA step** used the snapshot of the bed generator (version 1; a second version exists) and the
  harness's quick mode: no flow rows, no rule test, AngioVue only, the instrument at its start values while it
  is being fitted. The harness's rows at equal length of line are the ones to read; rows at a fixed share of
  white are not (harness README, section 3).
- **The comparison of drawings** has a floor of 1.5 % (the labeller's hand is drawn again when the list of
  vessels changes) and a tolerance of 42 um; it is my measure, tested on nothing but these reports.
- **Not tried**: a stage in which a thin channel may move only within the territory of the vessel of
  0.485 mm2 that it hangs on (then the lumens of a photograph would stay as well as its courses, and the gain
  would be what can be had inside each territory); a demand that falls towards the zone; a finer mesh in the macula (which would lift the limit
  on orders and change every eye); look-ahead sweeps below 0.5 mm2 while the eye develops; the stage on the
  coarse plexus beyond the pinned eye; the stage outside the macula (the thin vessels of the rest of the eye
  are the engine's shortest ways too, and a 6 mm or a disc field will show them); a fit of the gain, of
  `fine_q` and of the reach.
- **The copy is study code**: one file changed, not formatted with black, names to be changed (`fine_gain`
  beside the package's `fine_axes` and `fine_twigs` reads badly), no tests of its own beyond the check that
  the defaults give the pinned eyes.
- **Unverified**: everything in this answer is one agent's work of three hours; nobody checked it. Numbers of
  colleagues that I pass on are named with their source; the harness, the bed generator and the verified
  counters were used as they lie and not changed.

## 7. Files

All under `engine/`.

| what | where |
|---|---|
| this answer; the running log | `engine_answer.md`; `log.md` |
| the copy of the package source (one file changed: `retina/plexus.py`) | `src/vivarium_eye_vessels/` |
| the patch against the pinned source (`wt/engine_pin/src`); applied to the pinned `plexus.py` it gives the copy's (checked with `patch` and `cmp`) | `variants/engine_study.patch` |
| the variants as parameter files; as model specifications for `simulate run` and `vnv_report` | `variants/NAME.json`; `variants/specs/NAME.yaml` |
| one process of the study (the copy first on the path, one thread, `nice -n 15`) | `py.sh` |
| grow and measure a variant on eyes 6001 to 6008; the measures; the tables | `code/scan.py`; `code/macstats.py`; `code/tab.py` (`tables/all_rows_*.md`), `code/answer_tables.py` (`tables/table_2_*.md`) |
| the defaults give the pinned engine's eyes | `code/same_as_pinned.py` |
| the two pinned eyes under a variant | `code/pins.py`, `work/pins.json` |
| two reports side by side; two sets of drawings pixel by pixel | `code/report_diff.py`, `tables/report_diff__NAME.md`; `code/render_diff.py`, `work/render_diff__NAME.json` |
| do the vessels of a photograph keep course and lumen: from the trees (exact, two eyes); from node tables (eight eyes, a lower bound) | `code/kept_courses_state.py`, `work/kept_state__NAME.json`; `code/kept_courses.py`, `work/kept_courses__NAME.md` |
| the OCTA step (bed generator on the trees of a variant, the harness's quick table) | `code/octa_step.sh`, `code/keep_eye.py`, `code/build_field.py`, `code/octa_table.py`; `work/harness_out/`, `tables/octa_two_eyes.md` |
| drawings of node tables near the macula | `code/draw.py`, `sheets/` |
| seconds of the stage | `code/time_stage.py`, `work/time_stage.log` |
| the reports of the package's command (summary, scorecards per eye, drawings, node tables) | `work/reports/base`, `.../ref40_f15_tm1_nt`, `.../ref40_f15_tm1_nt_hold`, `.../tthinneg`, `.../tthinneg_f15` |
| per variant: the numbers of every eye and their means; the node tables of the eyes | `work/scan/NAME.json`; `work/nodes/NAME/` (kept for `base`, `ref40_f15_tm1_nt`, `ref40_f15_tm1_nt_hold`, `tthinneg`, `tthinneg_f15`; those of the other variants were deleted after measuring and are grown again by `code/scan.py`) |
| growth states of the eyes 6001 and 6002 | `work/eyes/base`, `work/eyes/ref40_f15_tm1_nt_hold` (those of `ref40_f15_tm1_nt` and `tthinneg_f15` and the eight networks of the OCTA step, 9 MB each, were deleted after measuring: `code/keep_eye.py` and `code/octa_step.sh` make them again) |
| the study's copy of the bed generator (the snapshot, unchanged) | `bed_proto/` |
| `code/patch_engine.py` | the first form of the code changes, superseded by the patch; kept as the record of what was applied first |

To repeat a row: `./py.sh code/scan.py variants/NAME.json` (eight eyes, 1.5 to 3 minutes; with the node tables
kept it only measures), then `./py.sh code/tab.py base NAME`. To repeat a report:
`./py.sh code/mkspec.py NAME; ./py.sh -m vivarium_eye_vessels.vnv.report variants/specs/NAME.yaml --output-dir
work/reports/NAME; ./py.sh code/report_diff.py work/reports/base work/reports/NAME`. To repeat the OCTA step:
`code/octa_step.sh "6001 6002" base NAME`.
