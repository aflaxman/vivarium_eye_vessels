
## 2. The layer model (built; from units)

The layer model is package code with tests (`layers.py`, `docs/model.md` 12.2). 2.1 and 2.3
are version 2's text, with the two places corrected in which the base departs from it (the
distance from the external limiting membrane to Bruch's membrane, which the base fitted to
its source again, and the blend of the sheets of bed 0, 20 um where version 2 had 10). 2.2
and 2.4 are rewritten for the grown pattern. With the traits of one eye given, the built model
returns the layers of the prototype's model to the last bit: every thickness, every boundary
of the inner retina and the lines about the fovea (`v3/checks/c04_layers.py`: 25,000 places
and 720 directions in each of three eyes; largest difference 0.0). The traits themselves are
others (2.3).

<<V2:448-502>>

### 2.2 Where each bed is, how much of it is asked for, and how deep

Three things are said of a bed at a place p, by three methods of `Layers` (built):
`bed_present(b, p)`, whether the bed is there at all; `bed_length(b, p)`, the length of vessel
per area that is asked for, L_b(p), with a value at every place; and `bed_depth(b, p)`. The
grown pattern reads the second and the ingredients of the third. Where a bed ends it reads as
a polygon (2.4, item 3), because growth needs the distance from an edge and not only the side
of it.

F(r) = smoothstep((r - 0.9) / 0.6): 0 on the foveal slope, 1 where its rules no longer apply
(`foveal_reach`). `inner_um` is the inner retina in um. n_1, n_2, n_3 are tissue-fixed noises of
unit variance, one per bed (wavelengths 0.06 to 0.25 mm; `Layers.depth_noise`). d_c is the
distance from the disc centre in disc radii.

**How much.** For beds 1 to 3:

L_b(p) = `length`_b x *density* x *density_bed*_b x fall_b(p) x g_b(p)^`rise_power`_b

- `length_svp`, `length_icp`, `length_dcp` = 26.9, 23.6, 21.7 mm/mm2: the lengths measured at
  2 mm nasal (Chan 2012). They are what growth is asked for; what it leaves is calibrated by
  the drive of each bed (3.1, step 2). (Version 2 and the base: 28.0, 26.0, 22.5, the values
  of the honeycomb.)
- fall_1: 1 to 2.5 mm, 0.77 at 4, 0.50 at 8, 0.36 at 10, 0.30 from 13 mm; fall_3: 1 to 2.5 mm,
  0.88 at 4.5, 0.79 at 8, 0.66 at 10, 0.60 from 13 mm; linear between (Lavia 2020,
  Torres-Villaros 2026). fall_2 = exp(-(e / 0.685)^2.2), e = hypot(x / a_x, y / a_y) with a_x =
  7.9 mm temporal of the fovea (x < 0) and 10 mm nasal, a_y = 8.5 mm superior (y > 0) and 7.0
  mm inferior.
- **The fill-in.** g_b = least + (1 - least) smoothstep((inner_um - *t_crit* - start) / span),
  then g_b + (1 - g_b) F, with (least, span, start) = `rise_svp` (0.30, 60, 0), `rise_icp`
  (0.25, 60, 2), `rise_dcp` (0.25, 60, 32) and `rise_power` = (0.75, 0.5, 0.5). Version 2 had
  (0.15, 45, 0), (0.4, 40, 20), (0.4, 40, 32) with the square root of a mesh of cells for
  every bed. Set on: the superficial values on eyes 6001 to 6008 against the published profile
  near the zone (targets B2, B3); the two deeper beds on pictures of deep slabs beside real
  scans (a hollow with a soft edge) and on the published width of the intermediate zone (522
  +- 120 um). Measured: beds 1 and 2 at 300 to 400 um 34.6 +- 9.6 mm/mm2 (35 +- 20 % asked);
  the first 200 um over the plateau 0.89 +- 0.06 (0.78 +- 0.08 asked: near).
- The pattern multiplies L_b by two fields of its own, a patchiness and, for the superficial
  bed, a dip round the zone (3.2, step 5).
- fall_b and g_b are also read alone, by the places of 5.1 (fall_1^2 x g_1, the number of
  points of a mesh of cells that version 2 counted in; fall_2^2): `Layers.fall(b, x, y)` and
  `Layers.filled(b, x, y)` (new; g_b before the power).

For bed 0 `bed_length` is as built: all sheets together 30 (1 - exp(-(nfl_um - 17.9) / 24)),
0 below 17.9 um. The rule of 3.6 reads it; the rule that the port carries in its place has a
count of its own.

