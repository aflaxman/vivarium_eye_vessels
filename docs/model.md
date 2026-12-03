# The model

How `vivarium_eye_vessels` grows the arteriole and venule trees of a human retina: what the
model represents, each stage of development as the code implements it, what the parameters do,
what is left out and what a run costs. How its realism was tested, and how far it is from a
real eye, is in [validation.md](validation.md).

The description follows the code in `src/vivarium_eye_vessels/retina/` (`plexus.py`: growth;
`geometry.py`: calibers and vessel paths; `network.py`: tables, files and volumes;
`dataset.py`: datasets of graphs and masks) and in `src/vivarium_eye_vessels/components/` (the
Vivarium components). Four more modules of `retina/` (`tissue.py`, `layers.py`, `hemo.py` and
`interchange.py`) are the base for capillary beds and for the depth of every vessel, neither
of which the model has yet; [section 12](#12-the-base-for-depth-and-capillary-beds) describes
them. Names in `code font` are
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
[12. The base for depth and capillary beds](#12-the-base-for-depth-and-capillary-beds) ·
[13. References](#13-references)

## 1. In one page

The retina is a flat sheet of about 11,900 **tissue sites**, irregularly spaced, closest together
in the macula and absent in the foveal avascular zone. Neighbouring sites are joined by the edges
of a Delaunay mesh. An edge is a **channel** that the primitive capillary plexus can occupy.

Development is the spread of that plexus from the optic disc and, behind its front, the selection
by flow of the channels that become arterioles and venules:

1. A seed fixes the **anatomy** of one eye: where the optic disc lies and how large it is, the
   cup of its nerve head and the plan of the vessels on it, the outline of its foveal avascular
   zone, the region around the macula that is vascularised late, the foveal core at its centre
   and a watershed line for each vascular system temporal to the fovea. It also fixes a few
   **traits** of the individual eye: how wide its vessels are, how wide its veins are for its
   arteries, how much its macula asks of its vessels and how far from the disc its trunks run as
   artery-vein couples.
2. The courses of the vessels on the nerve head are **prescribed**: the central artery and the
   central vein surface beside the cup, and main branches, side branches and thin vessels run
   from there to the rim of the disc. Everything in the retina is **grown**, and so is every
   caliber: which of the planned vessels becomes a trunk and which stays a capillary path is
   decided by the flow that the retina sends through it.
3. The **plexus front** enters unvascularised sites next to perfused ones. It is fast where the
   tissue admits vessels readily and where the front is well fed, slow beside the disc on its
   nasal and temporal side, and it grows round the macula before it enters it. The foveal core
   stays closed until it is encircled and then fills towards the fovea.
4. Arterial **supply** and venous **drainage** are routed through the plexus as two trees. Every
   site keeps, for each system, the one channel through which it is perfused. While a site is
   young it selects that channel again and again from the pressures of its neighbours, and
   because a channel conducts the better the more flow it carries, the flow sorts itself into
   trunks, branches and twigs. With age a channel consolidates and stays. Where the tissue has a
   **template** for vessels to follow (out of the disc radially, towards the fovea round the
   macula), a channel along it conducts better than one across it.
5. The two systems shape each other: at the small scale they **avoid** each other, next to the
   disc their trunks run as **couples**, and each has its own **watershed** temporal to the
   fovea that capillaries cross and vessels do not.
6. Development ends when no tissue is left to enter and remodelling has gone on for a while.

The result is, for each system, a tree of parent pointers on the tissue sites with the flow that
each channel carries. A second module turns it into drawable vessels: a channel that supplies
enough tissue is a vessel, its **caliber** is a function of its flow, of its type and of the two
caliber traits of the eye, the foot of a side branch slides along its trunk to where wall
tensions balance, and every vessel takes the **path** of an elastic rod held by the tissue it
grew in, so that trunks run in long arcs and twigs stay crooked. Forks of comparable daughters
are opened, and the gap between an artery and a vein that run side by side varies along their
course. The output is a table of about 61,000 vessel nodes (3.4 m of vessel, from 7 to 10 um
wide at its thinnest to 145 to 220 um on the nerve head, depending on the eye), each with its
position, its upstream node, its lumen radius, its type and its flow.

The model has one layer of vessels, no capillaries as vessels, no pathology and no blood flow in
physical units ([section 9](#9-what-is-not-modelled)). It is deterministic: a specification and a
seed define one eye. Only the number of nodes into which its vessels are cut can differ by a
few between numerical environments ([section 5.4](#54-paths-_prepare-_energy-vessel_nodes)).
What the package holds towards capillary beds and the depth of every vessel is in
[section 12](#12-the-base-for-depth-and-capillary-beds); no capillary bed is in it yet, and
nothing of what this page describes before that section has changed with it.

![Growth of the default eye](vnv/growth.gif)

*The default eye (seed 123456) from day 0 to day 231 of development, a frame every 4 days:
arteries red, veins blue, tissue that the plexus has not reached as grey dots, the rim of the
optic disc and a cross on the fovea; the dashed circle is the field of a fundus photograph. On
day 0 the eye has the vessels of its nerve head and nothing else. The film is what
`vnv_growth_gif` writes.*

## 2. Coordinates, units and seeds

- **Coordinates.** The fovea is the origin. The optic disc lies nasal to it at positive x, at
  about (+4.7, +0.5) mm, and +y is superior: a right eye as a fundus photograph shows it. z is 0
  for every node. A left eye is the mirror image in x; the model never produces one itself.
- **Flow** is measured in mm^2 of tissue supplied: the flow of a channel is the oxygen demand of
  all tissue downstream of it, one unit being the demand of 1 mm^2 of mid-peripheral retina. Each
  system carries about 570 units at its root (560 to 582 in 30 seeds). It is not a volume flow
  in physical units.
- **Pressure** is in model units: the sum, along the path from the root, of the hydraulic length
  of each channel times a factor that falls with the flow it carries.
- **Time.** The clock of development is the advance of a fully supplied plexus front in fully
  competent tissue: `dt` = 0.2 mm per engine step. `front_speed_mm_per_day` = 0.2 turns that
  into days, so one step is one day. Ages of sites and durations of remodelling are counted in
  mm of front advance (3.5 mm is 17.5 days).
- **A seed is an eye.** All randomness of growth comes from one generator seeded with the seed
  (in a simulation, `randomness.random_seed`): the anatomy and the traits, the positions of the
  tissue sites, the irregularity of the plexus and the order in which sites reselect their
  channels. The same seed and parameters give the same eye, through `simulate run` and through
  `retina.network.generate(seed)`, in every process tried. Any whole number from 0 up is a seed
  (2^63 and 10^30 were tried); a negative one is refused. The anatomy is the first thing that
  is drawn from that generator, so `plexus.eye_anatomy(seed, params)` gives the anatomy of a
  seed without its tissue and its vessels, in about a millisecond (0.7 ms in the mean of
  1,000 seeds): entry for entry and to the last bit what `state["anat"]` of the grown eye
  holds, which a test compares for twenty eyes of a coarse plexus. A growth state names its
  eye: `state["seed"]` is the seed as `init_state` was given it, and
  `plexus.parameters(params)` gives its `state["params"]`.

## 3. The anatomy it aims at

The table lists what the model is meant to reproduce, the published or measured value, how the
model comes by it (prescribed as a parameter, or grown) and what it produces. "HRF labels" are
measurements made for this package on the expert vessel labels of the 15 healthy eyes of the HRF
dataset, by the same definition as on the model ([validation.md](validation.md), section 3);
"HRF photographs" are measurements made once on the photographs of the same eyes, when the
model of the labeller was built (validation.md, section 2.3); "DFD" is the disc-fovea distance of
the eye itself. Model values are means over seeds 101 to 108 unless stated; the complete
scorecard, misses included, is in validation.md.

| Feature | Real eyes | How the model gets it | Model |
|---|---|---|---|
| Disc-fovea distance | 4.76 ± 0.34 mm in 2836 adults (Jonas RA et al. 2015a) | prescribed: `disc` (4.7, 0.5) mm, `disc_sd` (0.28, 0.26) mm | 4.90 mm (4.48 to 5.29) |
| Fovea below the disc centre | 7.76 ± 3.63 degrees in 6043 eyes (Jonas RA et al. 2015b); 0.53 ± 0.34 mm (Jonas JB et al. 1989) | prescribed, by the same two parameters | 5.4 degrees (-0.3 to 11.8) |
| Optic disc | 1.92 mm vertical by 1.76 mm horizontal (Jonas JB et al. 1988); disc-fovea distance 2.65 ± 0.30 disc diameters (Jonas RA et al. 2015a) | prescribed: a round disc, `disc_radius` 0.90 mm ± 5 % | ratio 2.63 |
| Optic cup, and where the central vessels emerge | HRF photographs: the pale pit of the disc has an equivalent radius of 0.55 ± 0.055 disc radii (0.46 to 0.67) and its centre lies 0.27 disc radii temporal of the disc centre. The vessel origin published with the dataset lies on the nasal edge of the pit, 0.39 ± 0.11 disc radii nasal of the disc centre (0.19 to 0.57) | prescribed to those measurements: `cup_rel`, `cup_offset`, `hub_margin` | cup radius 0.46 to 0.63 disc radii; the central vessels surface 0.38 ± 0.15 disc radii nasal of the disc centre (0.07 to 0.66; 30 seeds) |
| Foveal avascular zone | area 0.25 to 0.28 mm^2 (sd 0.10) in four OCT angiography series (Samara et al. 2015; Coscas et al. 2016; Garrity et al. 2017; Lavia et al. 2019); effective diameter 0.62 to 0.63 mm by adaptive optics, and 0.05 to 1.05 mm^2 across 42 subjects (Tam et al. 2010; Chui et al. 2012; Dubis et al. 2012) | prescribed per eye: no tissue site inside an outline of radius `faz_radius` (0.42 mm in the median eye, sd of its logarithm 0.12), a little elongated and lobed | radius 0.33 to 0.53 mm; nearest vessel of any caliber 0.32 to 0.55 mm from the fovea (mean 0.43; 30 seeds) |
| Main trunks | the central retinal artery "has 4 main branches" (Kolb, Webvision); HRF labels: 4.4 ± 1.2 arteries and 4.5 ± 0.9 veins wider than 78 um cross a circle 0.4 DFD from the disc centre | a plan on the nerve head, drawn for every eye: at either pole a temporal and a nasal main branch per system, of unequal conductance; grown beyond the disc | 3.6 and 4.8 |
| Calibers at the disc | central retinal arteriolar and venular equivalents (Knudtson et al. 2003) 144 ± 14 and 214 ± 22 um in 5979 adults aged 45 to 84 (Wong et al. 2006); HRF labels by the same formula 162 ± 15 and 241 ± 22 um; ratio 0.67 in both | caliber is a function of flow fixed by anchors (`artery_trunk`, `vein_trunk`), times the two caliber traits of the eye; the flows are grown | 162 and 237 um, ratio 0.69; single eyes 146 to 179 and 200 to 283 um |
| Central retinal artery | 163 ± 17 um in 24 healthy young men, computed from flow and velocity (Dorner et al. 2002) | the artery law continued beyond its trunk anchor | 159 um for the whole arterial flow of an eye of average caliber; the widest arterial segment that is drawn, on the nerve head, is 130 um in the default eye |
| Vessels near the disc | measurable arteries 39 to 134 um, veins 64 to 177 um (Riva et al. 1985); HRF labels: widest artery 118 ± 16 um, widest vein 154 ± 18 um | the same anchors and traits | 121 and 148 um |
| Temporal arcades | HRF labels: the arcade vein passes 0.96 ± 0.17 DFD above and 0.85 ± 0.18 DFD below the disc-fovea axis at the fovea | grown: the plexus goes round a prescribed late field | 0.91 and 0.83 DFD |
| Nasal vessels | run out from the disc nearly radially, without an arcade. HRF labels: vessels nasal of the disc lie 18.7 ± 5.1 degrees off the radius from the disc ([4.9](#49-what-the-rules-of-the-nerve-head-the-template-and-the-demand-were-set-against)) | a template: nasal of the disc a channel along the radius conducts better than one across it (`fibre_gain`); the vessels are grown | 15.2 ± 2.1 degrees on drawings of six eyes (4.9); not in the scorecard. Their trunks are a fifth to a quarter thinner than real ones ([section 10](#10-known-differences-from-real-eyes), item 11) |
| Temporal raphe | the raphe makes 170.3 ± 3.6 degrees with the line from the fovea to the disc (Huang et al. 2014); HRF labels: no vessel wider than 40 um crosses it in any of the 15 eyes | prescribed: a watershed line per system, displaced from the horizontal meridian; grown: what crosses it | a vessel over 40 um crosses it in none of the 8 eyes and in 4 of 30; 3.8 labelled vessels cross it in all (HRF 2.4 ± 1.5) |
| Arteries and veins | HRF labels: arteries are 0.50 ± 0.02 of the labelled length; around the disc 0.77 ± 0.12 of neighbouring trunks are of the other type | grown: both systems drain the same tissue and avoid each other | 0.50; 0.92 |
| No artery crosses an artery, no vein a vein | anatomy | by construction: the mesh is planar and a system uses an edge at most once | 0 same-type crossings in every eye |
| Junction exponent x in d0^x = d1^x + d2^x | arteries 2.65 ± 0.18 (SEM; Stanton et al. 1995) and 2.59 to 2.7 (Luo et al. 2017); veins 1.95 to 2.1 (Luo et al. 2017) | not aimed at: the exponents follow from the caliber anchors (3.69 for arteries, 3.25 for veins) | 3.21 and 2.74: missed |
| Angle between the daughters of a junction | 84 ± 3 degrees (SEM; Stanton et al. 1995); 78 degrees, SD 18 (Luo et al. 2017); HRF labels 81.4 ± 3.1 | grown, and then shaped by the path model, which opens forks of comparable daughters | 72.1 degrees: missed |
| Cilioretinal artery | present in 32 % of 2000 eyes (Justice and Lehmann 1976) | in 30 % of eyes the plan of the nerve head has a wide branch of the central artery across the cup to the temporal rim; the model has no ciliary circulation | not reproduced: in the two eyes of six examined that had the branch it stayed thinner than a photograph shows ([4.3](#43-the-nerve-head-_nerve_head_vessels-init_state)) |
| Order of development | vessels spread from the disc; at 26 weeks of gestation the vessel-free region round the fovea is still open temporally along the horizontal meridian, at 37 weeks it is a closed circle, and the fovea is never vascularised (Provis and Hendrickson 2008) | prescribed fields of competence; the timing is grown | the plexus leaves the disc at its poles, grows round the macula and closes on the fovea last |
| Speed of the front | macaque: about 225 um per day; human rates "comparable" by the same paper (Gariano et al. 1994), while the textbook weeks of onset and of arrival at the periphery imply about 0.1 mm per day: unresolved between 0.1 and 0.2 mm per day | prescribed: `front_speed_mm_per_day` 0.2 | development complete on day 206 to 252 (30 seeds) |

Four remarks on this table.

- The avascular zone of the model differs from eye to eye and is larger than the capillary-free
  zone of angiography, which is about 0.6 mm across. Its median radius is the one the engine had
  for every eye before it had traits; that had been set so that the nearest vessel which a
  fundus label shows lies where it does in the HRF masks (now 0.107 DFD against 0.105 ± 0.020),
  not to the size of the zone of angiography.
- The calibers of the widest trunks at the disc are right because the caliber law is anchored
  on them, and the junction exponents are wrong for the same reason: one power law per system
  cannot meet both. The trunks of the nasal side are not right: they are a fifth to a quarter
  thinner than real ones ([section 10](#10-known-differences-from-real-eyes), item 11).
- The cup of the model is a region of a flat disc: the larger planned vessels go round it, and
  the model of the labeller loses vessels in it (validation.md, section 2.3). The nerve head of
  the model has no depth.
- The time axis is nominal. Nothing in the model depends on the conversion to days except the
  days themselves.

## 4. Development, stage by stage

The stages are in the order of `plexus.py`. `init_state(seed, params)` does 4.1 to 4.3; each call
of `step(state)` does 4.4 to 4.6 once; 4.7 ends development.

### 4.1 The eye of a seed (`anatomy`)

Between-eye variation is drawn as normal variates cut off at two standard deviations, written
N below. All of this section is drawn before anything else of the eye, and
`eye_anatomy(seed, params)` gives it for a seed alone (section 2).

- **Optic disc.** Centre at `disc` = (4.7, 0.5) mm with standard deviations `disc_sd` =
  (0.28, 0.26) mm; radius `disc_radius` = 0.90 mm with a standard deviation of 5 %.
- **Late field**: the region around the macula that the plexus enters late. It is an ellipse
  whose nasal edge lies `zone_gap` = 0.35 mm temporal of the disc rim, whose temporal edge lies
  at x = `zone_temporal` = -4.25 mm and whose vertical semi-axis is `slow_axis_y` = 3.0 mm (the
  last two ± 8 %). Its lateness is `exp(-r^4)` of the elliptical radius r: flat in the middle,
  steep at the edge. The edge itself, where the lateness is one half, is ragged
  (`zone_roughness` = 0.10).
- **Foveal core**: an ellipse about the fovea with semi-axes `core_axes` = (1.5, 1.15) mm
  (± 16 %), its centre off the fovea with standard deviations `core_offset` = (0.20, 0.15) mm
  and its edge ragged (`core_roughness` = 0.25 of its radius).
- **Foveal avascular zone** (`_avascular_zone`, `avascular_zone_radius`): a closed outline about
  the fovea. Its radius is `faz_radius` x exp(0.12 N) = 0.33 to 0.53 mm. It is elongated by up to
  15 % (`faz_oval`, the amplitude of a second harmonic, uniform between 0 and 0.15) along an
  axis that lies near the horizontal meridian in 60 % of eyes (standard deviation 17 degrees)
  and anywhere in the others, and it has a third and a fourth harmonic of 2 to 7 % each
  (`faz_lobes`). `avascular_zone_radius(state["anat"], theta)` gives the radius of the outline
  in any direction, for code outside the engine.
- **Poles.** The plexus leaves the disc fastest in a sector above and a sector below it, each
  leaning `pole_lean` = 14 ± 8 degrees to the temporal side.
- **Traits of the individual eye.** Besides the size of its avascular zone an eye has four
  numbers of its own: `caliber` = exp(0.055 N), a factor on every lumen diameter (0.90 to
  1.12); `vein_to_artery` = exp(0.06 N), a further factor on the diameters of its veins (0.89
  to 1.13); `h_macula` = 0.118 ± 0.005 mm, the spacing of the tissue sites at the centre of its
  macula, which is the demand of its macula (4.2); and `couple_reach` = 4.0 mm ± 20 %, the
  distance from the disc centre at which its trunks stop running as couples (4.6). The two
  caliber traits take no part in growth: the geometry applies them, and 5.2 says how their
  spreads were set. All are kept, with the cup radius in disc radii, the place where the
  central vessels surface and the number of planned vessels, in `state["anat"]["eye"]`, and
  travel with every node table.
- **Cup and central vessels** (`_cup_and_roots`). The cup is a circle of radius `cup_rel` =
  0.55 ± 0.055 disc radii (kept within 0.46 to 0.67) whose centre lies 0.27 ± 0.08 disc radii
  temporal of the disc centre (`cup_offset`); the centre is `state["anat"]["cup_center"]`.
  Nothing keeps the circle on the disc: in 2.8 % of eyes (seeds 0 to 2,999) it reaches beyond
  the rim, by 0.085 mm at most. The central vessels surface just outside its nasal edge:
  0.11 ± 0.07 disc radii beyond it (`hub_margin`), in a direction within about 10 degrees of
  nasal as seen from the centre of the cup. The central artery and the central vein come up
  `root_sep` = 0.16 mm apart, either to any side of the other.
- **Nerve-head plan** (`_nerve_head_plan`). Angles are about the disc centre. At either pole of
  the disc the two systems share a temporal exit, 14 ± 9 degrees from the pole towards the
  fovea, and a nasal exit, 42 ± 10 degrees from it towards the nasal side (`exit_temporal`,
  `exit_nasal`); the artery and the vein of an exit cross the rim 8 to 24 degrees apart
  (`exit_gap`). Which of the two lies on which side is chosen, in 85 % of the cases
  (`exit_order`), so that the straight ways of the artery and of the vein of the pole cross
  least. Each system reaches the two exits of a pole in one of three ways, drawn separately for
  each system and pole: by two main branches that are separate from where the central vessel
  surfaces (`division_apart`, 45 %); by a stem that divides on the disc, at 0.2 to 0.8 of its
  way (`division_fork`, 30 %); or by one vessel that reaches the rim between the two exits and
  whose division is left to growth (25 %). To these are added, per system: at each pole 0 or 1
  side branch of a main branch, which reaches the rim 16 to 48 degrees to one side of it; 1 to
  3 thin vessels to the temporal rim, towards the macula, within 58 degrees of the horizontal;
  2 to 4 thin vessels to the nasal rim, within 40 degrees of the horizontal; and 3 to 6 fine
  twigs from the nearest planned vessel to any part of the rim. In 30 % of eyes
  (`cilioretinal`) the artery has one more wide branch, across the cup to the temporal rim,
  within 40 degrees of the horizontal. An eye has 25 to 35 planned vessels (30 seeds), and
  every eye has a plan of its own.
- **Watersheds** (`_watersheds`). For each system a line temporal to the fovea,
  `y = s + three sinusoids of x`, with s = ± 0.70 mm (times 0.8 to 1.2), on opposite sides of the
  horizontal meridian for arteries and veins (which side is a coin toss), and undulations of
  0.13 to 0.25 mm at wavelengths of 1.7, 2.9 and 4.6 mm, drawn separately for the two systems.

### 4.2 The tissue (`build_plexus`)

Sites are random points pushed apart for `relax_iters` = 12 rounds, which gives an irregular,
isotropic arrangement at a prescribed spacing:

| Region | Spacing | Demand per area, mid-periphery = 1 |
|---|---|---|
| Imaged region: an ellipse of semi-axes `fine_axes` = (11.2, 8.8) mm about the fovea | `h` = 0.20 mm | 1 within 7 mm of the fovea, falling to 0.55 at 10 mm (`demand_fall`); nasal of the disc it falls by a further half between 2.2 and 4.6 mm nasal of the disc centre, measured horizontally (`nasal_fall`) |
| Centre of the macula, graded to `h` between 0.25 and 1.35 elliptical radii of the late field about a point 0.5 mm temporal of its centre | `h_macula` of the eye, 0.118 mm in the mean | 2.9 (2.4 to 3.4 between eyes) |
| A strip 0.5 mm wide along the horizontal meridian from 1 mm temporal of the fovea outwards (the raphe) | `h_raphe` = 0.17 mm | 1.4 |
| Nerve head | `h_disc` = 0.10 mm | `disc_demand` = 3.0 |
| Far periphery, out to `retina_radius` = 16 mm from (0.8, 0) | `h_coarse` = 0.60 mm | `periphery_demand` = 0.55 |
| Inside the outline of the avascular zone | no sites | |

A site of the imaged region stands for the demand of one cell of the 0.20 mm mesh, 0.0346 mm^2,
times the fall of the first row. The mesh is denser in the macula and every site there stands
for the same demand, so a denser mesh is a higher demand per area: that is how the model says
that the inner retina of the macula asks more of its vessels. The two falls say that the retina
thins towards the periphery and nasal of the disc; they were fitted to the vessel density of
the labels (4.9). A site of the nerve head stands for 0.026 mm^2. In the 30 seeds of the
evaluation (validation.md, section 3.4) a default eye has 11,600 to 12,200 sites, of which 221
to 339 lie on the nerve head; the nerve head asks for 5.7 to 8.8 mm^2 and the whole eye for
560 to 582 mm^2. Among 187 other eyes (the seeds from 1 to 200 that are not among the thirty)
single ones go a little beyond each of these ranges: 11,394 and 12,342 sites, 214 and 365 on
the nerve head with demands of 5.6 and 9.5 mm^2, and 548 and 587 mm^2 in all.

`plexus.site_demand(state)` gives the demand of every site to code outside the engine: one
number for each of `state["pts"]` in mm^2 of tissue supplied, the sites of the nerve head
among them with the demand of the nerve head, as a copy. The demand belongs to the tissue: a
site has it before a vessel reaches it, and it is the same at every step. The flow of a tree
at a site that it has reached (4.5) is the sum of the demands of that site and of all sites
that are perfused through it.

The mesh is the Delaunay triangulation of the sites without edges longer than 1.9 spacings and
without edges that come closer to the fovea than 0.9 of the outline of the avascular zone. Each
edge has a *hydraulic length*: its length times a log-normal factor (`edge_noise` = 0.35), the
irregularity of the primitive plexus, times the factor of the template described next. The mesh
is planar and a vascular system uses an edge at most once, which is why vessels of one system
never cross.

**The template** (`_direction_field`). The channels are not all alike: where the tissue has a
direction for vessels to follow, a channel along it conducts better than one across it. With phi
the angle between an edge and the radius from the disc centre, or from the fovea, the hydraulic
length of the edge is multiplied by

    exp( gain x weight x (1 - 2 cos^2 phi) )

| Where | Gain | An edge along the radius / across it | Weight |
|---|---|---|---|
| Nasal of the disc | `fibre_gain` = 0.22 | x 0.80 / x 1.25 | 1 within 55 degrees of the nasal horizontal as seen from the disc centre, 0 beyond 95 degrees (`fibre_sector`); rising over the first 0.5 mm outside the rim of the disc, and with no outer limit |
| A collar round the whole disc | `collar_gain` = 0.35 | x 0.70 / x 1.42 | rising over the first 0.3 mm outside the rim, 1 up to 0.5 mm and 0 from 1.4 mm (`collar_reach`) |
| Round the fovea | `foveal_gain` = 0.45 | x 0.64 / x 1.57 | 1 within 1.5 mm of the fovea, 0 from 2.4 mm (`foveal_reach`) |

Where the first two overlap the stronger one holds; the third is added. The field is there
before any vessel and does not change. The reason given for it: in the human fetal retina
astrocytes lie along the optic axons and with the developing vessels and run ahead of the
vessels by 150 um to a few hundred um (Provis et al. 1997; Provis 2001), committed astrocytes
are found with formed vessels and nerve fibre bundles (Chan-Ling et al. 2004), and vessels
develop along the densest regions of axons (Hood et al. 2008); the nerve fibres leave the disc
radially. The model has no astrocytes and no nerve fibre layer, only this field. Its gains were
set on drawings (4.9); what it does to the direction of vessels is in
[section 6](#6-parameters).

### 4.3 The nerve head (`_nerve_head_vessels`, `init_state`)

The planned vessels are laid along mesh edges on the disc: 63 to 100 sites per system in six
seeds. Each is a walk over sites of the disc from a site of its system towards its place on
the rim, always to the neighbour nearest to that place, for as long as each step comes closer.
The main branches of both systems are laid first, then the side branches and thin vessels, then
the fine twigs. A vessel never steps on a site of its own system; it may cross the other system
but not run along it. All but the thin vessels towards the macula and the wide temporal branch
first try a way round the part of the cup that their system stays out of (`cup_keep_out`: 0.45
to 1.0 cup radii, drawn for each system, so that the artery and the vein do not follow the same
wall) and go through the cup only if that way does not arrive.

These channels conduct well from the start. The hydraulic length of a stem and of the wide
temporal branch is multiplied by `papillary_resistance` = 0.1, that of a main branch by
0.1 x exp(0.5 N) = 0.04 to 0.27 (`trunk_resistance_sd`), which makes the trunks of an eye
unequal; that of a thin vessel towards the macula by 0.15 to 0.7, of a side branch or a nasal
thin vessel by 0.3 to 2.5 and of a fine twig by 0.3 to 1.5. The low resistance matters: a
prescribed channel without it is not the hydraulically shortest way to the rim, receives no
flow and never becomes a trunk.

The plan prescribes courses, not calibers. Which planned vessel becomes a vessel at all is
decided by the flow that the retina sends through it. In six finished eyes (seeds 11, 15, 202,
909, 4242 and 123456; flow read at 0.8 of the way along each planned vessel):

| Kind | Planned | Carry at least 0.485 mm^2, a vessel that a photograph shows | Thinner vessels | Capillary paths | Flow, mm^2 |
|---|---|---|---|---|---|
| Stems | 3 | 3 | 0 | 0 | 260 to 286 |
| Main branches | 40 | 29 | 7 | 4 | up to 246, median 63 |
| Side branches | 10 | 2 | 3 | 5 | up to 47 |
| Thin vessels towards the macula | 26 | 9 | 11 | 6 | up to 16 |
| Thin vessels to the nasal rim | 38 | 2 | 5 | 31 | up to 40 |
| Fine twigs | 56 | 5 | 6 | 45 | up to 160 |
| Wide temporal branch (2 of the 6 eyes) | 2 | 0 | 2 | 0 | 0.23 and 0.08 |

So the plan gives an eye its unequal trunks and some of its vessels towards the macula. Most
thin vessels that cross the rim of the disc are grown side branches of the trunks; the planned
nasal and fine twigs are for the most part preferred capillary paths, a few of which the retina
turns into vessels of any size; and the branch that stands for a cilioretinal artery did not
become a vessel that a photograph shows in either eye that had it.

At the start the plexus exists on the planned vessels, on the disc sites next to them and on
the disc within 0.25 mm of the place where the central vessels surface (199 to 275 sites in six
seeds). The nerve head has a demand, so its vessels carry flow from the first moment: 1.6 to
2.6 mm^2 at each root. The node table of day 0 holds those that carry at least `q_min` (in
the default eye 279 nodes and 10.5 mm of vessel, 9 to 33 um wide).

### 4.4 The spread of the plexus (`_competence`, `_competence_now`, `_colonise`)

A site joins the plexus when its *progress* reaches 1. Each step, a site that is not yet
vascular and has a perfused neighbour (vascular, and attached to both systems) gains

    progress += dt x competence(site) x max over perfused neighbours of (supply / edge length)

so a fully supplied front in fully competent tissue crosses one 0.2 mm edge per step.

**Competence** says how readily the tissue admits vessels (1 in open retina):

    competence = (1 - 0.92 x late) x (1 - loss x beside x near)        0.10 on the nerve head

- `late` is the late field of 4.1 (`slow_kappa` = 0.92): the middle of the macular region is
  nearly closed.
- `beside` is 0 in the direction of the pole of the site's half of the disc and 1 at right
  angles to it; `near` fades with the distance from the disc rim, over `polar_reach` = 0.3 mm on
  the temporal side and `polar_reach_nasal` = 1.5 mm on the nasal side; `loss` is `polar_bias` =
  0.6 temporal and `polar_bias_nasal` = 0.65 nasal of the disc centre. The plexus therefore
  leaves the disc at its poles first. The reason given for the rule is that vessels develop
  along the densest bundles of nerve fibres (Hood et al. 2008), which enter the disc above and
  below. In the engine that this package held before, the loss was 0.85 on both sides and
  reached 5 mm on the nasal side: no thin vessel then crossed the temporal rim of the disc, and
  the nasal retina was entered from the poles by forking trees.

**The macular delay** has two parts (`_competence_now`):

- *The late field outside the core.* Until the plexus has grown round the field (every site that
  borders it from outside is vascular), its competence is multiplied by `outer_early` = 0.35.
  From then on it is at least `field_speed` = 0.3. The arcades form while the field is all but
  closed.
- *The foveal core.* Its competence is 0 until the plexus has grown round the core. Then the core
  matures towards the fovea: a core site becomes competent (`macula_speed` = 0.3) when a wave
  that starts at the far end of the core has come in to where it finds the site, at
  `macula_wave` = 0.3 mm per mm of front advance. The wave finds a site at its distance from the
  fovea plus an irregularity, a smooth random field with a standard deviation of
  `wave_roughness` = 0.35 mm: the plexus closes on the fovea from all sides, here sooner and
  there later. Without the wave the core filled from its long upper and lower rim and left a
  horizontal slit. In real eyes the growth of vessels into the central area is described as
  retarded (Provis 2001); the model has the delay as a rule, not its cause.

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
  mm of front advance: `plastic_age` = 3.5 mm (17.5 days), or `plastic_age_vessel` = 1.5 mm once
  its channel carries `q_mature` = 5.2 mm^2 (a vessel of 45 to 49 um). In the late field outside
  the core it is at least `plastic_age_field` = 8 mm, so that the feeders of the macula can merge.
  Within 2.0 mm of the disc centre it is at least `plastic_age_proximal` = 10 mm (fading out at
  4.5 mm), so that the first trunks settle late. In the foveal core it is at most an age that
  differs from place to place: `plastic_age_macula` = 1.3 mm in the median, times a smooth
  random field with a standard deviation of `plastic_macula_sd` = 0.8 in its logarithm (0.26 to
  6.4 mm). The twigs of the macula therefore settle here sooner and there later, and its end
  branches are unequal. The prescribed vessels of the nerve head never move.

### 4.6 Artery and vein (`_avoidance`, `_couple_lanes`, `_edge_gradient`)

The two systems act on each other through the artery/vein factor of a channel's resistance. A
site is *on a vessel* of the other system when that system carries at least `q_vessel` =
0.485 mm^2 there, the flow of the thinnest vessel a fundus photograph shows.

- **Avoidance.** An edge that touches a vessel of the other system has its resistance raised by
  `beta_touch` = 0.9, and one that runs along such a vessel by `beta_share` = 40, which is
  prohibitive. Arterioles and venules therefore alternate. Within 1.0 mm of the disc centre the
  touch penalty is off and it reaches its full value at 2.5 mm (`disc_relief`): at the nerve head
  the trunks are bundled and cannot keep out of each other's way. The rule acts between
  vessels, that is from `q_vessel` up. The node table holds channels from `q_min` = 0.07 mm^2,
  and most of its length is thinner than `q_vessel`: outside the nerve head 620 to 750 plexus
  edges of a default eye, 13 to 15 % of the vessel length between sites, hold a vessel of the
  table of each system, at least one of the two below `q_vessel` (the 30 eyes of the
  evaluation; drawn 23 to 34 um apart in the median). In 19 to 46 of them per eye the vein is
  a vessel in the sense of the rule (up to 110 um wide) and in 16 to 44 the artery (up to
  85 um): a thin channel had settled in the edge before the other system's vessel grew past
  `q_vessel`. On the nerve head, where the planned vessels do not move, 10 to 37 further edges
  per eye hold a vessel of each system: a trunk of up to 181 um (vein) or 133 um (artery) in
  up to 18 and 13 of them, with a thin channel of the other system.
- **Couples.** Next to the disc the opposite holds for trunks. An edge in the lane beside a trunk
  of the other system (a channel carrying at least `q_pair` = 18 mm^2, a vessel of 63 to 71 um)
  has its resistance lowered by up to `pair_gain` = 0.66: in full within 1.5 mm of the disc
  centre and not at all beyond the `couple_reach` of the eye, 2.5 to 5.4 mm in 30 seeds
  (`pair_reach`, `pair_reach_sd`). In the engine that this package held before, the lanes
  reached from 3.5 to 7 mm in every eye, beside any trunk of 10 mm^2, and an artery and a vein
  ran as parallels for too long (validation.md, section 4.7). With the present values the rule
  leaves no mark that the scorecard sees ([section 6](#6-parameters)); an artery and a vein
  leave the disc together because the plan gives them a common exit.
- **Watersheds.** An edge across a system's own watershed line (4.1) resists flow in that system
  by `raphe_base` + (flow / `raphe_q`) ^ `raphe_power` = 12 + (flow / 0.4 mm^2)^3 times an
  ordinary edge. At capillary-level flow the factor is 12, enough to hold the watershed of each
  system on its line. It rises steeply with flow (14 at the flow of the thinnest visible twig, 28
  at 1 mm^2, about 2,000 at 5 mm^2), so twigs end across the line and vessels of 40 um or more
  do not cross it. Because the two lines lie on
  opposite sides of the meridian, the end twigs of the arterial tree from one side and of the
  venous tree from the other overlap in the band between them, and the meridian is not a
  vessel-free stripe. The two lines are a device: what can be defended is that the watersheds of
  the two systems need not coincide, not these particular lines. What the judges of the
  fourth panel saw in that band is in [section 10](#10-known-differences-from-real-eyes).

Within a step the plexus spreads first; then each system in turn (the artery first in odd steps,
the vein first in even ones) senses the other, attaches the sites that the plexus has entered
(up to four rounds), remodels in three sweeps and makes one look-ahead sweep.

### 4.7 The end of development (`step`, `_finish`)

Development is complete when no site is left for the front and `settle` = 3.5 mm of front advance
(17.5 days) have passed since the last site was entered, or after `max_steps` = 420 steps
whatever the state. Then every venous vessel (a channel of at least `q_vessel`) that lies in the
same plexus edge as an arterial vessel selects its channel again, for up to 12 rounds, under a
resistance that drives it out of the edge. One that cannot leave stays where it is, with
everything it drains: a planned vessel of the nerve head never moves, and its edge is cheap
for the other system too. The number of edges left so is `shared_edges_left` in the state and
in the output (`geometry_stats`), and the simulation logs a warning when it is not 0. Where
the rounds ran (in one of the 30 eyes of the evaluation, seed 103, in which the vein left its
edge), the venous pressures are computed once more under the rules of development, so the
state does not keep those of the resistance of the rounds.

It is 0 in every eye of the scorecards, of the figures and of the panels, and 1, seldom 2, in
about one default eye in a hundred. Two screens of 1,000 seeds in all (30000 to 30599 and 40000
to 40399; seed 30086 is one) found 11 such eyes, every one with the edge on its nerve head: in
the seven that were looked at closely, an edge of 0.07 to 0.13 mm there holds an artery and a
vein at once, drawn 17 to 150 um apart at its ends. The screens followed only eyes that had
such an edge early in development, so they are a lower bound. Of the 120 eyes of the
calibration (validation.md, section 3.7), all checked when they were complete, one keeps an
edge of another kind (seed 45234): 0.12 mm long and 1.9 mm from the fovea, between a vein of
26 um and an artery of 24 um that are both just wide enough to count as vessels. Until this step was
corrected it cut such a vein back to capillary level with everything it drained, without a
warning: the eleven eyes lost 10 to 48 % of their venous tree, most of them a whole temporal
arcade, and the eye of the calibration a twig of 1 mm.

### 4.8 The timeline of a default eye

Measured on six seeds (11, 15, 202, 909, 4242, 123456) with the engine at its defaults:

| Event | Day of development |
|---|---|
| A quarter of the retinal sites entered | 47 to 51 |
| Half | 77 to 86 |
| Three quarters | 112 to 123 |
| The late field opens | 117 to 130 |
| The foveal core opens | 152 to 180 |
| Last site entered | 199 to 230 |
| Development complete | 217 to 248 |

Over 30 seeds development is complete on day 206 to 252 (mean 229, one step a day), and over
220 eyes on day 193 to 266; the default specification runs to day 320.

### 4.9 What the rules of the nerve head, the template and the demand were set against

The plan of the nerve head, the template of directions, the two falls of demand and the outline
of the avascular zone are new with this engine. While they were set, drawings of six eyes
(seeds 11, 31, 77, 202, 909 and 4242) were measured with the same code as the 15 real masks,
beside drawings of five eyes of the engine that this package held before:

| Quantity on drawings | 15 real masks | The engine before | This growth model |
|---|---|---|---|
| Vessels that cross the rim of the disc | 17.8 ± 3.2 | 11.0 ± 2.1 | 15.8 ± 1.6 |
| of them drawn wider than 80 um / 40 to 80 um / thinner | 6.3 / 4.8 / 6.7 | 4.8 / 3.2 / 3.0 | 6.8 / 6.2 / 2.8 |
| Vessels nasal of the disc: angle to the radius from the disc, degrees | 18.7 ± 5.1 | 30.6 ± 4.0 | 15.2 ± 2.1 |
| branch points per mm of them | 0.51 ± 0.13 | 0.58 ± 0.12 | 0.49 ± 0.08 |
| Centreline per area beyond 0.88 of the field radius over that between 0.50 and 0.78 of it, temporal / nasal half | 0.70 / 0.70 | 0.87 / 0.74 | 0.74 / 0.66 |
| Largest circle about the fovea without a labelled vessel, radius in mm | 0.63 ± 0.11 | 0.78 ± 0.12 | 0.70 ± 0.05 |
| Share of the cup that is label (the cup taken as a circle of 0.55 disc radii, 0.27 disc radii temporal of the disc centre) | 0.12 ± 0.08 | 0.31 ± 0.10 | 0.24 ± 0.06 |
| Branch points and crossings of the drawing between 1.0 and 1.5 disc radii from the disc centre | 6.5 ± 3.3 | 9.8 ± 3.4 | 12.7 ± 5.5 |

Three things have to be said about this table. The six eyes are the ones on which the rules
were tuned: it describes what the rules did and is not a test of them. The drawings were made
with the path model of the engine before and without the caliber traits, through an earlier
state of the model of the labeller, and the measurements were not repeated on the engine as
packaged. And three of its rows are misses: vessels thinner than 40 um across the rim of the
disc are still too few, the cup holds twice the label of a real cup, and just outside the rim
the vessels branch and cross twice as often as real ones.

## 5. From channels to vessels

`geometry.vessel_nodes(state)` reads a growth state, at any step, through its interface only
(site positions, the two trees with parents, flows and roots, and the landmarks and traits of
the eye) and returns the node table. It does not change the state, and the same state always
gives the same table. Its one pseudo-random ingredient, the noise of 5.6, is seeded with the
landmarks and the first tissue sites of the eye: it is the same at every step of the
development of one eye and another in every eye.

### 5.1 Which channels are vessels (`_select`)

A channel is a vessel when it supplies at least `q_min` = 0.07 mm^2 of tissue and hangs on a
vessel. The rest is the capillary bed, which is not output. Within 7 mm of the fovea a site
stands for 0.0346 mm^2, so a vessel there carries the demand of at least three sites
(0.104 mm^2, 10.6 um in an eye of average caliber); further out, where a site stands for less,
the thinnest vessels carry just over `q_min` (8.6 um). With the caliber traits of the eye the
thinnest vessel is 7.3 to 9.6 um wide (30 seeds). Of the 3,414 mm of vessel of the default eye,
66.5 % is thinner than the 23.5 um that a fundus photograph begins to show, 18.7 % is 23.5 to
40 um wide, 12.4 % is 40 to 80 um and 2.4 % is wider.

### 5.2 Calibers from flow (`diameter_um`)

The lumen diameter is a function of the flow, of the vessel type and of the eye: a straight
line in log-log between anchors (flow in mm^2 of tissue, diameter in um), times the two caliber
traits of the eye.

| Anchor | Flow | Diameter | What it is |
|---|---|---|---|
| `capillary` | 0.035 | 6.0 | the channel of one patch of tissue |
| `twig` | 0.485 | 23.5 | the thinnest twig that a fundus photograph shows |
| `artery_trunk` | 160 | 113 | the widest arteriole that leaves the disc |
| `vein_trunk` | 200 | 150 | the widest venule that leaves the disc |

Diameter goes as flow^(1/k) with k = 1.93 below the twig anchor and k = 3.69 (arteries) or 3.25
(veins) above it; the central vessels on the nerve head, which carry more than the trunk anchors,
follow the same lines (159 and 207 um at 570 mm^2 in an eye of average caliber). Consequences: within an eye the radius is a
function of flow and type alone; a vessel never widens downstream; a parent and its daughters
obey d0^k = d1^k + d2^k exactly where flows add and all three are on one line; and the exponents
are steeper than Murray's 3 and than the measured junction exponents of section 3. At junctions
with a parent lumen of 50 to 100 um the exponent is 3.69 and 3.25 where both daughters are wider
than the twig anchor and about 3.2 and 2.9 where the smaller one is thinner (default eye),
because thin daughters follow the steeper line.

**The traits of the eye.** Every diameter is multiplied by the `caliber` of the eye and that of
a vein also by its `vein_to_artery` (4.1; the geometry parameters `eye_caliber` and
`eye_vein_to_artery`, 1.0 each, multiply the same two factors). The factor acts inside the
caliber law, so everything that depends on a caliber uses the calibers of the eye: the rods,
the wall tensions, which vessels are tied as couples. Which channels are vessels does not
depend on it.

**How much eyes differ in caliber** (`eye_caliber_sd` = 0.055 and `eye_vein_to_artery_sd` =
0.06, the standard deviations of the logarithms of the two factors). The caliber trait does two
things to a drawing of an eye. It widens or narrows the trunks, and it moves a large population
of twigs across the caliber at which a labeller stops, so that the vessel area of a drawing goes
as about the power 1.5 of the factor: an eye of thin calibers is drawn sparse and one of wide
calibers heavy. The spread was first set by the trunks alone, to 0.07: the mean width of the
four widest arteries and the four widest veins between 1.5 and 2.5 disc radii from the disc
centre is 114 ± 9 um in the labels of the 15 real eyes, a spread of 8 %, where the engine
without a trait gave 3 to 5 %. The eyes of the fourth blind panel were grown with that value,
and the panel and the scorecards found the second effect: the drawings differed in their amount
of vessel more than real masks do, and the thinnest eyes were the sparsest tiles of the panel
(validation.md, sections 3.7 and 4.8). The spread was then calibrated on drawings. With 0.055
the vessel area differs between drawings of simulated eyes as it does between the 15 real masks,
with a standard deviation of 1.0 % of the field in both, where with 0.07 it differed 1.2 times
as much. The arteriolar trunks pay for that. Read on the same drawings, the central retinal
arteriolar equivalent differs 0.64 and 0.65 times as much as between the real labels in two sets
of 60 eyes, and the venular one, whose calibers carry the vein trait as well, 0.80 and 0.85
times; on the networks of 30 eyes their standard deviations are 10 and 22 um, where the real
labels have 15 and 22. One factor on every diameter cannot give both spreads: in the real eyes
the vessel area follows the level of the trunk calibers with a power of about 1, not 1.5, and a
spread of 0.10, at which the arteriolar equivalent of the networks has its real spread, makes
the vessel area of drawings differ 1.5 times as much as between real masks. The spread of the
vein trait was left at 0.06: the ratio of the two equivalents has a standard deviation of 0.042
between the 30 eyes (real 0.041), and a third of the real one without the trait. Neither spread
takes part in growth, so a seed is the same tree with the same flows at any value of the two,
and with `eye_caliber_sd` 0.07 the package grows the eyes that the fourth panel saw. What is
left of sparse and heavy drawings is in [section 10](#10-known-differences-from-real-eyes).

**The anchors** are in micrometres of true lumen. The trunk anchors give the vessels at the disc
the calibers that the HRF labels show. The twig anchor was calibrated on drawings, and again for
this engine: of 22.0, 22.75, 23.5, 24.25 and 25.0 um, 23.5 um is the value at which drawings of
four eyes, made as an expert would label them at 5.3 um per pixel, had the centreline density
of the real masks (0.06 of their standard deviation above their mean; vessel area 0.05 below
it, free ends 0.4 below). The package draws at 5.2 um per pixel, which shows a little more of
the tree: in its drawings of 30 eyes the centreline density is 0.7 standard deviations above
the real mean (validation.md, section 3.6). [Section 6](#6-parameters) has what the anchor
does to the scorecard.

### 5.3 Where a side branch leaves its trunk (`_place_junctions`)

On the plexus a side branch leaves at a site of its trunk, at the angle of a mesh edge. In the
model the junction slides along the trunk to where three wall tensions balance, the tension of a
vessel being its caliber to the power `tension_exponent` = 1.25. A new node is put on the trunk
there (at most 0.45 of the trunk's plexus edge and 0.2 mm away, feet at least 0.03 mm apart). A
moved branch that would cross another vessel goes back to its site. Per tree 1,330 to 1,460
feet are moved and 7 to 26 sent back in the 30 seeds of the evaluation (1,284 moved, and 5
and 29 sent back, in other eyes). Junctions on the nerve head stay where they are.

### 5.4 Paths (`_prepare`, `_energy`, `vessel_nodes`)

Every plexus edge of a vessel is cut into pieces of at most 0.05 mm, six at most (the long edges
of the far periphery give segments of up to 0.25 mm). The number of pieces is the length over
0.05 mm, rounded up, and the feet that 5.3 moves as far as they may go leave stretches of
exactly 0.2 mm: whether such a stretch is cut into four or into five pieces hangs on the last
binary digit of its length. The tree, its flows and its calibers do not depend on that, but the
number of nodes of an eye can differ by a few where floating-point arithmetic rounds
differently: by one or two between two caliber factors that differ in their last digit, and by
one to nine of some 60,000 in two eyes (seeds 86 and 123456) when every length of the geometry
was rounded otherwise in its last binary digit, the nodes at the tissue sites then moving by 1.5
um at most. Between the Python and NumPy versions tried on one machine the count did not differ.
Then every vessel is treated as an elastic rod embedded in the tissue it grew in. With the place
a that holds a node (its place on the plexus, moved near forks as 5.5 says), the energy of a
configuration is

    sum over nodes      k |x - a|^2                    the tissue holds the node at its place a
    sum over segments   s (Ls^2 / l) |x - x_parent|^2  wall tension straightens the vessel
    sum over courses    h Lb^4 l |curvature|^2         the rod resists bending
    sum over couples    c |(x_a - x_v) - offset|^2     tissue between an artery and a vein (5.6)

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
- Tissue moves with the vessel that displaces it: after a first solution the places of the nodes
  of every side branch are shifted by the displacement of the trunk node it hangs on, fading over
  `drag_lengths` = 1.5 bending lengths of the trunk, and the balance is solved again.

The energy is quadratic, so the balance is one sparse linear system for all nodes of both trees,
factorised once and solved directly. Roots and tips are pinned. The largest displacement of a
node from the plexus is 0.16 to 0.32 mm in the 30 seeds (0.34 mm in another eye).

### 5.5 Forks open (`_fork_shift`)

The two daughters of a real fork of comparable calibers leave each other at about a right
angle; the plexus edges on which the daughters of the model grew meet more narrowly. Before the
balance is solved, the places that hold the nodes of the two daughters are therefore turned
about the branch point, away from each other. With rho the caliber of the side branch over that
of the continuation of the trunk, the side branch is turned by

    36 degrees x (rho - 0.45) / (0.95 - 0.45)        limited to 0 to 36 degrees (`fork_open`, `fork_from`, `fork_full`)

and the continuation by 20 degrees x (rho - 0.15) / (0.95 - 0.15), limited likewise
(`fork_open_main`). The turn fades along a daughter as a Gaussian of width `fork_reach` =
0.22 mm, or of 1.5 bending lengths of the daughter if that is more, and moves no place further
than `fork_shift_max` = 0.08 mm. A side branch below 0.15 of the caliber of the continuation
changes nothing: the trunk still passes it without a mark. Forks on the nerve head, forks at a root and
forks whose side branch is thinner than `fork_min_um` = 18 um stay as they grew. The rods make
of the turned places what their stiffness allows: a thin daughter follows closely, a thick one
in part.

The rule was set on nine artery/vein labels and on eight networks of the two growth models of
the third panel. By the caliber of the side branch relative to its parent (under 0.35, 0.35 to
0.55, 0.55 to 0.75, above), the angle between the daughters was 93, 91, 85 and 98 degrees in the
real labels, 88, 85, 74 and 73 degrees in drawings before the rule and 88, 86, 79 and 80 with
it: 5 of the 11 and 7 of the 25 degrees that the two upper classes lacked. Measured with arms
of 0.5 mm instead of 0.16 mm, the real forks were still 84 to 87 degrees apart and those of the
model before the rule 67: real daughters keep diverging, so most of what is missing is where
the plexus sends the daughters, not how the corner is drawn. In the scorecard of the package
the angle between daughters is 72.1 degrees against 81.4; in four eyes the rule accounts for
1.6 degrees of it ([section 6](#6-parameters)).

### 5.6 An artery and a vein side by side (`_couples`)

Every artery node at least `couple_min_um` = 28 um wide with a vein node of that size within
`couple_reach` = 0.3 mm is tied to it by a spring on their offset, so the two rods move as one
bundle and a crossing keeps its place. Where the two courses are parallel (within 30 degrees)
they are a couple: the artery stays on the side of the vein on which the plexus has it. Side and
distance are averaged along the artery over about 0.3 mm each way, so a zigzag of the plexus
does not make a couple cross back and forth.

The gap between the walls of a couple is

    max( couple_spread x distance on the plexus - the two radii, slit ) x (1 + 0.75 n), limited to 0 to 3

with `couple_spread` = 1.0, `slit` = 0.03 mm and n a smooth noise of unit variance that is fixed
in the tissue (`couple_breath` = 0.75, `couple_breath_max` = 3.0). The noise is the sum of 24
plane waves with correlation lengths of 0.22 and 0.55 mm (`couple_waves`), read at the point
midway between the two vessels. The gap therefore breathes along a couple: it closes until the
walls touch (on about 9 % of the length, where n is below -1.33) and opens to three times its
width, and the two courses are not copies of each other. The factor is never negative, so the
artery keeps its side and the breathing neither makes nor removes a crossing. An eye has 1,200
to 2,800 ties, 150 to 540 of them between the vessels of a couple (30 seeds).

Measured on the nine artery/vein labels where an artery wider than 45 um has a vein alongside,
the gap between the walls is 19, 58, 120, 183 and 224 um at the 10th, 25th, 50th, 75th and 90th
percentile and the walls are in contact over 8.5 % of the length. A constant gap, as the engine
before had it, gave 54, 102, 144, 195 and 232 um and 2.7 %; the breathing gap gave 27, 58, 131,
199 and 236 um and 5.8 % (eight networks of the growth models of the third panel). The spread
of 1.0 was set on drawings of four eyes of this engine, by the number and length of narrow
slits between parallel vessels; with it the drawings still had fewer such slits than the real
masks (2.4 runs per eye against 4.9 ± 3.7).

### 5.7 The nerve head, and no crossings within a system (`_energy`, `_remove_crossings`)

**The nerve head** (within 1.02 disc radii of the disc centre; for the feet of side branches
1.05). The feet of side branches stay where they grew, forks are neither weakened nor opened,
and branch points are held `disc_hold` = 8 times more firmly. No rod passes through a root: every trunk is a course of its own from
the point where its central vessel surfaces, in the direction that its channel has there. An
artery and a vein are not held apart on the nerve head, where real ones lie on each other; the
plain springs on their offset still act.

**Crossings.** The places on the plexus are planar. Where the balance has made two vessels of
one system cross, the thinner one first follows the displacement of the larger one; if that
does not help, the nodes involved fall back to their places on the plexus, and then their
neighbours. In 30 eyes this touches 0 to 50 nodes per eye (median 12.5, mean 13.5; 0 to 50 in
the arteries and 0 to 24 in the veins), more than with the engine before (median 0, mean 2.2,
at most 17). In six eyes that were examined, five of them among the seven with the most such
nodes, the count fell from 159 nodes in all to 139 without the opening of forks, 124 without
the breathing of couples, 102 without either and 86 without any tie between arteries and
veins: each of these rules moves vessels towards their neighbours. Where nodes fall back, a
vessel takes the corners of the plexus again: in seed 107 that left four corners of 47 to 75
degrees in an arcade artery of 116 um (validation.md, section 3.4). No eye of any evaluation
has a crossing within a system.

## 6. Parameters

`plexus.PARAMS` has 124 parameters and `geometry.GEOMETRY_PARAMS` 42; each has a comment with
its unit and meaning in the code. Every one is a number or a flat tuple of numbers, and every
one can be set in a model specification under `retinal_vasculature.plexus` and
`retinal_vasculature.geometry`, or given to the functions of the `retina` package as a
dictionary. A name that the engine does not have is an error in both places, and so is a list
with another number of values than its default has. Two lists may have another length:
`plexus.carry_levels`, which may also be empty (no look-ahead sweep is then made), and
`geometry.couple_waves`, which takes one value or more. One parameter cannot be set in a
specification: `dt`, which follows from the step size (section 7). The ones a user is most
likely to change:

| Parameter | Default | What it does |
|---|---|---|
| `randomness.random_seed` | 123456 | Which eye. |
| `plexus.h` | 0.20 mm | Spacing of tissue sites in the imaged region: the resolution. The eye is another one, cost goes with the number of sites, and because the macula keeps its own spacing its demand per area goes as (h / h_macula)^2. |
| `plexus.h_macula`, `h_macula_sd`, `macula_dense_rho`, `macula_dense_shift` | 0.118 mm; 0.005 mm; (0.25, 1.35); 0.5 mm | Demand of the macula, a trait of the eye. A lower `h_macula` puts more vessel round the fovea. |
| `plexus.h_raphe`, `raphe_band` | 0.17 mm; 0.5 mm | Denser plexus along the temporal meridian, so that twigs stay visible up to it. A device, not anatomy. |
| `plexus.demand_fall`, `periphery_demand`, `nasal_fall`, `disc_demand` | (7, 10) mm; 0.55; (2.2, 4.6, 0.5); 3.0 | The fall of demand towards the periphery and nasal of the disc, and the demand of the nerve head. |
| `plexus.faz_radius`, `faz_radius_sd`, `faz_oval`, `faz_lobes` | 0.42 mm; 0.12; (0, 0.15); 0.07 | The zone without tissue sites round the fovea: its radius in the median eye, the spread of that radius between eyes, its elongation and its lobes. |
| `plexus.disc`, `disc_sd`, `disc_radius`, `disc_radius_sd` | (4.7, 0.5); (0.28, 0.26); 0.90 mm; 0.05 | Position and size of the optic disc and how much they vary between eyes. |
| `plexus.cup_rel`, `cup_offset`, `hub_margin`, `cup_keep_out` | 0.55; (0.27, 0.08); (0.11, 0.07) disc radii; (0.45, 1.0) cup radii | The cup of the nerve head, where the central vessels surface beside it, and how much of it the larger vessels go round. |
| `plexus.exit_temporal`, `exit_nasal`, `exit_gap`, `division_apart`, `division_fork` | (14, 9); (42, 10); (8, 24) degrees; 0.45; 0.30 | The main branches on the nerve head: where they cross the rim, how far the artery and the vein of an exit are apart, and how often the two branches of a pole start apart or as a stem that forks. |
| `plexus.side_branches`, `papillomacular`, `nasal_twigs`, `fine_twigs`, `cilioretinal` | (0, 1); (1, 3); (2, 4); (3, 6); 0.3 | Numbers of the smaller planned vessels. Weak levers: most of them stay capillary paths (4.3). |
| `plexus.papillary_resistance`, `trunk_resistance_sd` | 0.1; 0.5 | Resistance of the planned stems and main branches relative to a plexus edge, and how unequal the main branches are. Near 1 the trunks leave the disc elsewhere. |
| `plexus.fibre_gain`, `collar_gain`, `foveal_gain` | 0.22; 0.35; 0.45 | Strength of the template of directions nasal of the disc, round the disc and round the fovea. 0 switches one off. |
| `plexus.polar_bias`, `polar_bias_nasal`, `polar_reach_nasal`, `pole_lean` | 0.6; 0.65; 1.5 mm; 14 degrees | How strongly, how far out and leaning which way the plexus leaves the disc at its poles first. |
| `plexus.zone_temporal`, `slow_axis_y`, `slow_kappa`, `outer_early` | -4.25 mm; 3.0 mm; 0.92; 0.35 | Extent and strength of the late field, around which the arcades form. With `outer_early` 1 the field is open from the start. |
| `plexus.core_axes`, `macula_speed`, `macula_wave`, `wave_roughness` | (1.5, 1.15) mm; 0.3; 0.3; 0.35 mm | The foveal core, which is closed until encircled and then fills towards the fovea, irregularly. |
| `plexus.q0`, `alpha` | 6.93 mm^2; 1.0 | Adaptation of conductance to flow, which makes the hierarchy. |
| `plexus.plastic_age`, `plastic_age_vessel`, `plastic_age_field`, `plastic_age_proximal`, `plastic_age_macula` | 3.5; 1.5; 8; 10; 1.3 mm | How long sites keep selecting their channel: in general, on vessels, in the late field, next to the disc, in the core. |
| `plexus.beta_touch`, `beta_share` | 0.9; 40 | Avoidance of the other system's vessels: on contact, and along them. |
| `plexus.pair_gain`, `q_pair`, `pair_reach`, `pair_reach_sd` | 0.66; 18 mm^2; (1.5, 4.0) mm; 0.2 | Lanes beside the trunks of the other system next to the disc, and how far they reach, a trait of the eye. 0 switches them off. |
| `plexus.raphe_sep`, `raphe_sys_wave`, `raphe_base` | 0.70 mm; 0.25 mm; 12 | The watershed of each system temporal to the fovea: displacement, undulation and strength. |
| `plexus.eye_caliber_sd`, `eye_vein_to_artery_sd` | 0.055; 0.06 | Spread between eyes of the two caliber traits (5.2). With both at 0 every eye has the calibers of the average eye and the same tree as before; with the first at 0.07 the eyes are those that the fourth blind panel saw. |
| `plexus.front_speed_mm_per_day` with `time.step_size` | 0.2; 1 day | Their product is the front advance per step. The engine is calibrated for 0.2 mm; see section 7. |
| `geometry.q_min` | 0.07 mm^2 | The thinnest channel that is output as a vessel. |
| `geometry.twig` | (0.485, 23.5) | Flow and diameter of the thinnest vessel a photograph shows. Moves every caliber between capillary and trunk, and with it how much of the tree a label would show. |
| `geometry.artery_trunk`, `vein_trunk` | (160, 113); (200, 150) | Flow and diameter of the widest arteriole and venule at the disc. |
| `geometry.eye_caliber`, `eye_vein_to_artery` | 1.0; 1.0 | Factors on every lumen diameter and on those of veins, which the traits of the eye multiply. |
| `geometry.bend_100um`, `bend_exponent`, `straighten_diameters` | 0.40 mm; 1.5; 4 | Stiffness of the rods: how smooth wide vessels are and how crooked thin ones stay. |
| `geometry.fork_open`, `fork_open_main`, `fork_reach` | 36 degrees; 20 degrees; 0.22 mm | Opening of forks of comparable daughters. With both angles at 0 forks stay as they grew. |
| `geometry.couple_spread`, `slit`, `couple_breath`, `couple_waves` | 1.0; 0.03 mm; 0.75; (0.22, 0.55) mm | Distance between the artery and the vein of a couple, and how much and over what lengths their gap varies. |
| `retinal_vasculature.geometry_interval` | 30 steps | How often calibers and paths are computed while the eye develops (section 7); with 0 only before the first step and when development is complete. Does not change the eye. |

### Measured effects of some parameters

Each row is the mean over seeds 101 to 104 of eyes grown with one setting changed and read by
the anatomy scorecard ([validation.md](validation.md), section 3). A change to a growth parameter
also changes the realisation of the eye, and four eyes differ among themselves (the four default
eyes have 31 to 63 artery-vein crossings), so only large effects can be read off this table.
The geometry settings of the last rows, and the row without caliber traits, act on the same
four growth states as the default row.

| Setting | Steps | Labelled centreline, DFD per DFD^2 | Artery-vein crossings | Artery to nearest vein, DFD | What else changes |
|---|---|---|---|---|---|
| HRF labels | | 9.43 ± 0.84 | 44.4 ± 8.3 | 0.080 ± 0.008 | |
| default | 227 | 10.53 | 48 | 0.082 | |
| `plexus.eye_caliber_sd` 0 and `eye_vein_to_artery_sd` 0 (no caliber traits) | 227 | 10.85 | 49 | 0.079 | the four eyes become alike: centreline density 10.5 to 11.0 instead of 9.2 to 11.5, crossings 43 to 52 instead of 31 to 63, arteriolar equivalent 158 to 161 um instead of 147 to 179, venular 232 to 238 instead of 200 to 245, thinnest vessel 8.6 um in each |
| `plexus.pair_gain` 0 (no lanes beside trunks) | 230 | 10.58 | 46 | 0.079 | nothing that stands out of the noise; ties between the vessels of a couple 244 per eye against 247 |
| `plexus.beta_touch` 0 (no avoidance on contact) | 229 | 11.01 | 94 | 0.059 | alternation of arteries and veins round the disc 0.85 instead of 0.90; ties between arteries and veins 2,450 per eye instead of 1,620 |
| `plexus.raphe_base` 1 (watershed without a barrier) | 226 | 10.59 | 48 | 0.080 | labelled vessels crossing the raphe 2.5 instead of 3.5: five fewer in one of the four eyes and one more in another |
| `plexus.outer_early` 1 (late field open from the start) | 194 | 10.44 | 45 | 0.084 | the superior arcade vein passes 0.84 instead of 0.96 DFD from the axis at the fovea and 0.31 instead of 0.47 DFD next to the disc; vessels over 60 um come within 0.36 instead of 0.48 DFD of the fovea: arcades run through the upper macula |
| `plexus.supply_beta` 0 (front not limited by supply) | 212 | 10.53 | 45 | 0.081 | nothing else that stands out of the noise |
| `plexus.faz_radius` 0.35 mm | 234 | 10.65 | 50 | 0.082 | nearest vessel 0.39 mm from the fovea instead of 0.44; nearest labelled vessel 0.105 DFD instead of 0.106 |
| `plexus.faz_radius` 0.50 mm | 223 | 10.65 | 53 | 0.077 | 0.54 mm; 0.137 DFD |
| `plexus.h_macula` 0.13 mm | 231 | 10.44 | 49 | 0.080 | total demand 560 mm^2 instead of 570; nearest vessel 0.47 mm from the fovea; labelled vessels crossing the raphe 2.5 instead of 3.5, fewer in three of the four eyes |
| `plexus.h` 0.25 mm | 217 | 10.89 | 48 | 0.074 | 8,770 sites instead of 11,860; 4.1 s instead of 5.9 s of growth per eye; total demand 598 mm^2 instead of 570; daughters of a junction 76.7 degrees apart instead of 70.7 |
| `plexus.fibre_gain`, `collar_gain`, `foveal_gain` 0 (no template) | 227 | 10.48 | 52 | 0.080 | no quantity of the scorecard stands out; the directions of the vessels change (next table) |
| `plexus.disc_demand` 0 | 229 | 10.61 | 48 | 0.078 | total demand 562 mm^2 instead of 570 |
| `plexus.demand_fall` (30, 31) and `nasal_fall` (2.2, 4.6, 0) (uniform demand) | 233 | 10.62 | 52 | 0.079 | total demand 615 mm^2; 62,300 nodes and 3,458 mm of vessel instead of 60,900 and 3,404; veins over 78 um at the disc 6.5 instead of 4.25 |
| `geometry.twig` 22.0 um | 227 | 9.80 | 42 | 0.088 | 407 mm of labelled vessel in a photograph's field instead of 437; unbranched runs 0.135 DFD instead of 0.117 |
| `geometry.twig` 25.0 um | 227 | 11.22 | 52 | 0.076 | 465 mm; unbranched runs 0.103 DFD |
| `geometry.q_min` 0.2 mm^2 | 227 | 10.49 | 46 | 0.082 | 34,900 nodes and 1,880 mm instead of 60,900 and 3,404; thinnest vessel 13 to 15 um; one geometry computation 0.31 s instead of 0.77 s; nothing that a label shows changes |
| `geometry.fork_open` 0 and `fork_open_main` 0 (forks not opened) | 227 | 10.45 | 47 | 0.083 | daughters of a junction 69.1 degrees apart instead of 70.7 (HRF 81.4); arc over chord of thin vessels 1.031 instead of 1.035 (HRF 1.028); the removal of crossings touches 14 nodes per eye instead of 18 |
| `geometry.couple_breath` 0 (constant gap) | 227 | 10.52 | 48 | 0.082 | no quantity of the scorecard responds; the removal of crossings touches 12 nodes per eye |
| `geometry.couple_spread` 1.3 | 227 | 10.54 | 48 | 0.082 | no quantity of the scorecard responds; the removal of crossings touches 31 nodes per eye |

What the template does is not in the scorecard. In the same four eyes, the mean angle between a
vessel and the radius from the disc centre or from the fovea (45 degrees would be no
preference), for vessels of 23.5 um or more:

| Region | Default | That field off | No template |
|---|---|---|---|
| Nasal of the disc, within the sector of `fibre_gain` | 18.4 | 21.4 | 25.3 |
| The collar, 0.3 to 1.0 mm outside the rim of the disc | 17.2 | 23.7 | 27.1 |
| Round the fovea, 0.5 to 1.5 mm from it (vessels of 10 um or more) | 33.8 | 40.8 | 39.7 |

Four things in these tables deserve a remark.

- **The caliber traits are the largest lever on the drawings.** They do not touch the tree, and
  they spread the labelled centreline density of four eyes from 10.5 to 11.0 out to 9.2 to
  11.5 DFD per DFD^2 (8.8 to 11.8 with the caliber spread of 0.07 that the package had before
  its calibration; 5.2), where the 15 real eyes have 9.43 ± 0.84.
- **Two rules leave no mark here.** Without the lanes beside trunks (`pair_gain`) and without
  the limitation of the front by supply (`supply_beta`) the scorecard reads the same within the
  noise of four eyes. The supply limitation was introduced in the expectation that feedback from
  supply to growth would thin out the trunks at the disc; it did not, and it is kept in a mild
  form. Both rules are part of the engine that the fourth panel judged, and neither was changed
  after that panel.
- **The twig anchor.** With the anchor at 22.0 um the two quantities of this kind that the
  default model misses by more than one tolerance (labelled centreline density and unbranched
  runs) come to within 0.5 tolerances of their targets in these four eyes. The default of
  23.5 um was chosen on drawings (5.2); the scorecard counts differently (it applies one
  threshold of 22.6 um to the network, without a drawing). Which of the two makes the better
  picture has not been judged, and a scorecard is not the judge of that
  ([validation.md](validation.md), section 5).
- **Resolution.** `h` cannot be changed alone without changing the demand of the macula.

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
| `perfused` | whether the system has reached the site; the vessels of the nerve head are perfused from the start |
| `flow` | demand of the tissue supplied or drained through the element, mm^2; 0 until perfused |
| `pressure` | pressure drop from the root, model units; NaN until perfused |
| `radius` | lumen radius in mm as of the last geometry computation; NaN for an element that is not drawn as a vessel (capillary level, or a root that no vessel leaves) |
| `arrival_day` | day on which the element was first perfused, 0 for the vessels of the nerve head; NaN before |

All columns are created and written by `RetinalVasculature` only. Other components read the model
through its methods: `vessel_nodes()` (the node table as of now; `vessel_nodes(latest=True)` is
the table that was computed last, at no cost), `state` (the engine state, to read only),
`development_complete`, `developmental_day` and `elements()`.

**Time.** One simulation step is one engine step, and the front advance per step is
`front_speed_mm_per_day` times `time.step_size`. The rules of the engine are calibrated for an
advance of 0.2 mm, the spacing of the tissue sites, which at 0.2 mm per day is a step of one
day: the step of the default specification. The engine is not invariant to the step. For the
default seed, development takes 205, 216, 231, 234 and 262 days at steps of 0.5, 0.75, 1, 1.5
and 2 days (for seed 11: 195, 203, 217, 222 and 244), and each is another eye. The front cannot
enter more than one site per step, so a step beyond the site spacing falls behind the clock;
the component warns about that at setup. The engine takes `max_steps` = 420 steps at most. At
half the step the default eye needs 409 of them, and the eyes that develop slowest are ended by
the limit before their remodelling has settled (seeds 202 and 909, in which all tissue had been
entered by then); the component warns when development is ended by `max_steps`. Several rules count in steps (sweeps per step, the cycle of look-ahead levels,
`max_steps`), so a much smaller step is not a more accurate model either. Once development is
complete the network no longer changes, whatever the end time of the simulation.

**Geometry is computed at setup, then every 30 steps and when development is complete**, not
every step, because one computation on the grown network costs as much as about 35 engine steps
(0.8 s against 22 ms). For the default eye that is nine computations: steps 0, 30, ..., 210 and
231. While the eye develops, the `radius` column and the vessels in the viewer's window are
those of the last computation (the status line of the window says of which step).
`vessel_nodes()` always returns the table of the present step, computing it if need be; the
files of the observer and the finished network are always current. With `geometry_interval` 0
the geometry is computed before the first step and at completion only, which is what the
validation commands do when they grow eyes in a batch.

**What a specification may hold is checked at setup.** A seed that is not a whole number from 0
up, a name that a component does not have, an interval that is not a whole number from 0 up, a
switch that is neither true nor false, a value of the engine that is not of the kind of its
default (a switch or a word where a number belongs, a fraction where a count does), a list of
the wrong length and a voxel block without voxels are refused there with a message that names
the entry, before anything is grown. A whole number may be written as such, as a number with
nothing after the point or as text. A seed is taken exactly when it is written in digits, up
to the 4,300 digits that Python converts between text and numbers unless it is set otherwise.
A longer number is refused by Python itself, with its own message, when the specification is
read or the model set up, and a longer text by the component, as no whole number. With a
point or an exponent (`1e30`, `1.0e+30`) a seed goes by way of a
floating-point number, which from 2^53 on does not hold every whole number: such a seed is
refused with a message that says to write it in digits, where otherwise the eye of the nearest
number that a double holds would be grown without a word. The result files are named by the
seed, and file systems hold names of 255 characters: where files are written, a seed of 229
digits or more (220 with `snapshot_interval`) is refused at setup too, and not when the eye
has been grown. A geometry that fails before the first step ends the setup with its own error.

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

Each system is one tree with one root, where its central vessel surfaces on the disc. The root
is a row at every step, with the radius that its flow gives; until a vessel leaves it, it is a
node without a segment. In the 30 seeds of the evaluation a default eye has 60,300 to 61,900
nodes, 3,500 to 3,660 branch points, 3,530 to 3,690 terminals and 3,370 to 3,450 mm of vessel,
half of it arterial, and its lumen diameters run from 7.3 to 9.6 um at the thinnest to 145 to
221 um at the widest, according to the caliber traits of the eye. Other eyes go a little
beyond: 59,500 and 62,000 nodes, 3,411 branch points, 3,440 terminals, 3,347 mm of vessel, and
143 and 227 um at the widest were seen among some 130 more.

**The description** (`vessel_network_seed<seed>.json`): the seed, the step and day, whether
development was complete, every parameter of the engine and of the geometry, the version of
the installed package, the units, under `anatomy` the landmarks of the eye (disc centre and
radius, fovea, cup radius) and its nine traits, what the geometry did (feet moved, largest
displacement, ties between arteries and veins, nodes touched by the removal of crossings, and
`shared_edges_left` of 4.7) and a summary of the network. The version is the one that `pip`
recorded when the package was installed: after a pull or a change to the code of an editable
installation it names the old commit until the package is installed again
(`network.runs_as_installed()` says whether the code that runs is the code that was installed;
the README of a dataset names the version only as far as that goes, and without the commit).
`retina.network.load_network` restores the description to the table's `attrs`: all of it under
`"metadata"`, the landmarks and traits under `"anat"` and the report of the geometry under
`"stats"`, where a freshly generated table has them.

**The voxel volume** (`vessel_volume_seed<seed>.npz`, with `vessel_network_observer.write_volume`,
or `retina.network.to_volume(nodes)`): a float32 array of shape (2, 500, 500, 50), arteries then
veins, holding the fraction of each voxel that lies inside the lumen. The default block is 18 by
18 by 1.8 mm centred on the fovea, 36 um voxels. Shape and extent can be set. Since the model has
one layer, only a few z slices in the middle hold vessels.

`retina.network.segments(nodes)` gives one row per segment with both ends, length and radius;
`summary(nodes)` the counts and lengths quoted here.

**A dataset of graphs and masks** (`vessel_dataset OUT --seeds 2001-2012`, or
`retina.dataset.write_dataset`): finished eyes in a form for testing image-analysis algorithms,
one directory per seed. An eye has its graph as tables in millimetres and micrometres
(`nodes.csv`, `segments.csv`), the outline of its planned avascular zone, a point per degree,
the node table and the description above (`native/`), and for each field of view a directory of
eight images. The fields are squares: 3 mm at 5 um per pixel and 6 mm at 10 um about the fovea,
4.5 mm at 7.5 um about the centre of the optic disc, and 12 mm at 10 um about the point
(2.4, 0) mm, a field that holds fovea and disc. `eyes.csv` has a row per eye (landmarks, traits,
size of the network), `windows.csv` a row per eye and field (the share of pixels that are
vessel, the length of the vessels whose middle lies in the field, how many pixels of the planned
zone a vessel enters), and the dataset carries a README, whose numbers are computed from the
run, and a data dictionary of every file and column. The layout is format version 1. Every eye
of a dataset is a finished eye: one whose development the step limit ended (`max_steps`,
section 4.7) is refused, although its description would call it complete.

| Image | Values |
|---|---|
| `vessels.png`, `arteries.png`, `veins.png` | 0 or 255 |
| `artery_vein_labels.png` | 1 artery, 2 vein, 3 both |
| `centrelines.png` | the same codes, one pixel wide, with a corner pixel at some nodes |
| `diameter_tenth_um.png` | 16 bit: lumen diameter of the widest vessel that touches the pixel, in tenths of a um |
| `avascular_zone.png` | 255 inside the planned zone |
| `disc_and_cup.png` | 1 on the disc, 2 in the cup |

Row 0 of an image is the superior edge of its field and column 0 the edge of smallest x. The
masks are computed from the node table by one rule and with no graphics library. The lumen of a
segment is all that lies within its radius of the straight line between its two nodes. A pixel
is vessel when the centres of at least 8 of its 4 x 4 sub-pixels lie in a lumen, or when it is a
pixel of a centreline: one that holds a node, or the one in which a segment crosses the middle
of a column (of a row, if it runs more along y than along x). A centreline is thus a chain of
pixels, one pixel wide, each of which the vessel passes through, and a vessel thinner than a
pixel is drawn about one pixel wide. Every pixel of the rule is kept, so the chain has a corner
pixel at some nodes and a few per cent more pixels than a thinned skeleton (1.8 to 3.9 % in the
fields of seeds 2001 and 2005). Arteries and veins are drawn separately, so a pixel can be both;
a vessel that leaves a field is cut at its edge. The cup is drawn where its circle lies on the
disc (4.1). The images are computed from the node table at its full precision, in a field about
its centre at full precision. The tables hold rounded numbers, 5 decimals and 3 for the lumen
diameters of the graph, and `windows.csv` the centre of a field among them: the rule applied to
the tables gives the images but for a few pixels at the edges of vessels (7 to 29 label pixels
of a field in seed 2009), and the diameter image differs by one unit from ten times the rounded
diameter in about 1 % of the vessel pixels. On a processor with other instructions the numerical
library computes some functions of the vessel geometry differently in their last digit. Of
twelve eyes grown with AVX-512, with AVX2 and with SSE4.2, the tissue sites, the trees and their
flows were the same to the last bit in every one; the coordinates and radii of the node table
differed in their last digits in every one, and in one eye (seed 4 of a coarse plexus) the path
of a vein had a node more with AVX-512 and three nodes lay up to 0.1 um elsewhere. A dataset is
therefore the same files on the same kind of processor; on another kind its eyes have the same
trees and differ in this way. These masks are the geometry of the network: they are not what a
labeller draws of a photograph, which is `vnv.observation` ([validation.md](validation.md),
section 2), and not an image. The README of a dataset says what else they are not.

## 9. What is not modelled

- **Depth.** One layer at z = 0. There is no intermediate or deep capillary plexus, no radial
  peripapillary capillaries, and no over and under at crossings (in real eyes the artery lies in
  front at 54 to 78 % of crossings; Weinberg et al. 1990, Duker and Brown 1989, Zhao et al. 1993,
  Feist et al. 1992). The retina is flat; the curvature of the globe is ignored. The package
  holds a model of the layers of the retina and of the depth at which a drawn vessel runs
  ([section 12](#12-the-base-for-depth-and-capillary-beds), 12.2), and no output applies it:
  z is 0 in every node table, dataset and volume.
- **Capillaries.** Channels below `q_min` exist in the growth state (the viewer shows them as a
  faint mesh) but are not vessels of the output, and they are a mesh of tissue sites 0.1 to
  0.2 mm apart, not a capillary bed at its real scale. The capillary-free zone beside arterioles
  (Arthur et al. 2019) is not represented. Capillary beds are not in the package yet: it has
  where each of four beds is to lie and how much of it there is to be, and a file format for
  their vessels, and nothing that makes them (section 12).
- **Blood.** No flow in physical units, no pressure in mmHg, no viscosity, haematocrit or
  oxygen. "Flow" is tissue supplied, and calibers follow from it by anchors, not by
  haemodynamics. `retina/hemo.py` has a viscosity law, Poiseuille's law and the pressures of
  a network (12.3); nothing of the model calls it.
- **Cells and signals.** No astrocytes, nerve fibres, growth factors or endothelial cells. The
  fields that steer the front and the vessels (competence, the late field, the core, the
  watersheds, the template of directions, the falls of demand) are prescribed landmarks, not
  consequences of a mechanism. The falls of demand were fitted to the vessel density of the
  labels; the one nasal of the disc has no independent anatomical measurement behind it.
- **The nerve head.** The courses of the vessels on the disc are prescribed, not grown. The cup
  is a region of a flat disc, and an artery and a vein lie side by side there where real ones
  lie on each other.
- **Variation between people beyond the seed.** A seed varies the position and size of the disc,
  its cup and the plan of its vessels, the size and outline of the avascular zone, the demand of
  the macula, the caliber of all vessels and of the veins, the reach of couples, the extents of
  the late field and the core, the watershed lines and the mesh. The traits are drawn
  independently of one another; whether they go together in real eyes was not examined. A seed
  does not vary the demand of the retina as a whole (an eye has 3,350 to 3,450 mm of
  vessel), age (real calibers fall by 2 to 5 um per decade; Wong et al. 2003, Leung et al.
  2003), refraction or axial length.
- **Variants of normal anatomy.** No cilioretinal artery that works as one (present in 32 % of
  eyes; Justice and Lehmann 1976): the planned branch that stands for it comes from the central
  artery and stayed below the caliber of a photograph in the eyes examined (4.3).
- **Pathology.** None: no occlusion, neovascularisation, tortuosity of disease or loss of
  vessels.
- **The choroid** and its circulation.
- **The far periphery.** Beyond the imaged ellipse the tissue is coarse (0.6 mm) and the vessels
  there are schematic; there is no ora serrata and no avascular rim.
- **A photograph.** The package produces vessel networks, and through its validation harness the
  mask an expert would have drawn of one; it does not synthesise a fundus image. The masks of a
  dataset ([section 8](#8-outputs)) are the network at the resolution of a field of view, clean
  and binary: no image of an angiography or of any other device is simulated.
- **A calibrated clock.** See section 3.

## 10. Known differences from real eyes

Stated here so that a user of the output knows what not to rely on. The evidence is in
[validation.md](validation.md): the scorecards in its section 3, the blind panels in its section
4. The judges of the panels were AI vision models, not ophthalmologists or trained graders; no
human has graded these images (validation.md, section 4.2). In the fourth panel 23 of 24 ratings
of drawings of this model said "simulated". That panel saw the eyes as they were before the
spread of their calibers was calibrated (5.2): the same eyes, with calibers that differ more
from eye to eye. No panel has judged the eyes as they are now. Items 1 to 6 are what the judges
of that panel named, most damaging first; items 7 and 10 come from the scorecards and items 8
and 9 from counts on the node tables. Item 11 was named by no judge and puts no quantity of a
scorecard outside its tolerance or its range: it was read on the node tables and on the labels
of the real eyes, across a line that the scorecard does not have (validation.md, section 3.6).

1. **The optic disc.** All trunks of a system meet in one point as straight spokes, a star of
   14 to 20 rays on a drawing, or two of them leave it as one smooth bar. Real discs show a
   hollow cup beside an irregular knot of overlapping trunks, and hair-fine twigs round the
   rim. On drawings the cup of the model holds twice the label of a real cup, and too few thin
   vessels cross the rim of the disc (4.9).
2. **A link between the superior and the inferior system.** Temporal to the fovea a drawing can
   show a vessel that runs on from the superior into the inferior half, thinnest mid-way, with
   thin closed meshes beside it; in colour the path changes from red to blue. In the node table
   the two systems are never connected, so what is drawn is the end of an arteriole and the end
   of a venule that meet or overlap; the two watershed lines of 4.6 let the end twigs of the
   two systems overlap there. In real eyes the tips of superior and inferior twigs
   interdigitate and do not join. Why the link shows more than with the engine before has not
   been examined.
3. **The macula.** A sunburst of forked twigs and long straight twigs round a round free zone.
   Real eyes show horizontal macular arterioles crossed at right angles by venules, combs of
   short parallel twigs that face a horizontally elongated free band, and a fan of twigs
   between disc and macula. Vessels wider than 60 um stay further from the fovea than in real
   eyes (0.48 against 0.35 DFD; 0.51 over 30 seeds).
4. **Strokes.** On a drawing the vessels read as strokes of a few constant widths, with clean
   junctions, long unbranched stretches and trunks that kink at junctions. Width is constant
   between branch points and steps at each. Real labels do the same in the mean, but their
   width also varies slowly along a branch, by about 2 % against 0.8 % in drawings of the model
   (validation.md, section 4.7). Part of what the judges saw is the vessel model's and part the
   model of the labeller's.
5. **Eyes too sparse or too heavy.** The caliber trait moves many twigs across the caliber at
   which a labeller stops (5.2). The eyes of the fourth panel had a wider spread of it
   (`eye_caliber_sd` 0.07): two of the eight were the sparsest tiles of the panel, and drawings
   of 30 eyes covered 8.2 to 14.1 % of the field, 7 of them outside the 8.9 to 12.2 % of the 15
   real masks. The spread was then calibrated (0.055) so that the vessel area differs between
   drawings as it does between real masks. That makes such drawings rarer and does not remove
   them. The same 30 eyes now cover 8.5 to 13.6 %, with 5 outside the real range. Of the
   drawings of many eyes by all 15 labellers, 14 % lie outside it (3 to 6 % below and 8 to
   10 % above), which is the share of the real eyes that lie outside the range of the other 14
   (2 of 15). But an eye from the thin end of the trait, drawn by a labeller with a high
   threshold, is still sparser than any real mask and bare in its macula: the two sparse tiles
   of the panel, drawn again, cover 8.5 and 8.2 % of the field. And the arteriolar trunks of
   the eyes now differ less than real ones do, about two thirds as much, and the venular
   trunks 0.8 times as much or more (5.2).
6. **Couples.** Next to the disc an artery and a vein are still drawn as rails in some eyes, or
   exactly on top of each other.
7. **Junctions.** Daughters are 72 degrees apart against 81 in real labels; side branches of
   trunks are too small (smaller over larger daughter 0.28 against 0.43 for parents over 78 um);
   the junction exponents are 2.74 (veins) and 3.2 (arteries) against 2.0 and 2.65; vessels
   branch too often (unbranched runs of 0.114 against 0.138 DFD). All of this is alike in every
   eye: what is read at junctions varies a tenth to three fifths as much as between real eyes,
   because the model has one caliber law and one rule for forks.
8. **Corners in wide vessels.** Where the removal of crossings sends nodes back to the plexus
   (5.7), a wide vessel can keep sharp corners: a turn of more than 60 degrees from one segment
   to the next, in a vessel of 40 um or more outside the nerve head, occurs in 14 of 30 eyes.
9. **An artery and a vein in one plexus edge.** The two systems keep out of each other's edges
   from the caliber of the thinnest vessel that a photograph shows; thinner vessels of the
   table do not. Outside the nerve head 620 to 750 plexus edges of an eye, 13 to 15 % of its
   vessel length between sites, hold a vessel of each system, drawn 23 to 34 um apart in the
   median, and in a few dozen of them one of the two is wide enough to be seen; on the nerve
   head 10 to 37 more hold a vessel of each system, in some of them a trunk with a thin
   channel of the other system (4.6). About one eye in a hundred also keeps an artery and a
   vein, both wide enough to be seen, in one edge of its nerve head (4.7).
10. **Wide vessels are smoother than real labels** at the 0.1 mm scale (arc over chord 1.004
    against 1.011). Part of the difference is the sideways wander of a hand-drawn stroke in the
    real labels, which is not a property of a vessel.
11. **Thin trunks nasal of the disc.** As many labelled vessels run to the nasal side as in a
    real eye, but they are nearly alike in caliber where about three of a real eye's are trunks.
    Across a line 0.3 DFD nasal of the disc centre, at right angles to the disc-fovea axis and
    within 0.65 DFD of it, the widest artery is 73 ± 6 um in the node tables of the 30 eyes of
    the evaluation against 96 ± 12 um in the labels of the 15 real eyes, the widest vein
    85 ± 9 um against 113 ± 16 um, and 1.0 vessels are wider than 83 um against 3.0; on other
    lines there the widest artery and vein are a fifth to a quarter thinner than real ones. The
    model of the labeller does not make the difference, and no scorecard shows it:
    `layout_correlation` is inside the real range although the map of wide vessels behind it
    holds, on drawings, 0.28 of the real density there. In the model these trunks widen with the
    demand of the peripheral retina, and its retina is a disc of 804 mm^2 where a real one has
    1,204 ± 184 mm^2 (Panda-Jonas et al. 1994): with that area, and the trunks at the disc held
    at their calibers, the same seeds have 81 and 93 um, a third and a quarter of the way. What
    gathers the nasal flow of a real eye into trunks was not found (validation.md, section 3.6).

Taken over the eight seeds of the report (101 to 108), and over thirty seeds that include them,
the mean of every one of the 31 image statistics lies inside the range of the 15 real eyes.
That depends on the eyes: the distance from the fovea to the nearest wide vessel lies at the
edge of the real range, and other seeds put its mean, and that of the junctions per length,
just outside (validation.md, section 3.6). A single simulated eye lies outside the real range
in 6.1 of the 31 statistics with the eight seeds, which are a wide draw of the caliber trait,
and in 3.6 over the thirty; a real eye held out of the other 14 does in 3.7. How evenly the
tissue is covered, which an earlier version of this list named, is no longer among the
differences: the statistic had been measured with the straight cuts of the frame taken for
tissue without vessels (2.90 against 2.80 ± 0.12 now, outside the real range in 1 of 30
eyes).

## 11. Performance

Measured on a four-core machine shared with other jobs, one process at a time.

| What | Time |
|---|---|
| `retina.network.generate(seed)`, one eye to completion | 5.9 to 7.5 s (mean 6.8 s over 30 seeds) |
| One engine step on the default plexus | 22 ms in the mean of a run |
| One geometry computation on the finished network (61,000 nodes) | 0.7 to 0.8 s |
| One eye through Vivarium, without the viewer | 9.2 to 13.0 s (mean 11.0 s over 30 seeds) |
| `simulate run` of the default specification without a display | about 12 s |
| The same with the viewer drawing to memory (`SDL_VIDEODRIVER=dummy`) | 16 to 19 s |
| `to_volume` at the default shape | 0.6 s |
| `vessel_dataset`, one eye in four fields with its pictures | 9 s (twelve eyes in 109 s), 12 MB |
| `plexus.eye_anatomy(seed)`, the anatomy of an eye without growing it | 0.7 ms |
| `layers.Layers.of_seed(seed)`, the layers of one eye; all its boundaries at a million places | 2 ms; 1.3 s |
| `bed_present` at 100,000 places within 0.8 mm of the fovea, where the line of a bed is found by halving: bed 1; bed 2 or 3. `bed_length` there | 4 to 6 s; 2 to 3 s. 0.05 s |
| `hemo.solve` on a square mesh of 87,025 junctions | 0.9 s |
| `interchange.save` and `load` of a network of 300,000 nodes | 0.7 s and 0.4 s |

Where a default run goes: building the eye 0.65 s, 231 engine steps 5.2 s, nine geometry
computations about 30 % of the run, the viewer's 117 pictures 3.6 to 4.0 s. With
`geometry_interval` 1 the same run takes 100 to 120 s. A run writes a 2.3 MB parquet file and a
7 kB description.

A coarser plexus is faster: with `h` 0.4, `h_macula` 0.3 and `h_coarse` 1.0 an eye has 3,300 to
3,600 sites and takes 2.3 s, which is what the tests use. It is another eye, not a preview of
the default one.

The validation commands: `vnv_contact_sheet` 42 to 53 s, `vnv_growth_gif` about a minute,
`vnv_report` with eight seeds a minute and a half and with `--seeds thirty` five and a half
minutes, the test suite (1366 tests) about 15 minutes.

## 12. The base for depth and capillary beds

**Capillary beds are not in the package yet.** Nothing in the package draws a capillary, gives
a vessel of the node table a depth or writes a three-dimensional network, and no component, no
command and no model specification reads the modules of this section. The model is the one of
sections 1 to 11: one layer of arterioles and venules at z = 0. What is described here is the
ground on which a generator of capillary beds will stand. Each part of it can be used and is
tested by itself:

| Module | What it gives |
|---|---|
| `retina/tissue.py` | random numbers that belong to a place in the tissue of an eye and come from no generator (12.1) |
| `retina/layers.py` | the layers of the retina of an eye in depth, the avascular zone of its capillaries, and for each of four capillary beds where it is, how much of it there is to be and how deep it lies (12.2) |
| `retina/hemo.py` | the viscosity of blood in a small vessel, the conductance of a vessel and the pressures of a network (12.3) |
| `retina/interchange.py` | the files of a network: the three-dimensional vessels of one field of one eye (12.4) |
| `vnv/capillary_anatomy.py` | measurements on such a network, each with the value that it has in real eyes or that any network must have; 18 of the 53 name the source of their value ([validation.md](validation.md), section 3.9) |

With them the growth engine got two functions, `plexus.eye_anatomy` (section 2) and
`plexus.site_demand` (4.2), and the seed that a growth state holds, `state["seed"]`, became
part of what code outside the engine may rely on. None of this changes an eye. Nothing but
the engine draws from the generator of the engine (12.1), so the eye of a seed is the eye it
was: the tissue, the trees and the counts of seed 11 that `tests/test_retina_engine.py` holds
are unchanged, and so are the node table of a seed and the masks of a dataset. What the base
still waits for is in 12.5.

A simulation makes numpy raise where it otherwise warns or says nothing: Vivarium sets that
for the whole process when it is imported, also for an exponential that is too small for a
number, which the closed forms of this section mean as zero. The modules compute the same
either way. Their tests ask the hashes, the layers, the refusals of the format and the
viscosity law with numpy raising, and every test of the measurements runs so.

Parts of the base were written for one design of the capillary beds, of which nothing else
is in the package: 42 of the 47 streams of 12.1, two traits and the rule by which a bed
fills in near its inner edge in 12.2, the roles and some keys of the description in 12.4,
and five of the targets of the measurements. Each is marked where it stands. They are not
promises: a generator of beds that comes into the package keeps them, changes them or
leaves them out.

### 12.1 Randomness that is fixed in the tissue (`tissue.py`)

Two demands rule out a random generator for the beds. The capillaries of a place must be the
same in whatever field of view they are asked for: a field of 3 mm has to hold exactly the
vessels that a field of 6 mm holds there (12.4), and the numbers of a generator depend on the
order in which they are drawn. And the generator of the engine must stay where it is, because
one number more drawn from it makes the eye of a seed another eye.

`tissue.py` makes no generator. Every random number is a **hash**: a function of the eye, of
the use that is made of the number, and of whole numbers that name something the tissue has
whoever asks for it: the two indices of a lattice cell at absolute coordinates, a tissue site
with the type of its vessel, the number of a wave.

- **The eye.** `seed_key(seed)` is the 64-bit number that stands for an eye in every hash: the
  first 64-bit word that numpy's `SeedSequence` makes of the seed. Seeds of any length are
  therefore different eyes, where a seed taken modulo 2^64 would give seed 1 and seed
  2^64 + 1 every number in common.
- **The use.** `STREAMS` gives every use a number of its own, from 0 in the order of its 47
  names, and a new use takes a new name at the end. Five streams are read, all of them by
  the layer model: `traits`, `ring_noise` and `depth_noise_1` to `depth_noise_3`. The layers
  of every eye follow from their numbers, which therefore stay as they are. The other 42
  are the uses of one design of the beds, such as `cells_1`, `rpc_cells_0`, `places`,
  `crossing` and `lumen`. Nothing reads them, and they stand only until a generator of beds
  is in the package, which may rename them, renumber them or leave them out. A hash is
  asked for with a number of `STREAMS`: any other number is refused, unless
  `any_stream=True` says that it is meant.
- **The hash.** `hash_u64(key, stream, *keys)` gives one unsigned 64-bit number for every
  entry of the whole-number arrays `keys`, which are broadcast together:
  h = mix(key xor mix(stream)), then h = mix(h xor mix(k)) for every key k in turn, where mix
  is the finaliser of the splitmix64 generator. It is whole-number arithmetic modulo 2^64 and
  the same on every machine, and it depends on the order of the keys. `hash01` is its upper
  53 bits as a number in [0, 1), `hash_normal` the normal quantile of that number, and
  `trait(key, index)` the normal number of `index` in the stream `traits`, cut off at two
  standard deviations as the engine cuts its own (4.1).
- **What is never a key.** A floating-point number, whose last digit would become another
  random number, and a row number of a table, which another order of the rows would change.
  A key that is not a whole number raises `TypeError`, and so does a stream that is given
  by its name instead of its number.
- **What is refused** with `ValueError`: a seed below 0; a stream that `STREAMS` does not
  have; a box that is not four finite numbers x0, x1, y0, y1 with x0 <= x1 and y0 <= y1;
  an angle that is not finite; wavelengths that are not two lengths above 0; a noise of no
  wave; and places that are not x and y along their last axis.
- **Lattices.** `lattice(key, stream, spacing, box, jitter)` gives the points of a jittered
  triangular lattice that fall in a box. The lattice lies at absolute coordinates: the place
  of cell (i, j) is `spacing` times (i + (j mod 2) / 2, j sqrt(3) / 2), and its point lies up
  to `jitter` spacings from it, anywhere in that disc with the same chance, by a hash of i
  and j. A point belongs to its cell, so the same points come back from every box that
  holds them, to the last digit and in the same order. `square_lattice(key, stream, pitch,
  angle, box, jitter)` does the same for a square lattice turned about the fovea.
- **Smooth noise.** `waves(key, stream, lengths)` gives 24 plane waves whose directions and
  phases are uniform and whose wavelengths lie between two lengths, uniform in the logarithm;
  `noise(xy, field)` is their sum at places, with zero mean and unit variance over the
  retina. It is summed wave after wave and place by place, so a place gets the same number
  wherever it stands in an array.

A hash is the same number everywhere. What is made of it with a square root, a cosine or a
normal quantile can differ in its last digit from one numerical library to another, as the
node table does (section 8); the tests compare such numbers to nine decimals where they are
written out, and exactly where two calls on one machine have to agree. Two million hashes
take 0.1 s.

The 74 tests of the module hold, among other things, the keys of seven seeds, from 0 to one of
4,300 digits, with hashes under each of them as the numbers they were; that the hash is the
published finaliser; that the lattice of a box is the part of a larger lattice that falls in
it; and that the module names no random generator and leaves numpy's and Python's own where
they were.

### 12.2 The layers of the retina (`layers.py`)

The growth engine works in a plane. `Layers` is the retina of one eye in depth: how thick
each layer is at any place, how deep its boundaries lie below the inner limiting membrane
(ILM), where the avascular zone of the capillaries ends, and for each of four capillary beds
where it is, how much of it there is to be and how deep it lies. It is made of three things
that belong to one eye: the seed, the anatomy of the eye and the parameters of the engine
that made it. `Layers.of_seed(seed, engine_overrides, params)` puts them together for an
eye that need not be grown, in 2 ms, and `Layers.of_state(state, params)` for a growth
state. `Layers(seed, anat, engine_params, params)` takes them one by one: `anat` is
`state["anat"]` or `plexus.eye_anatomy(seed, engine_overrides)`, which is the same, and
`engine_params` is `state["params"]` or `plexus.parameters(engine_overrides)`. An anatomy
that is not that of the seed with these parameters of the engine (another disc, another
planned zone, other traits) is refused, unless `any_anatomy=True` says that it is meant.
`params` are overrides of the layer model (`LAYER_PARAMS`) and another dictionary than the
overrides of the engine. The anatomy is read and never changed.

    model = layers.Layers.of_seed(seed)                  # or layers.Layers.of_state(state)
    model.thickness(x, y)["gcl"]                         # mm, ganglion cell layer
    model.boundaries(x, y)["z_inl_opl"]                  # mm below the ILM
    model.zone_outline()                                 # the avascular zone, (2880, 2)
    model.bed_depth(3, x, y)                             # mm, the deep bed

Every answer is a function of the place and of the eye alone. Nothing is kept on a grid and
nothing depends on a field of view, so a place has the same layers in every call and in every
array. Thicknesses, depths and lengths are closed forms (all boundaries at a million places
take 1.3 s). The lines about the fovea at which the zone and the beds end are found by
halving an interval 34 times, so `bed_present` within 1.2 mm of the fovea is the slowest
question that the model answers (section 11). Places are in mm in the frame of the
engine; thicknesses and depths come back in mm, and the parameters and the traits are written
in um where anatomy is. Numbers "of forty eyes" below are means over the seeds 5001 to 5040,
whose anatomy was made and which were not grown.

**Layers and surfaces.** Six layers from the inside (`LAYER_NAMES`): the nerve fibre layer
(`nfl`), the ganglion cell layer (`gcl`), the inner plexiform (`ipl`), inner nuclear (`inl`)
and outer plexiform layer (`opl`), which together are the inner retina, and the outer retina
(`outer`) from there to Bruch's membrane. `thickness(x, y)` gives each of them, `inner(x, y)`
the inner retina, and `boundaries(x, y)` the depth below the ILM of ten surfaces
(`BOUNDARIES`): the outer border of each of the five inner layers and, inside the outer
retina, the border of Henle's fibres and the outer nuclear layer, the external limiting
membrane, the ellipsoid zone, the surface that a device fits to the pigment epithelium, and
Bruch's membrane. With the inner surface itself they are the eleven surfaces of the layer
file of a network (12.4).

**The pit follows the zone of the engine.** The radial scale of the pit in the direction
theta at the distance r from the fovea is

    s = 1 + (w R(theta) / R0 - 1) exp(-(r / 1 mm)^2)

with R(theta) the radius of the zone that the engine planned for this eye
(`avascular_zone_radius`, 4.1), R0 = `plexus.faz_radius` = 0.42 mm and w the trait
`pit_width`. At its centre the pit is as wide and as oval as the zone that the vessels of the
eye keep free; from about 2 mm on the scale is 1 in every eye.

**The four layers of cells and synapses** rise out of the pit to a bump on its rim and fall to
a plateau that thins towards the periphery. With u = (r / (a s))^b each of them has, in um,

    L ( B u exp(1 - u) + P (1 + c1 cos theta + c2 cos 2 theta) D (1 - exp(-u)) ) + f K
    D = d + (1 - d) / (1 + exp((r - m) / g))        the plateau far out
    K = k exp(-(r / (0.33 mm s))^2)                 what a small pit keeps at its centre

L is the trait `layer_scale` and k the trait `pit_floor`, the inner layers that a small pit
keeps at its centre, of which each layer has its share f. theta = 0 is nasal. The constants
are `macula_gcl`, `macula_ipl`, `macula_inl` and `macula_opl`:

| Layer | Bump B, um | Plateau P, um | Scale a, mm | Steepness b | Share d left far out | Half way there m, mm | Over g, mm | c1 | c2 | Share f |
|---|---|---|---|---|---|---|---|---|---|---|
| Ganglion cell | 25.8 | 44.4 | 0.840 | 1.79 | 0.30 | 3.6 | 1.3 | 0.055 | 0.007 | 0.30 |
| Inner plexiform | 28.5 | 24.4 | 0.999 | 1.55 | 0.62 | 5.0 | 1.6 | -0.005 | 0.073 | 0.25 |
| Inner nuclear | 17.6 | 33.2 | 0.659 | 1.68 | 0.45 | 7.3 | 0.7 | 0.036 | 0.006 | 0.25 |
| Outer plexiform | 14.9 | 27.7 | 0.604 | 1.67 | 0.65 | 6.0 | 1.5 | -0.022 | -0.019 | 0.20 |

**The nerve fibre layer** is given on the circle of 1.7 mm about the centre of the disc
(`nfl_ring`) and falls from there. On that circle, with the angle phi round the disc counted
from the direction of the fovea, the layer has 70.5 um, up to 9.2 um more towards the nasal
side, and two bundles of 91.9 um (superior) and 109.0 um (inferior): bells
exp(8 (cos(phi - phi0) - 1)) at phi0 = 88.3 degrees to either side of the temporal direction,
each moved by a trait of the eye. Beyond the circle the bundles lean to the temporal side by
15 degrees per mm, as far as 43.8 degrees, as the arcades do. At the distance d from the
centre of the disc the layer has what it has on the circle times (1.7 mm / d)^e, with
e = 1.106 on the bundles and temporally and e = 1.539 nasally off the bundles; beyond 5.5 mm
it thins faster, by exp(-((d - 5.5) / 4)^2). What that leaves is nowhere less than 9 um, and
the layer builds up from nothing at the fovea, by the factor 1 - exp(-(r / (0.932 mm s))^1.6).
The trait `nfl_scale` multiplies the whole. Nearer to the centre of the disc than 0.85 disc
radii the layer is as thick as at that distance in the same direction. On the circle of
1.7 mm the forty eyes have 105 um in the mean (standard deviation of the mean of an eye
6 um), and 164 to 210 um on their highest bundle.

**The outer retina**, from the outer border of the outer plexiform layer to Bruch's membrane,
has 150 um on the rim of the pit and 128 um far out,
150 + (128 - 150) (1 - exp(-(r / 3 mm)^2)), and at the centre the trait `outer_centre`, an
excess that falls as exp(-(r / (0.62 mm s))^1.6). From the external limiting membrane to
Bruch's membrane it has 77 um far from the fovea and 14 um more at it,
77 + 14 exp(-(r / 1 mm)^2), three numbers that were fitted to the source (below). The
border of Henle's fibres lies 0.36 of the way from the outer plexiform layer to the external
limiting membrane, the ellipsoid zone 0.31 of the way from that membrane to Bruch's, and the
surface of the pigment epithelium 0.25 of that distance above Bruch's membrane. These three
shares are assumed, not measured. The beds do not read the four surfaces inside the outer
retina: they are there for an instrument that cuts its slabs between them.

**Traits.** A grown eye has nine traits of its own (4.1, section 8). The layer model gives an
eye eighteen more (`TRAITS`). Each is made of the hash of its own index in the stream
`traits` (12.1): the first sixteen of a normal number N cut off at two standard deviations,
the last two of a uniform one. A new trait is added at the end, and the number of a trait
that is read does not change. The last two, `ring_phase` and `lattice_angle`, were named for
one design of the beds; nothing reads them, and they stand only until a generator of beds is
in the package.

| Trait | How it is made | Range |
|---|---|---|
| `pit_width` | exp(0.085 N): a factor on the radial scale of the pit | 0.84 to 1.19 |
| `t_crit` | 67 + 9 N um: the inner retina at the edge of the avascular zone | 49 to 85 um |
| `pit_floor` | 8 - 8 S + 4 N um, held between 0 and 40: the inner layers at the centre of the pit | 0 to 35 um in 1,000 eyes; 0 in 18.5 % of them |
| `outer_centre` | 222 - 9 S + 8 N um: the outer retina at the centre | 186 to 253 um in 1,000 eyes |
| `layer_scale` | exp(0.05 N): a factor on the four layers of cells and synapses | 0.90 to 1.11 |
| `nfl_scale` | exp(0.07 N): a factor on the nerve fibre layer | 0.87 to 1.15 |
| `hump_shift_superior`, `hump_shift_inferior` | 9 N degrees: where the two bundles lie | -18 to 18 degrees |
| `density` | exp(0.10 N): a factor on the length of every bed | 0.82 to 1.22 |
| `density_bed_0` to `density_bed_3` | exp(0.05 N): a further factor on one bed | 0.90 to 1.11 |
| `lumen` | 6.5 exp(0.06 N) um: the lumen of a capillary | 5.8 to 7.3 um |
| `free_zone` | 30 exp(0.20 N) um: the capillary-free zone beside an artery | 20 to 45 um |
| `blood_flow` | 46 exp(0.18 N) c^2.8 uL per minute, c being the `caliber` of the eye | 24 to 87 in 1,000 eyes, median 47 |
| `ring_phase` | uniform in 0 to 1 | |
| `lattice_angle` | uniform in 0 to pi / 2, radians | |

S is the size of the pit in standard deviations of eyes: the logarithm of the planned zone
radius of the eye over `plexus.faz_radius`, plus 0.085 times the normal number of
`pit_width`, over the root of 0.12^2 + 0.085^2 (0.12 being `faz_radius_sd` of the engine
that made the eye, which the model reads and does not copy). An eye
with a large zone thus has a pit that keeps less of the inner layers at its centre and less
outer retina there. The layers read the first eight traits and the five densities. `lumen`,
`free_zone`, `blood_flow`, `ring_phase` and `lattice_angle` are read by nothing in the
package: they are kept for whatever builds the beds and solves their flow. The ranges given
for 1,000 eyes are those of the seeds 0 to 999; the others follow from the cut at two
standard deviations.

**Against measured layers.** The constants of the mean eye were fitted to the mean thickness
of the layers in the sectors of the ETDRS grid in eyes under 30 years (Najeeb et al. 2022,
Table 2), to the nerve fibre layer on the circle of 1.7 mm about the disc (Gabriele et al.
2007) and along the arcades (Jia et al. 2017), to the separations of the beds (Lavia et al.
2020) and to the inner retina at the edge of the avascular zone (Chui et al. 2014). The mean
of forty eyes against the first of these, in um, in the superior, nasal, inferior and
temporal sector of each ring:

| Layer | | Inner ring, 0.5 to 1.5 mm | Outer ring, 1.5 to 3 mm |
|---|---|---|---|
| Nerve fibre | model | 22.1, 23.8, 22.1, 16.9 | 37.1, 47.5, 36.5, 18.1 |
| | measured | 22.6, 20.1, 24.4, 16.3 | 35.9, 46.8, 39.5, 17.5 |
| Ganglion cell | model | 50.8, 52.3, 50.8, 49.3 | 37.3, 39.4, 37.3, 35.9 |
| | measured | 53.2, 50.8, 52.4, 47.1 | 36.4, 41.0, 34.9, 38.1 |
| Inner plexiform | model | 40.9, 42.0, 40.9, 42.1 | 29.2, 31.2, 29.2, 31.4 |
| | measured | 41.9, 41.9, 41.7, 40.5 | 29.2, 31.5, 28.1, 32.8 |
| Inner nuclear | model | 38.9, 40.0, 38.9, 38.1 | 33.3, 34.6, 33.3, 32.5 |
| | measured | 39.6, 39.4, 40.7, 36.8 | 32.5, 35.4, 32.4, 33.9 |
| Outer plexiform | model | 32.2, 31.1, 32.2, 32.1 | 27.3, 26.1, 27.3, 27.2 |
| | measured | 32.2, 29.5, 34.7, 32.0 | 25.6, 27.9, 27.3, 27.5 |

Over the 40 sectors the root mean square difference is 1.5 um and the largest 3.7 um (the
nerve fibre layer nasally in the inner ring); a test holds each within 4 um. From the
external limiting membrane to Bruch's membrane the model has 89.4 um in the central sector,
81.7 um in the inner and 77.2 um in the outer ring, where the total of the source less the
sum of its layers gives 89.2, 81.6 and 77.4 um; a test holds each within 3 um. Two things
are not as close.

- **The centre.** The central sector, within 0.5 mm of the fovea, is not held to the source,
  and there the model is thicker: 5.5, 20.8, 17.4, 21.5 and 19.7 um of the five inner layers
  from the inside against 9.9, 11.2, 17.1, 13.8 and 20.8, which is 85 um of inner retina
  against 73, and 284 um of retina against 247. At the fovea itself the retina of the model
  has 232 um (standard deviation between the forty eyes 17 um) and 9 um of inner retina.
- **The outer retina** has no sectors in the model. It has 156 um in the inner and 140 um in
  the outer ring, where the source has 141 to 155 and 127 to 138 um from sector to sector
  (its total less its five inner layers). The whole retina of the model is therefore thicker
  than that of the source in all eight sectors of the rings, by 1 to 14 um (7 um in the
  mean).

The four layers of cells and synapses are the same above and below the fovea in the mean of
eyes; the measured ones are not quite (the outer plexiform layer of the inner ring has 32.2 um
superior and 34.7 um inferior).

**The avascular zone of the capillaries** is where the inner retina is thin. Its smooth
contour is the line about the fovea on which the inner retina has the critical thickness of
the eye, the trait `t_crit` (`zone_radius(theta)`; found by halving, to 1e-10 mm, and NaN
in a direction in which the retina has no such line within 1.2 mm of the fovea). In every
direction it is held inside 0.93 of the zone that the engine planned (`zone_cap`): the
capillaries are to reach further in than the tissue sites of the engine do. Along the contour
the critical thickness varies with a standard deviation of 9 % of itself, at wavelengths of
0.10 to 0.40 mm, by a noise fixed in the tissue; where the inner retina has that local
thickness lies the outline, `zone_outline()`, on which the innermost ring of capillaries is
to be laid. In the eyes of seeds 0 to 299, which were not grown:

| | Outline of the layer model | Zone that the engine plans |
|---|---|---|
| Area, mm^2 | 0.270 ± 0.102 (0.076 to 0.626; median 0.260) | 0.581 ± 0.135 (0.344 to 0.906) |
| Diameter of the circle of that area, um | 576 ± 111 (311 to 893) | |
| Radius over that of the planned zone | 0.67 in the mean | 1 |
| Perimeter over that of the circle of that area | 1.13 ± 0.04 (1.03 to 1.31) | |
| Long over short axis of the ellipse with its second moments | 1.16 ± 0.09 (1.01 to 1.41) | |

The area is the one quantity of `capillary_anatomy.TARGETS` that can be read without a
network (D1): 0.278 ± 0.101 mm^2 in 350 eyes of 175 people (Linderman et al. 2018), with a
tolerance of 0.025 mm^2 on the mean and of 0.08 to 0.12 on the standard deviation, which the
300 eyes meet. The long axis lies nearer to the horizontal than to the vertical in 228 of the
300 eyes, and half of the eyes have it within 20 degrees of the horizontal. The outline
departs from the smooth contour by 52 um at most in the median eye and by 92 um in the eye
where it departs most. The cap of 0.93 holds the outline somewhere in 39 of the 300 eyes and
nowhere all round. The outline is what the layers give; where a drawn vessel reaches inside
it, the ring has to give way, which the layer model does not know.

**The four beds** are numbered as in the files of a network: 0 the bed of the nerve fibre
layer (radial capillaries in up to three sheets), 1 the superficial, 2 the intermediate and 3
the deep bed. Three things are said of a bed at a place and are kept apart: whether it is
there (`bed_present`), how much of it there is to be (`bed_length`, mm of vessel per mm^2)
and how deep it lies (`bed_depth`). The length has a value at every place, also where the bed
is not, so that whatever borders a bed knows how dense its neighbour is; and it is what a
generator of beds is asked for, not what one makes.

| Bed | Where it is | How much of it | How deep |
|---|---|---|---|
| 0, nerve fibre layer | outside the smooth contour of the zone and outside 0.55 disc radii from the centre of the disc, where the layer has at least 17.9 um; a second and a third sheet from 62 and 125 um | 30 mm per mm^2 times 1 - exp(-(t - 17.9 um) / 24 um) of the thickness t of the layer, all sheets together | at a share of the layer: 0.62 for one sheet, 0.38 and 0.78 for two, 0.27, 0.55 and 0.83 for three; at least 10 um below the ILM and 4 um above the outer border of the layer |
| 1, superficial | outside the outline of the zone and outside the rim of the disc | 28 mm per mm^2 to 2.5 mm from the fovea, 0.77 of that at 4 mm, 0.50 at 8 mm, 0.36 at 10 mm and 0.30 from 13 mm | in the ganglion cell layer: at 0.15 of it where it has 15 um or less, at 0.90 where it has 40 um or more |
| 2, intermediate | outside the line on which the inner retina is 20 um thicker than `t_crit`, and outside the rim of the disc | 26 mm per mm^2 times exp(-(e / 0.685)^2.2), e being the elliptical radius with semi-axes of 7.9 mm temporally, 10.0 nasally, 8.5 superiorly and 7.0 inferiorly | 1.5 um below the border of the inner plexiform and the inner nuclear layer |
| 3, deep | outside the line on which the inner retina is 32 um thicker than `t_crit`, and outside the rim of the disc | 22.5 mm per mm^2 to 2.5 mm, 0.88 of that at 4.5 mm, 0.79 at 8 mm, 0.66 at 10 mm and 0.60 from 13 mm | 1 um above the border of the inner nuclear and the outer plexiform layer |

Beds 1 to 3 end at their closed lines about the fovea and at the nerve head, and nowhere
else: how thick the retina is far from both is never asked. Bed 0 also ends where the nerve
fibre layer is too thin for it: on the temporal meridian it is absent from 3 mm on in every
one of the forty eyes. Every length is multiplied by the traits `density` and `density_bed_`
of the eye. Towards the fovea beds 1 to 3 fill in from their inner edges: the share of the
meshes that exist is 0.15 (superficial) or 0.4 (intermediate, deep) at the edge and complete
45 or 40 um of inner retina further on, and the length goes as the square root of that share:
the rule of a mesh of cells, set for one design of the beds, which a generator that fills
in otherwise will change. Beyond 0.9 to 1.5 mm from the fovea these rules of the slope no
longer act. The depth of
beds 1 to 3 varies from place to place by a noise fixed in the tissue (wavelengths of 0.06 to
0.25 mm), with a standard deviation of 0.18 of the ganglion cell layer for the superficial
bed, of 5 um for the intermediate and of 2 um for the deep one. On the slope of the pit the
superficial and the intermediate bed converge on one sheet in the middle of the inner nuclear
layer. Where the nerve fibre layer has room for one sheet more, the sheets of bed 0 move to
their new levels over 20 um of thickness (`rpc_sheet_blend`).

What that gives in the forty eyes:

- **Lengths asked for** in a window of 1 mm at 2 mm nasal of the fovea, beds 0 to 3: 19.1,
  28.4, 24.9 and 23.1 mm per mm^2 (standard deviations between eyes 3.3, 2.8, 2.4 and 2.5).
  `TARGETS` has 21.0, 26.9, 23.6 and 21.7 there (A1, which names Chan et al. 2012). What is
  asked for is not what is aimed at. The plateaus `length_svp`, `length_icp` and
  `length_dcp` (28, 26 and 22.5 mm per mm^2) are what a generator of beds is given, and
  their values are those with which one design of the beds, which is not in the package,
  made about the measured lengths. That the layer model asks for 5.5 to 6.5 % more than the
  target in beds 1 to 3, and for 9 % less in bed 0, is therefore no miss of the target: the
  plateaus are to be calibrated on A1 when a generator is in the package.
- **Along the temporal meridian** at 1, 2, 4, 6, 8 and 10 mm the superficial bed is asked for
  with 28.4, 28.4, 21.9, 18.0, 14.2 and 10.2 mm per mm^2, the intermediate with 26.1, 23.9,
  16.0, 7.6, 2.5 and 0.6, and the deep with 23.1, 23.1, 21.0, 19.4, 18.2 and 15.2. The share
  of its plateau that the intermediate bed is asked for is the same in every eye. It falls
  below 26 % and below 10 % at 6.2 and 7.9 mm temporally, 7.8 and 10.0 mm nasally, 6.7 and
  8.5 mm superiorly, 5.5 and 7.0 mm inferiorly, and at 6.4 and 8.2 mm on the
  temporal-superior diagonal, where `TARGETS` has about 6.0 and 8.2 mm (C3).
- **Depths** at 1 mm temporal of the fovea, beds 1 to 3: 65, 114 and 152 um below the ILM
  (standard deviations between eyes 8, 7 and 8 um), 49 and 38 um apart. `TARGETS` has peaks
  at 67, 115 and 157 um there and separations of 48 and 42 um (C1 and C2). In the window of
  1 mm at 2 mm nasal the beds lie at 80, 122 and 154 um in the mean.
- **The inner edges** of the intermediate and the deep bed lie 0.37 and 0.41 mm from the
  fovea in the nasal direction, in the mean of the seeds 0 to 299, where the outline of the
  zone has a mean radius of 0.29 mm.

**A drawn vessel in depth** (`vessel_depth(x, y, radius, vtype)`): the depth of the centre of
an arteriole or venule of the node table, before any crossing with another vessel is looked
at. A thin vessel lies at the border of the nerve fibre and the ganglion cell layer, an artery
3 um above it and a vein 8 um below. From a lumen of 20 um, and wholly from 60 um, a vessel
rides in the nerve fibre layer under the ILM: its wall 6 um below the membrane, and deeper by
0.3 of what the layer has left beyond the vessel and that cover. On the nerve head every
vessel rides, and a thin one sinks to its border over 0.3 mm outside the rim of the disc. No
vessel has less than 6 um of tissue over its wall. At 2 mm nasal of the fovea, where the nerve
fibre layer of the forty eyes has 42 um, an artery with a lumen of 10, 30, 60 and 100 um has
its centre 39, 36, 36 and 56 um deep, and a vein 50, 46, 36 and 56 um: the widest reach below
the layer. A radius below 0 or above 0.2 mm, the widest that a network may have (12.4), is
refused. No output of the package applies this: z is 0 for every node of the node table.

**The direction of the nerve fibres** (`fibre_axis(x, y)`) is that of the field lines of a
source at the disc and a sink far along the temporal raphe, at (-8, 0) mm, pushed round the
fovea; nasal of the disc the fibres leave it radially. It is an axis, the same with pi
added, and is given in radians from 0 to below pi.

**Parameters.** `LAYER_PARAMS` has 76 parameters, 189 numbers in all, each with its unit, its
meaning and, where it was taken from a measurement, its source in a comment.
`layers.parameters(params)` merges overrides and refuses a name that the model does not
have, a value of another kind than its default (text, a switch, a list for a number, a number
that is not finite), a list of another length, a fall whose distances from the fovea do not
ascend (`svp_fall`, `dcp_fall`) and a `zone_cap` that is not above 0. `outer` has two
numbers, the outer retina on the rim of the pit and far out; what it is at the centre of
the pit is the first number of `outer_centre` and stands there alone. The parameters
cannot be set in a model specification, because no component reads the layer model. A
change to the retina that no
parameter expresses, such as a region without the capillaries of one bed, is made with a
subclass that overrides `bed_present` or `bed_length`; `describe()` returns what tells one
model from every other (its class, the seed, what it reads of the anatomy and of the
engine, the traits and the parameters), in the plain values of a description file.

**Known limits.**

- **The nerve head has no relief.** The nerve fibre layer does not thin into the cup, and at
  the centre of the disc it is not continuous: a tenth of a micrometre from the centre it
  has 148 to 204 um in the thinnest direction and 388 to 533 um in the thickest (forty eyes),
  and two opposite directions differ by up to 188 um (108 um in the median eye). On the rim
  of the disc the layer has 230 um in the mean, between 123 and 446 um.
- **No edge.** The model answers at every place, also far outside the retina of the eye:
  30 mm from the fovea, where the retina of the engine ends at 16 mm (`retina_radius`), it
  still has layers, and the superficial, the intermediate and the deep bed are present
  there. That these beds end "at their closed lines about the fovea and at the nerve head,
  and nowhere else" is said against the thickness of the retina, not of its edge. Where the
  retina of an eye ends is known to the engine alone (`retina_radius`, `fine_axes`);
  whoever asks for the layers of a field has to hold the field against them, and the
  format of a network does not check the centre of a field against the eye either (12.4).
- **Steps of the sheets of bed 0.** Where a sheet is added, the depth of a sheet changes
  faster than the thickness of the layer: the second sheet by up to 1.5 um per um, at
  125 um of layer, where the third is added. A test holds every sheet under 2 um per um;
  moved to their new levels over 10 um instead of 20, the second sheet would move by 3.65.
- **What is assumed.** The three shares inside the outer retina, and the spread of the
  density of one bed beside the others (`density_bed_sd`).
- **What an eye does not vary in.** Age, sex and axial length; the slope of the pit as a trait
  of its own; and any likeness of the two eyes of a person. The traits are drawn
  independently of one another, but for two things: the floor of the pit and the outer retina
  at its centre follow its size, and the blood flow follows the caliber of the eye.
- **The mean eye is a young eye**: the layers were fitted to eyes under 30 years.

The 70 tests of the module hold what follows from the model for any eye (boundaries in their
order, the critical thickness on the contour, beds that end where the model says and nowhere
else, depths between the borders named for them), the comparison with the measured table, and
the layers of seed 11 as they are (`THE_LAYERS_OF_THE_SEED`), so that a change which was not
meant to alter the layers is seen to have altered them. One test grows an eye of a coarse
plexus for twenty steps and asks its layers everything at every step, beside one that is left
alone: tissue and trees of the two are the same to the last bit, and they are drawn as the
same node table.

### 12.3 Blood (`hemo.py`)

The flow of the model is tissue supplied, and its pressure a model unit (section 2). `hemo.py`
has what a flow in physical units needs. Nothing in the package calls it yet, nothing in it is
random, and it knows nothing of the retina. Lengths are in mm, times in s and pressures in
Pa; `MMHG` = 133.322 is the pascals of one mmHg.

- **Viscosity.** `relative_viscosity(diameter_um, haematocrit)` is the viscosity of blood in
  a living vessel in units of the viscosity of plasma, by the in vivo law of Pries et al.
  (1994), for a lumen of the diameter D in um and a discharge haematocrit H:

      eta45 = 6 exp(-0.085 D) + 3.2 - 2.44 exp(-0.06 D^0.645)
      n = 1 / (1 + 1e-11 D^12)
      C = (0.8 + exp(-0.075 D)) (n - 1) + n
      W = (D / (D - 1.1))^2
      eta = (1 + (eta45 - 1) ((1 - H)^C - 1) / ((1 - 0.45)^C - 1) W) W

  At a haematocrit of 0.45 that is 27 in a lumen of 3.2 um, 12.6 at 5 um, 10.0 at 6 um, 7.3
  at 8 um, 5.9 at 10 um, 3.2 at 20 um, 2.3 at its lowest, near 48 um, 2.5 at 100 um and 3.2 at
  1 mm; at 0.36 it is 7.5 at 6.5 um. A lumen below 3.2 um has the value of one of 3.2 um (the
  formula has a pole at 1.1 um). The exponent C passes zero in a lumen of 8.05 um, where both
  differences of the haematocrit term vanish; the term is computed from C times a logarithm,
  and at C = 0 it is its limit, so that no digit is lost there.
- **Conductance.** `conductance(radius, length, haematocrit, plasma)` is Poiseuille's law for
  a straight piece of vessel, pi r^4 / (8 eta L) in mm^3 per second per Pa, with the
  viscosity of plasma `PLASMA` = 1.2e-3 Pa s. A capillary with a lumen of 6.5 um and a length
  of 0.2 mm that carries 20 pL per second at a haematocrit of 0.36 has 6.2 mmHg between its
  ends.
- **Along a tree.** `path_sum(parent, cost)` adds up a number per node from every node of a
  tree to its root, by pointer doubling: a tree a thousand nodes deep takes ten rounds. With
  the fall of pressure over every segment of a tree whose flows are known, that is the
  pressure of every node below its root. Parents that lead round in a circle are refused.
- **In a network.** `solve(n_nodes, a, b, g, source, fixed, fixed_value)` gives the pressures
  of a network in which the inflow is given at some nodes and the pressure at others, such
  that every other node passes on what it receives. It is one sparse direct solve with the
  equations in the order of the node numbers, so the same network numbered the same way
  gives the same pressures to the last bit. A part of the network that reaches no node of
  given pressure has no such pressures and comes back as not solved, with NaN. A square mesh
  of 87,025 junctions and 173,460 vessels takes 0.9 s (the process then holds 0.3 GB), one of
  240,100 junctions 3.8 s and 0.65 GB. Such a solve suits networks that lie nearly in a
  plane, as beds of vessels do. How well blood is kept at a junction, when the flows are
  computed from the pressures, depends on what is given. On the larger mesh, with
  conductances between 0.5 and 2 and the pressures 40 and 20 given on two sides, no junction
  is out of balance by more than 6e-12 of what passes through it; with the conductances of
  capillaries (a lumen of 6.5 um within 10 %, 0.05 mm long), 20 pL per second into every
  fiftieth junction and 18 mmHg given on one side, by 4e-10; and with conductances so large
  that neighbouring pressures differ by a millionth of their level, by 1e-7: a flow is a
  difference of two pressures and loses the digits in which they agree. The measurements
  on a network ask for 1e-9 ([validation.md](validation.md), section 3.9, F1).
- **What blood cannot have is refused** with `ValueError`, by its name and, in an array,
  with the place of the first: a lumen or a length below 0 or not finite, a haematocrit
  outside 0 to below 1 (0.42, not 42), and a viscosity of plasma that is not one number
  above 0.

What the module does not have: a rule for how the red cells divide where a vessel forks (every
vessel is given its haematocrit), walls that give, and anything that depends on time. Its 139
tests hold the viscosity law where it can be written out by hand, the conductance against
Poiseuille's law in SI units, the sums along trees that are small enough to add up by eye,
and the pressures of networks with a closed form (a tube, tubes in series and in parallel, a
ladder, a sheet of equal vessels); a random network with every kind of part is held to the
balance of what arrives and what leaves at every node.

### 12.4 The network of a field (`interchange.py`)

A **network** is the arterioles and venules that the node table draws in a field of view, each
at its depth, and the capillaries between them, all cut into straight pieces. `interchange.py`
is its exchange format, version 1: four files whose names begin alike.

| File | Holds |
|---|---|
| `PREFIX_nodes.parquet` | the points at which pieces end: `x`, `y`, `depth` (mm; the depth of the centre of the lumen below the ILM of the layer model), `pressure` (mmHg; NaN where it is not solved), `tree_node` (the row of the node table that the node is; -1 for any other) |
| `PREFIX_segments.parquet` | one row per piece: its two nodes `a` and `b`, `radius` (mm), `kind` (1 artery, 2 vein, 3 capillary), `bed` (0 to 3 as in 12.2; 4 for a vessel between beds), `role` (one of the thirteen of `ROLES`), `flow` (mm^3 per second, positive from a to b; NaN where it is not solved), `speed` (mm per second, the mean over the lumen), `strand` (the vessel between two junctions that the piece belongs to), `pathway`, `tree_segment` (for a piece of the node table the row on whose segment it lies) |
| `PREFIX_layers.npz` | the eleven surfaces of `SURFACES`, from the inner surface to Bruch's membrane, as depths on a grid with a step of 20 um over field and margin |
| `PREFIX.json` | the description: format version, seed, field (centre, side, margin), landmarks and traits of the eye, the names of the roles, the avascular zone, pathways, collecting venules, crossings, and what the maker reports of what it removed, of the flow, of its parameters and of how to make the network again |

`save(prefix, nodes, segments, meta, layer_grid)` writes the four files, `load(prefix)` reads
them, and both refuse what `validate(nodes, segments, meta, layer_grid)` refuses, with a
message that names the rule and the first row that breaks it. A prefix is the beginning of
the four names: one that is a directory is refused. `load` names a file that is missing,
with the four names that the prefix stands for, and a file that cannot be read as what it
should be (one cut short, a file of another kind) with its path. Nothing that a file holds
is run: a layer file with anything but arrays of numbers in it is refused, not unpickled.
A table is written without an index: the file of the nodes has no column for the id of a
node, which is the number of its row, and `load` gives the table that index under the name
`node`. The rules, in short:

- **Order.** Nodes stand in the order of x, y and depth rounded to 1 nm, and segments in the
  order of (a, b). The number of a row is the id of its node. The same network therefore
  gives the same bytes whenever it is written, and what is saved comes back bit for bit.
- **A field holds what a larger field holds there.** A piece is in the files when its middle,
  rounded to 1 nm, lies in the closed square of field and margin. The network of a small
  field is then exactly the pieces of a larger field whose middles lie in it, which is why
  everything random in a network has to be fixed in the tissue (12.1).
- **Role, kind and bed.** Kind and bed follow from the role, never from the lumen
  (`ROLE_KINDS`, `ROLE_BEDS`). A piece of the node table (roles 0 and 1) is an artery or a
  vein as its row is and runs from the side of the parent to the side of its row; every
  other piece has a < b. A row of the node table is one node, and the pieces of one row
  have one role, one kind and one pathway. The terminal arterioles and the converging
  venules (roles 5 and 8) lie in the deep bed, the terminal ring (role 10) in the
  superficial bed and the radial capillaries (role 11) in the bed of the nerve fibre layer.
  A capillary is a piece of the roles 9 to 12, whatever its lumen.
- **Tables in other units are refused.** No depth lies outside -0.3 to 1.5 mm
  (`DEPTH_RANGE`) and no radius above 0.2 mm (`WIDEST_RADIUS`), and the seed is a whole
  number from 0 up. The centre of a field is not checked against the eye: the format knows
  no eye, and whoever makes a network sees to it that the field lies on the retina.
- **No piece is without length, none is written twice, and every node is the end of a
  piece.** The speed is the flow over the area of the lumen, and NaN where the flow is.
- **Surfaces.** No surface lies above the one before it. The inner surface is 0 nearly
  everywhere and negative where a drawn vessel rises above the layer model, and is nowhere
  below 0; an instrument cuts its slabs between these surfaces, and `bed` is a label, not a
  slab.
- **The description** holds only what a JSON file gives back as it is, and has the fourteen
  keys of `DESCRIPTION_KEYS`. A network that holds a piece of the terminal ring has
  `outline_mm`, the polygon through the nodes of the ring.

Nothing in the package writes a network yet; the format is what a generator of beds and
whoever reads its vessels agree on beforehand. Its roles name the vessels that tie the beds to
the drawn ones (feeding arterioles, diving arterioles, collecting venules and others) as the
format has them now. These thirteen roles, the labels that follow from them and what the
description must hold of the avascular zone, of pathways and of collecting venules are
those of one design of the beds. No network has been written in this format, and until a
generator of beds is in the package and has written its first, they may change without a
new version number; from then on a change is a new version. `load` reads files of this
version and of no other.
**This format version is not that of a dataset**: `dataset.FORMAT_VERSION` (section 8) and
`interchange.FORMAT_VERSION` are both 1 and number two different layouts.

A network of 300,000 nodes and 375,000 pieces is validated in 0.14 s, saved in 0.7 s and
loaded in 0.4 s, in files of 10 and 15 MB for nodes and segments. Of the 320 tests of the
module, 260 break one rule each in a network made by hand (24 nodes, 25 pieces, all thirteen
roles, in a field of 0.2 mm) and require the refusal to name it, and 20 make a change that
keeps the rules and require it to pass. A field without a vessel is a network too.

### 12.5 What the base waits for

- **A generator of the beds.** None is in the package: no function turns the lengths and
  depths of 12.2 into vessels, and the traits `lumen`, `free_zone`, `blood_flow`,
  `ring_phase` and `lattice_angle` and 42 of the 47 streams of 12.1 have no reader.
- **The ties between the beds and the drawn vessels**, and the choice of which vessels of
  the node table a field keeps as they are. `plexus.site_demand` (4.2), the tissue that every
  site of a tree stands for, has no reader in the package yet.
- **The flow of a field**: the pressures and flows of a network, for which `hemo.solve` is
  there (12.3).
- **Depth in the outputs.** The node table has z = 0 and `layer` 0 throughout (section 8),
  and neither the dataset nor the voxel volume knows the layers.
- **A command, a component and a configuration.** The layer model and the format are
  reached from Python only.
- **Measurements on a network of the package.** `vnv/capillary_anatomy.py` has 53
  quantities, each with the value that it has in real eyes or that any network must have.
  It has been run on networks made by hand and, in one test, on three networks that earlier
  generators of beds made, which are not in the package
  ([validation.md](validation.md), section 3.9).

## 13. References

Only sources whose statements were checked against the publication or its abstract are cited.

- Arthur E et al. 2019. Invest Ophthalmol Vis Sci 60:1833-44. doi:10.1167/iovs.18-25294
- Chan G et al. 2012. Invest Ophthalmol Vis Sci 53:5502-14. doi:10.1167/iovs.12-10265
- Chan-Ling T et al. 2004. Invest Ophthalmol Vis Sci 45:2020-32. doi:10.1167/iovs.03-1169
- Chui TY et al. 2012. Optom Vis Sci 89:602-10. doi:10.1097/OPX.0b013e3182504227
- Chui TY et al. 2014. Invest Ophthalmol Vis Sci 55:6870-7. doi:10.1167/iovs.14-15446
- Coscas F et al. 2016. Invest Ophthalmol Vis Sci 57:OCT211-23. doi:10.1167/iovs.15-18793
- Dorner GT et al. 2002. Curr Eye Res 25:341-5. doi:10.1076/ceyr.25.6.341.14231
- Dubis AM et al. 2012. Invest Ophthalmol Vis Sci 53:1628-36. doi:10.1167/iovs.11-8488
- Duker JS, Brown GC. 1989. Arch Ophthalmol 107:998-1000. doi:10.1001/archopht.1989.01070020060029
- Feist RM et al. 1992. Am J Ophthalmol 113:664-8. doi:10.1016/s0002-9394(14)74791-9
- Gabriele ML et al. 2007. Invest Ophthalmol Vis Sci 48:3154-60. doi:10.1167/iovs.06-1416
- Gariano RF, Iruela-Arispe ML, Hendrickson AE. 1994. Invest Ophthalmol Vis Sci 35:3442-55.
- Garrity ST et al. 2017. Invest Ophthalmol Vis Sci 58:5548-55. doi:10.1167/iovs.17-22036
- Hood DC et al. 2008. J Glaucoma 17:519-28. doi:10.1097/IJG.0b013e3181629a02
- Huang G, Gast TJ, Burns SA. 2014. Invest Ophthalmol Vis Sci 55:5952-61. doi:10.1167/iovs.14-14893
- Jia Y et al. 2017. Invest Ophthalmol Vis Sci 58:5188-94. doi:10.1167/iovs.17-22593
- Jonas JB, Gusek GC, Naumann GO. 1988. Invest Ophthalmol Vis Sci 29:1151-8.
- Jonas JB, Nguyen XN, Naumann GO. 1989. Invest Ophthalmol Vis Sci 30:1599-603.
- Jonas RA et al. 2015a. PLoS One 10(9):e0138701. doi:10.1371/journal.pone.0138701
- Jonas RA et al. 2015b. PLoS One 10(11):e0141771. doi:10.1371/journal.pone.0141771
- Justice J, Lehmann RP. 1976. Arch Ophthalmol 94:1355-8. doi:10.1001/archopht.1976.03910040227015
- Knudtson MD et al. 2003. Curr Eye Res 27:143-9. doi:10.1076/ceyr.27.3.143.16049
- Kolb H. Simple Anatomy of the Retina. Webvision (webvision.pitt.edu).
- Lavia C et al. 2019. Retina 39:247-58. doi:10.1097/IAE.0000000000002413
- Lavia C et al. 2020. Sci Rep 10:1474. doi:10.1038/s41598-020-58359-y
- Leung H et al. 2003. Invest Ophthalmol Vis Sci 44:2900-4. doi:10.1167/iovs.02-1114
- Linderman RE et al. 2018. Transl Vis Sci Technol 7(5):20. doi:10.1167/tvst.7.5.20
- Luo T et al. 2017. Invest Ophthalmol Vis Sci 58:2685-94. doi:10.1167/iovs.17-21653
- Najeeb S et al. 2022. Indian J Ophthalmol 70:2990-7. doi:10.4103/ijo.IJO_81_22
- Panda-Jonas S et al. 1994. Ophthalmology 101:519-23. doi:10.1016/s0161-6420(94)31305-4
- Pries AR et al. 1994. Circ Res 75:904-15. doi:10.1161/01.res.75.5.904
- Provis JM et al. 1997. Exp Eye Res 65:555-68. doi:10.1006/exer.1997.0365
- Provis JM. 2001. Prog Retin Eye Res 20:799-821. doi:10.1016/s1350-9462(01)00012-x
- Provis JM, Hendrickson AE. 2008. Arch Ophthalmol 126:507-11. doi:10.1001/archopht.126.4.507
- Riva CE et al. 1985. Invest Ophthalmol Vis Sci 26:1124-32.
- Samara WA et al. 2015. Retina 35:2188-95. doi:10.1097/IAE.0000000000000847
- Stanton AV et al. 1995. J Hypertens 13:1724-8.
- Tam J, Martin JA, Roorda A. 2010. Invest Ophthalmol Vis Sci 51:1691-8. doi:10.1167/iovs.09-4483
- Weinberg D, Dodwell DG, Fern SA. 1990. Am J Ophthalmol 109:298-302. doi:10.1016/s0002-9394(14)74554-4
- Wong TY et al. 2003. Invest Ophthalmol Vis Sci 44:4644-50. doi:10.1167/iovs.03-0079
- Wong TY et al. 2006. Invest Ophthalmol Vis Sci 47:2341-50. doi:10.1167/iovs.05-1539
- Zhao J et al. 1993. Ophthalmology 100:423-8. doi:10.1016/s0161-6420(93)31633-7
