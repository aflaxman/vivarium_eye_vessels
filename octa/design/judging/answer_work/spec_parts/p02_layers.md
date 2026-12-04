## 2. The layer model (from units)

### 2.1 Thicknesses

For a point (x, y): r = hypot(x, y), theta = atan2(y, x) (0 is nasal). R_e(theta) =
`plexus.avascular_zone_radius(anat, theta)`; R_0 = `engine_params["faz_radius"]` (0.42).
Traits in *italics* are those of 2.3.

- **Size of the pit.** sigma(theta, r) = 1 + (*pit_width* R_e(theta) / R_0 - 1) exp(-(r / 1.0)^2):
  the pit is as wide and as oval as the zone that growth kept free.
- **Ganglion cell (gcl), inner plexiform (ipl), inner nuclear (inl), outer plexiform (opl)
  layer**, in um: with u = (r / (rho sigma))^gamma, A = 1 + h1 cos(theta) + h2 cos(2 theta),
  D = far + (1 - far) / (1 + exp((r - mid) / width)), residue = *pit_floor* exp(-(r / (0.33 sigma))^2):

  t = *layer_scale* [a u e^(1 - u) + b A D (1 - e^(-u))] + q residue

  | | a | b | rho | gamma | far | mid | width | h1 | h2 | q |
  |---|---|---|---|---|---|---|---|---|---|---|
  | gcl | 25.8 | 44.4 | 0.840 | 1.79 | 0.30 | 3.6 | 1.3 | 0.055 | 0.007 | 0.30 |
  | ipl | 28.5 | 24.4 | 0.999 | 1.55 | 0.62 | 5.0 | 1.6 | -0.005 | 0.073 | 0.25 |
  | inl | 17.6 | 33.2 | 0.659 | 1.68 | 0.45 | 7.3 | 0.7 | 0.036 | 0.006 | 0.25 |
  | opl | 14.9 | 27.7 | 0.604 | 1.67 | 0.65 | 6.0 | 1.5 | -0.022 | -0.019 | 0.20 |

- **Nerve fibre layer (nfl)**, in um. c = disc centre, f = -c / |c| (unit vector from the disc
  to the fovea), v = (x, y) - c, d = |v|, d_e = max(d, 0.85 disc radius). phi = atan2(across,
  along) with along = v . f / d and across = (f_y v_x - f_x v_y) / d: 0 is temporal, +90 degrees
  superior. lean = 15 degrees per mm of max(d_e - 1.7, 0). Two bells, superior and inferior:
  B_s = exp(8 (cos(phi - c_s) - 1)), B_i = exp(8 (cos(phi + c_i) - 1)), with c_s = max(88.3 +
  *hump_shift_superior* - lean, 43.8) degrees and c_i likewise with the inferior shift.
  profile = 70.5 + 9.2 (1 - cos phi) / 2 + 91.9 B_s + 109.0 B_i.
  power = 1.106 + 0.433 (1 - cos phi) / 2 (1 - min(B_s + B_i, 1)).

  t = *nfl_scale* max(profile (1.7 / d_e)^power exp(-(max(d - 5.5, 0) / 4.0)^2), 9.0) (1 - exp(-(r / (0.932 sigma))^1.6))

- **Outer retina** (`outer`: OPL/ONL border to Bruch's membrane), um:
  150 - 22 (1 - exp(-(r / 3)^2)) + (*outer_centre* - 150) exp(-(r / (0.62 sigma))^1.6).
- **Inside the outer retina** (new in version 2; an instrument reads these, the beds do not).
  E(r) = 80 + 9 exp(-(r / 0.5)^2) um is the distance from the external limiting membrane to
  Bruch's membrane (Najeeb 2022: the total less the sum of the layers of the same table is 89 um
  in the centre, 81 in the inner ring, 79 in the outer ring). With N = `outer` - E, the outer
  nuclear layer with Henle's fibres:
  z_hfl_onl = z_opl_onl + 0.36 N; z_elm = z_opl_onl + N; z_ez = z_elm + 0.31 E; z_rpe = z_bm -
  0.25 E; z_bm = z_opl_onl + `outer`.
  The three shares are the proportions of the instrument prototype's flat layers (25 of 69,
  25 of 80, 20 of 80 um) and are **assumed**: no table of these sublayers was verified. The
  last one decides where the Zeiss slab rule cuts (7, target K1; question 4).
- **Boundaries** of the inner layers are the running sums from the ILM; `inner` = `z_opl_onl`.
- **Direction of the nerve fibres** (from growth, whose bed of the nerve fibre layer uses it):
  with p = (x, y) - c, q = (x, y) - (-8, 0), w = 1 - smoothstep((x - (c_x - 2)) / 3):
  e = p / |p|^2 - w q / |q|^2 - 0.08 (x, y) / r^2; the axis is atan2(e_y, e_x): field lines of a
  source at the disc and a sink far along the raphe, pushed round the fovea, radial nasal of the
  disc.