**Where.** `bed_present` is as built: bed 1 outside the outline of the zone, beds 2 and 3
outside the smooth lines on which the inner retina is `rise_icp[2]` = 2 um and `rise_dcp[2]` =
32 um thicker than *t_crit*, all three outside `disc_edge` = 1.0 disc radius; bed 0 as in 3.6.
Beds 2 and 3 are present everywhere outside their line, also where the retina far from the
fovea is thinner than that. The pattern does not ask `bed_present`. Its edges are the polygons
of 2.4 with a ragged margin (3.2, steps 3 and 7), which lie within the wobble of the smooth
lines; at the nerve head it has three numbers of its own: no tip enters within 0.98 disc
radii, a pathway whose terminal lies within 1.02 has the superficial kind only, and no place
of a deeper bed lies within 1.03. A subclass of `Layers` that takes a bed away from a region
has to lower `bed_length` there, which is what growth reads (untested).

**Where a bed is too thin to be grown.** No seed stands and no place of the second wave sends
a tip where L_b < `least_length` = 3 mm/mm2 (3.1); tips still grow in from beside. A pathway
meets the intermediate bed only where fall_2^2 > 0.04 (e < 0.85: 7.0 mm on the
temporal-superior diagonal). Within the fine part of the retina only the intermediate bed
comes that low: its asked length is below 3 mm/mm2 from about e = 0.95. What the grown bed
looks like there has not been built: every field measured lies at the fovea (target C3: not
measured for this pattern).

**How deep.**

| Bed | Depth |
|---|---|
| nerve fibre layer (0) | as built: with s_1 and s_2 the ramps of 20 um about 62 and 125 um of layer, sheet 0 at 0.62 - 0.24 s_1 - 0.11 s_2 of the layer, sheet 1 at 0.78 - 0.23 s_2, sheet 2 at 0.83; never above 10 um under the ILM nor below 4 um above the NFL/GCL border. The rule that the port carries has a level of its own (3.6) |
| superficial (1) | level = clip(0.15 + 0.75 smoothstep((gcl_um - 15) / 25) + 0.18 n_1, 0.1, 1.05); sheet = z_nfl_gcl + level gcl; depth = (1 - w_1) `one` + w_1 sheet. This is `bed_depth(1)`; the pattern lowers it under drawn vessels (3.2, step 2) |
| intermediate (2) | the bed has a thickness: from top = z_gcl_ipl + 0.6 ipl to bottom = z_ipl_inl + 0.45 inl (`icp_limits`). `bed_depth(2)` is a line in it, z_ipl_inl + (1.5 + 5 n_2) um held between the two; the pattern puts every node on one of two levels between them (3.2, step 8) and reads `single_sheet`, `blend(2)` and `depth_noise(2)` |
| deep (3) | z_inl_opl + (-1 + 2 n_3) um |

- `one` = `single_sheet` = (z_ipl_inl + z_inl_opl) / 2: at the edge of the zone there is one
  sheet, in the middle of the inner nuclear layer, and the superficial and the intermediate bed
  converge on it; the intermediate bed lies `one_offset` = 2 um above it there.
- `blend(b)`: w_1 = max(smoothstep((inner_um - *t_crit*) / 45), F); w_2 = max(smoothstep((inner_um
  - *t_crit* - 2) / 30), F) (`icp_blend`; its first number is the start of `rise_icp`, and the
  two are changed together); w_3 = 1.
- Measured: depths by the bed's own vessels are not among the rows of the second measurement;
  the intermediate bed lies inside its thickness (no centre outside beyond 1.5 mm), and 15 %
  of its length (9 to 21 % by eye) lies above z_ipl_inl - 9 um, the lower border of one
  device's superficial slab (10, risk 6).

On the nerve head (d_c <= 1.0) there is no bed but bed 0, which reaches in to d_c = 0.55; in
the cup there is none.

<<V2:570-596>>

**The eyes of the package are not the eyes that were measured.** The prototype drew its traits
from a generator seeded by the eye, with three other definitions: *density* exp(0.08 z),
*nfl_scale* exp(0.10 z), *lumen* 6.6 exp(0.06 z). The package draws them from hashes, with the
definitions of the table. So seed 6001 of the package is another eye than seed 6001 of the
prototype (critical thickness 61.3 against 71.4 um, density 0.90 against 1.16, lumen 7.12
against 6.56 um), and what was measured on eight eyes holds for the pattern, not for a seed.
Two consequences that are computed, not measured: the lumens of the package are 1.5 % narrower
in the mean (6.5 for 6.6), and the length per area varies more between eyes (0.10 for 0.08 in
the logarithm). Work package I measures eight eyes of the package again. The reference test
gives the package the prototype's traits (8.1). `ring_phase` (index 16) is read by 2.4;
`lattice_angle` (index 17) was the turn of the lattice of places, which is gone: the trait is
struck (1.1), and index 17 is free for a later trait.

### 2.4 The avascular zone (contour and outline built; the ring laid on it)

