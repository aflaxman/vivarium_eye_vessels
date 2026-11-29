# The model

How `vivarium_eye_vessels` grows the arteriole and venule trees of a human retina: what the
model represents, each stage of development as the code implements it, what the parameters do,
what is left out and what a run costs. How its realism was tested, and how far it is from a
real eye, is in [validation.md](validation.md).

The description follows the code in `src/vivarium_eye_vessels/retina/` (`plexus.py`: growth;
`geometry.py`: calibers and vessel paths; `network.py`: tables, files and volumes) and in
`src/vivarium_eye_vessels/components/` (the Vivarium components). Names in `code font` are
functions and parameters of that code. Lengths are in millimetres, calibers in micrometres
(written um) and times in days of development. Numbers about "the default model" are for the
shipped specification `model_spec.yaml`; where a range over seeds is given, the seeds are named.

Contents: [1. In one page](#1-in-one-page) ·
[2. Coordinates, units and seeds](#2-coordinates-units-and-seeds) ·
[3. The anatomy it aims at](#3-the-anatomy-it-aims-at) ·
[4. Development, stage by stage](#4-development-stage-by-stage) ·
[5. From channels to vessels](#5-from-channels-to-vessels) ·
[6. Parameters](#6-parameters) ·
[7. The model as a Vivarium simulation](#7-the-model-as-a-vivarium-simulation) ·
[8. Outputs](#8-outputs) ·
[9. What is not modelled](#9-what-is-not-modelled) ·
[10. Known differences from real eyes](#10-known-differences-from-real-eyes) ·
[11. Performance](#11-performance) ·
[12. References](#12-references)

## 1. In one page

The retina is a flat sheet of about 11,500 **tissue sites**, irregularly spaced, closest together
in the macula and absent in the foveal avascular zone. Neighbouring sites are joined by the edges
of a Delaunay mesh. An edge is a **channel** that the primitive capillary plexus can occupy.

Development is the spread of that plexus from the optic disc and, behind its front, the selection
by flow of the channels that become arterioles and venules:

1. A seed fixes the **anatomy** of one eye: where the optic disc lies and how large it is, the
   region around the macula that is vascularised late, the foveal core at its centre, the plan of
   the vessels on the nerve head and a watershed line for each vascular system temporal to the
   fovea.
2. The central artery and the central vein, with their first branches on the nerve head, are
   **prescribed**. Everything in the retina is **grown**.
3. The **plexus front** enters unvascularised sites next to perfused ones. It is fast where the
   tissue admits vessels readily and where the front is well fed, slow beside the disc on its
   nasal and temporal side, and it grows round the macula before it enters it. The foveal core
   stays closed until it is encircled and then fills towards the fovea.
4. Arterial **supply** and venous **drainage** are routed through the plexus as two trees. Every
   site keeps, for each system, the one channel through which it is perfused. While a site is
   young it selects that channel again and again from the pressures of its neighbours, and
   because a channel conducts the better the more flow it carries, the flow sorts itself into
   trunks, branches and twigs. With age a channel consolidates and stays.
5. The two systems shape each other: at the small scale they **avoid** each other, next to the
   disc their trunks run as **couples**, and each has its own **watershed** temporal to the
   fovea that capillaries cross and vessels do not.
6. Development ends when no tissue is left to enter and remodelling has gone on for a while.

The result is, for each system, a tree of parent pointers on the tissue sites with the flow that
each channel carries. A second module turns it into drawable vessels: a channel that supplies
enough tissue is a vessel, its **caliber** is a function of its flow, the foot of a side branch
slides along its trunk to where wall tensions balance, and every vessel takes the **path** of an
elastic rod held by the tissue it grew in, so that trunks run in long arcs and twigs stay
crooked. The output is a table of about 61,000 vessel nodes (3.4 m of vessel between 10.6 um and
about 170 um wide), each with its position, its upstream node, its lumen radius, its type and its
flow.

The model has one layer of vessels, no capillaries as vessels, no pathology and no blood flow in
physical units ([section 9](#9-what-is-not-modelled)). It is deterministic: a specification and a
seed define one eye.

![Growth of the default eye](vnv/growth.gif)

*The default eye (seed 123456) from day 0 to day 190 of development, a frame every 3.6 days:
arteries red, veins blue, tissue that the plexus has not reached as grey dots, the rim of the
optic disc and a cross on the fovea; the dashed circle is the field of a fundus photograph. The
film is what `vnv_growth_gif` writes.*

## 2. Coordinates, units and seeds

- **Coordinates.** The fovea is the origin. The optic disc lies nasal to it at positive x, at
  about (+4.7, +0.5) mm, and +y is superior: a right eye as a fundus photograph shows it. z is 0
  for every node. A left eye is the mirror image in x; the model never produces one itself.
- **Flow** is measured in mm^2 of tissue supplied: the flow of a channel is the oxygen demand of
  all tissue downstream of it, one unit being the demand of 1 mm^2 of mid-peripheral retina. Each
  system carries about 550 units at its root (539 to 558 in 40 seeds). It is not a volume flow
  in physical units.
- **Pressure** is in model units: the sum, along the path from the root, of the hydraulic length
  of each channel times a factor that falls with the flow it carries.
- **Time.** The clock of development is the advance of a fully supplied plexus front in fully
  competent tissue: `dt` = 0.2 mm per engine step. `front_speed_mm_per_day` = 0.225 turns that
  into days, so one step is 8/9 of a day. Ages of sites and durations of remodelling are counted
  in mm of front advance (3.5 mm is 15.6 days).
- **A seed is an eye.** All randomness comes from one generator seeded with the seed (in a
  simulation, `randomness.random_seed`): the anatomy, the positions of the tissue sites, the
  irregularity of the plexus and the order in which sites reselect their channels. The same
  seed and parameters give the same eye, through `simulate run` and through
  `retina.network.generate(seed)`, in every process tried. Any non-negative integer is a seed.

## 3. The anatomy it aims at

The table lists what the model is meant to reproduce, the published or measured value, how the
model comes by it (prescribed as a parameter, or grown) and what it produces. "HRF labels" are
measurements made for this package on the expert vessel labels of the 15 healthy eyes of the HRF
dataset, by the same definition as on the model ([validation.md](validation.md), section 3);
"DFD" is the disc-fovea distance of the eye itself. Model values are means over seeds 101 to 108
unless stated; the complete scorecard, misses included, is in validation.md.

| Feature | Real eyes | How the model gets it | Model |
|---|---|---|---|
| Disc-fovea distance | 4.76 ± 0.34 mm in 2836 adults (Jonas RA et al. 2015a) | prescribed: `disc` (4.7, 0.5) mm, `disc_sd` (0.28, 0.26) mm | 4.90 mm (4.48 to 5.29) |
| Fovea below the disc centre | 7.76 ± 3.63 degrees in 6043 eyes (Jonas RA et al. 2015b); 0.53 ± 0.34 mm (Jonas JB et al. 1989) | prescribed, by the same two parameters | 5.4 degrees (-0.3 to 11.8) |
| Optic disc | 1.92 mm vertical by 1.76 mm horizontal (Jonas JB et al. 1988); disc-fovea distance 2.65 ± 0.30 disc diameters (Jonas RA et al. 2015a) | prescribed: a round disc, `disc_radius` 0.90 mm ± 5 % | ratio 2.63 |
| Foveal avascular zone | area 0.25 to 0.28 mm^2 (sd 0.10) in four OCT angiography series (Samara et al. 2015; Coscas et al. 2016; Garrity et al. 2017; Lavia et al. 2019); effective diameter 0.62 to 0.63 mm by adaptive optics, and 0.05 to 1.05 mm^2 across 42 subjects (Tam et al. 2010; Chui et al. 2012; Dubis et al. 2012) | prescribed: no tissue site within `faz_radius` 0.42 mm of the fovea, the same in every eye | nearest vessel of any caliber 0.39 to 0.46 mm from the fovea (30 seeds) |
| Main trunks | the central retinal artery "has 4 main branches" (Kolb, Webvision); HRF labels: 4.3 ± 1.2 arteries and 4.6 ± 1.0 veins wider than 78 um cross a circle 0.4 DFD from the disc centre | prescribed plan on the nerve head (two stems per system, each dividing into a temporal and a nasal branch), grown beyond | 3.9 and 5.1 |
| Calibers at the disc | central retinal arteriolar and venular equivalents (Knudtson et al. 2003) 144 ± 14 and 214 ± 22 um in 5979 adults aged 45 to 84 (Wong et al. 2006); HRF labels by the same formula 163 ± 17 and 242 ± 22 um; ratio 0.67 in both | caliber is a function of flow fixed by anchors (`artery_trunk`, `vein_trunk`); the flows are grown | 160 and 238 um, ratio 0.67 |
| Central retinal artery | 163 ± 17 um in 24 healthy young men, computed from flow and velocity (Dorner et al. 2002) | the artery law continued beyond its trunk anchor | 158 um for the whole arterial flow; the widest arterial segment that is drawn, a stem on the disc, is 132 um (seed 123456) |
| Vessels near the disc | measurable arteries 39 to 134 um, veins 64 to 177 um (Riva et al. 1985); HRF labels: widest artery 122 ± 23 um, widest vein 155 ± 15 um | the same anchors | 120 and 145 um |
| Temporal arcades | HRF labels: the arcade vein passes 0.95 ± 0.16 DFD above and 0.81 ± 0.17 DFD below the disc-fovea axis at the fovea | grown: the plexus goes round a prescribed late field | 0.95 and 0.76 DFD |
| Temporal raphe | the raphe makes 170.3 ± 3.6 degrees with the line from the fovea to the disc (Huang et al. 2014); HRF labels: no vessel wider than 40 um crosses it in 14 of 15 eyes | prescribed: a watershed line per system, displaced from the horizontal meridian; grown: what crosses it | 0 crossings by vessels over 40 um, 3.1 in all (HRF 2.4 ± 1.5) |
| Arteries and veins | HRF labels: arteries are 0.50 ± 0.02 of the labelled length; around the disc 0.78 ± 0.14 of neighbouring trunks are of the other type | grown: both systems drain the same tissue and avoid each other | 0.50; 0.82 |
| No artery crosses an artery, no vein a vein | anatomy | by construction: the mesh is planar and a system uses an edge at most once | 0 same-type crossings in every eye |
| Junction exponent x in d0^x = d1^x + d2^x | arteries 2.65 ± 0.18 (SEM; Stanton et al. 1995) and 2.59 to 2.7 (Luo et al. 2017); veins 1.95 to 2.1 (Luo et al. 2017) | not aimed at: the exponents follow from the caliber anchors (3.69 for arteries, 3.25 for veins) | 3.22 and 2.81: missed |
| Angle between the daughters of a junction | 84 ± 3 degrees (SEM; Stanton et al. 1995); 78 degrees, SD 18 (Luo et al. 2017); HRF labels 81.4 ± 3.1 | grown and then shaped by the path model | 73.4 degrees: missed |
| Order of development | vessels spread from the disc; at 26 weeks of gestation the vessel-free region round the fovea is still open temporally along the horizontal meridian, at 37 weeks it is a closed circle, and the fovea is never vascularised (Provis and Hendrickson 2008) | prescribed fields of competence; the timing is grown | the plexus leaves the disc at its poles, grows round the macula and closes on the fovea last |
| Speed of the front | macaque: about 225 um per day; human rates "comparable" by the same paper (Gariano et al. 1994), while the textbook weeks of onset and of arrival at the periphery imply about 0.1 mm per day: unresolved | prescribed: `front_speed_mm_per_day` 0.225 | development complete on day 165 to 204 (30 seeds) |

Three remarks on this table.

- The model's avascular zone is a fixed circle 0.84 mm across. It was set so that the nearest
  vessel a fundus label shows lies where it does in the HRF masks (0.116 DFD against
  0.105 ± 0.020), not to the size of the capillary-free zone of angiography, which is smaller
  (about 0.6 mm) and varies tenfold in area between people.
- Trunk calibers are right because the caliber law is anchored on them, and the junction
  exponents are wrong for the same reason: one power law per system cannot meet both.
- The time axis is nominal. Nothing in the model depends on the conversion to days except the
  days themselves.

## 4. Development, stage by stage

The stages are in the order of `plexus.py`. `init_state(seed, params)` does 4.1 to 4.3; each call
of `step(state)` does 4.4 to 4.6 once; 4.7 ends development.

### 4.1 The eye of a seed (`anatomy`)

Between-eye variation is drawn as normal variates cut off at two standard deviations.

- **Optic disc.** Centre at `disc` = (4.7, 0.5) mm with standard deviations `disc_sd` =
  (0.28, 0.26) mm; radius `disc_radius` = 0.90 mm with a standard deviation of 5 %.
- **Late field**: the region around the macula that the plexus enters late. It is an ellipse
  whose nasal edge lies `zone_gap` = 0.35 mm temporal of the disc rim, whose temporal edge lies
  at x = `zone_temporal` = -4.25 mm and whose vertical semi-axis is `slow_axis_y` = 3.0 mm (the
  last two ± 8 %). Its lateness is `exp(-r^4)` of the elliptical radius r: flat in the middle, steep at the
  edge.
- **Foveal core**: an ellipse about the fovea with semi-axes `core_axes` = (1.5, 1.15) mm (± 10 %),
  its centre a little off the fovea.
- **Poles.** The plexus leaves the disc fastest in a sector above and a sector below it, each
  leaning `pole_lean` = 14 ± 8 degrees to the temporal side.
- **Nerve-head plan** (`_nerve_head_plan`). The central artery surfaces 0.12 mm nasal and the
  central vein 0.10 mm temporal of the disc centre (each ± 0.07 mm). Along one line through the
  cup, tilted from the vertical by 9 degrees (sd), each system sends a stem to the superior
  and one to the inferior pole. A stem is 0.20 to 0.60 disc radii long and divides into a
  temporal branch (turning 25 to 50 degrees) and a nasal branch (20 to 48 degrees) that run to
  the rim. Stem length and turns are drawn once per pole and are common to both systems, so an
  artery and a vein leave the disc together. Each system also sends 4 to 7 thin branches towards
  the temporal or nasal rim.
- **Watersheds** (`_watersheds`). For each system a line temporal to the fovea,
  `y = s + three sinusoids of x`, with s = ± 0.70 mm (times 0.8 to 1.2), on opposite sides of the
  horizontal meridian for arteries and veins (which side is a coin toss), and undulations of
  0.13 to 0.25 mm at wavelengths of 1.7, 2.9 and 4.6 mm, drawn separately for the two systems.

### 4.2 The tissue (`build_plexus`)

Sites are random points pushed apart for `relax_iters` = 12 rounds, which gives an irregular,
isotropic arrangement at a prescribed spacing:

| Region | Spacing | Demand per area, mid-periphery = 1 |
|---|---|---|
| Imaged region: an ellipse of semi-axes `fine_axes` = (11.2, 8.8) mm about the fovea | `h` = 0.20 mm | 1 |
| Centre of the macula, graded to `h` between 0.25 and 1.35 elliptical radii of the late field | `h_macula` = 0.13 mm | 2.4 |
| A strip 0.5 mm wide along the horizontal meridian from 1 mm temporal of the fovea outwards (the raphe) | `h_raphe` = 0.17 mm | 1.4 |
| Nerve head | `h_disc` = 0.13 mm | 0: the nerve head is not retina |
| Far periphery, out to `retina_radius` = 16 mm from (0.8, 0) | `h_coarse` = 0.60 mm | `periphery_demand` = 0.45 |
| Within `faz_radius` = 0.42 mm of the fovea | no sites | |

Every site of the imaged region stands for the same demand, 0.0346 mm^2 (one cell of the 0.20 mm
mesh), so a denser mesh is a higher demand per area: that is how the model says that the inner
retina of the macula asks more of its vessels. A default eye has 11,200 to 11,800 sites, of
which 130 to 200 lie on the nerve head.

The mesh is the Delaunay triangulation of the sites without edges longer than 1.9 spacings and
without edges that pass within 0.38 mm of the fovea. Each edge has a *hydraulic length*: its
length times a log-normal factor (`edge_noise` = 0.35), the irregularity of the primitive plexus.
The mesh is planar and a vascular system uses an edge at most once, which is why vessels of one
system never cross.

### 4.3 The nerve head (`_nerve_head_vessels`, `init_state`)

The stems, their branches and the thin branches of the plan are laid along mesh edges on the
disc (23 to 42 sites per system in six seeds). These channels are wide from the start: their
hydraulic length is multiplied by `papillary_resistance` = 0.1 (thin branches: 0.15 to 0.7). That
matters. A prescribed channel without a low resistance is not the hydraulically shortest way to
the rim, receives no flow and never becomes a trunk: in an earlier version of the engine no flow
reached the end of any prescribed branch, and the trunks left the disc elsewhere.

At the start the plexus exists on these vessels, on the disc sites next to them and within
`cup_radius` = 0.30 mm of the point midway between the two central vessels. The nerve-head
vessels are perfused but carry no flow yet, because the nerve head has no demand.

### 4.4 The spread of the plexus (`_competence`, `_competence_now`, `_colonise`)

A site joins the plexus when its *progress* reaches 1. Each step, a site that is not yet
vascular and has a perfused neighbour (vascular, and attached to both systems) gains

    progress += dt x competence(site) x max over perfused neighbours of (supply / edge length)

so a fully supplied front in fully competent tissue crosses one 0.2 mm edge per step.

**Competence** says how readily the tissue admits vessels (1 in open retina):

    competence = (1 - 0.92 x late) x (1 - 0.85 x beside x near)        0.10 on the nerve head

- `late` is the late field of 4.1 (`slow_kappa` = 0.92): the middle of the macular region is
  nearly closed.
- `beside` is 0 in the direction of the pole of the site's half of the disc and 1 at right
  angles to it; `near` fades with the distance from the disc rim, over `polar_reach` = 0.3 mm on
  the temporal side and `polar_reach_nasal` = 5.0 mm on the nasal side (`polar_bias` = 0.85). The
  plexus therefore leaves the disc at its poles first. The reason given for the rule is that
  vessels develop along the densest bundles of nerve fibres (Hood et al. 2008), which enter the
  disc above and below; the model has no nerve fibre layer, only this field.

**The macular delay** has two parts (`_competence_now`):

- *The late field outside the core.* Until the plexus has grown round the field (every site that
  borders it from outside is vascular), its competence is multiplied by `outer_early` = 0.35.
  From then on it is at least `field_speed` = 0.3. The arcades form while the field is all but
  closed.
- *The foveal core.* Its competence is 0 until the plexus has grown round the core. Then the core
  matures towards the fovea: a core site becomes competent (`macula_speed` = 0.3) when a wave
  that starts at the far end of the core has come in to its distance from the fovea, at
  `macula_wave` = 0.3 mm per mm of front advance. The plexus therefore closes on the fovea from
  all sides, and the twigs behind it point at the fovea. Without the wave the core filled from
  its long upper and lower rim and left a horizontal slit.

Should the plexus be unable to complete the rim of a region, the region opens all the same once
nothing else is left to grow (after step 20; the late field before the core).

**Supply** says how well the front is fed. For every perfused neighbour the flow of the channel
that feeds it is read `supply_hops` = 8 sites upstream (the smaller of the arterial and the
venous value). Relative to the median of the front, raised to `supply_beta` = 0.5 and limited to
between `supply_floor` = 0.05 and 1, that is the supply factor: the better supplied half of the
front advances at the full rate, a part fed through capillaries at as little as a twentieth of
it. The front runs ahead along the trunks. Inside the foveal core the supply factor is 1.

### 4.5 Supply and drainage (`_attach`, `_remodel`, `_plastic`)

Each vascular system is a tree on the sites (class `Tree`): `par[i]` is the site through which
site i is perfused, `flow[i]` the demand downstream of the channel (par[i], i) and `pressure[i]`
the pressure drop from the root. Flows are sums over subtrees and pressures sums along paths;
no network equations are solved.

The pressure drop along a channel is

    hydraulic length x artery/vein factor (4.6) x (1 + flow / q0) ^ -alpha        q0 = 6.93 mm^2, alpha = 1

The last factor is the adaptation to flow: the conductance of a channel has grown with the flow
through it, so the pressure gradient is shallow along channels that carry much. `q0` is the flow
at which the adapted conductance takes over from that of the primitive plexus; it is the flow of
a vessel of about 50 um.

- **Attachment.** A site that the plexus has entered takes, in each system, the channel to the
  neighbour through which its pressure drop from the root is least.
- **Remodelling.** A *plastic* site looks at its neighbours of lower pressure and moves its
  channel to the one through which its own pressure would be lowest, if that is lower than its
  present pressure by more than `eta` = 0.10 of the drop along its present channel. In each sweep
  a site acts with probability `p_switch` = 0.5; there are `sweeps_per_step` = 3 sweeps per system
  and step. Because a channel with more flow has a shallower gradient, it becomes the way of
  choice for still more: flow collects into few channels as the perfused territory grows. A site
  only ever moves to a neighbour at lower pressure, which keeps each system a tree at every step.
- **Look-ahead sweep.** Once per step, for one flow level from `carry_levels` (0.5 to 64 mm^2 in
  turn), sites whose channel carries at least that flow judge their neighbours by the pressure
  those would feel if their own supply path carried that flow too. This lets a small trunk join a
  larger one across a few capillary-level sites, which the plain rule cannot do, because the first
  capillary-level site in between looks expensive.
- **Consolidation.** A site is plastic for a limited time after the plexus entered it, counted in
  mm of front advance: `plastic_age` = 3.5 mm (15.6 days), or `plastic_age_vessel` = 1.5 mm once
  its channel carries `q_mature` = 5.2 mm^2 (a vessel of 45 to 49 um). In the late field outside
  the core it is at least `plastic_age_field` = 8 mm, so that the feeders of the macula can merge.
  Within 4.0 mm of the disc centre it is at least `plastic_age_proximal` = 10 mm (fading out at
  6.5 mm), so that the first trunks settle late and can sort themselves into couples. In the
  foveal core it is at most `plastic_age_macula` = 1.0 mm, which keeps the twigs there fine. The
  prescribed vessels of the nerve head never move.

### 4.6 Artery and vein (`_avoidance`, `_couple_lanes`, `_edge_gradient`)

The two systems act on each other through the artery/vein factor of a channel's resistance. A
site is *on a vessel* of the other system when that system carries at least `q_vessel` =
0.485 mm^2 there, the flow of the thinnest vessel a fundus photograph shows.

- **Avoidance.** An edge that touches a vessel of the other system has its resistance raised by
  `beta_touch` = 0.9, and one that runs along such a vessel by `beta_share` = 40, which is
  prohibitive. Arterioles and venules therefore alternate. Within 1.0 mm of the disc centre the
  touch penalty is off and it reaches its full value at 2.5 mm (`disc_relief`): at the nerve head
  the trunks are bundled and cannot keep out of each other's way.
- **Couples.** Next to the disc the opposite holds for trunks. An edge in the lane beside a trunk
  of the other system (a channel carrying at least `q_pair` = 10 mm^2, a vessel of 53 to 60 um)
  has its resistance lowered by up to `pair_gain` = 0.66, in full within 3.5 mm of the disc
  centre and not at all beyond 7 mm (`pair_reach`). The first arterioles and venules therefore
  run side by side.
- **Watersheds.** An edge across a system's own watershed line (4.1) resists flow in that system
  by `raphe_base` + (flow / `raphe_q`) ^ `raphe_power` = 12 + (flow / 0.4 mm^2)^3 times an
  ordinary edge. At capillary-level flow the factor is 12, enough to hold the watershed of each
  system on its line. It rises steeply with flow (14 at the flow of the thinnest visible twig, 28
  at 1 mm^2, about 2,000 at 5 mm^2), so twigs end across the line and vessels of 40 um or more
  do not cross it. Because the two lines lie on
  opposite sides of the meridian, the end twigs of the arterial tree from one side and of the
  venous tree from the other overlap in the band between them, and the meridian is not a
  vessel-free stripe. The two lines are a device: what can be defended is that the watersheds of
  the two systems need not coincide, not these particular lines.

Within a step the plexus spreads first; then each system in turn (the artery first in odd steps,
the vein first in even ones) senses the other, attaches the sites that the plexus has entered
(up to four rounds), remodels in three sweeps and makes one look-ahead sweep.

### 4.7 The end of development (`step`, `_finish`)

Development is complete when no site is left for the front and `settle` = 3.5 mm of front advance
(15.6 days) have passed since the last site was entered, or after `max_steps` = 420 steps
whatever the state. Then venous channels that lie in the same plexus edge as an arteriole leave
it; any that cannot would be cut back to capillary level, which has not happened in any run (the
count is `shared_edges_cut` in the output, 0 in every eye of every evaluation).

### 4.8 The timeline of a default eye

Measured on six seeds (11, 15, 202, 909, 4242, 123456) with the engine at its defaults:

| Event | Day of development |
|---|---|
| A quarter of the retinal sites entered | 46 to 50 |
| Half | 69 to 78 |
| Three quarters | 99 to 108 |
| The late field opens | 105 to 116 |
| The foveal core opens | 137 to 154 |
| Last site entered | 162 to 179 |
| Development complete | 178 to 195 |

Over 30 seeds development is complete on day 165 to 204 (mean 189; 186 to 230 steps); the default
specification runs to day 280.

## 5. From channels to vessels

`geometry.vessel_nodes(state)` reads a growth state, at any step, through its interface only
(site positions, the two trees with parents, flows and roots, and the landmarks) and returns the
node table. It draws no random numbers and does not change the state.

### 5.1 Which channels are vessels (`_select`)

A channel is a vessel when it supplies at least `q_min` = 0.07 mm^2 of tissue and hangs on a
vessel. The rest is the capillary bed, which is not output. Since a site of the imaged region
stands for 0.0346 mm^2, the thinnest vessel in the table carries three sites' worth (0.104 mm^2,
10.6 um). Of the 3,422 mm of vessel of the default eye, 66 % is thinner than the 23.5 um that a
fundus photograph begins to show, 20 % is 23.5 to 40 um wide, 11 % is 40 to 80 um and 2.5 % is
wider.

### 5.2 Calibers from flow (`diameter_um`)

The lumen diameter is a function of the flow and of the vessel type alone: a straight line in
log-log between anchors (flow in mm^2 of tissue, diameter in um).

| Anchor | Flow | Diameter | What it is |
|---|---|---|---|
| `capillary` | 0.035 | 6.0 | the channel of one patch of tissue |
| `twig` | 0.485 | 23.5 | the thinnest twig that a fundus photograph shows |
| `artery_trunk` | 160 | 113 | the widest arteriole that leaves the disc |
| `vein_trunk` | 200 | 150 | the widest venule that leaves the disc |

Diameter goes as flow^(1/k) with k = 1.93 below the twig anchor and k = 3.69 (arteries) or 3.25
(veins) above it; the central vessels on the nerve head, which carry more than the trunk anchors,
follow the same lines (158 and 205 um at 550 mm^2). Consequences: a vessel never widens
downstream; a parent and its daughters obey d0^k = d1^k + d2^k exactly where flows add and all
three are on one line; and the exponents are steeper than Murray's 3 and than the measured
junction exponents of section 3. At junctions with a parent lumen of 50 to 100 um the exponent
is 3.69 and 3.25 where both daughters are wider than the twig anchor and about 3.1 and 2.9
where the smaller one is thinner (default eye), because thin daughters follow the steeper line.

The anchors are in micrometres of true lumen. The trunk anchors give the vessels at the disc the
calibers that the HRF labels show. The twig anchor was calibrated on drawings: 23.5 um is the
value at which a drawing of the eye as an expert would label it had the centreline density and
the number of free ends of the real masks ([section 6](#6-parameters) has what it does to the
scorecard).

### 5.3 Where a side branch leaves its trunk (`_place_junctions`)

On the plexus a side branch leaves at a site of its trunk, at the angle of a mesh edge. In the
model the junction slides along the trunk to where three wall tensions balance, the tension of a
vessel being its caliber to the power `tension_exponent` = 1.25. A new node is put on the trunk
there (at most 0.45 of the trunk's plexus edge and 0.2 mm away, feet at least 0.03 mm apart). A
moved branch that would cross another vessel goes back to its site. Per tree 1,300 to 1,440
feet are moved and 8 to 25 sent back. Junctions on the nerve head stay where they are.

### 5.4 Paths (`_prepare`, `_energy`, `vessel_nodes`)

Segments are subdivided to at most 0.05 mm. Then every vessel is treated as an elastic rod
embedded in the tissue it grew in. With the node's place on the plexus as its anchor, the energy
of a configuration is

    sum over nodes      k |x - a|^2                    the tissue holds the node at its anchor a
    sum over segments   s (Ls^2 / l) |x - x_parent|^2  wall tension straightens the vessel
    sum over courses    h Lb^4 l |curvature|^2         the rod resists bending
    sum over couples    c |(x_a - x_v) - offset|^2     tissue between an artery and a vein (5.5)

Two lengths describe a vessel of diameter d: the straightening length Ls = 4 d (at least 0.05 mm)
and the bending length Lb = 0.40 mm x (d / 100 um)^1.5, both times `vein_slack` = 0.85 for veins.
A rod on such a foundation loses the wiggles of its anchor path that are shorter than about four
bending lengths: a trunk of 113 um (Lb = 0.48 mm) keeps only its arcs, a twig of 23.5 um
(Lb = 0.05 mm) keeps the corners of the plexus and is only pulled a little straighter. Wide
vessels run in long gentle arcs, thin ones stay crooked.

At branch points:

- A side branch hangs on its trunk by a hinge and pulls on it with only a share of its tension
  (at least `side_pull` = 0.3), so a trunk passes a small side branch without a mark.
- Where a daughter of comparable size leaves, the bending stiffness of the trunk is weakened by
  (1 - side caliber / main caliber)^3, down to `hinge_floor` = 0.05: the course may change
  direction at a real fork, over a rounded corner.
- On the nerve head forks are not weakened, branch points are held `disc_hold` = 8 times more
  firmly and the two largest vessels of a root are one rod through the root.
- Tissue moves with the vessel that displaces it: after a first solution the anchors of every
  side branch are shifted by the displacement of the trunk node it hangs on, fading over
  `drag_lengths` = 1.5 bending lengths of the trunk, and the balance is solved again.

The energy is quadratic, so the balance is one sparse linear system for all nodes of both trees,
factorised once and solved directly. Roots and tips are pinned. The largest displacement of a
node from the plexus is 0.2 to 0.4 mm.

### 5.5 An artery and a vein side by side (`_couples`)

Every artery node at least `couple_min_um` = 28 um wide with a vein node of that size within
`couple_reach` = 0.3 mm is tied to it by a spring on their offset, so the two rods move as one
bundle and a crossing keeps its place. Where the two courses are parallel (within 30 degrees)
they are a couple: the artery stays on the side of the vein on which the plexus has it, at
`couple_spread` = 1.15 times the distance at which the plexus has it and no closer than the two
radii plus a `slit` of 0.03 mm. Side and distance are averaged along the artery over about
0.3 mm each way, so a zigzag of the plexus does not make a couple cross back and forth. An eye
has 1,500 to 2,100 such ties, 400 to 700 of them between the vessels of a couple.

### 5.6 No crossings within a system (`_remove_crossings`)

The anchors are planar. Where the balance has made two vessels of one system cross, the thinner
one first follows the displacement of the larger one; if that does not help, the nodes involved
fall back to their places on the plexus. This touches 0 to 14 nodes per tree (median 0).

## 6. Parameters

`plexus.PARAMS` has 87 parameters and `geometry.GEOMETRY_PARAMS` 29; each has a comment with its
unit and meaning in the code. Every one is a number or a flat tuple of numbers, and every one can
be set in a model specification under `retinal_vasculature.plexus` and
`retinal_vasculature.geometry` (a name the engine does not have is an error there; the functions
of the `retina` package take the same names as dictionaries and ignore a name they do not know).
The ones a user is most likely to change:

| Parameter | Default | What it does |
|---|---|---|
| `randomness.random_seed` | 123456 | Which eye. |
| `plexus.h` | 0.20 mm | Spacing of tissue sites in the imaged region: the resolution. Flows do not depend on it (a site's demand scales with its cell), but the eye is another one, and cost goes with the number of sites. |
| `plexus.h_macula`, `macula_dense_rho` | 0.13 mm; (0.25, 1.35) | Demand of the macula. A lower `h_macula` puts more vessel round the fovea. |
| `plexus.h_raphe`, `raphe_band` | 0.17 mm; 0.5 mm | Denser plexus along the temporal meridian, so that twigs stay visible up to it. A device, not anatomy. |
| `plexus.faz_radius` | 0.42 mm | Radius of the zone without tissue sites round the fovea. |
| `plexus.disc`, `disc_sd`, `disc_radius`, `disc_radius_sd` | (4.7, 0.5); (0.28, 0.26); 0.90 mm; 0.05 | Position and size of the optic disc and how much they vary between eyes. |
| `plexus.fork_stem`, `fork_temporal`, `fork_nasal`, `rim_twigs` | (0.20, 0.60) radii; (25, 50); (20, 48) degrees; (4, 7) | The plan of the nerve head: stem length, turns of the first branches, number of thin branches. |
| `plexus.papillary_resistance` | 0.1 | Resistance of the prescribed stems and branches relative to a plexus edge. Near 1 the trunks leave the disc elsewhere. |
| `plexus.polar_bias`, `pole_lean` | 0.85; 14 degrees | How strongly, and leaning which way, the plexus leaves the disc at its poles first. |
| `plexus.zone_temporal`, `slow_axis_y`, `slow_kappa`, `outer_early` | -4.25 mm; 3.0 mm; 0.92; 0.35 | Extent and strength of the late field, around which the arcades form. With `outer_early` 1 the field is open from the start. |
| `plexus.core_axes`, `macula_speed`, `macula_wave` | (1.5, 1.15) mm; 0.3; 0.3 | The foveal core, which is closed until encircled and then fills towards the fovea. |
| `plexus.q0`, `alpha` | 6.93 mm^2; 1.0 | Adaptation of conductance to flow, which makes the hierarchy. |
| `plexus.plastic_age`, `plastic_age_vessel`, `plastic_age_field`, `plastic_age_proximal`, `plastic_age_macula` | 3.5; 1.5; 8; 10; 1.0 mm | How long sites keep selecting their channel: in general, on vessels, in the late field, next to the disc, in the core. |
| `plexus.beta_touch`, `beta_share` | 0.9; 40 | Avoidance of the other system's vessels: on contact, and along them. |
| `plexus.pair_gain`, `q_pair`, `pair_reach` | 0.66; 10 mm^2; (3.5, 7.0) mm | Couples of trunks next to the disc. 0 switches them off. |
| `plexus.raphe_sep`, `raphe_sys_wave`, `raphe_base` | 0.70 mm; 0.25 mm; 12 | The watershed of each system temporal to the fovea: displacement, undulation and strength. |
| `plexus.front_speed_mm_per_day` with `time.step_size` | 0.225; 8/9 day | Their product is the front advance per step. The engine is calibrated for 0.2 mm; see section 7. |
| `geometry.q_min` | 0.07 mm^2 | The thinnest channel that is output as a vessel. |
| `geometry.twig` | (0.485, 23.5) | Flow and diameter of the thinnest vessel a photograph shows. Moves every caliber between capillary and trunk, and with it how much of the tree a label would show. |
| `geometry.artery_trunk`, `vein_trunk` | (160, 113); (200, 150) | Flow and diameter of the widest arteriole and venule at the disc. |
| `geometry.bend_100um`, `bend_exponent`, `straighten_diameters` | 0.40 mm; 1.5; 4 | Stiffness of the rods: how smooth wide vessels are and how crooked thin ones stay. |
| `geometry.couple_spread`, `slit` | 1.15; 0.03 mm | Distance between the artery and the vein of a couple. |
| `retinal_vasculature.geometry_interval` | 20 steps | How often calibers and paths are computed while the eye develops (section 7). Does not change the eye. |

### Measured effects of some parameters

Each row is the mean over seeds 101 to 104 of eyes grown with one parameter changed and read by
the anatomy scorecard ([validation.md](validation.md), section 3). A change to a growth parameter
also changes the realisation of the eye, and four eyes differ among themselves (in the four
default eyes the superior arcade vein lies 0.70 to 1.18 DFD from the disc-fovea axis), so only
large effects can be read off this table. The geometry parameters of the last rows act on the
same four growth states as the default row.

| Setting | Steps | Labelled centreline, DFD per DFD^2 | Artery-vein crossings | Artery to nearest vein, DFD | What else changes |
|---|---|---|---|---|---|
| HRF labels | | 9.43 ± 0.84 | 44.4 ± 8.3 | 0.075 ± 0.010 | |
| default | 213 | 10.65 | 60 | 0.068 | |
| `plexus.pair_gain` 0 (no couples) | 212 | 10.25 | 49 | 0.080 | ties between the vessels of a couple fall from about 600 to about 210 per eye |
| `plexus.beta_touch` 0 (no avoidance on contact) | 212 | 10.76 | 106 | 0.050 | alternation of arteries and veins round the disc 0.74 instead of 0.90 |
| `plexus.raphe_base` 1 (watershed without a barrier) | 213 | 10.64 | 61 | 0.068 | labelled vessels crossing the raphe 1.5 instead of 3.5 |
| `plexus.outer_early` 1 (late field open from the start) | 194 | 10.47 | 55 | 0.070 | the superior arcade vein passes 0.77 instead of 1.05 DFD from the axis: arcades run through the upper macula |
| `plexus.supply_beta` 0 (front not limited by supply) | 195 | 10.46 | 48 | 0.072 | nothing else that stands out of the noise |
| `plexus.faz_radius` 0.35 mm | 212 | 10.71 | 58 | 0.068 | nearest labelled vessel 0.105 DFD from the fovea (default 0.119) |
| `plexus.faz_radius` 0.50 mm | 211 | 10.66 | 57 | 0.069 | nearest labelled vessel 0.125 DFD |
| `plexus.h` 0.25 mm | 202 | 10.71 | 49 | 0.073 | 8,400 sites instead of 11,400; 3.8 s instead of 5.4 s per eye |
| `geometry.twig` 22.0 um | 213 | 9.67 | 47 | 0.075 | 397 mm of labelled vessel in a photograph's field instead of 437; unbranched runs 0.135 DFD instead of 0.117 |
| `geometry.twig` 25.0 um | 213 | 11.08 | 67 | 0.065 | 454 mm; unbranched runs 0.109 DFD |
| `geometry.q_min` 0.2 mm^2 | 213 | 10.62 | 59 | 0.068 | 36,500 nodes and 1,960 mm instead of 60,700 and 3,400; thinnest vessel 15 um; nothing that a label shows changes |
| `geometry.couple_spread` 1.0 or 1.3 | 213 | 10.65 | 60 | 0.068 | no quantity of the scorecard responds: it moves the vessels of a couple by tens of micrometres |

Two things in this table deserve a remark.

- The supply limitation of the front (`supply_beta`) changes when development ends and little
  else that these numbers see. It was introduced in the expectation that feedback from supply to
  growth would thin out the trunks at the disc; it did not, and it is kept in a mild form.
- With the twig anchor at 22.0 um three quantities that the default model misses by more than
  one tolerance (labelled centreline density, artery-vein crossings, unbranched runs) come within
  0.35 tolerances of their targets in these four eyes. The default of 23.5 um was chosen
  on drawings made at an image scale of 5.3 um per pixel; the package draws at 5.2 um, which
  shows slightly more of the tree. Whether a lower anchor makes a better picture has not been
  judged, and a scorecard is not the judge of that ([validation.md](validation.md), section 5).

## 7. The model as a Vivarium simulation

`model_spec.yaml` lists three components of `vivarium_eye_vessels.components`:

- **`vasculature.RetinalVasculature`** owns the growth state and the state table. It calls
  `plexus.init_state` at setup and `plexus.step` once per simulation time step.
- **`vasculature.VesselNetworkObserver`** writes the vessel network to files ([section 8](#8-outputs)).
- **`vessel_visualizer.VesselVisualizer`** shows the retina in a pygame window while it develops.
  Without a display it switches itself off.

**Simulants are vessel elements.** Every tissue site has two: the channel through which the
arterial system supplies it and the channel through which the venous system drains it. With n
sites, element i is the arterial and element n + i the venous element of site i. Their number
follows from the plexus parameters and the seed, so the component creates them itself on the
first time step; `population.population_size` must be 0.

| Column | Meaning |
|---|---|
| `x`, `y`, `z` | position of the site in mm; z is 0 |
| `vessel_type` | 1 artery, 2 vein |
| `parent_id` | the next element towards the root of the same system; -1 for the root and for an element that is not perfused yet |
| `perfused` | whether the system has reached the site |
| `flow` | demand of the tissue supplied or drained through the element, mm^2; 0 until perfused |
| `pressure` | pressure drop from the root, model units; NaN until perfused |
| `radius` | lumen radius in mm as of the last geometry computation; NaN for an element that is not drawn as a vessel (capillary level) |
| `arrival_day` | day on which the element was first perfused; NaN before |

All columns are created and written by `RetinalVasculature` only. Other components read the model
through its methods: `vessel_nodes()` (the node table as of now), `state` (the engine state, to
read only), `development_complete`, `developmental_day` and `elements()`.

**Time.** One simulation step is one engine step, and the front advance per step is
`front_speed_mm_per_day` times `time.step_size`. The rules of the engine are calibrated for an
advance of 0.2 mm, the spacing of the tissue sites, which at 0.225 mm per day is a step of 8/9
day: the step of the default specification. The engine is not invariant to the step. For the
default seed, development takes 169, 179, 190, 193, 222 and 360 days at 0.10, 0.15, 0.20, 0.30,
0.45 and 0.90 mm per step, and each is another eye. The front cannot enter more than one site
per step, so a step beyond the site spacing falls behind the clock; the component warns about
that at setup, and when development is ended by `max_steps`. Several rules count in steps
(sweeps per step, the cycle of look-ahead levels, `max_steps`), so a much smaller step is not a
more accurate model either. Once development is complete the network no longer changes, whatever
the end time of the simulation.

**Geometry is computed every 20 steps**, not every step, because one computation on the grown
network costs as much as about 25 engine steps. While the eye develops, the `radius` column and
the vessels in the viewer's window are those of the last computation (the status line of the
window says of which step). `vessel_nodes()` always returns the table of the present step,
computing it if need be; the files of the observer and the finished network are always current.

## 8. Outputs

**The node table** (`vessel_network_seed<seed>.parquet`; in Python a pandas DataFrame, index =
node id): one row per vessel node.

| Column | Meaning |
|---|---|
| `x`, `y`, `z` | position, mm (z = 0) |
| `parent` | the upstream node, -1 for the root of a system; (parent, node) is a vessel segment |
| `radius` | lumen radius of that segment, mm |
| `vtype` | 1 artery, 2 vein; arteries come first |
| `flow` | tissue supplied through the segment, mm^2 |
| `site` | tissue site of the node; -1 for nodes inserted between sites and at the feet of moved side branches |
| `layer`, `link` | 0 and -1 throughout: one layer, no anastomoses |

Each system is one tree with one root, where its central vessel surfaces on the disc. A default
eye has 60,000 to 62,100 nodes, 3,440 to 3,630 branch points, 3,450 to 3,640 terminals and 3,380
to 3,450 mm of vessel, half of it arterial, with lumen diameters from 10.6 um to 165 to 173 um
(30 seeds).

**The description** (`vessel_network_seed<seed>.json`): the seed, the step and day, whether
development was complete, every parameter of the engine and of the geometry, the package
version, the units, the landmarks of the eye (disc centre and radius, fovea), what the geometry
did (feet moved, largest displacement, ties between arteries and veins) and a summary of the
network. `retina.network.load_network` restores it to the table's `attrs`.

**The voxel volume** (`vessel_volume_seed<seed>.npz`, with `vessel_network_observer.write_volume`,
or `retina.network.to_volume(nodes)`): a float32 array of shape (2, 500, 500, 50), arteries then
veins, holding the fraction of each voxel that lies inside the lumen. The default block is 18 by
18 by 1.8 mm centred on the fovea, 36 um voxels. Shape and extent can be set. Since the model has
one layer, only a few z slices in the middle hold vessels.

`retina.network.segments(nodes)` gives one row per segment with both ends, length and radius;
`summary(nodes)` the counts and lengths quoted here.

## 9. What is not modelled

- **Depth.** One layer at z = 0. There is no intermediate or deep capillary plexus, no radial
  peripapillary capillaries, and no over and under at crossings (in real eyes the artery lies in
  front at 54 to 78 % of crossings; Weinberg et al. 1990, Duker and Brown 1989, Zhao et al. 1993,
  Feist et al. 1992). The retina is flat; the curvature of the globe is ignored.
- **Capillaries.** Channels below `q_min` exist in the growth state (the viewer shows them as a
  faint mesh) but are not vessels of the output, and they are a mesh of tissue sites 0.13 to
  0.2 mm apart, not a capillary bed at its real scale. The capillary-free zone beside arterioles
  (Arthur et al. 2019) is not represented.
- **Blood.** No flow in physical units, no pressure in mmHg, no viscosity, haematocrit or
  oxygen. "Flow" is tissue supplied, and calibers follow from it by anchors, not by
  haemodynamics.
- **Cells and signals.** No astrocytes, growth factors or endothelial cells. The fields that
  steer the front (competence, the late field, the core, the watersheds) are prescribed
  landmarks, not consequences of a mechanism.
- **The nerve head.** The vessels on the disc are prescribed, not grown, and the disc has no cup.
- **Variation between people beyond the seed.** A seed varies the position and size of the disc,
  the nerve-head plan, the extents of the late field and the core, the watershed lines and the
  mesh. It does not vary the overall density of vessels, the caliber anchors, the size of the
  avascular zone, age (real calibers fall by 2 to 5 um per decade; Wong et al. 2003, Leung et
  al. 2003), refraction or axial length. The simulated eyes are more alike than real ones
  ([section 10](#10-known-differences-from-real-eyes)).
- **Variants of normal anatomy.** No cilioretinal artery (present in 32 % of eyes; Justice and
  Lehmann 1976), and one plan of the nerve head for every eye.
- **Pathology.** None: no occlusion, neovascularisation, tortuosity of disease or loss of
  vessels.
- **The choroid** and its circulation.
- **The far periphery.** Beyond the imaged ellipse the tissue is coarse (0.6 mm) and the vessels
  there are schematic; there is no ora serrata and no avascular rim.
- **A photograph.** The package produces vessel networks, and through its validation harness the
  mask an expert would have drawn of one; it does not synthesise a fundus image.
- **A calibrated clock.** See section 3.

## 10. Known differences from real eyes

Stated here so that a user of the output knows what not to rely on. The evidence is in
[validation.md](validation.md).

1. **The optic disc.** One tidy trunk (a crescent, or two parallel arcs) lies across the disc and
   the vessels leave it tangentially from its two poles. In real eyes 8 to 12 vessels of unequal
   caliber converge on a cup and end there, with fine twigs crossing the rim all round. The same
   plan repeats in every eye.
2. **Rails.** Next to the disc an artery and a vein run as parallels of equal caliber at a
   constant gap for a millimetre or more. Real couples run together briefly, with unequal
   widths, then separate, braid and cross.
3. **Junctions.** Daughters are 73 degrees apart against 81 in real labels; side branches of
   trunks are too small (smaller over larger daughter 0.28 against 0.43 for parents over 78 um);
   the junction exponents are 2.8 (veins) and 3.2 (arteries) against 2.0 and 2.65; vessels branch
   too often (unbranched runs of 0.110 against 0.138 DFD).
4. **Caliber hierarchy.** Width is constant between branch points and steps at each; real
   vessels read as tapering continuously. Thick trunks are still thick where they ring the
   macula.
5. **The macula.** Vessels wider than 40 and 60 um stay further from the fovea than in real eyes
   (0.28 against 0.23 DFD and 0.44 against 0.35), the arcades are rounder, and in some eyes an
   artery of one arcade and a vein of the other close an oval on the temporal side.
6. **The nasal side.** Real eyes show a fan of long, nearly straight radial vessels with few
   branches; the model grows wavy, forking trees there as everywhere.
7. **Evenness.** Bare patches beside clutter: the ratio of the 95th percentile to the median
   distance from tissue to the nearest labelled vessel is 3.0 against 2.8 ± 0.1, outside the
   range of the 15 real eyes in most simulated ones.
8. **Eyes too alike.** Between seeds, trunk calibers and junction statistics vary a tenth to a
   third as much as between real eyes, every eye has the same thinnest vessel and nearly the
   same total length, and the vessel share of a photograph's field is 10.2 to 10.7 % in the eight
   eyes of the evaluation (real 8.9 to 12.2 %).
9. **Wide vessels are smoother than real labels** at the 0.1 mm scale (arc over chord 1.004
   against 1.011). Part of the difference is the sideways wander of a hand-drawn stroke in the
   real labels, which neither the vessel model nor the observation model imitates.

## 11. Performance

Measured on a four-core machine shared with other jobs, one process at a time.

| What | Time |
|---|---|
| `retina.network.generate(seed)`, one eye to completion | 5.3 to 7.3 s (mean 6.3 s over 30 seeds) |
| One engine step on the default plexus | 24 to 28 ms |
| One geometry computation on the finished network (61,000 nodes) | 0.65 to 0.8 s |
| One eye through Vivarium, without the viewer | 9.2 to 13.4 s (mean 11.1 s over 30 seeds) |
| `simulate run` of the default specification without a display | about 12.5 s |
| The same with the viewer drawing to memory (`SDL_VIDEODRIVER=dummy`) | about 16 s |
| `to_volume` at the default shape | 0.7 s |

Where a default run goes: import 1.0 s, building the eye 0.6 s, 214 engine steps 5.2 to 5.9 s,
eleven geometry computations 4.5 to 4.7 s, the viewer's 108 pictures 3.3 to 4.7 s, everything
else 1.3 s. With `geometry_interval` 1 the same run takes 98 s, 85 % of it geometry. A run writes
a 2.2 MB parquet file and a 5 kB description.

A coarser plexus is faster: with `h` 0.4, `h_macula` 0.3 and `h_coarse` 1.0 an eye has 3,400
sites and takes 2.5 s, which is what the tests use. It is another eye, not a preview of the
default one.

The validation commands: `vnv_contact_sheet` 54 s, `vnv_growth_gif` 54 s, `vnv_report` with eight
seeds about 2 minutes, the test suite (447 tests) about 4.5 minutes.

## 12. References

Only sources whose statements were checked against the publication or its abstract are cited.

- Arthur E et al. 2019. Invest Ophthalmol Vis Sci 60:1833-44. doi:10.1167/iovs.18-25294
- Chui TY et al. 2012. Optom Vis Sci 89:602-10. doi:10.1097/OPX.0b013e3182504227
- Coscas F et al. 2016. Invest Ophthalmol Vis Sci 57:OCT211-23. doi:10.1167/iovs.15-18793
- Dorner GT et al. 2002. Curr Eye Res 25:341-5. doi:10.1076/ceyr.25.6.341.14231
- Dubis AM et al. 2012. Invest Ophthalmol Vis Sci 53:1628-36. doi:10.1167/iovs.11-8488
- Duker JS, Brown GC. 1989. Arch Ophthalmol 107:998-1000. doi:10.1001/archopht.1989.01070020060029
- Feist RM et al. 1992. Am J Ophthalmol 113:664-8. doi:10.1016/s0002-9394(14)74791-9
- Gariano RF, Iruela-Arispe ML, Hendrickson AE. 1994. Invest Ophthalmol Vis Sci 35:3442-55.
- Garrity ST et al. 2017. Invest Ophthalmol Vis Sci 58:5548-55. doi:10.1167/iovs.17-22036
- Hood DC et al. 2008. J Glaucoma 17:519-28. doi:10.1097/IJG.0b013e3181629a02
- Huang G, Gast TJ, Burns SA. 2014. Invest Ophthalmol Vis Sci 55:5952-61. doi:10.1167/iovs.14-14893
- Jonas JB, Gusek GC, Naumann GO. 1988. Invest Ophthalmol Vis Sci 29:1151-8.
- Jonas JB, Nguyen XN, Naumann GO. 1989. Invest Ophthalmol Vis Sci 30:1599-603.
- Jonas RA et al. 2015a. PLoS One 10(9):e0138701. doi:10.1371/journal.pone.0138701
- Jonas RA et al. 2015b. PLoS One 10(11):e0141771. doi:10.1371/journal.pone.0141771
- Justice J, Lehmann RP. 1976. Arch Ophthalmol 94:1355-8. doi:10.1001/archopht.1976.03910040227015
- Knudtson MD et al. 2003. Curr Eye Res 27:143-9. doi:10.1076/ceyr.27.3.143.16049
- Kolb H. Simple Anatomy of the Retina. Webvision (webvision.pitt.edu).
- Lavia C et al. 2019. Retina 39:247-58. doi:10.1097/IAE.0000000000002413
- Leung H et al. 2003. Invest Ophthalmol Vis Sci 44:2900-4. doi:10.1167/iovs.02-1114
- Luo T et al. 2017. Invest Ophthalmol Vis Sci 58:2685-94. doi:10.1167/iovs.17-21653
- Provis JM, Hendrickson AE. 2008. Arch Ophthalmol 126:507-11. doi:10.1001/archopht.126.4.507
- Riva CE et al. 1985. Invest Ophthalmol Vis Sci 26:1124-32.
- Samara WA et al. 2015. Retina 35:2188-95. doi:10.1097/IAE.0000000000000847
- Stanton AV et al. 1995. J Hypertens 13:1724-8.
- Tam J, Martin JA, Roorda A. 2010. Invest Ophthalmol Vis Sci 51:1691-8. doi:10.1167/iovs.09-4483
- Weinberg D, Dodwell DG, Fern SA. 1990. Am J Ophthalmol 109:298-302. doi:10.1016/s0002-9394(14)74554-4
- Wong TY et al. 2003. Invest Ophthalmol Vis Sci 44:4644-50. doi:10.1167/iovs.03-0079
- Wong TY et al. 2006. Invest Ophthalmol Vis Sci 47:2341-50. doi:10.1167/iovs.05-1539
- Zhao J et al. 1993. Ophthalmology 100:423-8. doi:10.1016/s0161-6420(93)31633-7