Sources of the constants: fitted by the units designer to Najeeb 2022 (sector means of eyes
under 30), Gabriele 2007 (ring at 1.7 mm), Jia 2017 (48 um on the arcades at 5 to 5.5 mm), Lavia
2020 (separations out to 8 mm), Chui 2014 (66 to 68 um at the edge of the zone). Checked in E7:
rms error 1.56 um over the 40 ring sectors of five layers, largest 3.8 um (nfl, inner nasal).

### 2.2 Where each bed is, how much of it, and how deep

Three things are said of a bed at a place p, by three methods of `Layers`, and they are kept
apart because version 1 mixed them (attack, faults 6, 9 and 11):

- `bed_present(b, p)`: whether the bed is there at all. It says where a bed **ends**: at a
  closed line about the fovea, at the nerve head, and nowhere else. It is never a condition on
  how thick the retina is at p.
- `bed_length(b, p)`: the target length of vessel per area, L_b(p), by a formula that has a
  value at **every** place, present or not, so that an empty cell beside a bed knows how large
  to be (3.2, step 1).
- `bed_depth(b, p)`.

F(r) = smoothstep((r - 0.9) / 0.6): 0 on the foveal slope, 1 where its rules no longer apply.
`inner_um` is the inner retina in um. n_0, n_1, n_2 are smooth tissue-fixed noises of unit
variance (wavelengths 0.06 to 0.25 mm). d_c is the distance from the disc centre in disc radii.

| Bed | Present where | L_b: target length per area (mm/mm2) | Depth |
|---|---|---|---|
| nerve fibre layer (0) | d_c > 0.55; r > `zone_radius(theta)`; and the sheet in question is there: sheet 0 from an nfl of 17.9 um (Jia 2017), sheet 1 from 62 um, sheet 2 from 125 um | all sheets together 30 (1 - exp(-(nfl_um - 17.9) / 24)), 0 below 17.9 um; divided equally among the sheets present | with s_1 = smoothstep((nfl_um - 57) / 10) and s_2 = smoothstep((nfl_um - 120) / 10), as shares of the layer: sheet 0 at 0.62 - 0.24 s_1 - 0.11 s_2, sheet 1 at 0.78 - 0.23 s_2, sheet 2 at 0.83; never above 10 um under the ILM nor below 4 um above the NFL/GCL border |
| superficial (1) | d_c > 1.0; outside the outline R_w of 2.4 (in a grown eye: outside the outline of the ring) | L_1 fall_1(r) sqrt(g_1) | level = clip(0.15 + 0.75 smoothstep((gcl_um - 15) / 25) + 0.18 n_0, 0.1, 1.05); sheet = z_nfl_gcl + level gcl; w = max(smoothstep((inner_um - *t_crit*) / 45), F); depth = (1 - w) one + w sheet |
| intermediate (2) | d_c > 1.0; r > `zone_radius(theta, 20)` | L_2 exp(-(e / 0.685)^2.2) sqrt(g_2), e = hypot(x / a_x, y / a_y) with a_x = 7.9 mm temporal of the fovea (x < 0) and 10 mm nasal, a_y = 8.5 mm superior (y > 0) and 7.0 mm inferior | z = z_ipl_inl + (1.5 + 5 n_1) um, held between z_gcl_ipl + 0.6 ipl and z_ipl_inl + 0.45 inl; w = max(smoothstep((inner_um - *t_crit* - 20) / 30), F); depth = (1 - w)(one - 2 um) + w z |
| deep (3) | d_c > 1.0; r > `zone_radius(theta, 32)` | L_3 fall_3(r) sqrt(g_3) | z_inl_opl + (-1 + 2 n_2) um |

- `zone_radius(theta, extra)` is the radius, found by bisection on [0, 1.2] to 1e-9, at which
  `inner_um` = *t_crit* + extra in the direction theta: a closed line about the fovea. Only for
  extra = 0 is it capped (2.4). Beds 2 and 3 are present **everywhere outside their line**, also
  where the retina far from the fovea is thinner than *t_crit* + 20 or + 32 um (the inner retina
  of the model is 98 um at 6 mm and 80 um at 8 mm temporal; read at every place, as version 1
  wrote it, the condition took the deep bed away from 54 % of the fine retina beyond 1.5 mm).
- `one` = (z_ipl_inl + z_inl_opl) / 2: at the edge of the zone there is one sheet, in the middle
  of the inner nuclear layer, and the superficial and the intermediate bed converge on it.