1. **The smooth contour** (`Layers.zone_radius(theta)`): the radius at which `inner_um` =
   *t_crit*, and never more than `zone_cap` = 0.93 of R_e(theta).
2. **The outline with its wobble**, R_w(theta) (`Layers.zone_outline`): at the point of the
   smooth contour in the direction theta the local critical thickness is *t_crit* (1 + 0.09
   n_ring) (n_ring: a noise of 0.10 to 0.40 mm; `Layers.ring_noise`); R_w is the radius at
   which the inner retina has that thickness in that direction, capped as in 1. Items 1 and 2
   need no node table; the statistics of eyes that are not grown (D1, D2) are made on R_w.
3. **The edges that growth reads** (`Layers.inner_edge(extra_um, spacing)`; new in the layer
   model, from the prototype). A closed polygon on the line where the inner retina is
   `extra_um` thicker than the critical thickness, with the wobble of item 2:
   a. r_s = the smooth radius for *t_crit* + extra in the 72 directions
      `numpy.linspace(0, 2 pi, 73)[:-1]`, capped only for extra <= 0 (a direction in which
      the retina has no such thickness within 1.2 mm of the fovea counts with the end of the
      search that it ran into, 0 or 1.2 mm);
   b. count = max(12, round(2 pi mean(r_s) / spacing)), with Python's `round` (a half goes to
      the even number); theta_k = 2 pi (k + *ring_phase*) / count for k = 0 to count - 1;
   c. at theta_k: the smooth radius r, the local thickness (*t_crit* + extra)(1 + 0.09 n_ring)
      with the noise read at (r cos theta_k, r sin theta_k), and the radius R_k at which the
      inner retina has that thickness (capped only for extra <= 0);
   d. the polygon is (R_k cos theta_k, R_k sin theta_k).
   **A polygon is read as a line**: its points are put in the order of their direction
   atan2(y, x), and the radius of the line in any direction is interpolated linearly in the
   direction between the radii of the two neighbouring points, round the full circle (not
   along the chord between them). "x mm outside an edge" at a place p is |p| less that
   radius in the direction of p. Three polygons are made per eye: the **declared outline** =
   `inner_edge(0, 0.032)` (`ring_spacing`; about 60 points), the inner edge of the
   intermediate bed = `inner_edge(2, 0.040)` and that of the deep bed = `inner_edge(32,
   0.042)`, the 2 and the 32 um being the starts of `rise_icp` and `rise_dcp` (2.2), read
   from the layer model so that no number is kept twice. The spacing only sets how finely a
   line is sampled. **The three polygons are not nested.** Each has its wobble read at its
   own place and is sampled in its own directions, and read as lines the edge of the
   intermediate bed lies inside the declared outline somewhere in nine eyes of ten, by up to
   18 um, and the edge of the deep bed inside that of the intermediate bed in about one eye
   of eight (the rule written out on the built model for the seeds 0 to 99, eyes not grown:
   89 and 13 of 100). The smooth lines `zone_radius(theta, 0)`, `(theta, 2)` and `(theta,
   32)` are nested in every one of these eyes, by at least 4.5 and 67 um. What keeps the
   deeper beds out of the zone is their barrier of the zone (3.2, step 3), not the order of
   the lines.
4. **The terminal ring** is laid on the declared outline, 1.5 um outside it (3.2, step 4): one
   closed chain of capillaries, role 8, bed 1, at the depth of the superficial bed there, which
   is `one`.
5. **The label of the zone** is the polygon through the nodes of the chain
   (`meta["avascular_zone"]["outline_mm"]`). The instrument model draws its zone label from it.
6. **Not carried from version 2**: the outline that drawn vessels move and that is smoothed
   (its item 3, from the rig). The pattern lays the ring on the layer model's line as it is.
   Measured on sixteen eyes: no vessel, drawn or grown, deeper than 2.2 um inside the declared
   outline. The rig's case (0.14 mm of drawn vessel up to 29 um inside the outline in one eye
   of 24) is therefore a risk and not a rule (10, risk 7); target D3 counts it.
7. Statistics, as built (seeds 0 to 299, not grown): area of R_w 0.270 +- 0.102 mm2 (0.278 +-
   0.101 measured in 350 eyes, Linderman 2018), perimeter over that of the circle of its area
   1.13 +- 0.04, long over short axis 1.16 +- 0.09. Measured on the eight grown eyes of the
   prototype: 0.282 +- 0.086 mm2; acircularity of the zone of the graph 1.097 +- 0.022 at
   10 um (tolerance from 1.10: the ring is the outline, an even line); axis ratio 1.19.
   Known faults of the model that are taken over with it: the slope of the pit varies too
   little between eyes (1.1 against 2.3 to 3.2 degrees), the area depends on *t_crit* more
   than measured (r 0.51 against 0.26) and falls more steeply with central thickness (-0.0048
   against -0.0029 mm2 per um).