- **The fill-in.** g_b = least + (1 - least) smoothstep((inner_um - *t_crit* - start) / span),
  then g_b + (1 - g_b) F, with (least, span, start) = `rise_svp` (0.15, 45, 0), `rise_icp` (0.4,
  40, 20), `rise_dcp` (0.4, 40, 32). g_b is the share of the **cells** of a bed that exist near
  its inner edge (units: "the share of the points"), so the cells per area carry g_b and the
  length carries its square root, as the table has it. Version 1 put g_b on the length (0.08
  of the plateau at the ring where units has 0.28) and missed B2 with 0.67. From the rig (X9, 8
  eyes, no sleeves): units' constants (0.08, 60), (0.3, 50) give B2 = 0.73 ± 0.09; the values
  above give 0.79 ± 0.09 (target 0.78 ± 0.08), B1 = 30.6 ± 0.8 and B3 = 28 and 53. They are
  start values: `rise_*` are calibrated on B2 and B3 in work package 11.
- fall_1: 1 to 2.5 mm, 0.77 at 4, 0.50 at 8, 0.36 at 10, 0.30 from 13 mm; fall_3: 1 to 2.5 mm,
  0.88 at 4.5, 0.79 at 8, 0.66 at 10, 0.60 from 13 mm; linear between (Lavia 2020,
  Torres-Villaros 2026).
- L_1, L_2, L_3 are the parameters `length_svp`, `length_icp`, `length_dcp`. They are inputs of
  the generator, calibrated in work package 11 so that the 8-eye mean at 2 mm nasal is 26.9,
  23.6 and 21.7 (Chan 2012); start from 28.0, 26.0, 22.5, with which growth measures 25.8, 24.3,
  21.0. Two things that the calibration has to absorb are known from the rig: the sleeves of
  kept arteries take 13 to 24 % of the superficial bed of a field (X5), and the courses of 3.2,
  step 9, add about a tenth to every length (X7). Every L_b is multiplied by the traits
  *density* and *density_bed*.
- **Where a bed is too thin to be a mesh it ends.** `least_length` = 5 mm/mm2: a bed of the
  planar generator (1, 2, 3) is built where it is present and L_b >= `least_length`
  (`fields.target_length` is L_b there and 0 elsewhere; for bed 0, whose generator has no such
  limit, it is L_0 wherever the bed is present). From the rig (attack F1; X5): the generator
  makes a closed mesh with all junctions three-way from 5 mm/mm2 up and a broken one at 3.7.
  Version 1 built down to 1.5 mm/mm2 and cut the intermediate bed at e = 0.93, where its
  target is 3.7. Within the fine part of the retina only the intermediate bed reaches the
  least length: it ends at e = 0.86, 6.8 mm temporal and 7.0 mm on the temporal-superior
  diagonal. **This misses target C3** (below a tenth of the plateau at 8.2 ± 0.8 mm) by about
  0.4 mm: the generator of 3.1 cannot draw a bed of 2.4 to 5 mm/mm2, which in tissue is no
  mesh but single capillaries between the two neighbouring beds (risk 18).
- On the nerve head (d_c <= 1.0) there is no bed but bed 0, which reaches in to d_c = 0.55;
  inside that, in the cup, there is none. Version 1 had 0.98 disc radii for bed 1 and none
  stated for beds 2 and 3; units has 0.98 and 1.0.

### 2.3 Traits, and why no existing eye changes

A trait is `tissue.trait(key, index)`: a standard normal number from the hash of (seed, stream
"traits", index), clipped to [-2, 2], as the engine clips its own. The index of a
trait never changes and a new trait gets a new index. Nothing is drawn from the engine's
generator, so `plexus.run(seed)` and the node table are bit for bit what they were (tested).
The landmarks come from the state, or from `plexus.eye_anatomy(seed)` for an eye that is not
grown.

| Index | Trait | Distribution (z: the normal number) | Source |
|---|---|---|---|
| 0 | `pit_width` | exp(0.085 z) | pit diameter SD (Dubis 2012); with the engine's zone it gives the SD of zone area |
| 1 | `t_crit` (um) | 67 + 9 z | Chui 2014 |
| 2 | `pit_floor` (um) | clip(8 - 8 size + 4 z, 0, 40), size = (ln(`anat["eye"]["faz_radius"]` / R_0) + 0.085 z_0) / hypot(`engine_params["faz_radius_sd"]`, 0.085), z_0 the normal number of trait 0 | central thickness against zone (Shiihara 2018) |
| 3 | `outer_centre` (um) | 222 - 9 size + 8 z | same |
| 4 | `layer_scale` | exp(0.05 z) | Najeeb 2022 |
| 5 | `nfl_scale` | exp(0.07 z) | Gabriele 2007. Units has 0.10; E7: its nfl varies 1.5 times as much between eyes as Najeeb's. 0.07 is untested |
| 6, 7 | `hump_shift_superior`, `_inferior` (degrees) | 9 z | assumed |
| 8 | `density` | exp(0.10 z) | CV 0.10 in vivo (Pinhas 2014). Units has 0.08 and measures 0.064 between 8 eyes; mesh and growth have 0.10 and measure 0.12 |
| 9 to 12 | `density_bed` (beds 0 to 3) | exp(0.05 z) | assumed |
| 13 | `lumen` (um) | 6.5 exp(0.06 z) | between adaptive optics (4.3 to 7.3) and An 2020 (6.9 ± 0.9); see 5.3 |
| 14 | `free_zone` (um) | 30 exp(0.20 z) | Balaratnasingam 2018; subject means of Arthur 2019 |
| 15 | `blood_flow` (uL/min) | 46 exp(0.18 z) caliber^2.8, caliber = `anat["eye"]["caliber"]` | 12 flow studies (33 to 49); Riva 1985 for the power |
| 16 | `ring_phase` | uniform 0..1 (the hash itself) | - |
| 17 | `lattice_angle` | uniform 0..pi/2 | - |

Not varied: age, sex, axial length; two eyes of one person are unrelated (owner's question 9).

### 2.4 The avascular zone (contour from units, ring from growth)

1. **The smooth contour** (`Layers.zone_radius(theta)`): the radius at which `inner_um` =
   *t_crit*, and never more than `zone_cap` = 0.93 of R_e(theta).
2. **The outline with its wobble**, R_w(theta) (`Layers.zone_outline`): at the point of the
   smooth contour in the direction theta the local critical thickness is *t_crit* (1 + 0.09
   n_ring) (n_ring: a noise of 0.10 to 0.40 mm); R_w is the radius at which the inner retina
   has that thickness in that direction, capped as in 1. Items 1 and 2 need no node table; the
   statistics of eyes that are not grown (D1, D2) are made on R_w.
3. **The outline of the ring** (`fields.ring_outline`; new in version 2). The ring cannot be
   laid on R_w as it is, for two reasons found in the rig. A drawn vessel can lie inside it:
   the engine lets a channel come to 0.90 R_e and the wall of a drawn vessel to 0.874 (24 grown
   eyes, X6), so that at the cap of 0.93 one eye of 24 had 0.14 mm of drawn vessel up to 29 um
   inside (attack, fault 14); a lower cap cannot be made safe (at 0.86 it leaves 5 um, less than
   the ring strays). And R_w bends with radii down to 20 um, less than the 24 um by which the
   two rows of the ring are set off from it. So:
   a. sample R_w at theta_j = 2 pi j / 2880;
   b. keep it inside the drawn vessels: for every piece i of a kept or pathway vessel within
      1.2 mm of the fovea, at polar place (rho_i, phi_i) with radius a_i:
      r_j = min(r_j, rho_i - a_i - `ring_from_vessel` + `ring_notch` rho_i |theta_j - phi_i|),
      the angle wrapped to [-pi, pi], `ring_from_vessel` = 0.045 mm, `ring_notch` = 0.5;
   c. low-pass the closed polygon (r_j cos theta_j, r_j sin theta_j) along its arc: x and y are
      convolved, wrapping round, with a Hann window (`numpy.hanning`, normalised) of 2 h + 1
      samples, h = round(`ring_smooth` / mean distance of neighbouring samples), `ring_smooth`
      = 0.12 mm.
   The result is a closed polygon of 2880 points. "Inside the outline" is inside this polygon,
   and a distance from the outline is the distance to it. From the rig (X9b, 8 eyes with their
   vessels): step b moved the outline in 3 eyes (on 2.6, 5 and 13 % of its length, by up to
   33, 16 and 74 um); the least distance from a drawn wall to a node of the ring was 30 to
   160 um. For an eye that is not grown, step b is left out, and its outline is said to be
   without it.
4. **The terminal ring** is laid on this outline, between two rows of cells (3.2, step 4). It
   is one closed chain of capillaries, role 10, bed 1, at the depth `one`.
5. **The label of the zone** is the polygon through the nodes of the ring as they are written
   (`meta["avascular_zone"]["outline_mm"]`), not any of the three lines above. The instrument
   model draws its zone label from it. So that the polygon is closed in every network that
   holds a piece of the ring: when the built region of a field touches the outline of the
   ring, the box that bed 1 is generated on is enlarged to hold the whole outline and 0.2 mm
   round it.
6. Statistics to expect, measured by the anatomy judge on units: area of 300 eyes 0.271 ± 0.108
   mm2, acircularity 1.13, axis ratio 1.17, interquartile range of the long axis 44 degrees;
   R_w of 300 eyes in the rig: 0.265 ± 0.104 mm2 (X6). Known faults of the model that are taken
   over with it (its designer): the slope of the pit varies too little between eyes (1.1
   against 2.3 to 3.2 degrees), the area depends on *t_crit* more than measured (r 0.51 against
   0.26) and falls more steeply with central thickness (-0.0048 against -0.0029 mm2 per um).

