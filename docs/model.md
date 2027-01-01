# The model

How `vivarium_eye_vessels` grows the arteriole and venule trees of a human retina: what the
model represents, each stage of development as the code implements it, what the parameters do,
what is left out and what a run costs. How its realism was tested, and how far it is from a
real eye, is in [validation.md](validation.md).

The description follows the code in `src/vivarium_eye_vessels/retina/` (`plexus.py`: growth;
`geometry.py`: calibers and vessel paths; `network.py`: tables, files and volumes; `dataset.py`:
datasets of graphs and masks) and in `src/vivarium_eye_vessels/components/` (the Vivarium
components). Seventeen more modules of `retina/` build, on a finished eye, the capillary beds of a
square field and give every vessel of the field its depth; [section
12](#12-depth-and-capillary-beds) describes them, and sections 1 to 11 the eye that they are built
on. A field is built in one of two ways: with beds that are grown, or, where the parameter
`side_trees` is 1, with side trees of the drawn vessels and beds in lines between them (12.15).
Names in `code font` are functions and parameters of that code. Lengths are in millimetres,
calibers in micrometres (written um) and times in days of development. Numbers about "the default
model" are for the shipped specification `model_spec.yaml`; where a range over seeds is given, the
seeds are named.

Section 13 is about another thing: a model of an OCT angiography instrument
(`src/vivarium_eye_vessels/octa/`), which pictures the network of a field, is under
construction and acts on none of the outputs that sections 1 to 12 describe.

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
[12. Depth and capillary beds](#12-depth-and-capillary-beds) ·
[13. The OCTA instrument, as far as it is built](#13-the-octa-instrument-as-far-as-it-is-built) ·
[14. References](#14-references)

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
   **template** for vessels to follow (out of the disc radially, and round the macula to the
   fovea from the side of the disc), a channel along it conducts better than one across it.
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
wide at its thinnest to 145 to 225 um on the nerve head, depending on the eye), each with its
position, its upstream node, its lumen radius, its type and its flow.

The eye that development leaves has one layer of vessels, no capillaries as vessels, no
pathology and no blood flow in physical units ([section 9](#9-what-is-not-modelled)). It is
deterministic: a specification and a seed define one eye. Only the number of nodes into which
its vessels are cut can differ by a few between numerical environments
([section 5.4](#54-paths-_prepare-_energy-vessel_nodes)).

On a finished eye the package builds the **capillary beds of a square field** and gives every
vessel of the field its depth ([section 12](#12-depth-and-capillary-beds)): the arterioles and
venules that the field draws of the node table, four capillary beds between them, and the vessels
that tie the beds to each other and to the trees, as a network of straight pieces in three
dimensions. A field of 3 mm at the fovea has 110,000 to 160,000 pieces with beds that are grown,
and with side trees it had 124,000 to 175,000 in twenty eyes. It is built in about 10 s with beds
that are grown, and in one to two and a half minutes with side trees and beds in lines, which
`octa_dataset` and the shipped specification ask for ([section
12.15](#1215-side-trees-crowns-and-beds-in-lines-side_treespy-crownspy-drainspy-downhillpy-linespy)).
The beds are built after the eye and change nothing of it: the node table of a seed, a dataset and
everything else that this page describes before section 12 are the same whatever beds are built.

![Growth of the default eye](vnv/growth.gif)

*The default eye (seed 123456) from day 0 to day 233 of development, a frame every 4 days:
arteries red, veins blue, tissue that the plexus has not reached as grey dots, the rim of the
optic disc and a cross on the fovea; the dashed circle is the field of a fundus photograph. On
day 0 the eye has the vessels of its nerve head and nothing else. The film is what
`vnv_growth_gif` writes.*

## 2. Coordinates, units and seeds

- **Coordinates.** The fovea is the origin. The optic disc lies nasal to it at positive x, at
  about (+4.7, +0.5) mm, and +y is superior: a right eye as a fundus photograph shows it. z is 0
  for every node of the node table; a vessel has its depth in the network of a field
  (section 12). A left eye is the mirror image in x; the model never produces one itself.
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
| Foveal avascular zone | area 0.25 to 0.28 mm^2 (sd 0.10) in four OCT angiography series (Samara et al. 2015; Coscas et al. 2016; Garrity et al. 2017; Lavia et al. 2019); effective diameter 0.62 to 0.63 mm by adaptive optics, and 0.05 to 1.05 mm^2 across 42 subjects (Tam et al. 2010; Chui et al. 2012; Dubis et al. 2012) | prescribed per eye: no tissue site inside an outline of radius `faz_radius` (0.42 mm in the median eye, sd of its logarithm 0.12), a little elongated and lobed | radius 0.33 to 0.53 mm; nearest vessel of any caliber 0.29 to 0.54 mm from the fovea (mean 0.43; 30 seeds) |
| Main trunks | the central retinal artery "has 4 main branches" (Kolb, Webvision); HRF labels: 4.4 ± 1.2 arteries and 4.5 ± 0.9 veins wider than 78 um cross a circle 0.4 DFD from the disc centre | a plan on the nerve head, drawn for every eye: at either pole a temporal and a nasal main branch per system, of unequal conductance; grown beyond the disc | 3.9 and 4.8 |
| Calibers at the disc | central retinal arteriolar and venular equivalents (Knudtson et al. 2003) 144 ± 14 and 214 ± 22 um in 5979 adults aged 45 to 84 (Wong et al. 2006); HRF labels by the same formula 162 ± 15 and 241 ± 22 um; ratio 0.67 in both | caliber is a function of flow fixed by anchors (`artery_trunk`, `vein_trunk`), times the two caliber traits of the eye; the flows are grown | 163 and 237 um, ratio 0.69; single eyes 146 to 179 and 199 to 283 um |
| Central retinal artery | 163 ± 17 um in 24 healthy young men, computed from flow and velocity (Dorner et al. 2002) | the artery law continued beyond its trunk anchor | 159 um for the whole arterial flow of an eye of average caliber; the widest arterial segment that is drawn, on the nerve head, is 131 um in the default eye |
| Vessels near the disc | measurable arteries 39 to 134 um, veins 64 to 177 um (Riva et al. 1985); HRF labels: widest artery 118 ± 16 um, widest vein 154 ± 18 um | the same anchors and traits | 120 and 147 um |
| Temporal arcades | HRF labels: the arcade vein passes 0.96 ± 0.17 DFD above and 0.85 ± 0.18 DFD below the disc-fovea axis at the fovea | grown: the plexus goes round a prescribed late field | 0.96 and 0.80 DFD |
| Nasal vessels | run out from the disc nearly radially, without an arcade. HRF labels: vessels nasal of the disc lie 18.7 ± 5.1 degrees off the radius from the disc ([4.9](#49-what-the-rules-of-the-nerve-head-the-template-and-the-demand-were-set-against)) | a template: nasal of the disc a channel along the radius conducts better than one across it (`fibre_gain`); the vessels are grown | 15.2 ± 2.1 degrees on drawings of six eyes (4.9); not in the scorecard. Their trunks are a fifth to a quarter thinner than real ones ([section 10](#10-known-differences-from-real-eyes), item 11) |
| Temporal raphe | the raphe makes 170.3 ± 3.6 degrees with the line from the fovea to the disc (Huang et al. 2014); HRF labels: no vessel wider than 40 um crosses it in any of the 15 eyes | prescribed: a watershed line per system, displaced from the horizontal meridian; grown: what crosses it | a vessel over 40 um crosses it in none of 30 eyes; 1.6 labelled vessels cross it in all, and 2.0 over the 30 eyes (HRF 2.4 ± 1.5) |
| Arteries and veins | HRF labels: arteries are 0.50 ± 0.02 of the labelled length; around the disc 0.77 ± 0.12 of neighbouring trunks are of the other type | grown: both systems drain the same tissue and avoid each other | 0.51; 0.92 |
| No artery crosses an artery, no vein a vein | anatomy | by construction: the mesh is planar and a system uses an edge at most once | 0 same-type crossings in every eye |
| Junction exponent x in d0^x = d1^x + d2^x | arteries 2.65 ± 0.18 (SEM; Stanton et al. 1995) and 2.59 to 2.7 (Luo et al. 2017); veins 1.95 to 2.1 (Luo et al. 2017) | not aimed at: the exponents follow from the caliber anchors (3.69 for arteries, 3.25 for veins) | 3.23 and 2.78: missed |
| Angle between the daughters of a junction | 84 ± 3 degrees (SEM; Stanton et al. 1995); 78 degrees, SD 18 (Luo et al. 2017); HRF labels 81.4 ± 3.1 | grown, and then shaped by the path model, which opens forks of comparable daughters | 71.6 degrees: missed |
| Cilioretinal artery | present in 32 % of 2000 eyes (Justice and Lehmann 1976) | in 30 % of eyes the plan of the nerve head has a wide branch of the central artery across the cup to the temporal rim; the model has no ciliary circulation | not reproduced: in the two eyes of six examined that had the branch it stayed thinner than a photograph shows ([4.3](#43-the-nerve-head-_nerve_head_vessels-init_state)) |
| Order of development | vessels spread from the disc; at 26 weeks of gestation the vessel-free region round the fovea is still open temporally along the horizontal meridian, at 37 weeks it is a closed circle, and the fovea is never vascularised (Provis and Hendrickson 2008) | prescribed fields of competence; the timing is grown | the plexus leaves the disc at its poles, grows round the macula and closes on the fovea last |
| Speed of the front | macaque: about 225 um per day; human rates "comparable" by the same paper (Gariano et al. 1994), while the textbook weeks of onset and of arrival at the periphery imply about 0.1 mm per day: unresolved between 0.1 and 0.2 mm per day | prescribed: `front_speed_mm_per_day` 0.2 | development complete on day 205 to 252 (30 seeds) |

Four remarks on this table.

- The avascular zone of the model differs from eye to eye and is larger than the capillary-free
  zone of angiography, which is about 0.6 mm across. Its median radius is the one the engine had
  for every eye before it had traits; that had been set so that the nearest vessel which a
  fundus label shows lies where it does in the HRF masks (now 0.121 DFD against 0.105 ± 0.020),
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
  `y = s + three sinusoids of x`, with s = ± 0.35 mm (times 0.8 to 1.2), on opposite sides of the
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
the angle between an edge and that direction, the radius from the disc centre or, round the
fovea, the one given below, the hydraulic length of the edge is multiplied by

    exp( gain x weight x (1 - 2 cos^2 phi) )

| Where | Gain | An edge along the direction / across it | Weight |
|---|---|---|---|
| Nasal of the disc | `fibre_gain` = 0.22 | x 0.80 / x 1.25 | 1 within 55 degrees of the nasal horizontal as seen from the disc centre, 0 beyond 95 degrees (`fibre_sector`); rising over the first 0.5 mm outside the rim of the disc, and with no outer limit |
| A collar round the whole disc | `collar_gain` = 0.35 | x 0.70 / x 1.42 | rising over the first 0.3 mm outside the rim, 1 up to 0.5 mm and 0 from 1.4 mm (`collar_reach`) |
| Round the fovea | `foveal_gain` = 0.50 | x 0.61 / x 1.65 | temporal of the fovea 1 within 2.0 mm of it and 0 from 3.0 mm (`foveal_reach`), towards the disc 1 within 1.0 mm and 0 from 2.0 mm (`foveal_reach_nasal`), and between the two a share of each, half of each above and below the fovea |

Where the first two overlap the stronger one holds; the third is added. The field is there
before any vessel and does not change.

**Round the fovea the template leans.** Its direction is the way to the fovea, turned towards
the side of the disc. Straight above and below the fovea the turn is 20 degrees at 0.5 mm from
it and 60 degrees from 2.5 mm on, and lies in between at the distances between (`foveal_lean`).
On the side of the disc it grows with the angle from the horizontal, from nothing there; on the
other side it goes over to 90 degrees on the horizontal (`foveal_lean_temporal`), so that the
best channels stand across the raphe. That is how vessels lie in real eyes. In the expert labels
of the 15 healthy eyes of HRF the vessels above and below the fovea lean from the upright
towards the disc by 23, 23, 36 and 51 degrees at 0.5 to 1, 1 to 1.5, 1.5 to 2.2 and 2.2 to 3 mm
from it. In thirty eyes of the model (seeds 3201 to 3230; vessels of 24 um and more) they lean
by 30, 29, 36 and 41 degrees. In the quarter temporal of the fovea the vessels of the labels run
across the way to it: the mean of cos 2a, with a the angle from that way, is -0.07, -0.39, -0.47
and -0.29 at the four distances, and -0.26, -0.18, -0.30 and -0.30 in the model. The angles,
the two reaches and the gain were chosen by such counts of the labels, so this is no test of
them. Readers that are AI vision models, who did not know which was which, took drawings of the
macula for real 13 times of 36 with a template that leans and 7 times with one that does not,
and drawings of real eyes 31 times. In a second reading nine others took that same version for real
5 times of 36, and the one of now, whose watersheds lie nearer to each other, 10 times: such counts
compare the versions of one reading ([validation.md](validation.md), section 4.9).

**What the engine was before.** Until this rule the template pointed straight at the fovea and the
watersheds of 4.1 lay twice as far apart. With `foveal_gain` 0.45, `foveal_lean` (0, 0),
`foveal_lean_temporal` 0, both reaches (1.5, 2.4) and `raphe_sep` 0.70 mm the engine still grows
those eyes, to the last bit, which a test holds. They are the eyes that the fourth blind panel
saw, but for their calibers (5.2), and on them stand these numbers of the two documents, which
were not measured again: which planned vessels became vessels in six eyes (4.3), the observation
model held against eyes of the engine (validation.md, 2.3 and 2.5), the calibration of the
calibers (5.2; validation.md, 3.7), the screens for a shared edge (4.7), what the forks, the
couples and the drawings were set against (4.9, 5.5, 5.6), the comparison with the engine that the
package had before the last blind panel (validation.md, 3.8), the rows of the capillary beds
without side trees (validation.md, 3.9), the trunks nasal of the disc but for the widest vessels
(10, item 11), the shortest pieces of two fields of the default eye (10), most of what section 12
says of fields without side trees (it says there which numbers are of the eyes as they are now),
what section 13 says of eyes of the model where it does not say otherwise, and the comparison with
the scans of a public set (validation.md, 7.8).

The reason given for the template: in the human fetal retina astrocytes lie along the optic
axons and with the developing vessels and run ahead of the vessels by 150 um to a few hundred um
(Provis et al. 1997; Provis 2001), committed astrocytes are found with formed vessels and nerve
fibre bundles (Chan-Ling et al. 2004), and vessels develop along the densest regions of axons
(Hood et al. 2008); the nerve fibres leave the disc radially. The model has no astrocytes and no
nerve fibre layer, only this field. Its gains near the disc were set on drawings (4.9); what it
does to the direction of vessels is in [section 6](#6-parameters).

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
  and most of its length is thinner than `q_vessel`: outside the nerve head 600 to 720 plexus
  edges of a default eye, 13 to 14 % of the vessel length between sites, hold a vessel of the
  table of each system, at least one of the two below `q_vessel` (the 30 eyes of the
  evaluation; drawn 24 to 35 um apart in the median). In 16 to 40 of them per eye the vein is
  a vessel in the sense of the rule (up to 122 um wide) and in 13 to 45 the artery (up to
  81 um): a thin channel had settled in the edge before the other system's vessel grew past
  `q_vessel`. On the nerve head, where the planned vessels do not move, 10 to 37 further edges
  per eye hold a vessel of each system: a trunk of up to 180 um (vein) or 134 um (artery) in
  up to 18 and 13 of them, with a thin channel of the other system.
- **Couples.** Next to the disc the opposite holds for trunks. An edge in the lane beside a trunk
  of the other system (a channel carrying at least `q_pair` = 18 mm^2, a vessel of 63 to 71 um)
  has its resistance lowered by up to `pair_gain` = 0.66: in full within 1.5 mm of the disc
  centre and not at all beyond the `couple_reach` of the eye, 2.5 to 5.4 mm in 30 seeds
  (`pair_reach`, `pair_reach_sd`). In the engine that this package held before, the lanes
  reached from 3.5 to 7 mm in every eye, beside any trunk of 10 mm^2, and an artery and a vein
  ran as parallels for too long (validation.md, section 4.7). With the present values the rule
  leaves hardly a mark that the scorecard sees, but for the number of vessels that cross the raphe
  ([section 6](#6-parameters)); an artery and a vein
  leave the disc together because the plan gives them a common exit.
- **Watersheds.** An edge across a system's own watershed line (4.1) resists flow in that system
  by `raphe_base` + (flow / `raphe_q`) ^ `raphe_power` = 12 + (flow / 0.4 mm^2)^3 times an
  ordinary edge. At capillary-level flow the factor is 12, enough to hold the watershed of each
  system on its line. It rises steeply with flow (14 at the flow of the thinnest visible twig, 28
  at 1 mm^2, about 2,000 at 5 mm^2), so twigs end across the line and vessels of 40 um or more do
  not cross it. Because the two lines are displaced to opposite sides of the meridian, which each
  still crosses in places, the end twigs of the arterial tree from one side and of the venous tree
  from the other overlap in the band between them, and the meridian is not a vessel-free stripe.
  How far each lies from it (`raphe_sep`) says how empty that band is. In drawings of 15 real eyes
  a band of 0.5 mm along the raphe holds 0.28 of the vessel length per area that lies beside it
  (standard deviation 0.21). In drawings of twelve eyes of the model (seeds 3101 to 3112) it holds
  0.07 of it with the two lines on the meridian, 0.18 with 0.20 mm, 0.28 with 0.35 mm, which was
  therefore taken, and 0.60 with the 0.70 mm that the engine had before; on twelve other eyes
  (3113 to 3124) it held 0.28 with 0.35 mm and 0.67 with 0.70 mm. The two lines are a device: what
  can be defended is that the watersheds of the two systems need not coincide, not these
  particular lines. What the judges of the fourth panel saw in the wider band is in [section
  10](#10-known-differences-from-real-eyes).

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
the rounds ran, the venous pressures are computed once more under the rules of development, so the
state does not keep those of the resistance of the rounds.

It is 0 in every eye of the scorecards, of the figures and of the panels, and 1, seldom 2, in
about one default eye in a hundred (2 of the 217 eyes of section 4.8: the seeds 35 and 73). Two
screens of 1,000 seeds in all of the engine with its earlier numbers (30000 to 30599 and 40000
to 40399; seed 30086 was one) found 11 such eyes, every one with the edge on its nerve head: in
the seven that were looked at closely, an edge of 0.07 to 0.13 mm there holds an artery and a
vein at once, drawn 17 to 150 um apart at its ends. The screens followed only eyes that had such
an edge early in development, so they are a lower bound. Of the 120 eyes of the calibration
(validation.md, section 3.7), all checked when they were complete, one keeps an edge of another
kind (seed 45234): 0.12 mm long and 1.9 mm from the fovea, between a vein of 26 um and an artery
of 24 um that are both just wide enough to count as vessels. Until this step was corrected it
cut such a vein back to capillary level with everything it drained, without a warning: the
eleven eyes lost 10 to 48 % of their venous tree, most of them a whole temporal arcade, and the
eye of the calibration a twig of 1 mm.

### 4.8 The timeline of a default eye

Measured on six seeds (11, 15, 202, 909, 4242, 123456) with the engine at its defaults:

| Event | Day of development |
|---|---|
| A quarter of the retinal sites entered | 47 to 51 |
| Half | 78 to 86 |
| Three quarters | 112 to 123 |
| The late field opens | 115 to 132 |
| The foveal core opens | 152 to 179 |
| Last site entered | 199 to 227 |
| Development complete | 217 to 245 |

Over 30 seeds development is complete on day 205 to 252 (mean 229, one step a day), and over 217
eyes (these 30 and the seeds from 1 to 200 that are not among them) on day 200 to 259; the default
specification runs to day 320.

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
thinnest vessel is 7.3 to 9.6 um wide (30 seeds). Of the 3,412 mm of vessel of the default eye,
66.5 % is thinner than the 23.5 um that a fundus photograph begins to show, 19.0 % is 23.5 to
40 um wide, 12.4 % is 40 to 80 um and 2.2 % is wider.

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
follow the same lines (159 and 207 um at 570 mm^2 in an eye of average caliber). Consequences:
within an eye the radius is a function of flow and type alone; a vessel never widens downstream; a
parent and its daughters obey d0^k = d1^k + d2^k exactly where flows add and all three are on one
line; and the exponents are steeper than Murray's 3 and than the measured junction exponents of
section 3. At junctions with a parent lumen of 50 to 100 um the exponent is 3.69 and 3.25 where both
daughters are wider than the twig anchor and about 3.2 and 2.9 where the smaller one is thinner
(default eye), because thin daughters follow the steeper line.

**The traits of the eye.** Every diameter is multiplied by the `caliber` of the eye and that of
a vein also by its `vein_to_artery` (4.1; the geometry parameters `eye_caliber` and
`eye_vein_to_artery`, 1.0 each, multiply the same two factors). The factor acts inside the
caliber law, so everything that depends on a caliber uses the calibers of the eye: the rods,
the wall tensions, which vessels are tied as couples. Which channels are vessels does not
depend on it.

**How much eyes differ in caliber** (`eye_caliber_sd` = 0.055 and `eye_vein_to_artery_sd` = 0.06,
the standard deviations of the logarithms of the two factors). The caliber trait does two things
to a drawing of an eye. It widens or narrows the trunks, and it moves a large population of twigs
across the caliber at which a labeller stops, so that the vessel area of a drawing goes as about
the power 1.5 of the factor: an eye of thin calibers is drawn sparse and one of wide calibers
heavy. The spread was first set by the trunks alone, to 0.07: the mean width of the four widest
arteries and the four widest veins between 1.5 and 2.5 disc radii from the disc centre is 114 ± 9
um in the labels of the 15 real eyes, a spread of 8 %, where the engine without a trait gave 3 to
5 %. The eyes of the fourth blind panel, whose judges were AI vision models (section 10), were
grown with that value, and the panel and the scorecards found the second effect: the drawings
differed in their amount of vessel more than real masks do, and the thinnest eyes were the
sparsest tiles of the panel (validation.md, sections 3.7 and 4.8). The spread was then calibrated
on drawings. With 0.055 the vessel area differs between drawings of simulated eyes as it does
between the 15 real masks, with a standard deviation of 1.0 % of the field in both, where with
0.07 it differed 1.2 times as much. The arteriolar trunks pay for that. Read on the same drawings,
the central retinal arteriolar equivalent differs 0.64 and 0.65 times as much as between the real
labels in two sets of 60 eyes, and the venular one, whose calibers carry the vein trait as well,
0.80 and 0.85 times; on the networks of 30 eyes their standard deviations are 10 and 21 um, where
the real labels have 15 and 22. One factor on every diameter cannot give both spreads: in the real
eyes the vessel area follows the level of the trunk calibers with a power of about 1, not 1.5, and
a spread of 0.10, at which the arteriolar equivalent of the networks has its real spread, makes
the vessel area of drawings differ 1.5 times as much as between real masks. The spread of the vein
trait was left at 0.06: the ratio of the two equivalents has a standard deviation of 0.039 between
the 30 eyes (real 0.041), and a third of the real one without the trait. Neither spread takes part
in growth, so a seed is the same tree with the same flows at any value of the two, and with
`eye_caliber_sd` 0.07 and the earlier numbers of the engine that 4.2 names the package grows the
eyes that the fourth panel saw. What is left of sparse and heavy drawings is in [section
10](#10-known-differences-from-real-eyes).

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
moved branch that would cross another vessel goes back to its site. Per tree 1,320 to 1,450
feet are moved and 5 to 27 sent back in the 30 seeds of the evaluation. Junctions on the nerve
head stay where they are.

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
node from the plexus is 0.18 to 0.32 mm in the 30 seeds.

### 5.5 Forks open (`_fork_shift`)

The two daughters of a real fork of comparable calibers leave each other at about a right
angle; the plexus edges on which the daughters of the model grew meet more narrowly. Before the
balance is solved, the places that hold the nodes of the two daughters are therefore turned
about the branch point, away from each other. With rho the caliber of the side branch over that
of the continuation of the trunk, the side branch is turned by

    36 degrees x (rho - 0.45) / (0.95 - 0.45)        limited to 0 to 36 degrees (`fork_open`, `fork_from`, `fork_full`)

and the continuation by 20 degrees x (rho - 0.15) / (0.95 - 0.15), limited likewise
(`fork_open_main`). The turn fades along a daughter as a Gaussian of width `fork_reach` = 0.22 mm,
or of 1.5 bending lengths of the daughter if that is more, and moves no place further than
`fork_shift_max` = 0.08 mm. A side branch below 0.15 of the caliber of the continuation changes
nothing: the trunk still passes it without a mark. Forks on the nerve head, forks at a root and
forks whose side branch is thinner than `fork_min_um` = 18 um stay as they grew. The rods make of
the turned places what their stiffness allows: a thin daughter follows closely, a thick one in part.

The rule was set on nine artery/vein labels and on eight networks of the two growth models of
the third panel. By the caliber of the side branch relative to its parent (under 0.35, 0.35 to
0.55, 0.55 to 0.75, above), the angle between the daughters was 93, 91, 85 and 98 degrees in the
real labels, 88, 85, 74 and 73 degrees in drawings before the rule and 88, 86, 79 and 80 with
it: 5 of the 11 and 7 of the 25 degrees that the two upper classes lacked. Measured with arms
of 0.5 mm instead of 0.16 mm, the real forks were still 84 to 87 degrees apart and those of the
model before the rule 67: real daughters keep diverging, so most of what is missing is where
the plexus sends the daughters, not how the corner is drawn. In the scorecard of the package
the angle between daughters is 71.6 degrees against 81.4; in four eyes the rule accounts for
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
to 2,600 ties, 180 to 420 of them between the vessels of a couple (30 seeds).

Measured on the nine artery/vein labels where an artery wider than 45 um has a vein alongside,
the gap between the walls is 19, 58, 120, 183 and 224 um at the 10th, 25th, 50th, 75th and 90th
percentile and the walls are in contact over 8.5 % of the length. A constant gap, as the engine
before had it, gave 54, 102, 144, 195 and 232 um and 2.7 %; the breathing gap gave 27, 58, 131,
199 and 236 um and 5.8 % (eight networks of the growth models of the third panel). The spread
of 1.0 was set on drawings of four eyes of this engine, by the number and length of narrow
slits between parallel vessels; with it the drawings still had fewer such slits than the real
masks (2.4 runs per eye against 4.9 ± 3.7).

### 5.7 The nerve head, and no crossings within a system (`_energy`, `_remove_crossings`)

**The nerve head** (within 1.02 disc radii of the disc centre; for the feet of side branches 1.05).
The feet of side branches stay where they grew, forks are neither weakened nor opened, and branch
points are held `disc_hold` = 8 times more firmly. No rod passes through a root: every trunk is a
course of its own from the point where its central vessel surfaces, in the direction that its
channel has there. An artery and a vein are not held apart on the nerve head, where real ones lie on
each other; the plain springs on their offset still act.

**Crossings.** The places on the plexus are planar. Where the balance has made two vessels of
one system cross, the thinner one first follows the displacement of the larger one; if that
does not help, the nodes involved fall back to their places on the plexus, and then their
neighbours. In 30 eyes this touches 0 to 43 nodes per eye (median 10.5, mean 14.1; 0 to 43 in
the arteries and 0 to 41 in the veins). In six eyes of the engine with its earlier numbers (4.2)
that were examined, five of them among the seven with the most such nodes, the count fell from
159 nodes in all to 139 without the opening of forks, 124 without the breathing of couples, 102
without either and 86 without any tie between arteries and veins: each of these rules moves
vessels towards their neighbours. Where nodes fall back, a vessel takes the corners of the plexus
again: in seed 107 that left four corners of 52 to 100 degrees in an arcade artery of 113 um
(validation.md, section 3.4). No eye of any evaluation has a crossing within a system.

## 6. Parameters

`plexus.PARAMS` has 127 parameters and `geometry.GEOMETRY_PARAMS` 42; each has a comment with
its unit and meaning in the code. Every one is a number or a flat tuple of numbers, and every
one can be set in a model specification under `retinal_vasculature.plexus` and
`retinal_vasculature.geometry`, or given to the functions of the `retina` package as a
dictionary. A name that the engine does not have is an error in both places, and so is a list
with another number of values than its default has. Two lists may have another length:
`plexus.carry_levels`, which may also be empty (no look-ahead sweep is then made), and
`geometry.couple_waves`, which takes one value or more. One parameter cannot be set in a
specification: `dt`, which follows from the step size (section 7).

The capillary beds of a field have parameters of their own in two more dictionaries:
`layers.LAYER_PARAMS` (80 parameters of the layers of the retina and of where its beds lie,
section 12.2) and `bed_params.PARAMS` (455 parameters of the beds, section 12.5, 288 of them of
side trees, of crowns and of beds in lines). A specification sets them under
`retinal_vasculature.layers` and `retinal_vasculature.capillaries`, and the same checks hold for
them. The growth of the eye reads neither: they say how the network of a field is built and take
effect only where one is built (section 7). A specification can thus set 703 parameters of the
model, and `geometry_interval`.

The parameters of the eye that a user is most likely to change:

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
| `plexus.fibre_gain`, `collar_gain`, `foveal_gain` | 0.22; 0.35; 0.50 | Strength of the template of directions nasal of the disc, round the disc and round the fovea. 0 switches one off. |
| `plexus.foveal_lean`, `foveal_lean_temporal` | (20, 60) degrees; 90 degrees | By how much the template round the fovea turns from the way to it towards the side of the disc: above and below it at 0.5 and at 2.5 mm, and on the horizontal temporal of it. With 0 it points at the fovea (4.2). |
| `plexus.foveal_reach`, `foveal_reach_nasal` | (2.0, 3.0) mm; (1.0, 2.0) mm | How far from the fovea that template holds whole and at all, temporal of it and towards the disc. |
| `plexus.polar_bias`, `polar_bias_nasal`, `polar_reach_nasal`, `pole_lean` | 0.6; 0.65; 1.5 mm; 14 degrees | How strongly, how far out and leaning which way the plexus leaves the disc at its poles first. |
| `plexus.zone_temporal`, `slow_axis_y`, `slow_kappa`, `outer_early` | -4.25 mm; 3.0 mm; 0.92; 0.35 | Extent and strength of the late field, around which the arcades form. With `outer_early` 1 the field is open from the start. |
| `plexus.core_axes`, `macula_speed`, `macula_wave`, `wave_roughness` | (1.5, 1.15) mm; 0.3; 0.3; 0.35 mm | The foveal core, which is closed until encircled and then fills towards the fovea, irregularly. |
| `plexus.q0`, `alpha` | 6.93 mm^2; 1.0 | Adaptation of conductance to flow, which makes the hierarchy. |
| `plexus.plastic_age`, `plastic_age_vessel`, `plastic_age_field`, `plastic_age_proximal`, `plastic_age_macula` | 3.5; 1.5; 8; 10; 1.3 mm | How long sites keep selecting their channel: in general, on vessels, in the late field, next to the disc, in the core. |
| `plexus.beta_touch`, `beta_share` | 0.9; 40 | Avoidance of the other system's vessels: on contact, and along them. |
| `plexus.pair_gain`, `q_pair`, `pair_reach`, `pair_reach_sd` | 0.66; 18 mm^2; (1.5, 4.0) mm; 0.2 | Lanes beside the trunks of the other system next to the disc, and how far they reach, a trait of the eye. 0 switches them off. |
| `plexus.raphe_sep`, `raphe_sys_wave`, `raphe_base` | 0.35 mm; 0.25 mm; 12 | The watershed of each system temporal to the fovea: displacement, undulation and strength. The displacement says how empty the band along the raphe is (4.6). |
| `plexus.eye_caliber_sd`, `eye_vein_to_artery_sd` | 0.055; 0.06 | Spread between eyes of the two caliber traits (5.2). With both at 0 every eye has the calibers of the average eye and the same tree as before; with the first at 0.07, and with the earlier numbers of the engine that 4.2 names, the eyes are those that the fourth blind panel saw. |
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
eyes have 33 to 59 artery-vein crossings), so only large effects can be read off this table.
The geometry settings of the last rows, and the row without caliber traits, act on the same
four growth states as the default row.

| Setting | Steps | Labelled centreline, DFD per DFD^2 | Artery-vein crossings | Artery to nearest vein, DFD | What else changes |
|---|---|---|---|---|---|
| HRF labels | | 9.43 ± 0.84 | 44.4 ± 8.3 | 0.080 ± 0.008 | |
| default | 228 | 10.68 | 50 | 0.077 | |
| `plexus.eye_caliber_sd` 0 and `eye_vein_to_artery_sd` 0 (no caliber traits) | 228 | 10.99 | 51 | 0.074 | the four eyes become alike: centreline density 10.5 to 11.2 instead of 9.2 to 11.7, crossings 47 to 56 instead of 33 to 59, arteriolar equivalent 158 to 162 um instead of 146 to 179, venular 232 to 238 instead of 199 to 245, thinnest vessel 8.6 um in each |
| `plexus.pair_gain` 0 (no lanes beside trunks) | 227 | 10.73 | 51 | 0.078 | ties between the vessels of a couple 255 per eye instead of 311; labelled vessels crossing the raphe 2.5 instead of 1.5 |
| `plexus.beta_touch` 0 (no avoidance on contact) | 228 | 11.07 | 94 | 0.058 | alternation of arteries and veins round the disc 0.84 instead of 0.88; ties between arteries and veins 2,550 per eye instead of 1,730 |
| `plexus.raphe_base` 1 (watershed without a barrier) | 227 | 10.71 | 51 | 0.078 | labelled vessels crossing the raphe 3.0 instead of 1.5 |
| `plexus.raphe_sep` 0.70 mm (watersheds twice as far apart) | 229 | 10.72 | 50 | 0.077 | labelled vessels crossing the raphe 5.25 instead of 1.5 |
| `plexus.foveal_lean` (0, 0) and `foveal_lean_temporal` 0 (the template points at the fovea) | 228 | 10.68 | 51 | 0.077 | labelled vessels crossing the raphe 2.75 instead of 1.5; nearest labelled vessel 0.144 DFD from the fovea instead of 0.122 |
| `plexus.outer_early` 1 (late field open from the start) | 195 | 10.46 | 44 | 0.084 | the superior arcade vein passes 0.75 instead of 1.00 DFD from the axis at the fovea; vessels over 60 um come within 0.38 instead of 0.46 DFD of the fovea: arcades run through the upper macula |
| `plexus.supply_beta` 0 (front not limited by supply) | 212 | 10.51 | 47 | 0.080 | nothing else that stands out of the noise |
| `plexus.faz_radius` 0.35 mm | 235 | 10.62 | 48 | 0.080 | nearest vessel 0.40 mm from the fovea instead of 0.49; nearest labelled vessel 0.112 DFD instead of 0.122 |
| `plexus.faz_radius` 0.50 mm | 224 | 10.49 | 49 | 0.080 | 0.53 mm; 0.136 DFD |
| `plexus.h_macula` 0.13 mm | 229 | 10.52 | 49 | 0.078 | total demand 560 mm^2 instead of 570 |
| `plexus.h` 0.25 mm | 215 | 10.96 | 48 | 0.074 | 8,770 sites instead of 11,860; 3.8 s instead of 5.2 s of growth per eye; total demand 598 mm^2 instead of 570; daughters of a junction 75.8 degrees apart instead of 71.5; labelled vessels crossing the raphe 3.75 instead of 1.5 |
| `plexus.fibre_gain`, `collar_gain`, `foveal_gain` 0 (no template) | 228 | 10.49 | 50 | 0.080 | labelled vessels crossing the raphe 2.75 instead of 1.5; the directions of the vessels change (next table) |
| `plexus.disc_demand` 0 | 228 | 10.73 | 48 | 0.079 | total demand 562 mm^2 instead of 570 |
| `plexus.demand_fall` (30, 31) and `nasal_fall` (2.2, 4.6, 0) (uniform demand) | 232 | 10.64 | 50 | 0.079 | total demand 615 mm^2; 62,400 nodes and 3,462 mm of vessel instead of 60,800 and 3,399; veins over 78 um at the disc 6.25 instead of 4.25 |
| `geometry.twig` 22.0 um | 228 | 9.91 | 43 | 0.084 | unbranched runs 0.126 DFD instead of 0.115 |
| `geometry.twig` 25.0 um | 228 | 11.35 | 60 | 0.073 | unbranched runs 0.107 DFD |
| `geometry.q_min` 0.2 mm^2 | 228 | 10.64 | 50 | 0.078 | 35,100 nodes and 1,891 mm instead of 60,800 and 3,399; thinnest vessel 13 to 15 um; one geometry computation 0.33 s instead of 0.69 s; nothing that a label shows changes |
| `geometry.fork_open` 0 and `fork_open_main` 0 (forks not opened) | 228 | 10.60 | 49 | 0.078 | daughters of a junction 69.9 degrees apart instead of 71.5 (HRF 81.4); arc over chord of thin vessels 1.031 instead of 1.036 (HRF 1.028); the removal of crossings touches 12 nodes per eye instead of 20 |
| `geometry.couple_breath` 0 (constant gap) | 228 | 10.67 | 50 | 0.077 | no quantity of the scorecard responds; the removal of crossings touches 16 nodes per eye |
| `geometry.couple_spread` 1.3 | 228 | 10.69 | 50 | 0.078 | no quantity of the scorecard responds; the removal of crossings touches 30 nodes per eye |

What the template does to the directions of the vessels is not in the scorecard. In the same four
eyes, the mean angle between a vessel and the direction of the template there (45 degrees would be
no preference), for vessels of 23.5 um or more:

| Region | Default | That field off | No template |
|---|---|---|---|
| Nasal of the disc, within 55 degrees of the horizontal, from 0.5 mm outside its rim to 5 mm from its centre | 17.8 | 21.3 | 25.3 |
| The collar, 0.3 to 1.0 mm outside the rim of the disc | 17.4 | 23.3 | 27.1 |
| Round the fovea, 0.5 to 1.5 mm from it (vessels of 10 um or more) | 30.4 | 40.0 | 40.9 |
| 1.5 to 2.5 mm from it (vessels of 10 um or more) | 35.8 | 42.6 | 40.8 |

Four things in these tables deserve a remark.

- **The caliber traits are the largest lever on the drawings.** They do not touch the tree, and
  they spread the labelled centreline density of four eyes from 10.5 to 11.2 out to 9.2 to
  11.7 DFD per DFD^2, where the 15 real eyes have 9.43 ± 0.84.
- **Two rules leave hardly a mark here.** Without the lanes beside trunks (`pair_gain`) and
  without the limitation of the front by supply (`supply_beta`) the scorecard reads the same
  within the noise of four eyes, but for the count of vessels across the raphe without the lanes.
  The supply limitation was introduced in the expectation that feedback from supply to growth
  would thin out the trunks at the disc; it did not, and it is kept in a mild form. Both rules are
  part of the engine that the fourth panel judged, and neither was changed after that panel.
- **The twig anchor.** With the anchor at 22.0 um the two quantities of this kind that the
  default model misses by more than one tolerance (labelled centreline density and unbranched
  runs) come to within 0.6 and 0.9 tolerances of their targets in these four eyes. The default of
  23.5 um was chosen on drawings (5.2); the scorecard counts differently (it applies one
  threshold of 22.6 um to the network, without a drawing). Which of the two makes the better
  picture has not been judged, and a scorecard is not the judge of that
  ([validation.md](validation.md), section 5).
- **Resolution.** `h` cannot be changed alone without changing the demand of the macula.

## 7. The model as a Vivarium simulation

`model_spec.yaml` lists three components of `vivarium_eye_vessels.components`:

- **`vasculature.RetinalVasculature`** owns the growth state and the state table. It calls
  `plexus.init_state` at setup and `plexus.step` once per simulation time step.
- **`vasculature.VesselNetworkObserver`** writes the vessel network to files and, for the
  square fields that it is asked for, the network of each field in depth, with its capillary
  beds ([section 8](#8-outputs)).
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
`development_complete`, `developmental_day` and `elements()`, and, for the network of a
field, `layer_params` and `capillary_params`, the two dictionaries in force.

**Time.** One simulation step is one engine step, and the front advance per step is
`front_speed_mm_per_day` times `time.step_size`. The rules of the engine are calibrated for an
advance of 0.2 mm, the spacing of the tissue sites, which at 0.2 mm per day is a step of one
day: the step of the default specification. The engine is not invariant to the step. For the
default seed, development takes 204, 218, 233, 236 and 262 days at steps of 0.5, 0.75, 1, 1.5
and 2 days (for seed 11: 195, 200, 217, 219 and 246), and each is another eye. The front cannot
enter more than one site per step, so a step beyond the site spacing falls behind the clock; the
component warns about that at setup. The engine takes `max_steps` = 420 steps at most. At half
the step the default eye needs 408 of them, and the eyes that develop slowest are ended by the
limit before their remodelling has settled (seeds 202, 909 and 4242, in which all tissue had
been entered by then); the component warns when development is ended by `max_steps`. Several
rules count in steps (sweeps per step, the cycle of look-ahead levels, `max_steps`), so a much
smaller step is not a more accurate model either. Once development is complete the network no
longer changes, whatever the end time of the simulation.

**Geometry is computed at setup, then every 30 steps and when development is complete**, not
every step, because one computation on the grown network costs as much as about 35 engine steps
(0.8 s against 22 ms). For the default eye that is nine computations: steps 0, 30, ..., 210 and
233. While the eye develops, the `radius` column and the vessels in the viewer's window are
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
digits or more (220 with `snapshot_interval`, 216 with up to ten fields of
`capillary_fields` and 215 with eleven to a hundred) is refused at setup too, and not when
the eye has been grown. A geometry that fails before the first step ends the setup with its
own error.

**The fields of the capillary beds** (`vessel_network_observer.capillary_fields`) are one flat list
of numbers in threes: x and y of the centre of a field and its side, in mm. The list is empty in
the shipped specification, and then nothing of the beds is built. The shipped specification sets
`capillaries.side_trees` to 1, so a field that is added to its list has side trees and beds in
lines (12.15); without that entry, or with 0, its beds are grown. Setup refuses a list that is not
finite numbers in threes, a side that is not above 0 and a field that does not lie on the finely
meshed part of this eye (`capillaries.check_field`, 12.11), each with the entry and the number of
the field, and the sections `layers` and `capillaries` are checked whether or not a field is
listed. What is found only where a field is built is refused there, when the eye has been grown and
written, with the entry and the number of the field in the message: a halo too small for a field
beside the fovea (12.11) and parameters of the right form with which a rule of the beds says
nothing (a share of 1.5, a lattice without a pitch). What the plan of the eye refuses, before its
first field, comes with the entry alone: shares of the pathways that do not add up. An entry of
`layers` that stands at its default counts as not given, so none of the eight parameters of the
layers that belong to side trees (12.2) can be set back to that default beside `side_trees` 1; from
Python it can. The configuration does not show the eight: the section `layers` keeps its defaults,
and so does the file `model_specification.yaml` that Vivarium writes beside a run. The component
therefore writes into the log, when it is set up, which numbers the side trees put in force, and
the description of every field has all numbers of its layers. The fields are built once, when the
simulation ends, after the node table and the volume are written, and of a finished eye only: where
the simulation ends before development is complete, or `max_steps` ended it, the eye is written as
before, no field is written and a warning says why.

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

Each system is one tree with one root, where its central vessel surfaces on the disc. The root is
a row at every step, with the radius that its flow gives; until a vessel leaves it, it is a node
without a segment. In the 30 seeds of the evaluation a default eye has 60,300 to 62,200 nodes,
3,500 to 3,650 branch points, 3,530 to 3,670 terminals and 3,370 to 3,450 mm of vessel, half of it
arterial, and its lumen diameters run from 7.3 to 9.6 um at the thinnest to 146 to 224 um at the
widest, according to the caliber traits of the eye. Other eyes go a little beyond: among 187 more
(the seeds from 1 to 200 that are not among the thirty) there were 59,400 to 62,300 nodes, 3,385
to 3,707 branch points, 3,418 to 3,737 terminals, 3,338 to 3,459 mm of vessel and 139 to 228 um at
the widest.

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

**The network of a field** (`capillaries_seed<seed>_field<k>_nodes.parquet`, `_segments.parquet`,
`_layers.npz` and `.json` for the k-th field of `vessel_network_observer.capillary_fields`,
counted from 0; in Python `retina.capillaries.network(state, nodes, centre, side)` and
`retina.interchange.save`): the vessels of one square field of the finished eye in three
dimensions, in the exchange format of [section 12.4](#124-the-network-of-a-field-interchangepy).
The nodes have x, y and a depth below the inner limiting membrane; the segments are straight
pieces with a lumen, a kind (artery, vein, capillary), the label of a bed and a role; the third
file has the surfaces of the layers of the retina on a grid of 20 um, and the fourth the
description. The files hold the field and a margin of 0.4 mm on every side. Without side trees a
field of 3 mm at the fovea of the default eye has 137,688 nodes and 144,819 pieces, 129,211 of
them capillaries, in files of 8.9 MB together, and one of 6 mm 438,922 nodes and 461,553 pieces in
25.1 MB. With side trees the two fields of eye 12 have 120,575 nodes and 126,495 pieces in 7.5 MB
and 397,344 and 417,644 in 22.1 MB; its field of 3 mm has 111,427 and 116,496 without them. A
simulation writes a network without its blood: the columns `flow`, `speed` and `pressure` are NaN
(12.12). The network of a field is the same whichever other fields are listed with it, and the two
files of the eye are byte for byte those of a run without fields.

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

- **Depth in the eye itself.** The node table, the voxel volume and a dataset have one layer at
  z = 0: no intermediate or deep capillary plexus, no radial peripapillary capillaries, and no
  over and under at crossings (in real eyes the artery lies in front at 54 to 78 % of
  crossings; Weinberg et al. 1990, Duker and Brown 1989, Zhao et al. 1993, Feist et al. 1992).
  Depth is in the network of a field ([section 12](#12-depth-and-capillary-beds)): there a
  drawn vessel has the depth that the layer model gives a vessel of its caliber, the artery or
  the vein passes under the other at a crossing, and four capillary beds lie at their depths.
  The retina is flat in both: the curvature of the globe is ignored, a depth is counted from
  an inner limiting membrane that is a plane, and the nerve head has no relief (12.2).
- **Capillaries in the eye itself.** Channels below `q_min` exist in the growth state (the
  viewer shows them as a faint mesh) but are not vessels of the output, and they are a mesh of
  tissue sites 0.1 to 0.2 mm apart, not a capillary bed at its real scale. The capillary beds
  are built afterwards and field by field (section 12), on the finely meshed part of the
  retina, and not for an eye as a whole. They do not develop: they are laid on the finished
  eye by rules of their own, and the eye is not remodelled by them. The masks of
  `vessel_dataset` hold no capillary, and no command writes the networks of a whole eye. What the
  beds themselves do not have is in 12.14 and at the end of 12.15: a bed of the nerve fibre
  layer in sheets, a region without the capillaries of one bed, and the differences from real
  beds that section 10 lists.
- **Blood.** In the eye "flow" is tissue supplied, and calibers follow from it by anchors, not
  by haemodynamics; there is no oxygen. The network of a field can be given flows in mm^3 per
  second, speeds and pressures in mmHg (12.12), by a solve that forces the demand of the
  tissue through every arterial root. That flow is conserved and uneven, the pressure that it
  needs at single roots is one that no eye has, and no vessel, lumen or label follows from
  it. A flow that is even, a rule for how the red cells divide where a vessel forks, walls
  that give and anything that depends on time are not modelled.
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
  does not vary the demand of the retina as a whole (an eye has 3,340 to 3,460 mm of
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
  dataset ([section 8](#8-outputs)) are the network at the resolution of a field of view, clean and
  binary: they are no image of an angiography or of any other device. The network of a field with
  its capillary beds is geometry as well. A model of an OCT angiography instrument, which is under
  construction, pictures such a network ([section
  13](#13-the-octa-instrument-as-far-as-it-is-built)). One of its eight presets was set, together
  with the side trees and the lines of 12.15, so that its pictures come near to published ones;
  what that gave, by measures and by readers that are AI vision models, is in
  [validation.md](validation.md), section 7.9, and what its pictures have beside the scans of a
  public set in section 7.10 there. Another one was fitted on the medians of those scans and then
  on 73 of the scans themselves (sections 7.11 and 7.12 there), and not held against others. No
  human grader has seen a picture in a blind test.
- **A calibrated clock.** See section 3.

## 10. Known differences from real eyes

Stated here so that a user of the output knows what not to rely on. The evidence is in
[validation.md](validation.md): the scorecards in its section 3, the blind panels in its section
4. The judges of the panels were AI vision models, not ophthalmologists or trained graders; no
   human has graded these images (validation.md, section 4.2). In the fourth panel 23 of 24
   ratings of drawings of this model said "simulated". That panel saw an earlier state of the
   engine: its calibers differed more from eye to eye (5.2), its template round the fovea did
   not lean, and its watersheds lay twice as far apart (4.2, 4.6). No panel has judged the eyes
   as they are now; drawings of their macula were read once, beside those of a step between
   (validation.md, section 4.9). Items
   1 to 6 are what the judges of that panel named, most damaging first, item 3 with what the readers
   of those drawings, AI vision models as well, named; items 7 and 10 come from
   the scorecards and items 8 and 9 from counts on the node tables. Item 11 was named by no
   judge and puts no quantity of a scorecard outside its tolerance or its range: it was read on
   the node tables and on the labels of the real eyes, across a line that the scorecard does not
   have (validation.md, section 3.6).

1. **The optic disc.** All trunks of a system meet in one point as straight spokes, a star of
   14 to 20 rays on a drawing, or two of them leave it as one smooth bar. Real discs show a
   hollow cup beside an irregular knot of overlapping trunks, and hair-fine twigs round the
   rim. On drawings the cup of the model holds twice the label of a real cup, and too few thin
   vessels cross the rim of the disc (4.9).
2. **A link between the superior and the inferior system.** Temporal to the fovea a drawing can
   show a vessel that runs on from the superior into the inferior half, thinnest mid-way, with
   thin closed meshes beside it; in colour the path changes from red to blue. In the node table
   the two systems are never connected, so what is drawn is the end of an arteriole and the end
   of a venule that meet or overlap in the band between the two watershed lines of 4.6. In real
   eyes the tips of superior and inferior twigs interdigitate and do not join. The two lines lie
   half as far apart now as when the panel saw it: 2.0 labelled vessels cross the raphe in the
   mean of 30 eyes where 3.9 did, and 2.4 do in real labels. Nobody has judged whether the link
   still shows.
3. **The macula.** The judges of the panel named a sunburst of forked twigs and long straight ones
   round a round free zone. The readers of drawings of the macula wrote that nearly every twig
   ends in a fork of two equal prongs, and that vessels keep their width and then break into
   threads; by a count there are as many forks and free ends for their area as in real drawings.
   Real eyes show horizontal macular arterioles crossed at right angles by venules, combs of short
   parallel twigs that face a horizontally elongated free band, and a fan of twigs between disc
   and macula. Vessels wider than 60 um stay further from the fovea than in real eyes (0.44
   against 0.35 DFD; 0.47 over 30 seeds), those wider than 50 um make up a fifth of the drawn
   length about the macula where they make up a third, and the free middle is larger
   (validation.md, section 4.9). Since the template round the fovea leans (4.2) the vessels above
   and below it sweep in from the side of the disc, as those of real eyes do, by about as much as
   far as 2.2 mm from it and by less beyond (41 degrees for 51 at 2.2 to 3 mm). On the side of the
   disc they run more straight towards it than real ones between 1 and 2.2 mm (in the thirty eyes
   of 4.2, with a as there, the mean of cos 2a is 0.58 and 0.48 for 0.46 and 0.23 in the labels).
4. **Strokes.** On a drawing the vessels read as strokes of a few constant widths, with clean
   junctions, long unbranched stretches and trunks that kink at junctions. Width is constant
   between branch points and steps at each. Real labels do the same in the mean, but their
   width also varies slowly along a branch, by about 2 % against 0.8 % in drawings of the model
   (validation.md, section 4.7). Part of what the judges saw is the vessel model's and part the
   model of the labeller's.
5. **Eyes too sparse or too heavy.** The caliber trait moves many twigs across the caliber at
   which a labeller stops (5.2). The eyes of the fourth panel had a wider spread of it
   (`eye_caliber_sd` 0.07): two of the eight were the sparsest tiles of the panel, and drawings of
   30 eyes covered 8.2 to 14.1 % of the field, 7 of them outside the 8.9 to 12.2 % of the 15 real
   masks. The spread was then calibrated (0.055) so that the vessel area differs between drawings
   as it does between real masks. That makes such drawings rarer and does not remove them.
   Drawings of the 30 eyes of now cover 8.6 to 13.5 %, with 5 outside the real range. Of the
   drawings of many eyes by all 15 labellers, 14 % lie outside it (3 to 6 % below and 8 to 10 %
   above), which is the share of the real eyes that lie outside the range of the other 14 (2 of
   15). But an eye from the thin end of the trait, drawn by a labeller with a high threshold, is
   still sparser than any real mask and bare in its macula: the two sparse eyes of the panel,
   drawn again with that spread, covered 8.5 and 8.2 % of the field. And the arteriolar trunks of
   the eyes now differ less than real ones do, about two thirds as much, and the venular trunks
   0.8 times as much or more (5.2).
6. **Couples.** Next to the disc an artery and a vein are still drawn as rails in some eyes, or
   exactly on top of each other.
7. **Junctions.** Daughters are 72 degrees apart against 81 in real labels; side branches of
   trunks are too small (smaller over larger daughter 0.27 against 0.43 for parents over 78 um);
   the junction exponents are 2.78 (veins) and 3.2 (arteries) against 2.0 and 2.65; vessels
   branch too often (unbranched runs of 0.113 against 0.138 DFD). All of this is alike in every
   eye: what is read at junctions varies a tenth to two thirds as much as between real eyes,
   because the model has one caliber law and one rule for forks.
8. **Corners in wide vessels.** Where the removal of crossings sends nodes back to the plexus
   (5.7), a wide vessel can keep sharp corners: between two branches a turn of more than 60
   degrees from one segment to the next, in a vessel of 40 um or more outside the nerve head,
   occurs in 3 of 30 eyes. Where a branch leaves, the wider of the two that go on turns by so much
   about twice in an eye in the mean, with that removal or without it.
9. **An artery and a vein in one plexus edge.** The two systems keep out of each other's edges
   from the caliber of the thinnest vessel that a photograph shows; thinner vessels of the
   table do not. Outside the nerve head 600 to 720 plexus edges of an eye, 13 to 14 % of its
   vessel length between sites, hold a vessel of each system, drawn 24 to 35 um apart in the
   median, and in a few dozen of them one of the two is wide enough to be seen; on the nerve
   head 10 to 37 more hold a vessel of each system, in some of them a trunk with a thin
   channel of the other system (4.6). About one eye in a hundred also keeps an artery and a
   vein, both wide enough to be seen, in one edge of its nerve head (4.7).
10. **Wide vessels are smoother than real labels** at the 0.1 mm scale (arc over chord 1.004
    against 1.011). Part of the difference is the sideways wander of a hand-drawn stroke in the
    real labels, which is not a property of a vessel.
11. **Thin trunks nasal of the disc.** As many labelled vessels run to the nasal side as in a real
    eye, but they are nearly alike in caliber where about three of a real eye's are trunks. Across
    a line 0.3 DFD nasal of the disc centre, at right angles to the disc-fovea axis and within
    0.65 DFD of it, the widest artery is 72 ± 6 um in the node tables of the 30 eyes of the
    evaluation against 96 ± 12 um in the labels of the 15 real eyes, the widest vein 85 ± 9 um
    against 113 ± 16 um, and 1.0 vessels are wider than 83 um against 3.0; on other lines there
    the widest artery and vein are a fifth to a quarter thinner than real ones. The model of the
    labeller does not make the difference, and no scorecard shows it: `layout_correlation` is
    inside the real range although the map of wide vessels behind it holds, on drawings of the
    eyes of before (4.2), 0.28 of the real density there. In the model these trunks widen with the
    demand of the peripheral retina, and its retina is a disc of 804 mm^2 where a real one has
    1,204 ± 184 mm^2 (Panda-Jonas et al. 1994): with that area, and the trunks at the disc held at
    their calibers, those eyes have 81 and 93 um, a third and a quarter of the way. What gathers
    the nasal flow of a real eye into trunks was not found (validation.md, section 3.6).

Taken over the thirty seeds of the evaluation, the mean of every one of the 31 image statistics
lies inside the range of the 15 real eyes; over the eight seeds of the report (101 to 108),
which are among them, one lies just outside, the junctions per length (4.37 against 4.30 in the
real eye with most; validation.md, section 3.6). A single simulated eye lies outside the real
range in 6.2 of the 31 statistics with the eight seeds, which are a wide draw of the caliber
trait, and in 4.3 over the thirty; a real eye held out of the other 14 does in 3.7. The tissue
is covered a little less evenly than in real eyes (void heterogeneity 2.94 against 2.80 ± 0.12,
outside the real range in 8 of 30 eyes).

### The capillary beds of a field

A field is built with beds that are grown or, where `side_trees` is 1, with side trees and beds
in lines (12.15), and what is known of the two rests on different things.

**With side trees and lines** few of the quantities of [validation.md](validation.md), section 3.9,
were read on a network, and on two eyes only (12.15). Their numbers were chosen in two turns, both
times against pictures of 3 mm at the fovea: first beside published ones, five of the superficial
and four of the deep slab, together with the preset `plex_3mm_matched` (section 7.9 there), and
then forty-one of them anew beside 73 scans of one device as it saves them (section 7.12 there). In
the test that counts eight readers a slab, AI vision models, saw scans of twelve eyes that nobody
had looked at, as `octa_dataset` wrote them under `plex_3mm_export`, among saved ones, and did not
know which was which. *Neither slab passes.* Of the deep slab they called 25 of 48 scans of the
model real and 29 of 48 saved ones. But all 25 calls came from the five readers who were shown a
scan with the trace of a blink, which they took for the mark of a real one; the three others had
every picture right. Without a blink, on twelve other eyes, sixteen readers called none of 64 deep
scans of the model real and all of 64 saved ones. That was the package until 31 December 2026.
Since then every eye has a deep bed with numbers of its own, and 39 numbers of the camera were set
anew: of such deep scans of the same eyes sixteen new readers called 12 of 64 real, and 59 of 64
saved ones. Of the superficial slab the first eight called 47 of 48
of the model real and 13 of 48
saved ones: all eight leaned the wrong way, and four of them held every scan of the model for more
real than every saved one. On one question the superficial slab stands where the saved scans do:
whether its finest vessels look like a spider's web or like tiny arteries and veins, which other
readers marked. The last tests under `plex_3mm_matched`, beside the four published pictures, were
made between the two turns: there 20 of 32 superficial scans of the model were called real and 17
of 32 published pictures, and of the deep slab 9 and 24 of 32 (section 7.9 there).

What readers name against a deep picture of the model is, first, six to twelve places where vessels
gather, all alike and at even distances, with spokes from all sides that meet in one point, where
saved scans have fewer and unequal ones, often one-sided, at which three to six curved arms join a
short trunk one after another. Then short kinked pieces of one brightness, where a line of a saved
scan can be followed farther; one density, sharpness and brightness from corner to corner; no soft
grey bands under the wide vessels of the superficial slab; and a dark middle that is large and, for
some, always a long oval. Against a superficial picture they name a joined net, where saved scans
show separate short dashes, evenly bright and dense up to the walls of the vessels; one thin closed
rim about the dark middle, where theirs is open and frayed; wide vessels that are notched from row
to row; dark seams beside these; and that no wide, smooth, grey vessel crosses the border of the
picture. Any place away from the fovea nobody has looked at. The intermediate bed holds two thirds
of the length of vessel that the layer model asks for (12.2) and the deep bed half as much again as
is asked, which was chosen for the pictures (12.15).

**With a grown bed** what stands in the list below comes from measurements on networks, each
read by itself ([validation.md](validation.md), section 3.9, which has every row). "Eight eyes"
are the 3 mm fields at the fovea of the eyes that the seeds 2001 to 2008 gave before the template
round the fovea leaned (4.2), built without side trees: a mean and
its standard deviation between the eyes. "With every row drawn" is the same eye under the other
rule for what a network draws of the node table (12.6). A number "of the prototype" was measured
with the generator outside the package on which the pattern was set (12.13), and is named with
its eyes. Pictures of these beds were measured beside real ones once, with nothing fitted
(section 7.8 there); a row of that is of the network and of the instrument together. What the
items 6, 7, 11 and 13 say of depth, of the bed of the nerve fibre layer, of junctions and of the
layers near the fovea is of rules that the two kinds of field share.

1. **Too few labelled vessels.** The default rule keeps of the node table what a fundus
   photograph shows and lets the thinner vessels end in short stems (12.6). That leaves less
   than graders label on angiograms: 2.71 ± 0.36 mm of labelled vessel per mm^2 in the eight
   eyes, where the graders of ROSE-O drew 4.4 (vessels drawn three pixels wide or wider), and
   7.6 ± 4.0 crossings of a labelled artery and a labelled vein, where 17.2 ± 8.4 are marked
   on those images and 10 to 28 are tolerated (5 of the 8 eyes lie outside; Ma et al. 2021,
   Hao et al. 2022). With every row drawn the same eyes have 3.97 mm per mm^2 and 20.2
   crossings, and with them the long straight vessels of 15 to 23.5 um that pictures of real
   maculae do not show. The rule was chosen on pictures, by a comparison on six eyes of the
   prototype (seeds 6001 to 6004, 6103 and 6104), which measured 2.79 mm per mm^2 and
   6.5 ± 3.2 crossings and declared both a miss. No cut by caliber on these trees has both:
   what is short is the eye, a few long, crooked side branches of 15 to 25 um, which the
   growth engine would have to give.
2. **Too few pathways.** A stem stands for a small tree of twigs of the node table, so fewer
   vessels tie the trees to the beds: 5.96 ± 0.95 feeding and 6.31 ± 1.09 draining pathways
   per mm^2 where the target has 9 to 11.6 and 10 to 11 and tolerates 7 to 13 (6.63 and 6.93
   with every row drawn; 6.1 and 6.0 in the six eyes of the prototype). With stems an
   arterial pathway meets the intermediate bed first in 36.5 ± 7.9 % of the cases where 21 %
   is the target and 14 to 28 tolerated (24.6 % with every row drawn), and the deep bed has
   2.84 ± 0.52 collecting venules per mm^2 where 3 to 5 are tolerated (3.86).
3. **Trunks to the fovea.** Straight vessels ran to the fovea at about twice the number of
   real pictures on circles of 1.0 and 1.2 mm about it (the six eyes of the prototype, read
   on pictures). They were vessels of the node table, kept by any rule that keeps what a fundus
   photograph shows, and followed a template that pointed at the fovea; it leans now (4.2), and
   they have not been counted again. In the same comparison the brightest
   lines of a picture were fewer than in real pictures of one device, and the end of a stem
   reads as blunt where half of its blood has gone down. The last two are read on pictures
   that an instrument model outside the package made, at its start values; they were made
   before the package held the instrument of section 13, and have not been made again with
   it.
4. **The mesh is less closed than a mesh, and has slivers.** In a window of 1 mm at 2 mm
   nasal (4 mm fields of the eight eyes) the share of the window that lies inside closed
   loops is 0.60 ± 0.13 of what a closed mesh of that loop size gives in the superficial bed,
   0.79 in the intermediate and 0.76 in the deep, where 0.85 is asked for, and the bed of the
   nerve fibre layer, long parallel capillaries, encloses next to nothing (0.012 where 0.60
   is asked). The vessels with the label of the superficial bed, the drawn ones among them,
   enclose 27 ± 8 loops under 100 um^2 per mm^2, those of the intermediate bed 8.6 and those
   of the deep bed 10.1, where a bed has none. The deep bed is longer there than measured:
   25.1 ± 1.9 mm per mm^2 where 21.7 within 12 % is the target.
5. **Lumens run through each other.** Nothing in a build moves a vessel out of the lumen of
   another. Vessels that are not drawn pass through the lumen of a drawn vessel at 4.2 ± 1.8
   places per mm^2 and lie inside one over 0.097 mm per mm^2 (10.7 and 0.19 with every row
   drawn). In a 3 mm field a vessel of the superficial and one of the intermediate bed run
   through each other at 6.0 ± 3.0 places, and a vessel of a bed and a vessel between beds at
   9, 34 and 23 places for the three beds. The radial capillaries of the nerve fibre layer
   run through other lumens and through drawn vessels as a rule (12.10).
6. **Depth.** On the nerve head 2.9 % of the length of the bed of the nerve fibre layer lies
   below that layer (5.3 % with every row drawn; two eyes, 4.5 mm fields), where at most 1 %
   is asked. Away from the fovea a wide drawn vessel reaches below the inner retina: none in
   the 3 mm fields at the fovea, 2.4 mm of drawn vessel in the 6 mm field of one eye and none
   in that of the other, 2.8 and 0.5 mm in the fields on the nerve head and 9.9 and 5.6 mm in
   3 mm fields at (-4.24, 4.24), where the retina is thin (seeds 2001 and 2002). One such
   vessel reaches below the pigment epithelium of the layer model: in the field of 3 mm about
   (-3.96, 4.33) mm of eye 2001 the lower wall of a drawn artery of 94 um, where it passes
   under a vein near (-4.15, 3.99) mm, lies up to 3.55 um below the surface `z_rpe` and above
   `z_bm`, in 94 voxels of the truth in depth of that field (13.12), 0.026 % of its voxels with
   lumen. That was counted in one run of `octa_dataset` on eight scenes of the eyes 2001 to
   2008, on one machine (13.7 says which scenes, and that they are other networks
   since), in which the seven other scenes, and 24 other fields of those eyes that were
   drawn, have no lumen there: a limit that is known, counted in the row of a scene and not
   mended. On the nerve head, which has no relief (12.2), the vessels are tubes as
   anywhere else and lie through each other: in fields of 3 mm on the nerve heads of the same
   eight eyes 1.3 to 5.6 % of the voxels with lumen name an artery and a vein (in the one of
   eye 2003 the two share 1.7 % of the lumen of its arteries and veins, in 9,851 voxels of
   which 9,813 lie within the disc, where the seven scenes away from the nerve head have 0.01
   to 0.05 %), the lumens reach 433 to 510 um below the inner limiting membrane, and 2 to 11 of
   the 12 to 27 crossings that such a field lists show the other order than the eye planned,
   every one of them on the disc. That is known, counted and not mended as well: the package
   has no model of the nerve head in depth, and a label about the disc is not the truth of an
   eye there. In every one of the eight eyes about 0.3 % of the length of the intermediate bed
   at 1.5 mm and more from the fovea has its lumen partly outside the thickness in which the
   bed belongs.
7. **The bed of the nerve fibre layer is a first rule** (12.10): parallel lines that stripe
   a superficial slab, 56 to 59 um apart across the fibres on circles 0.25 to 1.0 mm beyond
   the disc in the mean of two eyes, where 30 to 42 um are measured. On the nerve head 24 and
   27 of the 181 and 182 terminals of a 4.5 mm field have no vessel at them (20 of 170 and of
   177 with every row drawn), where the fields at the fovea have none: a terminal with no
   node of a bed within 0.08 mm stays bare.
8. **The avascular zone.** In the eight eyes the long axis of the zone varies less in its
   direction than in real eyes (an interquartile range of 32 degrees where 40 to 56 are
   tolerated), and its outline is smoother (perimeter over that of a circle 1.08 ± 0.03
   where 1.10 to 1.22). The terminal ring is one closed chain in every one of them, and
   37 ± 43 further pieces carry its role without lying on the chain: grown capillaries of
   the superficial bed that are the innermost in their direction (12.8).
9. **Between eyes** the superficial bed varies more than in living eyes: the standard
   deviation over the mean of its length in the ring 0.5 to 1.4 mm about the fovea is 0.17
   in the eight eyes (0.20 with every row drawn; 0.10 in the networks that the prototype made
   of its eyes 6001 to 6008) where 0.10 was measured in 16 living eyes.
10. **The flow is that of a treatment, not of an eye** (12.12). Where it is solved, the
    demand of the tissue is forced through every arterial root, whatever its vessels can
    carry. The speed then varies more than measured (standard deviation over mean 1.35,
    1.20 and 1.13 in the three beds where at most 0.90, 0.90 and 0.95 are tolerated), and
    14.2, 11.4 and 11.5 % of the capillary length run slower than a tenth of the mean where
    at most 6 % is tolerated; both read alike under the two rules and on the networks that
    the prototype made. With stems the deep bed runs faster than the two above it (1.27 ± 0.11
    of their speed where 0.7 was measured; 0.74 with every row drawn). At the arterial roots
    the solve needs 85 ± 11 mmHg in the mean by inflow where the tree has 51 ± 2, and
    151 ± 35 mmHg at its highest root (558 ± 290 with every row drawn). No picture, label
    or dataset is to be made with these speeds and pressures.
11. **Junctions nanometres apart.** The growth of a bed leaves pairs of junctions that lie
    nanometres from each other, which are not merged: the shortest piece of the 3 mm field at the
    fovea of the default eye of before (4.2) is 60 nm long, and that of its 6 mm field 5 nm. The
    flow of such a piece is the last digits of two pressures (12.12).
12. **What two fields share.** A field is built with a halo of 1.5 mm so that it holds what
    a larger field holds there. That the halo is wide enough is measured, not proven: built
    with a halo of 0.6 mm instead, the 4 mm field of eye 2001 differs in pieces of the bed
    of the nerve fibre layer as far as 1.08 mm from the edge of that smaller box, and the
    grown beds of the fields that were measured as far as 0.82 mm (12.11). The fields that
    were built with a halo of 2.0 mm save what the default saves. An eye or a field that
    was not measured can reach farther, and then two fields of it differ near their edges
    without a word. One rule has a reach by construction: a seed candidate keeps others
    away as far as 0.5 mm at the most (`greatest_gap`), since a field of another eye was
    found to save other vessels millimetres inside it according to its halo, where its
    intermediate bed fades (12.11). Where that gap is held, more seeds stand than the
    tissue asks for, at the most 1.59 times as many: a few seeds of an eye, where its
    intermediate bed thins out, from about 4 mm from the fovea outward, and in five of the
    ten eyes 2001 to 2008 and of the tests also 1 to 6 seeds of the superficial bed, the
    nearest 12.0 mm from a fovea (12.11).
13. **The layers near the fovea.** This item is read on the layer model itself and on no
    network: means over the eyes of the seeds 0 to 999, which were not grown. 12.2 ("Near
    the fovea") has the sources and what agrees with measured eyes, the whole retina of
    young white adults from the centre point to the outer ring, the rings in their means
    (their sectors differ by more, which is said there). What does not agree in the parts of
    the retina follows.
    *The split of the central sector*: within 0.5 mm of the fovea the model has 82.0 um of
    inner and 198.3 um of outer retina, where seven groups have 72.9 to 99.3 um and 174.6 to
    183.4 um by the map of the device of the source (each made of the printed means of the
    layers of a group: the three age groups of Najeeb et al. 2022 and, of the same eyes, its
    men and its women; a Chinese cohort, Wang et al. 2020; a white Spanish one, Nieves-Moreno
    et al. 2018). The outer retina of the model is 15 to 24 um thicker than every one of
    them, and where its whole retina agrees with white eyes, two differences cancel: against
    the white cohort its inner retina is 17.3 um thinner and its outer retina 17.5 um
    thicker. *The nuclear layer at the centre*: from the outer plexiform layer to the
    external limiting membrane the model has 131 um at the centre point, where the three
    groups of the per-subject file of Ctori and Huntjens (2017) have 96 to 106 um (computed
    from that file, not printed), and 109 um in the central sector, where the seven groups
    have 84.5 to 93.4 um (printed). *The level of the outer retina farther out*: at 1.09 mm
    on the nasal meridian the outer retina of the model has 153.5 um, 4.7 um less than the
    group of that file that has least and 9.0 um less than its white group (158.2 to
    162.5 um in the three groups: computed from the file as the whole retina less its five
    inner layers, with 0.288 mm taken for a degree and the nasal side assumed). *The spread
    between eyes*: the outer retina of the model differs too little from eye to eye. At
    0.52 mm on the nasal meridian its standard deviation over the thousand eyes is 4.55 um,
    where the white group of the file has 12.43 um (computed likewise; the spread of a group
    holds the error of its readings as well). None of this is mended. The beds do not read
    the outer retina; a slab that is cut at a distance from the surface of the pigment
    epithelium does (13.2).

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
| `wiring.eye_plan`, the plan of the default eye for its capillary beds | 0.9 to 1.1 s |
| `capillaries.network` without side trees, the field of 3 mm at the fovea of the default eye with the plan given, with or without its blood | 10 to 13 s, by how busy the machine is |
| The same for 6 mm at the fovea | 24 to 30 s |
| The plan of an eye with side trees (eleven eyes) | 4 to 9 s; 14 s at a load of 5 to 6 |
| The first field with side trees of an eye, 3 mm at the fovea, in which the trees of the eye are grown, with the plan given (eye 12); another on the same plan | 91 s, 0.90 GB; 75 s, at a load of 1 |
| The first such field of 6 mm at the fovea (eye 12) | 169 s, 1.50 GB, at a load of 1 |
| `simulate run` of the default specification with one field of 3 mm at the fovea listed and `side_trees` 0, the viewer drawing to memory | 35 s, where the run without the field took 21 s; 0.65 GB at its peak, where it held 0.41 GB |
| The same run with one field of 6 mm at the fovea; with one of 12 mm | 50 s and 0.92 GB; 83 s and 1.61 GB |
| The run for eye 12 on a busier machine (a load of 8 to 10): without a field; with that of 3 mm and side trees, as the specification has them, while the two deeper beds were grown; with it and `side_trees` 0 | 49 s and 0.38 GB; 166 s and 0.74 GB; 67 s and 0.54 GB |

Where a default run goes: building the eye 0.65 s, 233 engine steps 5.2 s, nine geometry
computations about 30 % of the run, the viewer's 117 pictures 3.6 to 4.0 s. With
`geometry_interval` 1 the same run takes 100 to 120 s. A run writes a 2.3 MB parquet file and a
7 kB description.

A coarser plexus is faster: with `h` 0.4, `h_macula` 0.3 and `h_coarse` 1.0 an eye has 3,300 to
3,600 sites and takes 2.3 s, which is what the tests use. It is another eye, not a preview of
the default one.

A field of the capillary beds costs about as much as the eye that it is built on, and several
times that with side trees: 12.11 has the seconds and the memory of fields of several sizes, each
in a process of its own.

The validation commands: `vnv_contact_sheet` 42 to 53 s, `vnv_growth_gif` about a minute,
`vnv_report` with eight seeds a minute and a half and with `--seeds thirty` five and a half
minutes, `vnv_capillary_report` with eight eyes and the far fields of two of them 75 minutes. The
test suite (6,515 tests) takes about an hour, run as the three processes that the README names, one
after the other on four cores that other jobs share. In one run on 30 December the first, of the
2,720 tests of the OCTA instrument and its measures, took 27 minutes, six of them for the test that
writes the scene of a grown eye at the largest pattern of a data set (13.11), the second, of the
449 of the rest of the validation, 6 minutes, and the third, of the 3,346 others, 30 minutes. The
third ran beside the first. No data was cached in that run, and 143 tests were skipped; with the
data of every test cached the first of the three took 38 minutes in one run. Where the machine is
less busy it is faster. What a scene, a scan, its labels and the truth in depth of a scene cost in
the OCTA instrument is in [section 13.11](#1311-what-a-scene-a-scan-and-its-labels-cost).

## 12. Depth and capillary beds

The eye of sections 1 to 11 is one layer of arterioles and venules. On a finished eye the
package builds the capillary beds of a square field and gives every vessel of the field its
depth. The result is a **network**: the arterioles and venules that the field draws of the node
table, each at its depth, four capillary beds between them (of the nerve fibre layer,
superficial, intermediate and deep) and the vessels that tie the beds to each other and to the
trees, all cut into straight pieces.

    from vivarium_eye_vessels.retina import capillaries, interchange, network, plexus

    state = plexus.run(seed)                              # the eye
    table = network.vessel_network(state, seed)           # its node table
    nodes, segments, meta, layer_grid = capillaries.network(state, table, (0.0, 0.0), 3.0)
    interchange.save("networks/eye_fovea", nodes, segments, meta, layer_grid)

A field is built in four ways: with `capillaries.network` from Python; by a simulation, for the
fields that its model specification lists ([section 7](#7-the-model-as-a-vivarium-simulation); the
shipped specification lists none); by the command `vnv_capillary_report`, which builds fields of
several eyes and measures them ([validation.md](validation.md), section 3.9); and by the command
`octa_dataset`, which builds the field of every scene for which it is given no network and scans
it with the OCTA instrument of [section 13](#13-the-octa-instrument-as-far-as-it-is-built) (13.8).
The instrument takes its networks in the exchange format of `interchange.py` (12.4), whoever made
them. Seventeen modules of `retina/` make a field. They stand on each other in the order of this
table, and none imports one that stands on it, which a test reads from their syntax trees:

| Module | What it gives |
|---|---|
| `retina/doors.py` | what the numbers of a rule may be, one by one, and how one is refused: the door of the rules of `side_trees.py`, `crowns.py`, `drains.py`, `downhill.py` and `lines.py` |
| `retina/tissue.py` | random numbers that belong to a place in the tissue of an eye and come from no generator (12.1) |
| `retina/layers.py` | the layers of the retina of an eye in depth, the avascular zone of its capillaries, for each of four capillary beds where it is, how much of it is asked for and how deep it lies, and the depth of a drawn vessel (12.2) |
| `retina/hemo.py` | the viscosity of blood in a small vessel, the conductance of a vessel and the pressures of a network (12.3) |
| `retina/interchange.py` | the files of a network: the three-dimensional vessels of one field of one eye (12.4) |
| `retina/bed_params.py` | the 455 parameters of the beds (12.5) |
| `retina/beds.py` | the growth of one capillary bed in a plane, from what it is told of the tissue (12.8) |
| `retina/side_trees.py` | side trees of drawn vessels, small arterioles and venules that are grown once for an eye, for fields with `side_trees` 1 (12.15) |
| `retina/crowns.py` | the small venule trees at the feet of the collecting venules, by which the deep bed of such a field drains (12.15) |
| `retina/drains.py` | how much of a bed drains through each of its pieces, and by how much a piece is wider for that: the deep bed of such a field (12.15) |
| `retina/downhill.py` | the ways on which a bed drains to the crowns at its feet, joining each other as small streams do: the lines of the deep bed of such a field (12.15) |
| `retina/lines.py` | a capillary bed in lines, fine vessels at an even distance from each other: the superficial, the intermediate and the deep bed of such a field (12.15) |
| `retina/wiring.py` | the plan of an eye: what a network draws of the node table, where a tree ends in the beds, which beds such an end feeds or drains and how much blood passes there (12.6) |
| `retina/fields.py` | what the beds read of an eye in one box: its drawn vessels in depth with their crossings and sleeves, the length that is asked of a bed, its axis and what it may not enter (12.7) |
| `retina/nerve_fibre.py` | the capillary bed of the nerve fibre layer, behind the interface through which it is exchanged (12.10) |
| `retina/places.py` | where the pathways of an eye meet its beds in a field, the removal of what lies on no way from an artery to a vein, and the ties of bare terminals (12.9) |
| `retina/capillaries.py` | one field: the order in which it is built, its network and, where it is asked for, its blood (12.11, 12.12) |

`vnv/capillary_anatomy.py` measures a network: 72 quantities, each with the value that it has
in real eyes or that any network must have, 24 with the source of that value; and
`vnv/capillary_report.py` builds fields and reads them row by row
([validation.md](validation.md), section 3.9).

**The pattern of a grown bed is the prototype's.** The rules by which the beds are grown were
arrived at and measured with a generator outside the package, which the tests call the prototype.
The
package holds those rules, and it is held to them: with the prototype's random numbers fed in,
it builds the prototype's networks of three eyes piece for piece (12.13). A change to a rule
of the beds is therefore a change of the pattern, and is made as one. Where a number below
was measured with the prototype and not with the package, it says so and names the eyes.

**Nothing of this changes an eye.** With the beds the growth engine got two functions,
`plexus.eye_anatomy` (section 2) and `plexus.site_demand` (4.2), and the seed that a growth
state holds, `state["seed"]`, became part of what code outside the engine may rely on. No module
of the beds makes a random generator or advances one (12.1; tests read their syntax trees), and
`plexus`, `geometry`, `network` and `dataset` import none of them. So the eye of a seed does not
hang on the beds: a growth state and its node table are read by a build and not changed, and a
run of the shipped specification writes the same two result files whatever fields it builds and
whatever is done to the beds.

**On which eyes the numbers of this section stand.** On 27 December 2026 the template of the
growth engine began to lean round the fovea (4.2), and with it every seed became another eye. No
rule of a grown bed was changed with it. So the numbers of 12.2, 12.7 to 12.10, 12.13 and 12.14
that are of one eye or of several stand on the eyes that their seeds gave before, which the
engine still grows with its earlier numbers (4.2), and so do those of 12.11 and 12.12, all where
nothing else is said. On the eyes as they are now were measured: the numbers of the default eye
(12.6, 12.9 to 12.12), those of the map and of the ironing (12.6), and everything of fields with
side trees (12.11, 12.12 and 12.15), where nothing else is said.

**How far a bed is determined.** The bed of a seed is the same on one machine and numerical
library, in every field and every process. Between machines it can differ, and by how much depends
on what the other machine is handed. Handed the node table of the eye, it builds beds that differ
in a few nodes of ten thousand: growth turns the last digit of a noise, of a depth or of a length
that is asked for into another course of a few capillaries, and numerical libraries differ in last
digits. Where the other machine grows the eye itself, its node table can have a node more or
fewer, because the geometry computes some functions with other instructions there (section 8), and
the beds about such a node are other beds: a few nodes of a thousand have no partner then, each
within some hundredths of a millimetre of one (12.13 has what was measured in both cases). Side
trees, crowns and lines can differ in more, in whole branches (12.15). The documents promise
nothing more. "In every field" holds as far as the tissue that is built about a field reaches,
which is measured and not proven, but for the seeds of a bed (12.11).

A simulation makes numpy raise where it otherwise warns or says nothing: Vivarium sets that
for the whole process when it is imported, also for an exponential that is too small for a
number, which the closed forms of this section mean as zero. The modules compute the same
either way: a build sets numpy to report nothing while it runs, and the tests ask the hashes,
the layers, the refusals of the format, the viscosity law, the plan of an eye and a field
with numpy raising.

What the beds do not have is in 12.14, and how they differ from real beds, as far as that
has been measured, in [section 10](#10-known-differences-from-real-eyes).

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
- **The use.** `STREAMS` gives every use a name and a number of its own, 60 of them. Five are read
  by the layer model: `traits` (0), `ring_noise` (1) and `depth_noise_1` to `depth_noise_3` (8, 14
  and 20). `bed` (777) is the key of a bed, and 31 are the uses of the pattern of the beds (51001
  to 52012): the seeds of each bed, the turns, the lives and the branches of a tip, the name and
  the lumen of a piece, the patchiness and the axis of a bed, the ragged edges, the terminal ring,
  the levels of the intermediate bed, the kind of a pathway, which vessel lies on top at a
  crossing, the course of a vessel, the waviness of the tissue, and three of the bed of the nerve
  fibre layer. The numbers are not consecutive: they are those with which the pattern was built and
  measured, so that the tissue of an eye is the tissue that was measured. The last twenty-three are
  the uses of a field with side trees (12.15): four of the trees (`side_tree_port`,
  `side_tree_way`, `side_tree_child` and `side_tree_node`), thirteen of the lines (`line_noise` and
  the others whose names begin with `line_`), two of the crowns (`crown`, `crown_way`), two of the
  way of a vessel of the deeper beds (`strand_name`, `strand_sway`) and two of how a foot holds the
  lines of the deep bed and where they run beyond that (`way_hold`, `way_free`), with numbers from
  52040 to 52065. Another number for a use is another tissue in every eye. A new use takes a new
  name and a new number, and a number that has made a tissue is not given to another use: 52020 to
  52024, 52041 and 52057 had uses that are no more, and stay free. A hash is asked for with a
  number of `STREAMS`: any other number is refused, unless `any_stream=True` says that it is meant.
- **The hash.** `hash_u64(key, stream, *keys)` gives one unsigned 64-bit number for every
  entry of the whole-number arrays `keys`, which are broadcast together:
  h = mix(key xor mix(stream)), then h = mix(h xor mix(k)) for every key k in turn, where mix
  is the finaliser of the splitmix64 generator. It is whole-number arithmetic modulo 2^64 and
  the same on every machine, and it depends on the order of the keys. `hash01` is its upper
  53 bits as a number in [0, 1), `hash_normal` the normal quantile of that number, and
  `trait(key, index)` the normal number of `index` in the stream `traits`, cut off at two
  standard deviations as the engine cuts its own (4.1).
- **Names.** What a hash made can be the key of further hashes: the key of a bed
  (`hash_u64(seed_key(seed), STREAMS["bed"], bed)`), the name of a growing tip or of a strand
  is the key of the numbers that belong to it, one name or a whole array of them, which is
  broadcast with the keys. `rehash(names)` mixes names once more, for a second number that
  does not follow from what the name itself decides, and `normal_of(names)` is the normal
  number of each name.
- **Places.** A place has no number of its own. It is named by the cell of a square lattice
  at absolute coordinates that holds it: `cell_names(x, y, pitch=0.001)` gives the two
  indices, floor(x / pitch) and floor(y / pitch), of the cell of 1 um unless another pitch is
  given. Two computations of one place that differ in a last digit name it alike, unless a
  coordinate lies within that digit of a border between two cells.
- **What is never a key.** A floating-point number, whose last digit would become another
  random number, and a row number of a table, which another order of the rows would change.
  A key that is not a whole number raises `TypeError`, and so do a stream that is given by
  its name instead of its number and a key of the hash that is neither the key of an eye nor
  an array of the type uint64: a seed is not the key of its eye.
- **What is refused** with `ValueError`: a seed below 0; a stream that `STREAMS` does not
  have; a box that is not four finite numbers x0, x1, y0, y1 with x0 <= x1 and y0 <= y1;
  an angle that is not finite; wavelengths that are not two lengths above 0; a noise of no
  wave; places that are not x and y along their last axis; a pitch that is no length above
  0; and a place without a finite coordinate.
- **Lattices.** `lattice(key, stream, spacing, box, jitter)` gives the points of a jittered
  triangular lattice that fall in a box. The lattice lies at absolute coordinates: the place
  of cell (i, j) is `spacing` times (i + (j mod 2) / 2, j sqrt(3) / 2), and its point lies up
  to `jitter` spacings from it, anywhere in that disc with the same chance, by two hashes of i
  and j with the numbers 1 and 2 behind them. Whoever draws another number for a cell from the
  same stream takes 3 or more, or that number follows from the place. A point belongs to its
  cell, so the same points come back from every box that holds them, to the last digit and in
  the same order. `square_lattice(key, stream, pitch, angle, box, jitter)` does the same for a
  square lattice turned about the fovea.
- **Smooth noise.** `waves(key, stream, lengths, count=24, component=None)` gives plane waves
  whose directions and phases are uniform and whose wavelengths lie between two lengths, uniform
  in the logarithm; `noise(xy, field)` is their sum at places, with zero mean and unit variance
  over the retina. It is summed wave after wave and place by place, so a place gets the same
  number wherever it stands in an array. One stream holds one noise, or several that belong
  together: its components, each a noise of its own under a whole number from 0 up (the six of the
  orientation of the tissue; the patchiness of each of the three beds and, beside it, the lumens
  of a deep bed in lines). The noises of the layer model and the two of the waviness of the tissue
  (`warp_x`, `warp_y`) are made without a component, and every other noise of the pattern with
  one. The component 7 of `warp_x` and of `warp_y` is another pair of noises, by which the drawn
  vessels of a field with side trees wind (12.6).
- **Two arithmetics.** The two kinds of noise are also computed in two ways, each as the
  tissue that reads it was made. Without a component a wave vector is 2 pi / (a (b / a)^s)
  for a wavelength at the share s of the way from a to b, one wave at a time with the
  functions of the C library; with a component it is 2 pi / exp(ln a + (ln b - ln a) s),
  with numpy's functions over all waves at once, which is the arithmetic with which the
  pattern of the beds was built and measured. The two differ in their last digits only,
  and that is enough to matter: grown from a noise that differs in its sixteenth digit, a
  capillary bed comes out as another bed. Neither may be exchanged for the other.

A hash is the same number everywhere. What is made of it with a square root, a cosine or a
normal quantile can differ in its last digit from one numerical library to another, as the
node table does (section 8); the tests compare such numbers to nine decimals where they are
written out, and exactly where two calls on one machine have to agree. Two million hashes
take 0.1 s.

The 88 tests of the module hold, among other things, the keys of seven seeds, from 0 to one of
4,300 digits, with hashes under each of them as the numbers they were; twenty hashes and one
noise of the pattern as the numbers with which it was measured; that the hash is the
published finaliser; that the lattice of a box is the part of a larger lattice that falls in
it; that every stream has the number that the table gives it; and that the module names no
random generator and leaves numpy's and Python's own where they were.

### 12.2 The layers of the retina (`layers.py`)

The growth engine works in a plane. `Layers` is the retina of one eye in depth: how thick
each layer is at any place, how deep its boundaries lie below the inner limiting membrane
(ILM), where the avascular zone of the capillaries ends, for each of four capillary beds
where it is, how much of it is asked for and how deep it lies, and how deep a drawn vessel
runs. It says where a bed is and builds none. It is made of three things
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
excess that falls as exp(-(r / (0.62 mm s))^1.6). Near the fovea this outer retina is that of
no measured group of eyes: what the retina of the model is there, and what it is not, is said
under "Near the fovea" below. From the external limiting membrane to Bruch's membrane the
retina has 77 um far from the fovea and 14 um more at it,
77 + 14 exp(-(r / 1 mm)^2), three numbers that were fitted to the source (below). The
border of Henle's fibres lies 0.36 of the way from the outer plexiform layer to the external
limiting membrane, the ellipsoid zone 0.31 of the way from that membrane to Bruch's, and the
surface of the pigment epithelium 0.25 of that distance above Bruch's membrane. These three
shares are assumed, not measured. The beds do not read the four surfaces inside the outer
retina: they are there for an instrument that cuts its slabs between them.

**Traits.** A grown eye has nine traits of its own (4.1, section 8). The layer model gives an
eye seventeen more (`TRAITS`). Each is made of the hash of its own index in the stream
`traits` (12.1): the first sixteen of a normal number N cut off at two standard deviations,
the last of a uniform one. A new trait takes an index that no trait has, and the index of a
trait that is read does not change; index 17 is free, and nothing is read under it.

| Trait | How it is made | Range |
|---|---|---|
| `pit_width` | exp(0.085 N): a factor on the radial scale of the pit | 0.84 to 1.19 |
| `t_crit` | 67 + 9 N um: the inner retina at the edge of the avascular zone | 49 to 85 um |
| `pit_floor` | 8 - 8 S + 4 N um, held between 0 and 40: the inner layers at the centre of the pit; the first number is assumed | 0 to 35 um in 1,000 eyes; 0 in 18.5 % of them |
| `outer_centre` | 222 - 9 S + 8 N um: the outer retina at the centre; the first number is assumed as well | 186 to 253 um in 1,000 eyes |
| `layer_scale` | exp(0.05 N): a factor on the four layers of cells and synapses | 0.90 to 1.11 |
| `nfl_scale` | exp(0.07 N): a factor on the nerve fibre layer | 0.87 to 1.15 |
| `hump_shift_superior`, `hump_shift_inferior` | 9 N degrees: where the two bundles lie | -18 to 18 degrees |
| `density` | exp(0.10 N): a factor on the length of every bed | 0.82 to 1.22 |
| `density_bed_0` to `density_bed_3` | exp(0.05 N): a further factor on one bed | 0.90 to 1.11 |
| `lumen` | 6.5 exp(0.06 N) um: the lumen of a capillary | 5.8 to 7.3 um |
| `free_zone` | 30 exp(0.20 N) um: the capillary-free zone beside an artery | 20 to 45 um |
| `blood_flow` | 46 exp(0.18 N) c^2.8 uL per minute, c being the `caliber` of the eye | 24 to 87 in 1,000 eyes, median 47 |
| `ring_phase` | uniform in 0 to 1: a turn of the points in which the beds read the lines about the fovea, by that share of one step | |

S is the size of the pit in standard deviations of eyes: the logarithm of the planned zone
radius of the eye over `plexus.faz_radius`, plus 0.085 times the normal number of
`pit_width`, over the root of 0.12^2 + 0.085^2 (0.12 being `faz_radius_sd` of the engine
that made the eye, which the model reads and does not copy). An eye
with a large zone thus has a pit that keeps less of the inner layers at its centre and less
outer retina there. That a thick centre goes with a small zone was measured by Shiihara et
al. (2018): in 70 eyes the central macular thickness, the mean of the retina within 1 mm of
the fovea as the article has it, falls with the area of the avascular zone (r = -0.76). The
article stands for that relation alone. It prints no thickness at the centre of the pit, and
no article is known to print the two levels, the 8 um of `pit_floor` and the 222 um of
`outer_centre`: they are assumed, and "Near the fovea" below says what their sum agrees
with. The layers read the first eight traits, the five densities and
`ring_phase`. The other three are kept here for the beds: `lumen` is the capillary lumen in
which every lumen that a rule of the beds lays is counted (12.5), `free_zone` the clearance
of the sleeve beside an artery (12.7), and `blood_flow` the blood that the arterial roots of
the eye carry together, to which the flows of the plan and of a solve are scaled (12.6,
12.12). The ranges given for 1,000 eyes are those of the seeds 0 to 999; the others follow
from the cut at two standard deviations.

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
  What the retina agrees with there, and what it does not, is said under "Near the fovea"
  below.
- **The outer retina** has no sectors in the model. It has 156 um in the inner and 140 um in
  the outer ring, where the source has 141 to 155 and 127 to 138 um from sector to sector
  (its total less its five inner layers). The whole retina of the model is therefore thicker
  than that of the source in all eight sectors of the rings, by 1 to 14 um (7 um in the
  mean).

The four layers of cells and synapses are the same above and below the fovea in the mean of
eyes; the measured ones are not quite (the outer plexiform layer of the inner ring has 32.2 um
superior and 34.7 um inferior).

**Near the fovea** the whole retina of the model is that of young white adults, and its two
parts, the inner and the outer retina, are those of no measured group. The numbers of the
model that follow are means over the eyes of the seeds 0 to 999, which were not grown ("a
thousand eyes"). They differ a little from those of the forty eyes above, which have 232 um
at the fovea and 284 um in the central sector where a thousand eyes have 230.0 and 280.3 um.

- **The centre point.** A thousand eyes have 230.0 um of retina at the fovea itself (standard
  deviation between eyes 17.4 um): 8.4 um of inner retina, which is the trait `pit_floor`,
  and 221.6 um of outer retina, the trait `outer_centre`. On the device of the source of the
  layers, 76 white adults of 18 to 39 years (52 women and 24 men) have 229 ± 20 um there,
  80 South Asian adults 220 ± 14 um and 70 black adults 215 ± 14 um (Ctori and Huntjens
  2017, Table 2). The levels of the two traits were not taken from that table: that their
  sum agrees with its white group was found after the numbers were set.
- **Along the nasal meridian.** The same article publishes the thicknesses of its single
  subjects as a file (its supporting file S1). The means of a group that follow are not
  printed in the article: they were computed from that file, with two things assumed that
  neither the article nor the file says, that a degree is 0.288 mm on these retinas and
  that the places of the file lie on the nasal side. So computed, the white group has
  229.5, 254.9, 312.3, 345.3 and 358.2 um of retina at 0, 0.23, 0.52, 0.81 and 1.09 mm from
  the centre (0, 0.8, 1.8, 2.8 and 3.8 degrees). A thousand eyes of the model have 230.0,
  258.4, 314.0, 348.6 and 354.0 um at these places on the nasal meridian: no more than
  4.2 um from the group at any of them, and a test holds each within 6 um. Twice the
  standard error of the group's means, computed likewise, is 4.6, 5.4, 4.6, 3.5 and 3.4 um
  at these places: the model lies inside it from the centre out to 0.81 mm, and 2.5
  standard errors below the group at 1.09 mm. What is assumed bears on that: with 0.30 mm
  for a degree the model differs by up to 5.3 um, and on its temporal meridian it is
  15.7 um thinner than the group at the last place. So does the make-up of the group: its
  76 are volunteers who were examined at one division of optometry of a university, and
  two thirds of them are women (51 women and 25 men in the file, where the article has 52
  and 24). With women and men weighted alike its means, computed likewise, are 0.9 to
  3.5 um higher, and the model differs from them by up to 5.1 um.
- **The central sector and the rings.** Within 0.5 mm of the fovea a thousand eyes have
  280.3 um of retina. By the map of the software of the same device, 297 white Spanish
  adults of 18 to 87 years have 278.2 ± 21.1 um there, and the 56 of them of 18 to 33 years
  277 um (Nieves-Moreno et al. 2017, its text and its Table 2; Nieves-Moreno et al. 2018,
  Table 2, prints the mean of 297 subjects once more, who are those of the first article by
  every count that the two give). A test holds the model within 6 um of both. In the inner
  and the outer ring a thousand eyes have 340.6 and 303.6 um. The 56 young subjects have
  343.5 and 300.0 um, each the mean of four printed sectors of the first article, and all
  297 have 338.38 and 294.64 um, as the second prints them; the eyes under 30 years of the
  source of the layers have 332.8 and 296.7 um, means of four printed sectors, and
  246.55 um in the central sector (Najeeb et al. 2022, Table 2). From the centre point to
  the outer ring the whole retina of the model thus lies within 4.2 um of young white
  adults: of the white group of the per-subject file at the centre point and along the
  meridian, and of the 56 young Spanish subjects in the central sector and in the means of
  the two rings. Sector by sector the rings are not as close. Against the sectors that the
  first article prints for those 56, in whole um, the model is 6 um thinner in the
  superior and 4 um thicker in the temporal sector of the inner ring, and 3 um thinner in
  the nasal and 12 um thicker in the inferior sector of the outer ring; the other sectors
  of each ring lie between. Of the 297 of all ages it lies within 2.2 um in the central
  sector and in the inner ring, and it is 9.0 um thicker in the outer ring. The young
  Indian eyes of its source it exceeds by 34 um in the central sector and by 7 to 8 um in
  the rings.
- **The parts.** That agreement is one of the whole and not of its parts. In the central
  sector a thousand eyes have 82.0 um of inner and 198.3 um of outer retina, where the
  white Spanish cohort has 99.3 and 180.8 um by the map (sums of the printed means of its
  layers, Nieves-Moreno et al. 2018, Table 2; the layers add up to 1.9 um more than the
  whole that is printed). The whole agrees because the inner retina of the model is thinner
  by about what its outer retina is thicker. The inner retina carries the avascular zone and
  the beds. So with the inner layers as they are, the outer retina can give the central
  sector the whole retina of white eyes, as it does, or the parts of another group, as the
  setting below does, and not both. Section 10 lists what does not agree with measured eyes
  (item 13 of the capillary beds): the split of the central sector, the nuclear layer at
  the centre, the level of the outer retina 1.09 mm from the fovea, and how little the
  outer retina differs from eye to eye.

**Another eye, as a setting of two parameters.** With `outer_centre` (213, 9, 8) and
`outer_reach` (0.39, 3.0) in the place of (222, 9, 8) and (0.62, 3.0), a thousand eyes have
221.0 um at the centre point and, in the central sector, 82.0 um of inner retina, 179.0 um
of outer retina and 261.0 um of retina. The men of the source of the layers have 83.0, 180.5
and 262.8 um there (148 eyes of 76 men of all ages; the first two are sums of printed means
of layers and the third is printed; Najeeb et al. 2022, Table 4). On the nasal meridian
that eye has 221.0, 241.0, 293.2, 335.2 and 348.1 um at the five places above, 0.9 to
7.0 um more than the South Asian group of the per-subject file (220.1, 238.6, 289.1, 328.2
and 345.0 um, computed from the file as above), and at 0.52 mm 19 um less than its white
group. The inner retina, the lines about the fovea and what the layer model says of the
beds are the same under both settings: the two parameters move the outer retina and nothing
else. This is not the eye of the defaults, and it has three faults that the model as it
stands does not have.

- **Eyes that are thinner beside their centre than at it.** As the model stands, no eye is
  thinner beside its fovea than at it: of the 19,976 eyes of the seeds 0 to 19,999 without
  the seeds 9000 to 9023, which are kept for the OCTA instrument (validation.md, section
  3.9), none is thinner at a place within 0.5 mm of the fovea than at the fovea itself
  (sixteen directions, places 5 um apart), and a test holds that for the seeds 0 to 999.
  With the other setting 34 of these eyes are thinner there by more than 0.5 um, about two
  in a thousand, and by up to 4.3 um; of the seeds 0 to 999 seven are thinner at all, by
  0.05 um at the most. In 200,000 draws of the traits by the laws of the model, which are
  an estimate and no eyes of seeds and were read within 0.8 mm of the fovea, 262 were
  thinner by more than 0.5 um, and the most was 7.8 um.
- **The relation between eyes is reversed.** As the model stands, an eye with a thicker
  centre rises a little more from the centre to 0.23 mm on the nasal meridian: over a
  thousand eyes the correlation between the thickness at the centre and that rise is +0.13,
  and in the 226 eyes of the per-subject file it is +0.20 (computed from the file). With
  the other setting it is -0.48.
- **The deep bed enters the deep slab nearer to the fovea.** By the layers alone, the mean
  deep bed of a thousand eyes lies above the top of the deep slab of `plex_3mm`, the
  surface `ZEISS_IPL` (13.2, 13.3), out to 0.86 mm from the fovea on the nasal and 0.92 mm
  on the temporal meridian, and so in the superficial slab of that preset; a test holds the
  two distances. With the other setting it enters the deep slab at 0.69 and 0.74 mm, 0.17
  and 0.19 mm nearer to the fovea (0.169 and 0.186 mm, of the distances before they are
  rounded): that surface follows from the surface of the pigment epithelium, and rises by
  0.7 um for every um that the outer retina loses.

What is printed of measured eyes does not choose between the two. The model as it stands has
the whole retina of young white adults, with parts that are those of no group; the other
setting has the central sector of the men of an Indian cohort in its parts and the whole
retina of South Asian eyes, with these faults.

**The avascular zone of the capillaries** is where the inner retina is thin. Its smooth
contour is the line about the fovea on which the inner retina has the critical thickness of
the eye, the trait `t_crit` (`zone_radius(theta)`; found by halving, to 1e-10 mm, and NaN
in a direction in which the retina has no such line within 1.2 mm of the fovea). In every
direction it is held inside 0.93 of the zone that the engine planned (`zone_cap`): the
capillaries are to reach further in than the tissue sites of the engine do. Along the contour
the critical thickness varies with a standard deviation of 9 % of itself, at wavelengths of
0.10 to 0.40 mm, by a noise fixed in the tissue (`ring_noise`); where the inner retina has
that local thickness lies the outline, `zone_outline()`, on which the terminal ring of
capillaries is laid (12.9). In the eyes of seeds 0 to 299, which were not grown:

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
nowhere all round. The outline is what the layers give, and the terminal ring is laid on it
as it is: no rule moves it where a drawn vessel reaches inside it (the entry
`moved_by_vessels` of the description of a network is None).

**The four beds** are numbered as in the files of a network: 0 the bed of the nerve fibre
layer, 1 the superficial, 2 the intermediate and 3 the deep bed. Three things are said of a
bed at a place and are kept apart: whether it is there (`bed_present`), how much of it is
asked for (`bed_length`, mm of vessel per mm^2) and how deep it lies (`bed_depth`). The
length has a value at every place, also where the bed is not, so that whatever borders a bed
knows how dense its neighbour is; and it is what the growth of a bed is asked for, not what
growth leaves (12.8).

| Bed | Where it is | How much of it is asked for | How deep |
|---|---|---|---|
| 0, nerve fibre layer | outside the smooth contour of the zone and outside 0.55 disc radii from the centre of the disc, where the layer has at least 17.9 um; a second and a third sheet from 62 and 125 um | 30 mm per mm^2 times 1 - exp(-(t - 17.9 um) / 24 um) of the thickness t of the layer, all sheets together | at a share of the layer: 0.62 for one sheet, 0.38 and 0.78 for two, 0.27, 0.55 and 0.83 for three; at least 10 um below the ILM and 4 um above the outer border of the layer |
| 1, superficial | outside the outline of the zone and outside the rim of the disc | 26.9 mm per mm^2 to 2.5 mm from the fovea, 0.77 of that at 4 mm, 0.50 at 8 mm, 0.36 at 10 mm and 0.30 from 13 mm | in the ganglion cell layer: at 0.15 of it where it has 15 um or less, at 0.90 where it has 40 um or more |
| 2, intermediate | outside the line on which the inner retina is 2 um thicker than `t_crit`, and outside the rim of the disc | 23.6 mm per mm^2 times exp(-(e / 0.685)^2.2), e being the elliptical radius with semi-axes of 7.9 mm temporally, 10.0 nasally, 8.5 superiorly and 7.0 inferiorly | 1.5 um below the border of the inner plexiform and the inner nuclear layer |
| 3, deep | outside the line on which the inner retina is 32 um thicker than `t_crit`, and outside the rim of the disc | 21.7 mm per mm^2 to 2.5 mm, 0.88 of that at 4.5 mm, 0.79 at 8 mm, 0.66 at 10 mm and 0.60 from 13 mm | 1 um above the border of the inner nuclear and the outer plexiform layer |

The three plateaus are the lengths that were measured at 2 mm nasal of the fovea (`TARGETS`,
A1). Beds 1 to 3 end at their closed lines about the fovea and at the nerve head, and nowhere
else: how thick the retina is far from both is never asked. Bed 0 also ends where the nerve
fibre layer is too thin for it: on the temporal meridian it is absent from 3 mm on in every
one of the forty eyes. Every length is multiplied by the traits `density` and `density_bed_`
of the eye. Towards the fovea beds 1 to 3 fill in from their inner edges: the share to which
a bed has filled in (`filled`) is 0.30 (superficial) or 0.25 (intermediate, deep) at the
edge and complete 60 um of inner retina further on, and the length that is asked for goes as
a power of that share, 0.75 for the superficial bed and 0.5 for the two deeper ones
(`rise_power`). Beyond 0.9 to 1.5 mm from the fovea these rules of the slope no longer act.
The depth of beds 1 to 3 varies from place to place by a noise fixed in the tissue
(`depth_noise`; wavelengths of 0.06 to 0.25 mm), with a standard deviation of 0.18 of the
ganglion cell layer for the superficial bed, of 5 um for the intermediate and of 2 um for
the deep one. On the slope of the pit the superficial and the intermediate bed converge on
one sheet in the middle of the inner nuclear layer (`single_sheet`); the superficial bed
leaves it over 45 um of inner retina beyond the critical thickness and the intermediate bed
from 2 um, where it begins, over 30 um (`blend`). `sheet_level`, a share from 0 to 1, moves
that sheet from there (0, the default) towards the depth that the superficial bed has in the
ganglion cell layer: with 1 the superficial bed keeps its own depth up to the avascular zone.
Where the nerve fibre layer has room for one sheet more, the sheets of bed 0 move to their new
levels over 20 um of thickness (`rpc_sheet_blend`).

**The layers of a field with side trees.** The numbers of the side trees and of the superficial
lines (12.15) were set with eight parameters of the layers at other values than the defaults,
`layers.SIDE_TREE_LAYERS`: `pit_oval` 0.09, `ring_wobble` (0.045, 0.10, 0.40), `sheet_level` 1.0,
`rise_svp` (0.69, 60, 0), `rise_icp` (0, 90, 32), `icp_blend` (0, 30), `icp_depth` (5, 6) and
`rise_dcp` (0, 90, 40). With `pit_oval` the pit is longer along the horizontal through the fovea
than along the vertical: its radial scale in the direction t from the fovea, 0 being the
horizontal, is multiplied by 1 + 0.09 cos 2t. The smooth contour of the avascular zone, and any
line inside it, is that of the same retina without this, so that the zone stays as round as it
was; every surface, and the lines at which the two deeper beds begin, are oval with the pit, and
are held at that contour where a larger number would bring them within it. What asks for it is the
dark middle of pictures of 3 mm: in four published pairs that of the deep slab is 1.31 times as
wide as high (by its second moments; 1.18 to 1.55) and that of the superficial slab 1.05 times
(0.90 to 1.19), in nine eyes of the model 1.25 and 1.13 times, and before the pit was oval 1.09
and 1.12 times. With the other six the outline of the avascular zone strays half as far from its
smooth contour, since along it the vessels of published pictures run in long threads (12.15). The
superficial bed stays in the ganglion cell layer to the edge of the zone and is asked for more
there, and the two deeper beds begin farther from the fovea and fill in from nothing: in three
eyes the intermediate bed 0.10 to 0.12 mm and the deep bed 0.02 to 0.03 mm farther out. The
intermediate bed is nowhere on the sheet of the superficial one, 2 um from it: it would leave that
sheet within the first 30 um of inner retina beyond the critical thickness, and begins at 32 um,
at its own depth. No thickness, no surface and no smooth contour of a zone is another by these
six, nor the length of a bed beyond the slope of the pit. With `icp_depth` the intermediate bed
lies 5 um below the border of the inner plexiform and the inner nuclear layer, more or less by 6
um from place to place, for 1.5 and 5 um by default. With its ups and downs (`middle_level_um`,
12.15) a slab that begins at the deep bed then holds it here and there, and its pictures show a
second, fainter net between the vessels of the deep one. That was chosen by pictures, and is no
measurement of where this bed lies. The layer model never takes the eight by itself.
`capillaries.eye_layers(state, layer_params)` does, with `side_trees` 1 and where no layers are
given; what is given of the layers stands over them, name by name. Each is a setting of the
pictures of 12.15 and no measurement.

**What the beds read of this.** The growth of the superficial, the intermediate and the deep
bed reads `bed_length` with its two factors `fall` and `filled`, `bed_depth`, `single_sheet`
and `blend`, and the three lines about the fovea, each as a closed polygon:
`inner_edge(extra_um, spacing)` gives the points of the line on which the inner retina is
`extra_um` thicker than the critical thickness of the eye, with the wobble of the outline,
in equal steps of direction that the trait `ring_phase` turns by a share of one step. With 0
it is the outline of the zone, with 2 and 32 um the inner edges of the intermediate and of
the deep bed. Growth needs the distance from an edge and not only the side of it, which is
why the edges are lines and `bed_present` is not asked: nothing that builds a field reads
`bed_present`, and a bed is there where it grew. A subclass that asks less of a bed in a
region (`bed_length`) thins the bed there and does not clear it, and one that overrides
`bed_present` changes nothing in a built field. What the model says of bed 0, its sheets
and its length, is what a bed in sheets would read; the generator of the bed of the nerve
fibre layer that is in the package reads the thickness of that layer and none of it (12.10).

**The last digit.** Four answers of the model are saved in a network or enter the growth of
its beds: the depth of a drawn vessel (`vessel_depth`), the depth of the superficial sheet
(`bed_depth` of bed 1), how far a bed has left the single sheet (`blend`) and the length
that a bed is asked for (`bed_length` of the beds 1 to 3, with `fall` and `filled`). Growth
turns a last digit of one of them into another course of a few capillaries. Each is
therefore computed operation for operation as it was when the pattern of the beds was
measured: a thickness in um is 1e3 times the thickness in mm and not the thickness over
1e-3; a wide vessel sinks by a share of the nerve fibre layer less twice its radius less its
cover, in this order; the fall of the intermediate bed is the root of
exp(-2 (e / 0.685)^2.2); and a length is the plateau times the density of the eye, times
that of the bed, times the fall, times the power of the fill-in, in this order. Another
order of the same operations is another bed, and a test holds each of the four to its order
bit for bit.

What the model gives in the forty eyes:

- **Lengths asked for** in a window of 1 mm at 2 mm nasal of the fovea, beds 0 to 3: 19.1,
  27.3, 22.6 and 22.3 mm per mm^2 (standard deviations between eyes 3.3, 2.7, 2.2 and 2.4).
  `TARGETS` has 21.0, 26.9, 23.6 and 21.7 there (A1, which names Chan et al. 2012). What is
  asked for is not what stands: how much of a bed its growth leaves is set bed by bed where
  the beds are grown (`drive` and `response`, 12.8), and what was measured on built fields
  is in [validation.md](validation.md), section 3.9.
- **Along the temporal meridian** at 1, 2, 4, 6, 8 and 10 mm the superficial bed is asked for
  with 27.3, 27.3, 21.0, 17.3, 13.6 and 9.8 mm per mm^2, the intermediate with 23.7, 21.7,
  14.5, 6.9, 2.3 and 0.5, and the deep with 22.3, 22.3, 20.3, 18.7, 17.6 and 14.7. The share
  of its plateau that the intermediate bed is asked for is the same in every eye. It falls
  below 26 % and below 10 % at 6.2 and 7.9 mm temporally, 7.8 and 10.0 mm nasally, 6.7 and
  8.5 mm superiorly, 5.5 and 7.0 mm inferiorly, and at 6.4 and 8.2 mm on the
  temporal-superior diagonal, where `TARGETS` has about 6.0 and 8.2 mm (C3).
- **Depths** at 1 mm temporal of the fovea, beds 1 to 3: 65, 114 and 152 um below the ILM
  (standard deviations between eyes 8, 7 and 8 um), 49 and 38 um apart. `TARGETS` has peaks
  at 67, 115 and 157 um there and separations of 48 and 42 um (C1 and C2). In the window of
  1 mm at 2 mm nasal the beds lie at 80, 122 and 154 um in the mean.
- **The inner edges** of the intermediate and the deep bed lie 0.30 and 0.41 mm from the
  fovea in the nasal direction, in the mean of the seeds 0 to 299, where the outline of the
  zone has a mean radius of 0.29 mm. The polygons in which the beds read the three lines
  have 56 points in the mean for the outline (31 to 86, 32 um apart), 46 for the edge of the
  intermediate bed (26 to 70, 40 um apart) and 59 for that of the deep bed (39 to 85, 42 um
  apart).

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
refused. The node table does not apply this: z is 0 for every one of its nodes. The network
of a field does (12.7), and there a vessel also passes under a vessel of the other type
where the two cross. The ramp of 0.3 mm outside the rim of the disc (`large_from_disc`) is
a rule of the package that the prototype did not have, which had a step at the rim; with
`large_from_disc` 0 the depth of a drawn vessel is the prototype's at every place.

These are rules of vessels under a thick nerve fibre layer. Near the fovea the layer is thin, and
there the rule puts a wide vessel at .08 to .10 of the way from the inner limiting membrane to the
ellipsoid zone. In the one real eye that was read in depth ([validation.md](validation.md), 7.13)
such vessels lie at .15 to .30 of it, among the ganglion cells. `with_bed` (thin, thick), um of
nerve fibre layer, puts them there: where the layer is no thicker than the first number a drawn
vessel lies at the depth of the superficial bed, an artery a little above it and a vein below, and
from the second on it lies as said above. It is (0, 0) by default, which changes nothing.

**The direction of the nerve fibres** (`fibre_axis(x, y)`) is that of the field lines of a
source at the disc and a sink far along the temporal raphe, at (-8, 0) mm, pushed round the
fovea; nasal of the disc the fibres leave it radially. It is an axis, the same with pi
added, and is given in radians from 0 to below pi.

**Parameters.** `LAYER_PARAMS` has 80 parameters, 196 numbers in all, each with its unit, its
meaning and, where it was taken from a measurement, its source in a comment.
`layers.parameters(params)` merges overrides and refuses a name that the model does not have, a
value of another kind than its default (text, a switch, a list for a number, a number that is not
finite), a list of another length, a fall whose distances from the fovea do not ascend
(`svp_fall`, `dcp_fall`), a `zone_cap` that is not above 0, a `sheet_level` outside 0 to 1 and a
`pit_oval` of more than 0.5 to either side, and a `with_bed` that descends or is below 0. `outer` has two numbers, the outer
retina on the rim of the pit and far out; what it is at the centre of the pit is the first number
of `outer_centre` and stands there alone. With `outer_reach` it sets the outer retina near the
fovea, which no bed reads; "Another eye" above has a second setting of the two, with the eyes that
it agrees with and its faults. Among the defaults the first number of `icp_blend` is the third of
`rise_icp`: the intermediate bed leaves the single sheet where it begins, and whoever changes the
one changes the other, or the bed begins on its way to its own depth, or, as with the layers of
side trees, there. In a model specification the parameters stand under
`retinal_vasculature.layers` (section 6); from Python they are the `params` of `Layers`, and a
field is given its layer model with `capillaries.network(..., layers=...)`. `foveal_reach` is also
a name of `plexus.PARAMS`, for another thing. A change to the retina that no parameter expresses
is made with a subclass: one that overrides `bed_length`, the two noises `ring_noise` and
`depth_noise` or a thickness changes the beds that are grown on it, as far as the paragraph on
what the beds read says. `describe()` returns what tells one model from every other (its class,
the seed, what it reads of the anatomy and of the engine, the traits and the parameters), in the
plain values of a description file.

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
  retina of an eye ends is known to the engine alone (`retina_radius`, `fine_axes`). A
  field is held against them where it is built (`capillaries.check_field`, 12.11); the
  layer model and the format of a network check nothing of the kind (12.4).
- **Steps of the sheets of bed 0.** Where a sheet is added, the depth of a sheet changes
  faster than the thickness of the layer: the second sheet by up to 1.5 um per um, at
  125 um of layer, where the third is added. A test holds every sheet under 2 um per um;
  moved to their new levels over 10 um instead of 20, the second sheet would move by 3.65.
- **What is assumed.** The two levels at the centre of the pit (the first numbers of
  `pit_floor` and `outer_centre`), the three shares inside the outer retina, and the spread
  of the density of one bed beside the others (`density_bed_sd`).
- **What an eye does not vary in.** Age, sex and axial length; the slope of the pit as a trait
  of its own; and any likeness of the two eyes of a person. The traits are drawn
  independently of one another, but for two things: the floor of the pit and the outer retina
  at its centre follow its size, and the blood flow follows the caliber of the eye.
- **The mean eye is a young eye**: the layers were fitted to eyes under 30 years.
- **Near the fovea the parts of the retina are those of no measured group.** The whole
  retina is that of young white adults; its inner retina is thinner and its outer retina
  thicker than theirs by about as much ("Near the fovea" above, and item 13 of the
  capillary beds in section 10).

The 93 tests of the module hold what follows from the model for any eye (boundaries in their
order, the critical thickness on the contour, beds that end where the model says and nowhere
else, depths between the borders named for them, a length that is the plateau times the
fall times the power of the fill-in), the comparison with the measured table, the whole
retina near the fovea against two measured groups of white adults, that no eye of a thousand
is thinner beside the centre of its pit than at it, the two distances at which the mean deep
bed enters the deep slab of a PLEX Elite preset, the four
answers that growth reads in their order of operations, bit for bit, and the layers of seed
11 as they are (`THE_LAYERS_OF_THE_SEED`), so that a change which was not meant to alter the
layers is seen to have altered them. Of the numbers of that seed the lengths of the three
beds and one depth of the intermediate bed were measured again when the plateaus, the
fill-in and the blend took the values of the grown beds; every thickness, every boundary
and every line about the fovea is the number that it was. One test grows an eye of a coarse
plexus for twenty steps and asks its layers everything at every step, beside one that is left
alone: tissue and trees of the two are the same to the last bit, and they are drawn as the
same node table.

### 12.3 Blood (`hemo.py`)

The flow of the eye is tissue supplied, and its pressure a model unit (section 2). `hemo.py`
has what a flow in physical units needs. The solve of a field (12.12) is its one reader in
the package; nothing in it is random, and it knows nothing of the retina. Lengths are in mm,
times in s and pressures in Pa; `MMHG` = 133.322 is the pascals of one mmHg.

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
  on a network ask for 1e-9 ([validation.md](validation.md), section 3.9, F1), and what a
  field of the package keeps is in 12.12.
- **What blood cannot have is refused** with `ValueError`, by its name and, in an array,
  with the place of the first: a lumen or a length below 0 or not finite, a haematocrit
  outside 0 to below 1 (0.42, not 42), and a viscosity of plasma that is not one number
  above 0.

What the module does not have: a rule for how the red cells divide where a vessel forks (every
vessel is given its haematocrit), walls that give, and anything that depends on time. The 139
tests of the module hold the viscosity law where it can be written out by hand, the conductance
against Poiseuille's law in SI units, the sums along trees that are small enough to add up by eye,
and the pressures of networks with a closed form (a tube, tubes in series and in parallel, a
ladder, a sheet of equal vessels); a random network with every kind of part is held to the
balance of what arrives and what leaves at every node.

### 12.4 The network of a field (`interchange.py`)

A **network** is the arterioles and venules that are drawn of the node table in a field of
view, each at its depth, and the capillaries between them, all cut into straight pieces.
`interchange.py` is its exchange format, version 1: four files whose names begin alike.

| File | Holds |
|---|---|
| `PREFIX_nodes.parquet` | the points at which pieces end: `x`, `y`, `depth` (mm; the depth of the centre of the lumen below the ILM of the layer model), `pressure` (mmHg; NaN where it is not solved), `tree_node` (the row of the node table whose node this is; -1 for any other, a node of a stem inside a segment among them) |
| `PREFIX_segments.parquet` | one row per piece: its two nodes `a` and `b`, `radius` (mm), `kind` (1 artery, 2 vein, 3 capillary), `bed` (0 to 3 as in 12.2; 4 for a vessel between beds, or between the end of a drawn vessel and a bed below it), `role` (one of the twelve of `ROLES`), `flow` (mm^3 per second, positive from a to b; NaN where it is not solved), `speed` (mm per second, the mean over the lumen), `strand` (the vessel between two junctions that the piece belongs to, by a number that is the same in every field of the eye; -1 for a drawn piece), `pathway` (the name of the pathway that the piece belongs to, or -1), `tree_segment` (for a drawn piece the row of the node table whose segment, from its parent to it, the piece is of) |
| `PREFIX_layers.npz` | the eleven surfaces of `SURFACES`, from the inner surface to Bruch's membrane, as depths on a grid with a step of 20 um over field and margin, at whole multiples of that step, so that two fields share their grid points |
| `PREFIX.json` | the description: format version, seed, field (centre, side, margin, how far beyond the margin the network was built, the room to the edge of the fine mesh), landmarks and traits of the eye, the names of the roles, the avascular zone, pathways, collecting venules, crossings, and what the maker reports of what it removed, of the flow, of its parameters and of how to make the network again |

`save(prefix, nodes, segments, meta, layer_grid)` writes the four files, `load(prefix)` reads
them, and both refuse what `validate(nodes, segments, meta, layer_grid)` refuses, with a
message that names the rule and the first row that breaks it. A prefix is the beginning of
the four names: one that is a directory is refused. `load` names a file that is missing,
with the four names that the prefix stands for, and a file that cannot be read as what it
should be (one cut short, a file of another kind) with its path. Nothing that a file holds
is run: a layer file with anything but arrays of numbers in it is refused, not unpickled.
A table is written without an index: the file of the nodes has no column for the id of a
node, which is the number of its row, and `load` gives the table that index under the name
`node`.

**The twelve roles** say what a vessel is. Kind and bed follow from the role, never from the
lumen (`ROLE_KINDS`, `ROLE_BEDS`):

| Role | A piece of it is | Kind | Bed label |
|---|---|---|---|
| 0 | a kept segment of the node table | artery or vein, as its row | 1 |
| 1 | a stem | artery or vein, as its row | 1 |
| 2 | an arteriole of a bed | artery | 0 to 3 |
| 3 | a venule of a bed | vein | 0 to 3 |
| 4 | an arteriole between beds | artery | 4 |
| 5 | a venule between beds | vein | 4 |
| 6 | a collecting venule of the deep bed | vein | 3 |
| 7 | a capillary of a bed | capillary | 1 to 3 |
| 8 | the terminal ring | capillary | 1 |
| 9 | an innermost capillary of a deeper bed | capillary | 2 or 3 |
| 10 | a radial capillary of the nerve fibre layer | capillary | 0 |
| 11 | a capillary between beds | capillary | 4 |

The roles 0 and 1 (`TREE_ROLES`) are the **drawn vessels**: what a network draws of the node table
(12.6), counted with the superficial bed. A kept segment is a segment of the node table as it is.
A stem is drawn where a network does not keep a part of a tree: a vessel along the course of the
node table, never wider than the segment that it lies on, which ends at a tip of its own; that tip
can lie inside a segment, so a node of a stem need not be a row of the node table. An arteriole or
a venule of a bed (roles 2 and 3) carries the label of its bed: the first steps of a vessel that a
pathway sends into the bed, a grown vessel of the bed that is wide enough to be one, a short tie,
of the bare end of a drawn vessel to a bed or of a radial capillary to a drawn vessel, a piece of
a side tree, which carries the label of the superficial bed and belongs to no pathway, or a piece
of a crown, which carries that of the deep bed and belongs to the pathway of its collecting
venule. It lies in the plane of its bed, but for a tie and for a piece of a side tree over the
first 0.06 mm of its tree.

**In a network with side trees** (12.15) the drawn vessels lie beside the segments of the node
table and have lumens of their own, which can change along one segment. `tree_node` and
`tree_segment` then say which row a node or a piece is of, not that the node table has a node or a
segment at that place: a node stands no farther from the place of its row than two numbers of the
description say together (`drawn.meander.farthest_mm`, 12.6, and `side_trees.corners.farthest_mm`,
12.15). Where a row stands in such a network the plan of the eye says (`EyePlan.x`, `EyePlan.y`),
but for the second of the two: the corners that the vessels have where branches leave them. A stem
is not wider than the vessel on which it hangs, and can be wider than the row on whose segment it
lies. No piece has the role 6: a collecting venule is the vessel that goes up from its foot, a
venule between beds, and what gathers at the foot are venules of the deep bed.

A vessel between beds (roles 4, 5 and 11) carries the label 4. A **capillary** is a piece of the
roles 7 to 11, whatever its lumen; the terminal ring (`RING_ROLE`) is the innermost of the
superficial bed, and role 9 that of the intermediate and of the deep bed. Only the pieces of
the roles 1 to 6 (`PATHWAY_ROLES`) can belong to a pathway.

The other rules, in short:

- **Order.** Nodes stand in the order of x, y and depth rounded to 1 nm, and segments in the
  order of (a, b). The number of a row is the id of its node. The same network therefore
  gives the same bytes whenever it is written, and what is saved comes back bit for bit.
- **A field holds what a larger field holds there.** A piece is in the files when its middle,
  rounded to 1 nm, lies in the closed square of field and margin. The network of a small
  field is then exactly the pieces of a larger field whose middles lie in it, which is why
  everything random in a network has to be fixed in the tissue (12.1). The format states
  the rule; how far a build of the package keeps it is in 12.11.
- **Direction.** A drawn piece runs from the side of the parent to the side of the row on
  whose segment it lies, and the pieces on the segment of one row have one role, one kind
  and one pathway; every other piece has a < b.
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
- **The description** holds only what a JSON file gives back as it is, and has the fourteen keys
  of `DESCRIPTION_KEYS`; it may have others, such as `drawn`, under which the maker says by which
  rule its drawn vessels were taken from the node table. A network says whose eye it is: under
  `anat` the description has the landmarks of the eye and, under `eye`, the traits `caliber` and
  `vein_to_artery` as numbers above 0 (`CALIBER_TRAITS`), because what a drawn vessel is to
  whoever labels the vessels of an image follows from its lumen in an eye of average caliber,
  which is its lumen over these. A description without them is refused. The places of its pathways
  are the ends of drawn vessels, and those of its crossings the places at which a drawn artery and
  a drawn vein cross, both as they lie in the network. A network that holds a piece of the
  terminal ring has `outline_mm`, a closed polygon, which is the label of the avascular zone. It
  runs through the nodes of the ring; in a network with side trees, whose ring has gaps, it is the
  innermost closed way of the vessels about the fovea (12.15). Under `flow` a description says
  whether the flow of the network was solved (`solved`, True or False) and, in a `note`, how it
  was solved or that it was not. Where it was solved the entry also has the ten keys of
  `SOLVED_FLOW_KEYS`, each root of the solve the seven of `ROOT_KEYS` and what was not solved the
  three of `UNSOLVED_KEYS` (12.12 says what they hold), and a description that says its flow was
  solved and lacks one of them is refused.

**What may still change.** The format is fixed with the first release of the package that
writes networks; until that release a change of it needs no new version number, and each
change is listed in the unreleased part of the changelog. Until then the format is what
whoever builds a network and whoever reads its vessels, as the OCTA instrument does (13.2),
agree on. A simulation saves the networks of the fields that its specification lists and
`octa_dataset` those of its scenes (13.8), and no release has written a network. `load` reads
files of this version and of no other. **This format version is not that of a dataset**:
`dataset.FORMAT_VERSION` (section 8) and `interchange.FORMAT_VERSION` are both 1 and number
two different layouts.

A network of 300,000 nodes and 375,000 pieces is validated in 0.14 s, saved in 0.7 s and
loaded in 0.4 s, in files of 10 and 15 MB for nodes and segments. Of the 420 tests of the
module, 347 break one rule each in a network made by hand (24 nodes, 25 pieces, all twelve
roles, in a field of 0.2 mm) and require the refusal to name it, and 34 make a change that
keeps the rules and require it to pass. A field without a vessel is a network too, and every
field that the tests build of the package is held to `validate`.

### 12.5 The parameters of the beds (`bed_params.py`)

`bed_params.PARAMS` has 455 parameters, 578 numbers in all, each with its unit and its meaning in
a comment and, where it was taken from a measurement, its source by author and year: 6 of the
field that is built, 53 rules of a growing tip, 52 of what the beds read of an eye, 29 of the
places at which the beds meet the trees, of the vessels between beds, of lumens and of the
removal, 8 of what a network draws of the node table, 5 of the plan of an eye, 8 of the bed of the
nerve fibre layer and 5 of blood; and, of a field with side trees (12.15), 104 of the trees and of
the drawn vessels under them (`side_trees` and the names that begin with `side_tree_`), 71 of the
superficial bed in lines (`line_`) and 2 more of it (`superficial_patch_`), 58 in which the two
deeper beds in lines differ from it (`middle_`, `deep_line_`, `deep_edge_`, `deep_patch_`), 8 of
what else makes a vessel of these beds wider or thinner (`deep_rim_`, `deep_drain_`, `deep_sway_`,
`deep_held_um`), 2 of what keeps away from the inner edge of the deep one
(`deep_points_from_edge_mm`, `deep_crowns_from_edge_mm`), 18 of the ways on which it drains
(`downhill_`), one by which its numbers differ from eye to eye (`deep_eyes_differ`), 24 of the crowns (`crown_`) and one of the vessels between the beds
(`pathway_lumen`). The numbers of the retina itself are not among them: how thick a layer is,
where a bed is, how much of it is asked for and how deep it lies are parameters of the layer model
(12.2), and so is everything that makes one eye differ from another. No number is kept twice.
`fields.PARAMS` and `capillaries.PARAMS` are this dictionary, given again.

Every entry is a number or a flat tuple of numbers, so that it can be written into a model
specification (`retinal_vasculature.capillaries`, section 6) and checked. A rule of growth
that differs between the beds holds the value of the superficial, of the intermediate and
of the deep bed one after the other, six numbers where the value of a bed is a pair. A
switch is 0 or 1 (`dive`, `stems`, `side_trees`), and a whole number counts something and
stays one.
Lengths are mm, densities per mm^2, angles degrees and pressures mmHg; what is in um says
so in its name, which ends in `_um`, but for `cell_free_layer`, which is in um too. The
lumen of a vessel that a rule lays is given in capillary lumens of the eye (the trait
`lumen`, 6.5 um in the median eye). `parameters(params)` merges overrides and refuses what
is no dictionary, a name that the beds do not have, a value of another kind than its
default, a list of another length and a switch that is neither 0 nor 1. Whether a value of
the right form means anything to its rule is found where the rule runs, when a field is
built (section 7). `halo` is also a name of `plexus.PARAMS`, for another thing.

The ones a user is most likely to change:

| Parameter | Default | What it does |
|---|---|---|
| `margin`, `halo` | 0.4 mm; 1.5 mm | What is saved beyond the field on every side, and what is built beyond that and not saved (12.11). |
| `stems` | 1 | Which rule draws the node table: 1 keeps the wider segments and lets the thinner vessels end in stems, 0 draws every row (12.6). |
| `keep_um`, `keep_radii` | (15, 23.5) um; (0.8, 1.2) mm | The lumen, in an eye of average caliber, from which a segment of the node table is kept: the first within 0.8 mm of the fovea, the second beyond 1.2 mm. |
| `stem_give`, `stem_tip_share` | 1.2 mm^2 per mm; 0.5 | What a stem hands to the beds along its course, and the share of its blood at which it ends. |
| `drive`, `response` | (1.30, 0.53, 0.40); (0.55, 0.55, 0.78) | For how much of the length that is asked a bed is grown, and by which power the length that growth leaves follows it: the levers on the length of a bed (12.8). |
| `rounds`, `step` | 24; 0.010 mm | The rounds of growth and what a tip advances in one. |
| `greatest_gap` | 0.5 mm | The farthest that a candidate for a seed keeps other candidates away, however little is asked at its place; 0 holds no gap, which is the rule as the pattern of the beds was built and gives the fields that the package built before it had the parameter (12.8, 12.11). |
| `dive` | (1, 1, 0) | Whether a tip that has met no vessel when its life is over leaves its plane for the bed below. |
| `lumen_base`, `lumen_sd`, `ripple` | 0.95; (0.14, 0.10, 0.10); 0.11 | The lumen of a grown vessel in capillary lumens of the eye, how it varies between the vessels of a bed and along one vessel. |
| `vessel_lumen_sd`, `lumen_clip` | 0.10; (0.62, 1.45) | How the lumen varies between the capillaries that no bed grew (those of the terminal ring, between beds and of the nerve fibre layer), and the two factors within which the own number of every capillary is held, of a grown one as of one that a rule lays. |
| `a1`, `a2`, `a3`, `v1`, `v2`, `v3` | 1.22, 1.58, 2.2; 1.42, 1.75, 2.9 | Lumens of the arterioles and venules that a rule lays, in capillary lumens. With side trees `v3` is not read, and `a1` and `v1` are those of the ties of bare terminals and of the ends of the capillaries of the nerve fibre layer that stand on a drawn vessel (12.15). |
| `artery_fed_straight`, `venous_kinds` | 0.21; (0.33, 0.25, 0.155, 0.18, 0.05, 0.025, 0.01) | Which beds a pathway feeds or drains (12.6). |
| `artery_on_top` | (0.77, 0.62) | Share of the crossings at which the artery lies above the vein, temporal and nasal of the centre of the disc. |
| `foveal_dip` | (0.17, 0.03, 0.27, 0.75) | The superficial bed is asked for less in a band outside the avascular zone: by 17 % at most, 0.27 mm outside the outline. |
| `warp_um`, `sinuous` | 4.5 um; 0.05 | The waviness of the tissue, and the sideways swing of a vessel between two nodes as a share of its length. |
| `prune_reach` | 0.5 mm | How far across a branch on no way from an artery to a vein may be to go (12.9). |
| `tip_tie_reach` | 0.08 mm | How far from a terminal at which nothing stands the node of a bed may lie to which it is tied (12.9). |
| `sleeve_scale`, `sleeve_kept_um`, `sleeve_from_ring` | 1; (12, 20) um; (0.05, 0.15) mm | The zone without capillaries of the superficial bed beside an artery: its width in units of the trait `free_zone`, the lumens from which an artery has a part of it and the whole, and how far outside the avascular zone it begins and is whole (12.7, 12.15). |
| `side_trees` | 0 | Whether a field is built with the side trees of its eye and its three beds in lines (1) or without them (0); with `stems` 1 only (12.15). `octa_dataset` and the shipped specification set it to 1. |
| `side_tree_keep_um`, `side_tree_taper_um` | 18 um; (23, 26.7) um | Under side trees, in the place of `keep_um`: the lumen from which a vessel is kept, and the lumen that a kept vessel has at the most at its end and more for every mm from it (12.6). |
| `side_tree_end_turn_deg`, `side_tree_end_leave_deg` | 48; 125 | Degrees: an end of a kept vessel goes where its own course turns round by more than the first within about 0.3 mm, and whole where it leaves its vessel by more than the second from the way on of that vessel (12.6). |
| `side_tree_lost_taper_um` | 12 um | Where a branch went by one of these rules, its vessel keeps the lumen that it had and thins by this for every mm until it has that of its row. |
| `side_tree_knee_um`, `side_tree_knee_powers` | 1 um; (1, 1.05) | The knee about which the lumens of the drawn vessels are drawn apart, and the powers below and above it. |
| `side_tree_meander_um`, `side_tree_meander_lengths` | 30 um; (0.45, 1.0) mm | By how much, and in waves of which length, the drawn vessels wind, in an eye whose tissue that would fold by less (12.6); with 0 they do not. |
| `side_tree_course_mm`, `side_tree_course_um` | 0.05 mm; 32 um | The bending length of the elastic rods as which the courses of the drawn vessels are ironed after that, and the widest lumen of the vessels that are; a wider one keeps its course (12.6). With 0 mm none is. |
| `side_tree_bend_within` | 0.08 mm | How far along a vessel from its place a branch looks for a bend to leave from (12.15); with 0 it leaves at its place. |
| `side_tree_pull_um`, `side_tree_pull_mm` | 16 um; 0.11 mm | By how much a branch draws the vessel that it leaves to its side, and how far from that place its pull is felt: the corners of vessels at their branches (12.15); with 0 um there are none. |
| `side_tree_every`, `side_tree_every_branch` | 0.17 mm; 0.19 mm | From one small branch to the next along a side of a drawn vessel of 20 um, and along a branch. |
| `side_tree_shortest`, `side_tree_longest`, `side_tree_power` | 0.08 mm; 0.367 mm; 1.46 | How long the small branches are, and how much rarer the long ones. |
| `side_tree_run_low`, `side_tree_run_high` | 0.40 mm; 0.75 mm | Over what length the end of a drawn vessel of 20 um goes on, drawn between the two; a wider one goes farther (12.15). |
| `side_tree_fill_long`, `side_tree_fill_farthest` | 1.67 mm; 0.21 mm | The longest branch that fills a wide free place (0: none does), and how far from every vessel a place may stay. |
| `side_tree_end_lumen`, `side_tree_law`, `side_tree_widest` | 1.2; 4; 5.54 | The lumen of a side tree: at an end and at the most, in capillary lumens, and the power of the law between them. |
| `side_tree_farthest` | 1.4 mm | How far a side tree reaches from its foot at the most; `halo` is not below it. |
| `side_tree_rim_taut`, `side_tree_rim_deepest`, `side_tree_rim_wavy` | 0.15; 0.08 mm; 0.016 mm | How far the rim of the dark middle runs from the outline of the zone towards the chord between two vessels that arrive, how far inside the outline it may lie, and by how much it strays (12.15). |
| `side_tree_ring_farther`, `side_tree_ring_broken`, `side_tree_ring_lumen` | 0.035 mm; 0.1; 1.25 | How far outside the declared outline of the zone the vessels arrive, the share of the terminal ring that has no capillary, and the lumen of the ring, in capillary lumens. |
| `line_amount`, `line_between`, `line_uneven` | 0.75; (0.024, 0.2) mm; 0 | The distance of the lines of the superficial bed over one over the length that is asked for, what it is held between, and how uneven it is. They set where the lines lie; how much net stands follows from the gaps that are crossed as well (`line_gap`). |
| `line_steer`, `line_lean` | 6.4; 1.8 | How closely a line keeps to the direction of its place, and how much it slants towards the tip of a vessel where it leaves the wall. |
| `line_edge_calm`, `line_edge_calm_mm` | 0.6; 0.3 mm | The share of what the directions of the superficial lines stray from place to place that is missing at the avascular zone, and how far outside it that share has fallen to 0.37 of itself; with 0 they stray there as elsewhere. |
| `line_beyond_artery`, `line_beyond_vein` | 0.0185 mm; 0.0116 mm | How far before the wall of a vessel a line is cut, to stand on that vessel; before an artery that keeps a wider zone free it is cut at that zone and does not stand on it. |
| `line_dive_every`, `line_tip_mm` | 0.35 mm; 0.09 mm | How often lines on vessels of one kind alone leave the plane (0: they do not), and how far a capillary goes on from the end of a branch. |
| `line_lumen`, `line_edge_lumen`, `line_edge_lumen_mm` | 0.9; 0.5; 0.5 mm | The lumen of a line of the superficial bed in the open, in capillary lumens; by how much, relative, it is wider at the avascular zone, and how far outside the zone that has fallen to 0.37 of itself. |
| `line_gap`, `line_gap_most`, `line_gap_lumen` | 1.3; 0.028 mm; 1 | A round gap between the vessels of the superficial bed whose radius is above this share of the distance of its lines, or above this length and the same share of the distance that lines alone would need to hold what the bed is asked, is crossed by a fine capillary, and the lumen of one, in capillary lumens (12.15). With 0 for the first none is, as in the intermediate bed. |
| `line_gap_outside`, `line_gap_edge` | 0.35 mm; 0.055 mm | How near to the avascular zone a gap of the superficial bed stays open, unless its radius is above the second (12.15). |
| `line_lumen_along`, `line_lumen_tie` | 0.14 mm; 0.85 | How far along a line its strands share their lumens (0: every strand has one of its own), and how many times the lumen of a line a strand has that stands on a line at both ends (12.15). |
| `middle_line_amount`, `middle_line_lumen`, `middle_level_um`, `middle_edge_farther` | 1.8; 0.80; 12 um; 0.13 mm | Of the intermediate bed in lines: the distance of its lines, as `line_amount`, their lumen in capillary lumens, by how much the bed goes up and down in its thickness, and how far outside its inner edge its lines begin. |
| `downhill_from_mm2`, `downhill_reach` | 0.0016 mm^2; 0.9 mm | Of the deep bed in lines: from how much of the bed on that drains through a place a line runs there, on its way to the foot of a collecting venule, and how far from every crown a place drains nowhere, so that its lines are the ridges of a noise as those of the other beds are (12.15). With 0 for the first all are. |
| `downhill_road`, `downhill_weak`, `downhill_weak_mm` | 0.7; 0.3 mm; (0.3, 1.2) mm | What a mm along a branch of a crown costs such a way, in mm beside it; and how much more a small crown costs it: all of the second where its branches together are no longer than the first of the two lengths, nothing from the second on. |
| `downhill_edge_mm` | 0.16 mm | The width of the bell within which such ways turn along the inner edge of the bed. |
| `downhill_around`, `downhill_around_edge`, `downhill_around_edge_mm` | 0.75; 0.45; 0.25 mm | What a mm of such a way that leads round the fovea costs, in mm of one that leads straight towards it; the same at the inner edge of the bed; and the width of the bell in which the second goes over into the first outside that edge. With 1 for both no way is drawn out round the fovea. |
| `downhill_from_edge`, `downhill_from_edge_mm` | 2.5; 0.30 mm | How many times `downhill_from_mm2` has to drain through a place at the inner edge of the bed before a line begins there, and the width of the bell in which that fades outside the edge; with 1 a line begins there as elsewhere. |
| `downhill_hold_mm`, `downhill_hold_over_mm` | (0.03, 0.30) mm; 0.10 mm | Over what length the foot of a collecting venule holds the lines about it to the ways that lead to it, drawn between the two for every foot, more often near the first; and over what length beyond that it lets them go (12.15). |
| `downhill_free`, `downhill_free_deg`, `downhill_free_lengths` | 1; 35 degrees; (0.14, 0.45) mm | The share with which a line that no foot holds takes the direction that it would have in a bed without ways, in the sense that leads downhill; by how much that direction strays more than `deep_line_wander_deg` has it (standard deviation); and the wavelengths of that. With a share of 0 every line keeps to its way from where it begins. |
| `downhill_across` | 0.15 | The power of the cosine between that direction and the way downhill with which the share falls where the two are nearly square to each other; with 0 it does not fall. |
| `downhill_shortest_mm` | 0 mm | A way that has run less far as a line where it joins another, or where it ends, is left out; with 0 none is. |
| `deep_eyes_differ` | 0 | A switch. With 1, and with side trees, every eye has numbers of its own for its deep bed: each of the 25 entries of `bed_params.DEEP_OF_AN_EYE` at its first value or at its second, by a hash of the eye (12.15). |
| `deep_line_amount`, `deep_line_uneven`, `deep_line_steer`, `deep_line_edge_calm` | 0.9; 0.12; 4; 0 | Of the deep bed in lines: what `line_amount`, `line_uneven`, `line_steer` and `line_edge_calm` are of the superficial one; the last three are those of the intermediate bed as well. |
| `deep_line_wander_deg`, `deep_line_wander_lengths` | 14 degrees; (0.15, 0.45) mm | Of the two deeper beds in lines: by how much the lines stray from the direction of their place, or from that in which the bed drains there (standard deviation), and the wavelengths of that. |
| `deep_line_lumen`, `deep_line_lumen_sd`, `deep_patch_sd` | 0.9; 0.2; 0.18 | The lumen of its lines, in capillary lumens, and how it strays from line to line and, with that of the crowns, from place to place. |
| `deep_rim_wider`, `deep_rim_wider_mm` | 0; 0.8 mm | By how much, relative, the vessels of the deep bed, its crowns among them, are wider at the inner edge of its lines, and how far outside the edge that has fallen to 0.37 of itself (12.15); with 0 they are not. |
| `deep_drain_power`, `deep_drain_unit`, `deep_drain_held` | 0.18; 0.1 mm; (0.55, 1.9) | How a vessel of the deep bed is the wider the more of the bed drains through it: the power of the length that does, the length at which it is as wide as it was, and what the factor is held within (12.15); with a power of 0 it is not. |
| `deep_sway_sd`, `deep_sway_lengths` | 0.2; (0.12, 0.40) mm | Of the two deeper beds in lines: how the lumen of a vessel goes up and down along its way, the standard deviation of its logarithm and the wavelengths of that (12.15); with 0 it does not. |
| `deep_held_um` | (5.5, 12) um | Of the two deeper beds in lines, the crowns among them: no vessel is thinner or wider, whatever the factors of its lumen come to (12.15). |
| `deep_line_lumen_along`, `deep_line_lumen_tie` | 0.3 mm; 0.7 | Of the two deeper beds in lines: what `line_lumen_along` and `line_lumen_tie` are of the superficial one. |
| `deep_line_edge_lumen`, `deep_line_edge_lumen_mm` | -0.4; 0.2 mm | Of the two deeper beds in lines: by how much, relative, the lumen of a line is wider at the inner edge of its bed, or narrower where the number is below 0, and how far outside the edge that has fallen to 0.37 of itself (12.15). |
| `superficial_patch_sd`, `superficial_patch_lengths` | 0.06; (0.8, 2) mm | Of the superficial bed in lines: how its lumens go up and down from place to place, the standard deviation of their logarithm and the wavelengths of that (12.15); with 0 they do not. |
| `middle_patch_sd`, `middle_patch_lengths`, `middle_patch_lumens` | 0.1; (0.4, 1.6) mm; (0.22, 1.5) | Of the intermediate bed: how its lumens go up and down from place to place, the standard deviation of their logarithm, the wavelengths of that, and the least and the most times that it makes a lumen what it was (12.15); with 0 they do not. |
| `deep_line_gap`, `deep_line_gap_lumen` | 0.75; 0.52 | Of the deep bed in lines: what `line_gap` and `line_gap_lumen` are of the superficial one. Its gaps are measured by that share alone (`deep_line_gap_most` 0). |
| `deep_line_gap_outside`, `deep_line_gap_edge` | 0.35 mm; 0.06 mm | How near to the inner edge of the deep bed a gap stays open, unless its radius is above the second (12.15). |
| `pathway_lumen` | 0.6 | The share of their lumens that the arterioles and venules of the pathways have between the beds in a field with side trees; the capillaries between beds keep theirs. |
| `deep_edge_farther`, `deep_edge_wide`, `deep_edge_rough` | 0 mm; 0.13 mm; 0.1 mm | How far outside the inner edge of the bed its lines begin, how much farther beside the fovea than above and below it (12.15), and how uneven that is. |
| `deep_points_from_edge_mm`, `deep_crowns_from_edge_mm` | 0.15 mm; 0.06 mm | How far outside that edge of its lines the foot of a collecting venule and the landing of an arteriole lie at the least, and how far outside it the branches of a crown stay. |
| `crown_arms`, `crown_long`, `crown_trunks` | (2, 4); 0.16 mm; 1 | How many arms leave the foot of a collecting venule and how long one usually is, both in a crown of strength 1 (12.15), and the share of the crowns that have a trunk. No crown is planned with fewer than 3 arms. |
| `crown_fans`, `crown_unequal`, `crown_bend_deg`, `crown_widest` | 0.9; 0.8; 45 degrees; 1.46 | The share of the crowns that have their arms on one side of the foot alone, how unlike their strengths are, by how much an arm bends one way over 0.3 mm (standard deviation), and the most that a piece of a crown is wide as it is grown, in capillary lumens; what of it stands in a field `deep_held_um` holds. |
| `crown_longest`, `crown_clear` | 0.48 mm; 0.024 mm | How far from its foot a crown reaches at the most, and what it keeps from the next crown and its branches, but for a fifth of it, from each other; `halo` is not below three times the first and once the second. |
| `crown_lumen`, `crown_more`, `crown_venule` | 0.77; 0; 2.08 | In capillary lumens: a branch at its end, what a piece of a crown of strength 1 has more where much of the crown hangs on it (nothing: it is the wider for what drains through it), and the venule that goes up from a foot, in the place of `v3`. |
| `rpc_spacing_um`, `rpc_length_range` | (46, 0.065, 30) um; (0.25, 0.70) mm | Spacing across the fibres and length of the capillaries of the nerve fibre layer (12.10). |
| `haematocrit`, `artery_pressure`, `vein_pressure`, `demand_kernel` | (0.42, 0.36); 62 mmHg; 18 mmHg; 0.35 mm | The blood of a field (12.12). |

Three of the numbers of the rule of kept segments and stems are start values: `keep_radii`,
`stem_give` and `stem_tip_share` have not been set on the pattern of the beds, whose other
numbers were set with every row drawn (12.6). `label_um` (15 um) is read by no rule of a
build: it is the lumen from which a measurement counts a drawn vessel as labelled. One
number differs from the prototype's rules of a tip and is inert: `life` is one pair for all
beds, (12, 30) steps, where the prototype's deep bed had (10, 26), which nothing reads
because no tip of the deep bed leaves its plane. And one rule of a tip is the package's
own: `greatest_gap`, which the prototype did not have (12.8).

The parameters of the side trees and of the superficial lines were set together, on pictures and
with eight parameters of the layers (12.2) and the preset `plex_3mm_matched`, and are no
measurements; those of the two deeper beds in lines, of the ways and of the crowns were chosen by
searches over the settings of the deep beds and of the camera together, on numbers of four
published pictures of the deep slab of one device, by counts of these and by readers, AI vision
models, who put versions of the same eyes in the order of their likeness to them, and are none
either. Forty-one of all these numbers were set anew on 29 December 2026, by readers and beside
saved scans of the same device (12.15). None of them is read while `side_trees` is 0, and a field
without side trees is the same network whatever they are, but for its description, which names
every parameter of the beds with its value.

### 12.6 The plan of an eye, and what a network draws of the node table (`wiring.py`)

The node table of an eye holds its two trees down to twigs that are hardly wider than a
capillary. A network has to know of these trees which of their vessels it draws, where a
tree ends in the beds, which beds such an end feeds or drains and how much blood passes
there. That is the **plan** of the eye: `wiring.eye_plan(state, nodes, params, layers)`
makes it once, of a growth state and its node table and before any field. No field enters
it, so every field of an eye reads the same plan, and a plan that is made once serves every
field (`capillaries.network(..., plan=plan)`). For the default eye it takes 0.9 s, with side
trees some 5 s, and up to 14 s on a busy machine.

**The drawn table** is what a network draws of the node table, and all that the beds know of the
trees. A rule makes it (`DrawnRule`): a rule may leave rows of the node table out and may lay
rows of its own on segments of the node table, never wider than the segment; it moves nothing
and adds no course that the node table does not have. The third rule below is an exception: it
moves the vessels, and a row of its can be wider than its segment, but never wider than the row
on which it hangs. A table that breaks this is refused by the name of what it breaks and its
first row. The package has three rules, and the parameters `stems` and `side_trees` say which a
plan takes.

- **Kept segments and stems** (`drawn_table`, `stems` 1, the default). The *average lumen*
  of a row is the lumen that its segment would have in an eye of average caliber: its lumen
  over the trait `caliber` of the eye, and for a vein also over `vein_to_artery`. A root is
  kept, and any other row is kept when its parent is kept and its average lumen is at least
  the cut at its place: 15 um within 0.8 mm of the fovea, 23.5 um beyond 1.2 mm, linear
  between. A kept row is the row of the node table, with its place, radius, type, tissue
  site and flow to the last bit; 23.5 um is the caliber of the thinnest vessel that a
  fundus photograph shows (`geometry.twig`, section 6), so every vessel that such a
  photograph shows is kept as it is. A row that is not kept and whose parent is kept begins
  a **stem** at the node of its parent, with the flow that its segment has in the node
  table. The stem follows the course of the node table and hands blood to the beds on its
  way: what is left falls by 1.2 mm^2 of tissue per mm of stem (`stem_give`). At a fork of
  the node table the blood that is left is shared among the children as the node table
  shares its flow, and each goes on as a branch of the stem. A branch ends where its blood
  is half of what the stem began with, by the share of the branch (`stem_tip_share`):
  inside a segment if need be. A branch of which less than 8 um would be drawn is not
  drawn, and a stem is cut into rows at most 25 um apart. The lumen of a row of a stem is
  that of the law of lumen against flow of the eye for the blood that is left there: the
  law is read from the node table itself, for arteries and for veins, and is never below
  the capillary lumen of the eye. What the node table has beyond the end of a stem is not
  drawn; its tissue is supplied through the beds.
- **Every row** (`every_row`, `stems` 0) draws every row of the node table as it is.
- **Under side trees** (`drawn_with_side_trees`, `side_trees` 1 with `stems` 1) the drawn vessels
  are kept segments and stems as well, of vessels that wind and that thin where a side tree goes on
  from them (12.15). In this order: the lumens of the node table are drawn apart about a knee
  (`side_tree_knee_um`, `side_tree_knee_powers`), by powers above 1 thin vessels thinner and wide
  ones wider, held within `side_tree_held_um`. Every row is moved by one smooth map of the plane
  (`Meander`), by which the vessels wind: it is displaced by two smooth noises of the tissue of
  `side_tree_meander_um` each in the root mean square, or of less in an eye in which that would be
  too much (below), which fade to nothing towards the avascular zone and the nerve head. Then the
  courses of the vessels with a lumen of at most `side_tree_course_um` are *ironed* (below). Kept
  is what has an average lumen of `side_tree_keep_um`, near the fovea as far from it. An end of a
  kept vessel goes for one of four reasons, and no stem begins in its place: it runs into a wider
  vessel of the other type (the stretch at its tip goes that lies nearer to it than
  `side_tree_end_apart`); its own course turns round, by more than `side_tree_end_turn_deg` within
  about 0.3 mm (what lies beyond the turn goes); it leaves its vessel backwards, by more than
  `side_tree_end_leave_deg` from the way on of that vessel; or it runs beside another of its own
  type (for these two it goes whole, and so does an end of which less than 0.25 mm would stay). An
  ordinary branch stays, also one that leaves its vessel square. Where a branch went, nothing
  leaves the vessel any more, so the vessel keeps the lumen that it had: the widest row that goes
  on from there begins with it and thins by `side_tree_lost_taper_um` a mm until it has the lumen
  of its own row, and a row that is wider so is wider than its segment. A kept vessel is at the
  most as wide at its end as the first of `side_tree_taper_um`, and wider by the second for every
  mm from it; and at the avascular zone as `side_tree_zone_um`, and wider by
  `side_tree_zone_rise_um` for every mm outside it. Then come the stems, by the rule above, and the
  main stem at the end of a kept vessel begins with the lumen of that end, so that no vessel
  becomes thinner in one step. The corners that the vessels have where branches leave them are no
  part of this rule: a field makes them last (12.15). In eye 12, whose node table has 61,698 rows,
  29,663 rows are kept, 7,972 are of 2,580 stems, and 816 ends went: 294 ran into a vessel of the
  other type, 493 turned round or left their vessel backwards, and 29 ran beside another. 736 rows
  are wider for a branch that went.

Vessels that do not cross in the node table do not cross where that map brings them, as long as
it is one-to-one. It is, as long as the displacement changes by less than 1 mm a mm. With the
defaults it would change by 0.88 to 1.17 at the most in 36 eyes, and by 1 or more in 17 of them.
So where it would change by more than 0.95 at a row on the finely meshed part of the retina, where
alone a field can lie, the displacement of the eye is made smaller as a whole, until it changes by
that there (`Meander.eased`), as in 32 of the 36. What is left of `side_tree_meander_um` stands in
the description of a network (`drawn.meander.um`): 25 to 30 um in eleven eyes. Numbers with which
the displacement would change by more in every eye are refused with the parameters. The pieces
between two rows are straight, so vessels that nearly touch can change sides all the same, and
beyond the finely meshed part the displacement changed by up to 1.05. A row of the eleven eyes was
moved by 0.10 to 0.15 mm at the most, by the map and the ironing together; 0 pairs of arteries or
of veins came to cross, and of 1,475 crossings of an artery and a vein 6 went and 4 came.

Until 27 December 2026 the map did more: it turned the vessels about the fovea, away from the
horizontal, and by eddies about places of the tissue. Both were devices against a fault of the
eyes of that time, whose larger vessels ran straight at the fovea and close together temporal of
it, where those of real eyes sweep in from the side of the disc and run across the horizontal
there. The eye itself has that now (4.2), and the two devices are gone.

**The ironing** (`wiring.ironed`). A vessel of the growth engine follows the edges of its tissue
mesh, and the geometry of the node table pulls a wide one straight over 0.4 mm and more but lets a
thin one keep its corners (section 6). In a picture of 3 mm such a vessel is a row of straight
pieces. Before anything is kept or thinned the vessels with a lumen of at most
`side_tree_course_um` are therefore laid anew, each as an elastic rod of the bending length L =
`side_tree_course_mm` that the tissue holds where the map has brought it: of all places those with
the least sum of h d^2 over the rows, d being how far a row lies from its place and h half of the
length of the segments that meet there, and of L^4 (t' - t)^2 / l over the rows of such vessels, t
and t' being the directions of the segments before and beyond a row and l their mean length. Beyond
a row the course goes on in its widest child, and in the straightest of those alike, so it is
smooth on the main way through a fork, and a side branch hangs on it by a hinge. A zigzag of the
wavelength w keeps 1 / (1 + (2 pi L / w)^4) of its height: 1 % over 0.1 mm, 14 % over 0.2 mm, 72 %
over 0.4 mm. A root, what lies on the nerve head and every wider vessel stay where they are, and
the thinner ones that leave a wide one do not pull it. (Where they did, with an L of 0.12 mm, a
branch, which is stiff, drew the row of the wide vessel on which it hangs aside, by up to 82 um: in
eleven eyes of before 439 rows of vessels wider than 32 um within 3 mm of the fovea then turned by
more than 60 degrees from one segment to the next, and 296 did where the map had brought them,
nearly all of them where a branch leaves.) Where the balance would make two vessels of one type
cross, or bring a row into the avascular zone, the rows there fall back to their places and those
beside them half the way, by a row more in every round until none does. It is one sparse linear
system, solved directly, and takes about a second for an eye. In eleven eyes the thinner rows were
moved by 1.3 to 1.6 um in the median and by 38 um at the most. In two of them one pair of arteries
or of veins would have crossed, and none did after 7 rows had fallen back or gone half the way. An
artery and a vein may come to cross, or cross no more; of the kept vessels of the two grown eyes of
the tests 105 and 121 pairs do by the map alone, and 109 and 126 when they are ironed.

The numbers of now were chosen by readers beside saved scans ([validation.md](validation.md),
section 7.12): the vessels wind farther, by 30 um in waves of 0.45 to 1.0 mm where it had been 12
um in waves of 0.28 to 0.7 mm, and L is 0.05 mm where it had been 0.12, so that thin vessels keep
more of their corners. The numbers of before were set on pictures, of the eyes of before, and what
follows is of them. Between two branches the larger vessels of four published pictures of the
superficial slab turn by more than 80 degrees within 0.12 mm at 0.036, 0.023 and 0.010 places a mm
(vessels traced at three levels of brightness), those of nine eyes of the model at 0.054, 0.058 and
0.018 without any ironing and at 0.043, 0.019 and 0.023 with it; by more than 60 degrees they turn
at 0.090, 0.046 and 0.029 places in the published pictures and at 0.086, 0.045 and 0.030 in the
nine eyes. That wide vessels keep the corners that they have was chosen by 112 numbers of the
texture of a picture, the energy, the unevenness and the directions of its structures of 20 to 320
um: the larger vessels of published pictures are no smooth arcs either, and with vessels of every
width ironed the structures of 0.1 to 0.3 mm of a picture kept one direction at a place where those
of the published pictures have others beside it.

For the default eye the node table has 61,285 rows. With kept segments and stems the drawn
table has 41,377: 26,343 kept rows and 15,034 rows of 3,251 stems. The pattern of the beds
and its numbers were set with every row drawn, and the reference test builds with it
(12.13); the rule of kept segments and stems was chosen afterwards, on pictures of six eyes
of the prototype, because with every row drawn a macula shows long straight vessels of 15
to 23.5 um that pictures of real eyes do not show. It is the default with what it misses
(section 10, the capillary beds, items 1 to 3), and with three numbers that have not been
set on this pattern (12.5). Every test of a field with grown beds holds under both rules.

**Terminals, twigs and pathways.** A terminal is a row of the drawn table that has a parent
and no child. Its twig is the last unbranched stretch of its tree: the terminal and, going
upward, every row that has one child and is no root, up to the first row that has two
children or more or is a root, which is not part of it. A **pathway** is a terminal with its
twig and the vessels that will tie it to the beds; there is one for every terminal, 3,333 in
the default eye and 3,601 with every row drawn. Its kind is the letters of the beds that it
feeds or drains, of S (superficial), I (intermediate) and D (deep). An arterial pathway
feeds the superficial bed and goes on to the intermediate one (SI), or dives to the
intermediate bed straight (I), which 21 % do (`artery_fed_straight`). A venous pathway
drains the superficial bed alone (33 %), the superficial and the intermediate (25 %), all
three (15.5 %), the intermediate and the deep (18 %), the intermediate alone (5 %), the deep
alone (2.5 %) or the superficial and the deep (1 %; `venous_kinds`); then every venous
pathway whose terminal has no pathway that drains the deep bed within 0.45 mm of it
(`deep_cover`) drains the deep bed as well. A pathway that drains the deep bed has a place
within 0.26 mm of its terminal where its collecting venule begins, and such beginnings that
are nearer to each other than 0.40 mm move apart.

**Flow.** What leaves an arterial tree at a row, or enters a venous one, is the flow of the
row less that of its children. Every row hands it to the terminal beyond it, away from the
root, to which the way along the tree is shortest; what a terminal is handed is the flow of
its pathway. Both are scaled so that the arterial roots together carry the blood flow of
the eye, the trait `blood_flow` of the layer model (0.69 mm^3 per second, 41 uL per minute,
in the default eye), and are given in mm^3 per second.

**Three draws of the tissue** go with the plan because they belong to the eye and to no
bed: which vessel lies on top where an artery crosses a vein (`artery_on_top`: the artery
with a share of 0.77 temporal of the centre of the disc and of 0.62 nasal of it, by a hash
of the cell of 20 um that holds the crossing), the waviness of the tissue (`warp`: two
smooth noises with wavelengths of 0.045 to 0.14 mm, by which every node that is not drawn
is displaced) and the four numbers of the course of a vessel (`course_draws`).

A terminal is named by its vessel type and its tissue site or, where its row has no site,
by its vessel type and the 1 um cell of the node of the segment on which it lies; never by
the number of a row. Two things in a plan follow the order of the rows of the drawn table,
which is a function of the eye and not of a field: which venous pathways get the deep bed
added, and which terminal is handed the blood where two ways are exactly equal.

A plan says where every row of the node table stands in the networks of its eye and how wide it is
there (`EyePlan.x`, `y`, `radius`): without side trees that is the node table, with them it is the
outcome of the third rule, from which the corners of the vessels at their branches move a network
once more (12.15). It also keeps what is made once for its eye by whoever builds fields on it:
`EyePlan.kept(name, make)` gives what stands under a name, and calls `make` for it the first time
alone. The module of a field keeps the side trees of the eye so (12.15), which a plan itself knows
nothing of. The plan of one seed is held as it is (`THE_PLAN_OF_THE_SEED`,
`tests/test_retina_wiring.py`, 79 tests), and the three rules by the 149 tests of
`tests/test_retina_drawn_table.py`.

### 12.7 What the beds read in a box (`fields.py`)

A bed is grown by rules that know nothing of the retina (12.8): what the tissue is like
where a tip stands, growth is told by functions of the place. `fields.py` makes those
functions for one box of one eye, of the plan and of the layer model. The box is the built
box of a field, x0, x1, y0, y1: the field with its margin and its halo (12.11). The beds
are grown on that box widened by 0.08 mm on every side.

**The drawn vessels** (`drawn(plan, box, params)`). The segments of the drawn table both of whose
rows lie within 0.25 mm of the box are cut into straight pieces of at most 12 um (`tree_piece`).
Whoever asks can name segments that are taken as well, wherever their rows lie (`also`): a field
with side trees names those on which the trees of its box stand, since the map that moves its
drawn vessels can draw two rows far apart (12.6). Every node gets its depth: that of a vessel of
its caliber (`Layers.vessel_depth`, 12.2), and more where it passes under a vessel of the other
type. Where an artery crosses a vein the plan says which of the two lies on top; about a crossing
with the vein on top the artery goes under, and everywhere else a vein goes under an artery, by
both radii and a gap of 2 um between the walls (`crossing_gap_um`). An artery keeps the
superficial bed away by a **sleeve**: its radius and the clearance of the eye (the trait
`free_zone`, 30 um in the median eye), wider and narrower along the vessel by a noise of the
tissue. An artery has no sleeve up to a lumen of 12 um and the whole from 20 um, a twig from 15 to
20 um, none within 0.05 mm of the outline of the avascular zone and the whole from 0.15 mm; a vein
has none.

**What a bed is told** (`BedFields(plan, drawn, box, params)`), for the superficial, the
intermediate and the deep bed, as functions of the place:

- `length`: the mm of vessel per mm^2 that is asked of the bed, `Layers.bed_length` times
  the patchiness of the bed (a noise of the tissue with wavelengths of 0.25 to 0.7 mm and a
  standard deviation of 12 % in the logarithm) and, for the superficial bed, less in a band
  outside the avascular zone (`foveal_dip`).
- `axis`: the direction to which the tips of the bed lean, with its coherence: the
  weighted mean of an orientation that is the tissue's own, of the direction from the
  nearest drawn artery to the nearest drawn vein within 0.3 mm (superficial and
  intermediate bed), of the direction round the fovea near the inner edge of the bed, and,
  in the deep bed, of the direction to its collecting venule, turned by a swirl of up to 30
  degrees that is one way for each venule.
- `depth`: the superficial sheet where the layer model has it, lowered under a drawn vessel
  so that a capillary passes below its wall with a gap of 2 um; the deep bed where the layer
  model has it. The intermediate bed is **one net on two levels** (`intermediate_depth`): a
  junction lies on the upper or on the lower level by a hash of its 1 um cell and a strand
  by a hash of its name, the two levels at 0.8 of the half thickness that the layer model
  leaves the bed above and below its middle, and a vessel reaches its own level over 25 um
  from a junction of another.
- `barrier`: what the bed may not enter, with a margin before it: the nerve head from 0.98
  disc radii inward (all beds), the sleeves of the arteries and the avascular zone from its
  declared outline inward (superficial bed), and for a deeper bed its own inner edge, which
  is ragged by a noise of the tissue (a standard deviation of 20 and 22 um), and the zone
  with 15 um about it.

The length and the axis are read on a square lattice of 20 um at absolute coordinates
(`axis_pitch`): the value at a place is that of the centre of the cell that holds it, so
that a place reads the same number in every box.

**The rules of the fovea.** The avascular zone and the inner edges of the two deeper beds are
closed lines about the fovea, each read as the radius of its polygon in a direction
(`Layers.inner_edge`). The rules that read them (the barrier of the zone, the edges of the deeper
beds, the dip of the superficial bed, the pulls along and round the edges, the end of a sleeve
before the zone) are neutral farther than 0.75 mm outside the line. A box applies them when it
comes nearer to the fovea, in both coordinates, than the widest of the three lines and those 0.75
mm (`BedFields.near_fovea`); a box that does not is the same tissue. The prototype applied them
within a fixed 1.3 mm: that the reach follows the eye is a rule of the package that the prototype
did not have. It acts outside the three fields of the reference. The lines of the three beds of a
field with side trees (12.15) are told in every box how far outside the edge of their bed they
lie: they lean round the fovea over a way that is longer than these rules reach
(`line_around_mm`, and `deep_line_around_mm` of the intermediate bed; the lines of the deep bed
turn along its edge by `downhill_edge_mm`), and those of the deeper beds begin some way outside
the edge, which the parameters can put farther out as well.

**What side trees change.** The fields read no parameter of the side trees. The lines of a field
that is built with them (12.15) do not ask what they may not enter; they are told how wide the
zone beside every artery is that stays free of them, and `BedFields.free_beside_an_artery` says it
for a place and a lumen: the width of the sleeve beyond the wall, by the same clearance, the same
lumens of 12 and 20 um and the same distances from the line about the fovea. It is the same for a
drawn artery and for one of a side tree. That the vessel is a twig does not matter here, and
neither does the depth at which it runs. A field with side trees tells the fields two things. The
*rim*, the line from arrival to arrival about the fovea, takes the place of the declared outline
of the zone (`BedFields.set_rim`): the superficial bed ends there. And the side trees of the eye
(`BedFields.set_side_trees`, the two ends of every piece): the length of the pieces whose middle
lies in a cell of the lattice of 20 um, over the area of the cell and smoothed by 18 passes of the
weights 1, 2, 1 over 4 along x and then along y, is taken off what is asked of the superficial bed
there, never below 0, and the dip outside the zone (`foveal_dip`) is left out. The pieces are
those of the whole eye and the lattice lies at absolute coordinates, so a place is asked the same
number in every box, to the last bit, and the arithmetic is held bit for bit. And where the
intermediate bed is laid in lines `BedFields.intermediate_depth_in_lines` holds it: at the depth
of the layer model and so much deeper or less deep as it is told, but never outside the thickness
of the bed less `icp_keep_um` at either limit; where the layer model has the bed on the single
sheet of the foveal slope all of that gives way to the sheet, as it does for a grown bed. With the
layers of side trees it is nowhere there (12.2). And `BedFields.ended` says where a deeper bed has
ended towards the periphery: where less than `least_length` is asked of it, farther from the fovea
than the rules of the foveal slope reach (the second number of `foveal_reach`, 1.5 mm). It answers
for a place outside the box as for one in it, and so does `BedFields.exists`, whether a deeper bed
can have the place of a pathway somewhere.

The drawn vessels and the fields of one seed are held as they are (`THE_FIELDS_OF_THE_SEED`,
`tests/test_retina_fields.py`, 89 tests).

### 12.8 The growth of one bed (`beds.py`)

A bed is not laid out, it grows: the superficial, the intermediate and the deep bed of every field
but one with side trees, whose beds are laid in lines (12.15). `beds.grow_bed(key, bed, box,
length, depth, barrier, axis, places, params, lumen, plateau, ...)` makes one bed in a plane of
what it is told: how much capillary is asked for at every place, where the bed lies in depth, what
may not be entered, the axis that tips lean to, and the **places** at which the bed meets what was
laid before it (12.9). The module knows nothing of the retina and imports `tissue` alone.

- **Seeds.** Tips leave nodes that stand before growth: the places, and seeds on a lattice
  of 20 um that is fixed in the tissue, of which no two are nearer than 0.45 over the root
  of the number asked per mm^2. That number is `seed_c` times the square of the length for
  which growth is driven, and growth is driven for `drive` times the plateau of the bed
  times (what is asked over the plateau) to the power 1 / `response`: the length that growth
  leaves does not follow the length that it is driven for one to one, and these two rules
  per bed set what stands where the layer model asks for its plateau. Where less than 3 mm
  per mm^2 is asked, a bed has no seed (`least_length`). A seed sends two tips along the
  axis of its place, and a share of the seeds a third across it.
- **The clash of the candidates, and their greatest gap.** The seeds are chosen by a clash
  (`seeds`). The point of a cell of the lattice is a candidate when a hash of the cell is
  below what is asked at its place. A candidate keeps others away as far as its *gap*, 0.45
  (`hard`) over the root of the number asked per mm^2 at its place: one goes when a
  candidate of higher rank, another hash of its cell, lies nearer than half the sum of the
  two gaps, whether or not that one stays itself. Of the candidates that the clash leaves,
  those where the bed does not stand, in what is barred or on a place are sorted out, after
  the clash: a candidate that can be no seed has kept others away all the same. The gap
  grows as less is asked. Where a bed is asked for exactly `least_length` it would be 1.8
  mm in the superficial, 2.8 mm in the intermediate and 1.2 mm in the deep bed, and it has
  no upper end: where next to nothing is asked it would be metres. The gap is therefore
  held at `greatest_gap`, 0.5 mm, which it comes to where the superficial bed is asked for
  less than 6.1 mm per mm^2, the intermediate bed for less than 7.7 and the deep bed for
  less than 5.9 (their plateaus are 26.9, 23.6 and 21.7). Two candidates that clash are
  then nearer to each other than 0.5 mm, whatever is asked, so the seeds of a box are those
  of every larger box as far as they lie farther inside the lattice of the box than that
  (12.11). Where a gap is held, the clash takes fewer candidates than were drawn for it,
  and more seeds stand than are asked for there: at the most as many as were drawn, 1.59
  for every seed that is asked. With `greatest_gap` 0 no gap is held, which is the rule as
  the pattern of the beds was built and measured (12.13).
- **Rounds.** In each of 24 rounds every tip that is alive does the same, and all do it at
  the same time: it fuses with a vessel that its filopodia find within 24 um in front of
  it, or it turns a little, towards the axis and by a wobble of its own, and advances one
  step of 10 um; now and then, and where its side is free of vessels, it leaves a branch.
  A lattice of 12 um holds at most one node per cell. Half way, tissue that is still far
  from every vessel sends out tips of its own, the second wave. After the last round a tip
  that is left fuses with what is near it, or ends.
- **Between the beds.** In the superficial and in the intermediate bed a tip has a life of
  12 to 30 steps; one that has met no vessel when its life is over leaves the plane for the
  bed below, where that bed stands, and its end is a place from which the bed below grows
  (`dive`). A tip of a deeper bed that arrives at the inner edge of its bed joins a vessel
  of a bed above that is within 0.05 mm.
- **What a bed loses.** What growth leaves is a graph of nodes and straight pieces. Nodes
  that agree to 1e-7 mm are one, a crossing gets a node, blind ends regress, a mesh below
  600 um^2 loses its longest side (`tiny`), and a junction of four becomes two junctions of
  three. Each of these steps is a function of its own (`resolve_crossings`, `regress`,
  `split_junctions`, with `chains` and `faces`).
- **Lumens, kinds and names.** The lumen of a piece is that of the eye times `lumen_base`,
  times a number of its strand that is held within the two factors of `lumen_clip`, times
  a ripple along it, times what it gathers: a piece on a way to a draining place, or from a
  feeding place, is wider by the length of bed that it gathers from, up to 1.75 capillary
  lumens on the draining and 1.3 on the feeding side. A
  piece that is wide enough from the feeding side is an arteriole of the bed, one from the
  draining side a venule, the rest are its capillaries; the first steps of a vessel that a
  pathway sends into the bed are a vessel of that pathway. The innermost capillary of a bed
  in a direction from the fovea, within 0.08 mm of the inner edge, carries the role of the
  terminal ring in the superficial bed and that of an innermost capillary in a deeper one.
  The name of a piece is a hash of the 1 um cell of its middle; it is not unique, so
  strands are numbered with `chains` and never by a name alone.

Two things make the same tissue of every field that holds a place. Every choice is a hash
of whole numbers that name something in the tissue: the cell of a lattice, the name of a
tip, the number of a branch or of a step. And every order is an order of the tissue: nodes,
tips and pieces stand in the order of their creation, and where a rule needs the first of
several it is the first in that order, or the one of the highest rank, which is a hash. A
place then holds the same bed in every box that holds it with room to spare. For the seeds
that room is the greatest gap, by construction; for growth and for what becomes of a grown
bed it is measured (12.11).

The 231 tests of the module hold the steps one by one on graphs drawn by hand and, as they are,
four grown beds and three whole beds (`THE_BEDS_OF_THE_TISSUE`, `THE_BED_OF_THE_FIELD`,
`THE_BEDS_OF_AN_EYE`); where the reference is cached, growth is held to the prototype's round by
round. The greatest gap is held on tissue that is made up so that a bed fades in it: a candidate
2 mm away takes a seed out that nothing else takes out, and does not with the gaps held; and the
seeds of a box are those of a larger box as far as they lie farther inside its lattice than 0.5
mm, under the keys of five eyes, on two kinds of such tissue and for two pairs of boxes each,
where without a bound five of those twenty cases have a seed that the larger box decides
otherwise. The greatest gap is a rule of the seeds alone: the places of the second wave of a
bed, with the distances within which they want a vessel, are held to be the same whatever it is.
On a field of a grown eye the greatest gap is held by a test of the fields (12.11).

### 12.9 Where the beds meet the trees (`places.py`)

The seeds are a bed's own. Everything else that stands before growth is a place, and the
places of a field are made bed after bed: `superficial_places`, `intermediate_places` and
`deep_places`, each of the plan, of the drawn vessels and of the fields of the box, the
second and the third also of the ends of the tips that left the bed above. The pathways of
a field are those of the plan whose terminal lies in the built box and is a node of its
drawn vessels; one whose terminal lies within 1.02 disc radii of the centre of the disc is
on the nerve head and has the kind S there, whatever the plan drew.

- **The superficial bed** meets the trees on their twigs. Of a pathway whose kind holds S,
  rows of its twig within 0.3 mm of the terminal are places with two tips, as many as the
  density of the bed there leaves, and no feeding place within 0.10 mm of a draining one
  (`twig_reach`, `apart`, `points`). A drawn vein of 15 um and more takes capillaries
  directly at a share of its nodes (`spare_drains`), a twig thinner than 15 um anywhere
  along its last 0.3 mm, and so does a twig that comes within 35 um of the avascular zone.
  The **terminal ring** is a chain of capillaries on the outline of the zone that the layer
  model declares, 1.5 um outside it: one node about every 10 um, at least 24, with one
  lumen for every six nodes and a vessel that leaves it outward about every 0.11 mm. Every
  field that holds a piece of the ring writes the whole chain into its description
  (`outline_mm`), which is the label of the avascular zone; a field with side trees writes
  another line (12.15).

  Two limits of these rules are the prototype's and are kept (12.13). Places can stand at
  one point. A node of a venous twig of 15 um and more can be listed twice, as a row of its
  twig with two tips and as a vein that takes capillaries directly with one: none and one
  such node in the 3 mm fields at the fovea of the eyes 11 and 12 with every row drawn, one
  and four with kept segments and stems. And with every row drawn, where an artery and a
  vein of the node table cross, a node of each can be a place: 19 and 25 such pairs in the
  same two fields, none with kept segments and stems. Of the places at one point only the
  one that is listed first gets a node of the bed, so a capillary that comes to such a point
  joins the vessel of that place: the vein in 16 of the 19 pairs and in 20 of the 25, the
  artery in the others. The second limit: the distance along a twig is summed from row to
  row over the rows that are nodes of the built box, so a twig that leaves the box and comes
  back is measured straight across what lies outside.
- **The intermediate bed** has the ends of the tips that left the superficial bed, a
  draining place beside the terminal of a venous pathway and a hub beside that of an
  arterial one. A place of a pathway sends arms: tips whose first steps are a vessel of the
  pathway, three arterioles of 85 um at a hub and two venules at a draining place.
- **The deep bed** has the ends of the tips that left the intermediate bed, the collecting
  venules, each a chain of draining places in the plane of the bed from where the plan lets
  it begin to the foot of its ascent, and the one or two places at which an arterial
  pathway lands. `deep_places` tells the fields of the box where the deep bed is drained,
  so that the axis of that bed can lean to its venules.

**The vessels between the beds** are laid when the three beds stand (`capillaries.py`).
Where a tip changed beds, a capillary joins its end to the node that its arrival became.
Of a venous pathway a venule runs from its place in the intermediate bed to its terminal,
and one from the foot of its collecting venule to that place, or to the terminal; of an
arterial pathway an arteriole runs from the terminal to its hub and one from the hub to
every landing. A vessel is made only to a place to which a piece came in growth. Capillaries
between beds stand at nodes that a hash of the tissue chooses: 9 per mm^2 from the
superficial to the intermediate bed and 1.7 from the intermediate to the deep, 8.5 per mm
along the inner edge of a deeper bed, and 25 per mm^2 into the deep bed at nodes that lie
farther than 0.09 mm along the bed from where it is drained (`bridges`, `bridges_edge`,
`deep_inlets`).

**What lies on no way goes** (`dead_branches`). A vessel that is not drawn belongs to a
network when it lies on a way, without a repeated node, from a drawn artery to a drawn
vein. The rule finds the part of the graph that does, by its blocks; everything else hangs
on that part like the branches of a tree. A branch goes when the box that holds its nodes
is at most 0.5 mm across its diagonal (`prune_reach`); a wider one is left standing and is
listed in the description. The rule has that bound so that what it decides of a vessel
depends on the tissue within 0.5 mm of it and on nothing farther, which lets two fields
decide alike. In the 3 mm field at the fovea of the default eye 402 strands go, the widest
branch among them 0.46 mm across, which is 0.57 % of the length that is not drawn in what
is saved, and in what is saved nothing is left standing.

**The bed of the nerve fibre layer is part of that graph, and the rule takes no piece of it
and lists none as left standing.** The reason is the prototype's, which gives it where it
marks what may go (the module `wire` of the reference, 12.13): a rule on ways through
capillaries that run along the fibres for millimetres has no reach. With such capillaries
among what may go, 19 to 102 of their pieces in what was saved were decided otherwise when
the box was 0.3 to 0.6 mm smaller. The package keeps the rule as it is. The capillaries of
the rule that the package has are 0.25 to 0.70 mm long (12.10), and with them that count
was not made in the package: the reach of the rules (12.11) was measured with the bed left
as it is, and whoever lets it go at the removal, or decides on it by the blocks of the graph
at another step, measures the reach again.

So the sentence at the head of this rule, that a vessel belongs to a network when it lies
on a way, is no rule of that bed: a piece of it that lies on no way is not taken here and
stands in no list. Two narrower rules take what can be decided without the blocks of the
graph. The generator of the package lays no capillary whose two ends are joined to one node
(12.10), and the last step of a field takes, with the blind ends, a closed strand of pieces
of that bed alone (12.11). What these take lies on no way whatever stands about it. Both
were found in grown eyes before the two rules stood, in the built boxes of 49 fields of
nine eyes: the default eye as 3 mm at the fovea under both rules for what a network draws
and as 6, 9 and 12 mm under the default one, and the 44 fields of the eyes 2001 to 2008 of
the table of the reach in 12.11. In eye 2006, under the default rule, a capillary had both
its ends on one node, 1.95 mm nasal and 1.54 mm inferior of the fovea (23 pieces, 0.26 mm;
12.10). In eye 2003, with every row drawn, a second capillary had both its ends on one
node, on the nerve head; and two capillaries of that eye were joined to the same two nodes
of the superficial bed, at each of which the removal had taken its two vessels of that bed,
so that a ring without a junction was left, 61 pieces and 0.75 mm: the rule of the
generator lets such a ring be laid, and the last step takes it. The built boxes of the
other 45 fields, those of the seven other eyes and those of these two eyes under the other
rule, held neither.

The two eyes that the tests grow with the defaults are a tenth and an eleventh. The fields
that the tests build of the first (seed 12) held neither. The second (seed 11) held a third
capillary with both its ends on one node, under the default rule, 3.08 mm nasal and 0.79 mm
superior of the fovea: 9 points, its two ends 0.10 mm apart, with the lean 0 at every node
in reach of them and one node nearest to both. It lay in what tests that stood before the
two rules build beyond what they save: the field of 3 mm at the fovea of that eye,
built with a halo of 1.5 and of 2.0 mm (`tests/test_retina_capillaries_rules.py`), and its
field of 1.2 mm, built with a halo of 2.0 mm (`tests/test_vnv_capillary_report.py`). In
those three builds the rule of the generator now makes it none, and the networks of those
fields, built before and after without their blood, are the bytes that they were. A field
of 6 mm at the fovea of that eye saved it in its margin, 25 pieces and 0.31 mm, and loses
those pieces and nothing else; with every row drawn the fields of 3 mm and of 1.2 mm of
that eye held none. So three of eleven eyes held a capillary on one node, two of them under
the default rule, and one of the three a ring as well; how often a field holds either is
not known beyond these.

The last step takes what ends blind and, of that bed alone, closed strands, again and
again, and nothing else: what is then left of that bed on no way stays in the network and
is listed nowhere. A test states two such forms as the limits that they are
(`tests/test_retina_capillaries.py`): a part of that bed with a junction of its own that
hangs on one node, and a capillary of that bed on a dead branch that the removal leaves
standing because it is wider than the reach. No generator of the package lays a junction
of its own. Its capillaries can still meet in one: three of them or more that are joined to
one node at which the removal then takes every vessel of the bed below, as it took them at
the two nodes of the ring of eye 2003, where two capillaries met. With the two rules no
piece of that bed lies on no way in what the 49 fields save, by the search of
`capillary_anatomy.without_a_way` run over field and margin, which does not find a dead
branch that reaches the edge of what is saved.

**A terminal at which nothing stands** after the removal is tied to the nearest node of
the superficial bed within 0.08 mm, then of the intermediate, then of the deep bed
(`bare_terminal_ties`); one with no node in reach stays bare. Of the 58 bare terminals of
the built box of the 3 mm field at the fovea of the default eye 56 are tied.

**In a field with side trees** (12.15) no bed is grown from places. Of what `superficial_places`
lays the field reads the terminal ring alone, laid on the rim that the arriving vessels make, and
the pathways. The places of the intermediate bed are those of every field, made also where lines
left the plane, and points on which its lines stand; no arm leaves one. `deep_places` is told
where a line of the deep bed may stand and puts no foot and no landing anywhere else. A collecting
venule is its foot alone then: point 2 of its pathway, 14 um beside the terminal, wherever the
plan lets the venule begin, and none where no line may stand there. `feet_of_others` gives the
names of the other pathways of the eye and the feet that they have by the same rules, as far
outside the box as it is asked: the crowns at the border of a box are told them. Of the
capillaries between beds those at the inner edge of a deeper bed (`bridges_edge`) are not laid. A
bed in lines marks no node as one of its edge, so the parameter is not read there, and the edge
has the capillaries that the rest of its bed has. That was left so, because the look of these
fields was chosen without the others.

The places of one seed are held as they are (`THE_PLACES_OF_THE_SEED`,
`tests/test_retina_places.py`, 102 tests).

### 12.10 The bed of the nerve fibre layer (`nerve_fibre.py`)

The nerve fibre layer has capillaries of its own above the superficial bed: long vessels
that run with the fibres towards the nerve head. How they are best laid is the least
settled part of the beds, so this bed is made behind an interface. A *generator* is a
function that is given a `NerveFibreRequest` (what stands in a field when the bed is laid:
the eye, the built box, its drawn vessels in pieces, the nodes and pieces of its superficial
bed, and the nodes of drawn vessels at which blood may enter the bed or leave it where no
superficial bed is) and returns a `NerveFibreBed`: nodes and pieces of its own, joins that
tie them to what stands, a reach and a record of plain counts. A field takes the bed of
whatever generator it is given (`capillaries.network(..., nerve_fibre_bed=...)`). Every
generator is a function of its request, makes no random generator, lays the same at a place
in every box that holds it with its reach to spare, adds and changes nothing that it is
given, and names every piece and every join in the tissue.

`radial_capillaries` is the one generator of the package:

1. Candidates are the points of a process of 520 per mm^2 that is fixed in the tissue, each
   with a mark.
2. Across the fibres the capillaries lie 46 um apart, less in a thick layer and never nearer
   than 30 um (`rpc_spacing_um`). None are where the layer is thinner than 17.9 um
   (`rpc_from` of the layer model), their number is whole from 38 um, and 0.75 of it is
   asked for; none stand nearer than 0.55 disc radii to the centre of the disc.
3. A candidate goes when another with a lower mark lies beside it, inside an ellipse along
   the fibres.
4. Each candidate that stays is one capillary, 0.25 to 0.70 mm long, on one level between
   0.25 and 0.90 of the thickness of the layer, with a lumen of its own.
5. It is traced from the candidate both ways along the fibres in steps of 12 um, with a
   small swing to the side, and ends earlier where the layer has no capillaries, at the
   nerve head and 4 um before the wall of a drawn vessel of 30 um or more.
6. Each end joins a node of the superficial bed within 0.09 mm; where there is none, as on
   the nerve head, it is tied to the nearest drawn artery by an arteriole or to the nearest
   drawn vein by a venule, within 0.30 mm. Where both ends have nodes of that bed in reach,
   one end takes its node of the largest lean and the other its node of the least (the lean
   of a node is the way along the bed to where it is drained less the way from where it is
   fed), and of nodes of one lean an end takes the nearest. A capillary one of whose ends is
   neither joined nor tied is none, and so is one whose two ends are joined to one and the
   same node: it would begin and end at that node, where no blood runs through it.

It is a **first rule with known faults**, meant to be replaced by a rule in sheets behind
the same interface: its capillaries are parallel lines that stripe a superficial slab, they
run through other lumens and through drawn vessels, and what the layer model says of the
sheets of this bed (12.2) is not read. The reach that the generator states, 0.69 mm with
the defaults, does not bound what it reads: a capillary stands only when both its ends are
joined or tied, so what stands near one end hangs on what stands at the other, a whole
capillary and a tie away (12.11 has what was measured). In the 3 mm field at the fovea of
the default eye the bed has 9,995 pieces of radial capillary. One bed and the candidates
of one tile are held as they are (`tests/test_retina_nerve_fibre.py`, 116 tests), and the
last sentence of item 6 is held on made-up tissue: the same short capillary is none over
one node half way between its ends and stands over two nodes of one lean.

One more fault is of item 6. The rule of the largest and the least lean decides little
under the default rule for what a network draws (12.6), because there the lean is 0 at
most nodes of the superficial bed. Counted in the built box of one field, 6 mm of eye 2006
at (-0.080, 0.042), a centre as a scene of `octa_dataset` has it about the fovea (13.8):
the lean was 0 at 91 % of the nodes of that bed, and for 1,232 of the 1,649 capillaries
that were joined at both ends every node in reach of the two ends had one lean, so that
each end took its nearest node. One of those capillaries, cut short on both sides by the
walls of two branches of an artery, had one node nearest to both its ends, and both ends
were joined to it: 23 pieces, 0.26 mm of vessel, on no way from an artery to a vein. That
is the capillary that the last sentence of item 6 makes none, and the two numbers were
counted before it did. The fault itself is named here and not mended: where the leans say
nothing, an end still takes its nearest node.

### 12.11 One field (`capillaries.py`)

`capillaries.network(state, nodes, centre, side, params=None, layers=None, plan=None,
flow=False, nerve_fibre_bed=None)` builds the network of the square field with the centre
`centre` (x, y in mm) and the side `side` on the eye of a growth state and its node table,
and returns the nodes, the segments, the description and the layer grid that
`interchange.save` writes. `layers` is the layer model of the eye (`eye_layers(state,
layer_params)` without one), `plan` its plan, and `nerve_fibre_bed` the generator of that
bed.

**Where a field can lie.** The beds are grown on the fine mesh of tissue sites, which the
engine lays within an ellipse about the fovea (`plexus.fine_axes`, half axes of 11.2 and
8.8 mm). A field with its margin has to lie in that ellipse less 0.2 mm on either axis
(`fine_inset`), and `check_field(state, centre, side, params)` says whether it does. A
field of 12 mm at the fovea does; one of 12 mm about (2.4, 0), the posterior pole of a
dataset (section 8), does not, and is refused. Whether a field can be built with
parameters of the beds, as far as that is known without an eye,
`check_parameters(params)` says: it raises what a field raises of its parameters alone
(what `bed_params.parameters` refuses, a margin or a halo below 0, a longest piece that
is no length, and what a field with side trees refuses, 12.15), in the same words, builds
nothing and returns nothing. What the plan of an eye or the fields of a box refuse of the
parameters that they read, as a longest piece of a stem that is no length (`stem_piece`),
it takes: that is found where the plan or the fields are made.

**What is built and what is saved.** A field is built on its square, a margin that is saved
with it (0.4 mm) and a halo beyond the margin that is built and not saved (1.5 mm), so that
what is saved does not depend on where the field ends. In this order:

1. the plan of the eye, if none is given (12.6);
2. the drawn vessels of the built box in pieces, with their depth, their crossings and
   their sleeves, and what the beds read of the eye in the box (12.7);
3. the superficial bed: its places and the chain of the terminal ring (12.9), then its
   growth (12.8);
4. the intermediate bed, whose places are also the ends of the tips that left the
   superficial bed, and the capillaries where a tip changed beds; then the deep bed
   likewise;
5. the vessels between a terminal and its places in the beds, and capillaries between the
   beds at nodes that a hash of the tissue chooses (12.9);
6. the bed of the nerve fibre layer, by the generator that is given (12.10);
7. of two vessels between the same two nodes the one made first stays, and a vessel from a
   node to itself goes;
8. what lies on no way from a drawn artery to a drawn vein goes, if its dead branch is
   small; then a terminal at which nothing is left is tied to the nearest bed (12.9);
9. every vessel that is not drawn is cut into pieces of at most 12.5 um along its course: a
   smooth curve through its nodes, with a bow for a vessel between beds and a swing for
   every vessel; and every node that is not drawn is displaced by the waviness of the
   tissue, 4.5 um in amplitude;
10. what still ends blind goes, and with it a closed strand of pieces of the bed of the
    nerve fibre layer alone: one that begins and ends at one node, or a ring without a
    junction (12.9); the pieces whose middle lies in field and margin are the network, in
    the order of the format;
11. where it is asked for, the blood of the network is solved (12.12).

With side trees (`side_trees` 1) a field takes two steps more. Between 2 and 3 the side trees of
its eye in the built box come into the graph, and within 8, between the removal and the ties of
bare terminals, fine capillaries cross the gaps of the superficial bed that the removal opened. In
the place of 3 that bed is laid in lines between the trees, and in the place of 4 the two deeper
beds are laid in lines, those of the deep one as ways that lead to the crowns of its collecting
venules. At the end of 9 the vessels get corners where branches leave them. Every other step is
the step that it is without side trees (12.15).

Every vessel that is not drawn has a name in the tissue, an unsigned 64-bit number: a piece
of a bed that of its bed, a piece of the nerve fibre bed that of its generator, a
piece of a side tree that of the tree node at which it ends, a
vessel between beds or a tie a hash of its role and of the 1 um cells of its two ends. The
`strand` of a piece is the least name on its vessel between two junctions of the finished
network, shifted right by one bit, and the `pathway` of a piece the name of the pathway that
it was made for. The description of a network (12.4) has the whole anatomy of the node
table with the traits of the eye, the traits of its layers, the outline of the zone as it
was declared and the label of the zone (12.4), every pathway of the field with its kind
and its flow, the collecting venules, the crossings of an artery and a vein with the vessel
that lies on top, what the removal took out and left, the parameters of the beds and of the
layers in force, the provenance of the node table and, under `drawn`, the rule by which the
drawn vessels were taken. The description of a field with side trees has one key more,
`side_trees` (12.15); that of a field without them does not have it.

**The default eye.** Without side trees the field of 3 mm at the fovea of seed 123456 has
137,688 nodes and 144,819 pieces:

| Role | Pieces | | Role | Pieces |
|---|---|---|---|---|
| kept segment | 4,005 | | collecting venule of the deep bed | 528 |
| stem | 1,983 | | capillary of a bed | 116,042 |
| arteriole of a bed | 4,035 | | terminal ring | 305 |
| venule of a bed | 2,598 | | innermost capillary of a deeper bed | 429 |
| arteriole between beds | 1,902 | | radial capillary of the nerve fibre layer | 9,995 |
| venule between beds | 557 | | capillary between beds | 2,440 |

That is 9,139 pieces of arteries, 6,469 of veins and 129,211 of capillaries, and by the
label of the bed 10,115 (nerve fibre layer), 52,027 (superficial, the drawn vessels among
them), 42,948 (intermediate), 34,830 (deep) and 4,899 between beds. The centres of the
lumens lie 10 to 170 um below the inner limiting membrane, and the lumens have 3.0 to
60.6 um. The description lists what the built box holds, the halo with it: 492 pathways,
101 collecting venules and 38 crossings of an artery and a vein. The label of the avascular
zone is a polygon of 282 points, and the layer grid has 191 by 191 points. With every row
drawn the same field has 140,928 nodes and 148,271 pieces, 10,944 of them kept segments,
and 322 crossings in its built box. The field of 6 mm at the fovea has 438,922 nodes and
461,553 pieces, 421,455 of them capillaries; that of 9 mm 828,417 nodes and 868,845 pieces;
and that of 12 mm 1,256,253 nodes and 1,315,598 pieces, 1,206,701 of them capillaries.

**What is refused**, with `ValueError`: a field that does not lie on the fine mesh; a field
whose saved square comes so near the fovea that it holds innermost vessels of a bed while
its built box does not hold the fovea, which a halo that is too small does (the innermost
vessels of a bed are marked only in a box that holds the fovea); a plan of another eye, of
another node table or made with other parameters, and a layer model that is not the plan's;
parameters that `bed_params.parameters` refuses, a margin or a halo below 0 and a longest
piece that is no length. A field with side trees refuses more, by the name of the parameter
where one is at fault, and some of it only where its plan or the field itself is made (12.15).

**What two fields share, and the reach.** The same place of an eye is to hold the same
vessels in every field that saves it, and a field is to be the same bytes from every
process. The tests hold both: a field built in two processes, with its blood and without;
two fields of one eye that overlap, which may differ in no piece, in any bed, in their
margins as in the fields proper; a field built with a halo of 2.0 mm against the default,
under both rules, on fields of the two eyes of the session; and a halo of 3.0 mm on one
field of a third eye, eye 2007 (below) (`tests/test_retina_capillaries_rules.py`,
`tests/test_retina_capillaries_flow.py`, `tests/test_retina_drawn_table.py`). That the halo
is wide enough is measured and not proven, but for the seeds of a bed, whose reach has a
bound by construction (below). Every field of the eight eyes 2001 to 2008 was
built a second time with a halo of 0.6 mm; the reach is the distance from the edge of that
smaller box to the farthest saved piece that the two builds do not share, or share with
another lumen. It is a reach from a halo of 0.6 mm: how far into what a build with too
little tissue saves the rules still read what lay beyond it. It is no difference between two
builds with the default halo.

| Field | Rule | Fields | Largest reach, mm | Of the grown beds | Of the bed of the nerve fibre layer |
|---|---|---|---|---|---|
| 3 mm at the fovea | kept segments and stems | 8 | 0.774 | 0.774 | 0.650 |
| 4 mm at (0.5, 0) | kept segments and stems | 8 | 1.083 | 0.791 | 1.083 |
| 6 mm at the fovea | kept segments and stems | 2 | 0.813 | 0.813 | under 0.6 |
| 4.5 mm on the nerve head | kept segments and stems | 2 | 0.690 | 0.690 | 0.601 |
| 3 mm at (-4.24, 4.24) | kept segments and stems | 2 | 0.693 | 0.693 | under 0.6 |
| 3 mm at the fovea | every row drawn | 8 | 0.778 | 0.778 | 0.697 |
| 4 mm at (0.5, 0) | every row drawn | 8 | 0.753 | 0.753 | 0.724 |
| 6 mm at the fovea | every row drawn | 2 | 0.774 | 0.774 | under 0.6 |
| 4.5 mm on the nerve head | every row drawn | 2 | 0.823 | 0.823 | 0.810 |
| 3 mm at (-4.24, 4.24) | every row drawn | 2 | 0.674 | 0.674 | under 0.6 |

The drawn vessels reach less than 0.6 mm everywhere, and the grown beds 0.82 mm at most. With kept
segments and stems the bed of the nerve fibre layer reached 1.083 mm in the 4 mm field of eye 2001
and 0.949 mm in that of eye 2005. That is why a field is built with a halo of 1.5 mm, 0.42 mm more
than the largest reach, where it was built with 1.0 mm before. The raise put room between the halo
and the reach; it did not mend a difference that was seen. Built with 1.0 mm against 1.5 mm, every
field that was compared so saves the same network, node for node and piece for piece: the two 4 mm
fields with the largest reach, that of eye 2001 under either rule, the 3 mm field of the default
eye and the small field of the tests under both rules. And the ten fields of eye 2001 that the
report builds a third time, with a halo of 2.0 mm, save what the default saves: no piece differs in
any of them. The table is of builds from before a capillary of the nerve fibre layer on one node
was none and before the last step took closed strands of that bed (12.9). The two rules were looked
at where they act, on the four fields of 3 and of 4 mm of that table whose built boxes hold such a
capillary or such a strand (eye 2006 under the default rule, eye 2003 with every row drawn): their
reach from a halo of 0.6 mm is with the two rules what it was without them, 0.65 to 0.69 mm in
three of the fields and nothing in the fourth, and built with a halo of 2.0 mm each saves what the
default saves. The 3 mm field at the fovea of the second eye of the tests, which is not of the
table, has such a capillary in its built box as well (12.9), and a test holds that it saves with a
halo of 2.0 mm what it saves with the default. An eye or a field that was not measured can still
reach farther than the halo, and then two fields of it differ near their edges without a word. Of
fields with side trees less is known: of sixteen that were built with a halo of 2.0 mm as well as
with the default fifteen save the same pieces, and one, beyond the nerve head, has other ones in
its margin; a few vessels of the deep bed near the border have another lumen in four of them
(12.15). No part of a tree without its foot can come into what is saved, because no tree reaches
farther than the halo is wide. The crown of every foot in the built box is the one that the eye has
there, because a field is told the feet outside its box; and the crowns in what is saved stand
about feet of the box. A line of the deep bed is a way that leads to a crown within
`downhill_reach` of it, up to 2.2 times as far round the fovea, where a way counts for less.
Whether one runs at a place follows from the ways that lead there, the farthest of which begin 0.75
mm upstream of it, with what turns them, and 1.43 mm at the inner edge of the bed, where more of it
has to come together (`downhill.Rule.upstream`). Where it is no way, and where no foot holds it, it
takes its direction from the nearest crown within `deep_line_sight`, smoothed with the directions
about it over `deep_line_smooth` (6.5 widths of it are read), 1.63 mm in all. So the branch of a
crown that says something of a line lies up to 3.43 mm from it at the inner edge, and the foot of
that crown can lie `crown_longest` farther off. That is farther than the halo is wide. So a field
also grows the crowns of the feet outside its box, as far away as a line that it saves can read
them: its lines take their ways from them, and nothing stands on them. Both were found to be needed
before a line of the deep bed was a way, on pairs of fields of 1 mm of eye 12, as it was before the
template leaned, that overlap where feet are few. When a field was told nothing of the feet outside
its box, those about (-8.97, 1.4) and (-8.97, 2.3) differed in 58 and 63 of the 8,100 pieces that
both save, and when it was told the feet and grew no crowns about them, those about (9.53, -0.6)
and (9.53, 0.3) in 76 and 79 of 6,400. Told of both each pair held the same pieces, and so did a
third, of the tests. With the ways the three pairs do so too, and the first two even where a field
is told nothing; but then each of the four fields saves 35 to 109 of its 15,500 to 16,000 pieces
with another lumen than the package gives them, by up to 3.0 %, all of the deep bed and all in the
margin. The branches that say where a corner lies come from no farther than the halo is wide
either, and the strands that say how wide a line is begin no farther away (12.15). How long such a
strand is, how far what lays the lines of the two other beds and what crosses the gaps of all of
them reads, and how far what drains through a vessel of the deep bed lies from it has no such
bound.

**The seeds, which no halo held.** One rule read farther than any halo, and the table
above could not find it: the clash of the seed candidates (12.8), while the gap of a
candidate had no greatest value. The gap is 0.45 over the root of the seeds asked per mm^2,
and where a bed fades it was millimetres; a candidate where the bed does not stand was
sorted out only after the clash and took candidates out all the same. Whether the built
box of a field held such a candidate then decided seeds millimetres inside it. This was
found on one eye, eye 6001, outside the package and with the package as it stood then, and
every number of this paragraph is of that eye. One candidate of its intermediate bed, at
(-8.27, 1.27), where 1.6 mm per mm^2 is asked and the bed does not stand, had a gap of 8.61
mm and took out candidates of lower rank up to 4.4 mm away. Built: the field of 3 mm at
(-4.24, 4.24) saved 145 and 134 other pieces of 80,800 with a halo of 2.5 mm than with 1.5
or 2.0 mm, in an island 1.7 mm wide and 1.5 mm high whose nearest point lay 0.9 mm inside
the narrower box, because the box of 2.5 mm holds that candidate and the two others do
not; given that one candidate, the box of 2.0 mm saved the network of 2.5 mm to the last
piece, and without it the box of 2.5 mm that of 2.0 mm. Built as well: fields of 3 mm at
(-4.5, -1.0), (6.0, 0.6) and (3.8, -3.6) saved 1,401 and 1,327, 37 and 27, and 98 and 125
other pieces of 90,000 to 102,000 with the default halo than with 2.0 mm, and one at
(-2.5, 0.0) 995 and 913 other pieces of 110,800 with the default halo than with 4.0 mm,
nearly all of them of the intermediate and of the deep bed and between beds; three fields
at (2.0, 4.0), (-1.0, -4.5) and (0.0, 5.0) and the field at the fovea saved the same up to
a halo of 3.0 mm. Counted on the candidates of that eye and not built: of 653 fields of
3 mm on a grid of 0.5 mm, 138 held, in what they save or within 0.3 mm of it, a seed that
their box decided otherwise than the whole eye; of 333 fields of 6 mm, 129, the field at
the fovea not among them; no such seed lay nearer than 4.0 mm to the fovea; and the rule
was expected to draw 3.4 candidates of the intermediate bed with a gap above the default
halo for the density of that eye, which had 8.

**What the greatest gap holds, and what stays measured.** With the gap held at
`greatest_gap`, 0.5 mm, two candidates that clash are nearer to each other than that, and
a candidate goes whether or not the one that takes it out stays, so nothing is handed on
from pair to pair. The seeds of a box are therefore those of every larger box as far as
they lie farther inside the lattice of the box than 0.5 mm: by construction, for every
eye, every field and every halo, and a third of the default halo. A test holds it on
made-up tissue (12.8), and one on a field of a grown eye (below). On eye 6001, counted on
its candidates with the gaps held, none of
the 653 and none of the 333 fields is left with such a seed; and built with the package as
it is, the field at (-4.24, 4.24) saves one network with halos of 1.5, 2.0, 2.5 and 3.0
mm, 80,791 pieces to the lumen and the strand, and the field at (-4.5, -1.0) one network
of 89,960 pieces with 1.5 and 2.0 mm. With `greatest_gap` 0 the first of them saves, with
halos of 2.0 and of 2.5 mm, the two networks that it saved before, piece for piece. The
eye of the tests has no field that could show the same: its widest gap is 1.97 mm, and
counted on its candidates no field of 0.5, 1.5 or 3 mm on a grid of 0.25 mm holds a seed
in what it saves, or within 0.3 mm of it, that a halo of 2.0, 2.5, 3.0 or 4.0 mm decides
otherwise than the default one, with a bound or without; nor does the second eye of the
tests, up to a halo of 3.0 mm. A test therefore builds a field of a third eye, which it
grows for itself: 1.5 mm at (1.5, 5.2) of eye 2007, with the default halo and with one of
3.0 mm, each with the gap held and with `greatest_gap` 0
(`tests/test_retina_capillaries_rules.py`). A candidate of the intermediate bed of that eye
at (2.13, 8.93), where the bed does not stand, has a gap of 8.40 mm; the box of the halo of
3.0 mm holds it and that of the default halo does not, and without a greatest gap it takes
six candidates out that the box of the default halo keeps, 3.4 to 4.3 mm from it, four of
them in what the field saves.
With the gap held the two halos save the same network, to the last bit, which the test
holds; with `greatest_gap` 0 they do not, and the test holds that each saves at least 100
pieces that the other does not have. Counted once, on one machine: 36,912 pieces with
either halo under the default; with `greatest_gap` 0 36,912 with the default halo and
37,076 with the wider one, of which 703 and 867 stand in the one alone by their places and
labels (956 and 1,120 counted with lumen and strand); as the test counts a piece, with its
lumen and without its strand, 844 and 1,008, all of the deep and of the intermediate bed
and between beds, as far as 1.02 mm inside what the field saves. That is one field of one
eye. What a build reads of its box beside the seeds stays measured and not proven:
growth in rounds; the ways of a grown bed to the nearest draining and from the nearest
feeding place, which are searched through the whole graph of the bed; the removal of dead
branches, a search over the whole graph of the box that `prune_reach` bounds and that
counts what a smaller box would decide otherwise; the bed of the nerve fibre layer; and
two searches for a nearest neighbour without a bound on its distance, the nearest draining
place of a landing (12.9) and the nearest feeding and draining node of an end of a
capillary of the nerve fibre layer (12.10). In the builds of eye 6001 none of these
showed: what two halos saved otherwise lay where their seeds differed, and with the gaps
held nothing differed. That is of the fields that were built, and no proof for another.

**What the greatest gap changes of a field.** Nothing where the built box holds no seed
candidate with a gap above 0.5 mm, and with `greatest_gap` 0 nothing anywhere: every field
is then, in its nodes, its segments and its layer file, the bytes that it was (the
description of a network names the parameter). Elsewhere a held gap lets candidates stay
that a wide one took out, and none go: counted on the candidates of eye 6001 over the
whole eye, 20 seeds more of 1,130 in the intermediate bed, the nearest 4.0 mm from the
fovea, and none fewer, with the seeds of the superficial and of the deep bed as they were;
in the eight eyes 2001 to 2008 4 to 12 more of 1,098 to 3,033, the nearest 5.0 to 6.8 mm
from the fovea, and in the two eyes of the tests 4 more of 923 and 3 more of 705 (in five
of those ten eyes also 1 to 6 seeds of the superficial bed, the nearest 12.0 mm from a
fovea, in the far periphery, where that bed is asked for less than 6.1 mm per mm^2). A
field changes where such a seed stands in or near what it saves. Built with the package as
it is and with `greatest_gap` 0: the 3 mm and the 6 mm field at the fovea of eye 6001 are the
same bytes in their node tables, segment tables and layer files (the box of the second
holds five candidates with a gap above 0.5 mm, none of which the held gap decides
otherwise), and its field of 3 mm at (-4.24, 4.24) differs in 471 and 506 pieces of 80,800
(626 and 661 counted with lumen and strand), 0.6 % of them, in the intermediate and the
deep bed and between beds. And one field of eye 2003, the 6 mm of the scene on its nerve
head that a test of the data sets writes (`tests/test_octa_dataset.py`, at the centre of
that scene, (4.624, 0.547)): 3 and 1 pieces of 408,800 differ, pieces of the intermediate
bed within 15 um of the border of the margin, where the held gap lets one candidate more
stay in the box. They lie 0.38 mm beyond the field, outside the grid on which a scene is
drawn, and the test counts the 344,292 pieces that can reach that grid as it did before;
the files of the network of that scene are other files, and its pictures were not
compared. Counted on the candidates of the eight eyes 2001 to 2008 under
the default rule, for the fields of which this document and the validation document give
numbers: no built box of a field of 3 mm at the fovea holds a candidate with a gap above
0.5 mm, and one box of the eight of 4 mm at (0.5, 0) holds one, which decides nothing; the
held gap decides a seed otherwise in the built box of four of the eight fields of 6 mm at
the fovea, of seven of 3 mm at (-4.24, 4.24), of seven of 4.5 mm and of 6 mm on the nerve
head and of six of 3 mm on the nerve head, and such a seed lies inside what the field saves
in none, four, one, five and one of them. But for what is named here, every count,
megabyte and second that the documents give of a field or of a scene of a grown eye is of
a build from before the gap was held. Where the built box of a field holds no candidate
that the held gap decides otherwise, that build is the build of the package as it is:
every field of 3 mm at the fovea and of 4 mm at (0.5, 0) of those eight eyes. The fields
away from the fovea of the eyes 2001 and 2002 that the validation document measures save
the same pieces with the gap held as with `greatest_gap` 0, counted and, where a candidate
is decided otherwise, built both ways (validation.md, 3.9). The reach of the table above
stands for its fields too: counted, the builds with the smaller halo have the seeds that
they had; and the three fields away from the fovea of eye 2001, built again with the gap
held under both rules for what a network draws, save with a halo of 2.0 mm what they save
with the default one (the same section).
Of every other field and scene away from the fovea the numbers are those of
`greatest_gap` 0, and none was measured again.

**Cost** (four cores shared with other jobs, at a load of 3 to 4). The plan of the default
eye takes about 1 s, its 3 mm field at the fovea 10 to 13 s and its 6 mm field 24 to 30 s,
each with the plan given and by how busy the machine is. In a process of its own, which
makes the plan as well and holds nothing else:

| Field at the fovea of the default eye | Seconds | Most memory, GB | Four files, MB |
|---|---|---|---|
| 3 mm | 12 to 15 | 0.48 | 9.0 |
| 3 mm, with its blood | 15 | 0.52 | 13.0 |
| 6 mm | 25 to 28 | 0.76 | 25.0 |
| 6 mm, with its blood | 30 | 0.96 | 36.0 |
| 9 mm | 44 | 1.12 | 46.5 |
| 12 mm | 58 | 1.48 | 72.7 |

With side trees, of eye 12 and at a load of 1, the field of 3 mm took 97 s and 0.90 GB in such a
process, 6 s of them for the plan (7 s and 0.42 GB without side trees), a second field of 3 mm on
the same plan 75 s, and the field of 6 mm 175 s and 1.50 GB: most of it goes to the trees of the
eye, which are grown once, and to the lines.

The blood costs little time and up to a quarter more memory, and its three columns make
the files larger. The halo costs time by the area of the built box: with the halo of
1.0 mm that a field had before, the 3 mm field took 10 to 11 s and 0.40 GB and the 6 mm
field 23 s and 0.68 GB. The four files of the 3 mm field (nodes 4.2 MB, segments 3.5,
layers 1.2, description 0.16) are written in 0.5 s and read back in 0.2 s. A run of the
shipped specification with that 3 mm field listed took 35 s where the run without it took
21 s, and held 0.65 GB at its peak where that held 0.41 GB; with a field of 6 mm it took
50 s and 0.92 GB, with one of 12 mm 83 s and 1.61 GB. The four files that such a run writes
are byte for byte those that `capillaries.network` and `interchange.save` make of the same
eye in another process. In a process of its own, a field of eye 2001 with every row drawn
took 10.1 s and 0.46 GB at its peak for 3 mm at the fovea, 14.0 s and 0.53 GB for 4 mm at
(0.5, 0), 23.3 s and 0.66 GB for 6 mm at the fovea, 14.6 s and 0.54 GB for 4.5 mm on the
nerve head and 8.9 s and 0.34 GB for 3 mm at (-4.24, 4.24).

The tests of a field (`tests/test_retina_capillaries.py`, 79 tests; `_rules.py`, 22; `_flow.py`,
46; `_side_trees.py`, 175; `_corners.py`, 23) build four fields of one eye once for the session,
seed 12: 3 mm at the fovea, 1.5 mm at (0.6137, -0.4051), 1.5 mm at the edge of the nerve head and
1.5 mm at (-4.24, 4.24), under the default rule and, the first two, under the other rule as well.
The test of the greatest gap on a field (above) is the one that builds a field of another eye than
those of the session: it grows eye 2007 and builds its field four times in processes of their own,
so that nothing of that eye stands in the process of the tests. They hold every field to the
format, its kept pieces to the node table to the last bit, and one field as it is
(`THE_SMALL_FIELD`). Two rules are stated a second time in full, in the numbers of the defaults,
and held on every vessel of two fields that they speak of: every capillary between two beds is
laid by one of four rules, in their order and with its lumen (a tip that left its bed, a tip that
joined the bed above, a node that the tissue chooses, an inlet of the deep bed), and the rules lay
no other; and every point between the two nodes of a vessel lies where its course puts it, with
its pieces, bow, swing and waviness. What the last step takes of the bed of the nerve fibre layer
is held on graphs drawn by hand and behind the interface of that bed, on a field of 0.5 mm of the
same eye: a capillary that a made-up generator closes on one node is not in the network, which is
the network of the field with a bed of nothing; and a part with a junction of its own that hangs
on one node is in it, on no way and unlisted, which a test states as a limit (12.9). The pin of
the small field is the one guard of the defaults of fourteen parameters where the data directory
is empty, and its test names them (`THE_PIN_ALONE_GUARDS`). The tests of a field with side trees
build the small field with side trees, on a plan of their own, two smaller fields on it, and three
fields more in processes of their own; those of the corners build no field and hold their rule on
vessels drawn by hand (12.15).

### 12.12 The blood of a field

Without `flow=True` the columns `flow`, `speed` and `pressure` of a network are NaN, and a
simulation writes its networks so. With it the blood is solved when the network stands, as
the last step of a build, and no vessel, lumen or label follows from it: a field with its
blood is the field without. The law is Poiseuille's in every piece, with the viscosity of
blood in a living vessel (12.3) and two haematocrits, 0.42 in the vessels of the node table
and 0.36 in every other vessel.

- **The trees** are the kept segments. A kept segment carries the flow of its row of the node
  table, scaled so that the arterial roots of the eye carry its blood flow (the trait
  `blood_flow`). The pressure of the arterial tree falls from 62 mmHg at its root and that of the
  venous tree rises from 18 mmHg at its root, row by row, by flow over conductance; the nodes of
  the kept segments have that pressure. With side trees the lengths and the lumens are those with
  which the segments are drawn (12.6), before the vessels have their corners: along a segment the
  pressure goes by the places on its straight line, as without side trees.
- **The beds.** Every piece that is no kept segment, the stems among them, is solved with
  the others by one `hemo.solve`. A node of a kept segment on which such a piece stands is
  a *root*. A venous root holds the pressure of its tree. An arterial root is **given** the
  blood that the tissue nearest to it asks for: the demands of the tissue sites of the eye
  (`plexus.site_demand`), spread with a kernel of 0.35 mm, scaled as the flows of the trees
  are and summed over the cells of a grid of 20 um that lie nearer to this root than to any
  other arterial root. A vessel that leaves what is saved ends there and carries nothing,
  and a part that reaches no venous root in what is saved is not solved: NaN.
- **Red cells** run in a column inside a layer of 0.9 um at the wall that they keep out of
  (`cell_free_layer`); `speed` is that of the blood, the mean over the lumen.

The description lists under `flow` how the blood was solved and every root with its inflow,
the pressure of its tree and the pressure that the solve needed there.

**What this flow is, and is not.** It is conserved: in the 3 mm field of the default eye no node
of the solve is out of balance by more than 7e-10 of what passes through it (4e-9 in the 6 mm
field), and the tests hold 1e-7 at every node of four fields (1e-5 at the ends of a piece shorter
than 0.1 um, where a flow is the last digits of two pressures). In the small field with side trees
they allow a node what the last digits of its pressures make, where that is more: a flow is the
difference of two pressures times a conductance, so where little blood runs it has fewer digits
than they have. One node there passed 5.2e-11 mm^3 per second at 85 mmHg and was out by 1.03e-7 of
it, which is less than one such digit. It is not even, and it is not the blood of an eye. No rule
of the beds was made for an even flow, and the inflow is given at every arterial root whatever its
vessels can carry, so the pressure that the solve needs at a root can lie far above that of its
tree. For the default eye:

| Field and rule | Arterial roots | The solve needs there, mmHg: largest; 95th centile; median | The tree has there: largest; median | Mean by inflow: solve beside tree | Roots at which the tree lies below the solve | Not solved: parts; pieces; mm |
|---|---|---|---|---|---|---|
| 3 mm at the fovea, kept segments and stems | 85 | 124; 104; 76 | 56; 52 | 78.0 beside 52.0 | 94 % | 40; 552; 5.9 |
| 6 mm at the fovea, kept segments and stems | 214 | 169; 110; 76 | 59; 53 | 80.1 beside 52.2 | 92 % | 71; 628; 6.9 |
| 3 mm at the fovea, every row drawn | 575 | 586; 152; 54 | 55; 50 | 80.3 beside 49.6 | 63 % | 49; 827; 9.2 |
| 6 mm at the fovea, every row drawn | 1,456 | 729; 123; 50 | 58; 50 | 72.4 beside 49.3 | 53 % | 64; 659; 7.4 |

A pressure of 729 mmHg at the root of an arteriole is one that no eye has. With kept
segments and stems the extremes are lower and the median is higher: the same inflow
enters through 85 roots where every row drawn gives it 575. In the eight eyes 2001 to 2008, as
they were before the template leaned,
(3 mm fields) the solve needs 85 ± 11 mmHg in the mean by inflow where the tree has 51 ± 2,
and 151 ± 35 mmHg at its highest root; with every row drawn it needs 72 ± 10 where the tree
has 49 ± 2, and 558 ± 290 at its highest root. A capillary within 0.75 mm of the fovea then
carries 28.4 ± 8.0 pL per second at a red cell speed of 1.61 ± 0.34 mm per second with
stems, and 17.0 ± 4.1 pL per second at 0.99 ± 0.18 mm per second with every row drawn: the
same eyes and the same tissue, and another speed by the rule alone. With every row drawn 5.6 %
of the venous roots of the default eye give blood to the beds instead of taking it, 29 of 515
(`veins_giving` of the description); with stems none of 101 does.

With side trees the small field of the tests (eye 12, 1.5 mm) has 217 roots, 73 of them arterial,
where the same field without them has 67. The solve needs 64.9 mmHg at the median arterial root
and 275 at the highest (200 without), and the pressure of a kept vein rises to 52.6 mmHg at an end
that was made thin. 357 pieces in 25 parts are not solved, 0 of them in the field proper. So the
flow is no more the blood of an eye than it is without side trees.

**A speed or a pressure of this solve is a number of the treatment and of the rule by which
the trees are drawn, not of the eye.** No picture, label or dataset is to be made with
them; whatever writes networks for pictures builds with `flow=False`,
as `octa_dataset` does for the eyes that it grows, which refuses
`--flow` unless its networks are given (13.8); and a flow is read in
the field proper, because near the border of what is saved it depends on where the field
was cut. What the measurements read of it is in [validation.md](validation.md), section
3.9. A flow that is even is not in the package (12.14).

### 12.13 The beds and their prototype

The pattern of the beds was arrived at with a generator outside the package, the
prototype, and measured there by two measurers with code of their own. The package holds
its rules, and a harness in the tests (`tests/reference/`, no part of the package) holds the
two together. The **reference** is data and is not distributed: 62 files, 370 MB, in the
data directory (`capillary_reference/` under `~/.cache/vivarium_eye_vessels` or
`VEV_DATA_DIR`): the modules of the prototype, three cached eyes on which it built (6001,
6002 and 6003), the networks that it saved (3 mm at the fovea of the eyes 6001 to 6008 and
6 mm of eye 6001), the record of every stage of three of its builds, and flows that were
measured on its networks. `tests/reference/checksums.json` has the SHA-256 of each, and a
file is used only after its bytes were held against it. It holds no image and no label of
a restricted dataset.

A data directory is no archive, so the reference can be made again. Thirteen of its files are source
files, which nothing makes: the eleven modules of the prototype, the module with which it writes its
files and the prototype of the rule for what a network draws. They are kept in the repository, on a
branch of working material at commit 552a88cf0022, byte for byte the files of the checksums. The
three eyes, the nine networks and the three stage records follow from them and from the package:
`python -m reference.remake`, run from `tests`, makes those that are not there, writes over nothing
and records what it made. Where numpy computes as it did when the reference was made, all of them
come out with the recorded bytes but the nine descriptions of the networks, which hold the seconds
and the memory of their run. The measurement, a report and six files of flows, was made by the code
of a measurer that is not among the source files, and cannot be made from the repository.
`tests/reference/__init__.py` has the particulars.

**The reference test.** The package is given the numbers that the prototype draws otherwise,
through the three things that a build is given anyway: a layer model with the prototype's traits
and noises, a plan with the prototype's draws, and the generator of the bed of the nerve fibre
layer with the prototype's draws; with the parameters of the reference
(`tests/reference/params.json`, 455, and `layer_params.json`, 80), every row drawn, no gap of a
seed candidate held and no side trees (`stems` 0, `greatest_gap` 0, `side_trees` 0) among them, on
eyes that the engine grew with its earlier numbers (4.2; `GROWTH_PARAMETERS` of
`tests/reference/sources.py`), because the prototype built on those. Each of the three replaces
numbers and no rule. So fed, the package builds the 3 mm field at the fovea of the eyes 6001, 6002
and 6003: 147,930, 137,179 and 132,259 nodes and 155,275, 143,623 and 138,471 pieces. Where numpy
computes as it did when the reference was made (numpy 2.4.6 with its AVX-512 code), what every one
of the 69 stages of a build makes is what the prototype made at that stage, and the saved tables
are the prototype's bit for bit in every column that both have: the same nodes, pieces, lumens and
labels, the same surfaces, the same declared outline and the same crossings. The pattern itself is
the prototype's hash for hash. What is fed in are the numbers about it that the prototype drew from
random generators seeded with the eye and from a sine of a place, where the package draws hashes of
the tissue: the traits and the noises of the layers, the kinds of the pathways, the vessel on top
at a crossing, the courses, the waviness, and the candidates of the bed of the nerve fibre layer.
By itself the package therefore builds other beds on the eye of a seed than the prototype did, on
the same eye: the test holds the rules, not the draws.

**Elsewhere** growth turns a last digit into another course of a few capillaries. With
numpy's AVX-512 code switched off, the prototype itself differs from its saved networks: 4
nodes more or fewer, 85 nodes without a partner within 1e-9 mm, the farthest 0.029 mm
away, 107 pieces alone and 17 matched pieces with another lumen, in eyes of 132,000 to
148,000 nodes. The package differs from the saved networks by as much there: 2 to 4 nodes
more or fewer, 22 to 85 nodes without a partner, the farthest 0.032 mm away, 33 to 110
pieces alone and 6 to 17 matched pieces with another lumen, with the labels of all matched
pieces equal. The test holds three times the prototype's own differences there and asks
for the bytes only in the reference environment (`sources.in_reference_environment()`).
That is what "the same on one machine and numerical library" means at the head of this
section, and no test fails for want of AVX-512 or for another numpy. The linear algebra of
a machine is part of that library: the geometry of an eye computes with it, and with
another of its kernels the node table has other last digits though numpy computes the
same. Five kernels of one library gave the small field with stems of the tests 37,302 to
37,315 nodes on one machine, and a machine of the build on GitHub 37,313. So the pin of
the small field asks for its bytes only where the eye that is grown is also the pinned
eye in every digit of its node table (`THE_EYE_OF_THE_SMALL_FIELD` in
`tests/test_retina_capillaries.py`), and holds the field within tolerances everywhere
else.

In all of this the other environment is handed the eye: the cached node table of the
reference, or the node table that a test session grew. An eye that is grown in the other
environment as well can have a node table with a node more or fewer (section 8), and the
beds about that node are other beds. Measured on the package alone, for the field of 1.5 mm
at (0.6137, -0.4051) of eye 31337, grown and built with numpy's AVX-512 code and without
it: the node table has 61,281 rows with it and 61,282 without; of the 46,411 and 46,402
nodes of the two fields 146 and 137 have no partner within 1e-9 mm, 3 in a thousand, the
farthest 0.035 mm from any node of the other; 193 and 184 pieces are alone, and 34 matched
pieces have another lumen. No test holds this second case. `python -m
reference.other_environment`, run from `tests`, makes both measurements, and whoever
changes a tolerance of the tests makes them again.

**Beside the three eyes.** An eye does not open every path of the rules. The growth of a
bed and a whole bed are therefore also run side by side with the prototype's own functions
on tissue that is made up for it, with what the eyes of the reference lack: an inner edge
without a bed above, tips that start inside what is barred, a pocket from which a tip
cannot step, places that stand at one point, arms without an attribute, a bed without
places, a part where no bed stands, no second wave. In 16 cases of growth and 27 of a
whole bed every array that the package makes is the prototype's, bit for bit
(`tests/test_retina_beds.py`). Among the cases are the four grown beds and the three whole
beds that the tests hold as they are (`THE_BEDS_OF_THE_TISSUE`, `THE_BED_OF_THE_FIELD`,
`THE_BEDS_OF_AN_EYE`): what is pinned there is the pattern's and not the package's alone.
These tests need the modules of the prototype and no numerical environment, because both
sides compute in one process.

**What the package does otherwise than the prototype**, each named where it stands: the
reach of the rules of the fovea follows the eye (12.7), a thin drawn vessel sinks to its
border over 0.3 mm outside the rim of the disc where the prototype had a step (12.2), the
life of a tip is one pair for all beds (12.5), a capillary of the nerve fibre layer
that closes on one node is none (12.9 to 12.11): the generator lays none whose two ends
are joined to one node, where the prototype's rule of the two ends gave both ends their
nearest node when every node in reach had one lean, and the last step of a field takes a
closed strand of that bed alone, where the last step of the prototype took blind ends
only; and the gap of a seed candidate has a greatest value, 0.5 mm, where the prototype
holds no gap (12.8, 12.11). The first two act outside the three fields of the reference;
the third changes nothing; the fourth acts in none of the three builds of the reference,
whose beds of the nerve fibre layer have 988, 944 and 829 capillaries, each with its two
joins on two places, so that the reference test stands as it was; and the fifth is
switched off in the parameters of the reference (`greatest_gap` 0) and would not act in
its three fields either, whose seed candidates have gaps of 0.26 mm at the most. No case
of the tests that run the prototype and the package side by side has a candidate with a
gap above 0.5 mm, so those cases take the default, and so do the pinned beds among them.
The rule of kept segments and stems (12.6) was a design beside the prototype and is held
by tests of its own, not by the reference.

**What was set on data.** The numbers of the pattern were set on measurements that
`capillary_anatomy.TARGETS` and the comments of `bed_params.PARAMS` name, with the eyes
6001 to 6008 of the prototype, on hand tracings of capillaries (regions 1 to 30 of the
tracings of Giarratano et al. 2020, which `TARGETS` names under B4) and on pictures beside
scans of the training parts of public sets. No number leans on a test part of a real label
set: not on the test folders of ROSE-1, not on regions 31 to 55 of those tracings, and not
on OCTA-500.

### 12.14 What is not in the package

- **A bed of the nerve fibre layer in sheets.** The bed that is there is a first rule
  behind an interface (12.10), with the faults named there.
- **A flow that is even.** The solve forces the demand of the tissue through every arterial
  root (12.12). No rule holds a pressure at an arterial root, shares the red cells at a
  fork or lets a vessel that the edge of what is saved cuts carry blood.
- **Another rule for what is drawn beside grown beds.** The rule of kept segments and stems
  stands with what it misses (section 10). With it the drive of the superficial bed, the entries
  of a stem to the deeper beds, its three start values and whether a stem with its branches is
  one pathway have to be set again; none of that has been done on this pattern.
- **A region without the capillaries of a bed.** A layer model that asks less of a bed in a
  region thins the bed there and does not clear it (12.2).
- **Junctions nanometres apart** are not merged (section 10).
- **Seeds that are sorted out before they clash, and seeds of the whole eye.** A candidate
  where a bed does not stand, in what is barred or on a place still keeps candidates of
  lower rank away, as far as the greatest gap (12.8): sorting such candidates out before
  the clash would change the seeds of every bed, beside the arteries, at the avascular
  zone and on the nerve head, and with them every pinned bed and the reference. And the
  seeds of a field are those of its built box, chosen anew for every field, not those of
  one clash over the eye: they are the same in every box by the bound on the gap, as far
  inside as that bound, and not by a plan of the eye.
- **A check at setup of what is found only where a field is built**: a halo too small for
  a field beside the fovea, parameters of the right form with which a rule of the beds
  says nothing, and a meander that is too much for the eye are refused when the eye has been
  grown and written (section 7).
- **The whole eye.** Fields lie on the fine mesh (12.11), and the largest that was built
  for this document has 12 mm, at the fovea; the node table, a dataset and the voxel volume
  know no depth and no capillary (section 8). No command writes the networks of a whole
  eye: `octa_dataset` writes the network of every scene beside its scans (13.8), and a
  simulation those of the fields that its specification lists.
- **A picture that a human grader judged.** A network is geometry. What an OCT angiography device
  would show of it (its slabs, its resolution, its noise, the shadows of the vessels above) is
  what the instrument of [section 13](#13-the-octa-instrument-as-far-as-it-is-built) models.
  Rendered pictures of grown beds have been measured against real ones once, under one preset as
  it stands and with nothing fitted ([validation.md](validation.md), section 7.8); those of both
  slabs of fields with side trees were measured beside published pictures and read by AI vision
  models (section 7.9 there), measured by the rows of 7.8 as well (sections 7.10 and 7.11 there),
  and read beside scans as a device saves them (section 7.12 there).
- **Much of a field with side trees**: 12.15 says at its end what is not built and what is not
  known of one.

### 12.15 Side trees, crowns and beds in lines (`side_trees.py`, `crowns.py`, `drains.py`, `downhill.py`, `lines.py`)

With the parameter `side_trees` of the beds at 1 a field is built with **side trees**: small
arterioles and venules that leave the drawn vessels of an eye at their sides and go on from their
ends, down to capillaries. Its superficial, its intermediate and its deep bed are then not grown
but laid **in lines**, fine vessels at an even distance from each other. Those of the superficial
bed run from the arteries to the veins beside them and stand on both like the barbs of a feather,
but on no wide artery. Those of the deep bed join one another, as small streams do, on their way
to its **crowns**, small venule trees that gather at the feet of the collecting venules. The bed
of the nerve fibre layer is that of every field (12.10). The default of the parameter is 0, and a
field without side trees is what 12.1 to 12.14 say that it is: the modules of this section change
no byte of it. Two things of the package set it to 1 where nobody says otherwise: `octa_dataset`,
for the eyes that it grows (13.8), and the shipped model specification, for the fields that a user
adds to its list (section 7). `vnv_capillary_report` builds its fields without them.

The five modules know nothing of the retina. They take plain arrays and functions of the place, and
return plain arrays. `side_trees.py` and `crowns.py` import `tissue` and `doors` alone, `drains.py`
and `downhill.py` `doors`, `lines.py` `tissue`, `beds`, `downhill` and `doors`, and of the rest of
the package `capillaries.py` alone imports the five, which tests hold. The numbers of their rules,
79 in `side_trees.Rule`, 23 in `crowns.Rule`, 3 in `drains.Rule`, 16 in `downhill.Rule` and 71 in
`lines.Rule`, are parameters of the beds, and this section names them as such: what each is stands
in 12.5 for the ones that a user is most likely to change, and for all of them in `bed_params.py`.
Every random number is a hash of the name of something in the tissue, under a stream that nothing
else reads (12.1). On one machine with one set of libraries the same vessels give the same trees,
the same crowns and the same lines in every process. The modules compute with functions whose last
digit is the library's (sines, exponentials, Fourier transforms), so an eye on another machine can
differ in whole branches and in some lines, where a grown bed differs in a few nodes.

**How the trees branch.** A branch is a way in steps of `side_tree_step`. How long it is to be is
planned before it runs. It winds a little, in curves that are the tighter the shorter it is
(`side_tree_curve_short`, `side_tree_curve_long`), turns from step to step towards its freer
side, and points no farther than `side_tree_turn` from the direction in which it began
(`side_tree_fill_turn` where it fills). It ends where it is as long as planned, where the next
step would come too near to another vessel, and where no vessel may stand. The trees of an eye
grow in this order:

1. *To the avascular zone.* A drawn vessel that ends within `side_tree_rim_ends` of the zone goes
   on to it, the nearest first, and a stretch of its outline of more than `side_tree_rim_gap` to
   which nothing comes gets a branch of a vessel near it. The line from arrival to arrival is the
   *rim*. Between two arrivals it lies between the outline, moved so that it goes through the two,
   and their chord, at a share of the way that is drawn for every stretch evenly within 0.45 of
   `side_tree_rim_taut` and held between 0 and 1, but no farther inside the outline than
   `side_tree_rim_deepest`. So the dark middle has a corner where a vessel arrives, as that of
   published pictures of the superficial slab has ([validation.md](validation.md), section 7.9).
   With the default share of 0.15 the rim keeps near the outline between two corners and strays
   with it. With 0.55, as it was before, its sides were nearly straight, and readers beside saved
   scans put pictures with the ragged rim before those with the straight one in 14 of 16 orders
   (section 7.12 there).
2. *Ends.* Every other end of a drawn vessel goes on as a branch, over a length between
   `side_tree_run_low` and `side_tree_run_high` where the vessel has 20 um and a longer one where
   it is wider, and turns towards the fovea where that is within `side_tree_aim_from`.
3. *Filling.* Branches of `side_tree_fill_long` down to `side_tree_fill_short`, the class of the
   longest first, run into the wide free places and part into two at their ends. Each keeps its
   distance from the others that run with it. A share of them, `side_tree_fill_reach`, does not
   keep from the vessels of the other kind and can come up to a wall of theirs.
4. *Covering.* A place that is still `side_tree_fill_farthest` from every vessel gets a branch of
   the nearest vessel of the kind that lies farther from it.
5. *Small branches*, planned `side_tree_shortest` to `side_tree_longest` long, the short ones more
   often, by a power law: one in `side_tree_every` of a side of a drawn vessel of 20 um and one in
   `side_tree_every_branch` of a branch. One that is planned longer than `side_tree_fork_from`
   forks. There are `side_tree_generations` generations at the most.

A branch at the side of a vessel leaves on the outer side of a bend, where there is one near its
place. It looks along the vessel, as far as `side_tree_bend_within` to either side, and leaves
where the vessel turns most away from its side, between the straight way over 0.06 mm to a place
and the straight way over 0.06 mm on; a place counts 0.03 radians less at the end of that stretch,
and in proportion before. So do the branches of the steps 3 and 5 that leave a drawn vessel, and
those of the step 3 that leave another branch of that step. On a straight stretch, and with 0,
they leave at their place, as all others do.

The lumen of a tree follows from the length of tree beyond a place, with one over the power
`side_tree_law`: `side_tree_end_lumen` capillary lumens at the end of a branch,
`side_tree_widest` at the most, and no more than the share `side_tree_of_wall` of the vessel
whose side the tree leaves. No vessel thins towards its end faster than `side_tree_thin`, where
the end of a drawn vessel and the tree that goes on from it count as one; the forest says how
thin the drawn vessels are for that (`Forest.thinned`). No node of a tree lies farther than
`side_tree_farthest` from the drawn node that the tree leaves. What a branch keeps from walls and
from other branches is read on two rasters of 10 and of 5 um, and holds to the size of their
cells. The nearest wall is the one that is nearest, and not that of the vessel whose axis is
nearest: a wide vessel comes before a finer one that runs beside it. A branch that leaves another
branch does not see what stands of its own kind within 0.034 mm of its beginning, its host and
what else leaves that there; the vessels of the other kind it sees from its first step on.

**How a crown grows.** A crown stands about a *foot*, the place at which a collecting venule goes
up from the deep bed. Its branches are ways in steps of 10 um as well.

1. *Strength.* Every crown has one, s, a number about 1 that a hash of its name gives
   (`crown_unequal`). A strong crown has more and longer arms, and wider ones where a branch is
   wider for what hangs on it (`crown_more`). The numbers of the next steps are those of a crown
   of strength 1, and none of them is a bound for another: the number of the arms is multiplied by
   the root of s, by 1.3 at the most, and never planned below 3; the length of an arm by the root
   of s, by 1.4 at the most; the length of a trunk by s, by 1.5 at the most; what the lumen of a
   trunk is above one capillary lumen, by default nothing, by s, by 1.4 at the most; and what a
   piece is wider for the crown that hangs on it (`crown_more`) by s, by 1.6 at the most.
2. *Trunk.* The share `crown_trunks` of the crowns, all by default, has a trunk, of a length
   within `crown_trunk` times its strength, a vessel that leaves the foot before the arms do.
   Every fourth of its nodes sends an arm to one of its sides, and its end sends three. So the
   most of a crown leaves the foot along one way, as the twigs of a small tree do: the trunk and
   what stands on it are 71 % of the length of a crown in the median of 400 crowns grown alone (55
   to 82 % between the 10th and the 90th percentile). The rest leaves along the arms of the next
   step, of which two leave the foot in the median. All branches of such a crown together are 2.9
   mm long in the median, and 1.1 to 4.5 mm between the same percentiles.
3. *Arms.* As many as `crown_arms` says at strength 1 leave the foot on all sides, or, in the
   share `crown_fans` of the crowns, on one side alone; about `crown_long` long at that strength,
   the one that is planned the longest first. Each bends one way (`crown_bend_deg`), strays from
   step to step and turns away from the foot.
4. *Forks.* An arm of 0.09 mm and more forks once between the two shares `crown_fork` of its
   length, by an angle within `crown_fork_deg`; the branch that leaves it and the rest of the arm
   fork again in the share `crown_fork_again` of the cases, to a third fork.
5. *Lumens.* The end of a branch has `crown_lumen` capillary lumens, and a piece is the wider the
   more of the crown hangs on it (`crown_more`), by default by nothing. A trunk has
   `crown_trunk_lumen` at the least, by default as much as a branch, and one that is wider than a
   capillary by more the stronger its crown is. No piece of a crown is wider than `crown_widest`,
   whatever its strength. (So a crown is grown. What makes the vessels of the deep bed wide and
   narrow in a field, those of its crowns among them, stands below.)

A branch looks to keep `crown_clear` from every other branch of its crown but for the first
`crown_free` of its way. In every step it takes the first of five turns that does; where none does
it takes the one that leads farthest from the others, and it ends where that is nearer than 0.8 of
`crown_clear`. So a branch comes as near to another as 0.8 of it. It crosses none, not in that
first stretch either, and it does not cross itself, however much it strays (`crown_wander_deg`).
It also ends farther than `crown_longest` from its foot, and where another foot is not farther
away by `crown_clear` than its own. So two crowns keep the whole of `crown_clear` from each other
though neither knows the other, and a crown follows from the name of its foot, from the feet
within twice `crown_longest` and `crown_clear` of it, and from where a branch may stand. Nothing
of the crowns is kept for an eye: every field grows those of the feet in its built box and is told
the feet of the eye outside the box that can say what stands about these, so each is the crown
that the eye has there. It grows the crowns of feet outside the box as well, as far away as a line
that it saves can take its way from them; they are no vessels of the field (12.11).

**How the lines are laid.** `lines.lay` is told the vessels on which the lines stand, its
*banks* (drawn vessels, side trees, the terminal ring, crowns, and the points at which a vessel
comes to a deeper bed), and functions of the place that say how much vessel is asked for, how
deep the bed lies, where a line may stand, how far outside the inner edge a place lies and where
a bed lies below.

1. *Directions.* Between an artery and a vein a line goes from the one to the other. At a
   wall it leaves at a slant towards the tip of the vessel (`line_lean`). At the inner edge it
   follows the edge on some sides and meets it on the others. The directions are smoothed between
   the vessels and stray a little from place to place, those of the superficial bed less at the
   avascular zone than elsewhere: there the share `line_edge_calm` of it is missing, and comes
   back outside the zone by a normal curve of the distance over `line_edge_calm_mm`. So lines that
   follow the edge run beside each other there. A vessel farther away than `line_sight`, and one
   thinner than `line_way_lumen`, says nothing of the directions.
2. *Lines.* White noise on a lattice of `line_cell` is filtered at every place to the direction
   and to the distance that the lines have there, and the middle of a ridge of what comes out is a
   line. (In the deep bed most lines are found otherwise, below.) The distance is `line_amount`
   over the length that is asked for, uneven from place to
   place and held within `line_between`. Where the ways spread, lines split; where they run
   together, lines end. The share `line_left_out` of the lines between two junctions is left out,
   none of them longer than `line_left_out_most`. In the two deeper beds more go where these thin
   out, farther than 1.5 mm from the fovea (`foveal_reach`, 12.2). Lines lie no farther from each
   other than the second number of `line_between`, and where they would have to, to hold no more
   than is asked, a line between two junctions goes with the share by which it lies too close, 1
   less that distance over the one that is asked, whatever its length. So what is left follows
   what is asked down to `least_length`, where the bed ends.
3. *Feet.* The filter knows nothing of vessels. A line is cut about `line_beyond_artery` before
   the wall of an artery and `line_beyond_vein` before that of a vein or of a vessel that is
   neither, whichever wall is the nearest, and stands on that vessel, at the node of its axis at
   whose wall it was cut. In the superficial bed an artery of more than 12 um keeps a zone beside
   it free of lines, as beside a grown bed: the clearance of the eye (the trait `free_zone`, 30 um
   in the median eye) beyond its wall from 20 um on and less below, nothing within 0.05 mm of the
   rim (12.7). Drawn arteries and those of the side trees have it alike, by their lumen, at
   whatever depth they run. Where this zone is wider than the strip in which a line is cut, the
   lines are cut at its border and do not stand on that artery: such an end is an end in the open.
   A vein has no such zone.
4. *Ends.* An end in the open goes on to a line that lies ahead of it within `line_join_mm`, with
   the chance `line_join_share`, or leaves the plane for the bed below. From the end of a branch a
   capillary goes on to a line, or to a vessel of the other kind, that lies ahead of it within
   `line_tip_mm`; from a point that has no direction in the plane it goes to the nearest line on
   any side. These ways are straight, and so are those of the next step. None is laid across a
   piece that stands, of a vessel, of the ring, of a line, of a foot or of another such way: the
   next one is taken, or none.
5. *Ways of the blood.* Lines that hang together and stand on arteries alone, or on veins alone,
   leave the plane once in `line_dive_every` of them. Where no bed lies below they are tied to a
   vessel or a line within `line_rung_mm`, and there an end in the open goes on to a line that is
   so near whatever the chance of step 4 says, also to one that lies a little aside. Below the deep
   bed lies none, so all of its ends do (`deep_line_rung_mm`): readers beside saved scans put the
   pictures with these short links before those without in 12 of 16 orders; links of up to 0.10 mm,
   which make a denser net, came first for four of the eight and last for the other four
   ([validation.md](validation.md), section 7.12). Both rules ask what a whole net of lines stands
   on, and a box has to hold that net. The first is not asked of the two deeper beds
   (`middle_line_dive_every` 0), whose lines are for the most part one net through the whole box
   and beyond it. The second is, and what it ties are small nets: in the built boxes of six fields
   of the eyes 12, 459, 460 and 2001, four of 3 mm at the fovea and two of 1 mm at (3, 1), 15 to 60
   nets of the deep bed stood on one kind alone, 12 to 43 of them were tied, and the largest
   reached over 0.38 mm. In the intermediate bed no net asked for it.
6. *Gaps.* Where a round place between the lines stays free whose radius is above the share
   `line_gap` of the distance that the lines have there, not counting that they lie farther apart
   at an inner edge, a fine capillary crosses it through its middle, from a node beside it to one
   on the other side, with a bow and a swing of its own (`line_gap_bow`). Beside a crowd of
   branches, which bring much of what is asked, the lines lie far apart. So one crosses as well a
   place whose radius is above `line_gap_most` and above the same share of the distance at which
   lines alone would hold what the layer model asks of the bed there. The first of these two is the
   greater where 34.8 mm per mm^2 and more are asked, as they are of the whole bed in 5 of 400
   eyes, and elsewhere the second is, so the net stays the more open the less is asked. The
   capillary crosses nothing that stands. It begins and ends where something of the bed stands
   already; in a gap that has no two such places, as one between branches alone, it can begin or
   end on a vessel on which nothing stood. What is left on its two sides is looked at again, a few
   times. It has `line_gap_lumen` capillary lumens, times a number of its own
   (`line_gap_lumen_sd`), and the lines keep the lumens that they would have without it. A gap is
   measured to the vessels on which the lines stand as well, and stays open where an artery keeps
   the bed away (step 3), where lines were left out because little is asked of the bed (step 2),
   and in a bed all of whose lines are left out. One nearer to the avascular zone than
   `line_gap_outside` stays open too, unless its radius is above `line_gap_edge`: the dark between
   the lines about the zone belongs to its look. The deep bed has the same rule at its inner edge
   (`deep_line_gap_outside`, `deep_line_gap_edge`), so that the vessels along that edge do not
   close to a mesh; elsewhere the share alone counts there (`deep_line_gap`). With a share of 0 no
   gap is crossed: so it is in the intermediate bed.
7. *Lumens.* A line has `line_lumen` capillary lumens in the open and is wider where it stands on
   a vessel and at the inner edge (`line_foot`, `line_edge_lumen`), by the greater of the two.
   With 0 an inner edge does nothing to it; a number below 0, as in the two deeper beds, makes the
   line narrower there, by that share of the lumen that it has. Its *strands*, the stretches
   between two junctions, are wider or narrower than that by a factor whose logarithm is a normal
   number of the standard deviation `line_lumen_sd`, and which is held within `line_lumen_held`.
   Strands near each other on one line share their numbers, and a *tie*, a strand that stands on
   another line at both ends, has `line_lumen_tie` times the lumen (below).

**Whole lines and ties.** At a junction a line goes on in the strand that leaves it the
straightest, if it turns by less than 40 degrees; the way of a strand is read over its first 0.03
mm. So two lines can cross at a junction, of three strands that meet there one can stand on the
line of the two others, and of two strands between the same two junctions the line runs through
the shorter. At a place every line ends: where a vessel comes to the bed, and where a line stands
on a vessel or on the ring. The normal number of a strand is the sum of its own and of those of
the strands before and behind it on its line, each times its length and exp(-d /
`line_lumen_along`), with d the way along the line from middle to middle, over the root of the sum
of the squares of these weights. That is a standard normal number again, so the lumens of a bed
stray as much as if every strand had its own. Counted are the strands that begin within three
times `line_lumen_along` of the middle, each once, also on a line that closes on itself. With
`line_lumen_along` 0 every strand has a number of its own, and with `line_lumen_tie` 1 a tie is as
wide as a line. Both rules are devices of the drawing, chosen because a thread of the published
pictures keeps its brightness farther than from one junction to the next. Whether a path of
capillaries in a retina is of one width all along was not measured here.

A number of the deep bed is the parameter `deep_line_*` of its name, and where there is none the
`line_*` of the superficial bed; one of the intermediate bed is `middle_line_*`, and else that of
the deep bed. Where the deep bed drains on ways, as the next paragraph says, some of these numbers
say nothing of it: the height from which a ridge is a line (`deep_line_level`), what makes the
steering uneven (`deep_line_steer_wall`, `deep_line_steer_uneven`), and of the numbers that it
shares with the superficial bed `line_steer_wall_mm`, `line_steer_lengths` and `line_steer_edge`.
Those of its directions (`deep_line_sight`, `deep_line_way_lumen`, `deep_line_lean`,
`deep_line_smooth`, `deep_line_around`, `deep_line_around_mm`, and of the shared ones
`line_edge_mm`, `line_edge_contrast`, `line_edge_lengths` and `line_lean_mm`) count where no foot
holds the lines, and nowhere with a `downhill_free` of 0. There `deep_line_edge_level` says for
which share of the inner edge the lines run along it; where a foot holds them it says only how
close they lie beside it. All of them still count for the intermediate bed, which has no ways.

**How the deep bed drains** (`downhill.py`). Within `downhill_reach` of its crowns a line of the
deep bed is not the middle of a ridge but a way on which the bed drains. Fine vessels come from
afar, join one after another and reach a foot as a few, so that what gathers there looks like a
small tree of veins. The ridges of a noise know of no such place: they pass each other and cross
like the threads of a web, and so readers had seen them ([validation.md](validation.md), section
7.9).

1. *Downhill.* A place drains to the branch of a crown that costs it the least of those of which
   the 96 nearest nodes are. Near the fovea of the eyes 11 and 12 some places have a cheaper one
   farther off: 18 and 20 % of them by the costs of the open bed and 38 and 35 % by those of the
   inner edge (below), by 0.01 mm in the median and by 0.18 mm at the most. A node of a branch
   costs the way to it and `downhill_road` times the way from there along the branches to the foot.
   One of a small crown costs more: by `downhill_weak` where the branches of the crown together are
   no longer than the first number of `downhill_weak_mm`, by nothing from the second on, and in
   proportion between. So a strong gathering takes more of the bed than a weak one beside it. A mm
   that leads round the fovea counts for less than one that leads straight towards it: for
   `downhill_around` of it, and for `downhill_around_edge` at the inner edge, going over from the
   one to the other as a bell of `downhill_around_edge_mm`. So near the dark middle the ways run
   far along its edge before they come to a crown. (With such a rule the plane is a cone about the
   fovea, on which the shortest way to a branch is a straight line where the cone is laid flat;
   `downhill_reach` is measured on it.) The slope of that cost, smoothed over 0.03 mm, is the
   direction in which the bed drains, and the lines stray from it by `deep_line_wander_deg`, as
   those of the other beds do from theirs.
2. *Along the inner edge.* No crown lies inside of the inner edge, so ways that begin beside it
   would stand on it side by side like the teeth of a comb. There the direction turns along the
   edge, to the side to which it leans already, within a bell of `downhill_edge_mm` where it leads
   away from the edge and of twice that where it leads towards it.
3. *Hold.* A foot holds the lines about it to the ways that lead to it over a length of its own:
   the first of `downhill_hold_mm` and so much of what the second is longer as the third power of a
   number that is drawn evenly for its place, so that a short hold is more frequent than a long
   one. Over the next `downhill_hold_over_mm` it lets them go. Beyond that a line takes the
   direction that it would have in a bed without ways, which strays by `downhill_free_deg` more in
   waves of `downhill_free_lengths`, in the sense that leads downhill: with the share
   `downhill_free`, and with less of it (the power `downhill_across`, 0.15, of the cosine between the two) where that
   direction leads across the way to the foot. So most lines still come to a foot and hardly one
   closes a ring, but they do not point at the feet from afar like the spokes of a wheel.
4. *Streams.* The noise is filtered along these directions as in step 2 above, everywhere by the
   same number, `deep_line_steer`. From every cell of the lattice, 5 um wide, a way goes on to one
   of the eight cells beside it: the highest of those that lie ahead, where one that is straight
   ahead counts as higher. So the ways keep to the ridges, and two that meet are one from there on.
   With a `downhill_shortest_mm` above 0 a way that has run less far as a line where it joins
   another, or where it ends, is left out.
   A way ends in the cell of a node of a branch or in one of the four beside it; where another
   comes towards it and the two lead into each other, so that one line runs through both; or where
   nothing lies ahead of it. Of the cells about the fovea of the eyes 11 and 12, in fields of 1.8
   and 3 mm, 71 and 82 % have a way that ends at a branch, 21 and 17 % one that ends at such a
   meeting, and 8 and 1 % one that ends in the open; of the cells that a line has 29 and 17 % do
   not lead to a branch. Of 2,239 such meetings in the two built boxes 2,183 are two or three
   cells, and the others rings of 4 to 11. A line runs where `downhill_from_mm2` of the bed or more
   drain through a cell, 64 cells with the defaults: it begins where so much has come together. At
   the inner edge `downhill_from_edge` times as much has to, and the less the farther outside it,
   as a bell of `downhill_from_edge_mm`; a line that has begun goes on to the end of its way, also
   where that comes nearer to the edge. So the vessels at the edge are few, long and far apart.

Nearly all of the deep bed lies within that reach. In the fields of 3 mm at the fovea of eleven
eyes every cell of the field proper outside the inner edge has a crown within it; so has every one
in six fields of 1 and 2 mm as far as 9.4 mm from the fovea, one of them on a nerve head. At most 3
in 10,000 of these cells have no direction. Farther from every crown, and everywhere with a
`downhill_from_mm2` of 0, the lines are the middles of ridges. What comes after is the same for
both kinds: how lines are cut at a vessel, joined, left out and given their lumens, and how the
gaps between them are crossed. The intermediate bed has no ways of this kind. In what order the
capillaries of a retina join each other was not measured for this rule, which is a device of the
drawing, chosen by readers (below).

**The deep bed of one eye beside that of another** (`deep_eyes_differ`, 0 by default; `octa_dataset`
and the shipped model specification ask for 1). With 0 the rules of the deep bed have the same
numbers in every eye, and its beds differ by their vessels alone. With 1 an eye has numbers of its
own: each of the 25 entries of `bed_params.DEEP_OF_AN_EYE`, 30 parameters in all, stands at its first
value or at its second, by a hash of the eye and of the place of the entry (`tissue.STREAMS`,
`deep_of_the_eye`), and `downhill_across` is 0.02 for all. So one eye has long holds and another
short ones, one has 0.8 of the lines and another all of them, and so on. A parameter that was given
another value than its default keeps it. The numbers count from the laying of the deep bed on: the
plan, the side trees and the two beds above are those of the same eye without it, but for what the
removal and the ties between the beds make of another deep bed. The description of a network says
them under `side_trees`, `deep_of_the_eye`. Such a field needs a `halo` of 1.82 mm, as the ways are
read up to 1.813 mm upstream; those two ask for 1.85. The pairs of values are the ends of what was
tried, no spread that was measured on retinas. Half of the eyes stand at either end of a number and
none between: that is how the readers' test was built (docs/validation.md, 7.12), no finding.

**How wide the vessels of the deep bed are.** The lumen that a line or a crown gives a piece of the
deep bed is multiplied by four factors, one after the other:

1. *that of the place*, whose logarithm is a smooth noise of the tissue of `deep_patch_sd` with
   wavelengths of `deep_patch_lengths`;
2. *that of the inner edge* of the lines, 1 + `deep_rim_wider` x exp(-(o / `deep_rim_wider_mm`)^2),
   with o how far the place lies outside that edge. With the default, 0, it is 1. With 0.35, the
   number of before, the vessels beside the dark middle are the widest, as they are the brightest
   in published pictures. In saved scans of the same device they are the dimmest, and so a line
   itself is thinner there (`deep_line_edge_lumen`; [validation.md](validation.md), section 7.12);
3. *that of what drains through it* (`drains.py`). From every node that a foot can be reached
   from, blood takes the way along the bed that costs the least, a piece its length over its
   lumen, which counts from 0.3 to 3 capillary lumens. The ways are trees, one about every foot.
   The share of a piece on a way is its own length and all that comes to its far end; a piece
   between two branches of these trees drains one half to either. Of two pieces between the same
   two nodes the one that the network keeps is reckoned (step 7 of 12.11), here and for the
   strands of the next factor. The factor is the share over `deep_drain_unit` to the power
   `deep_drain_power`, held between the two numbers of `deep_drain_held`. So a crown is a small
   tree with a stem, and a line that others join on the way to a foot is wider than they are. These
   ways follow from the bed as it lies, and not from those by which its lines were laid;
4. *that of its way*: along every strand, the pieces from one junction of the bed to the next, the
   logarithm of the lumen goes up and down by a smooth noise of `deep_sway_sd` with wavelengths of
   `deep_sway_lengths`. Every strand reads a part of the noise of its own, by the name of the
   strand, so that vessels side by side do not go up and down together.

The vessels of the intermediate bed have the fourth factor as well. Whatever the factors come to,
no vessel of the two beds is thinner than 5.5 um or wider than 12 (`deep_held_um`): in the fields
of 3 mm at the fovea of eleven eyes the factors alone would make them 0.5 to 41 um wide. So about
half of the length of either bed has the least of these widths, 47 % (41 to 55) of the deep one and
53 % (44 to 65) of the intermediate one in the mean of these eyes. All four factors are devices of
the drawing. They were chosen because in published pictures of the deep slab the bright lines
gather at places like the twigs of a small tree and brighten and fade along their way, which counts
bear out ([validation.md](validation.md), section 7.9); no lumen of a deep bed was measured for
them. A power of 0.18 is below that of a tree whose radii go with the cube root of the flow (0.33).
With 0.32, wider bounds and lines less like each other eight readers put the pictures of six eyes
behind those of the bed as it is in 32 of 48 orders.

**Corners at the branches.** Where a branch leaves a drawn vessel or a side tree, the vessel does
not run straight on but bends away from the branch, as if the place were drawn a little to the
branch's side. The last thing that a field does to the courses of its vessels (step 9 of 12.11) is
that it moves the plane about every such place, the *foot* of the branch: the foot itself by
`side_tree_pull_um` in the direction of the branch, a place beside it by the less the farther off
it lies, in proportion, and one `side_tree_pull_mm` away not at all. Every point of the network
moves with it, whatever vessel it is a point of, in every bed. So what hangs together does so
still, and vessels that run beside each other keep beside each other. No depth and no lumen is
another.

- *What a foot is.* A node at which three pieces or more meet that belong to drawn vessels or to
  side trees and have 9 um of lumen or more. The two widest are the vessel that goes on, and each
  of the others begins a branch. So the end of a drawn vessel from which one side tree goes on is
  no foot, nor is a place at which two vessels cross, which have no node in common there. The
  forks of the crowns are none: their branches lie in the deep bed.
- *How far it is drawn.* In the direction of the straight way over the first 0.05 mm of the
  branch. By less, in proportion, where the branch has less than 0.6 of the lumen of its vessel,
  the thinner of the two pieces; and by less from 0.9 of it on, down to nothing where it is as
  wide, because two such are the arms of a fork. How wide the vessel itself is does not count: a
  fine one is drawn as far as a wide one. What several branches of one foot do is added, and comes
  to no more than the most that one of them does by itself.
- *Nothing folds.* What several feet do to a place is added as well. Where the pulls of all the
  feet within twice `side_tree_pull_mm` of one, its own among them, add up to more than 0.75 of
  `side_tree_pull_mm`, that foot pulls by so much less. So no place is moved against another by
  more than 0.75 of their distance: any two keep a quarter of it at the least, and vessels that do
  not cross do not come to cross, but where the straight pieces between two points cut a curve.

That is a device of the drawing. It was chosen because the larger vessels of the published
pictures have such corners where those of the model ran nearly straight on. That a junction is
drawn towards its branch is also what the balance of the walls of its three vessels would do, but
no such balance is solved here.

Looked at once, with a pull of 16 um over 0.11 mm, on seven fields of eyes whose template did
not lean yet (4.2): 1 mm at the fovea of the eyes 11, 12, 2001, 2002, 2003 and 6001, and the
small field of the tests. By the median over the feet of a field a vessel turned away from its
branch by 16 to 20 degrees, where it does so by 6 to 9 without corners, and the branch stood at
61 to 67 degrees to the way on (56 to 60). A built box had 499 to 742 feet, of which 38 to 147
were held down by their neighbours, and no point moved by more than 43 um. No node of the
terminal ring moved in any of them, since vessels that arrive at the zone have no branch near it
and others keep from it; the label of the zone moved by 2.6 um at the most, where a line behind
a gap of the ring did.

**A field with side trees.** It is built in the steps of 12.11, but for this:

- *The layers.* Eight parameters of the layer model have values that belong to the side trees,
  where nothing else is said (`layers.SIDE_TREE_LAYERS`, 12.2): the pit is longer along the
  horizontal, the superficial bed stays in the ganglion cell layer up to the zone, the two deeper
  beds begin farther out, the intermediate one lies deeper, and the outline of the zone is half as
  ragged.
- *The drawn vessels* are those of a rule of their own. They wind a little beside the segments
  of the node table, are ironed to arcs where they are thin, lose ends that run into others,
  turn round or leave their vessel backwards, keep their lumen where such an end was a branch of
  them, and are thinner towards their ends (12.6).
- *The trees of the eye* are grown once, on the drawn vessels over the whole fine mesh, when
  the first field on a plan asks for them, and are kept with the plan (`EyePlan.kept`). Their
  nodes stand on the fine mesh less `fine_inset`, outside the declared outline of the zone and
  farther than 1.05 disc radii from the centre of the disc; a vessel that comes to the zone
  ends `side_tree_ring_farther` outside that outline.
- *The trees of the box* are taken by the node: every tree node that lies in the box on which
  the beds are grown, whatever box the foot of its tree lies in. A part of a tree can so stand
  without its foot in the halo, and no piece of it comes into what is saved, because the halo
  is not below what a tree can reach. A piece of a tree has the kind of its tree, the label of
  the superficial bed and the role of an arteriole or of a venule of a bed (12.4). Over the first
  0.06 mm from its foot a tree comes down from the depth of the drawn vessel to that of the
  superficial sheet.
- *The superficial bed* is asked for what the trees leave of the length of the layer model, without
  the dip about the zone (12.7), and is laid from 1.03 disc radii of the centre of the disc
  outward. Of the places of a grown bed (12.9) it has the terminal ring alone. The ring lies on the
  rim, has no capillary along the share `side_tree_ring_broken` of its length, in stretches of
  about 0.1 mm and never where a vessel arrives, and a capillary joins it to every vessel that
  does. A vessel that arrives passes the ring by a few um before it ends. The lumens of the bed,
  the ring among them, go up and down from place to place by a smooth noise (`superficial_patch_sd`
  with wavelengths of `superficial_patch_lengths`), to between 0.89 and 1.13 times what they were.
  That is a device of the drawing: smoothed over 0.2 and 0.3 mm, and away from the wider vessels,
  the four published pictures of the superficial slab have greys that stray over the field by 0.070
  (0.055 to 0.090) and 0.057 (0.045 to 0.073) of their mean, nine pictures of the model with a
  spread of 0.12, of eyes of before, by 0.070 and 0.047, and those of a model with even lumens by
  0.041 and 0.029. The spread was halved when the superficial bed was chosen anew beside saved
  scans, which are more even ([validation.md](validation.md), section 7.12).
- *Where a deeper bed ends.* At the fovea at its inner edge, however little is asked of it there;
  and towards the periphery where less than `least_length` is asked, farther than 1.5 mm from the
  fovea (`BedFields.ended`, 12.7). No line of the two deeper beds stands beyond that, and of the
  deep bed no foot, no landing and no crown. With the layers of the model that is the end of the
  intermediate bed in the outer part of the fine mesh; the deep bed is asked for more everywhere.
- *The intermediate bed* has the places of every field: the ends of the lines that left the
  superficial bed, the venous places and the hubs of the arterial pathways (12.9). No arm leaves
  one. A place is a point on which a line stands that meets it, and from one that no line meets a
  capillary goes on: from an arrival ahead, in the direction in which its line left the bed above,
  and from a place of a pathway to the nearest line. Hubs feed the bed and venous places drain it,
  and the lines run from the one to the other. The bed goes up and down in its thickness by a
  smooth noise of `middle_level_um` and keeps to that thickness less `icp_keep_um` at either limit
  (12.7). Its lines have 0.80 capillary lumens in the open (`middle_line_lumen`) and, unlike those
  of the superficial bed, hardly more at a vessel and less at the inner edge. They go up and down
  along their way (above), and are a little wider or thinner from place to place by a factor whose
  logarithm is a smooth noise of `middle_patch_sd` with wavelengths of `middle_patch_lengths`, held
  between the two `middle_patch_lumens`: so the bed shows more faintly in a picture of the deep
  slab. Both are chosen for the pictures, and neither is a measurement of the bed. In the fields of
  3 mm at the fovea of eleven eyes half of the length of its capillaries (44 to 65 %) has the 5.5
  um below which no lumen of the two deeper beds goes (above), and 0.4 % (0.7 at the most) the 12
  um above which none does; of the lines of the deep bed 8 % (5 to 11) have 12. Half of the length
  of the capillaries of the superficial bed is wider than 7.8 um (7.0 to 8.4). Nothing holds their
  lumens: 8 % of it (5 to 16) is 5.5 um wide or less, and the thinnest piece has 3.1 to 3.8 um. The
  bed begins at its own depth and not on the sheet of the superficial bed (`icp_blend`, 12.2), and
  its lines begin `middle_edge_farther` outside its inner edge. Of this bed 2.7 mm (1.0 to 3.8 in
  the eleven eyes) lie nearer to the fovea than the innermost piece of the deep bed in the same
  sector of ten degrees, and the deep slab of neither preset for side trees (13.3) holds any of
  that.
- *The deep bed* has the ends of the lines that left the intermediate bed, the feet of the
  collecting venules and the landings of the arterial pathways. A venous pathway that drains the
  bed has its foot 14 um beside its terminal and no vessel in the plane of the bed: no piece of
  such a network is a collecting venule of the deep bed (role 6). About every foot grows its
  crown, and the lines run to the crowns. Of those that come within 20 um of one, 66 and 80 %
  stand on it in the eyes 11 and 12; the others end beside it and go up to the intermediate bed as
  a line does that ends anywhere. That share hangs on `line_cell`, since a way ends one cell from
  a node: with cells of 7.5 and 10 um, for the 5 um of the default, it is 45 and 36 % in the eye
  11. A piece of a crown is a venule of the bed (role 3) and belongs to the pathway of its foot.
  The venule that goes up from the foot has `crown_venule` capillary lumens, times `pathway_lumen`,
  as every arteriole and every venule of a pathway has between two beds that share of the lumen
  that it has in a field without side trees: a wide vessel that goes down steeply is a bright spot
  in a picture, and published pictures of the deep slab have few of them. The capillaries between
  beds keep their lumen. The lines begin `deep_edge_farther` outside the inner edge of the bed, and
  farther along the horizontal through the fovea, by `deep_edge_wide` times the square of the
  cosine of the angle from it, more or less from place to place (`deep_edge_rough`). No foot and no
  landing lies nearer to that than `deep_points_from_edge_mm`, and no branch of a crown nearer than
  `deep_crowns_from_edge_mm`: what runs along the dark middle are lines. That middle is wider than
  high in real eyes: 1.46 to 1.78 mm by 1.13 to 1.38 mm in the four published pictures of 7.9
  ([validation.md](validation.md)), 1.01 by 0.82 mm in 30 eyes of Hussain and Hussain 2016, whose
  superficial zone was round (0.66 by 0.66 mm). With the slabs of `plex_3mm_matched` a picture
  shows the end of this bed nowhere: the slab begins below the bed there and cuts it farther out
  (13.3). How wide the vessels of the bed are, those of its crowns among them, stands above. The
  length of the crowns is not taken off what the bed is asked, so it holds more than the layer
  model asks of it.
- *What leaves a deeper bed.* An end in the open of a line of the intermediate bed leaves the
  plane where the deep bed stands. For an end of the superficial or of the intermediate bed the
  bed below stands from where its lines begin, which is farther out than its inner edge: an end
  between the two stays in its own bed. Where no bed stands below, and everywhere in the deep bed,
  an end of a line of a deeper bed rises to the nearest node of a bed above within `rise_reach`;
  one that finds none ends blind and goes. Between two nodes at one distance the one of the
  smaller x is taken, then of the smaller y: the nodes of lines lie on a lattice.
- *The label of the avascular zone* (`outline_mm`, 12.4) is the innermost closed way about the
  fovea of the vessels of the finished network, drawn or not and of whatever bed, as they lie in
  the plane (`beds.way_about_the_origin`): where two of them cross, the way turns from the one to
  the other, and a capillary that runs straight down is one place of it, at which the vessels of
  its two ends meet. In a gap of the ring it goes round by the lines behind the gap, so the label
  is the hole that the vessels leave, and larger than the line of the ring
  (`ring_outline_deg_mm`). Inside it lies only what hangs into the zone from one place, as the
  ends of vessels that arrive. Where the built box holds no closed way about the fovea the label
  is the line of the ring, as it is without side trees. No rule that lays a vessel reads the
  label.
- *A bed without a line* is a bed: with numbers that lay none, as a share of 1 of the lines that
  are left out, a field has the drawn vessels, the trees and the vessels between what stands, and
  no error. Where there is no line for another reason than that share, as with a `line_level` of
  50, fine capillaries cross the superficial bed from vessel to vessel, unless `line_gap` is 0.
- *Every other step is that of 12.11*: the vessels between a terminal and its places, the
  capillaries between beds at hashed nodes, the bed of the nerve fibre layer, the removal of what
  lies on no way, the ties of bare terminals, the courses and the waviness, after which come the
  corners (above). Of the numbers of the grown beds these steps read `a1` and `v1` for the ties of
  bare terminals and for the ends of the capillaries of the nerve fibre layer, `step` for the
  nodes of the terminal ring and for the chance of a capillary between beds, `least_length` for
  where a bed stands and `ring_depth` for whether the halo holds the fovea; they read no arm
  (`arms_*`), no `v3` and no `bridges_edge`, so the inner edge of a deeper bed has no capillaries
  more than the rest of it (12.9). The end of a branch beyond the last line that stands on it is a
  dead branch, and the removal takes it, as it takes the end of a vessel that arrives at a piece
  of the ring between two gaps on which no line stands. So a network does not hold its trees
  whole, while the lumens of the trees and the length that they take off the bed are those of
  whole trees.
- *The gaps that the removal opened* in the superficial bed. The lines had kept their distance
  from the branches that go, and left round places without a vessel where these had been. By the
  rule and with the numbers of 6 fine capillaries cross them (`lines.Gaps.crossed`), before the
  bare terminals are tied: the gaps are measured to what stands now, and those that stayed open
  when the bed was laid stay open. Such a capillary begins and ends at a node at which a line or
  the ring ends that stands, which can be the place at which a line stands on a vessel; from there
  it comes to the depth of the bed over `line_sink`, as a line does. It hangs on what the removal
  has left, so nothing is looked at for dead branches again. The deeper beds have no such step.
- *The pathways* to the beds stand on the ends of the drawn vessels (12.6), which another rule
  draws here, and where an end went no stem begins: so there are fewer of them about the fovea.
- *The description* of the network has the key `side_trees`: the four distances of this list that
  are no parameters (`from_the_disc_radii`, `lines_from_the_disc_radii`, `blend_mm`,
  `take_off_passes`), how the trees of the box were taken ("by the node"), and the counts of the
  forest of the eye (`forest`), of the lines of each bed (`lines`, `lines_of_the_intermediate_bed`,
  `lines_of_the_deep_bed`), of the crowns (`crowns`: feet, feet without a branch, nodes, ends of
  branches and their length in mm), of the corners (`corners`: the feet of branches, and how far
  these move a point at the most, `farthest_mm`) and of what became of the trees (`field`; it has
  the number of the capillaries that crossed a gap after the removal,
  `gaps_crossed_after_the_removal`). The counts are of the built box, the halo with it. The ends of
  the pathways, the feet of the collecting venules and the crossings that the description lists lie
  where the corners brought them, so an artery and a vein of the network cross at a listed
  crossing; the places at which the removal left something standing and those of bare terminals are
  places of before the courses. A data set knows such a network by this key and by nothing else
  (13.8).

**What is refused**, by the name of the parameter, where a field is asked for, where it is checked
and where its parameters are asked without an eye (`check_field`, `check_parameters`): `stems` 0,
because the drawn vessels of such a field are kept segments and stems; a `tree_piece` above 0.017
mm, because a tree reads the walls of the drawn vessels at their nodes; a `halo` below
`side_tree_farthest`, one below three times `crown_longest`, `crown_clear` and 0.014 mm, from as
far as which a venule can say what crown stands at a place, one below three times
`side_tree_pull_mm` and 0.067 mm, from as far as which a branch can say where a vessel lies, one
below three times `line_lumen_along` or `deep_line_lumen_along`, from as far along a line as which
its lumen can follow, one below 1.5 mm where `deep_drain_power` is above 0, and one below how far
upstream of a line of the deep bed the ways begin that make it one (1.43 mm with the defaults, 1.81 mm
with `deep_eyes_differ` 1, by
what a line needs at the inner edge); a `side_tree_pull_um` of more than 0.75 of
`side_tree_pull_mm`, with which one branch alone would move places past each other, and a
`side_tree_pull_mm` of more than 0.5 mm; and a number of the drawn vessels, of the trees, of the
crowns, of the lines of a bed and of their lumens, of the ways of the deep bed, of the depth and
the edge of the deeper beds or of the ring with which nothing can be laid or with which an array
would have no bound. A number that a deeper bed takes from another is refused by the name under
which it stands. Two things are refused only where the field is made: a plan that keeps the trees
of another fine mesh, and a box too large for the cells of the modules. Numbers with which a bed
has no line are not refused, but for a `downhill_from_mm2` above 0 that fewer than eight cells of
the lattice of the lines drain (0.0002 mm^2 with the default `line_cell`).

**What the numbers rest on.** The numbers of the drawn vessels under side trees, of the trees, of
the lines of the superficial bed, of the layers and of the preset `plex_3mm_matched`, but for its
deep slab (13.3), were set together, so that pictures of the superficial slab in a field of 3 mm
at the fovea come near to five published pictures of one device, one eye each, by about a hundred
numbers of a picture and by what readers named against the simulated ones (`docs/validation.md`,
section 7.9, with the outcome). They are the settings that did that, and no measurements: no study
of a retina stands behind the length of a branch, the distance of two lines or the winding of a
vessel, and the likeness says nothing about other pictures, the deeper slabs or another part of
the retina. The zone beside arteries is that of the grown beds (12.7), whose width was set by
published ones (`docs/validation.md`, section 3.9, I2).

The numbers of the two deeper beds and of the crowns were chosen by a search over the settings of
the deep bed and of the camera together, on numbers of four published pictures of the deep slab of
one device (13.3), then by readers that put versions of three eyes in the order of their likeness
to these or were asked which pictures of a set are real, and last by counts of the published
pictures: how far a line can be followed, how strongly lines near each other share a direction,
how strong the places are at which lines gather, how many lines cross a circle about one, and how
the brightness changes from place to place, with the distance from the dark middle and along a
line. The trunks of the crowns and the last three factors of a lumen came from what readers wrote
who told the pictures of a version without them from published ones: stars of equal spokes, and
lines of one brightness everywhere. That the lines of the deep bed begin at its edge in the layer
model is no finding on a retina either: the rim of the deep dark middle of those pictures is taken
for the place at which the device cuts its slabs (13.3). They are no measurements, and no study of
a retina stands behind one of them. How readers that were AI vision models took a deep picture of
the model among published ones is in `docs/validation.md`, section 7.9.

That the lines of the deep bed are ways, the numbers of these ways, and those of the crowns, of the
directions and of what drains through a vessel, as they were until 28 December 2026, were chosen by
readers alone: ten comparisons of two versions each, of the same six eyes, by eight new readers
each time, who said for every eye which of the two is nearer to the four published pictures beside
them. The version before the ways came first, 31 to 17, against the same with lumens that differ
over longer distances and with no collecting venule beside the rim, and the first form of the ways
before that version in 46 of 48 orders. The numbers of then came before each of seven other sets,
with 29 to 43 of 48. Then a fault was mended: ways ended two cells before a branch, and a line that
is cut at a vessel stopped beside it. With ways that end one cell away the pictures came first in
41 of 48 (`docs/validation.md`, section 7.9, has every one). The readers were AI vision models. No
count of a picture was a target of that search.

On 28 and 29 December 2026 further comparisons of that kind, of three to six versions at a time,
chose what lies along the inner edge, the least lumen and how far the lines stray. A version with
ways that run along that edge, with fewer beginnings and with open gaps beside it came before that
of before in 41 of 48 orders, and the same with no foot and no branch of a crown there and with
ways that keep more to the edge before that one in 31 of 47; one with a least lumen of 4.5 um
before the same with 3 um in 43 of 48, and with 6 um before 4.5 um in 38; and lines that stray by
14 degrees before those that stray by 26 in 38. Not taken were, among others, a larger part of the
intermediate bed in the deep slab, lumens uneven along a line, strengths of the feet that differ
more, feet farther from the edge and straying that grows with the distance from a foot. The rules
of the camera that were chosen beside them are in 13.3, and every comparison is in
`docs/validation.md`, section 7.9.

On 29 December both layers were set anew beside saved scans of the same device in the place of
published pictures, by the same kind of readers: forty-one numbers in eight steps, four of the side
trees and the superficial lines and four of the two deeper beds. The comments of
`retina/bed_params.py` name the step (S1 to S4, D1 to D4) with every number that it changed, and
`docs/validation.md`, section 7.12, has the steps, what was not taken, and what strict tests of the
outcome gave. So the numbers of the side trees, of the lines and of the deep bed that carry such a
mark are of saved scans, and the others are those of the searches above. How far a foot holds the
lines about it and how free the others are (`downhill_hold_mm`, `downhill_hold_over_mm` and the
three `downhill_free*`) was set just before by measures, on scans of six eyes beside the same 73
saved ones. These are no measurements of a retina either.

The numbers of the bends at which branches leave and of the calm of the lines at the avascular
zone, and those of the larger vessels, as they were until 29 December 2026, were set by later
searches on five published superficial pictures of the same device, those of the articles of
`docs/validation.md`, section 7.9, and on eyes whose template did not lean yet (4.2) and whose
drawn vessels were turned by the two devices that are gone (12.6). So were, by counts of those
pictures, the ironing of the thinner drawn vessels (how often a larger vessel turns by more than 80
degrees within 0.12 mm between two branches) and what lies along the avascular zone: how ragged its
outline is, how closely the lines follow it and how near to each other they lie there (which share
of the length of the fine lines within 0.2 mm of the rim runs along it, and how far the rim strays
from a smooth curve). Those of them that carry a mark S1 to S4 were set anew since (above). They
are no measurements either, and no study of a retina stands behind one of them.

**What was built**, once and on one machine, with the defaults. Of every field: its nodes and its
pieces, field and margin; and of the field proper the mm of vessel per mm^2 of the three beds, by
their labels and without the drawn vessels, so of the superficial bed with the side trees and of
the deep bed with its crowns; and of the crowns alone.

| Field with side trees | Nodes | Pieces | Superficial | Intermediate | Deep | Crowns |
|---|---|---|---|---|---|---|
| eye 11, 3 mm at the fovea | 126,737 | 132,826 | 24.6 | 12.2 | 27.0 | 2.5 |
| eye 12, 3 mm at the fovea | 120,575 | 126,495 | 23.8 | 12.0 | 25.8 | 2.9 |
| eye 2001, 3 mm at the fovea | 128,926 | 135,303 | 24.2 | 13.7 | 29.4 | 2.8 |
| eye 2006, 3 mm at the fovea | 129,729 | 135,964 | 25.2 | 12.6 | 27.7 | 3.4 |
| eye 2008, 3 mm at the fovea | 129,375 | 135,622 | 24.3 | 13.8 | 28.1 | 2.9 |
| eye 6001, 3 mm at the fovea | 128,964 | 135,306 | 25.0 | 12.4 | 27.3 | 3.6 |
| eye 12, 6 mm at the fovea | 397,344 | 417,644 | 23.8 | 12.2 | 31.5 | 3.5 |
| eye 2003, 1.5 mm at (-2.4, 1.7) | 53,521 | 56,563 | 27.9 | 14.9 | 41.2 | 5.1 |
| eye 2003, 2 mm at (4.6, 0.4), on the nerve head | 61,996 | 64,420 | 6.4 | 3.8 | 10.4 | 1.3 |
| eye 12, 1.5 mm at (0.6137, -0.4051), the small field of the tests | 38,333 | 40,040 | 22.6 | 10.0 | 19.1 | 2.3 |

In all of them no vessel of the field proper that is not drawn ends blind, none lies on no way
from a drawn artery to a drawn vein, and the removal left nothing standing in what is saved. The
forest of eye 12 has 272,415 nodes in 7,654 trees and 20,788 branches, and 5 of its vessels arrive
at the zone.

What a bed in lines holds follows what is asked of it from place to place, by the distance of its
lines, and need not equal it. In the ring of 0.7 to 1.4 mm about the fovea of eye 12 the layer
model asks 24.6, 19.4 and 18.9 mm per mm^2 of the superficial, the intermediate and the deep bed,
and they hold 25.8, 13.8 and 27.8, the side trees and the crowns with them. Over the fields of 3
mm at the fovea of twenty eyes the superficial bed holds 1.03 times what is asked (0.97 to 1.14),
the intermediate one 0.65 times (0.58 to 0.72) and the deep one 1.52 times (1.43 to 1.71). In 21
fields of 1 to 6 mm off the nerve head, of the eyes 12, 2001, 2003 and 2005, that goes with the
distance from the fovea. The superficial bed holds 0.9 to 1.2 times what is asked out to 5 mm, and
1.1 to 1.8 times it farther out, where its gaps are crossed though less is asked. The intermediate
bed holds 0.5 to 0.8 times it and mostly nothing beyond some 7.5 mm, where less than 3 mm per mm^2
is asked. The deep bed holds 1.5 to 1.9 times it everywhere but within 1 mm of the fovea. How far
apart the lines of the deeper beds lie and how many gaps are crossed was chosen on pictures of
fields at the fovea alone ([validation.md](validation.md), 7.9 and 7.12) and not on these lengths,
which are of histology (12.2), and no picture was looked at for what the rules do farther out.

**Rows of section 3.9 of [validation.md](validation.md) on two eyes.** Some of them ask whether
the rules of such a field do what they say, or what the beds have become. They were read on the
field of 3 mm at the fovea, once with side trees and once without. That is no validation of such
fields, and two eyes are no sample.

| Row | Eye 12, with side trees | Without | Eye 2001, with side trees | Without |
|---|---|---|---|---|
| H6, places at which two vessels of one bed cross at one depth | 36 | 2 | 33 | 1 |
| H7, the same of a superficial and an intermediate vessel | 0 | 7 | 1 | 6 |
| H1, length inside the lumen of a drawn vessel, mm per mm^2 | 0.031 | 0.072 | 0.085 | 0.086 |
| I1, capillaries within 20 um of arteries of 20 to 70 um, over those farther away | 0.08 | 0.01 | 0.14 | 0.01 |
| I2, width of the zone beside arteries of 20 to 30 um, um | 23 | 43 | 24 | 42 |
| I2, beside arteries of 30 to 45 um, um | 23 | 37 | 21 | 42 |
| I3, the same, of half the density, beside arterial twigs under 15 um, um | 15 | 5 | 15 | 0 |
| I4, beside kept veins under 45 um, um | 15 | 0 | 10 | 0 |
| D2, area of the avascular zone, mm^2 | 0.49 | 0.39 | 0.17 | 0.14 |
| D2, its acircularity | 1.11 | 1.09 | 1.10 | 1.05 |
| D3, the deepest point of a vessel inside its label, um | 0.0 | 0.2 | 0.0 | 0.0 |
| D7, its area on the graph over that of its label | 0.996 | 0.995 | 0.993 | 0.992 |
| D5, the largest circle without a vessel of the intermediate bed, um | open | 724 | open | 475 |
| D5, without one of the deep bed, um | open | 873 | 680 | 598 |
| E4, collecting venules of 10 um and more, per mm^2 | 0.0 | 3.4 | 0.0 | 1.7 |
| E6, pathways that feed, per mm^2 | 4.8 | 8.4 | 2.6 | 6.1 |
| E6, pathways that drain, per mm^2 | 2.6 | 7.8 | 2.6 | 6.0 |

The zone beside arteries is asked as that of a grown bed, and I2 reads it narrower: lines come to
their full density at its border, where a grown bed thins out over 90 um. What stands within 20 um
of a wall is nearly all of capillaries that stand on a vessel there. D5 needs a zone that the
vessels of the bed close but for openings of 20 um. The lines of the intermediate bed leave wider
ones at the fovea of both eyes, and those of the deep bed at that of eye 12. E4 counts the
collecting venules that are 10 um wide, and there is none: those that go up from the feet of the
deep bed have `crown_venule` times `pathway_lumen` capillary lumens, 8.0 and 8.5 um in these two
eyes and at most 9.0 in eleven.

**The same tissue from every box** was looked at on twelve fields of the eyes 12 and 2003, of 1 to
2 mm: at the fovea, beside it, on the nerve head and at the edges of the fine mesh; and on the
fields of 3 mm at the fovea of the eyes 459 to 462. Each was built with a halo of 1.5 and of 2.0
mm. Fifteen of the sixteen save the same pieces with both. In three of the fifteen a few pieces of
the deep bed have another lumen: 5 of 40,040 by less than 0.1 %, 12 of 145,269 by up to 2.4 % and 1
of 141,851 by 0.1 %. One field does not save the same pieces, that of 1 mm at (8.8, -3) of eye
2003, beyond the nerve head: of 19,186 pieces with the one halo and 19,187 with the other, 70 and
71 are of that build alone, up to 0.12 mm inside the border of what is saved, and 118 have another
lumen, by up to 16 % and up to 0.31 mm inside it. Six pairs of overlapping fields of the eyes 12,
2001, 2003 and 2005 hold the same pieces where both are, five of them with the same lumens; in the
sixth 3 of 24,630 pieces have another, by less than 0.1 %. Eight fields of 0.2 mm about the fovea
of eye 12 hold the same as the one of 3 mm about them. Of 24 such fields 5 to 9 mm from the fovea,
held against one of 6 mm, none has a piece more or less, and in one of them 100 pieces have another
lumen, by up to 2.2 %. Every difference lies in the margin of 0.4 mm that is saved about a field,
and none in a field proper. That is a measurement and no proof, and a field that was not looked at
can differ in its margin as that of eye 2003 does.

The same twelve fields say what the removal (12.9) leaves far from the fovea. None has a vessel
that is not drawn and ends blind in its field proper. But in three of them, of 1 mm at (-9.4, 0)
and (-6.5, 5) in eye 12 and at (-9.3, 0.5) in eye 2003, branches on no way from an artery to a vein
that are wider than `prune_reach` were left standing, 130 to 225 pieces in what is saved, with
either halo; and in the last of these 5 of the 610 vessels of the field proper are of such a
branch.

How far what is laid reads has these parts: the drawn vessels and the trees with the bends from
which they leave are made for the whole eye, and no box enters them; a crown follows from the feet
within twice `crown_longest` and `crown_clear`, those outside the box among them; a vessel is
moved by the branches that leave vessels within `side_tree_pull_mm` of it, by as much as the
branches within twice that of these allow; a line reads its direction from the nearest wall within
`line_sight`, smoothed with the directions about it; where a line of the deep bed runs follows
from the crowns within `downhill_reach`, those outside the box among them, and from the ways that
come from upstream (12.11); a strand of a line shares the lumens of those that begin within three
times `line_lumen_along` of its middle, and which strands those are follows from the lines at
their junctions; a piece runs as its blood does by ways of at most 0.6 mm; parts of the
superficial lines that hang together leave the plane by what the whole part stands on, and such a
part can be longer than the halo is wide; and which gaps are crossed, and between which places,
follows from all that stands about them, the capillaries across the gaps beside them among it,
which are laid in turn, so that one gap can depend on the next. What a field saves begins 1.58 mm
inside the border of the box in which its lines are laid. When that box was made 0.5 mm wider on
every side, the lines of the two deeper beds changed up to 1.26 mm inside its border in eleven of
the twelve fields, their lumens before the factors up to 1.38 mm and the factor for what drains
through a piece up to 1.63 mm; in the field at (8.8, -3) of eye 2003 it was 1.68, 1.67 and 1.89 mm.

How wide a piece of the deep bed is for what drains through it follows from all of the bed whose
way out leads through it, and from the feet to which that could drain. The built deep beds of
fourteen fields were cut to smaller boxes. With 1.0 mm of bed about them pieces in 142 of 910
squares of 0.4 mm had another factor, with 1.2 mm in 59, with 1.3 mm in 38 and with 1.5 mm in 13,
there still by up to 58 % at one place 10 mm from the fovea. Within 3 mm of the fovea it was 33,
12, 6 and 3 of 393 squares, by up to 49, 6.5, 4.7 and 0.4 %. So a halo below 1.5 mm is refused
where `deep_drain_power` is above 0. Far from the fovea and near the nerve head, where feet are
few, that way can be longer than the halo is wide.

**Tests.** `tests/test_retina_side_trees.py` (232 tests), `tests/test_retina_crowns.py` (75 tests),
`tests/test_retina_downhill.py` (110 tests) and `tests/test_retina_lines.py` (270 tests) hold the
four modules on vessels and feet that are placed by hand: what every step promises, the doors,
that the order of rows changes nothing, and one forest, one tissue with crowns and one bed as they
are, to be measured again when a rule is meant to change (`THE_FOREST_OF_THE_TESTS`,
`THE_CROWNS_OF_THE_TESTS`, `THE_BED_OF_THE_TISSUE`). These are made with numbers of their own, so
a default that is set anew does not move them. `tests/test_retina_capillaries_side_trees.py`
(175 tests) builds the small field, 1.5 mm at (0.6137, -0.4051) of eye 12: it is a valid network,
its trees are those of the forest piece for piece, its deep bed drains by the crowns of its feet,
the lines of that bed lie on the ways to them, it is the same with its blood, from another
process, with a halo of 2.0 mm and where a second field overlaps it, and it is pinned
(`THE_SMALL_FIELD_WITH_SIDE_TREES`). Its row in the table above is held against that pin
(`tests/test_documents.py`). It builds three fields of 1 mm of that eye far from the fovea as
well, two that overlap where the intermediate bed thins out and ends and one beyond that end: the
two hold the same crowns about the feet that both have and the same pieces where both save tissue,
the bed holds there more than is asked, by less than two and a half times, and nothing where less
than `least_length` is asked, and nothing of the three ends blind or lies on no way in the field
proper. The pin asks for the bytes where the eye and the arithmetic are those of the machine of
the reference, and elsewhere for tolerances that rest on trials which imitate another machine; no
other one was at hand. `tests/test_retina_capillaries_corners.py` (23 tests) holds the corners on
a few vessels that are drawn by hand, by formulas of its own: what a foot is, how far it and the
places about it are drawn, and that nothing folds where feet lie near each other. No test holds a
tree, a crown, a line or a corner against a real vessel.

**Not built, and not known.** Beyond the rows above, the 72 quantities of
`vnv/capillary_anatomy.py` are not reported for a field with side trees, and `vnv_capillary_report`
takes no network that has them. Several would have to be read otherwise there: they find the drawn
vessels or the capillaries by their roles, and a piece of a side tree or of a crown is neither; a
collecting venule is found by its lumen alone, since no piece has its role, and one thinner than 10
um is not counted; and G5, which compares a network with the segments of the node table, is no
question to a network whose vessels do not lie on them. No rule of a label (13.7) was set on such a
network. Much of what section 13 gives of scenes, scans, labels and pictures of fields with side
trees was measured on an earlier state of them; its opening says what was measured again. The
tables of section 7.9 of [validation.md](validation.md) have a column of fields as they are; what
readers said there was of earlier versions, as is said with it, and what they said of fields as
they are is in section 7.12 there. The pieces that go straight, from an end to a line, between two
lines or from the end of a branch, can cut a corner of the inner edge, and the courses of vessels,
which are smooth where the plan of the bed is straight, can cross here and there. The crowns have
no arteries that answer them. No field was built on another machine or with other instructions of a
processor. The trees are of no discrete orders, and nobody has held them, or the crowns, against a
stained retina. What readers name against the pictures of such beds stands in section 10.

## 13. The OCTA instrument, as far as it is built

**The instrument is under construction, and this section does not say how real a picture of it
looks**; what was tested of that, for two presets and one kind of field, is in
[validation.md](validation.md), sections 7.9, 7.11 and 7.12. An OCT angiography (OCTA) device scans
the retina, finds the places where blood moves, and exports one en face picture for each slab of
the retina that its software cuts out. `src/vivarium_eye_vessels/octa/` models what such a device
makes of the vessels of one field of one eye. It takes those vessels as a **network**: nodes and
straight pieces with a depth for every node, in the exchange format of `retina/interchange.py`,
with the surfaces between the layers of that retina. The package makes such a network of a field of
an eye ([section 12](#12-depth-and-capillary-beds)), and the command `octa_dataset` grows the eyes
of the scenes for which it is given no network, builds their fields and scans them (13.8). The
instrument was built and is tested on other networks: networks made by hand (the tests build them,
and the bench of `vnv/octa_measures.py` has straight vessels) and test networks that are not part
of the repository ([validation.md](validation.md), section 7). Every one of them stood in for the
network of an eye, and nothing that was found on one is a result about eyes of the model. Of eyes
of the model three tests render a field each. One renders a small field, an eye of a coarse plexus
on a pattern of 100 A-scans over 1 mm, and measures nothing of its pictures but that there are
pictures; a second renders that field of the eye with side trees and holds where the labels of
arteries and of veins of its scan lie, which is no reading of a picture (13.8); the third writes
the data set of the nerve head of eye 2003 at the largest pattern that a data set takes (13.8), as
the command does and in a process of its own, and holds the memory of that run and nothing of its
pictures. Pictures of eyes of the model have been held against real ones five times, by scripts
outside the package. Twice nothing was fitted: 24 nominal scans of eight eyes without side trees
under `plex_3mm` as it stands, in a field of 3 mm at the fovea, against 79 real scans of one set of
one device and one site ([validation.md](validation.md), section 7.8, has it row by row); and by
the same rows as many scans of eight eyes with side trees, under `plex_3mm` and under
`plex_3mm_matched` (section 7.10 there). Once the numbers were chosen for likeness: the preset
`plex_3mm_matched` was set together with the side trees and the lines of 12.15 on the published
pictures of five articles, 3 mm at the fovea: on five of the superficial slab, and later on four of
the deep slab (13.3); after either readers, AI vision models, were asked to tell the two kinds
apart (section 7.9 there). Twenty eyes with side trees were read by the rows of 7.8 under
`plex_3mm_export`, whose look had first been fitted on the medians of those 79 scans, and scans of
nine others were shown to readers (section 7.11 there). And the vessels and that preset were chosen
anew beside 73 of those scans as the device saves them, after which readers were shown whole
pictures of eyes that nobody had looked at among saved scans, of twelve eyes each time (section 7.12
there). No command and no test of the package repeats any of it. No component and no model
specification reads the instrument, and it changes nothing that sections 1 to 12 describe: no
module of the eye or of its beds imports it, and the pins of the eye of seed 11 and of the
capillary model are the same whether or not it is used.

**What this section gives of fields with side trees**, of their scenes, scans, labels and pictures
and of what they cost, was measured on an earlier state of them where nothing else is said. Some of
it is older than the lines of their two deeper beds (12.15), than the template that leans (4.2),
than the ironed vessels (12.6) or than slabs of `plex_3mm_matched` that meet (13.3). None of it is
younger than 28 December 2026: on the day after, the lines, the courses and the lumens of these
fields were set anew (12.15), and `plex_3mm_export` with them. On 31 December every eye was given
a deep bed with numbers of its own (12.15), and that preset the numbers that it has (13.3).
Measured on the fields and the presets as they are were how far two scans of one scene differ
(13.6); the parts of the centre lines, how much of what is called visible is black, and the counts
of the truth in depth (13.7); what the two single slabs of either preset hold, where the deep one
has its first vessel, and how many breaks the drift leaves (13.10); and what one eye costs the
command, and the scene that a test writes at the largest pattern (13.11). Which readings of
pictures are of fields as they are, sections 7.9 to 7.12 of [validation.md](validation.md) say.

| Module | What it gives | State |
|---|---|---|
| `octa/presets.py`, `octa/presets_noncommercial.py` | a device, its scan pattern and its export software as numbers, with the source of each (13.3) | eight presets; one, `plex_3mm_matched`, was matched to published pictures of five articles together with the vessels of 12.15, and one, `plex_3mm_export`, was fitted with these vessels on scans of one device as it saves them, first on the medians of 79 and later on 73 of these; the others are not fitted; three carry a notice of their own |
| `octa/surfaces.py` | the surfaces between the layers of a retina, and the bounds of a slab (13.2) | built |
| `octa/raster.py` | the lumen of every vessel on a fine grid, depth cell by depth cell (13.4) | built |
| `octa/scene.py` | all of a picture that does not depend on a single scan (13.4) | built |
| `octa/uneven.py` | for a preset that asks for it, how much of its signal every small vessel of an eye gives, and a number that changes smoothly from place to place in its tissue (13.4) | built; its numbers stand in the preset |
| `octa/randomise.py` | the settings of one scan, and the scan of a seed for training data (13.6) | built; its numbers are published, assumed or start values |
| `octa/motion.py` | what the movement of the eye leaves in a scan, as a plan and its arrays (13.5) | built; the rates of a preset are start values |
| `octa/compose.py` | the reflectance of a scan, static noise, the weight of a tail, what a slab loses to the removal of projections, the greys that it has beside its flow, and the rule by which a slab is composed (13.5) | built |
| `octa/acquire.py` | one scan of a scene: the pictures of its slabs, and a record of what acted where (13.5) | the whole chain |
| `octa/labels.py` | the labels of a shot, drawn from the network in the geometry that was acquired (13.7) | built; four of the five label rules are start values, none is calibrated |
| `octa/tubes.py` | the rule of the truth in depth: a piece of vessel as a tube in space, drawn into voxels in whole units (13.12) | built |
| `octa/truth.py` | the truth in depth of a scene: what the network has in every voxel of a field, the crossings of arteries and veins, and beside it what the depth cells of the instrument hold and what a scan could show (13.12) | built; measured once on eyes of the model, in eight scenes of the eyes 2001 to 2008 (13.7, 13.11, 13.12), and its other numbers are of stand-ins and of prototype networks |
| `octa/depth_scan.py` | a noisy scan in depth of a truth volume, and the command `octa_depth_scan` (13.13) | built; its numbers follow one real eye, or for a second device two eyes of one person, and are not validated |
| `octa/dataset.py` | scans with their labels as a data set, with the network and the truth in depth of every scene, and the command `octa_dataset` (13.8) | built; it renders the networks that it is given and, where it is given none, the eyes that it grows, with side trees unless it is told otherwise, and writes the truth in depth of both |
| `vnv/octa_measures.py`, `vnv/octa_continuity.py` | the measures of such a picture, for real and rendered ones alike (validation.md, section 7) | built |

The chain of an acquisition is whole: the beam and the overlap law, the looks that an A-scan
sees, speckle, the projection of every slab, the tails that vessels leave in the slabs below
them and their removal, the reflectance of a scan, static noise, what the movement of the eye
leaves, the merging of two volumes, and the display and export of the device. A data set holds,
beside its pictures and their labels, the truth in depth of every scene: the files of its
network and one volume that says for every voxel of the field how much of it is lumen, and of
which vessel, drawn from the network as tubes in space (13.12). **What is not there yet:**

- **a picture in depth.** The truth in depth is geometry. The instrument makes en face pictures
  of slabs and no volume of signal: no file of a data set holds what a device would show at a
  voxel (13.10, 13.12);
- **a fit of the presets**, but for one. Every number of the others is published, derived, assumed
  or a start value, or, in `plex_3mm_matched`, a setting of a search on the published pictures of
  five articles, as its entry in `EVIDENCE` says (13.3). The numbers of the look of
  `plex_3mm_export` are fitted on saved scans of one device at one site. The start values come from
  fits and experiments with earlier forms of the chain, and what they give in this chain has been
  measured only where this section and [validation.md](validation.md), section 7, say so. No preset
  is fitted on scans of its device and then held against others;
- **a calibration of the labels.** The five rules by which a label imitates the graders of a
  public label set are start values, and the cut of the large-vessel label has not been set for
  pictures of this chain (13.7);
- **a report** that holds rendered pictures against real ones, number by number, and a blind test
  with human graders. The five readings of pictures of eyes of the model
  ([validation.md](validation.md), sections 7.8 to 7.12) were made outside the package, no command
  of it repeats them, and they are not that report;
- **a truth in depth that was held against a real volume.** That of eyes of the model was
  measured once, in eight scenes of the eyes 2001 to 2008, built without side trees, that one run
  wrote on one machine: its sizes and seconds, its reach in depth, its crossings and the faults
  of depth of those eyes, which the truth shows and counts and does not mend (13.7, 13.11,
  13.12). Every other number that this document gives for a truth volume is of a network that
  stood in for an eye, and says so.

### 13.1 A preset, a scene, an acquisition, its labels

A picture of a device depends on the device, on the eye, and on what happens during one scan.
The package keeps the three apart.

- A **preset** (`presets.Preset`) is a device, its scan pattern and its export software as
  numbers and names. It holds no array and reads no file.
- A **scene** (`scene.build_scene`) is one network and its surfaces as one preset finds them, in
  a field about a centre: all of a picture that does not depend on a single scan. It is built
  once and not changed afterwards.
- An **acquisition** (`acquire.acquire`) is one scan of a scene. Its settings
  (`randomise.Acquisition`) say how this scan went; a seed fixes every random number of it. It
  returns a **shot**: the pictures, and a record of what acted where.
- The **labels** of a shot (`labels.labels`) are drawn from the scene and from the record of the
  shot, never from its pictures: what the vessels of the network are, where the scan acquired
  them, and how much of them it can show.
- The **truth in depth** of a scene (`truth.volume`) is drawn from the network alone, on the
  A-scans of the preset and on depth cells of 5 um: what the network has in every voxel of the
  field. It is of a scene, whatever its scans (13.12).

The costly part of a picture is the same for every scan of an eye with a device, which is why
the scene is apart: for a field of 3 mm with 94,305 pieces of vessel the scene is built in about
1 s of one processor, the first scan takes about 4.5 s and every further scan 0.3 to 0.9 s
(13.11).

**Frame and units.** Lengths are um unless a name says mm or pixels (`_mm`, `_px`). A place is
given in mm in the frame of the growth engine: the fovea is the origin, the optic disc lies at
positive x and +y is superior. A depth is counted downward from the inner limiting membrane of
the layer model at the same place. Brightness is in units of V, the level at which a picture
shows the plateau of its wide vessels. A picture, and every grid that the instrument draws on,
has +y at the top and positive x at the right: row 0 is the superior edge and column 0 has the
smallest x. On a grid a place is (column, row) in pixels, and pixel (i, j), in row i and column
j, has its centre at (j + 0.5, i + 0.5).

### 13.2 The network and the surfaces (`check_network`, `surfaces.py`)

**What is read of a network**, and nothing else:

| Table | Column or key | Use |
|---|---|---|
| nodes | `x`, `y` (mm) | place |
| nodes | `depth` (mm below the inner limiting membrane of the layer model at the same place, of the centre of the lumen; may be negative) | depth cells, slabs |
| segments | `a`, `b` | the two end nodes of a straight piece; kept with the pieces of a scene, by which the labels find whole vessels |
| segments | `radius` (mm, of the lumen) | cover and looks |
| segments | `kind` (1 artery, 2 vein, 3 capillary), `bed` (0 to 3; 4 between beds), `role`, `strand`, `tree_segment` | kept with the pieces of a scene, for labels |
| segments | `speed` (mm/s, the mean over the lumen; NaN where it is not solved) | flow weight |
| description | `format_version` (1), `field` (`centre`, `side`, `margin`) | checks |
| description | `avascular_zone["outline_mm"]` (a closed polygon, or None) | checked; the label `zone_outline` |
| description | `flow["cell_free_layer_um"]` | the speed of the red cells; 0.9 um and a note where it is absent |
| description | `flow["solved"]` | False for a network whose flow was not solved: a note of the scene counts the pieces without a speed, each of which is rendered with its full signal. The speed of a piece is read whatever this entry says |
| description | `seed`, `anat`, `traits` | copied into the record of a shot |

`check_network(nodes, segments, meta)` raises `ValueError`, with a message that names the entry
and the first row that has it, for a network that the instrument cannot read: a column or a key
of this table that is missing (`flow` and `traits` may be), a format version other than 1, a
segment table without rows, a node table whose index does not number its rows from 0, an end of
a piece that is no node, a coordinate, a depth or a radius that is not finite, a radius of 0 or
less or above 0.2 mm and a depth outside -0.3 to 1.5 mm (as a table in um has them), a speed
that is negative or infinite, a kind other than 1, 2 and 3, a bed other than 0 to 4, and a role
that the roles of the description do not have. Columns and keys that it does not read are
ignored. Nothing is changed, and next to nothing is allocated: a network of 400,000 pieces is
decided with less than 50 MB, which a test holds.

A network holds a piece when the middle of the piece lies in its field and margin. The instrument
reads a network beyond the field of a preset: the fine grid of a scene reaches eight A-scans
beyond the field (13.4), and a lumen that reaches into that grid from just outside has to be in
the tables. `border_um(preset)` is that distance, eight A-scans and three sigmas of the beam: 86
um (`triton_3mm`), 90 (`angiovue_3mm`), 91 (`plex_3mm`), 107 (`plex_6mm`), 131 (`angiovue_6mm_hd`)
and 161 um (`triton_6mm`). `plex_3mm_matched` and `plex_3mm_export` have a beam of their own each
(13.3): the border is that of `plex_3mm` with three sigmas of this beam in the place of those of
the other. `build_scene` raises for a field that does not lie in the field and margin of its
network with this border, so that a field outside a network cannot give a picture of nothing
without a word.

A scene keeps a copy of the description of its network (`Scene.meta`), from which the record of
every shot takes the seed, the landmarks and the traits of the eye. The copy cannot be written
to at any depth: its dicts and lists refuse a change with `TypeError`, and `copy.deepcopy` of
it, or of a part of it, gives plain dicts and lists that are the caller's own.

**The surfaces** are an object with `boundary(name, x_mm, y_mm)`, the depth of a surface at
places in um below the inner limiting membrane of the layer model. `SURFACES` names thirteen:

| Name | What it is | Read by |
|---|---|---|
| `ILM` | the inner surface: the inner limiting membrane of the layer model (depth 0), and above it where a wide vessel rises out of a thin retina | the top of every slab that begins at the inner surface; the top of the depth axis; the Zeiss rule |
| `NFL_GCL`, `GCL_IPL` | borders of the inner layers | nothing in the chain |
| `IPL_INL` | border of inner plexiform and inner nuclear layer | the slabs of AngioVue and Triton |
| `INL_OPL` | border of inner nuclear and outer plexiform layer | nothing in the chain: no slab and no noise zone of a preset is cut at it |
| `OPL_ONL` | border of outer plexiform and outer nuclear layer | the slabs of AngioVue and Triton; the bottom of the depth axis |
| `HFL_ONL`, `ELM`, `EZ` | Henle's fibres against the outer nuclear layer, the external limiting membrane, the ellipsoid zone | nothing in the chain |
| `RPE` | the surface that a device fits to the pigment epithelium | the Zeiss rule; the slab `retina` of PLEX Elite |
| `BM` | Bruch's membrane | nothing in the chain |
| `ZEISS_OPL` | `RPE` less 110 um | the slabs of PLEX Elite |
| `ZEISS_IPL` | below `ILM` by 0.7 of the thickness from `ILM` to `ZEISS_OPL` | the slabs of PLEX Elite; these end and begin 16 um above it in `plex_3mm_matched` and 23 um above it in `plex_3mm_export` |

**The two surfaces of the Zeiss rule** follow from two surfaces of a layer file. `ZEISS_OPL` lies
110 um above `RPE`, and `ZEISS_IPL` lies below the inner surface by 0.7 of the thickness from the
inner surface to `ZEISS_OPL`: `ILM` + 0.7 (`ZEISS_OPL` - `ILM`), wherever the inner surface lies.
The layer grid of a field that the package builds has its inner surface at depth 0 at every point
(a test of the fields holds that), and there `ZEISS_IPL` is 0.7 of the depth of `ZEISS_OPL`, which
is what it was while the share was counted from depth 0: to the last bit, at the points of a grid
and between them, and with it the bounds of every slab and of every noise zone of the four PLEX
Elite presets, which a test holds on the layer grids of two eyes of the layer model. So the count
from the inner surface moves no slab and no picture of a network that the package builds. Where an
inner surface lies above depth 0, as the format allows where a wide vessel rises out of a thin
retina (12.4), the cut lies higher than 0.7 of the depth of `ZEISS_OPL` by three tenths of that
rise. Where the rule comes from, and what is not established of it, is in 13.3.

`from_layer_grid(grid)` takes the arrays of the layer file of a network (`PREFIX_layers.npz`:
the coordinates `x` and `y` of a grid over field and margin and the eleven surfaces in mm). At a
grid point a surface has the depth of the file, and between grid points it is bilinear. A grid
without one of `z_ilm`, `z_ipl_inl`, `z_inl_opl`, `z_opl_onl`, `z_rpe` and `z_bm` is refused by
the name of the array; the other five may be missing. A place outside the grid has no depth: it
raises, and is not extrapolated. `flat(depths_um)` gives surfaces that lie at one depth
everywhere, for tests and for a network that comes without a layer file; they have `ZEISS_OPL`
when they are given `RPE`, and `ZEISS_IPL` when they are given `ILM` and `RPE`. Nothing else
makes surfaces: the inner surface of an eye depends on the vessels of the field, and only the
layer file of a network has it. **No reflectance of a layer is read anywhere in the chain.**

`slab_bounds(surfaces, rule, x_mm, y_mm)` gives the top and the bottom of a slab by the rule of
a preset: each a surface and an offset in um that is added downward. Where a rule would put the
bottom above the top, as in the foveal pit, the bottom is put at the top and the slab has no
thickness there. Every slab is cut by its own two bounds: nothing asks that one slab begins where
another ends (13.4).

**A role is read by what it is.** Of the role of a piece the instrument asks one thing, whether
it is a role of the drawn vessels of the node table (`interchange.TREE_ROLES`), and never its
number or its name. Where it writes a role itself, in the adapter below and in the phantoms of
the bench, it finds the role in the tables of the format: a drawn vessel has the first of
`TREE_ROLES`, and a capillary of a bed the first role whose only kind is the capillary and whose
beds hold the superficial bed. So a format whose roles are renumbered or renamed is read as
before, which tests hold with two tables of roles: the twelve of the format as it stands
(12.4), and the thirteen with which the instrument was built.

**Networks of before the exchange format had a version.** `scene.legacy_network(nodes, segments,
meta, depths_um, layer_grid)` makes a network that has places, depths, radii, kinds, beds and
speeds, but no roles, strands or format version, into one that `check_network` accepts: arteries and
veins get the role of a drawn vessel and capillaries that of a capillary of a bed, `strand` and
`tree_segment` are -1, and the outline of the avascular zone becomes a polygon. Its surfaces are
flat ones, by default `FLAT_DEPTHS_UM` (the inner surface at 0, `IPL_INL` at 111, `OPL_ONL` at 181,
`RPE` at 310 and Bruch's membrane at 330 um, among the eleven), or those of its old layer file,
which is completed first: an inner surface at depth 0, and a surface of the pigment epithelium that
lies above Bruch's membrane by a quarter of 80 + 9 exp(-(r / 0.5)^2) um, r the distance from the
fovea in mm. A scene of such a network says in its notes what it is, and no label of a policy is
made for it, because its pieces have no strand (13.7). A description that has a `format_version` is
refused: such a network is of the format and is read as it is, and read as an old one it would lose
its roles and its strands, and with them the labels of the policies and the folders of the harness,
without a word. The adapter exists for the test networks, and goes when the tests that read them
have been measured again on networks of the capillary model of the package.

### 13.3 The presets (`presets.py`, `presets_noncommercial.py`)

`PRESETS` holds eight, in a fixed order. Each is a frozen record of 54 fields: 32 in the order of
the chain, and last twenty-two forms that are off unless a preset has them, the gaps of thin
vessels, thirteen of a slab from which the device removes projections, the speckle of a slab below
the first, the shares that small vessels give of their signal, a grey ground in patches, the rule of
the speckle along a row, a speckle that evens out over wide vessels, the blur across the rows, the
speckle across the B-scans and how sharply a scan shows its vessels (below). Eight of the
fields hold records themselves (`SlabRule` for every slab, `Noise` for two depth zones, `Motion`,
`Display`, and `Gaps`, `Uneven`, `Veil` and `Sharpness` where a preset has them). The
seventh preset, `plex_3mm_matched`, is `plex_3mm` with some numbers set anew, and the eighth,
`plex_3mm_export`, is the seventh with some of its own set anew (below).

The scan pattern of the six others is that of their devices, as the papers on the devices and
the makers' documents give it:

| | `angiovue_3mm` | `angiovue_6mm_hd` | `triton_3mm` | `triton_6mm` | `plex_3mm` | `plex_6mm` |
|---|---|---|---|---|---|---|
| device | Optovue AngioVue | Optovue AngioVue | Topcon Triton | Topcon Triton | Zeiss PLEX Elite | Zeiss PLEX Elite |
| carries a notice of its own (below) | yes | no | yes | yes | no | no |
| `field_mm` | 3 | 6 | 3 | 6 | 3 | 6 |
| `a_scans` = `b_scans` = `export_pixels` | 304 | 400 | 320 | 320 | 300 | 500 |
| pitch, um | 9.87 | 15.0 | 9.375 | 18.75 | 10.0 | 12.0 |
| `volumes` | 2 | 2 | 1 | 1 | 1 | 1 |
| `interscan_ms` | 5.0 | 5.0 | 3.7 | 3.7 | 3.5 | 3.5 |
| `beam_fwhm_um` | 8.6 | 8.6 | 8.6 | 8.6 | 8.6 | 8.6 |

The grid of `plex_3mm` was also read on files, and what is printed of it does not agree with
them: the pictures of 79 scans of 3 mm of the AROMA data set are 300 x 300 pixels, where the
record of that set prints 216 x 216 pixels for a scan of 3 mm and the title of Table 4 of its
data paper 256 x 256 (Szwarcberg et al. 2026). The entries of evidence of `a_scans` and of
`export_pixels` of that preset say all three.

The other numbers of a preset are published, derived, fitted on real pictures or read from them,
start values of experiments, or assumed (below, and 13.10). The table shows them for three of
the five presets that carry no notice; what `plex_3mm_matched` has in the place of the numbers of
`plex_3mm`, and `plex_3mm_export` in the place of those of `plex_3mm_matched`, stands in tables of
their own below:

| | `angiovue_6mm_hd` | `plex_3mm` | `plex_6mm` |
|---|---|---|---|
| `overlap_b` | 0.41 | 0.55 | 0.33 |
| `speckle_cv` | 0.45 | 0.30 | 0.30 |
| `looks_max` | 12 | 8 | 8 |
| `speckle_corr` | 0.15 | 0.5 | 0.1 |
| `smooth_px` | 0.5 | 0.58 | 0.42 |
| the unit V, `plateau_gain` | 1.893 | 1.479 | 1.479 |
| `removal_residue` | 0.55 | 0.26 | 0.26 |
| `flow_coupling` | 0 | 1 | 1 |
| family of the static noise | Laplace | normal | normal |
| events of motion in a volume, `motion.event_rate` | 0.45 | 0.95 | 0.9 |
| strips of the merged picture along rows and along columns, `motion.strip_rate` | 0.11, 0.20 | none | none |
| share of the events with a bright and with a dark line | 0.5, 0.05 | 0, 0 | 0, 0 |
| largest step of an event along an axis, `motion.offset_um` | 30 | 30 | 30 |
| white of the display, V | 1.36 | 1.08 | 1.55 |
| grey levels | 84 | 256 | 256 |

The values of `triton_3mm`, `triton_6mm` and `angiovue_3mm` in these rows stand in
`octa/presets_noncommercial.py`, under its notice (`VALUES[name][place]`, each with its
`EVIDENCE[name][place]`), and this document does not repeat them.

`overlap_b` is given to two decimals. The three 6 mm presets hold the value of
`overlap_b(pitch)` at their pitch, as it is, and that is what a preset has to be given to be one
of them: 0.4145 for `angiovue_6mm_hd` and 0.3335 for `plex_6mm`.

On each of the three presets of the table `scan_duty` is 0.85, `scatter_inset_um` 0,
`flow_alpha_per_ms` 2.0, `flow_v_ref` 1.3 mm/s, `tail_weight` 0.61 and the gamma of the display 1;
an event of motion is held for 2 to 11 B-scans and a blink covers 3 to 12. The Triton presets set
their white for every picture: a percentile of the superficial picture is shown at a grey level
below white, both numbers of the presets, and they write their pictures through a JPEG file.
`plex_3mm` subtracts a local background (0.35 of a Gaussian mean of 60 um) and 0.65 of the offset of
every row, `plex_6mm` 0.9 of the offset of every row and nothing else, with a black level of 0.045
V. The Triton presets raise a share of all B-scans a little, by an exponential number, which the
other presets do not.

**A preset that was matched to published pictures.** `plex_3mm_matched`, the last but one of
`PRESETS`, is `plex_3mm` with some of its numbers set anew and with twenty forms on that are off
in the first six (below). The numbers were looked for outside this package, and only numbers of
the published pictures are in the package, and no picture of them. Four searches set most of them,
and readers most of the rest:

- *Two over vessels and camera together*, with the numbers of the side trees and of the lines of
  12.15. One held rendered fields against five published pictures of the superficial slab of a PLEX
  Elite 9000 at 3 x 3 mm (Sacconi et al. 2020, Singer et al. 2020, Terheyden et al. 2020, Kawai et
  al. 2021, Zheng et al. 2026, each under CC BY 4.0) by about a hundred numbers of a picture. The
  other held them against four published pairs of the same device, the superficial and the deep
  picture of one scan each (those of the same articles but Kawai et al. 2021). Of the second the
  preset has one number, the looks that an A-scan sees.
- *Two over the camera alone*, on finished scans of eyes with side trees, of which every step
  before the noise was kept. One, on nine eyes, set the noise and the display of the superficial
  slab by the brightness and the grain of its dark centre, the ground beside wide vessels, the
  spectrum of the tissue, the greys, their level and their percentiles, the lines by their
  brightness, how the bright branches fill the field, the waves of the ground between them and the
  clusters of the grain, 133 numbers; two numbers of that noise, its clusters and its rows, were
  set by a count each and held. The other, on four of the nine eyes, set what the removal of
  projections does to the deep slab, the noise and the speckle of that slab, its background, the
  haze under the vessels above it and the grey about the feet of the venules. It began from the
  numbers that the preset had before, which had been looked for in the same way on eyes with
  another deep bed, and went on by steps along the linear answer of the pictures to the numbers
  together. It went by some 500 numbers of the pairs: the greys by the distance from the rim of
  the dark centre and by the brightness of the superficial picture at the same place, how the fine
  structure of the one picture goes with that of the other, the black and the grain within the
  dark centre, how long and how wide that grain is, the share of the variance by wavelength, the
  lines by their brightness and one by one, the shapes of what is bright, and the ground between
  the vessels. On all nine eyes the pictures lie 0.87 spreads of the four pairs from them in the
  mean of the squares, and 1.13 away with the numbers that the preset had before. With those
  numbers and the deep bed as it was until 27 December they lay 0.81 away, and yet readers called
  none of 24 of those real and 7 of 24 of these, where both lay beside published ones
  ([validation.md](validation.md), section 7.9). All of this was read with deep beds from before
  the ways of 12.15, not with the one of now, and with one brightness for all vessels of a lumen.
  So this distance serves to find the camera of a bed, and does not say how real a picture looks.
- *Readers*, AI vision models that put versions of the same eyes in the order of their likeness to
  the published pictures. Four of them chose how alike the speckle of neighbouring A-scans is.
  Eight new ones in each of a row of comparisons, made on the deep pictures of six eyes while the
  deep bed was still changed, chose thirteen numbers more: the share of its signal that every small
  vessel gives, and how that share changes along a line and from patch to patch (`uneven`); the
  gain of the deep slab that goes with it; the faint grey ground in patches (`veil`); how often a
  thin vessel breaks off (`gaps.looks`); how far the noise of the outer zone is alike and leans;
  and by which rule the speckle along a row is alike. The searches had given the deep slab a grey
  copy of the vessels above it as well (`removal_grey`, 0.0759 V). Pictures without it came first
  in 32 of 48 orders, and it is off since. [validation.md](validation.md), section 7.9, has every
  comparison.

Where the two slabs meet was set by a count at the rim of the dark centre (below), and the drift of
the eye was read on the rows of the superficial pictures.

| | `plex_3mm` | `plex_3mm_matched` |
|---|---|---|
| `beam_fwhm_um` | 8.6 | 12.3 |
| `overlap_b` | 0.55 | 0.7 |
| `speckle_cv` | 0.30 | 0.395 |
| `speckle_corr` | 0.5 | 0.7 |
| `speckle_rule` | off | `beam` |
| `looks_max` | 8 | 12 |
| `tail_by_calibre_um` | 0 | 92.3 |
| `removal_residue` | 0.26 | 0 |
| `removal_loss` | off | 0.683 |
| `removal_near` | off | 0.0952, 94.8 |
| `removal_noise` | off | 0.1, 3.16 |
| `removal_background` | off | 0.831, 11.7 |
| `foot_grey` | off | 0.0095, 90 |
| `noise_beside_flow` | off | 3.17, 37.4 |
| `speckle_below` | off | 1.38 |
| `removal_haze` | off | 0.0272, 40.1 |
| `uneven.capillaries` | off | 0.1, 2.3 |
| `uneven.venules` | off | 0.3, 1.5 |
| `uneven.along_um` | off | 130 |
| `uneven.patches` | off | 0.55, 300 |
| `veil.level` | off | 0.035 |
| `veil.patches_um` | off | 350 |
| `veil.begins` | off | 0.35 |
| `veil.reach_um` | off | 200 |
| `veil.lumen` | off | 0.28 |
| `veil.grain` | off | 0.6 |
| `smooth_px` | 0.58 | 0.571 |
| `slabs.superficial.bottom` | `ZEISS_IPL` | 16 um above `ZEISS_IPL` |
| `slabs.deep.top` | `ZEISS_IPL` | 16 um above `ZEISS_IPL` |
| `slabs.deep.gain` | 1 | 2.6 |
| `noise.0.bottom` | `ZEISS_IPL` | 16 um above `ZEISS_IPL` |
| `noise.0.scale` | 0.0549 | 0.0153 |
| `noise.0.offset` | 0.1333 | 0.0239 |
| `noise.0.corr_fast_px` | 0.85 | 0.757 |
| `noise.0.corr_slow_px` | 0.6 | 0.596 |
| `noise.0.clusters` | off | 0.03, 54 |
| `noise.0.rows` | off | 0.09 |
| `noise.0.thin_power` | off | 0.192 |
| `noise.1.top` | `ZEISS_IPL` | 16 um above `ZEISS_IPL` |
| `noise.1.scale` | 0.0413 | 0.0123 |
| `noise.1.offset` | 0.0776 | 0.0174 |
| `noise.1.corr_fast_px` | 0.7 | 0.6 |
| `noise.1.corr_slow_px` | 0.5 | 0.42 |
| `noise.1.clusters` | off | 0.0272, 82.9 |
| `noise.1.strokes_px` | off | 0.764, 0.066 |
| `noise.1.skew` | off | 0.6 |
| `motion.drift_um` | off | 1.7 |
| `motion.drift_even` | off | 0 |
| `motion.drift_back` | off | 0.02 |
| `display.black` | 0 | 0.0034 |
| `display.white` | 1.08 | 0.292 |
| `display.gamma` | 1 | 0.644 |
| `display.local_background` | 0.35, 60 | 0.711, 12.1 |
| `display.row_offset_removal` | 0.65 | 0 |
| `display.background_most` | off | 0.8 |
| `display.background_wide` | off | 0.095, 143 |
| `gaps.looks` | off | 0.4 |
| `gaps.power` | off | 1.63 |
| `gaps.left` | off | 0.0293 |
| `gaps.soft` | off | 0.6 |
| `gaps.width_px` | off | 0.965 |
| `display_gain_sd` | 0.063 | 0.377 |

Every other number of it is that of `plex_3mm`, and its entry of evidence says so: its scan pattern,
its slabs `all` and `retina`, the bottom of its deep slab and the events of its motion among them.
The numbers of the table belong to the vessels with which they were found as much as to the device,
and are no measurement of it: the beam of a PLEX Elite is not published, and the width that this
preset has is no reading of it. `gaps.soft` was held in the first search. Its camera took no offsets
of rows away, and neither does this preset. The two noise zones are the two slabs, as in every
preset. And the drift of the eye was read on the superficial pictures themselves, on their rows
against each other (`line_wander` of `vnv/octa_measures.py`; [validation.md](validation.md), section
7.1): the step from one B-scan to the next is 2.0 um by that reading alone, and the table has the
step of a search over the settings of the camera. A search before it had returned 1.97 um and an
evening of the steps over 0.28 B-scans, which evens nothing (the weights of that Gaussian are 0.9966
for a step and 0.0017 for either neighbour), so the preset has 0 there, which is assumed, as the
share of a displacement that is taken back is. The preset carries no notice: none of the data sets
behind the notice is behind it.

**What its pictures are, and what is not known of them.** They are for eyes with side trees, the
vessels with which the numbers were found; `octa_dataset` takes this preset where `--presets` names
it (13.8). How they stand beside the published ones, by measures and by readers, is in
[validation.md](validation.md), section 7.9: readers, AI vision models, called superficial scans
that the package drew real as often as the published ones, and told the two kinds apart all the
same; its deep pictures they knew for simulated in most tests. For eyes without side trees and for
networks of another maker the numbers of the table were not set. The numbers below are of the four
published pairs and of the nine eyes of the model on whose scans the camera was set (the tables of
7.9 are of nine others): what is said of the superficial slab was read on the eyes of before the
template of the growth engine leaned (4.2), and what is said of the deep one on those of now, but
with the deep bed as it was before its lines were ways on which it drains (12.15), the bed on which
the camera of that slab was set, and with that camera as the search left it, before readers chose
thirteen of its numbers and took the grey copy away. So they say what a rule is there for, and not
what the pictures of now measure: that is in the tables of 7.9. All of them are read by scripts
outside the package, and none is a finding on what that device does (13.5).

- *The two slabs meet above the published rule of the device.* By that rule (below), by which
  `plex_3mm` cuts, the place lies below the deep bed of an eye out to some 0.85 mm from the fovea in
  the layer model of this package, and 13 um above it the cut crosses the bed at the radius at which
  the dark centre of the published deep pictures ends. What asks for a cut there is how the fine
  structure of the deep picture goes with that of the superficial one within 0.1 mm outside the rim:
  the slope of the one on the other is 0.29 (0.25 to 0.35) in the four pairs and 0.43 (0.16 to 0.65)
  in the nine eyes. When the cut was chosen, on the vessels of that day, it was 0.24 (0.08 to 0.45)
  with it and -0.13 (-0.29 to 0.02) as this preset cut the same eyes before, with a
  deep slab that began 45 um above the rule, a superficial slab that ended by a border of the layers
  and a deep bed that ended at its own rim; no number of the camera changed that sign. So the rim of
  that dark centre is taken for the place where the device cuts, and the deep bed goes on within it
  and stands in the superficial picture there (13.10 has how much). The dark centre of the deep
  picture has 1.26 (1.07 to 1.34) mm^2 in the four pairs and 1.26 (1.09 to 1.48) in the nine eyes.
  Whether the layers of the model are too thin or the device cuts otherwise than by the published
  rule is not known.
- *The grain of the superficial dark centre grows from its rim to its middle.* Its mean over that of
  the tissue is 0.11, 0.13, 0.17, 0.18 and 0.22 in the published pictures within 40 um of the rim,
  at 40 to 80, 80 to 130, 130 to 190 and 190 to 260 um, and 0.12, 0.16, 0.19, 0.21 and 0.23 in the
  nine eyes. With a noise that grew with the tissue of the zone, as the preset had it before, they
  went the other way, 0.20, 0.22, 0.21, 0.19 and 0.18. The noise is fainter now where the zone holds
  more tissue (`thin_power`), and the wide background makes both sides of the rim darker.
- *The grain of both dark centres comes in clusters* (`clusters`). From window to window of 160 um
  within the dark centre the share of black pixels goes by 0.053 (0.043 to 0.074) in the deep
  pictures of the four pairs and by 0.044 (0.027 to 0.068) in the superficial ones (the standard
  deviation). With a noise whose places are alike over a few A-scans only it goes by 0.029 and 0.023
  in nine eyes; with a small part of it that is smooth over 0.05 to 0.08 mm it goes by 0.051 and
  0.028.
  The law of the noise at one place is the same with it and without it.
- *Faint lines run through the grain of the superficial dark centre, along the B-scans* (`rows`). Of
  the variance of the greys 90 um and more inside its rim that of the means of the rows is 0.12
  (0.09 to 0.16) in the four pictures, and was 0.06 in nine eyes whose noise was drawn without
  regard to the rows; with a share of it that a row has in common it is 0.11 (0.08 to 0.14). In the
  deep pictures it is 0.05, and 0.04 in the nine eyes, whose outer zone has none.
- *The net of the superficial slab is bright beside its large vessels* (`display.white`,
  `display.local_background`). Farther than 0.3 mm from the rim of the dark centre the median grey
  of the published pictures is 0.83 (0.77 to 0.86) of the mean and their lines of 1.3 to 1.8 times
  the mean have 7.4 (6.7 to 7.8) mm per mm^2; the nine eyes have 0.82 (0.79 to 0.84) and 7.3 (6.6 to
  7.7), and had 0.62 (0.60 to 0.65) and 5.5 (4.8 to 6.0) with the display that the preset had
  before. The mean grey level is 86 (68 to 106) in the four pictures and 78 (72 to 82) in the nine
  eyes.
- *The vessels of the deep slab are dimmer where the superficial one is bright* (`removal_loss`). By
  seven steps of the brightness of the superficial picture, from below 0.05 of its 99.5th percentile
  to above 0.8 of it, the 97th percentile of the deep picture at the same places is 4.13, 3.93,
  3.75, 3.60, 3.46, 3.24 and 2.65 times the mean of that picture in the mean of the four pairs, and
  4.13, 3.90, 3.77, 3.61, 3.45, 3.22 and 2.84 times in that of the nine eyes. Without the loss it
  rises there, from 3.66 to 3.98.
- *And the gaps between those vessels are grey there.* By the same steps the 40th percentile of the
  deep picture over its mean is 0.20, 0.31, 0.35, 0.37, 0.39, 0.39 and 0.39 in the pairs, and it
  was 0.28, 0.33, 0.33, 0.32, 0.31, 0.31 and 0.44 in the nine eyes. That grey was a faint copy of
  what lies above, with its grain (`removal_grey`), and the haze of the next point. The copy is off
  now: under a wide vessel it is a grey band, and readers put the pictures without it first. A grey
  that was held at the plateau of a wide vessel was named by eight of eight readers, AI vision
  models, of two blind tests as flat bands, and a residue of the tails (`removal_residue`), which
  has no speckle beside it where it stands above the noise, as thin smooth lines in the dark
  centre.
- *A soft haze lies about what is above* (`removal_haze`). The ground between the vessels of a
  published deep picture is brighter where the superficial one is bright, and goes over softly: its
  local 30th percentile goes with the superficial picture under a Gaussian of 80 um by a correlation
  of 0.52, 0.30, 0.34 and 0.12 in the four pairs, 0.36 in the mean of the nine eyes and 0.15
  without the haze. On the wide vessels above the median grey is 0.66 (0.65 to 0.67) of the mean of
  the tissue in the pairs, 0.74 in the nine eyes and 0.50 without it. Under the widest vessels the
  haze is a flat grey band, which one reader named among the signs of a simulated picture and two
  among those of a real one. Light that is scattered in a vessel and spreads below it would look so;
  what it is has not been measured.
- *Within its dark centre the deep picture has no haze* (`removal_near`, `removal_noise`). There
  the superficial picture shows capillaries farther in than the deep one. Where it does 0.44 of the
  pixels of the published deep pictures are black, 0.43 of those of the nine eyes and 0.29 if haze
  and copy do not fade there. How alike the fine structure of the two pictures is there, as the
  correlation of the greys of both between a Gaussian of 0.8 and one of 4 pixels, where the
  superficial one shows vessels, is 0.05 (-0.02 to 0.09) in the pairs and 0.03 (-0.04 to 0.07) in
  the nine eyes. The weight of the tail of a vessel, which the copy had as well, rises with its
  calibre (`tail_by_calibre_um`); the pictures hardly ask for that rule any more.
- *The speckle of the deep slab is the stronger* (`speckle_below`). It breaks the lines of the deep
  picture: of those 1.2 times as bright as the tissue is in the mean 0.48 (0.45 to 0.49) of the
  length lies in connected pieces of more than 0.6 mm in the published pictures, 0.50 (0.42 to 0.58)
  in the nine eyes and 0.57 (0.50 to 0.63) with one speckle for both slabs. That less light comes
  back from a deeper slab is assumed as its cause.
- *The grain of the deep dark centre is made of short strokes, few of them bright* (`strokes_px`,
  `skew`). Of what is brighter there than the 70th, the 80th and the 90th percentile of the greys
  the pieces are 1.83, 1.79 and 1.73 times as long as they are wide in the published pictures and
  1.78, 1.77 and 1.67 times in the nine eyes. With round grains they are 1.70, 1.62 and 1.53 times
  as long; this preset had such once, and eight of eight readers, AI vision models, who called a
  deep picture of the model simulated named round dots. The strokes come from the field of the
  noise: it is the largest of its means along short lines of twelve directions, with a sigma of
  0.76 of an A-scan along the line. By the distance above the pictures would lie 1.78 spreads away
  without the strokes, and 1.37 without the skew. Next to nothing of this noise is cut off at 0;
  the black of a picture is what the background leaves of it. Neighbouring pixels of a row are
  alike by 0.55 in the pairs and by 0.55 in the nine eyes. Readers made the grains a little larger
  and fewer after that, and the noise leans a little less. The grey of that centre over the mean of
  the tissue is 0.187 (0.153 to 0.231) in the pairs and 0.182 (0.156 to 0.213) in the nine eyes,
  and its grain 0.124 (0.102 to 0.138) and 0.125 (0.104 to 0.142). Its median grey, over the mean
  of the tissue, is 0.03 in the first 50 um inside the rim of the published pictures and 0.09 from
  0.26 mm inside it on, and 0.06 and 0.08 in the nine eyes. What in the device draws its grain out
  has not been measured.
- *The ground between the deep vessels is grey* (`noise_beside_flow`). The superficial slab shows
  vessels over nearly all of the field, so the removal takes a level from the noise of the deep
  one nearly everywhere outside the dark centre. The median of the ground between the lines over
  the mean of the picture is 0.18 (0.14 to 0.20) in the published pictures. It is 0.17 (0.12 to
  0.20) in the nine eyes with a noise that is the stronger the more flow the slab shows about the
  place, 0.15 without that, and 0.12 with it and without the haze. Beside the haze the distance
  above hardly asks for this rule any more (0.88 without it).
- *The deep slab loses a narrow background of its own* (`removal_background`). With that of the
  superficial slab in its place the vessels beside its dark centre are too dim: the 97th percentile
  of the greys within 0.3 mm outside the rim is 3.42 times the mean of the tissue, for 3.81 with its
  own and 3.73 in the published pictures. The wide background is that of every slab.
- *A soft grey stands where venules go up from the deep slab* (`foot_grey`). At the ten places of a
  deep picture at which lines gather most the grey between the vessels, over that of the field, is
  1.57, 1.36 and 1.11 within 40 um, at 40 to 80 and at 80 to 120 um in the mean of the four pairs,
  1.65, 1.42 and 1.15 in that of the nine eyes and 1.42, 1.24 and 1.04 without it. It stands for the
  capillaries that gather there and are finer than an A-scan.
- *Small vessels of the deep picture are not all as bright as each other* (`uneven`,
  `slabs.deep.gain`). In the published deep pictures bright, grey and hardly visible vessels lie
  side by side, and one of them fades and comes back along its way. A picture in which every vessel
  of a lumen is as bright as the next came behind one with such differences in 39 of 48 orders, and
  wider differences came first twice more. With the numbers of now a capillary of the two deeper
  beds gives 0.37 of its signal in the mean, and half of them less than 0.28; a small venule of the
  deep bed gives 0.58 of it; and the patches of the tissue (13.4) leave 0.78 of either, in the
  mean. That is so from the top of the deep slab down, and every vessel above it gives all of its
  signal: deep pictures in which the part of the intermediate bed that lies in their slab had such
  shares as well came first in 48 of 48 orders, and superficial pictures without any share in 42 of
  48. The signal of the slab is raised by 2.6, so that the outer field is as bright as before. What
  gives a vessel of an eye its brightness, the speed of its blood, how many red cells pass or how
  it lies to the beam, was not measured, and a share says nothing of it.
- *A faint grey stands in patches between those vessels* (`veil`), where the slab holds vessels,
  and not in its dark centre. It came before none in 44 of 48 orders, and a stronger one behind it
  in all 48. It stands for the patches of haze that the published pictures show.
- *A thin vessel breaks off less often than the search on the superficial pictures had it*
  (`gaps.looks`): 0.4 came before 0.578 in 38 of 48 orders. The rule acts on every slab, so the
  superficial picture has fewer breaks as well.
- *The slabs `all` and `retina`.* They are cut as those of `plex_3mm`. The searches read no picture
  of them, and nobody has looked at them.

**A preset that was fitted on scans as the device exports them.** `plex_3mm_export`, the last of
`PRESETS`, is `plex_3mm_matched` with the numbers of its look set anew, with eight of the
thirty-six forms off that the other has on, with sixteen on that the other has off, and with the
Weibull law of a look. Eleven of the sixteen came with its last setting (below). The five others
are the copy that the removal of projections leaves, the speckle
that evens out over a wide vessel, the level above which a picture counts for its own local
background, the offset of a row that is read about every place of it, and the gain of a scan that
goes through the white of the display alone. The pictures of the articles are printed figures, and
their contrast is harder than that of the pictures that the software of the device exports. The
numbers were found outside this package, in two fits and a last setting, on scans of one PLEX Elite 9000 at one site
(AROMA).

- *The first* took the medians of the 79 scans of [validation.md](validation.md), section 7.8: six
  steps of least squares over thirty numbers together, on one nominal scan of each of the eyes 2001
  to 2008 with side trees, asked for 82 of the 90 rows at once that that section has for the
  superficial and for the deep slab beside its line events. No scan was read for it. Four of its
  numbers stand: `power`, `left`, `soft` and `width_px` of the gaps.
- *The second* read 73 of these scans themselves, as the device saves them, by 231 measures of the
  two slabs, in damped steps of least squares, on nominal scans of eyes with side trees. Trials on
  six other eyes (197 to 215) gave it its start. A first step over 31 numbers, on the eyes 459 to
  470, left `overlap_b`. Then the others were fitted together on the eyes 459
  to 466: in four steps with the vessels of before, in four with those of now, and in three more
  after readers had told the pictures from saved scans once again. For these three
  `row_offset_removal` was let free once more, so that they are over 31 numbers, and eight of the
  measures were new: the bright specks, the lean to bright values and the stripes along the rows in
  the dark middle of the superficial picture, and how far its rows lie aside of each other, which
  nothing had read before. One number came out at nothing: the power by which the noise of the
  inner zone grows where a slab holds little tissue, which is off. Ten of its numbers stand.
- *Single looks at these scans* chose, before and between the steps, what no step can find: the law
  of a look, the likeness of the speckle along a row, where the speckle evens out, the place at
  which the two single slabs meet, the length of the patches, the reach over which the offset of a
  row is read, and the rule of the gain. [validation.md](validation.md), section 7.12, has what was
  read, with each rule and without it.
- *The last setting*, of 31 December 2026, gave 39 numbers anew, 17 of them of the eleven rules that the preset did not have. Each group was read on the 73 scans by itself: the greys of both
  slabs together; the grain, the evenness and the sharpness of the deep picture; the bands under
  large vessels and round the dark middle; and how the sharpness and the place of a row change over
  a scan. *This is no fit of all numbers together*, and the entries say "start value". Two numbers,
  `speckle_cv` and `speckle_below`, rest on a reading in which two directions were exchanged; they
  were kept because readers had seen the pictures with them. As a whole the numbers were taken by
  the readers' test at the end of section 7.12 of [validation.md](validation.md).

How far two scans of the preset lie apart was tried until drawn scans differ about as much as those
73 do (13.6), with the numbers of before the last setting. What this section, 13.6, 13.7 and 13.10
give of pictures and labels under `plex_3mm_export` was measured with those numbers too, and was
not measured again.

| | `plex_3mm_matched` | `plex_3mm_export` |
|---|---|---|
| `beam_fwhm_um` | 12.3 | 19.5 |
| `overlap_b` | 0.7 | 0.558 |
| `look_law` | `lognormal` | `weibull` |
| `speckle_cv` | 0.395 | 0.285 |
| `speckle_corr` | 0.7 | 0.732 |
| `speckle_rule` | `beam` | `beam` |
| `speckle_below` | 1.38 | 1.5 |
| `speckle_even` | off | 0.93, 0 |
| `speckle_across` | off | 0.35 |
| `removal_loss` | 0.683 | 0.62 |
| `removal_power` | off | 1.25 |
| `removal_reach_um` | off | 8 |
| `removal_even` | off | 0.54, 100 |
| `removal_wide` | off | 0.116, 65.6 |
| `removal_grey` | off | 0.0227 |
| `removal_noise` | 0.1, 3.16 | 0.229, 2.42 |
| `removal_noise_near` | off | 0.0436, 87.4 |
| `removal_background` | 0.831, 11.7 | 0.72, 20.2 |
| `uneven.capillaries` | 0.1, 2.3 | 0.3, 1 |
| `uneven.venules` | 0.3, 1.5 | 0.3, 1 |
| `uneven.along_um` | 130 | 100 |
| `uneven.patches` | 0.55, 300 | 0.754, 600 |
| `sharpness.share` | off | 0.16 |
| `sharpness.slow_rows` | off | 0.062, 550 |
| `sharpness.quick_rows` | off | 0.04, 30 |
| `sharpness.places` | off | 0.045, 640 |
| `sharpness.blur_um` | off | 18, 28 |
| `smooth_px` | 0.571 | 0.59 |
| `smooth_across` | off | 0.8 |
| `slabs.superficial.bottom` | 16 um above `ZEISS_IPL` | 23 um above `ZEISS_IPL` |
| `slabs.deep.top` | 16 um above `ZEISS_IPL` | 23 um above `ZEISS_IPL` |
| `slabs.deep.gain` | 2.6 | 1.34 |
| `noise.0.bottom` | 16 um above `ZEISS_IPL` | 23 um above `ZEISS_IPL` |
| `noise.0.scale` | 0.0153 | 0.023 |
| `noise.0.offset` | 0.0239 | 0.117 |
| `noise.0.corr_fast_px` | 0.757 | 0.745 |
| `noise.0.corr_slow_px` | 0.596 | 0.597 |
| `noise.0.skew` | off | 0.223 |
| `noise.1.top` | 16 um above `ZEISS_IPL` | 23 um above `ZEISS_IPL` |
| `noise.1.scale` | 0.0123 | 0.0171 |
| `noise.1.offset` | 0.0174 | 0.0805 |
| `noise.1.corr_fast_px` | 0.6 | 0.74 |
| `noise.1.corr_slow_px` | 0.42 | 0.578 |
| `noise.1.thin_power` | off | 0.336 |
| `noise.1.skew` | 0.6 | 0.259 |
| `motion.seam_rate` | off | 12 |
| `motion.seam_um` | off | 3, 9 |
| `motion.seam_again` | off | 0.5 |
| `display.black` | 0.0034 | 0.0676 |
| `display.white` | 0.292 | 0.668 |
| `display.gamma` | 0.644 | 1 |
| `display.shoulder` | off | 0.246 |
| `display.local_background` | 0.711, 12.1 | 0.697, 21.3 |
| `display.background_most` | 0.8 | 0.829 |
| `display.background_from` | off | 0.111 |
| `display.row_offset_removal` | 0 | 0.825 |
| `display.row_offset_over_um` | off | 540 |
| `display.row_offset_rule` | off | `factor` |
| `display.gain_rule` | off | `white` |
| `gaps.looks` | 0.4 | 0.488 |
| `gaps.power` | 1.63 | 1.84 |
| `gaps.left` | 0.0293 | 0.213 |
| `gaps.soft` | 0.6 | 0.642 |
| `gaps.width_px` | 0.965 | 0.81 |
| `display_gain_sd` | 0.377 | 0.12 |
| `foot_grey` | 0.0095, 90 | off |
| `noise_beside_flow` | 3.17, 37.4 | off |
| `removal_haze` | 0.0272, 40.1 | off |
| `noise.0.clusters` | 0.03, 54 | off |
| `noise.0.rows` | 0.09 | off |
| `noise.0.thin_power` | 0.192 | off |
| `noise.1.clusters` | 0.0272, 82.9 | off |
| `noise.1.strokes_px` | 0.764, 0.066 | off |
| `veil.level` | 0.035 | off |
| `veil.patches_um` | 350 | off |
| `veil.begins` | 0.35 | off |
| `veil.reach_um` | 200 | off |
| `veil.lumen` | 0.28 | off |
| `veil.grain` | 0.6 | off |
| `display.background_wide` | 0.095, 143 | off |

Every other number of it is that of `plex_3mm_matched`, and its entry of evidence says so: the
looks that an A-scan sees, how the weight of a tail rises with the calibre, where the copy of the
vessels above fades, and the drift among them. An entry of a fitted number begins with `F: fitted`,
and says of which fit it is. A share of 1 for the capillaries and the small venules says that no
line of vessels has a brightness of its own: a fit had looked for one and had come to its bound. As
those of the other, the numbers belong to the vessels with side trees and are no measurement of the
device: what these vessels have too much or too little of is in the numbers of the camera. The
preset carries no notice. What its pictures measure beside the 79 scans, on eyes of its fits and on
others, what is not met and what readers made of the pictures is in
[validation.md](validation.md), sections 7.11 and 7.12. Whoever wants pictures with the contrast,
the noise and the speckle of what a device saves takes this preset, and whoever wants them as
articles print them the other; `octa_dataset` takes several at once (13.8).

**Three presets carry a notice of their own.** The numbers of `angiovue_3mm`, `triton_3mm` and
`triton_6mm` rest in part on pictures of two public data sets whose terms are for non-commercial
use, OCTAGON and UT-FSOCTA ([validation.md](validation.md), section 1). The owner of the
repository decided on 4 December 2026 that these three presets carry a notice of their own. They
are held, number by number with their evidence, in a module of their own,
`octa/presets_noncommercial.py`, with what else rests on those pictures: two lines of what a
preset must not be taken to claim, and the number that these presets bring to the randomiser
(13.6). The first statement of that module is the notice, and the text file
`presets_noncommercial_notice.txt` beside it holds the same words; the package ships the file
and does not read it. `presets.py` makes the three presets of that module and answers for all
presets: `PRESETS` and `EVIDENCE` hold them in their places, `NONCOMMERCIAL` names the three,
`NOTICE` has the words of the notice, and `terms(name)` gives them for a preset that carries
them and None for the others. A data set in which one of the three rendered a scan holds the
notice (13.8). The notice and what a preset brings are found by the name of a preset: a preset
that `preset()` made of one of the three has them, and one that was given another name has not.
The move changed no number: the six presets that there were have the digests that they had,
which a test holds. The notice says what it says in one place, and this document does not repeat
it.

**The slabs** are data of the preset: a rule for each, cut from the surfaces of the eye.

| Presets | Slab | From | To | Removal of projections | Flow gain |
|---|---|---|---|---|---|
| AngioVue, Triton | `superficial` | `ILM` | `IPL_INL` - 9 um | no | 1 |
| | `deep` | `IPL_INL` - 9 um | `OPL_ONL` + 9 um | yes (`angiovue_6mm_hd`: no) | 1.25 |
| | `all` | `ILM` | `OPL_ONL` + 9 um | no | 1.05 |
| `plex_3mm`, `plex_6mm` | `superficial` | `ILM` | `ZEISS_IPL` | no | 1 |
| | `deep` | `ZEISS_IPL` | `ZEISS_OPL` | yes | 1 |
| | `all` | `ILM` | `ZEISS_OPL` | no | 1 |
| | `retina` | `ILM` | `RPE` | no | 1 |
| `plex_3mm_matched` | `superficial` | `ILM` | `ZEISS_IPL` - 16 um | no | 1 |
| | `deep` | `ZEISS_IPL` - 16 um | `ZEISS_OPL` | yes | 2.6 |
| | `all`, `retina` | as those of `plex_3mm` | | no | 1 |

The slabs of `plex_3mm_export` are those of `plex_3mm_matched`, but for the place at which the two
single ones meet, 23 um above `ZEISS_IPL`, and for the gain of the deep one, 1.1.

The cut of AngioVue is the default of its software (Lavia et al. 2019). The Triton presets have
the cut of AngioVue and not the one that is published for the Topcon software; `EVIDENCE` gives
the reason and calls the decision open (13.10). `angiovue_6mm_hd` has the removal of its deep slab
off because the only real pictures of that pattern and slab were exported without it;
`preset("angiovue_6mm_hd", slabs={...})` with the rule replaced gives the other. In a flat retina
at the depths of `FLAT_DEPTHS_UM` the slabs of AngioVue and Triton are cut at 102 and 190 um and
those of `plex_3mm` and `plex_6mm` at 140 and 200 um. Of the two zones of the static noise of a
preset the inner one is its superficial slab and the outer one its deep slab, and they meet where
the slabs do.

**The cut of `plex_3mm` and of `plex_6mm` is the older rule of the Zeiss software**: the deep slab
ends 110 um above the surface fitted to the pigment epithelium, and the superficial slab ends, and
the deep one begins, below the inner surface by 70 % of the thickness from the inner surface to
there (13.2). `plex_3mm_matched` and `plex_3mm_export` have of it the end of the deep slab and of
the slab `all`. The maker prints that rule for the sister device (CIRRUS HD-OCT User Manual,
Models 500, 5000, 2660021159751 Rev. A 2015-08, pages 7-25 to 7-28), and print gives it for the
PLEX Elite 9000 under its Review Software v1.6.0.21130 (Hong et al. 2020) and under "v1.7 (Native
seg)" (Kleerekooper et al. 2020). So the two numbers are published, and their entries of evidence
carry that letter; the letter holds for the numbers, not for their use on the real pictures behind
`plex_3mm` and `plex_6mm`. **Which rule cut those pictures is not established.** The manual of the
PLEX Elite 9000 itself was not seen. The pictures of the AROMA data set are slabs of the cloud
algorithm Macular Density v0.7.3 of the maker, of which print says both: that it uses this rule
(Garg et al. 2022) and, in an article with an author of the maker, that it has a multilayer
segmentation (Aweidah et al. 2024). The record of the set gives its slabs by names of layers
("superficial, from the top of internal limiting membrane to the bottom of the inner plexiform
layer", "deep, from the top of inner plexiform layer to the bottom of outer plexiform layer") and
prints neither number of the rule, nor how those layers are found. And how far the surface fitted
to the pigment epithelium lies above Bruch's membrane is a share that the layer model assumes
(12.2). The slab `retina` begins at the inner surface, as the record of the set has its slab of
the retina begin; that it ends at the surface fitted to the pigment epithelium is assumed. No page
that was seen ends a slab there: the record has its slab of the retina reach to the bottom of
Bruch's membrane minus 41 microns, and the older preset of the maker ends its slab of the whole
retina 70 um above the surface fitted to the pigment epithelium (page 7-27 of the manual).

**The forms.** Where the evidence has not decided between two rules of the instrument, a preset
says which of them it holds, as a word or as a number whose 0 means that the rule is off. Both
rules of each are built and tested.

| Form | Field | What every preset holds | The other rule |
|---|---|---|---|
| the law of one look | `look_law`, `speckle_pairs` | "lognormal": a look is a log-normal number, but in `plex_3mm_export`, which has the other law with three variates | "weibull": a look is the mean of `speckle_pairs` independent Weibull variates, 1 to 3 |
| the looks of a lumen | `looks_rule` | "plus_one": a lumen of height 2 h has 1 + 2 h / 5 looks | "at_least_one": the larger of 1 and 2 h / 5 |
| speckle along depth | `speckle_depth_um` | 0: the speckle of a depth cell does not depend on that of the next | above 0: the full width at half maximum of a Gaussian correlation along depth |
| the weight of a tail | `tail_by_calibre_um` | 0: one weight for every vessel, but in `plex_3mm_matched` and `plex_3mm_export`, which have the other rule | above 0: a weight that rises with the calibre of the vessel above (13.5) |
| the scale of the static noise | `scale_per_um` of a zone | 0: one scale at every thickness | above 0: a scale that grows with the tissue of the zone that a slab holds (13.5) |

A form is not a switch that can be thrown alone. The speckle of a preset, the looks that it sees
and its overlap constant belong to the law and to the rule that they were set with, and a speckle
does not carry from one law to the other: at 2.3, 8 and 12 looks a log-normal look of 0.45, the
speckle of `angiovue_6mm_hd`, gives a largest look of 1.29, 1.74 and 1.89, and a Weibull look of
0.60 one of 1.40, 1.96 and 2.13. `preset()` takes another form without a word; the numbers beside
it then were not set for it. No number of a preset changes without a fit that returned it together
with the numbers that it depends on, and of the first six none has been run. A raw volume of one
research system, on which the law of one look can be read as no exported picture shows it, shows
the Weibull law; the forms are named after it, and no number of a preset is a number of that
volume ([validation.md](validation.md), section 1). The record of a shot says with which forms its
pictures were made (`forms`).

**Thirty-six more forms are off unless a preset has them.** Each is a field with a default at which
its rule is off; the drift of the eye and the seams of a scan are three fields each.
`plex_3mm_matched` has twenty of them on, of the first twenty-five in the table below all but the
copy that the removal of projections leaves, the speckle that evens out over wide vessels, the
ground that a background leaves alone, the offset of a row that is read about every place of it, and
the gain that moves the white alone. `plex_3mm_export` has twenty-eight: those five, the last
eleven of the table, and of the twenty all but the clusters, the rows and the strokes of the
noise, the noise that goes with the flow about it, the haze, the grey at the feet of venules, the
second background and the grey ground:

| Form | Field | Off | What it does where it is on |
|---|---|---|---|
| the clusters of the noise | `clusters` of a noise zone, a share and a length in um | 0 and 0 | that share of the variance of the field from which the static noise of the zone is drawn belongs to a part that is smooth over that length (the sigma of a Gaussian): the noise at one place keeps its law, and the grain comes in clusters |
| lines along the rows in the noise | `rows` of a noise zone, a share | 0 | that share of the same variance is common to all A-scans of a row, so that faint lines run along the B-scans |
| a noise that is fainter where the zone holds more tissue | `thin_power` of a noise zone, a power | 0 | the static noise of the zone is multiplied by the tissue of the zone that the slab holds there, 10 um at the least, in units of 100 um, to the power of minus this |
| the grain drawn out into strokes | `strokes_px` of a noise zone, two sigmas in pixels | 0 and 0 | the field from which the static noise of the zone is drawn is at every A-scan the largest, over twelve directions, of its means along a short line, under a Gaussian with the one sigma along the line and the other across it |
| a noise that leans to bright values | `skew` of a noise zone of the normal family, 0 to 1 | 0 | a value x of the normal law becomes the exponential of this times x, brought to the mean 0 and the spread 1 again: few places are much brighter than the many |
| what a slab loses to the removal of projections | `removal_loss`, a share, 0 to 1 | 0 | a slab from which the device removes projections loses that share of its own flow where the scan shows the plateau of a wide vessel above it, and in proportion where it shows less |
| the copy that the removal of projections leaves | `removal_grey`, a level in V, 0 to 1 | 0 | such a slab has a faint copy of the vessels above it, under its own vessels and between them alike: that grey where the scan shows the plateau of a wide vessel above it, in proportion where it shows more or less, and by the calibre of the vessel above where the weight of a tail goes by it |
| where that copy fades | `removal_near`, a level in V and a length in um | 0 and 0 | the copy is multiplied by the mean of the slab's own flow over that reach, over the level, where that is below 1: it is whole where the slab shows vessels and goes to nothing in the dark middle of a deep slab |
| what the removal does to the noise | `removal_noise`, a level in V and a share | 0 and 0 | where the scan shows the plateau of a wide vessel above such a slab its static noise is multiplied by 1 and the share and then loses the level, not below 0, and in proportion under a dimmer one |
| a noise that goes with the flow about it | `noise_beside_flow`, a number per V and a length in um | 0 and 0 | what stands of the static noise of such a slab is multiplied by 1 and this number times the mean of the slab's own flow over that reach, in V: the ground between its vessels is grey and grainy, and its dark middle stays as it is |
| the speckle of a deeper slab | `speckle_below`, a number, 0 to 10 | 1 | the speckle of a look in a slab that does not begin at the inner surface is so many times that of the preset; a wide vessel reads one V there as in the first slab |
| the smooth face of a wide vessel | `speckle_even`, a level as a share of free flow and a least share, 0 to 1 each | 0 and 0 | where the largest signal of a slab without its speckle is above the level a place keeps a share of its own speckle, the less the nearer that signal is to free flow and no less than the least one, and has for the rest what the speckle makes of the places about it |
| the background of such a slab | `removal_background`, a share and a length in um | 0 and 0 | a slab from which the device removes projections loses that share of its mean over that reach once they are removed, in the place of the `local_background` that the display takes from every slab |
| the haze about the vessels above | `removal_haze`, a level in V and a length in um | 0 and 0 | such a slab has a soft grey: that level times the mean, under a bell of that length, of what the scan shows of the vessels above it, held at V, and where `removal_near` is on the same share of it as of the copy |
| the grey at the feet of rising venules | `foot_grey`, a level in V and a length in um | 0 and 0 | such a slab has a soft grey about the place of every venule that rises from it, under a bell of that length |
| the level of the backgrounds | `background_most` of the display, V | 0 | a background that the display takes away is a mean of the picture held at that level, so that a wide bright vessel takes less of its own brightness away: the middle of a wide band of 1 V keeps 1 less the share times the level, where without a level it keeps 1 less the share |
| the ground that a background leaves alone | `background_from` of the display, V | 0 | a background that the display takes away is a mean of what the picture has above that level: static noise that stays below it takes nothing of itself away, and keeps its grain, while a net of vessels still darkens its gaps |
| a second background | `background_wide` of the display, a share and a length in um | 0 and 0 | beside its local background the picture loses that share of its mean over this wider reach |
| the offset of a row about a place | `row_offset_over_um` of the display, a length in um | 0 | the offset that the display takes from a row is at every place the mean of the row about it, under a Gaussian of that sigma along the row, where without a length it is that of the whole row |
| the gain of a scan | `gain_rule` of the display, a word | "picture" | "white": the gain of a scan moves the white of its display alone, so that what lies above the black is so many times as bright; the static noise is not multiplied, and what is black stays black |
| the gaps of thin vessels | `gaps`, a record `Gaps` of five numbers | none | a thin vessel shows no flow at the places where no red cell passed in any of its looks |
| the shares of the small vessels | `uneven`, a record `Uneven` of four entries | none | from the top of the slab `deep` down every capillary of the intermediate and of the deep bed, and every small venule of the deep one, gives a share of its signal that is its own: it is fixed in the tissue of the eye, and changes slowly along a line of these vessels and from one patch of the tissue to the next |
| a grey ground in patches | `veil`, a record `Veil` of six numbers | none | a slab from which the device removes projections has a faint grey where it holds vessels of its own, under them and between them alike: in patches that are fixed in the tissue of the eye, and with a grain that is of the scan |
| the speckle along a row | `speckle_rule`, a word | "chain" | "beam": the speckle of two A-scans of a row is alike by the square of their distance, as the light of a beam overlaps, where in the chain every A-scan hands the same share of its likeness on to the next |
| the drift of the eye | `drift_um`, `drift_even` and `drift_back` of the motion | 0, 0 and 0 | the eye never lies still: every B-scan of a volume lies a little aside of the one before it |
| the seams of a scan | `seam_rate`, `seam_um` and `seam_again` of the motion | 0, 0 and 0, and 0 | at a few B-scans of a volume the eye makes a step of its own, `seam_rate` of them in the mean, and the B-scans after it stay displaced: a vessel that runs across the B-scans jumps aside there |
| the offset of a row as a factor | `row_offset_rule` of the display, a word | "amount" | "factor": the offset that the display takes from a row is no level that is subtracted but a factor on the row, so that what is black in it stays black |
| the shoulder of the display | `shoulder` of the display, a number, 0 to 100 | 0 | the curve of the display bends near the white and is straight near the black, the more the larger the number |
| how the loss goes with the vessel above | `removal_power`, a power, 0.1 to 10 | 1 | the share that a slab loses to the removal of projections goes with this power of what the scan shows above it: with a power above 1 a dim vessel above takes less than its proportion |
| the reach of the removal | `removal_reach_um`, a length in um | 0 | what the scan shows above a slab is evened under a Gaussian of that sigma before the slab loses flow by it and its noise is changed by it |
| where the removal leaves the noise | `removal_noise_near`, a level in V and a length in um | 0 and 0 | what `removal_noise` does to the noise of such a slab is multiplied by the mean of the slab's own flow over that reach, over the level, where that is below 1: where the slab shows no vessels its noise stays as it is |
| what comes back of the lost flow | `removal_even`, a share and a length in um | 0 and 0 | that share of the flow that such a slab loses comes back as a soft grey, by the mean of the slab's own flow over that reach |
| the wide background of such a slab | `removal_wide`, a share and a length in um | 0 and 0 | a slab from which the device removes projections loses that share of its mean over that reach in the place of the `background_wide` that the display takes from every slab |
| the blur across the rows | `smooth_across`, a number, 0 to 10 | 1 | the blur beyond the beam is so many times as wide across the rows of a picture as along them |
| the speckle across the B-scans | `speckle_across`, a number, 0 to 0.9999 | 0 | the speckle of neighbouring B-scans of a volume is alike by this number, and that of B-scans m apart by its power m squared, as the spots of a beam overlap, where without it every B-scan has a speckle of its own |
| how sharply a scan shows its vessels | `sharpness`, a record `Sharpness` of five entries | none | a share of the flow of every slab is spread over the places about it, more at some rows and places of a scan than at others |

The rule of each stands with its step, that of the shares in 13.4 and the others in 13.5. A form
that is off leaves every picture, every map and every label as it is, to the last bit; it needs no
entry of evidence and is not in the digest of a preset. So the six presets that do not have these
forms give the pictures that they gave, and have the digests that they had, which tests hold.
`presets.FORMS` is the one list of the forms, in 47 entries: seven for those above and forty for
these thirty-six, of which the drift and the seams have three each. It says where a preset holds
each, what it is, and the value with which it is off. The forms in the record of a shot and
in `run.json` (`forms_of(preset)`), what a digest leaves out and what the README of a data set says
of a form are made of it.

**Where a number comes from.** `EVIDENCE[name][place]` has an entry for every number of every
preset but those of the thirty-six forms that are off in it: 80 for an AngioVue or a Triton
preset, 84 for `plex_3mm` and for `plex_6mm`, 119 for `plex_3mm_matched` and 128 for
`plex_3mm_export`, 735 in all. `place` is the field, or the way to a number inside a record
(`display.white`, `motion.event_rate`, `noise.0.scale`, `slabs.deep.gain`). An entry begins with
the kind of the number: `P` published; `D` derived, from published numbers or from other numbers of
the preset; `F` fitted on real pictures, or read from them; `E` a start value from an experiment,
to be fitted; `A` assumed; and `R` read on a raw volume of a research system, which no entry has.
An `F` or `E` entry names its data set or its experiment and the statistic that was matched. Of the
80 numbers of `angiovue_3mm`, 15 are published, 8 derived, 18 fitted or read, 10 start values of
experiments and 29 assumed; of the 84 of `plex_3mm`, 14, 8, 18, 11 and 33. Of the 62 numbers that
`plex_3mm_matched` does not carry from `plex_3mm`, 34 are start values of the four searches: 8 of
the one over vessels and camera on superficial pictures, which held `gaps.soft` and the offsets of
rows where they are, one of that on deep pictures, 11 of the one over the noise and the display of
the superficial slab and 14 of the one over the camera of the deep slab. Two more, the clusters and
the rows of the inner noise, are start values that a count set, 15 are start values that readers
chose, two of them the likeness of the speckle, and two, the place at which the two slabs meet,
rest on a count at the rim of the dark centre; their entries say so. Two bounds of the noise zones
follow from the two slabs, one number, of the grey ground, from the beds, one was read on the rows
of the superficial pictures, one is how far the gains of the published pairs lie apart (13.6), and
four are assumed; of the 119 of `plex_3mm_matched`, 12, 9, 7, 57 and 34. And of the 128 of
`plex_3mm_export` 15 are of its two fits, eight were chosen or read beside them on the same scans,
39 are of its last setting, and one, how far the gains of two scans lie apart, was tried; of
the whole, 12, 8, 29, 48 and 31 by the same letters.

**No preset but `plex_3mm_export` is fitted.** Every number of the others that a fit of the
instrument is to set is a start value, and its entry says so (35 of the 80 entries of
`angiovue_3mm`, 33 of the 84 of `plex_3mm`). The start values come from fits on real pictures that
were made with an earlier form of the chain, and from experiments with other forms of it. What an
entry quotes of the core alone (capillary ridges, their beading and the grain of wide vessels on
test networks without static noise) the package gives again, and a test holds it
([validation.md](validation.md), section 7.4). What an entry quotes of the whole chain (a rendered
statistic of the background, of a deep slab, of the lines of motion beside the real one) has not
been measured again with the chain as it is built here, and is to be measured again with it before
anything rests on it. For `plex_3mm` such statistics were read twice with the chain as it is built
here, on networks of the capillary model without side trees and with them, which are other
networks than those of the entries, beside the real scans ([validation.md](validation.md),
sections 7.8 and 7.10): nothing was fitted on either reading, and no number of an entry was
changed for it. Twenty-three entries of `angiovue_3mm` rest on pictures of all 39 scans of ROSE-1
(Ma et al. 2021), nine of which are the test folder of that set, and so do four entries of
`angiovue_6mm_hd` and one of each Triton preset, which carry such numbers: they stand as start
values until they are measured again on the 30 scans of its training folder
([validation.md](validation.md), section 1). `rests_on_all_scans(name)` gives their places.

**What a preset must not be taken to claim.** `NOT_CLAIMED` holds 30 lines, each of which completes
the sentence "A preset does not claim ..." and stands with the presets that it holds for: that it
is fitted, that pictures chose its count of looks, that its overlap constant is a constant of the
device to better than a factor of 2, that its law of a look is what its device does, that it gives
the continuity of a real capillary bed, and others. Two of the claims stand in two wordings, with
statistics of real pictures for the presets that carry the notice and without them for the others.
Four hold for `plex_3mm_matched` alone, among them that its numbers are a measurement of its
device, that its slabs are the published ones and that its slabs `all` and `retina` were looked at.
Five hold for that preset and for `plex_3mm_export`, among them that their two single slabs show
different vessels, or together every vessel (13.10), that the device does what their removal of
projections does (13.5), that the breaks of their events of motion can all be told in their
pictures (13.10), and that what is said of every form of the chain was found with their forms. Five
hold for `plex_3mm_export` alone: that its slabs are the published ones, that its fits say anything
of other scans, that its numbers are a measurement of the device, that its deep picture is as open
as a real one, and that its slabs `all` and `retina` were in the fits. Whatever hands pictures of a
preset on prints the lines of that preset; the README of a data set does (13.8).

`preset(name, **changes)` gives the named preset with fields replaced, and raises `ValueError` with
a message that names the entry for a name that `PRESETS` does not have, a field that `Preset` does
not have, a value of another kind than the field holds, a word that is not of its list and a pair of
another length; a record that is made directly refuses the same, and `speckle_pairs` outside 1 to 3
and a number below 0 for `scatter_inset_um`, `tail_by_calibre_um`, `scale_per_um`,
`background_most`, `background_from`, `row_offset_over_um`, `drift_um`, `seam_rate`,
`removal_reach_um` and either number of `seam_um`, of `background_wide`, of `removal_wide` and of
the `clusters` of a noise zone. Of a noise zone it refuses as well `clusters` with a share and no
length, shares of clusters and `rows` that are more than 1 together or below 0, a `thin_power`
outside 0 to 10, a sigma of `strokes_px` below 0, a `skew` outside 0 to 1 and one beside another
family than the normal one; clusters and strokes over more than 256 pixels are refused by the scan.
Of the other forms it refuses a `removal_loss`, a `removal_grey`, a `left`, a `drift_back` and a
`seam_again` outside 0 to 1, a number below 0 in `removal_near`, `removal_noise`,
`removal_noise_near`, `removal_even`, `noise_beside_flow`, `removal_background`, `removal_haze` and
`foot_grey`, a `speckle_below` and a `smooth_across` outside 0 to 10, a `speckle_across` outside 0
to 0.9999, a `removal_power` outside 0.1 to 10, a `shoulder` outside 0 to 100, either number of
`speckle_even` outside 0 to 1, a `removal_near`, a `removal_noise_near`, a `removal_even`, a
`noise_beside_flow`, a `removal_haze` and a `foot_grey` with a first number above 0 and no reach, a
`width_px` of more than 256 pixels and a `drift_even` of more than 256 B-scans, either of them below
0, and `looks`, `power` and `soft` that are not above 0. Of `uneven` it refuses a share outside 0 to
1, a power outside 0.01 to 100, a length of the patches outside 10 to 100,000 um and an `along_um`
outside 0 to 2,000, and of `veil` a `level` outside 0 to 1, a `patches_um` outside 10 to 100,000, a
`begins` outside 0 to 0.99, a `reach_um` outside 0 to 2,000, a `lumen` outside 0.001 to 1 and a
`grain` outside 0 to 10. Of `sharpness` it refuses a `share` outside 0 to 1, in `slow_rows`,
`quick_rows` and `places` a standard deviation outside 0 to 1 and a length outside 1 to 100,000 um,
and a number below 0 in `blur_um`. A `reach_um` and a `row_offset_over_um` of more than 256 A-scans,
with every other reach over which a form takes a mean (13.5), and a speckle of the rule "beam" that
is all but the same from one A-scan to the next, are refused by the scan. A step of the drift or of
a seam that is longer than an A-scan may be displaced is refused by the scan (13.5). A preset that
is made this way keeps the name of the one it was made from, by which the measures know its device,
and a second name among the changes is refused; `dataclasses.replace(made, name=...)` gives a preset
another name. A record inside a preset is replaced whole
(`display=dataclasses.replace(PRESETS[name].display, white=1.2)`). A device on another export grid
is `preset("plex_3mm", export_pixels=1024)`; a new device is the nearest preset with fields
replaced, or a new entry of `PRESETS` with its entries in `EVIDENCE`. `digest(preset)` is the
SHA-256 of all fields of a preset, forms and numbers, without the thirty-six forms with a default
where they are off: two presets have the same digest exactly when every field of the one is that of
the other, and what is made for the pictures of a preset, such as the calibration of a label,
records it.

### 13.4 The scene (`scene.py`, `raster.py`)

A scene is the first three steps of the chain: the grids and the depth axis, the lumen of every
vessel in every depth cell, and the flow weight of every piece.

**The grids** (`scene.Grid`). The pattern of a preset is square: `a_scans` A-scans in each of as
many B-scans over a field of `field_mm`, the pitch p = 1000 `field_mm` / `a_scans` um apart;
another shape is refused, and so is a preset that cannot be laid out, by the name of the one
field that is wrong: `a_scans` below 1, a `field_mm` that is not above 0, a `beam_fwhm_um` or a
`scatter_inset_um` below 0. Column j of a picture has x = cx - field / 2 + (j + 0.5) p and row i
has y = cy + field / 2 - (i + 0.5) p, with (cx, cy) the centre of the field. Vessels are drawn
on a fine grid of four fine pixels to an A-scan in each axis, which reaches eight A-scans beyond
the field on every side (six for the largest displacement of an A-scan, 24 fine pixels, and two
for the beam with its travel: 13.5), so the field begins at fine pixel 32 in both axes. The fine
grid has 1,264 to 1,344 pixels a side at 3 mm and 1,344 to 2,064 at 6 mm. A fine pixel is 2.3 to
2.5 um at 3 mm and 3.0 (`plex_6mm`), 3.75 (`angiovue_6mm_hd`) and 4.7 um (`triton_6mm`) at 6 mm.
The centre of the A-scan (i, j) lies on the corner that the fine rows 32 + 4 i + 1 and 32 + 4 i
+ 2 share with the fine columns 32 + 4 j + 1 and 32 + 4 j + 2. **A picture reads a map of the
fine grid at an A-scan as the mean of those four fine pixels** (`Grid.at_a_scans`); a label that
is a share of a pixel is the mean of all sixteen fine pixels of the A-scan (`Grid.blocks`). Both
are centred on the A-scan, so a picture and its labels cannot lie a fraction of a pixel apart.

**The depth axis.** The depth is cut into cells of 5 um (`raster.DZ_UM`): cell k holds the
depths from 5 k to 5 k + 5 um below the inner limiting membrane of the layer model, and k may be
negative. A scene holds the cells from `grid.k_top` to `grid.k_bottom` - 1. They begin 10 um
above the highest point of the inner surface and end 20 um below the deepest point of `OPL_ONL`,
or at the deepest bottom of a slab of the preset, taken at the A-scans of field and margin; and
they hold every lumen of the field, however high or deep it lies, so no vessel is lost because
it lies outside a fixed range of depths (`counts["segments_outside_depth_axis"]` is always 0).
With the depths z of the two ends of a piece and its radius r in um:

    k_top    = the smaller of floor((least ILM - 10) / 5) and floor((least z - r - 0.000001) / 5)
    k_bottom = the larger of ceil(max(greatest OPL_ONL + 20, deepest slab bottom) / 5)
               and floor((greatest z + r + 0.000001) / 5) + 1

The last cell of a lumen is the one in which it ends, floor((z + r) / 5), which the raster
writes to also where the lumen ends exactly on the border of two cells (with a cover and no
looks); the millionth of a um gives such a lumen both cells whatever rounding makes of its
depth. More than 200 cells are refused, as a table that is not in mm would give them or a slab
rule whose offset is not in um, and the message says what puts each end of the axis where it
is: a surface, the bottom of a slab by its name, or a lumen. The numbering is
absolute: cell k is the same slice of depth in every scene, which matters for the speckle
(13.5). Five um is a constant of the model and not a setting, because the speckle of an
acquisition is calibrated for cells of this height.

**Cover, moving cover and looks** (`raster.occupancy`). For every depth cell and every fine
pixel a scene has three bytes: the share of the pixel that lies over lumen in the cell (`cover`,
times 255), the same weighted by the flow of the vessel (`moving`), and the looks that the lumen
has there (`looks`, times 100). For a piece of radius r fine pixels (r_um in um) and a pixel
centre q:

    t      place along the piece of the point nearest to q, from 0 at one end to 1 at the other
    d      distance from q to that point, fine pixels
    cover  r - d + 0.5, not below 0 and not above the smaller of 1 and 2 r
    z      depth of the axis at t, um
    h      half height of the lumen under q: sqrt(r_um^2 - (d x fine pixel)^2), um
    cells  floor((z - h) / 5) to floor((z + h) / 5)
    looks  height of lumen in the cell x (1 / 5 + 1 / (2 h))         by the rule "plus_one"
           the same height x the larger of 1 / 5 and 1 / (2 h)      by the rule "at_least_one"
           1 where h is 0

The lumen is a tube round the axis with rounded ends. Its edge is a ramp one fine pixel wide,
which along a row or a column of the grid is exactly the share of each pixel that the lumen
covers; a lumen narrower than a fine pixel covers at most its own width. The radius that is
drawn is that of the network less `scatter_inset_um` of the preset (0 on every preset: the lumen
is drawn as the network gives it); a piece whose drawn radius is 0.2 um or less is not drawn,
and is counted. Where pieces overlap in a cell nothing adds: the larger value stands, in each of
the three arrays by itself. Nothing is drawn with a graphics library, and the module imports
numpy alone.

A **look** is one independent reading of the fluctuating signal of moving blood. By the rule
"plus_one", which every preset holds, a lumen of height 2 h under a pixel has 1 + 2 h / 5 of
them, shared out over the cells that it touches by the height of lumen in each, so that the
looks of a lumen add up to the same number wherever it lies in the raster of cells: 2.3 for a
capillary of 6.5 um under its axis, 8 for a vessel of 35 um. By the rule "at_least_one" it has
the larger of 1 and 2 h / 5, shared out in the same way: one look for every lumen up to 5 um of
height, 1.3 for the capillary and 7 for the vessel of 35 um. Cover and moving cover are the same
under both rules, and a word that is no rule is refused. A scene draws its cells by the rule of
its preset (`looks_rule`, 13.3).

How exact the ramp is, as the raster states it (measured at radii from 0.2 to 12 fine pixels, at
angles in steps of 5 degrees and at 16 places within a pixel): summed over many whole columns of
pixels, the cover of a long straight vessel along a row or a column is its area within 0.9 %
from a radius of 0.2 fine pixels and within 0.4 % from 0.5, which is the rounding to 255 levels.
At an angle to the grid it is the area on average over the places that a vessel can have within
a pixel, within 1.2 % from 0.3 fine pixels on, while a single vessel that meets every column at
the same place within a pixel is off by more, most at 45 degrees: up to 13 % for a radius of 0.3
to 1 fine pixel, 5 % up to 2, 2.1 % up to 4 and 1.2 % up to 12. A radius of half a fine pixel is
a lumen of 2.3 to 2.5 um at 3 mm and of 3.0 to 4.7 um at 6 mm.

A scene does not keep the three arrays of all cells, most of which are empty: it keeps the
pixels on which something lies, and `Scene.cell(k)` gives the three arrays of one cell over the
fine grid. What it returns does not depend on how the cells are kept or on which cells were
drawn together.

**What the raster draws for labels.** `coverage` gives the cover without depth, for all pieces
or for each group of them (the pieces of one kind, of one bed); `lines` marks the pixels that
the axes of the pieces pass through, at steps of at most a quarter of a pixel; `strokes` marks
the pixels whose centres lie within half a width of a piece, as a pen of that width would; and
`values_of` turns such a map into the values that the pieces carry (a diameter, a kind). Where
several pieces claim a pixel, the one with the largest rank has it. A line of `lines` is
connected and in places two pixels thick. Whoever thins it has to mind its free ends: where a
line runs along the diagonal on which rows and columns grow together, the default method of
scikit-image's `skeletonize` takes it away from a free end, and the method "lee" keeps it whole,
which is the method of the labels (13.7).

**The slabs** (`scene.Slab`). For every slab of the preset a scene has the top and the bottom at
every A-scan of the field and the cells that belong to it there: cell k belongs to a slab at an
A-scan when its centre, 5 k + 2.5 um, lies at or below the top and above the bottom. A slab whose
top is counted from `ILM` takes every cell above its top as well, so that no lumen lies above every
slab. All slabs of an acquisition are cut from the same cells: a vessel whose lumen reaches two
slabs is in both. Every slab is cut by its own two bounds. The deep slab of every preset of the
package begins where the superficial one ends. Where the params of a run put it below that bottom,
the cells between the two belong to neither, and only a slab that reaches over both has them; where
they put it above, both have the cells between. Where a rule puts the bottom of a slab above its
top, as in the middle of a fovea, whose inner layers are thin or missing, the slab has no thickness:
no cell belongs to it but, for a slab from `ILM`, those above the inner surface, and its picture has
nothing of a vessel of the tissue there. `Slab.lumen` is the largest cover over the cells of the
slab on the fine pixels of the field, and `counts["lumen_fraction"]` its mean; a slab with less than
0.02 of lumen gets a note and is rendered all the same. For the two noise zones of the preset a
scene has top and bottom (`scene.Zone`), of which the static noise of a scan is made (13.5).

**The flow weight of a piece** (`scene.flow_weight`). A vessel gives the share

    w = 1 - exp(-flow_alpha_per_ms x interscan_ms x v / flow_v_ref)

of its full signal, v the speed of its red cells. The `speed` of a network is the mean over the
lumen; the red cells run in a column that is narrower than the lumen by the layer without cells
on every side, and faster by the ratio of the two areas (the column is not taken to be narrower
than 0.5 um of radius). In a capillary of 6 um with a layer of 0.9 um they are twice as fast as
the mean. The thickness of the layer is `flow["cell_free_layer_um"]` of the description of the
network; where it is absent, 0.9 um is taken and a note of the scene says so. A piece without a
speed (NaN) gives its full signal and is counted; blood at rest (0) gives none. A speed below 0
and a radius that is not above 0 are refused: a speed is an absolute value, and with a negative
one the share would lie far outside 0 to 1. `flow_alpha_per_ms` = 0 switches the response off. A
vessel whose red cells move at 0.1 mm/s gives 0.54 of its full signal on the AngioVue presets (5
ms between two repeats of a B-scan), 0.43 on Triton and 0.42 on PLEX Elite; at 0.3 mm/s 0.90,
0.82 and 0.80; at 1 mm/s it is saturated on all (1.00). The decay rate is a published number for
retinal capillaries (about 2 per ms: Hwang et al. 2023), and the speed at which a capillary is
taken to have it, 1.3 mm/s, is assumed (13.10).

**The share that a small vessel gives** (`uneven.shares`), for a preset that has an `uneven`
(`plex_3mm_matched` has one, and `plex_3mm_export` one with the patches alone, 13.3). In published
pictures of a deep bed some capillaries are bright and others beside them faint, and a line of them
fades along its course. A network does not say which: its flow is a diagnostic (12.12), and no
picture is made with it. So the flow weight of a piece is taken times a share that belongs to the
vessel. A capillary of bed 2 or 3 and a small venule of bed 3 have

    share = (s + (1 - s) x u^p) x (q + (1 - q) x v)
    u     = N(z),  z = sum of w g / sqrt(sum of w^2),  w = (1 - (d / r)^2)^2

and every other piece has 1. So has each of these whose lumen lies above the slab `deep` of the
preset (`scene.SLAB_OF_THE_SHARES`): the share is taken where the depth of the middle of a piece
and its radius together are no less than the depth at which that slab begins at the place of the
middle. A capillary that sinks into the slab has its share from there on, and the picture of the
slab above shows its fine vessels alike. A preset with an `uneven` and no slab of that name is
refused. The pair (s, p) is `capillaries` or `venules` of the record, r its `along_um`, q the first
number of its `patches`, and N the standard normal distribution function. The sums run over the
pieces of the line of a piece that lie within r of it, to either side: g is a standard normal
number of each, by its bed and by the cell of 1 um in which its middle lies, and d the distance
from middle to middle along the line. So z is a standard normal number again, and it changes slowly
along a line: those of two places go together by 0.69 where they lie half of r apart, by 0.20 at r
and not at all from twice r on. A line runs on from piece to piece of a strand. Where strands of a
bed meet, two of them are one line if they run on into each other, with 110 degrees or more between
them (180 is straight), the straightest pair first and each end in one pair at the most; the
direction in which a strand leaves its end is that to the place three pieces on. v changes smoothly
with the place: the corners of a square lattice in the frame of the network, the second number of
`patches` apart, have each a number from 0 to 1, and between them v is their cubic convolution,
held between 0 and 1.

All of these are hashes of the seed of the eye, of a stream (13.6) and of whole numbers that name
a place in the tissue, as those of the beds are (12.1). So the same capillaries of an eye are
bright in every scan of it, and two fields of an eye agree where they overlap. The numbers of the
whole network are asked, with its margin, and not those of the pieces of the field alone. A share
is of what a vessel shows: it is in the picture of its slab, in the copy that the vessel leaves
below, in the noise-free signal and in what the labels expect of it (13.7). The lumen, its looks,
the exact labels and the truth in depth know nothing of it. A network whose description has no
seed of an eye, a whole number from 0 up, is refused for a preset with an `uneven` or a `veil`
(13.5), because their numbers follow from it.

The speed of every piece is read whatever the description says of a solve. A network that was made
without a solve of its flow has no speed on any piece and says so in its description
(`flow["solved"]` is False): it is rendered with the full signal of every vessel, or with the share
of its own where the preset has an `uneven`. A network whose description says the same and whose
pieces were given their speeds, as those of a phantom of the bench are, gives of every piece what
its speed leaves. A note of the scene says that the flow was not solved, and how many pieces of the
scene have no speed.

**The pieces** (`scene.Pieces`). A scene has the pieces of the network that can reach its fine
grid, as arrays that cannot be written to: their ends in fine pixels, their depths, the radius of
the lumen and the radius that is drawn, speeds and weights (the flow weight, times the share of an
`uneven` where one is taken), the kind, bed, role, strand and tree segment that the network gives
each, and under `nodes` the numbers of the two nodes of each in the node table. No picture reads
the node numbers. The labels find whole vessels by them: two pieces meet where both have the number
of a node, and two nodes that lie at one place are two (13.7).

**Counts and notes.** `scene.counts` holds `segments_in_field` (the pieces that can reach the
fine grid, which lies over the field and eight A-scans beyond it on every side: more than the
pieces of the field alone, and fewer than those of a network with its margin),
`segments_too_thin`, `segments_outside_depth_axis`, `segments_over_15um` (the pieces that are
longer than 15 um in space, depth included: such a piece is drawn as any other, and a label
takes its slab from the depth cells at its middle, which a longer piece leaves along its
course; the networks of the capillary model have such pieces, 13.10),
`segments_without_speed`, `segments_with_speed_0` and the `lumen_fraction` of every
slab. `scene.notes` is text for whoever reads a record: a slab that is nearly empty, a flow that
is not solved, a layer without cells that was assumed, a network of the kind that
`legacy_network` makes.

**What a scene keeps.** The signal of every cell under a beam is the costly part of a scan, and
it is the same for every scan with the same beam. `Scene.cached(beam_um, name, make)` keeps what
was computed for the width of a beam, for at most two widths, of which the beam of the preset is
always one; another width takes the place of the one that was kept before it. `Scene.kept(name,
make)` keeps what depends on the scene alone. What is kept cannot be written to, no result may
depend on whether something was kept, and `Scene.without_cache()` gives the same scene keeping
nothing, for the test of that. `Scene.forget_beams()` lets go of everything that is kept for
beams, that of the preset among them, and of nothing that is kept for the scene alone: what is
asked for again is made again. It is for whoever takes many scans of a scene and knows that no
scan still to come has a beam of a width that is kept, as a data set does before each scan that
is out of focus, and for whoever finds that a scene keeps more for a beam than is to stand in
memory beside the next step. `Scene.cached_nbytes` says how many bytes are kept for beams at the
moment, for every width together and each array once. A data set decides by the size of the
cells that a scene would keep for a beam, once for a scene, and has a scene of more than a bound
let go of everything between the steps of every scan (13.8).

### 13.5 The acquisition (`acquire.py`, `compose.py`, `motion.py`)

`acquire(scene, seed, acquisition, slabs)` takes the cells of a scene through the chain and returns
a `Shot`. It takes every scan: the nominal scan of a device, `Acquisition()`, which has the motion
of its preset, and every scan that the randomiser draws (13.6). Each step is a public function that
another can take the place of, in `acquire.py` or in the two modules that it calls: `motion.py`
draws what the movement of the eye leaves in a scan, as plain arrays and without a picture, and
`compose.py` holds what a scan lays beside the flow of a slab and the rule by which a slab is
composed. `acquire` is the door: it checks the scene, the seed, the settings, the slabs and the
preset, and the steps behind it trust their caller (what they refuse by themselves is at the end of
this section). `check_scan(preset, seed, acquisition, slabs)` is the same door without a scene: it
raises what `acquire` would raise for the preset and for the settings of a scan, and computes for
that only what a scan computes before it reads a cell, the unit V, the plan of the motion of every
volume and the strips, in milliseconds and without a picture. The milliseconds are those of the
presets: with a speckle that is correlated in depth (`speckle_depth_um` above 0, which no
preset has) the unit V is a mean over 200,000 columns, computed for the speckle setting of every
drawn scan, at about 0.6 to 0.7 s a scan (13.11). Whoever makes many scans asks it of
each before the first is taken, as the data set command does (13.8). The steps follow in the order
in which a scan passes through them.

**The motion of a scan** (`motion.plan`, `strips`, `shifts`, `reach_px`). A device follows the
eye while it scans and scans a line again that a movement has spoilt, and something is left all
the same. It is drawn first, before a cell is read, by the numbers of the record `Motion` of the
preset and two settings of the scan: `motion`, a factor that is 1 in the nominal scan, and
`blinks`.

- *Events.* A volume has a Poisson number of events with the mean `event_rate` x `motion`. An
  event begins on a B-scan that is at least two B-scans from either end of the volume. The eye
  is displaced there by a step, along x and along y each a uniform number between plus and minus
  `offset_um` x `motion`, and stays so for a whole number of B-scans from `hold_lines`; steps
  that are held on the same B-scan add. In the share `bright_share` of the events the first
  B-scan is a bright line, with a strength from `bright_strength`: the movement fell between its
  repeats. In the share `dark_share` it is a dark line, with a gain from `dark_gain`: it lost
  signal. The others have no line. A line covers one B-scan, and two in one event of six.
- *Raises.* Every B-scan is raised a little with the probability `raise_share` x `motion`, by an
  exponential number of the mean `raise_mean`: a bright line that is too faint to be seen as
  one.
- *The drift.* The eye never lies still. For a preset with `drift_um` above 0 every B-scan of a
  volume lies a little aside of the one before it, along x and along y, all through the scan.
  With z a standard normal number for every B-scan and axis,

      g[i] = z[i], or with drift_even above 0 the mean of z under a Gaussian of that many B-scans,
             which goes round the ends of the volume, over the root mean square of these means
      d[0] = 0
      d[i] = (1 - drift_back) x d[i - 1] + drift_um x motion x g[i]
      the drift of B-scan i is d[i] less the mean of d over the volume

  So `drift_um` is the step from one B-scan to the next in the plan, root mean square along an
  axis, whether the steps are evened or not; evened steps that follow each other are alike.
  `drift_back` is the share of a displacement that is taken back at every B-scan, as a tracker
  does. The mean is taken away because a drift moves no volume as a whole. The drift is added to
  what the events displace, and it leaves no line. In a scan with a drift nearly every B-scan is
  displaced. The step that the A-scans read is longer than that of the plan, because a shift is
  a whole number of fine pixels: from a step of 0.4 fine pixels on it is sqrt(`drift_um`^2 + p^2
  / 6), p the size of a fine pixel, within 1 % up to two fine pixels, and below 0.4 it is less
  than that and falls to 0 with the step. Over the plans of 40 seeds with a drift of 2.0 um and a
  fine pixel of 2.5 um it is 2.25 um where the plan has 2.00 um, and a smaller `motion` does not
  scale it down in its ratio: 1.42 um at 0.5, where the plan has 1.00 um, and 1.00 um at 0.25,
  where it has 0.50 um. A quarter of the drawn scans of `plex_3mm_export` have a `motion` below
  0.29, and a quarter of those of `plex_3mm_matched`, whose shape is 3 (13.6), one below 0.58.
- *The seams.* For a preset with `seam_rate` above 0 the eye makes a step of its own at a few
  B-scans of a volume. A seam begins at a B-scan with the probability `seam_rate` x `motion` over
  the number of B-scans, and the B-scan after such a one has a step as well with the probability
  `seam_again`. With z a standard normal number for every B-scan and axis, and `seam_um` a number
  for each axis,

      s[i] = seam_um x motion x z[i] at a B-scan with such a step, and 0 at every other
      d[0] = 0
      d[i] = (1 - drift_back) x d[i - 1] + s[i]
      the seams lay B-scan i aside by d[i] less the mean of d over the volume

  So the B-scans after a seam keep its step, but for the share `drift_back` that is taken back at
  each of them, where an event lets go of its step after its hold. A step at the first B-scan would
  move the volume as a whole, and there is none. The seams are added to what the events and the
  drift displace, and they leave no line: a vessel that runs across the B-scans jumps aside at one,
  and one that runs along them is moved as a whole.
- *Blinks.* The first volume of a scan has `blinks` bands of B-scans without signal, each a
  whole number of B-scans from `blink_lines` long. The second volume has none.
- *Strips.* A device that merges two volumes lays them over each other, and where that fails a
  run of lines of the merged picture is displaced in both volumes alike. Along the rows and
  along the columns a picture has a Poisson number of such strips with the mean `strip_rate` x
  `motion` of that axis, each with a step and a hold as an event has them and without a line.

The plan of a volume (`motion.Plan`) holds, for every B-scan, its displacement in um, the
strength of its bright line, the gain of its dark line, its raise and whether a blink took it,
with the events and the blinks as they were drawn. Each part has a generator of its own, and
every number of an event is drawn whether it is used or not, so the scan of a seed is one scan
at every `motion`: the events of a smaller setting are the first events of a larger one, on the
same B-scans, with steps that are smaller by the ratio of the two, and the drift of a smaller
setting is that of a larger one, smaller by the same ratio in the plan and by less in what the
A-scans read. The seams of a smaller setting are among those of a larger one, at the same B-scans
and with steps that are smaller by that ratio. The events, the raises and the blinks of a seed are
the same with a drift and seams and without, and its drift the same with seams and without.

**One convention for a displacement.** A step, an offset and a strip are displacements (dx, dy)
in um in the frame of the eye: x towards the right of a picture, y towards its top. The A-scan
in row i and column j of a volume is displaced by the sum of the offset of its B-scan (B-scan i
of the first volume, whose B-scans are the rows of a picture; B-scan j of the second, whose
B-scans are its columns), of the strip of row i and of the strip of column j. Each of the two
numbers of the sum is divided by the size of a fine pixel, rounded to a whole number and limited
to the reach of the scan. With (sx, sy) that shift,

    an A-scan whose own place on the fine grid is row r and column c reads every map
    of the fine grid at column c + sx and row r - sy

so a positive dy reads towards the top of the picture, which is a smaller row. `motion.shifts`
gives the shift of every A-scan of a volume as one array of whole numbers, and whatever reads a
map through a displacement (the sampling, the weight of a tail, the labels) takes that array and
nothing else of a plan. The picture then shows, at the place of the A-scan, what the eye has sx
fine pixels to the right of it and sy above it.

**The reach** (`motion.reach_px`). The fine grid of a scene ends eight A-scans beyond the field,
and beyond it a beam finds nothing. A displaced A-scan must still have all of its beam on the
grid, so the shift along an axis is limited to the 32 fine pixels beside the field less the fine
pixels over which the beam of the scan is laid, and to 24 at the most. In focus that is 24 fine
pixels, six A-scans, on the six presets with a beam of 8.6 um, which is 56 to 113 um, where one
step of the nominal scan is 30 um at the most along an axis. A scan that is out of focus has a
wider beam and a shorter reach: 17, 21, 16, 23, 17 and 19 fine pixels for these six at a defocus
of 20 um. `plex_3mm_matched` and `plex_3mm_export` have a beam of their own each, and their reach
follows from it by the same rule. How far the beam is laid is asked of the step that lays it and
not computed a second time. Where the reach cuts a shift, the A-scan reads nearer to its place
than the plan asked: the record of the shot counts such A-scans, in every volume (`limited`), and
its maps hold where each A-scan did read. In the nominal scans of the seeds 1 to 12 of a phantom
no shift was cut on `angiovue_3mm` or on `plex_3mm`.

**The beam and the overlap law** (`beam_um`, `beam_sigmas_px`, `cell_under_beam`). In every
depth cell that holds lumen a Gaussian beam is laid over the fine grid, with nothing beyond the
grid:

    sigma  = hypot(beam_fwhm_um, defocus_um) / 2.3548 / fine pixel        fine pixels
    along the fast axis of the volume: hypot(sigma, scan_duty x 4 / sqrt(12))
    o = G(cover / 255),  m = G(moving / 255),  l = G(cover / 255 x looks / 100)
    s = m / (B (1 - o) + o)                                               0 where o is 0

o is the share of the beam that lies over lumen in the cell, m the same weighted by flow, and s
the signal of the cell relative to free flow, with the overlap constant B = `overlap_b` of the
preset: where every vessel has its full flow this is the law that Su et al. (2016) fitted to
channels of a microfluidic chip. B is the light that static tissue scatters, relative to blood.
Along the fast axis the beam travels `scan_duty` pitches during an A-scan: a box of that length,
in whose place a Gaussian of the same variance is taken. **Nothing in this step depends on
depth**: a lumen is not diluted by an axial gate, and no layer has a reflectance. Under its axis
a long straight vessel of 6.5 um reads 0.84 of free flow with a beam of 8.6 um that does not
travel and B = 0.32, and a channel of 64 um reads 1.

The beam is 8.6 um wide at half maximum on six of the presets, the bench beam of an AngioVue in Su
et al. 2016; the beams of the other two devices are not published. Its sigma is 3.65 um, and along
the fast axis, with the travel, 4.3 to 4.4 um on the 3 mm presets and 4.7 to 5.9 um on the 6 mm
presets. The two last, `plex_3mm_matched` and `plex_3mm_export`, have a beam of their own each,
which was found with their other numbers (13.3). `overlap_b(pitch_um)` is the line through the
three values of that study: 0.32 up to a sampling step of 11.5 um, 0.027 more for every um beyond,
and never above 0.63.

**Sampling** (`cells_at_a_scans`). An A-scan reads each of the three maps at its centre, as the
mean of four fine pixels (13.4), and an A-scan with a shift reads them at the place to which it
is displaced. That gives for every cell the signal S, the lumen share O and the looks Phi =
(sampled l) / (sampled o) of the lumen under the beam, in the geometry that the volume acquired.
Volume 0 has its fast axis along x, and its B-scans are the rows of a picture; volume 1, on the
devices that merge two volumes, has its fast axis along y. The scene keeps these arrays for the
scan without a displacement and the width of the beam. For the A-scans that are displaced the
maps are laid under the beam again, in the parts of the fine grid that those A-scans read and
nowhere else, and the arrays are to the bit those of the whole grid read through the shifts. A
volume of which more than half of the A-scans are displaced (`mostly_displaced`), as nearly
every volume with a drift is, reads the whole fine grid under the beam once, each A-scan at its
place, and the scene is not asked to keep the scan without a displacement, of which next to
nothing would be read. A volume with displaced A-scans so reads its cells from a copy and not
from what the scene keeps, and an acquisition lets go of that copy before it reads the next
volume. What is displaced is the place at which the cells are read: **the bounds of the slabs
and of the noise zones are those of the A-scan where it stands in the picture**, as the software
of a device finds the layers in the B-scan as it was taken.

**The gaps of thin vessels** (`with_gaps`, `share_in_gaps`), for a preset that has `gaps`. A
look shows flow where red cells pass. A thin vessel has few looks, and at some places no red
cell passed in any of them: there it shows no flow. How large a share of all places that is
follows from the looks of blood about a place. With b = O x Phi of a cell, and n the sum of b
over the cell, the two cells above it and the two below, in that A-scan of the 3 x 3 about the
place that has the most of them,

    p    = the smaller of exp(-(n / looks)^power) and 0.95
    gap  = clip((f - N^-1(1 - p)) / soft + 0.5, 0, 1)
    S  <-  S x (1 - (1 - left) x gap)

N^-1 is the quantile function of the normal law, and f one random field of the volume, for every
cell alike: standard normal numbers over the A-scans under a Gaussian of `width_px` that goes
round the edges, divided by their standard deviation, from the stream `gaps` (13.6). A wide
vessel has many looks and so no gap, and a vessel keeps the share `left` of its signal in the
middle of one. The gaps are laid on the cells before anything is projected: the slab that holds
a vessel, the copy that the vessel leaves in the slabs below and the noise-free map have them at
the same places. The lumen and its looks stay, and with them what a vessel hides below it. For a
displaced A-scan the 3 x 3 A-scans are those beside it in the picture, each with what it read.
The gaps are a number of the preset and no setting of a scan: `QUIET` has them too.

**The looks that an A-scan sees** (`looks_seen`). Counted from the top, an A-scan sees the first
`looks_max` looks of blood, each lumen by the share of the beam that it fills, and nothing
deeper in blood: neither the lower part of a wide lumen nor a vessel under it. With b = O x Phi
the looks of blood in cell k and `above` their sum over the cells above it,

    n[k] = Phi[k] x clip((looks_max - above[k]) / b[k], 0, 1)        0 where b[k] is 0

This limit is the only shadow that blood casts in the chain. Without a limit (`looks_max`
infinite) every look is seen, and such a preset has no unit V (see below).

**Speckle** (`speckle_normals`, `largest_look`). In every cell the signal is multiplied by the
largest of the n looks that are seen there, each a number of mean 1 and coefficient of variation
c = `speckle_cv` x the speckle setting of the scan, by the law of one look of the preset. Under
the law that every preset but `plex_3mm_export` holds, a look is a log-normal number:

    xi = exp(sd q - sd^2 / 2),    q = N^-1(N(z)^(1 / n)),    sd^2 = ln(1 + c^2)

N is the standard normal distribution function; N(z)^(1 / n) is the place of the largest of n
numbers, for whole and for fractional n, and one look gives q = z. Under the other law a look is the
mean of `speckle_pairs` independent Weibull variates, each with the coefficient of variation c x
sqrt(`speckle_pairs`), so that their mean has c, and xi is the quantile of that mean at the same
place N(z)^(1 / n): a closed form for one variate, and for two or three the inverse of a table of
1,048,576 or 2,097,152 values that needs no random number. z is a standard normal number for every
A-scan: independent between volumes; along the fast axis of the volume a stationary series z[m] =
rho z[m - 1] + sqrt(1 - rho^2) e[m] with z[0] = e[0] and rho = `speckle_corr`; independent along the
slow axis but for a preset with a `speckle_across` (below). In such a series two A-scans m apart are
alike by rho^m. That is the `speckle_rule` "chain", which every preset holds but `plex_3mm_matched`
and `plex_3mm_export`. By the rule "beam" they are alike by rho^(m^2), as the spots of a Gaussian
beam overlap: next neighbours as much, and those farther apart far less. Every z is then a weighted
mean of independent numbers about it, with the weights whose spectrum is the root of that of
rho^(m^2), left out from where they are below a ten-thousandth of the greatest; rho is 0.9999 at the
most. With the form `speckle_across` above 0 the z of B-scans m apart are alike by that number to
the power m^2, under either rule of a row: they are the weighted mean, with the weights of the rule
"beam" for that number, of the series of the B-scans about each, of which as many lie beyond both
ends of the volume as the weights reach. The law of z at one A-scan and its likeness along the fast
axis stay. Between cells z is independent unless the preset gives the speckle a correlation in depth
(`speckle_depth_um`, 0 on every one): the numbers of a cell are then a Gaussian mean, of that full
width at half maximum, of the series of the cells about it, by their absolute numbers, divided so
that they are standard normal again. Every cell of every volume has a generator of its own,
`generator(seed, "speckle", volume, k + 1000)` (13.6), so the speckle of a cell does not depend on
what else a scene holds: a vessel added far below changes no picture above it.

With the form `speckle_below`, a number q (`plex_3mm_matched` and `plex_3mm_export` have it,
13.3), c is q times as large in every slab that does not begin at the inner surface
(`presets.speckle_of_slab`). The normal numbers z are the same for all slabs. What a scan shows of
the vessels above a slab, by which the removal of projections takes and leaves something in it
(below), it shows with the speckle of the slab above; the tail of these vessels has the speckle of
the slab in which it lies. The largest of many looks is larger with a larger c, so the flow of
such a slab and the tail in it are multiplied by the unit V with the c of the preset over the one
with its own: a wide vessel reads one V in every slab. A q with which no look can be drawn, under
the other law of a look, is refused by its name before a scan is taken.

With the form `speckle_even`, a level l and a least share s, the speckle evens out over a wide
vessel (`acquire.evened`), once a volume is projected (next). Let S be the largest signal without
speckle that a slab has at an A-scan, 1 for free flow, and F its flow, S times what the speckle
made of it. Where S > l

    F  <-  w F + (1 - w) S x Gauss(F) / Gauss(S),    w = max((1 - S) / (1 - l), s),

with a Gaussian of 1.5 A-scans, and every other place stays as it is. So the vessel keeps its
brightness and its profile, and of its grain the share w. It is done for the flow of a slab, for
its tail and for what a scan shows of the vessels above it. In a wide vessel the blood changes the
light so much between two looks that the signal is near its most in every one of them, while in a
capillary it is far from it: that is the thought behind the rule, and no measurement of it.

**Projection** (`project`). The flow of a slab at an A-scan is the largest speckled signal over
the cells of the slab that the A-scan sees, F = max of S xi, and its noise-free signal the
largest S over the same cells. So a lumen reads, on average, the expected largest of its looks
times its noise-free signal: `looks_gain(c, n, law, pairs)`, which under the log-normal law at c
= 0.45, the speckle of `angiovue_6mm_hd`, is 1.24 for 2 looks, 1.29 for 2.3, 1.74 for 8 and 1.89
for 12. That, not the overlap law, sets a capillary against a wide vessel. A vessel with
`looks_max` looks or more reads `plateau_gain(preset, speckle)` times the signal of free flow,
and that is **the unit V** of the picture: the level in which a preset gives black, white and
noise. Where the speckle of the cells is independent it is `looks_gain` at `looks_max` looks.
Looks that are correlated from cell to cell give a projection fewer independent values, and
their largest is lower: for a preset with `speckle_depth_um` above 0 the unit is the mean
plateau of a reference lumen of 60 um over 200,000 columns, drawn once from a stream of its own
(`plateau`, under the seed 0), so that it is one number for every scan. The unit follows the
speckle setting of the scan, so that the setting changes the grain of a picture and not the
brightness of its wide vessels. The tests hold that: along its axis a level vessel of 40, 60 or
100 um reads 1 V within 0.02 in the mean of four scans, whatever its place in the raster of
cells, and the mean along a capillary of 6.5 um is 0.44 to 0.48 V at twenty depths a quarter of
a um apart, the greatest less than 1.06 times the least. No call of `looks_gain` or
`largest_look` in the package leaves the law of a look or its pairs to a default, which a test
reads the sources for: a default would give the log-normal law to a preset that holds the other.
No gap of a thin vessel enters the unit V: it is of a wide vessel under free flow.

**Tails** (`project` with `above`, `compose.tail_weights`). A vessel leaves a copy of itself in
every slab below it. The tail of a slab that does not begin at the inner surface is a second
projection of the cells above its top that an A-scan sees, with a speckle of its own from the
stream `tail`, times the weight of the tail and the `tails` setting of the scan:

    T = weight x tails x (largest S xi' over the seen cells above the top of the slab)

So the copy of a vessel is that share of a picture value which the vessel could have had, with a
grain of its own, and it is as wide and as beaded as the vessel. The cells above the top are all
of them: where tissue lies between two slabs, a vessel in it is in the picture of neither, and its
copy is in the deeper one. The weight is `tail_weight` of the preset (13.3), one number for every
vessel. With the form `tail_by_calibre_um` above 0 (`plex_3mm_matched` and `plex_3mm_export` have
it) the weight rises with the calibre d of the widest vessel that has lumen above the slab under
the A-scan,

    tail_weight x (1 - exp(-d / tail_by_calibre_um)) / (1 - exp(-35 / tail_by_calibre_um))

which is `tail_weight` at 35 um, less under a thinner vessel and more under a wider one; a
volume reads that calibre through its shifts. A slab from the inner surface has no vessel above
it and no tail.

**Reflectance** (`compose.reflectance`, `flow_factor`, `noise_gain`). The logarithm (base 10) of
the reflectance at every A-scan, relative to the median scan, is the `signal` of the scan, less
a `vignette` that grows towards the corners of the field, less a `tilt` that grows from one edge
to the other in the direction `tilt_angle`, less the shadows of its `floaters`. With u and v the
place of an A-scan in the field, each from -1 to 1:

    Lr = signal - vignette x ((u^2 + v^2) / 2)^2 - tilt x clip((u cos a + v sin a + 1) / 2, 0, 1)
         - the deepest shadow of a floater at the place

A floater is an ellipse with a Gaussian profile, whose place, length (0.1 to 0.6 of half the
field), width (0.04 to 0.2), direction and depth (0.15 to 0.7 decades) are six uniform numbers
from a generator of their own; a scan with one floater more has the floaters that it had. The
reflectance acts twice:

    on flow and tails:  clip((Lr + 1) / 0.5, 0, 1) x 10^(flow_coupling x (Lr - signal))
    on static noise:    max(0.55, 1 + 2.164 Lr)

The flow is whole down to half a decade below the median scan and is lost at one decade below
it, where a device masks its signal. On a device whose flow signal follows the reflectance
(`flow_coupling` 1, the PLEX Elite presets) it follows the reflectance of the place, but not the
level of the scan as a whole, which the display of such a device evens out; on the others (0) it
follows nothing above the mask. The static noise falls with the logarithm of the reflectance
along a straight line, as Gao et al. (2016) found the background of an avascular zone to do; the
slope of 2.164 a decade and the floor at 0.55 of the noise are the numbers of the code, which
its bench holds against the levels that the paper gives ([validation.md](validation.md), section
7.3). So a scan of low signal strength has less noise and, while it stays above the mask, all of
its flow: it does not lose capillaries as real scans of low signal strength do (13.10).

**Dark lines and blinks.** In every volume the flow and the tail of a B-scan are multiplied by
the gain of its dark line, and are nothing in a B-scan that a blink took.

**Merging and smoothing** (`merged`). The volumes of a device that scans twice are merged by
their mean, and a Gaussian of `smooth_px` pixels, which repeats the value at the edge, stands
for all blur beyond the beam: the optics of a living eye, registration and merging, the
interpolation of an export. With the form `smooth_across` its sigma across the rows of the picture
is `smooth_px` times that number, and along the rows `smooth_px` as without it; every map that is
merged is smoothed so. So a line, a displaced B-scan or the band of a blink of one of two
volumes lies at half weight over what the other volume has there: on such a device a displaced
B-scan shows as a ghost, and a strip, which displaces both volumes alike, as a break at each of
its ends. A drift lays every B-scan of either volume aside, along rows in the one and along
columns in the other: such a device shows the mean of the two, and about half of the wander of
its lines.

**How sharply a scan shows its vessels** (`share_spread`, `spread_out`), for a preset that has a
`sharpness`. Of the flow F of a slab, merged and smoothed, a share w lies spread over the places
about it:

    w = share + motion x (a + b + c), held between 0 and 0.8
    F  <-  (1 - w) F + w Gauss(F)

The Gaussian has the first sigma of `blur_um` in a slab from which nothing is removed and the second
in one from which the device removes projections. w is one map for all slabs of a scan, and `motion`
the setting of the scan. a and b are one number for every row of the picture, a one that changes
slowly from row to row (`slow_rows`) and b one that changes quickly (`quick_rows`), and c has one
for every A-scan (`places`). Each is given by its standard deviation and by a length in um: it is
made of standard normal numbers of the stream `sharpness` (13.6) under a Gaussian of that length,
brought to the standard deviation over all that could be drawn. So where w is large the fine vessels
of all slabs are faint and wide and the ground between them is grey. The noise-free signal is spread
by the same map. The static noise, the tails and the greys of a slab are not, nor is what the
removal of projections goes by of the vessels above it. In a scan whose `motion` is 0 the share is
the same everywhere. The record of the shot has w at every A-scan (`share_spread`), and the labels
go by it (13.7).

**Static noise** (`compose.zone_fields`, `static_noise`). Tissue that does not move gives a signal
as well. A preset has two depth zones, an inner and an outer one: its superficial slab and its
deep slab. Each has one random field for a scan, which every slab shares: standard normal numbers,
correlated along the rows and along the columns of the picture with the two lengths of the zone
(0.3 to 0.85 pixels on the first six presets), as the share u of a normal distribution that lies
below each. At an A-scan a zone is the largest of K values of its family, K = `cells_min` +
`cells_per_um` x the thickness of the zone there. A slab takes of a zone the share psi of its
thickness that lies in the slab:

    x      the quantile of the family at u^(1 / (psi K)); nothing where psi K is 0
    noise  (offset + scale x) x V x noise gain of the reflectance x background, not below 0

and shows the largest noise of its zones. The family says how the upper tail of one value falls: as
that of the Laplace law (`angiovue_6mm_hd`) or of the normal law (PLEX Elite); the family of the
three presets under the notice stands with their numbers (13.3). So the slab of both complexes shows
the noise of the two single slabs where each is the larger, a slab that holds a part of a zone shows
a weaker form of the same field, and a thicker retina has more noise in a zone whose K grows with
its thickness. Tissue that is in no zone has no noise. The two zones of a preset meet as its two
slabs do; where the numbers of a preset are replaced so that tissue lies between the zones, it
brings none to a slab that shows it, and where they overlap either slab shows of the zone of the
other the share that it holds.
Thicknesses are counted from the inner surface down: where the rule of a zone or of a slab puts a
bound above that surface, as the rule of the deep slab of an AngioVue does in the foveal pit, the
part above it is no tissue. Where a zone has no thickness, as the inner zone of an AngioVue has none
in the pit, no share of it can be measured, and the rules of the preset decide: all of the zone,
which is its `cells_min`, goes to a slab whose rule holds the rule of the zone, and nothing of it to
any other slab. A rule holds another when the slab begins at the upper bound of the zone or further
in and ends at its lower bound or further out: two bounds at one surface are compared by their
offsets, two at different surfaces by the order in which a retina has the surfaces, and never by
their depths, which the inner surface makes equal there. So over a pit the superficial slab and the
slab of both complexes show the noise of the inner zone, and the deep slab, which begins where that
zone ends or below it, shows the noise of the outer zone alone, as the chain did on whose deep
pictures the numbers of the outer zone were set. One pair of surfaces has no order that every retina
has: a border of the layers and a surface of the Zeiss rule. There the depths of the two bounds at
the place decide. (Taken by depths, the deep slab of a pit would show the larger of the two
zones. On a stand-in network with a pit, in a field of 3 mm, one A-scan in a hundred has no inner
tissue, and at one in seven of those the deep slab would then differ, with a mean of 0.09 to 0.10 V
in the place of 0.05 V.) With the form `scale_per_um` of a zone above 0 (no preset has it; 0 is one
scale at every thickness) its scale grows
with the tissue of the zone that the slab holds, t um of it: `scale` x (1 + `scale_per_um` x t). So
where that zone is thin, or a slab holds little of it, the slab has less noise. The published
pictures behind `plex_3mm_matched` go the other way in their dark middle (13.3), and with the form
`thin_power` p above 0 all of the noise of a zone, `offset` and `scale` alike, is multiplied by
(100 um / t)^p, t held at 10 um and more: a slab that holds less of the zone then shows more noise.
Two more forms change the field of a zone and not the law at one place. With `clusters` of a share c
over a length s, and `rows` of a share d, the normal numbers of the zone are

    z = sqrt(1 - c - d) z0 + sqrt(c) z1 + sqrt(d) z2 of the row

with z0 the numbers above, z1 others under a Gaussian of s, brought to the spread 1 as well, and z2
one number for every row. (The spread of z1 is taken over the field, so the law at one place holds
as long as s is small beside the field, a tenth of its side or less.)
With `strokes_px` of the sigmas p and q, in A-scans, z is then drawn out into short strokes: it
becomes at every A-scan the largest, over twelve directions, of its means under a Gaussian of the
sigma p along the direction and q across it, less the mean of these numbers and over their spread.
The largest of twelve means so much alike is nearly a normal number again: with the sigmas of
`plex_3mm_matched` 97.4 % of them lie below 1.96, where the normal law has 97.5 %. And with a `skew` k
of a zone of the normal family the value x that a zone has at a place becomes

    (exp(k x) - exp(k^2 / 2)) / sqrt(exp(2 k^2) - exp(k^2))

which keeps the mean 0 and the spread 1 where a zone is one value, and gives few bright grains above
many faint ones.
A B-scan that a blink took has no noise. Given a number in the place of each field, `static_noise`
is the level below which the noise of a place stays in that share of all scans, which is what the
labels ask for (13.7).

**Composition and removal** (`compose.composed`). With F the flow of a slab, T its tail and N
its noise, F and T merged and smoothed, and g the flow gain of the slab:

    a slab from the inner surface           max(g F, N)
    a slab below it                         max(g F, T, N)
    where the device removes projections    max(g K, residue x T, N)
                                            K = F where F > residue x T, and 0 elsewhere

The largest of the three stands; nothing adds. The gain of a slab is a factor on its own flow
and on nothing else. The removal of projections keeps the flow of the slab where it stands out
from what is left of the tail, `removal_residue` of it, and takes it away elsewhere: a deep
capillary under a wide superficial vessel is lost where its own signal is the weaker. Three
masks say where a tail acted: `replica` where the tail stands above flow and noise before the
removal, `replica_left` where what is left of it still does afterwards, and `removed_flow` where
the removal took flow of the slab itself away, all of it, that stood above the noise and above
0.2 V.

**What a slab loses to the removal** (`compose.lost_to_removal`). With the form `removal_loss`
above 0 (`plex_3mm_matched` and `plex_3mm_export` have it, by their numbers in 13.3) a slab from
which the device removes projections, and which has a tail in the scan, loses a share of its own
flow before it is composed. At every A-scan the flow is multiplied by

    1 - removal_loss x min(a, 1)        with a = A / V

and the composition goes on as it stands above: what is left of the flow is kept where it stands out
from what is left of the tail, and the slab shows the largest of the three. A is what the scan shows
of the vessels above the slab, the largest S xi over the seen cells above its top. It is a
projection of its own and has the speckle that these cells have in their own picture (the stream
`speckle`), not that of the tail. Where the deep slab begins at the place at which the superficial
one ends, as in every preset, A is the flow of the superficial picture, A-scan by A-scan; where the
params of a run leave tissue between the two, the vessels of that tissue are in A as well, and dim
the deep slab though neither picture shows them. A is under the reflectance and the dark lines of
its volume, and merged and smoothed as a flow is. So the vessels of a deep picture are dimmer where
the picture above it is bright, by the whole share where that shows one V or more, and in proportion
under a dimmer vessel; and a vessel whose lumen begins above the top of the slab dims the part of
itself that lies below. The tail loses nothing, nor does a slab from the inner surface, the picture
before the removal (`raw`) or the noise-free signal (`clean`); the static noise has a rule of its
own (below). The `tails` of a scan weaken its copies and not the loss, but in a scan whose tails are
off there is nothing to remove, and no slab loses anything. A loss in part is in none of the three
masks. `replica` is of the slab before the removal, which has lost nothing; `replica_left` is where
what is left of a tail stands above what is left of the flow and above the noise; and `removed_flow`
is where nothing of the flow was kept, by what the flow was before the removal. The record of a shot
has the share that was lost at every A-scan (`lost_to_removal`).

Two forms change how the loss goes with what lies above. With a `removal_power` p it is

    removal_loss x min(a, 1)^p

so that with a p above 1 a dim vessel above takes less than its proportion, while one that shows V
or more takes the whole share whatever p is. With a `removal_reach_um` s, a is not A / V at
the A-scan but its mean under a Gaussian of the sigma s that repeats the value at the edge
(`compose.above_about`), here and in what the removal does to the noise (below). The loss then goes
by the vessels above and not by the grain with which the scan shows them, and it reaches a little
beside them. The copy and the haze (below) go by A as it is.

**What comes back of the lost flow** (`compose.back_from_removal`). With the form `removal_even`, a
share e and a reach s, a part of what such a slab loses comes back as a soft grey. Once the slab is
composed,

    e x g x l x G

is added to it at every A-scan, before the copy of a vessel above (below) and before the bright
lines. l is the share of its flow that the slab loses there, G the mean of its own flow, before any
loss, under a Gaussian of the sigma s that repeats the value at the edge, and g the flow gain of the
slab. So the slab loses its lines under a wide vessel above and keeps a part of its brightness, and
where it shows no flow of its own nothing comes back. The grey is no flow and no noise: nothing is
taken from it, it is in none of the three masks, and the picture before the removal and the
noise-free signal have none. The record of a shot has it at every A-scan, in V and before the
display gain of the scan (`back_from_removal`).

**What the removal does to the noise** (`compose.noise_after_removal`). With the form
`removal_noise`, a level g and a share r (`plex_3mm_matched` and `plex_3mm_export` have it, 13.3),
the static noise N of such a slab is, before the slab is composed,

    max(N x (1 + r x min(a, 1)) - V x g x min(a, 1), 0)

with the a of the loss, also where a `removal_reach_um` evens it. So less noise is left under a
vessel above, and what is left is the rougher: a device that takes from the deep slab what it
expects of the vessel above takes a level, and leaves what stands out of it. Without the form the
ground under a wide vessel has the grain that it has elsewhere. What a flow or a tail stood above
before the removal, for the masks and for `raw`, is the whole noise.

With the form `removal_noise_near`, a level m above 0 and a reach s, min(a, 1) is multiplied at both
places of that line by (`compose.share_of_own_flow`)

    min(G / (V x m), 1)

G being the flow of the slab, before any loss, under a Gaussian of the sigma s. So where a slab
shows little flow of its own, as in the dark middle of a deep slab, the removal does less to its
noise, and where it shows none its noise stays as it is.

**A noise that goes with the flow about it** (`compose.rise_beside_flow`). With the form
`noise_beside_flow`, a number b per V and a reach s (`plex_3mm_matched` alone has it, 13.3), what
stands of the noise of such a slab is multiplied by

    1 + b x G / V

with G the mean of the slab's own flow about the A-scan, under a Gaussian of the sigma s that repeats
the value at the edge; the flow is the merged and smoothed one before any loss. Between the
capillaries of a deep slab, where the removal has taken a level from the noise nearly everywhere, the
ground so has a grain again, and the dark middle, where no blood flows, stays as it is.

**What the removal leaves grey** (`compose.grey_of_removal`). With the form `removal_grey` above 0
(`plex_3mm_export` alone has it, 13.3) such a slab has a faint copy of the vessels above it. Once
the slab is composed,

    V x removal_grey x a

is added to it at every A-scan. Where the weight of a tail goes by the calibre of the vessel above
(`tail_by_calibre_um` above 0), a is first multiplied by that weight over `tail_weight`, volume by
volume: the copy of a capillary is then fainter than that of a wide vessel by more than the
capillary is dimmer, and next to nothing of the superficial capillaries stands in the dark middle
of the deep picture. The copy is not held where a is above 1, so that it has the grain with which
the scan shows the vessel above, and is no flat band. It lies under the vessels of the slab and
between them alike, so that the gaps between them are no longer dark there. It is no flow and no
noise: it loses nothing, has no gain and is in none of the three masks. The bright lines below act
on the sum. The picture before the removal and the noise-free signal have none, nor has a slab
from the inner surface or any slab of a scan whose tails are off. The record of a shot has it at
every A-scan, in V and before the display gain of the scan (`grey_of_removal`).

With the form `removal_near`, a level m above 0 and a reach s, the copy, and the haze of the next
paragraph as well, is multiplied by (`compose.share_of_own_flow`)

    min(G / (V x m), 1)

G being the flow of the slab, before any loss, under a Gaussian of the sigma s. The vessels of the
superficial slab reach farther into the avascular zone than those of the deep one, and the
published deep pictures show no copy of them in their dark middle: there the slab has no flow of
its own, and nothing of either is left.

**The haze about the vessels above** (`compose.haze_of_removal`). With the form `removal_haze`, a
level g and a reach s (`plex_3mm_matched` alone has it, 13.3), such a slab has a soft grey as well,

    V x g x the mean of min(a, 1) under a Gaussian of the sigma s

with the a of the loss, the value at the edge repeated, times the share that a `removal_near`
leaves of the copy. It lies beside a vessel above as under it, and fills the ground between the
capillaries of the slab where the picture above is bright. Where what lies above is wide it is
flat, a band of grey. It is laid on when the display has taken its backgrounds, as the next two
greys are, in the picture alone and in no map of a shot.

**The grey about the feet of rising venules** (`compose.grey_at_feet`). With the form `foot_grey`,
a level g and a reach s (`plex_3mm_matched` alone has it, 13.3), a slab from which the device
removes projections has a soft grey where the venules that drain a bed rise from it:

    V x g x sum over the feet of exp(-d^2 / (2 s^2))

with d the distance in the plane from a foot to the place that the A-scan reads. The feet of a slab
are the lower ends of the venules between the beds that lie within its bounds (`Slab.feet` of the
scene): those of venules that drain the intermediate bed alone among them, and those beside the
field, as far as the network holds them. (A network of the package has a margin of 0.4 mm, more than
four reaches of the preset; one with a margin of a reach has less grey along its border.) The grey
is under the reflectance and the dark lines as a flow is, and is merged and smoothed as one, but it
is laid on when the display has taken its backgrounds (below), which would take most of it away
again. So the gaps between the capillaries are brighter about such a place and as rough as the noise
is. It stands for the haze that published pictures show where their deep capillaries gather, and
says nothing of its cause. It is in the picture alone, and in no map of a shot.

**The faint grey ground in patches** (`compose.grey_in_patches`, `grain_of_scan`). With the record
`veil` (`plex_3mm_matched` alone has one, 13.3) a slab from which the device removes projections
has a faint grey in patches, under its vessels and between them alike:

    V x level x c x h x max(1 + grain x n, 0)
    c = max(v - begins, 0) / (1 - begins)
    h = clip(2 m / lumen - 1, 0, 1)

v is a number of the tissue that changes smoothly with the place, made as that of the shares of
13.4 from a lattice of its own, `patches_um` apart. So a patch stands at one place of an eye in
every scan and every field of it. m is the share of the tissue about a place that lies over lumen
of the slab, under a Gaussian of the sigma `reach_um`: there is no grey in the dark middle, and
all of it where the bed is as dense as `lumen` says or denser. n are standard normal numbers of
the scan, alike over 0.6 of an A-scan, one field for all volumes. An A-scan that was displaced
reads c and h at the place to which it was. From there on the grey goes the way of that about the
feet: it is under the reflectance and the dark lines, merged and smoothed, laid on when the
display has taken its backgrounds, and in the picture alone. In published pictures the ground
between the lines of a deep bed is grey in patches; what shows there, capillaries that are not
resolved or noise, this rule does not say.

**The background of a slab without its projections** (`acquire._display_of_slab`). The display takes
a share of a local mean from every slab (below). With a `removal_background` a slab from which the
device removes projections loses that share of its mean under a Gaussian of that sigma once they are
removed, in the place of the `local_background` of the display, and with a `removal_wide` likewise
that share of its mean under that Gaussian in the place of the `background_wide`; without a form of
its own it loses what every slab loses. The level at which the backgrounds hold the picture,
`background_most`, is that of the display. The picture before the removal is shown as every other
slab is.

*The loss, the copy, the haze and the grey at the feet were looked for on four published pairs of
pictures of one device* (13.3), and the four rules say no more than what those pictures show. The
shares of the small vessels, the grey in patches and the speckle of a beam were chosen by readers
who had four published deep pictures beside those of the model ([validation.md](validation.md),
section 7.9). That a device subtracts a share of the slab above, that a vessel shades what lies
under it, or that its removal rejects what it cannot tell from a tail, would each look like the
loss; which of them it is nobody here has measured. How the loss and the copy could come about
together is a thought and no finding: what a scan measures at a cell does not go above its most, so
what a vessel above adds to the light from below leaves the less room for the flow there the
brighter that vessel is; and a device takes from the deep slab what it expects a vessel above to
add, which need not be what it adds.

**Bright lines** (`motion.texture`, `motion.rise`). Movement between the repeats of a B-scan
makes tissue that does not move look like flow. Along such a line every value of a slab below
one V rises towards it by a share:

    share = min(1, (strength of the bright line + raise of the B-scan) x texture),
            as the mean over the volumes
    v  <-  v + share x min(1, tissue of the slab / 50 um) x (V - v)        where v < V

The texture differs from A-scan to A-scan, a log-normal number of mean 1 with a coefficient of
variation of 0.35 from a generator of its own. The tissue of a slab is what lies between its
bounds at or below the inner surface, as the static noise counts it, so a line is fainter where
a slab is thin, as over the foveal pit. The lines are laid on after the smoothing, so a line is
one pixel sharp, and on the slab before the removal of projections as on the slab after it.
Nothing rises in the band of a blink.

**Display and export** (`processed`, `white_of_shot`, `grey_levels`, `exported`). With d the
composed picture over V, in this order:

    d <- d x display_gain of the scan                       (this is shot.linear; with the
                gain_rule "white" the factor is 1)
    d <- max(d - row_offset_removal x processing x (m - t), 0)
             or, with the row_offset_rule "factor",
         d x clip(1 - row_offset_removal x processing x (m - t) / m, 0.2, 5)
             m: the mean of the row, or with row_offset_over_um above 0 that of the row about the
                place, under a Gaussian of this sigma along the row
             t: m under a Gaussian of 15 rows
    d <- max(d - a x processing x Gauss(h, sigma_um / pitch)
               - a_w x processing x Gauss(h, sigma_w / pitch), 0)
             (a, sigma_um) = local_background, (a_w, sigma_w) = background_wide
             h: d, or with background_most above 0 d held at that level, and with
                background_from above 0 what of it lies above that level
    b = black + black_shift of the scan
    w = white, or b + (q - b) x 255 / white_grey, q the white_percentile of d of the
        superficial slab; with the gain_rule "white" b + (w - b) / display_gain of the scan
    v = clip((d - b) / (w - b), 0, 1)^gamma, with a shoulder c above 0 then
        v <- v (1 + c) / (1 + c v), and cut to `levels` grey levels
    grey = round(255 v), resized to export_pixels (bicubic) where that is not a_scans, and
        through a JPEG file of jpeg_quality and back where the device writes one

Where `export_pixels` is not `a_scans`, `linear` and `clean` of a shot are resized as the
picture is, so that all three lie on one grid. A bicubic resize overshoots beside every edge:
the grey levels are cut to 0 and 255 by their type, and the two maps of numbers are cut back to
the range that they have, `linear` at 0 and `clean` at 0 and 1 (uncut, the maps of a field of 100
A-scans with two capillary beds, exported at 250 pixels, have a tenth to a third of their
pixels below 0, by the slab, and 3 % of the noise-free signal above free flow). No preset
resizes: all export on the grid of their A-scans.

On a device with a white for every picture the superficial slab is computed for the white also
where it was not asked for; and while the black of such a display is 0, as it is on the Triton
presets without a `black_shift`, a display gain changes no picture. To the software a row that
is darker than the rows about it is a row with an offset: where it takes the offsets of rows
away, as that of `plex_3mm` and of `plex_6mm` does, the band of a blink is 0 before the display
and grey in the exported picture. With the `row_offset_rule` "factor" a row is multiplied, by a
fifth at the least and by five at the most (m is held at a millionth of V and more), and nothing is
subtracted: what is 0 in a row stays 0, the band of a blink among it. A `shoulder` makes the curve
steeper from the black on, by 1 + c there, and flatter toward the white, where a `gamma` bends it
near the black most of all.

**The shot.** `Shot.images` holds the exported picture of every slab that was asked for and `linear`
the same before the display curve, in units of V and times the display gain of the scan, but for a
preset whose gain moves the white alone. `clean` is the noise-free signal of the slab (1 is free
flow) in the geometry that was acquired, merged and smoothed as the picture and spread as a
`sharpness` spreads it: it follows displaced B-scans, and no line, no blink, no loss to the removal
of projections, nothing that comes back of it and no grey that this leaves. `raw` holds, for every
slab from which the device removes projections, the picture before the removal, displayed as the
picture is. `record` says what acted where:

- the name of the preset and the fields in which it differs from the preset of that name, the
  forms with which the pictures were made, the seed, the settings, the width of the beam, the
  plateau gain and the white, and what the description of the network gives of the eye;
- the `field`: its centre and its side in mm and its A-scans; and `scene_sha256`, one text for the
  vessels that can reach the field, for the depths of the slabs and of the noise zones and, where
  the preset has a `foot_grey`, for the feet that have it;
- for each of the `volumes`: its fast axis, its `events` and `blinks` as they were drawn, the
  displacement of each of its B-scans by its events, its drift and its seams together (`offset_um`,
  `offset_px`) and `shift_px`, the shift with which every A-scan read its cells;
- the `strips` as they were drawn, and `limited`, the number of A-scans, counted in every
  volume, whose shift the reach cut;
- maps on the grid of the A-scans: `reflectance_log10` with its four `reflectance_parts`, `rise`
  (the share by which bright lines and raises lift a value, in a slab that holds 50 um of tissue or
  more), `line_gain` (the mean over the volumes of the gain of the dark line of the B-scan),
  `blink`, `displacement_um` (how far from its own place the A-scan read, the greater of the two
  volumes), `doubling_um` (how far apart the two volumes of a device read for the A-scan: 0 where a
  strip displaces both alike, and on a device with one volume), by slab the three masks of where a
  tail acted, and for a slab from which projections are removed the share of its flow that it loses
  with them (`lost_to_removal`) and, in V and before the display gain, what comes back of that flow
  (`back_from_removal`) and the copy that is left in the slab (`grey_of_removal`), each empty for a
  preset without its form; and the share of the flow of every slab that the scan spread
  (`share_spread`), None for a preset without a `sharpness`;
- `counts`: the lumen fraction of each slab, the share of the lumen under the beam that lies in
  none of the slabs asked for, and the share of the lumen of each slab that no A-scan sees,
  because it lies under `looks_max` looks of blood (on a device that merges two volumes the mean
  of the shares of the two, which differ: the beam of each is the wider along its own fast
  axis).

The labels are made of this record and of the scene, and of nothing else of a shot (13.7).
`check_shot(scene, shot)` holds the record against a scene and raises `ValueError` for a shot
that is no scan of it, naming what differs: the preset, also one of the same name with another
number, by its place and by the two values; the centre of the field; the seed of the eye; or
its vessels or layers. The labels and what a scan could show in depth ask it first. A scene that
is built again from the same tables, surfaces, preset and centre is the same scene.

**What a seed fixes.** `acquire` is a function of its arguments: the same call gives the same
arrays, byte for byte, in the same process and in a fresh one, in one numerical environment (13.6
says what holds between processors). A seed is a whole number from 0 up, of any size. It fixes the
plan of the motion of every volume and the strips, the speckle of every cell, the speckle of the
tails, the places of the gaps, the flow of the small vessels, how the sharpness changes, the
noise of every zone, the grain of a grey ground in patches, the texture of the bright lines
and the places of the shadows, each from a generator of its own: a setting that switches one
of them off leaves the others as they were. So what the scan of a seed shows before its
display is what the same scan shows without motion, in every line that no event, strip, raise
or blink touches and that the smoothing does not reach from a line that one touches. A drift
displaces nearly every line, so a scan of a preset with one shares few lines, or none, with
the same scan without motion. It has the events, the strips, the speckle and the noise that it
would have without the drift, and its vessels lie elsewhere. So it is with every line after a seam,
and a `sharpness` spreads the flow of every line by another share where the scan moves than where it
is at rest. The gaps of a preset carry a displacement one line further: those of an A-scan follow
from the looks of blood of the A-scans beside it in the picture, those of a displaced line among
them. One slab asked for alone is the slab that it is together with the others.

**Which scans.** `Acquisition()` and `acquire(scene, seed)` are the nominal scan of the device, with
the motion of its preset. `Acquisition(motion=0)` is the nominal scan without motion,
`Acquisition(background=0, tails=0, motion=0)` the scan with speckle and nothing else, and `QUIET`
the scan that shows the noise-free signal. Both have what is the preset's and no setting of a scan:
its gaps, and the share of its `sharpness` that is the same everywhere, which are in the noise-free
signal too, and the greys of a slab that hang on no vessel above it, about the feet of venules and
in patches, which are in every picture, where no blood flows as well. No setting is refused for want
of a step.

**What is refused.** `acquire` raises `ValueError`, with a sentence that names the entry, for what
is no scene, no seed and no acquisition, for a slab that the preset does not have, for a preset with
a number that the chain cannot compute with (a preset without a limit on the looks has no unit V),
for a beam that is wider than a filter of the chain may be, for a scan with more than 1,000
floaters, and for a scan whose plan cannot be drawn: with a number of the motion of the preset that
no plan takes, among them a step of the drift or of a seam that is longer than 24 fine pixels, as
far as an A-scan may be displaced, with more events, seams, strips or blinks than the scan has
lines, or with a `motion` that makes the step of a drift or of a seam longer than the field is wide.
A step that is called by itself with what `acquire` would have refused raises whatever numpy, scipy
or Pillow make of it, but for what would give a wrong array without a word or take memory or time
without bound. Of the first kind are a beam of a width below 0 (`beam_sigmas_px`), an overlap
constant below 0 (`cell_under_beam`), shifts that are not whole fine pixels for every A-scan or that
read beyond the fine grid (`cells_at_a_scans`, `compose.tail_weights`), a slab that the preset of
the scene does not have (`project`, `compose.static_noise`), fields that are not one for each noise
zone, and in `motion.py` a `motion` that is no finite number of 0 or more, a number of `Motion` with
which no plan can be drawn, a volume other than 0 and 1, arrays of another shape than the grid has,
and a displacement that is not finite. Of the second kind are a Gaussian filter with a sigma of more
than 256 pixels of the grid that it filters, wherever the chain filters (the beam, the smoothing
along the rows and across them, the backgrounds, the correlation of the static noise, the reaches
over which the rules of the removal take a mean, that of a grey ground in patches, the lengths and
the blur of a `sharpness`; the length of the gaps and the B-scans over which a drift is evened are
refused beyond that when their record is made), a speckle that is correlated over more than 500 um
of depth or, by the rule "beam", by more than 0.9999 between neighbours along a row, or by more than
that between B-scans, more than 1,000 floaters, and a setting with which a scan would have more
events, seams, strips or blinks than lines.

### 13.6 The settings of a scan and the randomiser (`randomise.py`)

`Acquisition` is a frozen record of fourteen settings. `Acquisition()` is the nominal scan: the
median signal strength, the motion of the preset, no blink, no defocus, no shadow. A setting
that does not exist is a `TypeError`, and a value of another kind than the setting holds a
`ValueError` that names it. Every setting is acted on by a step of the chain (13.5).

| Setting | Nominal | What it is | Read by |
|---|---|---|---|
| `signal` | 0 | logarithm (base 10) of the reflectance of the scan relative to the median scan | the reflectance |
| `display_gain` | 1 | a factor on the picture before the display curve, or, with the `gain_rule` "white", on what of it lies above the black | the display |
| `black_shift` | 0 | added to the black level of the display, V | the display |
| `speckle` | 1 | a factor on the speckle of the preset | speckle and the unit V |
| `background` | 1 | a factor on the static noise | static noise |
| `defocus_um` | 0 | a width that is added in quadrature to the full width at half maximum of the beam | the beam, and the reach of a displacement |
| `tilt`, `tilt_angle` | 0, 0 | loss of reflectance from one edge of the field to the other (logarithm, base 10), and its direction in radians | the reflectance |
| `vignette` | 0 | loss of reflectance in the corners of the field (logarithm, base 10) | the reflectance |
| `floaters` | 0 | number of shadows that opacities cast | the reflectance |
| `blinks` | 0 | number of bands of B-scans without signal | the plan of the motion |
| `motion` | 1 | a factor on the rates of the events, seams and strips of the preset, on their steps, on the share of B-scans that are raised, on the steps of the drift and on how far a `sharpness` changes over the rows and the places of a scan | the plan of the motion, and the sharpness |
| `tails` | 1 | a factor on the weight of the copies that vessels leave in deeper slabs | the tails |
| `processing` | 1 | a factor on what the software of the device takes away: row offsets, a local background and a wide one | the display |

`QUIET` is `Acquisition(speckle=0, background=0, motion=0, tails=0, processing=0)`.

**The scan of a seed** (`draw(preset, seed, amount, population, only, params)`). For training
data a scan is drawn: `draw` gives the settings of the scan of a seed and leaves the preset as
it is, so that one scene serves every scan of an eye. Every random number of a scan is drawn
first, in a fixed order (twelve calls for 17 numbers), from a generator that the seed alone
decides, and only then are the numbers used. So the scan of a seed is one scan, whatever else is
asked of it:

- `amount`, from 0 to 1, says how far the scan departs from the nominal one. A rate is lowered:
  an artifact is there when its uniform number is below the rate times `amount`. A size that is
  added is multiplied by `amount`. A factor is raised to the power `amount`. So an artifact that
  a seed has at 0.5 it has at 1, and 0 gives the nominal scan with `motion` 0.
- `population` is "healthy" or "clinic" and chooses the rates of defocus, tilt and floaters. An
  artifact that a seed has as a healthy scan it has as a scan of the clinic.
- `only` names the settings that are kept; the others stay at their nominal value, `motion` at
  1. Keeping `tilt` keeps its direction with it.

The random numbers of a scan do not depend on the preset either. Of the preset `draw` reads the
side of its field, `display_gain_sd` and, by its name, the numbers that it brings to the
randomiser (below). With z a standard normal and u a uniform number, and the numbers of
`PARAMS`:

| Setting | How it is made | Numbers |
|---|---|---|
| `signal` | sd x z, cut to a range, times `amount` | `signal_sd` 0.10, for `plex_3mm_export` 0.01 (below); `signal_range` -0.35 to 0.20 |
| `display_gain` | exp(sd x z) to the power `amount`; of a gain below a least one the logarithm is first mirrored at that of the least | `display_gain_sd` of the preset: 0.034 (`angiovue_6mm_hd`), 0.063 (PLEX Elite), 0.377 (`plex_3mm_matched`, below), 0.12 (`plex_3mm_export`, below); that of the three presets under the notice stands with their numbers (13.3); `display_gain_least` 0, which is none, and 0.85 for `plex_3mm_matched` (below) |
| `speckle`, `background` | exp(sd x z) to the power `amount` | `speckle_sd` 0.10, for `plex_3mm_matched` 0.233 and for `plex_3mm_export` 0.08 (below); `background_sd` 0.15, for `plex_3mm_export` 0.03 |
| `black_shift` | sd x z times `amount` | `black_shift_sd` 0.01 V; for `plex_3mm_matched` a smaller number that follows from its black, and for `plex_3mm_export` 0.002 V (below) |
| `defocus_um` | where u is below the rate times `amount`: a uniform number of 3 to 10 um, or in one such scan of six, by a uniform number of its own, of 10 to 20 um | rate 0.022 (healthy); 0.190 and 0.271 (clinic, fields up to 4 mm and wider) |
| `tilt`, `tilt_angle` | by its rate in the same way: uniform from 0.05 to 0.30, in a direction that is uniform over the circle | rate 0.039; 0.073 and 0.368 |
| `vignette` | on a field wider than 4 mm, by its rate: uniform from 0 to 0.2 | rate 0.3 |
| `floaters` | a Poisson number that is above 0 in the share of scans that the rate times `amount` gives, read from one uniform number | rate 0.039; 0.153 and 0.326 |
| `blinks` | 1 by its rate | rate 0.099 |
| `motion` | a gamma number of mean 1 at the place of one uniform number, times `amount` | `motion_shape` 1.0; 3.0 for `plex_3mm_matched`, and a number of their own for the scans of the three presets under the notice (below) |
| `tails` | 1 + sd x z, not below 0; its distance from 1 times `amount` | `tails_sd` 0.11 |
| `processing` | 1 | not varied |

The sizes of defocus, tilt and vignette are not scaled by `amount`, only their rates.

**What a preset brings.** A preset may bring a number of the randomiser of its own:
`presets.RANDOMISER[name]` holds it, and `parameters(params, preset)` gives the numbers with which
the scans of a preset are drawn, what the preset brings in the place of the defaults and the entries
of `params` in the place of both.

*How far two scans of `plex_3mm_matched` lie apart.* Four articles show both pictures of one scan
of this device (13.3), and they differ in brightness and in grain far more than scans of one clinic
do. The settings of a scan, its gain, black, speckle and noise, were looked for with which the mean
pictures of four eyes of the model lie nearest to one of these pairs, by their greys and their
spectrum, for every pair by itself: gains of 1.13, 0.85, 1.00 and 2.03 times the nominal one and
speckles of 1.06, 1.32, 0.84 and 0.80 times it. The spreads of these, 0.377 and 0.233 as standard
deviations of the logarithm, are what the preset holds: the speckle is drawn with the one, and the
gain with the other and then held from below (at the end of this paragraph). The noise and the
black of the four lie hardly apart: the one is 0.99, 1.04, 0.98 and 1.03 times the nominal one, and
the other lies 0.0032, 0.0000, -0.0012 and 0.0064 V off it. The noise of drawn scans strays more
than that, because the preset keeps the spreads that the randomiser assumes for `background` and
for `signal`, and the second acts on the noise as well (13.5): together 0.27 as the standard
deviation of the logarithm. Four pictures are few, one of them is far brighter than the others, and
how each was exported is not known. None of the four is darker than 0.85 of the nominal scan, and a
third of the drawn ones were, nine in a hundred with less than 0.6: their wide vessels are grey,
with a mean of 170 and 191 on the axes of those of 30 to 45 um in two such scans, for 229 to 253 in
the four published superficial pictures. So no gain is lower than 0.85 (`display_gain_least`): the
logarithm of a lower one is mirrored there. The mean of the logarithm is then that of the four,
0.17, and its standard deviation 0.25, two thirds of that of the four. The mean grey of the four
published pictures outside the dark centre strays by 15.4 levels in the superficial slab and by
19.0 in the deep one (the standard deviation; 9.0 and 5.7 without the brightest of the four). That
of nominal scans of the nine eyes of the tables of 7.9 strays by 2.5 and 2.9. That of forty drawn
scans of one eye (2003, the seeds 0 to 39) strays by 14.4 and 8.8, and by 19.7 and 12.1 with the
same draws where nothing holds the gain from below. Fewer scans say little of it: one drawn scan of
each of nine eyes strayed by 9.4 and 6.2 in one set (400 to 431) and by 16.0 and 11.1 in another
(432 to 458). That all pictures of the model had one look was much of what told them from published
ones ([validation.md](validation.md), section 7.9). With `display_gain_sd` 0.063 and `speckle_sd`
0.10 scans lie as close together as those of `plex_3mm`.

*How far two scans of `plex_3mm_export` lie apart.* This preset was fitted on scans of one device
at one site, all graded Good, and they differ far less than the pictures of several articles do.
With the spreads of the randomiser itself the share of black pixels and the ground between the
vessels varied two to five times as much from scan to scan of the model as between those scans,
most of all because of the signal strength. The preset brings spreads of its own, tried in three
steps: 0.01 for the signal, 0.08 for the speckle, 0.03 for the background and 0.002 V for the
black, with 0.12 for its gain. With them, on four scans of each of eight eyes, the robust standard
deviation between drawn scans is 0.75 of that between the 73 saved ones in the median of the
measures of the deep slab, and 0.84 of it in that of the superficial one. That was aimed at, and
measure by measure it goes from 0.49 to 1.09 and from 0.53 to 1.19, the tenth and the ninetieth of
a hundred ([validation.md](validation.md), section 7.12). Its gain is of another kind too: it moves
the white of the display alone (`gain_rule`, 13.3), so that a brighter scan has brighter vessels
and no other dark middle. Scans of other clinics will differ by more: `randomise` in the params of
a run gives other numbers.

*The black.* `plex_3mm_matched` brings the spread of the black level as well. A scan whose black
lies below 0 has one grey in every place without a signal and no black pixel at all. Of the pixels
80 um and more inside the rim of the dark centre 42 to 55 % are black in the four published deep
pictures. The black of this preset is 0.0034 V, and with the 0.01 V that the randomiser assumes for
every device it would fall below 0 in 37 scans of a hundred. The preset brings the spread with
which that happens in one of a hundred, 0.0034 / 2.33 V to three digits. The package computes the
number from the black that it holds for the preset. A preset that is made of this one with another
black, by `preset()` or by the params of a run, keeps the number unless `black_shift_sd` is given
as well.

*The motion.* Four presets bring the shape of the motion. The scans of `angiovue_3mm`,
`triton_3mm` and `triton_6mm` are drawn with a shape of their own, which was fitted on pictures of
one of the two data sets behind the notice of those presets (13.3) and is held with them in their
module (`presets_noncommercial.RANDOMISER`, under its notice). The default of the randomiser, with
which the scans of four other presets are drawn, is 1.0 and assumed: with it the motion of a scan
is an exponential number of mean 1. The scans of `plex_3mm_matched` have the shape 3. How far the
rows of a picture lie aside of each other (`line_wander`, rows one and two apart, along the rows
and across them) was held against nominal scans of eight eyes with 0 to 4 times the motion of the
preset, put through the size of a printed figure. The five published superficial pictures have
0.68, 1.32, 0.70, 1.05 and 2.99 times that motion, for which the shape is 3.2 by maximum
likelihood. With the shape 1 one scan in twenty moved more than any of the five, and readers, AI
vision models, named the torn rows and zigzag vessels of two such scans as what gave them away.
The pictures are those that authors chose to print, so a clinic has scans that move more. Until
the three presets brought their number, every scan was drawn with it; so the scans of the three
are the scans that they were, which a test holds for four seeds, and a drawn scan of
`angiovue_6mm_hd`, `plex_3mm` or `plex_6mm` has another motion than the same seed gave before.

**Where the numbers come from.** `randomise.EVIDENCE` says where each of the 22 numbers comes
from, in the form of the evidence of the presets: four are published (the three rates of healthy
eyes and that of blinks: Abu-Yaghi et al. 2022, 181 healthy eyes), five fitted on or read from
data sets (the three pairs of rates of the clinic, from the grades that the AROMA data set gives
its scans; the spread of the speckle, which is a start value; the spread of the tails), one
derived (the spread of the signal), and twelve assumed: every size and range, the share of strong
defocus, the spreads of the background and of the black level, that no gain is too low, the rate
of a vignette, that only a wide field has one, and the shape of the motion number.
`presets.RANDOMISER_EVIDENCE` holds the entries that stand for the scans of a preset in the place
of the randomiser's. But for what `plex_3mm_matched` and `plex_3mm_export` bring none of these
numbers was set for this chain, and the spread that they give to rendered pictures has not been
held against the spread of real ones, but for these two presets (above).

**Seeds and streams.** Every random part of the instrument has a generator of its own,
`randomise.generator(seed, stream, *key)`, which is
`numpy.random.default_rng(numpy.random.SeedSequence([seed, STREAMS[stream], *key]))`. `STREAMS`
numbers sixteen streams, 7001 to 7016, and each has a reader. Three of them, `lines`, `patches`
and `veil`, are of the tissue and of no scan: their numbers are hashes with the seed of the eye,
and no generator is made for them (`uneven.py`, 13.4).

| Stream | What is drawn from it | Key |
|---|---|---|
| `plan` | the events, the raises, the blinks, the drift and the seams of a volume | the volume, and 0, 1, 2, 3 or 4 (the blinks: volume 0) |
| `strips` | the strips of the merged picture along an axis | 0 and the axis |
| `speckle` | the speckle of a depth cell | the volume and the number of the cell plus 1000 |
| `tail` | the speckle of the tail above a slab, cell by cell | the same |
| `noise` | the field of a noise zone; its clusters; its rows | 0, 1 or 2, and the zone |
| `texture` | the texture of the bright lines of a volume | the volume and 0 |
| `floaters` | the places, sizes and depths of the shadows | 0 and 0 |
| `randomise` | the settings of a drawn scan | none |
| `plateau` | the unit V of a preset whose speckle is correlated along depth; it belongs to no scan and is drawn under the seed 0 | 0 and the cell of a reference column |
| `gaps` | the field that says where the gaps of a volume lie, for a preset that has gaps | the volume and 0 |
| `lines` | the number of a piece of a small vessel, for a preset with an `uneven` | the cell of 1 um of its middle, and its bed |
| `patches` | the number of a corner of the lattice behind the patches of an `uneven` | the corner |
| `veil` | the number of a corner of the lattice behind a `veil` | the corner |
| `grain` | the grain of a scan on a `veil`, one for all volumes | none |
| `sharpness` | the levels of the rows that change slowly and of those that change quickly, and that of the places, for a preset with a `sharpness` | 0, 1 or 2 |

The key of a depth cell is its number plus 1000 (`acquire.CELL_KEY`), because a cell above the
inner limiting membrane has a number below 0 and a key holds none. A seed is a whole number from
0 up, of any size (`randomise.checked_seed`): a negative number, a fraction (also 3.0), text and
a truth value raise `ValueError`, and 2^64 + 5 is a seed of its own and not the seed 5. The
stream numbers are not small for a reason: numpy takes a seed in words of 32 bits, so the seed
2^64 + 5 followed by a number n is the seed 5 followed by 0, 1 and n, and a stream number that a
volume or an index can have would give two fields the same generator. The streams of the data
set command lie above them (7101 to 7103, 13.8). The global generator of numpy and the generator
of an eye are never read or advanced: a process that has built a scene, drawn a scan, made a
picture and drawn its labels has loaded no Vivarium and, of the package of the growth engine,
the exchange format alone, which a test holds.

**The same arrays, and where.** Within one numerical environment (one machine, one set of
libraries) the same call gives the same arrays byte for byte, in the process that made them
before and in a fresh one, and the same settings of a scan; tests hold both by the digests of a
fresh process, with static noise, tails, shadows and motion. Between processors that is not
promised. The random numbers are numpy's and are the same everywhere, and the raster computes
with sums, products, quotients and square roots, which every processor rounds alike; but
exponentials, logarithms, powers, quantiles and the Gaussian filters are computed by the
numerical library with the instructions that a processor has. On one machine, with the sets of
instructions of numpy switched (AVX-512, AVX2, neither), the scans that the chain took at the
time, with speckle and nothing else, came out the same to the last bit in two trials: every
picture (JPEG included), every map before the display, every noise-free signal, every cell at
the A-scans and every random number. These differed in their last digits: the unit V
(`looks_gain`: about two values in three, by up to 2.4e-15 of their value), a few flow weights
in two thousand (4e-16), in one of the trials the white of a Triton shot (2e-16), and one to
seven of the more than a hundred measures of a picture (up to 3.4e-14). The maps of 32-bit
numbers were equal only because no such difference crossed a rounding.

The trials were repeated on 5 December 2026 with all of the chain: static noise, tails,
reflectance and motion, the labels and the measures (numpy 2.4.6, scipy 1.16.3; one machine, a
fresh process for each set). A set of instructions is switched off with the names that the
installed numpy dispatches on, which `np.show_runtime()` lists: AVX-512 with
`NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR"`, and AVX2 as well with `X86_V3` added to
it; this numpy does not know the older names AVX512F and AVX2. Over nominal and drawn scans of the
presets (1,793 arrays and numbers in one trial; 30 scans, 5,752 arrays and numbers in another),
every picture, every map of 32-bit numbers (linear, clean and raw) and all 318 arrays of the
labels were the same to the last bit under the three sets, and so was every entry between two hash
seeds of Python. Different in their last digits were, as before, the unit V, the white of a Triton
shot and some measures (by up to 1.6e-14), and with them the rise of a plan (3.4e-16), the texture
of a bright line (2.2e-16), the fields of the noise zones (5.9e-16) and the reflectance (4.4e-16).
**The static noise differs by far more than the other steps.** Before it is put into 32 bits it
differed in 22 of 30 arrays: in nearly every value on the two AngioVue presets (9,998 of 10,000
values on `angiovue_6mm_hd`, with a median difference of 3e-16 and a 99th percentile of 1.6e-15),
in about 6 % of the values on the Triton presets, and in one value of ten thousand by 2e-10, or
3.5e-11 of a value at the most. The 32-bit maps and the pictures were equal in these trials all
the same, and the tests of the instrument passed under each of the sets, the three sets of stored
digests among them. That is what was found and no rule: a picture differs in a grey level where
such a value lies on a rounding. So a digest that was stored on one machine is not promised on
another, and a number that is stored is compared with a tolerance: a number of the static noise in
double precision with 1e-9 (no test stores one today), and the tests hold `THE_SCAN_OF_THE_SEED`
to 1e-12, the reference numbers of the measures to 1e-6 and the plan of the motion of one seed
(`THE_PLAN_OF_THE_SEED`) to 1e-12. Three sets of stored digests are carried from machine to
machine all the same, each with numbers beside it that are compared first where it moves: the
pictures of the synthetic scans on which the measures are held (`REFERENCE_SCAN_SHA256`,
[validation.md](validation.md), section 7.2), the pictures of one shot of six presets as they were
before a preset had forms (`SHOTS_BEFORE_THE_FORMS`; not of the two presets for side trees, which
are younger than their forms), and the labels of three shots as they were before the labels
followed a scan through its motion (`LABELS_BEFORE_THE_SCAN`).

### 13.7 The labels (`labels.py`)

A picture of the instrument comes with its truth. `labels(scene, shot, slabs, fine, policies)`
gives, for one scan of a scene, a dictionary of arrays on the grid of the exported picture:
where the lumens of the network lie, where their axes run, where the avascular zone is, how much
of all that the scan can show, what the graders of a public label set would have marked, and
where the scan left its marks. What the network has in every voxel of a scene is the truth in
depth (13.12): it is of a scene, not of a scan, and `labels` does not return it.

**The principle.** A label is drawn from the truth of the simulation and never detected in the
picture. The exact labels are geometry: the lumens and the axes of the network, with the
occupancy and the slab bounds that the picture was made with, where the scan read them.
`visible` is the truth less what this scan cannot show: it compares the value that the picture
is expected to have at a place, which is a function of the network, the scene, the settings of
the scan and its record and never of the noise that was drawn, with the level below which a
picture hides a vessel. A policy label is the truth, chosen and drawn as the graders of one
public label set choose and draw; it marks no pixel that no true vessel explains. A rule that
reads a picture and nothing else is no label of this module.

| Label | Type | What it is |
|---|---|---|
| `lumen_<slab>` | share, 0 to 1 | how much of the pixel lies over lumen in the slab: the largest cover of a depth cell of the slab. A vessel is in the label of every slab that its lumen reaches, also where no A-scan sees it there |
| `lumen_artery`, `lumen_vein`, `lumen_capillary` | share | the same for the vessels of one kind, at every depth |
| `bed_0` to `bed_4` | share | the same for the vessels of one bed (0 the bed of the nerve fibre layer, 1 the superficial, 2 the intermediate, 3 the deep bed, 4 a vessel between beds) |
| `no_flow` | share | the same for the vessels whose blood is at rest (a speed of exactly 0) |
| `calibre` | um | the lumen diameter of the widest vessel whose lumen holds the centre of the pixel |
| `centreline_<slab>` | um | lines along the axes of the vessels whose lumen reaches the slab, thinned to one pixel: on a line the lumen diameter of its vessel |
| `centreline_kind` | 1, 2, 3; 0 no line | the kind of the vessel on the centre lines of all vessels |
| `zone_<slab>` | truth value | the avascular zone of the slab: tissue is free where less than a quarter of a fine pixel lies over lumen of the slab, and the zone is the part of the free tissue that stays connected to the centre of the fovea when 15 um are taken from its edge, with those 15 um given back |
| `zone_outline` | truth value | the inside of the outline that the network gives for its avascular zone |
| `visible_<slab>` | truth value | the most that the scan can show of the slab (below) |
| `visible_kind_<slab>` | 1, 2, 3; 0 not visible | the kind of the vessel at every pixel of `visible_<slab>` |
| `zone_visible_<slab>` | truth value | the avascular zone that the vessels of `visible_<slab>` leave open, by the rule of `zone_<slab>` with 30 um |
| one for every policy | truth value | what the graders of one public label set would have marked (below) |
| `replica_<slab>`, `replica_left_<slab>`, `removed_flow_<slab>` | truth value | where the copy of a vessel above stood over the slab, before and after the removal of projections, and where the removal took flow away: the three masks of the record |
| `bright_lines`, `dark_lines`, `blink` | share, gain, truth value | what the movement of the eye and a blink did at every A-scan: `rise`, `line_gain` and `blink` of the record |
| `displacement_um`, `doubling_um` | um | how far from its place every A-scan read, and how far apart the two volumes of a device read |
| `reflectance_log10` | decades | the reflectance of the scan at every A-scan |

That is 50 arrays for a preset of three slabs with the five policies of the package and 59 for a
PLEX Elite preset, which has a fourth slab (45 and 54 with `policies=False`). `LABELS` is their
data dictionary: 29 entries, keyed by name patterns with `<slab>`, `<n>` and `<policy>`, each
with its type, its unit, its definition and whether it has a fine form.

`lumen_<slab>` is the lumen as the instrument draws it: level tubes, with the radius that the
preset draws. The lumen of the graph, as true tubes in space, is the truth volume of the scene
(13.12); the two differ at steep vessels.

**Grids.** A label is first a map on the fine grid of the field. A share is reduced to the
picture by the mean of the sixteen fine pixels of each A-scan, and a truth value is that mean at
or above one half; where a preset exports another number of pixels than it has A-scans, the
reduced map is resampled bilinearly. With `fine=True` such a label is returned on the fine grid
as well, under `<name>_fine`. A line, a stroke and a calibre are drawn on the grid of the
picture itself, each piece of the network between its two ends (`raster.lines`,
`raster.strokes`); lines are thinned to one pixel once all pieces are drawn. Where a label asks
which vessel a pixel belongs to, the answer is the widest piece whose lumen holds the centre of
the pixel or whose centre line passes through it, and for a pixel that no piece has, the piece
of the nearest pixel that one has. A piece reaches a slab when, at the A-scan that holds its
middle, one of the depth cells of its lumen belongs to the slab. A piece that is too thin to be
drawn is in no label.

**Through the scan.** A label lies where the picture has what it marks. An A-scan that the
movement of the eye displaced read the eye beside its own place: with the shift (sx, sy) that
the record of the shot holds for it, it read sx fine columns to the right of its place and sy
fine rows above it (13.5), and so does each of its sixteen fine pixels in a label. What an
A-scan read there is what the picture was made of: the lumens at the displaced place, in the
depth cells that the slab has at the A-scan where it stands in the picture.

- A share of a device with two volumes is the mean of the two maps, each as its volume read it.
  The zone of a slab is grown through the tissue that this mean leaves free.
- A line, a stroke and a calibre do not average: they are drawn as the first volume read. The
  picture is drawn part by part, a part being the A-scans that the first volume read with one
  shift: in each the pieces are drawn displaced as the part shows them, and the part holds what
  falls on its own pixels. So a line breaks where the picture breaks, and a piece that two parts
  show is drawn in both. In a scan with a drift the parts are many, most of them one B-scan wide
  or a few, and a vessel that crosses the B-scans is drawn as jagged as the picture shows it. All
  parts are drawn at once, each piece in the window of each part that can show it, so how many
  there are costs little time (13.11).
- Between two rows that the drift alone set apart the picture does not break. Where the walk of
  the eye leaves fine rows out, fewer than an A-scan has, no A-scan reads them, though the beam
  of both rows covers them: they belong to the nearer of the two rows, for a line, a stroke and
  a calibre, and for a piece that a policy asks where the scan shows it. Without that rule a
  level capillary of 6.5 um along the B-scans would have no pixel of its line at all in 4 of 48
  scans with a drift of 1.97 um on A-scans 10 um apart, and one that runs 3 degrees off them
  none in 6 % of its columns; with it either has its line in every column, as at rest. In a
  picture with more pixels than A-scans, which is resized from them, the two rows are joined as
  well: a line goes on from where the one shows it to where the other does. Where an event or a
  strip begins or ends, by the lists of the record, nothing is joined, and what is left out
  there is on no row. A seam is in no list of the record: two rows that it sets apart by less than
  an A-scan, along x and along y, are joined as by a drift, and others are not.
- `doubling_um` says where the second volume read another place than the first: there a picture
  shows a vessel twice, a line follows the first, and the kind of a pixel is that of the vessel
  which the first volume has there or nearest.

Tests hold that with a motion of their own: with twenty events and five strips of 30 um planted
in a scan, every label that a picture can be asked about fits the picture of its slab best
within a fifth of a pixel of where it lies, in the displaced B-scans and strips and in the
others, where the labels of the same scan without motion lie a pixel and more beside the
displaced ones.

**What a scan can show** (`visible_<slab>`). For a slab, on the fine grid, under the beam of the
shot: c, the largest noise-free signal over the cells of the slab that an A-scan sees, and n, the
looks that it sees there, are worked out for every volume as the acquisition works them out, where
the A-scans of the volume read. The expected picture value e is the mean over the volumes of c
times the expected largest of n looks (`presets.looks_gain`, by the law of a look of the preset and
with the speckle that the slab has in the scan) times what the scan leaves of the flow of the
volume at the A-scan, over the unit V that belongs to that speckle, smoothed as the picture is.
What a scan leaves of the flow is the factor of its reflectance (`compose.flow_factor`), the gain
of the dark line of the B-scan, and nothing in a B-scan that a blink took. Eight forms of a
preset act on what a vessel is expected to show (13.3), and six on the grey that it stands on;
which others act on a label and which do not is said below. With an `uneven` a small vessel of
the deep slab is expected with the share of its signal that it gives (13.4), as a scan shows
it. With `gaps` the signal of a depth cell in c is what they leave of it in the mean of all
scans, 1 - (1 - left) p with the share p of 13.5, by the looks of blood that the 3 x 3 A-scans
about a place have in the eye: a label never reads where the gaps of its scan lie. With
`speckle_below` a slab that does not begin at the inner surface has a speckle of its own, and a
unit V with it. With `smooth_across` e is smoothed across the rows as the picture is, and with a
`sharpness` it is spread as the scan spread the flow, by the share that the record of the shot has
for every A-scan: where a scan is not sharp, a thin vessel can lie below the level and is then not
in the label. With `removal_loss` a slab from which the device removes projections, and which has
a tail in the scan, is expected with what is left of its flow (13.5): e is multiplied by 1 -
`removal_loss` x min(a, 1), with a the expected value of the cells above the slab at the same
place, as the slab above shows them; with a `removal_power` min(a, 1) stands under that power,
and with a `removal_reach_um` a is the mean of that value about the place. So a thin vessel can
stand above the noise beside a crossing and below it there. With `removal_grey` such a slab
stands on a grey, V x `removal_grey` x a, times the weight of the tail by the calibre over
`tail_weight` where there is one; with `removal_haze` on the haze of 13.5 by the same a; and
with `removal_near` both are taken times the share of 13.5 by e about the place. With
`removal_even` it stands on what comes back of the flow that it is expected to lose, by e about the
place. With `foot_grey` it stands on that of the feet as well, and with a `veil` on the grey ground
in patches, without the grain of a scan; none of these is in e (below). The level theta is what
hides a vessel at a place: the level that the static noise of the slab stays below there in
97.5 of 100 scans (`compose.static_noise` with 0.975 in the place of each field, for the background
setting and the reflectance of the scan), with `removal_noise` what the removal leaves of that
level by the same a and, with a `removal_noise_near`, by the expected flow about the place,
with `noise_beside_flow` that times the factor of 13.5 by the expected flow about the place,
and not below one grey level above the black of the shot, over its display gain where that
multiplies the picture. Nor is it taken below 0.001 V. That floor is there for the shots
in which one grey level above the black is no level above 0. The randomiser shifts the black of a
scan to either side, by a normal number with a standard deviation of 0.01 V, so that in about three
drawn scans of ten of five of the presets the black lies a grey level or more below 0 (a grey level
is 0.004 to 0.005 V on them). For `plex_3mm_matched` that deviation is far smaller, for it follows
from its black (13.6), and its black lies above 0, so that this comes in about one of a thousand;
the white of a display that lies next to its black comes to the same. Without the floor the level
would be 0 or below it there, a vessel whose blood is at rest would stand at its level, and no
ratio of a ridge to its level could be read. In a scan with static noise the level of the noise,
which is far higher, decides in such a shot; the floor decides in a scan without static noise.
Where the slab stands on such a grey, the level above the black is less by as much of the black as
the grey covers, down to one grey level of the display. The ridge of a pixel is e at the nearest
pixel of a centre line of the slab. With g the flow gain of the slab,

    seen     g x ridge >= theta, and in a slab from which the device removes projections also
             ridge > residue x weight of the tail x tails setting x the expected value of the
             cells above the slab at the same place, with the speckle of this slab
    visible  seen and g x e >= max(theta, 0.5 x g x ridge)

so a vessel is in the label if its ridge is expected to stand above the level, and as wide as its
expected cross-section is at half height. Under a shadow that takes the expected value of a vessel
below the level, the vessel is not visible. Where a slab loses a share of its flow to the removal of
projections its noise loses nothing. So the ridge of a vessel over the level of the noise, by which
the policies choose as well, falls by that share, and what the loss takes out of a label are vessels
that no longer stand above the noise under a brighter one, thin ones above all, and vessels that no
longer stand out from what is left of a tail.

A grey of a slab lies under a vessel and beside it alike. So a ridge stands above its ground as far
as without it, and `seen` and `visible` ask for what stands on the grey: no vessel is in a label or
out of it for the grey, but for one that a black above 0 would hide and the grey lifts over it. Two
readings of a policy go by the display, and there a vessel has the grey level of its value and of
the grey under it together: the unit "sd", and `grey`. The white is asked of no vessel, on a grey
as elsewhere. Where a ground is shown at the white a picture does not tell a vessel from it, and
the label has the vessel (how often, below).

**Which forms act on a label.** Of the thirty-six forms that are off unless a preset has them (13.3)
twenty-three act on a label, beside the maps of the record, which are of one scan. Two act on where
the A-scans read, the drift and the seams, and the labels lie there (above). Eight act on e:
`uneven`, `gaps`, `speckle_below`, `smooth_across`, `sharpness` and `removal_loss` with
`removal_power` and `removal_reach_um`. Six are of the grey that a slab stands on: `removal_grey`,
`removal_haze` and `removal_near`, `removal_even`, `foot_grey` and `veil`. Five are of the noise,
and with it of theta: `thin_power`, `skew`, `removal_noise`, `removal_noise_near` and
`noise_beside_flow`. And two are of the display: `gain_rule`, by which the gain of a scan moves the
level above its black, and with it `shoulder`, for the two readings of a policy that go by the grey
of the display. So the rules say, and so it was in one scan of a stand-in that had all thirty-six on
(`plex_3mm` with 100 A-scans a side), when each was switched off by itself: without one of the
twenty-three the shifts, e, the grey, the level or the curve of the display was another, and without
one of the thirteen all of these were the same. For `gain_rule` it took a second scan with a shifted
black: where the black of a scan is 0 it moves no label.

Thirteen act on none. Six change what one scan shows and not what is expected of all scans:
`clusters`, `rows` and `strokes_px` of the noise, whose law at one place they keep or nearly keep,
`speckle_rule`, `speckle_even` and `speckle_across`. The other seven are of what the software of a
device takes away after the composition, which no label follows: `row_offset_over_um`,
`row_offset_rule`, `background_most`, `background_from`, `background_wide`, and for a slab without
its projections `removal_background` and `removal_wide`.

**`visible_<slab>` is the most that a scan can show, and it is never what a grader draws.** A
grader of a public label set marks less than a picture shows, by rules of their own: only the
wider vessels, or lines one pixel wide, or the vessels of a ring about the zone. Calling this
label "what a grader sees" would put a model of the instrument in the place of a model of a
person. The labels that imitate a grader are the policies. A level in standard deviations, as that
of `policy_all`, reads the mean and the spread of the picture, so the noise, the gaps and the
backgrounds of a scan move that label at its edge; no other label reads them. But for that, two
scans of a scene with the same settings have the same labels, but for what the seed of a scan puts
into its record: what moved in it, where the shadows of its floaters lie and, on a device that sets
its white for every picture, that white.

It is of the picture before its display, and it runs through a dark stretch of a vessel as
somebody who traces the vessel does. So some of its pixels are black in the exported picture:
the known limits below have how many, and the row of every scan of a data set has their share
(`visible_black_<slab>`, 13.8).

**Policies are data.** A `Policy` is a frozen record of words and numbers that says which
vessels the graders of one label set mark and how they draw them, and the code that draws reads
nothing else of a policy: no function of the module knows a policy by its name. `labels(...,
policies={"mine": record})` draws any other record. A record is read in five steps:

1. *Candidates*: the pieces of the `kinds` named that reach the `slab`; with `drawn_only` those
   of the drawn vessels alone.
2. *Vessels*: with `whole` the candidates are grouped into whole vessels. A piece of a bed
   belongs to its `strand`. A drawn vessel has no name in a network: it is the chain of drawn
   pieces between two nodes at which other than two drawn pieces meet, a fork or an end, found
   by the node numbers that a scene carries for every piece (13.4).
3. *Choice*: `lumen_um`, a least lumen diameter; then `seen`; then `level`, in its unit. The
   level of a piece is g x e / theta at the fine pixel that holds its middle, and that of a
   whole vessel the mean over its pieces in the field, weighted by their lengths; its lumen is
   the median over those pieces. In the unit "sd" the level is the grey level that the display
   of the shot gives g x e, in standard deviations of the grey of the picture of the slab above
   its mean: two numbers of the picture as it was drawn, and nothing else of it.
4. *Drawing*: "line", the pixels of the thinned centre lines of the slab whose piece was chosen;
   "stroke", the chosen pieces as strokes, a piece of the lumen d drawn max(1, sqrt(w0^2 + (a
   d)^2) / pixel - margin) pixels wide; "expected", the pixels that are seen and stand at
   `expected_level` of their ridge or more, where they belong to a chosen piece. `ring_um` keeps
   the pixels outside `zone_visible_<slab>` and within that distance of it.
5. *Added policies*: what the policies of `add` choose, each by its own record, is drawn with
   the rest, as this policy draws.

`POLICIES` holds five records, and `POLICY_EVIDENCE` says of every number of each where it comes
from:

| Policy | The label set whose graders it imitates | Slab | Rule | The numbers that are to be fitted |
|---|---|---|---|---|
| `policy_all` | the traced regions of Giarratano et al. (2020) | `superficial` | every vessel that stands clearly above the mean of its picture, as wide as it is expected to look near its ridge | `level` 1.1 standard deviations, `expected_level` 0.91: chosen (below) |
| `policy_large` | the large-vessel labels of OCTA-500 (Li et al. 2024) | `all` | arteries and veins from one lumen on, whether seen or not, as strokes whose width follows the lumen | the cut `lumen_um` 18.2 um and the stroke (18.89 um, 0.904), with a margin of 0.51 pixels |
| `policy_thick` | the thick label of ROSE-1 (Ma et al. 2021) | `superficial` | whole arteries and veins from a lumen on that are seen, as wide as they are expected to look | `lumen_um` 9 um, `expected_level` 0.5 |
| `policy_thin` | the thin label of ROSE-1 | `superficial` | lines one pixel wide along the whole vessels that stand clearly above the noise, and along those of the thick label | `level` 2.0 |
| `policy_deep` | the labels of the deep pictures of ROSE-1 | `deep` | lines one pixel wide along the clear whole vessels of a ring about the avascular zone | `level` 1.5, `ring_um` 250 um |

**No rule of a label is calibrated.** Two numbers of `policy_all` were chosen so that it marks as
much as its rater (below). The four other records carry the tag "start": none of their numbers has
been fitted for this chain, and none has been used to train a method. The cut and
the width curve of `policy_large` are those of a calibration that was made for the pictures of
another renderer, and the rule is one that has to be calibrated again for every chain:
`CALIBRATIONS` holds the calibrations that were run for pictures of this chain, and it is empty,
which the README of every data set says of its large-vessel labels (13.8). Three of the numbers
rest on measurements over all pictures of their label sets, test parts included, and say so
(`level` of `policy_thin`; `level` and `ring_um` of `policy_deep`): they stand as start values
until they are measured again on the training parts alone
([validation.md](validation.md), section 1). How much the labels of the other
policies mark has not been held against the labels of the public sets.

**Known limits of the labels.**

- *A vessel is in the labels of the slab that holds it.* 13.10 has how much of the beds lies in
  either slab of `plex_3mm_matched`. Where a slab ends, a capillary that goes on to a deeper bed
  ends as well, in the label as in the picture, and one that winds about the bound is in pieces.
  Where the numbers of a preset are replaced so that tissue lies between two slabs, a vessel in it
  is in `lumen_<slab>`, `centreline_<slab>` and `visible_<slab>` of neither, as it is in neither
  picture, and in no policy label of the two; the labels of the slabs `all` and `retina` have it,
  and those that name no slab (`bed_<n>`, `lumen_<kind>`, `calibre`, `centreline_kind`). Where two
  slabs overlap, a vessel that lies in both is in the labels of both.
- *The bounds of a slab do not follow a displaced B-scan*, in the labels as in the acquisition:
  a displaced A-scan reads the lumens of another place in the depth cells that the slab has
  where the A-scan stands in the picture. Where the layers of the retina are tilted and a B-scan
  is displaced far, a vessel near a bound of a slab can be on the other side of it in the eye.
- *Lines follow the first volume.* On a device with two volumes a line, a stroke and a calibre
  are drawn as the first volume read; where `doubling_um` is above 0 the picture shows the
  vessel a second time, at half weight, where no line is. With a drift that is nearly everywhere,
  by the distance of two walks.
- *The thinning.* Where several vessels cross in one place, a thinning that breaks no line can
  leave a block of two by two pixels, and it can take the last pixel of a line that ends at a
  break of the picture.
- *Whole vessels are drawn through what a scan took away in places.* A policy that keeps or
  drops whole vessels asks the whole vessel: one that is seen along most of its course is drawn
  through a dark line, the band of a blink or a shadow, as it is drawn through the dark
  stretches that the speckle leaves, where a policy that asks piece by piece or pixel by pixel
  marks nothing. Whether the graders of a label set do the same has not been measured.
- *Bright lines and what the software takes away are not followed.* The labels do not follow the
  bright lines of a scan, which lift tissue and vessel towards free flow alike and are marked by
  `bright_lines`, nor what the software of a device takes away after the composition (row offsets,
  by either `row_offset_rule`, a local background and a wide one, whether of the picture as it
  is, held at `background_most` or counted from `background_from`, and those that a slab
  without its projections loses in their place, `removal_background` and `removal_wide`).
  Under a preset that takes much away that is no small part. In the picture of
  `plex_3mm_matched` 0.20 to 0.22 of the pixels of `visible_superficial` are black, 0.21 to
  0.23 of those of the deep slab, 0.29 to 0.30 of those of the two others and 0.12 to 0.14
  of those of `policy_all`; under `plex_3mm_export` it is 0.14, 0.10 to 0.11, 0.14 to 0.15 and
  0.10, and under `plex_3mm` 0.003 at the most (six nominal scans, two each of three eyes with side
  trees). Such a pixel lies in a stretch without a red cell, or where the speckle leaves little of
  the vessel, or where the display takes away as much as is there. Of the whole superficial picture
  0.41 to 0.43 of the pixels are black under the first of these presets and 0.27 under the second,
  and of the deep one 0.53 to 0.58 and 0.24 to 0.25. The row of every scan of a data set has the
  share of each slab.
- *`policy_all` marks as much as one rater, under one preset.* Read at 304 pixels, the labels of
  superficial pictures under `plex_3mm_export` cover 0.455 of the pixels, with 26.8 mm of line in
  a mm2, 17.0 um wide, on the six eyes on which its two numbers were chosen, and 0.433, 25.9 and
  16.8 on six others; the rater of the 21 traced regions has 0.434, 26.06 and 16.7, on another
  device. That says how much is marked, not that the same vessels are. On three of the six others it
  covers 0.38 to 0.43 under `plex_3mm`, 0.42 to 0.48 in thinner lines under `plex_3mm_matched`, and
  less than half as much as the rater under the presets of 3 mm of the two other devices. With its
  numbers of before, 0.7 and no level, it marked 0.71 to 0.73
  ([validation.md](validation.md), section 7.14).
- *What two rows both read is drawn on both.* Where the walk of a drift goes back, two rows read
  the same fine rows of the eye, up to three, and a line that lies there is on both, in the label
  as in the picture. In a picture with more pixels than A-scans the end of a vessel in such a
  strip can stand a second time as a speck of a pixel: of a superficial slab of 3 mm at 1,024
  pixels under `plex_3mm_matched` the centre lines fall into 79 and 101 parts in two scans, and
  into 71 at rest, and under `plex_3mm_export` into 89 and 110, and into 74 at rest (one eye with
  side trees).
- *How often a thin vessel is dark hangs on where it lies between the rows.* The chain counts
  the looks of blood by which a vessel has its gaps at the A-scans (13.5), so a level capillary
  half way between two rows has more of them than one on a row. With the gaps `looks` 0.578,
  `power` 1.63 and `left` 0.0293, a beam of 12.3 um and A-scans 10 um apart the share of its
  places in a gap is 0.52 and 0.28 for a lumen of 5 um, 0.34 and 0.13 for 6.5 um and 0.17 and
  0.04 for 8 um. A capillary of 5 um that runs 4 degrees off the rows is beaded so with the
  period of the raster, 14 A-scans: in the mean of 60 scans 0.48 to 0.74 of its ridge is left
  along its course, where the label, which counts the looks on the fine grid, expects 0.71 all
  along. In an eye it is less: for capillaries of 6.25 to 6.75 um in fields of 3 mm of three
  eyes with side trees the share at the middle of a piece is 0.07 to 0.08 in the median, and
  among those within 20 degrees of the rows 0.10 to 0.11 at 4 to 5 um beside a row and 0.08 to
  0.09 on one.
- *The gaps of a scan are in no label*, but for the level of `policy_all` (above). A label of a
  preset with `gaps` knows how much they take of a vessel on average. Where a vessel shows a gap in
  one picture, the label goes on. And where the gaps take so much of a vessel that its mean lies
  below the level, `visible_<slab>` has nothing of it, though the vessel can stand above the level
  between its gaps: a vessel of 6 um under strong gaps (`looks` 1.6, `left` 0.2) on `plex_3mm` was
  not in the label and stood above the level at 0.42 of the places along its axis in ten scans.
  There the label is not the most that the scan can show, and its entry in the data dictionary says
  so.
- *The share of a gap is counted a little otherwise than in the chain.* With a soft edge the mean
  of a gap is not quite the share of the places (0.0525 for a share of 0.05 and an edge of 0.6).
  The 3 x 3 A-scans of a label are those of the eye: beside a displaced B-scan the chain takes
  those of the picture, and on the outermost line of A-scans of every scan the chain has none
  beyond the picture, where the label has the blood that the fine grid holds there. On the little
  eye of the tests, scanned on `plex_3mm` with strong gaps (`looks` 1.6, `power` 1.5), the share
  of the places in a gap differs between the two by up to 0.27 on that line and by 0.09 at the
  most inside it.
- *The fovea of the zone is not displaced.* A zone is grown from the centre of the fovea at its
  own place in the picture, also where the A-scans about it read beside theirs.
- *A piece is asked at its middle.* A piece reaches a slab by the depth cells at the A-scan that
  holds its middle, which a piece of more than 15 um can leave along its course
  (`segments_over_15um` of a scene counts them: 2,766 of the 84,111 pieces of the scene of a
  field of 3 mm at the fovea of one eye of the model, 13.10).
- *The ridge of a thin vessel does not know where the vessel lies between the A-scans.* The
  labels smooth what they expect on the fine grid, so the ridge that they expect of a vessel
  is one number along its course; the picture is sampled at the A-scans and then smoothed. For
  a capillary of 6.5 um the expected ridge is 0.93 to 1.19 of the ridge of the picture on
  `angiovue_3mm` and 0.90 to 1.26 on `triton_3mm`, by where the capillary lies between two rows
  of A-scans; for a vessel of 12 um it is 0.98 to 1.11, and for one of 40 um within 1 %. A
  vessel near the level is therefore in a label or out of it by its expected ridge, and not by
  where it lies between the rows. How many pixels of a policy label hang on that is for the fit
  of the policies to measure.
- *A tail by the calibre is weighed after the smoothing.* With the form `tail_by_calibre_um`
  the labels multiply the smoothed expected value of the cells above a slab by the weight of the
  tail, where the chain smooths the weighted tail: a difference of the same 5 to 10 %. With one
  weight for every tail the two are the same.
- *What a slab loses is expected too large under a wide vessel.* With the form `removal_loss` a
  label takes the loss of the expected value of the vessels above, and the plateau of a wide vessel
  stands above one V at some A-scans, where the loss does not grow any more, and below it at
  others, where it is less. Under a level vessel of 60 um the scans of three presets with a loss of
  0.5 lose 0.93 to 0.96 of the share that the label takes on the axis of the vessel and 0.90 to
  0.98 of it at its edge (the mean of 60 scans each, on straight vessels in a flat retina). And how
  much one scan lost at a place, and how grey it is there, is in no label: the record of its shot
  has both (13.5).
- *The white of a display is asked of no vessel.* Where the copy of a vessel above and what stands
  on it are shown at the white, vessel and ground are alike in the picture, and `visible_<slab>`
  has the vessel. It was looked for once, under `plex_3mm_matched`, when that preset had a copy (it
  has none now, 13.3) and before the superficial bed with side trees got its present numbers: in
  three nominal scans each of the fields of 3 mm at the fovea of the eyes 12 and 2001 with side
  trees the copy had 0.08 to 0.12 V at the most, and half of its most or more at 0.2 to 1.2 % of
  the pixels of the deep picture. Of those that no visible vessel has none was white, and 25 to 42
  % were black, because the display takes a local background away.
- *The removal is an event of a scan.* The label asks whether the expected ridge of a vessel
  stands above what the removal compares it with. The chain compares the speckled flow with the
  speckled tail at every A-scan, and the largest of a few looks lies below its mean in more
  than half of the scans. On three stand-in networks the removal takes the flow of the deep
  slab in half of twenty scans or more at 0.6 % of the A-scans, and the deep label draws 70 to
  76 % of those pixels: about 0.4 % of the pixels of a deep picture carry the label of a vessel
  that most scans do not show.
- *Under a deep shadow little is left of what a scan can show.* Under the shadows of floaters
  that are deeper than half a decade, on `plex_3mm`, 27 % of the visible pixels and 6 % of the
  capillary pixels are left.
- *What a scan can show is wider than a picture cut at the same level.* The expected footprint
  of the vessels is 6 to 10 % larger in area than what stands above the level in a picture. In
  the deep slab of `angiovue_3mm`, on two stand-in networks, `visible_deep` marks 0.504 and
  0.548 of the pixels where 0.489 and 0.533 stand above the noise in half of twenty scans; 9 %
  of the labelled pixels do not stand above it (2 % in the superficial slab), and the two
  agree with a Dice of 0.92 ([validation.md](validation.md), section 7.4, has the bound that a
  test holds).

**Known limits of the truth in depth** (13.12), which is a label of a scene. A size below is of
the eyes of the model where it was measured on them: on the eight scenes of the eyes 2001 to
2008 that one run of `octa_dataset` wrote on one machine (3 mm at the fovea of two eyes, 3 mm on
the nerve head of one and 3 mm temporal of the fovea of one, with `plex_3mm`; 6 mm at the fovea
of two eyes with `plex_6mm` and of two with `angiovue_6mm_hd`; 33 scans as the randomiser draws
them), and for the reach in depth and the crossings also on the 24 other fields of these kinds
of the same eight eyes, drawn without a data set. All of them were built without side trees.
What holds for these eight eyes is not shown for another. The eight scenes were counted once,
on the eyes that these seeds gave before the template of the growth engine leaned (4.2), so every
one of them is another network when it is built now. With the engine of then one would be another as
well: the scene of 6 mm at the fovea of eye
2006, with `angiovue_6mm_hd`, held a capillary of the nerve fibre layer whose two ends were
joined to one node (23 pieces, 0.26 mm), which is none since (12.9), and the sizes below were
counted with it. Every other size is of tubes that a test plants, of the stand-in networks of
the tests, or of six prototype networks of 3 mm fields that are not part of the package and were
drawn while the rule was designed, and says which.

- *A lumen that passes between the sample lines is not in `lumen`, and is still on the centre
  line.* With lines 2.5 um apart that can be a lumen thinner than 3.5 um that runs along the beam,
  or thinner than 2.5 um that is level. A chord of less than one step of depth is none either: in
  three of the prototype fields 79 to 115 of 337,000 to 407,000 lumen voxels lose their lumen to
  that rounding, and none gains any. `pieces_without_a_line` of the row of a scene counts the
  pieces over the field that no line meets: none in the eight scenes of the eyes 2001 to 2008
  without side trees, whose thinnest capillary lumen is 3.1 um. With side trees fields of 3 mm at
  the fovea of eleven eyes have none either, of 126,500 to 174,700 pieces, and every voxel on their
  centre lines has lumen: their thinnest vessel has 3.1 to 3.7 um, and none of the two deeper beds
  has less than 5.5 (12.15). Without side trees a thin vessel is still missed in single voxels: in
  samples of four of those eight scenes, held against a lattice of points 0.5 um apart, 0.06 to
  0.61 % of the lumen of the capillaries lies in voxels in which the file has no lumen, because no
  sample line meets it there. `vessel` marks such a vessel by its centre line.
- *`piece` follows the sample lines, not the box of a voxel.* A piece whose lumen reaches a voxel
  between its lines is not named there: in 294 of 2,000 lumen voxels of one prototype field,
  asked with an earlier form of the rule, another piece was the widest that reaches the box.
  `kind`, `bed` and `calibre_um` follow `piece`.
- *A sum of `lumen` over the voxels of a label is not the volume of a bed or of a kind.* The
  wider vessel has the voxel, so the thinner loses lumen to it. Over the voxels of one bed,
  against the same bed drawn by itself: 0.90 to 0.93 for the bed of the nerve fibre layer in
  the six prototype fields, and in the four scenes of a data set of the tests 0.94 for bed 0,
  1.00 for bed 1, 0.95 for bed 2, 0.97 for bed 3 and 0.85 to 0.89 for the vessels between
  beds. The row of a scene holds the volume and the length of every bed and kind drawn alone.
- *The faults of depth of a network are shown and counted, not mended.* An artery and a vein
  that run through each other are one lumen with both bits in `kinds`
  (`lumen_units_artery_and_vein`: 0.01 to 0.05 % of the lumen of arteries and veins in the seven
  of the eight scenes that lie away from the nerve head and 1.7 % in the one on it, where the
  trunks of the two trees lie through each other; 0.13 to 0.27 % in prototype fields); a
  crossing can show the other order than the eye planned, or lumens through each other at the
  crossing point (of the 566 crossings that the networks of the 32 fields of the eight eyes
  list, 45 and 4, and 37 of the 45 on the nerve head); lumen of a bed outside its layer is
  counted by layer (`lumen_units_by_bed_and_layer`: 14.5 to 22.6 % of the lumen of the nerve
  fibre bed below the second surface in the six scenes at the fovea and 3.6 % on the nerve head,
  where the six prototype fields had 20.6 to 23.0 %); and the voxels with lumen are counted in
  every layer with the vessel that has each, the drawn arteries and veins apart from the vessels
  of every bed that are not drawn (`voxels_drawn_and_beds_by_layer`), which tells a drawn vessel
  below the inner nuclear layer, a superficial capillary below the inner plexiform layer and
  lumen below the outer plexiform layer, where a retina has no vessel. In the eight scenes
  53,197 of the 1,813,627 voxels of the drawn vessels lie below the inner nuclear layer, 47,731
  of them in the temporal field of eye 2001, and 18,413 of the 6,231,665 voxels with lumen below
  the outer plexiform layer, 94 of those at or below the surface of the pigment epithelium, all
  94 in that field ([section 10](#10-known-differences-from-real-eyes), point 6 of its capillary
  beds); no voxel with lumen lies above the inner surface, none of the intermediate or of the
  deep bed outside its two layers, and in the six scenes at the fovea none more than 15 um
  inside the outline of the avascular zone. Two capillaries, or a capillary and a wide vessel,
  through each other are one lumen in a drawing, as at a junction, so they are counted on the
  graph of the network (`truth.through_each_other`, 13.12): the pairs of pieces without a node
  in common whose axes cross in the plane over the field with their lumens through each other
  there (`pairs_through_each_other`), and the length of the vessels that are not drawn inside
  the lumen of a drawn artery or vein, without the first stretch of a vessel that leaves a drawn
  one (`length_mm_in_drawn_lumen`): 160 to 748 pairs a scene and 3,720 in the eight, and 0.6 to
  37.6 mm a scene and 100.0 mm in the eight, of which the temporal field of eye 2001 has 37.6.
  The two counts say how many and how long, not where. Not counted: two vessels that run inside
  each other without their axes crossing in the plane, where neither is drawn and they are not
  an artery and a vein.
- *A tube along the beam is counted by whole sample lines.* A lumen of 6 um that runs along the
  beam on lines 2.5 um apart has 4, 5 or 6 lines inside it by where it stands between them: 0.88,
  1.11 or 1.33 of its volume, and never within a tenth of it (13.12 has the table, whose least
  and greatest numbers are those of 256 places a side between the lines and no bounds). A bed is
  not off so: its voxels hold the volume of the union of its tubes within 1 %. The capillaries
  of an eye are not all as wide as those 6 um: in the eight scenes of the eyes 2001 to 2008 the
  median capillary lumen is 6.1 to 6.9 um, 18 to 46 % of the capillary length of a field is
  thinner than 6 um, and the thinnest lumen has 3.1 um, for which the 0.88 to 1.33 are not the
  worst case (13.12 has a lumen of 4 um).
- *The centre line may mark a voxel that an axis only touches at an edge.* Where an axis passes
  through an edge or a corner of a voxel, or within a last digit of one, the voxel beside it may
  be marked, and one that the axis passes for less than a last digit of its length may not be.
  Of the 116 voxels that nine planted axes through edges mark, 2 are only touched. In a network
  it arises by chance only, because coordinates are not round.
- *The two lines that find the voxel of a place compute in mm* (`origin_mm`, `step_mm`), in
  which 0.005 and most pitches are no binary fractions. For a place on a face between two
  voxels, or within a last digit of one, they may give either neighbour: of the 63 faces between
  the cells of the standard depth axis the second line puts 5 into the cell above. The raster
  itself decides in um and in whole steps, and nodes do lie on faces.
- *From the files of an eye that is written as a left eye the lumen label of a slab is had
  within a millionth, not to the bit.* The line of the README that makes `lumen_<slab>` from the
  cover of the cells takes the mean of the sixteen fine pixels of an A-scan in the other order
  along a row there: a largest difference of 1.19e-7, in 230 to 618 of the 10,000 pixels of a
  slab of a data set of the tests, and of 1.8e-7 in the scans that did not move of the six of
  the eyes 2001 to 2008 that were written as left eyes. For an eye that is written as it is, the
  line gives the label to the bit, as it did for the two others.
- *A unit of lumen is a share of a voxel, and a voxel of another pitch has another volume.*
  Units of two scenes are summed only where their A-scans lie equally far apart; a volume is
  summed in mm^3, with the voxel of each scene, as the README of a data set does.
- *What a scan could show lies on the depth axis of the truth, and a scan can show flow beyond
  it.* The axis holds every lumen over the field. The scene of the instrument reaches eight
  A-scans further, and the beam of an A-scan at the border, like an A-scan that was displaced,
  reads a vessel beside the field: where that vessel lies above or below the axis, `shown` leaves
  its depth cells out. `voxels_shown_outside_axis` of the row of a scan counts those voxels
  (`truth.shown_beyond`): a planted capillary 12 um beside the border of a field of 100 A-scans,
  at 330 um or at -45 um, costs 200 of 1,000 shown voxels, and at 30 um beside the field none.
  In an eye it needs lumen above -20 um or below 300 um beside the field and none over it: none
  of the 33 scans of the eight scenes of the eyes 2001 to 2008 has such a voxel, and how often
  it arises in other eyes is not known.
- *The shifts of a scan stand in two frames.* `truth.volume` takes the shifts of a volume of a
  scan in the frame of the eye, and the file of a scan of an eye that is written as a left eye
  holds them turned: its columns the other way round, the x of a shift with the other sign. Given
  as such a file has them they draw another truth, and nothing can refuse them, because the two
  are shifts of one shape: in the displaced A-scans of a scan of a data set of the tests more
  than half of the voxels with lumen then part from what the scan read. `truth.flipped` of the
  arrays of the file gives the shifts of the eye (13.12).
- *The truth is no model of the nerve head.* The vessels that a network has on the nerve head
  are tubes as any others, and the truth draws them where they lie, also where they lie through
  each other: section 10 has the sizes on the eyes 2001 to 2008 (the lumen that arteries and
  veins share there, and the crossings in another order than the eye planned). A field on the
  nerve head needs more depth cells than the standard axis has, 96 in five of the eight eyes and
  112 in three at 3 mm, for lumens that reach 433 to 510 um below the membrane. The measures of
  its truth were the largest step of its scene while a drawing of theirs named the piece of
  every voxel, and are not since they draw the lumen alone (13.11, which says which step is the
  largest in the scenes on a nerve head that were measured since). A label about the disc is not
  to be used as the truth of an eye there, which the README of a data set says. Known, counted
  and not mended.
- *`shown` laid on the truth as a mask takes the lower part of every wide vessel.* By the rule
  of the instrument an A-scan sees the first `looks_max` looks of blood and no more (13.5), so a
  scan shows the upper part of a long column of lumen. Of the voxels of the hard label, a scan
  that did not move could not have shown 0.8 and 3.3 % in the two scenes of 3 mm at the fovea of
  the eyes 2001 to 2008, 1.5 to 13.6 % in the four of 6 mm, 33 % in the temporal field and 49 %
  on the nerve head, where the vessels are wide (one scan a scene, by the line of the README;
  prototype fields of 3 mm at the fovea had 0.9 to 2.5 %). Every such voxel lies under a shown
  voxel of its own A-scan, with 11 to 17 voxels with lumen above it in the median where a shown
  voxel has 2 to 4.

**What is refused.** `labels` raises `ValueError`, with a sentence that names the entry, for
what is no scene and no shot, for a shot that is no scan of the scene (`check_shot`, 13.5), for
a slab that the preset does not have, and for a smoothing of more than 256 pixels of the picture,
along its rows or across them, or a beam with a sigma of more than 256 fine pixels, which an
acquisition does not take either. It refuses a shot whose record does not say what happened in its
scan as an acquisition writes it: without the shifts, the events and the blinks of every volume of
the preset, without the strips of the merged picture or without one of its maps, with a shift that
reads beyond the fine grid of the scene, and with lists of dark lines and blinks that say another
thing than its maps, for then the labels would lie beside the picture without a word. Of the
policies it refuses one that is no record or stands under the name of another label, one whose slab
was not asked for, one that adds a policy that was not given, one whose stroke is wider than the
picture, one that counts its level in standard deviations of a picture that the shot does not have,
one that keeps or drops whole vessels in a network whose pieces of the beds have no strand, and
every policy in a scene of a network from before the exchange format had a version (`policies=False`
gives the other labels).

### 13.8 The data set command (`dataset.py`, `octa_dataset`)

    octa_dataset OUT --eyes 0-9
    octa_dataset OUT --eyes 0-99 --presets angiovue_3mm,plex_3mm --fields fovea --networks DIR
    octa_dataset OUT --finish

**The eyes are all that a run has to be told.** Without `--presets` it takes `plex_3mm_export`,
without `--fields` the field about the fovea, and an eye that it grows has side trees and the
layers that belong to them (12.15). The three belong together: that preset was fitted on eyes with
side trees, and the vessels were chosen in pictures that it drew ([validation.md](validation.md),
section 7.12). Its pictures are meant to look like the files that a device saves. For the same eyes
as articles print them `--presets plex_3mm_matched` takes the other preset that belongs to side
trees, and `--presets plex_3mm_matched,plex_3mm_export` makes a scene of each. A params file with
`side_trees: 0` under `capillaries` gives the grown bed. This is the default of a data set alone
(`write_dataset` and `scene_of` have it as well): the parameters of the beds have `side_trees` 0.
`run.json` says under `params` what was built, also where nobody gave it, and a data set of grown
eyes whose `run.json` does not say it was begun by other code and is not closed.

For every eye, every field of view and every preset the command builds one scene and writes the
files of its network, its truth in depth and the depth cells of the instrument over its field
(13.12). It then draws the settings of its scans with the randomiser (13.6), takes the scans and
writes, for every scan, the exported picture of every slab, the labels of the shot and what the
scan could show in depth. `write_dataset(out, eyes, presets, fields, ...)` is the command from
Python, `finish_dataset(out)` its closing step, and `scene_of(eye, field, preset, ...)` gives the
scene of one eye, field and preset in memory, as a run builds it.

**Where the vessels come from.** A scene is made of a network of the exchange format: the vessels of
one field of one eye with their depths, and the surfaces between its layers. **A run that is given
no networks grows its eyes.** The eye of a number is the eye of that seed: the growth engine grows
it (`plexus.run`) and the vessel geometry draws it (`network.vessel_network`, whose node table
carries how the eye was made); its plan is made once (`wiring.eye_plan`, 12.6), and every scene asks
the capillary model for a network of its own (`capillaries.network`, 12.11), because the side of a
network is the field of its preset and its centre holds the fixation offset of its scene. The
sections `plexus`, `geometry`, `layers` and `capillaries` of a params file give other parameters of
the eye and of its beds, and the section `presets` other numbers of a preset, field by field also
inside its records. The four records of a form (`gaps`, `uneven`, `veil` and `sharpness`) are given
whole for a preset that has none, and null in the place of one, as in `gaps: null`, takes it from a
preset that has it. With `--networks` the command reads the networks of a directory instead, for
every scene the four files whose names begin with `e<eye>_f<field>_p<number of the preset>` or,
where there are none, with `e<eye>_f<field>`; the four sections of the eye are then refused, because
they would act on nothing. `--legacy-networks` reads networks of before the exchange format had a
version (13.2), of which no label of a policy and no harness folder is made, and no network file, no
truth in depth and no table of scenes or of crossings is written: such a network cannot be saved as
one of the format and has no layer file of eleven surfaces. Nearly every data set of the tests is of
networks that stood in for those of an eye, and so are the data sets whose cost 13.11 gives, but for
those of its paragraph on eyes that the command grows and of its table of eight scenes of eyes of
the model. Three tests make a run with the growth engine and the capillary model themselves. One
grows one eye of a coarse plexus, with one scan on a pattern of 100 A-scans over 1 mm: it holds that
the network of its scene, as the run writes it, is one of the format, of that eye and in the field
of its scene, that every slab has its picture and the scan its labels, that the data set fits its
data dictionary, that its truth volume is the rule of the tubes applied to that network, drawn again
from its files, with the numbers of the row of its scene, that the lines of code of its README on
the truth run as they are written, and what the data set says of where its eye comes from, and it
measures nothing else of a picture or of a volume; its params ask for a bed without side trees. A
second writes the data set of one scene as the command does, in a process of its own: the nerve head
of eye 2003, with side trees and with one scan on the largest pattern that a data set takes. It
holds that the run stays within the memory of the machine, with counts of its rows that say what was
run, and measures nothing of a picture or of a volume. The third grows the eye of the first with
side trees, on its plexus with a small fine mesh and on its pattern, and holds what the paragraph on
a network with side trees says of it, below. The other tests of such a run put a stand-in in the
place of the growth engine and of the two modules that build a field, which counts what a run asks
of them.

**An eye that is grown is scanned without a solved flow.** The solve of the capillary model
is a diagnostic of a build and not the blood of an eye (12.12), and no picture, label or data
set is made with its speeds: the command builds the field of every scene with `flow=False`,
every vessel is then rendered with its full signal, and `--flow` without `--networks` is
refused. `--flow` says that the networks that are given carry a solved flow, and without it
none may carry one. What the description of a network says of its flow decides, and where it
says nothing, whether a piece has a speed. Every scan of a data set shares that choice. A
piece is rendered by its speed whatever the description says of a solve (13.4): in a network
with a solved flow a piece without a speed gives its full signal and a piece at rest none,
and the README of a data set counts both.

**What is written** (format version 1, `dataset.FORMAT_VERSION`):

    run.json                    the settings that every scan shares, and their digest
    scans/<id>.json             the row of one scan, written last
    times/<id>.json             the seconds that the steps of the scan took; in no table
    images/<slab>/<id>.png      the exported picture of a slab, 8-bit grey
    raw/<slab>/<id>.png         the same before the removal of projections, where there is one
    labels/<id>.npz             every label of the scan on the grid of the picture
    labels_fine/<id>.npz        the labels on the fine grid (--fine-labels)
    labels_png/<name>/<id>.png  the labels of truth values and codes as pictures (--png-labels)
    networks/<prefix>_nodes.parquet, _segments.parquet, _layers.npz, .json
                                the four files of the network of a scene, always
    truth/<prefix>.npz          the truth volume of a scene (13.12)
    cells/<prefix>.npz          what the depth cells of the instrument hold over the field, and
                                the cells of every slab
    scenes/<prefix>.json        the row of one scene, with the rows of its crossings; written
                                last of the files of a scene
    shown/<id>.npz              what one scan could show in depth, and where each of its
                                A-scans read

    and by the closing step:

    scans.parquet               one row per scan
    eyes.parquet                one row per eye
    scenes.parquet              one row per scene
    crossings.parquet           one row per crossing of an artery and a vein in the field of a
                                scene
    dataset.json                presets with their evidence, policies, counts, the harness split
    labels.json                 the data dictionary of the labels
    volumes.json                the data dictionary of the volume files, for a program
    harness/<preset>__<slab>/   pictures and labels in the layout of an evaluation harness
    DATA_DICTIONARY.md          every file, column, picture, label and array of a volume
    README.md                   what the data are, and what they are not

No option leaves the network or a volume out. A run of `--legacy-networks` writes none of the
files of a scene, no `shown/` and neither of the two tables of the scenes and of the crossings,
and its data dictionary describes none of them. Among the seconds of `times/<id>.json` are
`truth`, the time for the files of the scene of the scan (about 0 for a scene that had its
row), and `shown`. A data set so has about 9 files for every scan of a preset with four slabs
and 7 for every scene.

`<prefix>` is the name of a scene, `e<eye>_f<field>_p<number of the preset>`, and `<id>` is
`e<eye>_f<field>_p<number of the preset>_s<scan>`: the eye padded with zeros to `eye_digits`
digits (by default those of the largest eye of the command that begins the data set, 5 at the
least; `--eye-digits` gives another number, and one that an eye of the command does not fit in
is refused), so that names sort by eye; the field as `fovea`, `disc`, `temporal` (4.24 mm
temporal and 4.24 mm superior of the fovea, for a preset of 3 mm) or `c<x>_<y>` with the signed
whole micrometres of a centre given in mm; the number of the preset, its place in
`presets.PRESETS`; and the scan in three digits. The row of a scan (`scans.parquet`) holds its
names and its seed, the field and the centre of its picture, its fourteen settings, the events,
strips and blinks of its motion as they were drawn, `limited` (the A-scans whose displacement
the reach cut), the unit V, the white and the beam of the scan, the counts of its scene and, for
every slab, how much of the field lies over lumen, how much of that lumen no A-scan sees and how
much of what `visible_<slab>` marks is black in the exported picture (`visible_black_<slab>`:
pixels with the grey of a place without any signal, which is 0 but in a scan whose black lies
below 0; empty where the label marks nothing). With the truth in depth it holds the name of its
scene (`scene`), the A-scans that read another place than their own in a volume of the scan
(`a_scans_displaced`), those of which a fine pixel was read beside the field, which no file
holds (`a_scans_beside_field`), the voxels in which the scan could have shown flow
(`voxels_shown`), and the voxels in which it could have shown flow in depth cells of the
instrument that the volumes of its scene do not hold, which its file under `shown/` leaves out
(`voxels_shown_outside_axis`: 0 in nearly every scan, 13.12; both are -1 in a run of
`--legacy-networks`). The row of an eye (`eyes.parquet`) holds what the description of its
networks says of it: its seed, its landmarks and its traits.

The row of a scene (`scenes.parquet`, 67 columns; `scenes/<prefix>.json` holds the same and, under
`crossing_rows`, the rows of its crossings) says what the scene is of and gives the grid of its
volumes: the centre of the field at full precision, the A-scans, their distance and the pixels of
the pictures (`pixels` is another number than `a_scans` where a preset exports another grid), the
depth axis (`first_cell`, `cells`), the sample lines (`lines`) and the six numbers of `origin_mm`
and `step_mm` of the truth file. It holds the numbers of that truth: the voxels with lumen, of the
hard label and on a centre line, the first and the last plane with lumen, the voxels of two kinds,
of two beds and of an artery and a vein, the centre-line voxels below half lumen and without lumen,
the pieces that no sample line meets, the units of lumen in all and in the hard label, the volume
and the length of every kind and of every bed drawn by itself, the lumen that arteries and veins
both hold, the lumen of every bed in every layer (five lists of twelve whole numbers, as JSON text),
the voxels with lumen in every layer by the vessel that has each (`voxels_drawn_and_beds_by_layer`,
six such lists: the drawn arteries and veins, then the vessels of each bed that are not drawn), the
pairs of pieces of the network whose lumens lie through each other where their axes cross and the
length of the vessels that are not drawn inside the lumen of a drawn one
(`pairs_through_each_other`, `length_mm_in_drawn_lumen`; 13.12), where the truth and the cells of
the instrument part (`voxels_truth_only`, `voxels_cells_only`), six counts of its crossings (all of
them, those with the artery above, those in another order than the eye planned, those whose lumens
lie through each other, those without two pieces and those whose two axes have one depth, so that
the vein above is had by subtraction), and `truth_sha256`, the SHA-256 of the names, types, shapes
and bytes of the arrays of the truth file. The row of a crossing (`crossings.parquet`, 16 columns)
holds the place as the description of the network lists it, the A-scan of the volumes that holds it,
the order that the eye planned (`artery_on_top`), the two drawn pieces whose axes cross nearest the
place, the depth of each axis there and the two calibres, the gap between the two lumens along depth
(`gap_um`, below 0 where they lie through each other) and which of the two is on top in the volume
(`artery_above`: 1, 0, or -1 where no two pieces were found or the axes have one depth). No column
of the four tables holds a time, a path or a date.

**Seeds.** Every random number of the command comes from `numpy.random.SeedSequence([seed,
DATASET_STREAMS[name], eye, ...])`, with three streams, 7101 to 7103: the seed of a scan
(`scan`: then the three numbers of the field, the number of the preset and the number of the
scan), the fixation offset of a scene (`fixation`) and the side of an eye (`side`). So a scan
does not depend on which other eyes, fields or presets a command names, or in which order.

**Fixation and side.** A real picture is not centred on the fovea to the pixel, and half of all
pictures are of left eyes. The centre of a scene is the centre of its field plus an offset of
two normal numbers with a standard deviation of 0.12 mm per axis (`FIXATION_SD_MM`), each cut at
0.3 mm and, for a network that is given, at what the margin of the network leaves beyond the
border that the preset reads; the network of an eye that is grown is built about the centre that
holds the offset. The offset is drawn with the number of the preset as well as with the eye and
the field, so the scenes of two presets of one field of one eye have other centres (18 to 358 um
apart for `angiovue_6mm_hd`, `plex_3mm` and `plex_6mm`, at the fovea and on the nerve head of
the eyes 2001 to 2008), and each has a network and a truth of its own. With probability one half
an eye is written as a left eye: every picture and every label of it is flipped left to right as
it is written, and the places of a row stay in the frame of the eye before the flip.
`--no-fixation` and `--no-mirror` switch each off. Neither the spread of the offset nor the
share of left eyes has an entry of evidence: both are assumed.

**Work in pieces.** The unit of work is an eye, and no two eyes write a file of one name:
several commands with eyes of their own may fill one directory at the same time, each with
`--no-finish`. The first writes `run.json`, and a later command is taken only if its settings
have the same digest. A scan is finished when its row exists, and the row is written last: a run
that was stopped is taken up again by the same command, which skips the scans that have their
row. The files of a scene are written before its first scan, in this order: the network, the
truth, the cells, then the row of the scene. The truth is drawn, checked, measured, written and
let go before the cover of the cells is made, which is what keeps the stand-in of the test at
the largest pattern within 2 GB (13.11). A scene is finished when its row exists: a scene
without one is drawn again and its files are written again, with the same bytes, and no scan of
it that has its row is made again. `shown/<id>.npz` is written before the row of its scan. A row
holds no time, so two runs of one data set give the same rows and tables to the byte, and the
same bytes in every file of the truth, on one machine with one set of libraries. The closing
step reads `run.json`, the rows and the truth files, renders nothing and writes what the scans
share; it may be run again at any time, by the version of the package that made the scans. It
refuses a data set in which an eye lacks scans, one whose `run.json` names a preset that this
package does not have, does not hold of a preset what this code records of one (every form among
it) or does not say whether its run writes the truth (other code began it), a row of a scene of
another run, crossings that are not those which the row of their scene counts, a scene that has
scans and no row, and files of a scene without a row. And it computes the digest of the arrays
of every truth file and holds it against `truth_sha256` of the row of its scene: a file that
cannot be read, or that holds other arrays than the row describes, is refused in one sentence
that names the file and says how it is written again, which is to remove the row of its scene,
`scenes/<prefix>.json`, and to run the command that made the data set again. The check of the
data dictionary, which reads the heads of the arrays alone, says the same way out for a truth
file, a cells file or a file of a scan that cannot be read (for the last by the row of its
scan). The digests cost the reading of every array of every truth file, each time the step is
run: 0.15 to 0.2 s for the four scenes of a data set of the tests, 0.34 to 0.38 s a scene for
four stand-in scenes of 3 mm of about 300 A-scans, and 1.2 to 1.9 s for one of 6 mm on 500
(three checks of each).

**The data dictionary.** `TABLES` (the columns of the four tables), `PICTURES` (five kinds of
picture file), `labels.LABELS`, `truth.VOLUMES` (every array of a volume file with its type, its
axes, its unit or its codes, the value without a vessel and its definition), `NETWORK_TABLES`
(every column of the two tables of the network of a scene with its unit and its meaning, and the
keys of its description: the exchange format in the words of a data dictionary, which a test
holds against the columns and the keys of the format, none more and none fewer) and
`other_files` are the one source of `DATA_DICTIONARY.md`, `labels.json` and `volumes.json`.
`check_dictionary(out)` refuses a data set in which a table, one of a network among them, has a
column, a label file or a volume file an array, a type or a shape, or a directory a file that
the dictionary does not describe, or the reverse, and the closing step then leaves the data set
without a README. A volume file is held with the depth cells and the A-scans of the row of its
scene, read from the heads of its members. What something else puts into the directory is named
in a note.

**The harness folders.** `harness/<preset>__<slab>/` holds the pictures of one slab of one
preset with the labels of the policies that belong to it, in the layout of an evaluation harness
that trains a method on the first names of a folder and sets a threshold on the last tenth:
`svc` (the superficial pictures, with the labels of `policy_all`, `policy_thick` and
`policy_thin`), `inner_retina` (the slab `all`, with `policy_large`) and `dvc` (the deep
pictures, with `policy_deep`). The scans of a folder are chosen so that no eye has pictures on
both sides of that cut. A folder is not written where the eyes that are not kept for the
threshold have fewer than nine scans of the preset, where a picture has fewer than 96 pixels a
side, or where a slab or a policy of the folder is not rendered; `dataset.json` and the README
say which, and why. `meta.json` of a folder holds what the harness reads of it (the layout, a
name, the size of a pixel, the device, the slab and the label folders) and, because a folder is
made to be copied by itself, the key `notice`: the notice of its preset where the preset
carries one (13.3), and null otherwise. The harness itself is not part of the package.

**What a data set says of itself.** Its README is computed from the run. It says what the pictures
are (presets, fields, scans, how the scans were drawn, what moved and how many scans had a
displacement cut) and what they are not: pictures of a device or of a person, pictures of disease,
gradings, anything that an ophthalmologist or a trained grader has validated. It prints the 22
sentences of `KNOWN_MISSES`, what the pictures are known not to show as real ones do, and for every
preset of the run its forms, the kinds of its evidence (the numbers of a form that is off have no
entry, which it says; of `plex_3mm_export` how many are of its fit, on what that was made and how
far its scans lie apart), the numbers that the params of the run replaced, and the lines of
`NOT_CLAIMED`, but for those on where a preset cuts its two single slabs (`NOT_CLAIMED_OF_ITS_CUT`)
if the params gave either another bound; it lists the numbers of the randomiser that the params
replaced in the same way. Of the thirty-six forms that are off unless a preset has them (13.3) it
says that they are off in the data set, or which preset has which of them on, with its numbers.
Where one is on it says that what a label expects of a vessel is what the gaps leave of it in the
mean of all scans, that no file holds where the gaps of a scan lie, and what that means for
`visible_<slab>`; that a label lies where the A-scans of its scan read, under a drift as under every
other displacement; and that no label follows the two backgrounds but by the level of
`policy_all`. Of a preset with an `uneven` it
says that every small vessel from the top of the deep slab down gives a share of its signal which is
fixed in the tissue of the eye and says nothing of its blood, that a vessel which is too faint to
stand above the noise is not in `visible_<slab>`, and that no file has the shares. Of one with a
`sharpness` it says that a share of the flow is spread over the places about it, more at some rows
and places of a scan than at others, that `visible_<slab>` has fewer of the fine vessels there, and
that no file has the share. Of a preset with `removal_loss` it says where a slab loses a share of
its flow, that its labels go by what is expected to be left of the vessels, beside the noise that is
expected there, and that no file has what one scan lost; of one with `removal_even` that a share of
it comes back as a soft grey, which no label marks; of one with `removal_noise` that the noise loses
a level under a vessel above and what is left varies the more, with a `removal_noise_near` less so
where the slab shows little flow of its own, and that the labels go by what is expected to be left;
of one with `noise_beside_flow` that what stands of it is the stronger the more flow the slab shows
about the place, and that no label marks that; of one with `removal_haze` that a soft grey lies
about the vessels above, beside them as under them, and that no label marks it; of one with
`removal_grey` that the grey lies under the vessels of a slab and between them alike, that no label
marks it, and that no file has where it lies in one scan; of either, with a `removal_near`, that it
is fainter where the slab shows little flow of its own; and of one with a `veil` that the grey in
patches is of the tissue and its grain of the scan, and that no label marks it. Of a drift it gives
the steps as the A-scans read them, which are longer than those of its plan (13.5). Of a drift and
of seams it says that no list of a row names the B-scans that they displaced, with the label and the
array that say how far each A-scan read from its place. Of a preset with numbers of a search it says
how many they are, on pictures of which slab, and which others the search held where they are, that
they belong to the vessels with side trees on which they were set, that they are no measurement of
the device, and which other numbers of it a measure of the package read on the rows of published
pictures. It names every policy with its tag (its record is in `dataset.json`), and says of the
large-vessel label that it is not calibrated for these pictures. Four sentences of its section on
the labels follow from the run. It counts the pieces of its scenes that are longer than 15 um in
space, at whose middle a label takes their slab. It says that `visible_<slab>` is of the picture
before its display, gives by preset and slab how much of it is black in the exported pictures, as
the median over the scans of the run, and says why a vessel is black there. For the presets of the
run whose display subtracts row offsets, a local background or a wide one (those of a PLEX Elite),
it says that `visible_<slab>` is wider than what stands above the noise of the exported picture. And
where a policy of the run keeps or drops whole vessels and draws lines or strokes, it says that such
a label runs through dark lines, the band of a blink and shadows, and that the maps `dark_lines`,
`blink` and `reflectance_log10` are there to mask such places. Of the slabs it says how each is cut
and where the cut between the superficial and the deep one comes from. Of a preset to which the
params of the run gave a deep slab that does not begin where its superficial one ends, it gives both
places with the evidence of each, and says that the tissue between the two is in neither, or in
both, and that a vessel there leaves its copy in the deep one. It says when two slabs have one and
the same picture, pixel for pixel, which is no mistake of a file: two slabs of a preset that begin
at one surface and differ in their bottoms alone, as `superficial`, `all` and `retina` of a PLEX
Elite do, have it where neither lumen nor a part of a noise zone nor tissue that a bright line
raises lies between their bottoms. Of the flow it says whether the networks carry a solved one, and
then how many pieces of its scenes have no speed and how many are at rest. Of a field away from the
fovea it says that the report of the capillary beds measured them there in fewer eyes and for fewer
quantities ([validation.md](validation.md), section 3.9), and that nothing of such a picture was
held against a real one. It names the numbers behind its pictures and its labels that rest on a
statistic of a whole label set, test part included, with the consequence: a result on that test part
is not one on unseen data for a method that was trained on the data set. It lists the real data sets
that the evidence of its numbers names, each with its citation and, where the citation does not
carry them, its terms, and says that no picture and no label of a real data set is in the data set.
It gives the lines of code that read a scan and the place of a pixel, and the command that makes the
data set again.

Its section "The truth in depth" is computed from `run.json`, from the rows of the scenes and of
the scans and from constants of `truth.py` and `tubes.lines_inside`, sentence by sentence: how
many scenes there are; the rule, with the sample lines and the step of every preset of the run
and what a lumen of 6 um along the beam is counted as on each distance of A-scans; the voxel of
every preset, how many scenes have the standard depth axis and, of those that leave it, the
cells of each axis and where it begins (of a data set of one scene it says that the one scene
has more cells, and names no others where there are none); how much of the lumen volume the hard
label holds, and that a count of its voxels is no volume; the voxels of two kinds, and that a
sum of `lumen` over the voxels of a bed is not the volume of that bed; what a truth volume is
not (a picture or a volume of a device, a signal, curved as a retina is, wall or tissue, a model
of the nerve head, a grading, held against a real volume); where the truth and the cells of the
instrument part, and for which scenes the largest cover over the cells of a slab is the label
`lumen_<slab>`; the faults of depth of the networks, which the truth shows and does not mend:
the units of lumen in both an artery and a vein, counted for every distance of A-scans of the
run, a table of beds by layers (a row of it is the bed drawn by itself: its capillaries,
arterioles and venules, and for bed 1 every drawn artery and vein as well), the voxels that lie
in layers in which their vessels do not belong, each with the vessel that has it (the bed of the
nerve fibre layer below that layer, the vessels of the superficial bed that are not drawn below
the inner plexiform layer, the drawn arteries and veins below the inner nuclear layer, the
vessels between beds outside the inner retina, and all lumen below the outer plexiform layer and
at or below `z_rpe`), and the vessels that lie through each other, in pairs and in mm, with what
neither count holds; the crossings, with those whose two lumens lie through each other at the
crossing point, along depth, that lumens through each other beside that point are counted with
the faults and not there, and those in which neither vessel is on top where there are some; what
a scan could show, how many scans did not move (where every scan moved, that what a picture
shows does not lie under it in the truth, and in which voxels it does by the shift of its
A-scan) and how many A-scans of the others read another place, and that the truth as such a scan
read it is drawn by `truth.volume` from the shifts of its file, for an eye that is written as a
left eye from the arrays of the file turned back with `truth.flipped`; that `shown` is a mask
and no label, which takes the lower part of every wide vessel when it is laid on the truth,
because an A-scan sees no more looks of blood than `looks_max` of its preset; and that a split
is by eye. Then come the lines of code, with numpy and pandas, those that need no scan first:
they read a truth volume, compute the digest of the truth file and hold it against the row of
its scene, find the voxel of every node of the network, name the strand of a voxel and read the
crossings of the scene with what the volume holds in the A-scan of each. The lines after them
read a scan: they make the lumen label of a slab from the cells and lay `shown` on the hard
label. A test runs them as they are written, with each scene of a left and of a right eye as the
first row of `scenes.parquet` and its scans as the first rows of `scans.parquet`. Among the
scans of the scenes whose pictures have one pixel an A-scan the lines pick the first of
`scans.parquet` that did not move, whichever scene it is of: in such a scan a pixel lies over
the voxels of its row and column. At amount 1 about every second drawn scan moves (185 to 202 of
400 seeds on `angiovue_6mm_hd`, `plex_3mm` and `plex_6mm`, counted from the plans of the
motion), and under a preset with a drift every one does. Where the data set has no such scan
that did not move, its README has other lines in that place, which take the first scan of such a
scene, or of the table where the data set has no such scene. They read the cells where
`shift_px` says that each A-scan read in every volume, mark the A-scans that read inside the
field in all of them, name for every A-scan the one of the truth over which it read in the first
volume, to the nearest, and lay the hard label of that place under the picture beside `shown`;
and the paragraph after them says what lies where. A test writes a data set of two presets under
which every scan moved, of one volume and of two, of a left eye and of a right one, runs the
lines as they are written with the scan of each scene as the first, and holds their label
against that of the label file and the hard label that they read against the truth that the
package draws from the shifts. The paragraph after the lines says what a strand is, that a piece
of a drawn artery or vein has none (-1) and names its stretch of the drawn vessel in
`tree_segment`, that the data dictionary describes every column of the two tables of a network,
what the digest is of, that `row` and `column` of a crossing index the volumes as they are
written, and how large the largest array of a scene is when it is unpacked, computed from the
rows of the scenes: `cover` of its cells file, a byte for each of the 16 fine pixels of a voxel,
which the lines that make the label hold with two more arrays of that size, or with three where
they read through the shifts. Where a scan of the data set moved, two blocks of lines more
follow, each with a paragraph on what it gives: lines of numpy and pandas that read where the
A-scans of the first scan that moved read (`shift_px`: the first fine column and the first fine
row of every A-scan in every volume, and the A-scans that read another place and beside the
field, which are those that the row of the scan counts), and lines that draw the truth as that
scan read it with the package, from the four files of the network of its scene and the shifts of
its first volume, for an eye that is written as a left eye with the arrays of the file turned
back with `truth.flipped` and what is drawn turned with it. The test runs both blocks as they
are written, for a scan of a left eye on the device of one volume and for one of a right eye on
the device of two, holds the label of the scan against the cover of the cells at the fine pixels
that the lines name, and holds that the lines stop with the `ValueError` of `truth.volume` where
the shifts of a scan reach beyond what the network of its scene holds beside the field, as the
last paragraph says. A data set in which no scan moved has neither block. The README of a run of
`--legacy-networks` has one sentence in the place of all that: the data set holds no network, no
truth volume and no crossings.

**What it says of eyes that the command grew.** That the number of an eye is its seed; that the
growth engine, the vessel geometry, the layer model and the capillary model ran with the defaults
of the package, or with the values that the params of the run give for them, which `dataset.json`
holds; by which rule a network draws the arterioles and venules of its eye (12.6), with the place
in the row of a scan that says how much of the eye the rule kept; and that the network of a scene
is made about the centre that holds its fixation offset. Of the 22 known misses, 21 are those of
the instrument, found on networks that stood in for those of a capillary model, and the README of
every data set gives them as they were found there. The last was found on eyes that the package
grew without side trees, in the measurement that held pictures of the package against the real
scans of a public set ([validation.md](validation.md), section 7.8): the dark middle of the deep
slab under `plex_3mm` (13.10). The README says of what that measurement was made, and that none of
the points is of a network with side trees or of a picture of `plex_3mm_matched` or of
`plex_3mm_export`, or was measured again for the data set. The first point, that the slabs of a 3
mm field hold more vessel than real ones where every vessel is rendered as if its blood were fast,
it gives as a finding on stand-in networks where it says that the networks of the data set carry
no solved flow. It then says what was measured once on networks of the capillary model, and not on
those of the data set: the share of vessel pixels by the fixed rule of the measures in the three
slabs of `plex_3mm`, with the numbers of the rendered and of the real scans, that it is higher in
every slab, and in each within two robust standard deviations of the real scans. What the model of
the vessels itself is known to miss it does not print: it names [section
10](#10-known-differences-from-real-eyes) of this document, which lists the known differences of
the arterioles and venules and of the capillary beds from real eyes, and
[validation.md](validation.md), section 3.9, which has what was measured on the beds. Of the
numbers of the eyes and of their networks it says where the documents have what they rest on, and
of those of the capillary beds what 12.13 says of them and of the test parts of real label sets. A
test holds each of these sections, and the sentence of 12.13, against the two documents
(`tests/test_octa_dataset.py`): a heading that moves, a section that gets another number or such a
sentence in other words fails it until the constants at the head of `octa/dataset.py` say what the
documents say. Another test holds the numbers that a README gives of the one measurement, those of
the dark middle and the shares of vessel pixels, against the rows of
[validation.md](validation.md), section 7.8. The data dictionary says that what a network says of
its eye, the columns `anat_<name>` and `trait_<name>` of `eyes.parquet`, is in the units of the
model that made the network: a network of the capillary model gives the traits that the growth
engine drew for the eye (lengths in mm, ratios in radii of the disc) and those of its layer model
(lengths in um, angles in degrees, a blood flow in uL per minute), and the docstrings of
`plexus.anatomy` and of `layers.Layers` explain each name, which a test holds as well.

**What it says where a network has side trees.** A data set knows a network with side trees
by one thing, the key `side_trees` of its description, which holds a mapping, what the
capillary model of the package writes for a field that it built with them (12.15). A network
of another maker that has side trees and no such key is not known as one, and no sentence of
a data set claims more than the descriptions say. The key counts only as what that model
writes under it: a description whose key holds anything but a mapping that is not empty
(false, nothing, 0, an empty mapping, text) would be called built with side trees by its
key and says the opposite, or nothing, by what the key holds, so it is refused by the name
of its network (below, what is refused). And one eye is one retina: two scenes of one eye
show the same vessels, so the networks of an eye are built with side trees or without them,
all of them, and an eye of both kinds is refused, by the door of the networks before
anything is written and by the closing step, since several commands may fill one directory.
Three places say it in every data set, also in one of networks of before the exchange format: the
column `side_trees` of `scans.parquet`, a truth value beside `flow_solved`; the row of a scan in
`scans/`, which has the column and, where the description has the key, holds that entry under
`network`, as it holds `drawn`; and `dataset.json`, which counts the scenes with such a network
(`networks.scenes_with_side_trees`). The entry of the description holds counts of its field, so
it is left out where the closing step asks whether the scans of an eye are of one eye; whether a
network has the entry is of the eye, and the closing step refuses the scans of an eye of which
some rows say `side_trees` and others do not, by the eye and the scans.

Every sentence of a README on side trees stands only where a scene has them, and is made of the
rows of the run and of constants of the module. With what it says of its networks it says how many
of its scenes have one with side trees, what side trees are, that the command grows an eye so
unless its params say otherwise (of networks that were given, by what alone one is known), and
where the data set says it of a scan and of a network. After what the pictures are not it says,
where `plex_3mm_matched` scanned such a scene, how the numbers of both were chosen, what readers
made of the pictures and that the vessels are others since, in the words of
[validation.md](validation.md), section 7.9; where `plex_3mm_export` did, on which scans its look
was fitted, what readers made of its scans and what sets either slab apart, in those of section
7.12, and of either that all of this is of the preset as the package holds it, where the params of
the run replaced numbers of it; where `plex_3mm` did, that section 7.10 has pictures of such
networks under it beside real scans; and where neither of the two presets for side trees did, that
readers were shown pictures under those; and it names section 12.15 of this document for how such a
field is built, what its numbers rest on and what is not known of it. A test holds both ends
against the documents. Where the params of a run give numbers of the side trees, of the beds in
lines, of the ways of the deep one or of the crowns (names that begin with `side_tree_`, `line_`,
`superficial_patch_`, `middle_`, `deep_line_`, `deep_edge_`, `deep_points_`, `deep_crowns_`,
`deep_patch_`, `deep_rim_`, `deep_sway_`, `deep_held_`, `deep_drain_`, `downhill_` or `crown_`, and
`pathway_lumen`) it names them and says that what the documents say is of the model's own values.
Where it gives what was measured on networks of the capillary model, it says that those had no side
trees, and what the same measure gave on networks with them (7.10 and 7.11 there). And where one of
the two presets for side trees scanned a scene without them, the section on the forms says that its
numbers were not set for such vessels. In its section on the labels a paragraph says what a piece
of a side tree is to a label: an arteriole or a venule of the superficial bed with the kind of its
tree, so that it is in `lumen_artery` or `lumen_vein`, in `calibre`, on the centre lines and in
every policy that takes arteries and veins of its lumen, that of the large vessels among them,
which the widest side trees reach. Only the lines between the trees are capillaries of that bed, so
a label calls small vessels artery or vein that a network without side trees does not have, and no
rule of a label was set on such a network; from the rows of the scenes stands the length of the
arteries, of the veins and of the capillaries. In the section "The truth in depth" it says that the
superficial bed holds every piece of a side tree, that a side tree counts as an artery or a vein
that is not drawn, without its first stretch inside the vessel that it leaves, and that no crossing
of one is listed. The tests write such data sets with a stand-in of the generator, by the command
and by the function, one of given networks of both kinds, and one scene of a grown eye with the
generator of the package, on a coarse plexus and a small pattern, whose truth file they hold to the
rule of the tubes and whose labels of arteries and veins to lie over the side trees. That holds
where a label lies and is no reading of one.

**The notice of a preset.** A data set in which a preset that carries the notice (13.3) rendered
a scan holds the notice in a section of its README, with those presets and the number of scans
of each, and that section names the folders of the volumes that were made with such a preset
(`truth/`, `cells/`, `shown/`) with the scenes of each. `dataset.json` holds their names
(`noncommercial_presets`), the scenes of each (`noncommercial_scenes`) and the notice
(`notice`). In a data set of the other presets the lists are empty, the notice is null and
the README has no such section. No preset is refused: which presets a data set holds is the
choice of whoever makes it. Where the choice is made, the command says which presets carry the
notice: the help of `--presets` marks them with a star, and a run that renders with one of them
prints one line that names them and says where the notice stands, before its first scan. The
`meta.json` of a harness folder carries the notice of its preset as well.

**Every setting of a scan is rendered.** A scan is rendered as the randomiser draws it, with its
motion and its blinks, and the labels follow it. `settings_not_rendered`, in `run.json`, in
`dataset.json` and in the row of every scan, names the settings that a run left out of a scan,
and is empty in this version.

**What is refused.** What is wrong with the arguments is a `ValueError` that names the entry,
raised before an eye is grown, a table of a network is read or a file written, and the command
makes a usage error of it (exit code 2): an eye, a preset, a field or a slab that is none, a
params file with a name that its section does not have, more than 1,000 scans of a scene, a preset
whose pattern has more than 512 A-scans a side or whose picture more than 1,024 pixels, and a
preset whose A-scans lie more than 20 um apart, unless the run is of `--legacy-networks`: the
truth in depth of every scene is drawn on sample lines at most 2.5 um apart, eight to an A-scan at
the most (13.12). With the same exception a preset whose A-scans lie less than 0.075 um apart is
refused: the README of a data set says for the pitch of every preset how many sample lines lie
inside a lumen of 6 um along the beam, and that count is made of 320 lines across a lumen at the
most (`tubes.MOST_LINES_ACROSS`; four lines to an A-scan make 0.075 um of it), so that such a run
would write its scans and could not be closed. The door computes the least pitch from the two
constants and refuses a pitch exactly where the count would; no pattern of a device comes within a
hundredth of it. A directory that cannot take the data set is refused in the same way. So are
three things of a run that is to grow its eyes. A solved flow (`--flow`, `flow=True`) is refused
in a sentence that says why, and that networks which carry a solved flow can still be given. The
sections `plexus`, `geometry`, `layers` and `capillaries` of the params are asked of the
`parameters` of their modules (`plexus`, `geometry`, `layers`, `bed_params`) before the directory
of the run is prepared, so that a name which a model does not have leaves nothing behind. And the
section `capillaries`, where the params give one, is asked in the same place of the door of the
parameters of a field, `capillaries.check_parameters` (12.15), which the command finds by the name
of its module, as it finds the generator: what a field refuses of its parameters without an eye is
an error of the arguments, with side trees or without, in the words of that door behind the name
of the section. That is a margin or a halo below 0, a longest piece that is no length above 0 and,
unless the section says `side_trees` 0, what a field with side trees refuses (12.15): every row of
the node table drawn (`stems` 0), a `tree_piece` above 0.017 mm, a halo below what a side tree
reaches or what a crown, a corner of a vessel, the lumen of a line or, in the deep bed, a line or
what drains through a vessel reads (12.15; with the defaults the last asks for the most, all of the
1.5 mm that a field has, and the crowns for 1.48 mm), and a number with which nothing can be laid.
Where the section did not ask for side trees the message says that with
`side_trees` 0 the values are taken. `scene_of` asks the same door for an eye that it grows. A
network that is given and that was built with side trees, which its description says under the key
`side_trees`, is taken as any other. Two things of such networks are refused, each as an error of
the arguments that leaves the directory as it was. A description whose key `side_trees` holds
anything but a mapping that is not empty (false, nothing, 0, an empty mapping, text) is refused by
the name of its network, in a sentence that says what the key holds: what the capillary model of
the package writes for a field that it built with side trees, a mapping, where a network without
side trees has no such key. `scene_of` makes one scene and passes no door of a run; it refuses the
same description in the same words where it reads the network, before a table is read, as a
`DatasetError`, which is how it says that a network disagrees with `flow`. And an eye of which the
description of one network has the key and that of another has not is refused by the eye and the
two networks: the networks of one eye are built with side trees or without them, all of them,
since two scenes of one eye show the same vessels. The door is asked of the scenes that a command
is still to make, so an eye whose scenes several commands wrote from networks of two kinds is
found by the closing step, which refuses the scans of an eye of which some rows say `side_trees`
and others do not, by the eye and the scans, beside the scans of an eye whose networks do not
describe one eye.

**A run that the chain would refuse is refused before anything is written.** Every preset of
the run is held against the acquisition, by its name, and then every scan that the command is
still to make: its settings are drawn as the run draws them, and `acquire.check_scan` says
whether the chain takes the scan. That check draws the plan of the motion of the scan and makes
no picture; it takes milliseconds a scan with the presets, and about 0.6 to 0.7 s with a
speckle that is correlated in depth (`speckle_depth_um` above 0, which no preset has), where the
unit V is computed for every drawn scan (13.5). So a number of a params file with which the chain
cannot compute (a rate of events below 0, a least hold above the greatest, a smoothing beyond
its bound, a gamma of 0) ends the command with the name of the preset, and a rate of events
with which only some of the drawn scans have more events than B-scans with the name of the
first such scan. The same holds for networks that do not have what the scenes need, as far as
the names of their files and their descriptions say: no network of an eye in a field, more than
one, a description that cannot be read, a network of the exchange format under
`--legacy-networks` or one of before the format without it, a solved flow where the run asks
for none, or none where it asks for one (`--flow`), a key `side_trees` that holds anything
but a mapping that is not empty, and an eye of which one network was built with side trees
and another without. In each case the directory is as it was,
with no `run.json`, and takes the corrected command.

What only the tables of a network, a scene or a scan can say ends the command with a message (exit
code 1) and leaves what was written, and the same command goes on from there: a network whose
tables cannot be read or that does not hold the field of its scene, an eye that is not finished, a
scene whose truth in depth cannot be drawn (a field at the edge of its network, lumens that need a
depth axis of more than 128 cells, a truth that is not of one mind, a network that the exchange
format refuses, more vessel about a field than the count of the vessels through each other asks in
parts of 2 um, pieces that lie on each other in more places than that count looks at), labels that
are refused, a data set that is not what its documents say, and a scene, its truth or a scan that
runs out of memory, which is said in one sentence with the preset and its pattern. So does what
only a build of an eye or of a field can refuse: a value with which a model of the eye makes no eye
or no field (a rule of a tip of a bed whose least lies above its greatest, which the growth of a
bed refuses, a field that was given by its centre and does not lie on the finely meshed part of its
eye), and a value of another kind than a model takes, as text where a number stands, which the
growth engine and the vessel geometry do not ask of their parameters. Each ends the run in one
sentence that names the eye or the scene, after `run.json` is written. A file of a scene or of a
scan that cannot be written, as on a disk that is full, ends the command in the same way, in one
sentence that names the scene and the file. A scene whose truth cannot be drawn is named with its
eye, its field, its preset and its network. Where the exchange format refuses the network, nothing
of the scene is written; where the truth is refused, the four files of its network are written by
then and nothing else of it. Where a write fails, what was written before it stays, and a part of
the file that could not be written may be there (of a row, under a name that ends in `.part`): the
scene or the scan has no row, so the same command writes its files again once the directory takes
files, and until then the closing step refuses them as files without a row.

**The bound of a pattern.** The presets have up to 500 A-scans a side. The params of a run can give
a preset any pattern, and a scene, a scan and its labels take memory with the square of its side
and of the side of the picture. The bounds of 512 A-scans and of 1,024 pixels were set on a
stand-in, under the 2 GB that a process may take on the machine on which the package is built. Two
tests hold a scene at them under 2,048 MB, each in a process of its own: a stand-in and, since the
labels of a scan stand on less memory, the scene of a grown eye. Of eyes of the model, scenes of
two were measured at the bounds since then, the eyes 2003 and 2006. Without side trees no run of
them on that machine lies above 1,822.3 MB with the code as it is. The one of them that a test
holds has side trees now, and took up to 1,862 MB there and up to 1,868 MB on a machine of the
build on GitHub (below). That is shown for no other eye, and the bounds are not shown to keep every
scene of every eye under 2 GB.

*The stand-in.* At the bounds, a scene of 6 mm of a dense stand-in network (430,000 pieces), two
of its scans and their labels took 1.7 GB with a device of one volume (`plex_6mm`) and 1.9 GB
with one of two (`angiovue_6mm_hd`), before a scene had a truth in depth. With it, a test holds
the device of two volumes under 2,048 MB in a process of its own, on the longest depth axis that
a volume may have: one capillary line of the network is sunk to 615 um, so that the truth, the
cells and what a scan could show have 128 depth cells. The scene, the files of its network, its
truth drawn, checked, measured and written, the cells, the row, and then three scans, each with
what it could show and with its labels, reach 1,495 to 1,540 MB in thirteen runs of that test,
eleven of them 1,495 to 1,501 MB (13.11). The scans are the nominal scan, a scan in focus in
which A-scans are displaced in both volumes, and a scan out of focus with every setting off its
nominal value. Which of these steps is the largest was not measured since the test has three
scans. With two scans, before the labels of a scan stood on less memory, the same reached 1,621
to 1,664 MB in eight runs of that test alone, and the largest step was the labels of the scan
out of focus; while a drawing of the measures of the truth named the piece of every voxel, that
drawing was the largest step, and the test reached 1,657 to 1,722 MB in eight runs made beside
those (13.11).

*Eyes of the model, as they were measured first.* A depth axis grows on the nerve head alone: to
96 or 112 cells in fields of 3 mm on the nerve heads of the eyes 2001 to 2008. A field of 6 mm
on the nerve head of the eye whose lumens reach deepest of the eight (2006, 112 cells) was
written with one scan, on one machine. With `plex_6mm`, a device of one volume, it took 1,631
and 1,654 MB on the 500 A-scans a side of that preset (two runs) and 1,669 to 1,700 MB on 512
A-scans with pictures of 512 pixels (four runs), in the labels of its scan, where the measures
of its truth held 1,424 and 1,462 MB and 1,423 to 1,476 MB; while a drawing of the measures
named the piece of every voxel, the measures were the largest step, with 1,827 and 1,860 MB and
1,898 to 1,927 MB in runs made beside those (1,823 and 1,892 MB in one run each before them).
With `angiovue_6mm_hd`, a device of two volumes, on 512 A-scans with pictures of 1,024 pixels,
which is the pattern that the test holds on its stand-in, the same field with one scan took
2,113 to 2,129 MB (four runs: one with the measures of before and three with those of now), in
the labels of its scan, which was in focus and in which no A-scan was displaced: above the 2,048
MB of the test. So on that nerve head `plex_6mm`, on 512 A-scans with pictures of 512 pixels,
stayed under 2 GB, and `angiovue_6mm_hd` at both bounds did not. In each of these scenes, the
stand-in at the bounds and the nerve head with either device, the labels of a scan were the
largest step.

*Eyes of the model, since the labels of a scan stand on less memory.* Three things were changed,
and none of them moves a byte of a file (13.11 has the comparisons). The labels of a scan let go
of every map that they read no more, and hold at the A-scans what is the same for the sixteen
fine pixels of an A-scan. A run reads what a scan could show before the labels of the scan are
made. And a scene whose cells take more than 192 MB for a beam keeps nothing for beams from one
step of a scan to the next (both rules are below). A megabyte is 2^20 bytes in what follows, and
a number of megabytes the most that the one process of a command held. With the three changes
the field of the 2,113 to 2,129 MB takes 1,525.4 and 1,534.5 MB (two runs), which it reaches in
the files of its scene, before its scan. Scans that are harder on memory than that one were then
measured on the nerve heads of the eyes 2006 and 2003 with `angiovue_6mm_hd` at both bounds: a
scan out of focus, a scan in which A-scans are displaced in both volumes, the labels on the fine
grid as well, four scans of a scene. With the code of before those runs took 2,085.6 to 2,816.7
MB (four commands, one run each), the most in what a scan with displaced A-scans could show;
with the code as it is they take 1,595.4 to 1,822.3 MB (seven runs of the four commands). The
field of 6 mm at the fovea of eye 2003, which has more pieces than a nerve head (392,894), takes
1,686.6 and 1,691.9 MB with four scans out of focus, and the nerve head of eye 2006 under
`plex_6mm` on 512 A-scans with pictures of 512 pixels 1,550.0 and 1,601.6 MB with four scans,
where it took 1,986.3 MB with the code of before (one run). What holds a nerve head at the
bounds under 2 GB is the rule of keeping as much as the labels: made to keep as a smaller scene
does, with everything else as it is, the nerve head of eye 2003 takes 2,211.0 MB with its four
scans (one run), in the labels of the scan out of focus in which A-scans are displaced in both
volumes, and that of eye 2006 with its one scan 1,885.5 MB (one run), in its labels.

One of these scenes is held by a test: the nerve head of eye 2003 at both bounds, written as the
command writes it, with one scan of the clinic population that is out of focus and has 13,147
and 12,288 A-scans displaced in its two volumes, and with its labels on both grids. Its process
reaches 1,761 to 1,784 MB in eight runs of the test, and 1,767 to 1,795 MB in six runs since,
five of them made beside other work on the machine (13.11). The other scenes were measured and
are held by no test.

All of these scenes are without side trees. The scene of the test has them since, as the command
grows an eye. With the first beds that it had 358,168 pieces could reach its fine grid, where
344,292 do without side trees, and two runs took 1,835.5 and 1,838 MB, the most of the first in
what its scan could show. When the rules of its vessels had been mended 349,555 could, on the same
112 depth cells and with as many A-scans displaced, and it took 1,832, 1,833 and 1,862 MB in three
runs, the last of them the run of all tests of the instrument; for its 30 MB more no cause was
found. With the beds as they are now 397,618 can, on 96 depth cells, and four runs took 1,724 to
1,833 MB (13.11).

*With the forms of a preset on.* The gaps of thin vessels ask for the looks of blood in five depth
cells (13.5). The labels of a preset with `gaps` go through the cells with the maps of two cells
ahead and the looks of blood of two behind at hand, and take more memory than those of a preset
without. Under a drift nearly every A-scan of either volume is displaced, and a scene keeps
nothing for its beams (13.5). With what `plex_3mm_matched` had when this was measured and
`angiovue_6mm_hd` has not, all of its forms but those of the removal of projections, tissue
between the two single slabs and 12 looks for an A-scan in the place of 8, the stand-in reached
1,533 MB at both bounds and the nerve head of eye 2003 1,763 MB, the first with the changes put
into the preset by a script and the second with those that a params file gave to the command (one
run each, held by no test). As their tests take them, in the same hours, the stand-in reached
1,527 MB in one run and the nerve head 1,833 and 1,862 MB in two; with the drift alone 13.11 has
them.

The two tests at the bounds print what they measure, and the build on GitHub runs them on three
hosted machines. What follows first is of its run at commit 7121f62, when the command grew an eye
without side trees, under Python 3.11 with numpy 2.4.6 and under Python 3.12 and 3.13 with numpy
2.5.5: one run of each test on each machine. By every number that its test prints, the stand-in is
there the scene that it is on the machine of these measurements (359,572 pieces that can reach the
fine grid, 966,331 voxels with lumen on 128 depth cells, as many A-scans displaced), and its
process reached 1,560, 1,558 and 1,556 MB, in the order of the three Pythons. The grown scene is of
another network there, because the eye and its beds are built in another numerical environment
(12.13): 344,302 pieces can reach its fine grid, where 344,292 do on the machine of these
measurements, and how many of its pieces are others was not counted. Its truth stands on 112 depth
cells and its scan has as many A-scans displaced (13,147 and 12,288), and its process reached
1,739, 1,861 and 1,815 MB, in the same order: 122 MB apart. At commit 14d4910, with the side trees
of 28 December 2026, the grown scene had 451,713 pieces that can reach its fine grid, where it had
451,711 on the machine of these measurements, and a truth on 96 depth cells, and its process
reached 1,842, 1,868 and 1,836 MB; that of the stand-in 1,564, 1,569 and 1,567 MB. So the most that
the test of a grown scene has taken on record is 1,868 MB, 180 MB under its bound.

*What was not measured.* An eye other than these two at the bounds. Where a scene keeps nothing,
its largest step is what a scan with A-scans displaced in both volumes could show: the cells of
both volumes then stand for the beam of the scan, with a copy of the cells of one volume beside
them, which at the bounds on two volumes is about 9 MB for every depth cell in which the scene
holds lumen. The two nerve heads hold lumen in 95 to 102 cells and reach 1,741.9 to 1,822.3 MB with
such a scan. By that reckoning a nerve head with lumen in 104 to 111 cells would reach 1,900 MB and
one with 120 to 128 cells the 2,048 MB of the machine; no such eye was grown, and the reckoning was
held against none, nor on another machine: on a machine of the build on GitHub the scene of the
test, with lumen in 95 cells and without side trees, reached 1,861 MB (above), where with the code
as it is no run of that scene on the machine of the reckoning lies above 1,822.3 MB. A process that
needs more memory than it may take ends the command with one sentence that names the preset and its
pattern. Beyond the bounds, in the measurement of before the truth: 2.1 GB with 640 A-scans and as
many pixels, 2.3 GB with 768, 3.7 GB with 1,024; and with pictures of 4,096 pixels the labels of
500 A-scans did not fit into 4 GB. A larger pattern is rendered by `acquire` and `labels` from
Python, which have no such bound, and `truth.volume` draws a truth on any pattern whose A-scans lie
at most 20 um apart.

**The order of the scans of a scene.** A scene keeps what was computed for the beam of its
preset and for one other width (13.4): for the stand-in at the largest pattern, on a device of
two volumes, 348 MB a beam. A scan that is out of focus lays a beam of its own, and its labels
were made beside what the scene kept for the beam of the preset, which was the largest step of a
run: 1,956 to 1,981 MB in ten runs of the test of the bound and 1,960 to 1,967 MB in three more
(13.11), and 1,916 to 1,935 MB in six on the standard axis of 64 cells. A run knows the scans
that it is to take. It takes those whose beam is that of the preset first, by their numbers, and
before each of the others the scene lets go of what it keeps for beams (`Scene.forget_beams`),
so that a scan out of focus begins with nothing kept for another beam. A scan does not depend on
what was taken before it, and the order changes no file: a test holds a run of eight drawn
scans, two of them out of focus, against a run that takes them by their numbers and lets go of
nothing, file by file.

**The order within a scan.** Of a scan a run takes three steps: the acquisition, then what the
scan could show in depth (`truth.shown`, with the voxels that it could show outside the axis and
the A-scans that it displaced), then its labels. The files of the scan are written when the
three are done, in the order that they had: the pictures, the labels, what the scan could show,
the seconds and, last, the row. `shown` and `labels` among the seconds of `times/<id>.json` are
those of the two steps, as they were. What a scan could show is read from the cells that the
acquisition had the scene keep for the beam of the scan, those of every volume at the A-scans,
and the labels never ask for those cells. Before, a run made the labels first, beside cells that
they do not read: 570 to 612 MB of them on the nerve heads of the eyes 2003 and 2006 at the
largest pattern. A scan that one of the three steps refuses ends the run in one sentence that
names the scan, with the words of the step that was asked first, and none of its files is
written. One test holds the order, with the seconds of the two steps, and one the refusals.

**What a scene keeps from one step to the next.** What an acquisition has a scene keep for its
beam is as large as the scene and not as the scan: for every volume, three maps of 32-bit
numbers over the A-scans for every depth cell in which the scene holds lumen, `volumes x (12 x
cells x a_scans^2 + 8 x cells)` bytes. At the largest pattern on two volumes that is 6.0 MB a
cell: 144 MB for the stand-in of the tests, whose vessels lie on a few depths (24 cells), 234 MB
at the fovea of eye 2003 (39 cells) and 570 to 612 MB on the nerve heads of the eyes 2003 and
2006 (95 to 102 cells). The labels of a scan have the scene keep more for the same beam, what
the A-scans of each volume see of the cells: 204 to 272 MB in the scenes that were measured
there. A run decides once for a scene, when the first of its scans is acquired
(`dataset._keeps_nothing`): where these cells take more than `dataset._MOST_KEPT_MB` = 192 MB,
by the formula above, the scene keeps nothing for beams from one step to the next. (Of a volume
that is mostly displaced, as nearly every volume with a drift is, an acquisition has the scene
keep nothing, 13.5; the answer is by what the scene would keep for another.) It lets go of
everything that it keeps for beams once what a scan could show is read, and again once the
labels of the scan are made, for every scan: the labels do not stand on the cells of the
acquisition, and the next scan does not begin on what the labels kept. A scene at or below the
bound keeps as the paragraph on the order of the scans says. No file depends on which of the two
a scene takes: what a scene has let go of is made again where it is asked for, a test holds one
small scene that is written both ways to the byte, and seven scenes of the eyes 2003 and 2006
were written both ways with the same bytes (13.11). The rule has no option of the command and no
setting in `run.json`.

*The number* is the largest of 448, 384, 320, 256, 192 and 128 MB with which every scene that
was measured and then keeps stayed at or below 1,900 MB, in each of two runs of the whole
command. With 448, and so with 384, 320 and 256, the scene of 6 mm at the fovea of eye 2003 at
the largest pattern keeps (234 MB) and took 1,931.0 and 1,951.8 MB with four scans out of focus,
in the labels of the scan that moved in both volumes: 96 to 117 MB under what a process may
take, where two runs of one command lie up to 75 MB apart. With 192 it keeps nothing and takes
1,686.6 and 1,691.9 MB, and what still keeps took 1,642.9 MB at the most, in a field far in the
periphery with 150 MB of cells. At the largest pattern on two volumes a scene so keeps only with
lumen in 31 depth cells or fewer; of nineteen fields of 6 mm of the two eyes whose cells were
counted without a scan, that field alone has so few.

*What it costs, and what the megabytes of the cells do not say.* Keeping nothing costs seconds
where a later scan would have found something kept, which is a scan in focus after the first:
its acquisition lays the cells again, and its labels work out again what the A-scans see. On the
scenes that keep nothing because the bound is 192 and not 448 MB such a scan took 36 to 46 s
where it took 11 to 20 s, and a run of four scans that has one such scan 9 to 16 % longer. A
scan that is the first of its beam, as every scan out of focus is, and a scene with one scan,
which is the default of the command, cost the same both ways (13.11). The megabytes that a scene
keeps do not say how near it comes to 2 GB: `angiovue_6mm_hd` on its own 400 A-scans keeps 348
and 370 MB on the two nerve heads and took 1,481.2 to 1,530.1 MB while it kept them, less than
the scene at the fovea with its 234 MB. So no number by the megabytes of the cells lets those
nerve heads keep and has the scene at the fovea let go, and with 192 MB they pay the seconds.
And one field of one eye can take either way: the cells with lumen go with where the scene lies,
down to its fixation offset, which is drawn with the seed of the data set and the number of the
preset. The far temporal field has 25 such cells under one seed and keeps, and 35 under another
and keeps nothing. Its files do not depend on it; the seconds of its later scans in focus do.

**The layout is format version 1.** File names, columns, units, pixel values, the names and
definitions of the labels and the names, types, axes, units and codes of the arrays of the
volume files are the format; a change to any of them is a new version, and the data dictionary
in the code changes with it. The truth in depth entered version 1 before a data set was passed
on: the network of every scene, its truth volume and the cells of the instrument, what every
scan could show, and the crossings as a table. A data set whose `run.json` does not say whether
its run writes the truth, as code of before the truth in depth wrote it, is not taken up and not
closed. This `FORMAT_VERSION` is that of an OCTA data set, not that of a data set of
`vessel_dataset` ([section 8](#8-outputs)) or of a network (`interchange.FORMAT_VERSION`).

### 13.9 What a picture shows

On a phantom of three straight level vessels of 6.5, 20 and 64 um, 62 um deep in a flat retina
and 10 degrees from the columns of the picture, in a field of 3 mm
(`octa_measures.parallel_vessels`; read on `shot.linear`, at the centre of the mean profile
across each vessel):

| | `angiovue_3mm` | `plex_3mm` |
|---|---|---|
| the three vessels with speckle and nothing else, seed 1 | 0.40, 0.80 and 1.00 V | 0.33, 0.73 and 1.00 V |
| the same over the seeds 1 to 8 | 0.39 to 0.41, 0.77 to 0.81 and 0.99 to 1.01 V | 0.32 to 0.33, 0.73 to 0.77 and 0.98 to 1.01 V |
| their noise-free signal, merged and smoothed as the picture | 0.57, 0.91 and 1.00 of free flow | 0.42, 0.83 and 1.00 |
| the median of the superficial picture in the nominal scan without motion, which is tissue | 0.064 V | 0.137 V |
| the share of pixels at grey 0 in that picture | 0.03 | 0.07 |
| the deep slab under the three vessels in that scan, after the removal of projections | 0.16, 0.27 and 0.34 V | 0.09, 0.12 and 0.16 V |

- A picture is no longer black where no vessel is seen: tissue shows the static noise of its two
  zones, and every statistic that depends on the background (the black pixels, the level of the
  avascular zone, the gap beside a capillary) can be read. For `plex_3mm` and for
  `plex_3mm_matched` they have been held against real pictures with this chain, on pictures of
  eight eyes of the model, and for `plex_3mm_export`, which was fitted on the medians of the real
  ones and then on 73 of them ([validation.md](validation.md), sections 7.8, 7.10, 7.11 and 7.12,
  have what was read), and for no other preset. The levels are start values of the presets, but for
  that one.
- A deeper slab shows the copies of the vessels above it. The phantom has no vessel in its deep
  slab: what the deep picture shows under a vessel is what the removal of projections leaves of
  its tail, the tail weight times the residue of the preset (0.61 and 0.26 on `plex_3mm`), times
  what the vessel shows. Under the vessel of 6.5 um the noise of the deep slab stands above that.
- A vessel that lies under `looks_max` looks of blood, as it does right under the axis of a
  vessel of 35 um on a preset that sees 8 looks, is in no picture; of the lumen of the
  superficial slab of this phantom 29 % is seen by no A-scan, the lower part of the vessel of 64
  um (`lumen_unseen` of the record).
- In the nominal scan, the movement of the eye leaves something in most scans: of the scans of
  the seeds 1 to 12, ten of `angiovue_3mm` have an event or a strip, and nine of `plex_3mm` an
  event. Of the 200 scans that the randomiser draws for healthy eyes under the seeds 1 to 200, 4
  are out of focus, 8 tilted, 10 have a shadow and 22 a blink; the median of their motion
  setting is that of the shape with which the scans of each preset are drawn (13.6), 0.71 for
  `plex_3mm`, whose largest is 5.4.

These are numbers of a phantom and of the start values of two presets, read with this package.
They say what the chain does, not what a device does. The bench, the first check of the chain
and what else was measured on it, with what is met and what is not, are in
[validation.md](validation.md), section 7.

### 13.10 The choices that the chain rests on, and what is assumed

| Choice | What the code does | Why, and what is open |
|---|---|---|
| Depth cells | every A-scan is a stack of cells of 5 um, and all slabs of an acquisition are cut from the same cells | each device cuts its own slabs from the surfaces of the eye, and a lumen is in every slab that it reaches; a vessel is not sorted into one slab by the depth of its axis |
| Scene, acquisition, shot | the geometry is computed once per eye, field and device; a scan is cheap; a shot records what acted where | the cost of a picture is mostly geometry that no scan changes (13.11) |
| The overlap law in the plane of a cell | s = m / (B (1 - o) + o), with no axial dilution of a lumen | the brightness of a capillary against a wide vessel is then set by the share of the beam on its lumen and by its looks; a gate deeper than a capillary would dim it by the tissue above and below |
| The constants of the law | a beam of 8.6 um on every device (in `plex_3mm_matched` and in `plex_3mm_export` another, found with their other numbers, 13.3); B a number of the preset: the published table on AngioVue at 3 mm and, by its line, at the pitch of every 6 mm preset; start values of their own on Triton and PLEX Elite at 3 mm (0.55 on `plex_3mm`) | the beam is published for one device and carried to the others; the last two are start values: with the published constant capillaries are brighter against wide vessels than in real pictures of those devices, and with these they are nearer (`EVIDENCE`, `overlap_b`). A fitted constant moves with the lumen that is given to a capillary, and no preset claims its constant to better than a factor of 2 (`NOT_CLAIMED`) |
| Speckle per cell and A-scan, before the maximum | the largest of the looks of a cell multiplies its signal, and a slab keeps the largest cell | one source gives the beading of capillaries, the grain of wide vessels and the brightness of one against the other. On the devices that scan one volume no pair of speckle and overlap constant that was tried has the real beading and the real grain together (`EVIDENCE`, `speckle_cv` of `triton_3mm`): open |
| The law of one look | a form of the preset: log-normal on every one but `plex_3mm_export`, which has the mean of three Weibull variates | the numbers of every other preset were set with the log-normal law; a raw volume of one research system shows the other, and with it scans of the model have 12.4 bright dots a mm^2 in the deep slab, where 73 that a device saved have 9.4, and 21.7 without it ([validation.md](validation.md), section 7.12). Which law the device of a preset has is not known, and a speckle does not carry from one law to the other (13.3) |
| Looks by the height of a lumen | 1 + 2 h / 5 looks, shared out over the cells; an A-scan sees the first `looks_max` | with one whole look for every touched cell the brightness of a capillary steps with its depth modulo 5 um (the greatest mean 1.12 times the least; now below 1.06). Without a limit the plateau of a vessel rises with its calibre and a trunk shows at full brightness in every slab that its lumen reaches (`EVIDENCE`, `looks_max`). The limit is a model of an effect, and why one device should see 8 looks in one pattern and 12 in another is not explained. The other rule of the looks, one for every 5 um and one at the least, is a form: fits with either rule on layouts of real pictures did not decide between the two (`NOT_CLAIMED`) |
| The flow response | 1 - exp(-alpha t v / v_ref) with the speed of the red cells; no speed: saturated; speed 0: no signal | an unperfused vessel must not be drawn at full brightness. `flow_v_ref` is assumed on every preset: no published link from the decay rate to a speed was found |
| No reflectance of a layer | nothing in the chain depends on the layer that a vessel lies in | a reflectance for every layer would have to be assumed, and the constants that are fitted beside it could not be told from it |
| Slab rules as data | a rule per slab in the preset, cut from surfaces; every slab has two bounds of its own | devices cut differently. The Triton presets have the cut of AngioVue, not the published one of Topcon: a decision against a published number (`EVIDENCE`, `slabs.deep.top` of `triton_3mm`), and open. The two single slabs of `plex_3mm_matched` meet 16 um above the place of the published rule of their device, because the published pictures ask for that under the layer model of this package, and those of `plex_3mm_export` 23 um above it, because scans as the device saves them do (13.3): open as well |
| Static noise as the largest of K values | two depth zones that the slabs of a scan share, each one random field; K grows with the thickness of a zone, and a slab takes the share of a zone that it holds | the slab of both complexes then shows the noise of the two single slabs where each is the larger, and a pit, where a zone is thin, is darker than the tissue beside it. The family, the scale, the offset and K of every zone are start values, but for the scale and the offset of both zones of `plex_3mm_export`, which are fitted (13.3). The share of black pixels that they give is near the real one on some presets and far from it on others (`KNOWN_MISSES`) |
| The tail as a second projection | the cells above a slab, projected with a speckle of their own, times one weight | the copy of a vessel has the width and the grain of a vessel, and is not a blurred shadow. One weight for every calibre, but in `plex_3mm_matched` and `plex_3mm_export`: there it rises with the calibre, because the capillaries of the superficial picture do not stand in the dark centre of the deep one in four published pairs (13.3) |
| The removal of projections | flow is kept where it stands out from a residue of the tail, and the residue stays; as forms, a slab first loses a share of its flow and a level of its noise where the scan shows a vessel above it, gets a part of that flow back as a soft grey, has a faint copy of that vessel once it is composed, where it shows vessels of its own, loses backgrounds of its own, and has a soft grey about what the scan shows above it and about the feet of the venules | a device leaves a part of a tail and takes a part of the flow under a wide vessel; both are in the labels. `removal_residue` is a start value, and that of `plex_6mm` is carried from `plex_3mm` and too small there. The loss, the haze and the grey at the feet of `plex_3mm_matched` were set on four published pairs of pictures of one device: where the superficial picture is bright the vessels of the deep one are dimmer, and the gaps between them grey (13.3). A grey that was a smooth band was tried first, and readers named the bands; a copy of the vessels above took its place, until readers put deep pictures without that copy first in 32 of 48 orders ([validation.md](validation.md), section 7.9). The haze is smooth, but wider and weaker than the first band: of eight readers one named flat bands and two took them for the mark of a real scan. `plex_3mm_export` has the loss, the copy and what the removal does to the noise, fitted on saved scans. What in the device makes any of them is not known, and no other preset has one: open |
| Composition by the largest | a slab shows the largest of its flow, its tail and its noise; nothing adds | flow and static signal are not added in a decorrelation picture; open where both are of one size |
| How bright a small vessel is | as a form, from the top of the deep slab down every capillary of the two deeper beds and every small venule of the deepest has a share of its signal that is fixed in the tissue of the eye and changes slowly along its line and from patch to patch (13.4) | in published pictures of a deep bed some lines are bright and others beside them faint, and readers put deep pictures with such shares before those without, and superficial ones without before those with ([validation.md](validation.md), section 7.9). So a capillary of the intermediate bed is whole above the border of the two slabs and has its share below it, which is no property of a vessel. What makes them so in an eye, the flow, the depth, the focus or the device, is not known: the share says nothing of the blood in a vessel. `plex_3mm_matched` has it, and `plex_3mm_export` the patches alone, with every vessel in them as bright as its neighbours: open |
| Reflectance | one number for every A-scan, which lowers the noise along a published line and takes the flow below a mask | a scan of low signal strength then loses noise and no capillaries, where real scans lose capillaries (`KNOWN_MISSES`); the sizes and shapes of floaters, the tilt and the vignette are assumed |
| Motion as displaced A-scans | a plan of events, raises, strips and blinks and, as forms, a drift that lays every B-scan aside and seams from which on the B-scans stay displaced; every A-scan reads at a shift of whole fine pixels, cut to the reach of its beam | a device re-scans what a movement spoils, and what is left is small. Every rate is a start value, the steps and holds are assumed, and the mix of bright lines, dark lines and breaks of real pictures is not met (`KNOWN_MISSES`). The drift of `plex_3mm_matched` hides most of its events (below). The bounds of a slab do not follow a displaced B-scan |
| Bright lines as a rise towards free flow | every value below one V rises by a share, by less in a thin slab | movement between repeats decorrelates static tissue as flow does. The texture of a line and the 50 um of tissue from which a rise is whole are constants of the code without evidence |
| One Gaussian for all blur beyond the beam | `smooth_px` after the merge; as forms, another width across the rows than along them, and a share of the flow that is spread farther, by another share at every row and place of a scan | the optics of a living eye, registration and export are not modelled one by one, and the share says nothing of what in an eye or a device spreads a flow |
| The display of the device | black, white, gamma, grey levels, resize, JPEG; a white for every picture on Triton; a local background and row offsets on PLEX Elite, and as forms a second background over a wider reach, the offset of a row as a factor on it and a curve that bends near the white; a flow gain per slab in the composition | a straight display curve is assumed on six presets (gamma 1). `plex_3mm_matched` has a bent one, a start value of the search on the greys of published pictures, and `plex_3mm_export` another, of the fit on saved scans (13.3); neither is a finding on the display of the device |
| Thirty-six more rules as forms that are off | a static noise that comes in clusters, one with faint lines along the B-scans, one that is fainter where its zone holds more tissue, one whose grain is drawn out into short strokes, one that leans to bright values, what a slab loses to the removal of projections, the copy that this leaves in it, where that copy fades, what the removal does to the noise, a noise that goes with the flow about it, the background of such a slab, the haze about the vessels above it, the grey at the feet of rising venules, the speckle of a deeper slab, a speckle that evens out over wide vessels, the level at which the backgrounds hold the picture, the level from which they count it, a second background over a wider reach, the offset of a row read about every place of it, a gain that moves the white alone, the gaps of thin vessels, a drift of the eye, the share of its signal that a small vessel gives, a faint grey ground in patches and the speckle of a Gaussian beam are built, and beside these twenty-five eleven more: the seams of a scan, the offset of a row as a factor, the shoulder of the display, the power and the reach by which a slab loses flow to the removal, what comes back of that flow, a removal that does less to the noise of a slab without vessels, a second background of such a slab, another blur across the rows than along them, the flow of small vessels in one scan and the sharpness of a scan; of the twenty-five `plex_3mm_matched` has them all on but the copy, the evened speckle, the level from which a background counts, that offset and that gain, and `plex_3mm_export` sixteen | of the twenty-five, but for the evened speckle, that level, that offset and that gain, they were set outside the package together with the vessels of 12.15 on numbers of published pictures of one device: the clusters, the strokes, the skew, the speckle of the deeper slab and the eight rules of the removal on four pairs of pictures, the superficial and the deep one of a scan each, the faint lines, the noise that goes with the tissue and the two rules of the backgrounds on the superficial pictures of these pairs (the greys, the grain of the dark centre), and the gaps on five superficial pictures (how the brightness changes along a capillary; 13.3, and [validation.md](validation.md), section 7.9). The shares, the ground in patches and the speckle of the beam were chosen by readers, AI vision models, who put versions of a deep picture in order beside four published ones (7.9 there). Those four were found on 73 scans as a device saves them, and are on in the preset that was fitted on these alone (7.12 there). Each form is a rule that a device may have. The drift and the faint lines were also read on the rows of the pictures by themselves; none of the others was, and which of them a device has is open |
| The randomiser gives settings | `draw` returns an `Acquisition` and leaves the preset alone | one scene serves every scan of an eye |
| Presets as code | one frozen record with the evidence of every number beside it | a preset that a file can silently replace is not the preset that was tested |
| Labels from the truth | every label is drawn from the network and the record of a shot; `visible` is the most that a scan can show; a grader is a policy | a label that is detected in a picture has the errors of the detector, and a label that is called what a grader draws needs a model of the grader, which is a record that can be fitted and is not fitted yet |
| Fits on development parts only | a number that was measured on all scans of a set whose test part is used for testing is marked as a start value | a method that is trained on pictures of a preset fitted on test pictures has seen the test part |

**Known not to show what real pictures show.** `dataset.KNOWN_MISSES` lists 22 points, which the
README of every data set prints. All but the last stand for findings of the experiments with which
the instrument was designed, on networks that stood in for those of a capillary model, and are
given as they were found there. With this package the bench measured two of them again (points 8
and 15, [validation.md](validation.md), section 7.3), and the measurement of pictures of the
package against the scans of a public set read rows that belong to several others, for `plex_3mm`
alone and on networks of the capillary model: the share of vessel pixels of a slab, its black
pixels, the closed share and the beading of the capillary bed, the width of capillary ridges and
the lines that motion leaves ([validation.md](validation.md), section 7.8, has each with its
numbers). No point was reworded for that reading, which is of one preset as it stands and fitted
nothing, nor for the same rows of networks with side trees, under that preset and under
`plex_3mm_matched` (section 7.10 there). The last point is of eyes that the package grew without
side trees, and has a paragraph of its own below. None is of a network with side trees or of a
picture of `plex_3mm_matched`. In short, of the first 21: the brightness of capillaries against
wide vessels and the fullness of a slab are not met together, nor the beading of capillaries and
the grain of wide vessels, nor the slab of both complexes with the two single slabs; the deep
slabs of the AngioVue and Triton presets are too full; the share of black pixels is far off on
three presets; the mix of lines that motion leaves is not met; a scan of low signal strength does
not lose capillaries; the plateau of a wide vessel does not change with its width; the edge of a
wide vessel is sharper than in real pictures, and capillary ridges are about a micrometre
narrower; rendered capillary beds are too closed and less beaded than real ones, and how much of
that is the network's and how much the instrument's has not been separated; and what differs
between two scans of one eye beyond noise, motion and settings is not modelled. No ophthalmologist
and no trained grader has judged a picture of this instrument in a blind test. Judges that were AI
vision models told pictures of two earlier forms of the chain from real ones at once; what such
readers made of pictures of `plex_3mm_matched` is in [validation.md](validation.md), section 7.9,
and what they made of those of `plex_3mm_export` in sections 7.11 and 7.12.

**The dark middle of the deep slab of a PLEX Elite preset.** The last of the known misses is of
eyes that the package grew without side trees. Under `plex_3mm` the deep slab of such an eye has a
wider dark middle than the real pictures that it was held against: the vessel nearest to the centre
of that middle lies 801 um from it in the median of 24 rendered pictures of eight eyes, and 528 um
in the median of 79 real scans of 3 mm of the AROMA data set, which are of one PLEX Elite 9000
([validation.md](validation.md), section 7.8, has the measurement, its scope and the other rows
that say the same). The cause, as far as it is known, is geometry. It was computed on the networks
of the same eight eyes, with nothing rendered (medians over the eight eyes, with the least and the
most). The deep bed of the model begins 363 um (246 to 419) from the centre of the avascular zone,
and out to about 0.9 mm its lumens lie above the top of the deep slab, which the rule of the preset
puts at `ZEISS_IPL` (13.3): by 36 um at 0.35 to 0.40 mm, by 19 um at 0.6 mm, by 4 um at 0.8 mm and
by 0.3 um at 0.85 to 0.90 mm. Farther out they lie below it, by 5.9 um at 1.0 mm and by 13.5 um at
1.45 to 1.5 mm. A lumen above that top is in the superficial slab. So the first lumen that the deep
slab holds lies 761 um (677 to 819) from that centre, and half of the length of the capillaries of
the deep bed in a ring of 50 um lies in the slab from 880 um (834 to 934) on. The bed meets the top
at a flat angle: a micrometre of the depth of the top moves that radius by about 20 um (19.5; 15.9
to 21.7). These are numbers of the networks of the model, and they do not say whether it is the top
of the slab or the depth of the bed that differs from real eyes: which rule cut the real pictures
is not established (13.3), how far the surface fitted to the pigment epithelium lies above Bruch's
membrane is a share that the layer model assumes (12.2), and no number of a preset or of the model
was changed for it. `plex_6mm` cuts its deep slab by the same rule, and no picture of it was
measured. `plex_3mm_matched` begins its own 16 um above that place and `plex_3mm_export` 23 um
above it. Of eyes with side trees, by geometry alone and once, the first lumen that the deep slab
holds lies 633 um (556 to 742) from the centre of the avascular zone under `plex_3mm`, 468 um (407
to 530) under `plex_3mm_matched` and 420 um (360 to 458) under `plex_3mm_export` (medians over the
eyes 2001 to 2008, 11, 12 and 6001, with the least and the most). In pictures of the first eight of
them the vessel nearest to the centre of the dark middle of the deep slab lies 719 um from it under
`plex_3mm`, 545 um under `plex_3mm_matched` and 512 um under `plex_3mm_export`, for the 528 um of
the real scans ([validation.md](validation.md), sections 7.10 and 7.11): a higher cut, which was
set on printed pictures for the one and read on saved scans for the other (13.3), gives these scans
their dark middle as well.

**What the two single slabs of the presets for side trees show of the vessels at the fovea.** Those
of `plex_3mm_matched` meet 16 um above `ZEISS_IPL`, those of `plex_3mm_export` 23 um above it
(13.3). Counted once by a script on fields of 3 mm at the fovea of eleven eyes with side trees
(2001 to 2008, 11, 12 and 6001): the share of the length of a bed at which a depth cell of the
lumen belongs to a slab, by the rule of the labels (13.4), per cent, least to greatest over the
eyes. The length is that in space: the vessels between two beds go down steeply, and the plane of a
picture has 11 to 18 % of their length. The drawn vessels, the bed of the nerve fibre layer and the
superficial bed lie in the superficial slab whole, but for less than a thousandth of the two beds.

| Preset | Bed | In the superficial slab | In the deep slab | In both |
|---|---|---|---|---|
| `plex_3mm_matched` | intermediate | 80 to 89 | 28 to 38 | 16 to 20 |
| | deep | 3 to 6 | 97 to 99 | 1 to 3 |
| | vessels between beds | 62 to 68 | 39 to 47 | 7 to 10 |
| `plex_3mm_export` | intermediate | 61 to 70 | 46 to 56 | 14 to 17 |
| | deep | 1 to 3 | 99 to 100 | 1 to 2 |
| | vessels between beds | 52 to 60 | 47 to 56 | 7 to 9 |

A lumen at the place where the slabs meet can lie in a depth cell of either, and is then in both.
By the distance from the fovea, medians over the eyes:

| Preset | From the fovea, mm | Superficial slab, um | Deep slab, um | Intermediate bed, %: superficial, deep | Deep bed, %: superficial, deep |
|---|---|---|---|---|---|
| `plex_3mm_matched` | to 0.45 | 93 | 63 | 100, 0 | 100, 0 |
| | 0.45 to 0.8 | 127 | 77 | 100, 0 | 49, 77 |
| | 0.8 to 1.2 | 136 | 81 | 99, 13 | 0, 100 |
| | beyond 1.2 | 124 | 76 | 72, 52 | 0, 100 |
| `plex_3mm_export` | to 0.45 | 86 | 70 | 100, 0 | 100, 9 |
| | 0.45 to 0.8 | 120 | 84 | 100, 0 | 23, 93 |
| | 0.8 to 1.2 | 129 | 88 | 85, 34 | 0, 100 |
| | beyond 1.2 | 117 | 83 | 45, 73 | 0, 100 |

So the superficial picture has the whole of the superficial bed and, of the intermediate one, more
than eight tenths under the one preset and two thirds under the other, and about the fovea, where
the cut lies below the deep bed, the innermost lines of that bed as well. The deep picture has the
deep bed wherever it lies below the cut, and with it, farther than 1.2 mm from the fovea, half of
the intermediate bed under the one preset and nearly three quarters of it under the other. The
place of the cut decides how much of the intermediate bed the superficial slab has: cut 10, 16, 21,
23 and 25 um above `ZEISS_IPL` it holds 98, 85, 71, 64 and 59 % of its length (medians over the
same eyes). No picture of either slab is of all capillaries of a place. The slabs `all` and
`retina` hold every bed, and so does the truth in depth.

**The drift of `plex_3mm_matched` hides most of its events.** The preset carries the rate of the
events of motion, 0.95 a scan, from `plex_3mm`, where it was set so that the line detector of the
measures ([validation.md](validation.md), section 7.1) finds as many breaks along the rows as real
pictures have, 0.58 a picture. In the pictures of the preset it finds fewer. Counted once by a
script, on the superficial pictures of fields of 3 mm at the fovea of four eyes with side trees
(11, 12, 2001 and 6001), 12 nominal scans of each with 48 events in all: 17 breaks, 0.35 a picture,
with the drift; 71, 1.48 a picture, for the same events without it; none for the drift without an
event, and none in the 48 scans at rest. A break counts where the correlation of two neighbouring
rows falls by more than six robust standard deviations of such falls over the picture. A drift,
which displaces every row against the next, widens that spread: with it a fall counts from 0.47 to
0.54 on, and without it from 0.30 to 0.31 on (by eye, medians of four scans). So a picture of this
preset has 0.35 of these breaks, where its rate was set for 0.58. The step of the drift and the
rate of the events were never set together against both numbers, and no number was changed for
this: whoever fits the preset has to do that. `NOT_CLAIMED` has a line for it. `plex_3mm_export`
has the same drift and the same rate, and its drift hides less: on 88 nominal scans of eleven eyes,
with 99 events in all, 99 breaks, 1.12 a picture, 116 with a drift of 1.0 um and 140, 1.59 a
picture, without one. The 79 scans beside which its first fit was made have 0.61 a picture. In
sixty other nominal scans of it, whose 46 events are fewer than the 57 that its rate gives in the
mean, the detector found 36 ([validation.md](validation.md), section 7.11). The labels are not
concerned: where an A-scan was read is in the record of its scan and is not looked for in the
picture.

**Assumed, by the evidence of the presets** (each is an `A` entry): the speed `flow_v_ref`; the
travel of the beam, `scan_duty`; that the lumen scatters and not the column of red cells
(`scatter_inset_um` 0); the beam of the Triton presets, of `plex_3mm` and of `plex_6mm`, carried
from AngioVue; `flow_coupling`; the cut of Triton; the bottom of the slab `retina` of PLEX Elite
(13.3); a straight display, of six presets; the repeats of PLEX Elite at 6 mm, which were not found
in the publications (repeats are recorded and read by nothing); the steps and holds of an event of
motion; of the drift of `plex_3mm_matched`, that its steps are not evened and the share that is
taken back from one B-scan to the next; the sizes of every artifact that the randomiser draws.
**Known not to be right, by the same evidence:** `interscan_ms` of `angiovue_6mm_hd` and of
`plex_6mm` is the value of the 3 mm pattern and is not derived from their A-scans; `removal_residue`
of `plex_6mm` is carried from `plex_3mm` and is too small there; the motion numbers of the Triton
presets give too many bright lines. The slab `retina` of `plex_3mm` was held against real pictures
once, on pictures of eight eyes of the model ([validation.md](validation.md), section 7.8); that of
`plex_6mm`, the slab `all` of PLEX Elite and the slab `all` of Triton have not been held against a
real picture.

**Constants of the chain that no preset holds**, and that have no entry of evidence: the reflectance
at which flow is lost (one decade below the median scan, from half a decade on) and the floor of the
noise gain (0.55; its slope of 2.164 a decade is the line of Gao et al. 2016); the ranges of the
place, size and depth of a floater; the texture of a bright line (a coefficient of variation of
0.35) and the 50 um of tissue from which a rise is whole; that one event in six has a line of two
B-scans, and that no event begins within two B-scans of an end of a volume; the 0.2 V from which
flow that the removal took is marked; for a preset with gaps that the looks of two depth cells above
and below and of the 3 x 3 A-scans about a place count; that no more than 0.95 of all places lie in
a gap, and that a sharpness spreads no more than 0.8 of a flow; that the rule "factor" brings a row
to no less than a fifth and no more than five times what it is; the fixation offset and the share of
left eyes of a data set. They are assumptions of the code.

**Properties of the raster that a reader of the arrays should know.** The looks of a vessel
depend a little on how it is cut into pieces: near a joint a pixel also lies under the rounded
end of the next piece, which has more looks in the cells it fills, and the larger number stands.
In pieces of 10 to 12 um the looks under the axis of a capillary of 6.5 um add up to 2.31 on
average where one tube has 2.30, and those of a vessel of 60 um to 13.6 where one tube has 13.
The slope of a piece moves its lumen in depth and does not make it taller, and a piece without
length on the grid is a disc at the depth of its start. A network may cut its vessels into
pieces of any length: `check_network` does not look at it, and a piece that is longer than 15 um
in space is drawn as it is and counted (`segments_over_15um`), because a label takes the slab of
a piece from the depth cells at its middle (13.7).

**Known of the networks of the capillary model, and left as built.** Three things that the first
scenes of eyes of the model showed, in fields of two eyes. None is a statement about realism,
and nothing was changed for them.

- *Pieces longer than 15 um.* For the labels a piece is to be at most 15 um long, and the
  capillary model makes longer ones. Of the 122,240 pieces of the field of 3 mm at the fovea of
  one eye 4,020 are longer than 15 um in space: 3,237 of them in the plane already, up to
  22.75 um, most of them capillaries of a bed, and among the others 45 kept segments and stems
  that change their depth along a piece, up to 45.9 um in space. Of the 84,111 pieces that reach
  the fine grid of a scene of 3 mm at the fovea of that eye 2,766 are longer than 15 um, and
  10,361 of 321,037 in one of 6 mm. The instrument draws them as any other and counts them.
  Neither the capillary model nor the instrument splits a long piece, and which of the two is
  to is not settled.
- *A vessel below the cut of a slab.* Where two wide vessels cross in a thin retina, the one
  that passes below can lie deeper than the bottom of the slabs that a preset cuts by the rule
  of the Zeiss software (`ZEISS_OPL`, 13.2). In the field `temporal` of eye 2001 the slabs
  `superficial` and `all` of `plex_3mm` show such a vessel with a gap, in the pictures and in
  the lumen labels, and the slab `retina` has it whole: read on the lumen label of the slab
  `all`, the vessel is missing on either side of the crossing, over about 0.2 mm from end to
  end. The record of a shot counts the lumen that lies in none of the slabs of the scan
  (`lumen_outside_slabs`). Where the wide drawn vessels of the capillary model reach below the
  inner retina is said in [section 10](#10-known-differences-from-real-eyes), in point 6 of its
  capillary beds.
- *Pieces without a speed, and pieces at rest.* A network with a solved flow has pieces without
  a speed, where a part of the beds reaches no vein in what is saved (12.12), and pieces whose
  blood is at rest: 283 and 1,400 of the pieces of that field of 3 mm. The instrument gives the
  first their full signal and the second none (13.4), and the README of a data set counts both
  for its scenes. The command makes no such network itself: an eye that it grows is scanned
  without a solved flow (13.8).

**Not modelled:** the axial shape of the signal, and with it any volume of signal (the cells exist;
a picture in depth would need an axial point-spread function, and the truth in depth of 13.12 is
geometry and no such picture); any shadow of blood beyond "an A-scan sees the first `looks_max`
looks of blood" (what a slab loses to the removal of projections under a preset with that form
would look like one, 13.5); a source of the beading of capillaries other than the speckle, in the
six presets without gaps (in the two others they are one: in `plex_3mm_matched`, without speckle
and noise the ridge of a level capillary of 6.5, 5 and 4 um varies along its course by 0.42, 0.67
and 0.98 of its mean, standard deviation, with the gaps that the preset had when this was read,
`looks` 0.578 for 0.4 now, and without gaps not at all); the registration of two volumes beyond
their mean and the strips of a merged picture; an event of motion that begins inside a B-scan;
errors of a device in finding the surfaces of its slabs, also in a displaced B-scan; a loss of
capillaries with the signal strength of a scan; disease; the icon of the slab that the export of an
AngioVue stamps into a picture (the measures leave its place out of every picture of such a preset,
real or rendered: `octa_measures.valid_mask`). A beam that is far wider than any that the
randomiser draws reaches beyond the fine grid, finds nothing there and reads less at the edge of a
picture: from a defocus of 44 to 47 um at 3 mm and of 56 to 89 um at 6 mm, where the randomiser
draws 20 um at most. It is refused only where its filter would be longer than a filter of the chain
may be.

**The room beyond the field.** Of the eight A-scans that the fine grid reaches beyond the field,
six are for the largest displacement of an A-scan and two for the beam, and the border to which a
network has to be complete is counted the same way, for the beam of the preset (eight A-scans and
three sigmas of that beam). A scan that is out of focus has a wider beam: on the six presets with
a beam of 8.6 um the filter of the beam ends 1.25 to 1.75 A-scans from its centre without defocus,
1.5 to 2.5 at a defocus of 10 um and 2.25 to 4 at 20 um, by the preset, and on `plex_3mm_matched`
and `plex_3mm_export` where their own beams do; the randomiser gives a defocus to 2 % of the scans
of healthy eyes and to 19 to 27 % of those of a clinic. The step that displaces A-scans therefore
limits a displacement by the reach that the beam of its scan leaves on the grid (13.5), so that no
displaced A-scan reads beyond the grid, where everything is 0, and the record counts the A-scans
that it cut.

### 13.11 What a scene, a scan and its labels cost

Measured with the tests that build a dense network of four capillary beds under two wide vessels
in a process of their own (`tests/test_octa_acquire.py`, `tests/test_octa_labels.py`), in two
runs on a machine with four cores that other jobs shared, at a load of 1 to 4. The first time of
an entry is the time for which a processor worked for the process, which other jobs hardly move
and which the tests warn by (a scene that takes more than 40 s to build, a scan of more than 10
s); the second is the time by the clock in the same runs. The peak is that of the whole process.

| | `angiovue_3mm`, 94,305 pieces in the field | `plex_6mm`, 379,877 pieces in the field |
|---|---|---|
| `build_scene` | 1.0 to 1.1 s (1.1 s by the clock) | 2.9 to 3.0 s (2.9 to 3.1 s) |
| the first scan of a scene, all slabs (the beam step, which the scene then keeps) | 4.4 to 4.5 s (4.6 s) | 7.1 to 8.3 s (7.3 to 8.5 s) |
| every further scan with the same beam, with speckle and nothing else | 0.3 to 0.4 s (0.3 to 0.4 s) | 0.5 s (0.5 to 0.6 s) |
| the same with static noise and tails | 0.5 to 0.6 s (0.5 to 0.6 s) | 0.9 to 1.0 s (1.0 to 1.1 s) |
| the same with three times the motion of the device, in which 10,424 and 7,500 A-scans read beside their place | 0.8 to 0.9 s (0.8 to 0.9 s) | 1.2 s (1.2 to 1.3 s) |
| the measures of one picture (`octa_measures.measure_scan`) | 0.9 s (0.9 to 1.0 s) | 2.2 to 2.6 s (2.2 to 2.6 s) |
| peak of the process | 413 to 415 MB | 748 to 750 MB |
| the labels of a scan without motion, 50 and 59 of them, the first time (with what the scene keeps for the labels) | 8.9 to 9.5 s (9.2 to 9.8 s) | 21.7 to 26 s |
| the labels of a second scan | 2.3 to 2.5 s (2.3 to 2.6 s) | 11.8 s |
| the labels of a scan with three times the motion of the device | 3.4 to 3.7 s (3.5 to 4.0 s) | |
| the labels of a scan with every setting off its nominal value, a defocus among them | 11.2 s | 25.3 s |
| peak of the process with the labels | 664 to 665 MB | 1,572 MB (the scans alone 852 MB; with the labels on the fine grid 1,441 MB) |

The labels of `plex_6mm`, and those of a scan with every setting off its nominal value, were
measured once, with a script and not by a test, on the dense network with 455,164 pieces in its
tables and at a load of about 4.

The megabytes of the table are of before the labels of a scan stood on less memory (the last
part of this section). Since then the test of the labels at 3 mm printed a peak of 618 to 619 MB
in three runs, where the table has 664 to 665 MB, and the tests of the scans printed 406 MB at 3
mm and 706 MB at 6 mm in one run, where it has 413 to 415 and 748 to 750 MB. Those runs were
made at a load of 2 or less, where the table was measured at 1 to 4, so their seconds, which are
lower throughout (6.5 to 6.8 s for the first labels of a scene, 1.7 to 1.8 s for those of a
second scan, 2.5 to 2.6 s for those of the scan that moved), do not say what the change did to
the time. The labels at 6 mm were not measured again.

The tests hold the two processes of the scans under 0.9 and 2 GB, that of the labels at 3 mm under
1.2 GB, and under 2 GB two scenes at the largest pattern that a data set takes (512 A-scans a side,
pictures of 1,024 pixels, two volumes): a stand-in scene of 6 mm with its truth in depth on the 128
depth cells that a volume may have at the most, three scans and their labels (1,495 to 1,540 MB as
measured, below), and the scene of a grown eye as the command writes it (with side trees 1,724 to
1,833 MB in four runs with the beds as they are now, and 1,728 to 1,862 MB in thirteen before;
without them 1,761 to 1,795 MB in fourteen; and up to 1,868 MB on the machines of the build on
GitHub; below). A scan whose beam has another width than the last two, as a scan that is out of
focus has, lays the beam again and costs as much as a first scan, and its labels cost what the
first labels of a scene cost (11.2 s against 2.8 s at 3 mm). Thirty scans of one scene with the
pattern of `angiovue_3mm`, each as the randomiser draws it for a clinic, eight of them out of
focus, 21 with displaced A-scans and three with a blink, leave a process as large as three do (324
to 325 MB resident after the third and 321 to 322 MB after the last, in the two runs), which a test
holds: a scene keeps what was computed for two beams and no more, and a data set has it let go of
them before each scan that is out of focus, and between the steps of every scan where its cells
take more than a bound for a beam (13.8).

The data set command, on a stand-in network of 135,135 pieces in a field of 3 mm, wrote 8 scans of 2
eyes with `angiovue_3mm` and `plex_3mm`, two scans of a scene, in 76 s by the clock and 74 s of
work, with a peak of 723 MB and 8.9 MB of files: for a scan about 1 s for its scene, 0.6 to 4.7 s
for the acquisition, 3.3 to 9.8 s for the labels and 0.2 s for writing its files (`times/<id>.json`
has the seconds of every scan). With `plex_6mm` on the dense network of 6 mm the command wrote 2
scans with the labels on the fine grid, the labels as pictures and the networks in 57 s, with a peak
of 1,601 MB (one run). Both runs were made before a data set held the truth in depth of its scenes,
which adds the files and the work of the paragraphs below, and neither was made again. Before its
first scan a command checks every scan that it is to make (13.8), at about 7 ms a scan. That is the
cost with the presets. With a speckle that is correlated in depth (`speckle_depth_um` above 0,
which no preset has) the check computes the unit V for the speckle setting of every drawn scan: on a
copy of `plex_3mm` with 20 um, 0.6 to 0.7 s of work a scan in the quickest of four runs and up to
1.0 s in the others, on a machine that other jobs shared, so that a thousand such scans are checked
for ten minutes or more before the first is made.

Where the command grows its eyes, the eye and the network of its field come first. `octa_dataset
OUT --eyes 12`, which makes one scan of 3 mm at the fovea under `plex_3mm_export` of an eye with
side trees, took 137 s at a load of 1, with a peak of 1,022 MB and 16.5 MB of files (one run): 101
s for the eye and its network, 1 s for the scene, 5 s for its truth in depth, 9 s for the
acquisition, 3 s for what the scan could show and 16 s for its labels. The same command a second
time took 1 s and changed no file. **The other numbers of this paragraph are of eyes without side
trees**, which the command grew before. One eye with one scene of 3 mm at the fovea and two scans
(`--eyes 2001 --presets plex_3mm --fields fovea --scans-per-scene 2`) took 56 s in each of two
runs, on a machine that other jobs shared (a load of about 3), with a peak of 662 and 665 MB and
20.0 MB of files: 7.8 MB for the four files of the network of its scene, 4.2 MB for the truth and
2.4 MB for the cells of the instrument, 4.2 MB for the labels of the two scans, 0.75 MB for their
pictures and 0.43 MB for what they could show. Built once from Python (`scene_of`), that scene took
about 6 s for the growth of the eye, 1 s for its node table, 1 s for its plan and 9 s for the
network of the field (117,314 nodes and 122,577 pieces, of which 84,111 reach the fine grid of the
scene); a scene of 6 mm at the fovea of the same eye took 21 s for its network of 380,979 pieces.
The process that built that scene, scanned it once and made its labels took 1.2 GB at its peak, and
one of 6 mm on the nerve head 1.4 GB, both before a scene had a truth. With it, the processes of
the four scenes of 6 mm at the fovea in the table of eyes of the model below took 1,171 to 1,506
MB, each with four scans, and a field of 6 mm on the nerve head of the eye whose lumens reach
deepest took 1,631 and 1,654 MB with one scan of `plex_6mm` on its 500 A-scans (two runs) and 2,113
to 2,129 MB with one scan of `angiovue_6mm_hd` on 512 A-scans and pictures of 1,024 pixels (four
runs; below, and 13.8). All of these megabytes are of before the labels of a scan stood on less
memory; the last scene takes 1,525.4 and 1,534.5 MB since (two runs; the last part of this
section). Of the two runs that the tests make, the smaller, an eye of a coarse plexus with one scan
on 100 A-scans over 1 mm, took 13 and 14 s as a command, and 0.34 GB as a process of its own, which
was measured before as well and not again; the larger, the nerve head of eye 2003 at the largest
pattern with one scan, took 172 to 193 s and 1,761 to 1,784 MB (eight runs of its test; 196 to 305
s and 1,767 to 1,795 MB in six runs since; the last part of this section has it with side trees, as
the test makes it now).

**The truth in depth of a scene** (`truth.py`, which draws with `tubes.py`; 13.12). The numbers
of the table that follows, and of the paragraphs on the rule alone and on the data set of the
tests after it, are of stand-ins: the dense network of the tests, or copies of a prototype
field. What the truth of an eye of the model costs comes after them.
Measured with a script, each run a process of its own, on the dense network as a network of the
exchange format, with its four depths as the four beds, on the same machine at a load of 5 to 7:
the scene, then what a data set makes of it before its first scan, in that order. The truth is
drawn, checked and measured while the scene is alive, and dropped before the cover of the cells
is made. The first time is again the work of the processor, the second the time by the clock; a
peak is that of the whole process up to that step.

| | `plex_3mm`: 300 A-scans of 10 um, 4 x 4 sample lines, 135,135 pieces in the tables | `angiovue_6mm_hd` at the largest pattern that a data set takes: 512 A-scans of 11.7 um, 8 x 8 sample lines, 431,500 pieces |
|---|---|---|
| `build_scene` | 1.1 to 1.7 s (1.5 to 2.6 s) | 2.9 to 3.3 s (3.9 to 6.2 s) |
| `truth.through_each_other`: the vessels through each other, counted on the graph before a volume is drawn | 0.4 to 0.5 s (0.4 to 0.5 s) | 2.0 s (2.0 to 2.1 s) |
| `truth.volume`: the tubes on 64 depth cells, the labels of a voxel and its layer | 1.9 s (3.0 s) | 13.9 to 18.3 s (19.8 to 35.1 s) |
| `truth.check` | 0.2 s (0.3 s) | 0.7 to 0.9 s (1.0 to 1.8 s) |
| `truth.measures`: every kind and every bed drawn by itself, eight drawings here, each of which then named the piece of every voxel (below) | 4.1 to 4.5 s (6.1 to 9.8 s) | 29.0 to 37.4 s (49 to 104 s) |
| `truth.against_cells`, `truth.flipped`, `truth.digest` and, with the truth dropped, `truth.cells` | 0.4 to 0.5 s (0.5 to 1.4 s) | 1.3 to 1.5 s (2.6 to 3.2 s) |
| the arrays of the truth; the cover of all cells | 115 MB; 92 MB | 336 MB; 268 MB |
| peak after `truth.volume` | 461 MB | 900 to 908 MB |
| peak after the measures, which was then that of all the steps above | 530 to 537 MB | 1,204 to 1,213 MB |
| peak after one scan without motion more, with its labels and `truth.shown` (0.03 and 0.2 s) | 581 MB | 1,279 MB |

The 3 mm scene was measured six times, five of them by the test that holds its process under 1.0
GB and 60 s of work (`tests/test_octa_truth.py`), and the largest pattern twice. The measures
draw the pieces of every kind, of every bed and of arteries and veins together, each group by
itself, so every piece is drawn three times in all. In the runs of the table each of those
drawings named the piece, the centre line, the kinds and the beds of every voxel, as a drawing
of the truth does: the measures took two to three times as long as the truth (2.0 to 2.4 times
in the two columns above) and set the peak of the steps. A drawing of the measures now makes the
lumen alone (`tubes._lumen_alone`): it lays no chord on the voxels for the piece, the kinds and
the beds of a voxel and marks no centre line, which was most of the work of a drawing. The test
of the 3 mm scene then gave 1.7 s for the measures in each of three runs, beside 1.2 s for the
truth drawn and checked, and a peak of its process of 475 to 476 MB, where three runs with the
measures of before gave 2.7 to 3.6 s and 519 to 535 MB in the same hour (at a load of 1.1 to
1.3). At the largest pattern a script that takes the steps of the test of the bound (13.8) gave
14 to 18 s for the measures on 64 cells (three runs; 27 to 30 s before) and 15 and 21 s on 128
cells (two runs; 36 and 32 s before), where the volume of the truth took 11 to 16 s; the
megabytes of those runs are in the paragraphs on a data set below. These are other scripts and
another load than those of the table, whose rows they do not continue. The numbers are those
that one drawing would give which computes the chords of a band once and unites them by group,
the three kinds, the five beds and arteries and veins together: that is a way to faster measures
still, and it is not built. The count on the graph was measured after the other rows, at a load
of 1 to 3: three times at 3 mm and twice at the largest pattern in a process that held the
tables alone, where it found 5,041 and 19,823 pairs (the lines of the dense network cross
without a node) and took 61 to 62 MB and 136 to 144 MB above the tables, less than the arrays of
a truth; and three times by the test of the 3 mm scene, whose process peaked at 519 to 520 MB
with the count and at 523 MB before there was one. It is made before the truth is drawn and
moves no peak of this table. The measures count the voxels by vessel and layer from the arrays,
without a drawing, and took 4.0 to 4.1 s in those three runs, as before; they take 1.7 s since
their drawings make the lumen alone. One band of 16 rows of A-scans with 8 x 8 sample lines
is what stands beside the arrays while they are drawn. No file was packed or written in these
runs, and the network lists no crossing.

The second run at the largest pattern took the scans as the test of that bound takes them (13.8):
the same scene with pictures of 1,024 pixels and the capillaries of a line as one strand, its
truth, measures and cells as above, and then, with the truth dropped, the nominal scan and a scan
with every setting off its nominal value, each with its labels and with `truth.shown`. The peak of
the process was 1,853 MB: 1,213 MB up to the cells, 1,450 MB after the labels of the first scan,
in which no A-scan was displaced, and 1,853 MB after those of the second, in which 18,208 A-scans
read another place, 64 of them beside the field. `truth.shown` took 0.2 and 0.9 s of work.

**The rule alone** (`tubes.shares`, no scene and no file; a script, a process of its own for
each run, on the same machine). The 95,058 pieces over one prototype field of 3 mm on 300
A-scans of 10 um with 4 x 4 sample lines: 5.7 s at a load of about 7 and a peak of 175 MB. A
stand-in for a field of 6 mm, four copies of a prototype field of 3 mm with 380,232 pieces in
all, on 500 A-scans of 12 um with 8 x 8 lines and 64 cells, all arrays laid on the voxels (192
MB): 20 s at a load of about 4 and 44 and 49 s at a load of about 7, with a peak of 503 to 507
MB in bands of 16 rows of A-scans, as a data set draws; 459 MB in bands of 8 rows and 669 MB in
bands of 32. Every band height gives the same whole number of units.

**In a data set.** The test of the bound of a pattern (13.8) holds the whole of a scene at that
bound in a process of its own: `angiovue_6mm_hd` on 512 A-scans with pictures of 1,024 pixels
and the dense network as a network of the exchange format (430,000 pieces, of which 359,572
reach the grid of the scene), written as a left eye. This part follows that test through what
was changed for its memory, in the order of time; what it takes now, with three scans, is in the
last part of this section. Until then it took the four files of the network, the truth
drawn, checked, counted against the cells, measured and written, then the cells and the row, and
then two scans with their 50 labels each and what each could show: a peak of 1,916 to 1,935 MB
in six runs on the shared machine (at a load of 3 to 7 where it was noted), in 180 s of the test
in a run of all tests and 316 s alone at a load of about 6. Those six runs were on the standard
depth axis of 64 cells. The test now holds the bound on the longest axis that a volume may have,
128 cells, with one capillary line of the network sunk to 615 um through the middle of the
field: the arrays of the truth, each drawing of the measures, the cover of the cells and what a
scan could show then have twice their voxels, and the peak of the process was 1,956 to 1,966 MB
in three runs, under the 2,048 MB of the test (226 s of the test alone): in the first of these
runs 1,746 MB up to the row of the scene, and the rest in the second scan. Without the files of
the scene the same reached 1,853 MB, as above.

Where that peak arose was then measured step by step, by a script that takes the steps of the
test and reads the high-water mark of its process around each of them: 1,716 MB in the largest
drawing of the measures of the truth, 1,545 MB in the labels of the first scan and 1,953 MB in
the labels of the second, which is out of focus. The scene then kept what it had computed for
two beams, for each the cells at the A-scans and what the A-scans see of them for the labels,
348 MB a beam, so that the labels of the scan out of focus were made beside what was kept for
the beam of the preset. A run now takes the scans of a scene that are in focus first and has the
scene let go of what it keeps for beams before each of the others (13.8), and the measures of a
truth let go of two maps of truth values before the tubes are drawn again, and of the lumen of a
bed before the next bed is drawn. With both the same script gave 1,679 MB in that drawing of the
measures, which was then the largest step, 1,538 MB in the labels of the first scan and 1,605 MB
in those of the second; and on the standard axis of 64 cells 1,244 MB in the drawing and 1,586
MB in the labels of the second scan, the largest step there. The test alone reached 1,960, 1,963
and 1,967 MB in three runs before and 1,658, 1,688 and 1,689 MB in three runs after (191 to 217
s of the test, at a load of 3.4 to 4.1). The command itself, writing two scans of that scene at
the bound from the files of its network, the second of them out of focus, reached 1,928 MB
before and 1,617 MB after, one run each. No byte of a file changed by it: not in the 29 files of
that run but the seconds of its steps, not in the seven files of the scene as the script writes
them, and not in the files of two small data sets of eight drawn scans a scene, on a device of
one volume and on one of two, in which three scenes of four had a scan out of focus that was
taken later than its number says.

The measures then drew every kind and every bed as its lumen alone (`tubes._lumen_alone`). A
drawing that names the piece, the centre line, the kinds and the beds of every voxel lays 13
bytes on a voxel at its return (416 MB for this scene, 364 MB for the nerve head of eye 2006 on
512 A-scans and 112 cells) and, while a band of rows is drawn, the chords of every piece on the
cells for those names: such a call asked for up to 592 MB at one time for the capillaries of
this scene and for up to 656 MB for the bed of the drawn vessels of that nerve head (megabytes
of 2^20 bytes, as tracemalloc counts what is asked for). The lumen alone is 2 bytes a voxel, and
no chord is laid for a name: beside the arrays that they are given, the measures of a small
network on 128 cells asked for 15.4 bytes a voxel at one time before and for 4.1 after. Two runs
each of a script that takes the steps of the test gave 1,685 and 1,723 MB in the measures before
and 1,368 and 1,397 MB after, and the labels of the second scan are the largest step again
(1,622 and 1,674 MB); on the standard axis the measures held 1,273 to 1,283 MB before and 1,079
to 1,114 MB after, under the labels of the second scan (1,621 to 1,623 MB and 1,622 to 1,648 MB,
three runs each). The test alone reached 1,657 to 1,722 MB in eight runs before and 1,621 to
1,664 MB in eight runs after (112 to 169 s and 113 to 142 s of the test, at a load of 0.9 to
1.5). No number of a row and no byte of a file changed by it but the seconds of the steps: not
in the seven files of the scene of the test, on 128 and on 64 cells, and not in the files of
seven scenes of eye 2006 (3 mm at the fovea with `plex_3mm` as a left and as a right eye, 3 mm
on the nerve head, 6 mm at the fovea with `plex_6mm`, and 6 mm on the nerve head with `plex_6mm`
on 500 and on 512 A-scans and with `angiovue_6mm_hd` on 512 A-scans and pictures of 1,024
pixels) and of one of eye 2003 (6 mm on the nerve head with `angiovue_6mm_hd`, from the files of
its network).

The files of the scene of the test, which is no eye: 7.2 MB for the truth (965,881 voxels with
lumen in 64 depth cells), 4.4 MB for the cells and 7.7 MB for the four files of the network. On
the small pattern of the tests (`plex_3mm` on 100 A-scans of 10 um over 1 mm, a stand-in of
20,008 pieces): 0.31 MB for the truth, 0.19 MB for the cells, 0.81 MB for the network and 0.02
MB for what a scan could show, beside 0.24 MB of labels a scan; the files of a scene take 1.0 to
1.3 s there (`truth` in `times/<id>.json`) and what a scan could show 5 ms (`shown`).

**On eyes of the model.** The eight scenes of the eyes 2001 to 2008 that one run of the command
wrote without networks, when it grew eyes without side trees, one process an eye, on a machine
of four cores that other jobs shared, at a load of 2 to 5 (13.7 says which scenes, what their
truth shows, and that they are other networks since). A megabyte of a file, and of its
arrays unpacked, is 10^6 bytes here; a megabyte of what a process held, in the last row of the
table and in the paragraphs after it, is 2^20 bytes. The seconds are those of `times/<id>.json`,
by the clock of a loaded machine, and a peak is that of the process of the command for a scene
with its four scans, five in the temporal field.

| | 3 mm at the fovea, `plex_3mm` (two eyes) | 3 mm temporal, `plex_3mm` (one eye) | 3 mm on the nerve head, `plex_3mm`, 112 depth cells (one eye) | 6 mm at the fovea, `plex_6mm`, 500 A-scans (two eyes) | 6 mm at the fovea, `angiovue_6mm_hd`, 400 A-scans (two eyes) |
|---|---|---|---|---|---|
| pieces of the network | 129,237 and 161,293 | 80,578 | 123,177 | 376,318 and 409,878 | 383,615 and 390,708 |
| the four files of the network | 8.1 and 9.5 MB | 5.4 MB | 7.7 MB | 21.4 and 22.9 MB | 21.7 and 22.0 MB |
| the truth file; its arrays unpacked | 4.4 and 4.8 MB; 115 MB | 3.0 MB; 115 MB | 5.6 MB; 202 MB | 13.7 and 15.4 MB; 320 MB | 11.1 and 11.3 MB; 205 MB |
| the cells file; `cover` unpacked | 2.6 and 2.9 MB; 92 MB | 1.7 MB; 92 MB | 3.1 MB; 161 MB | 7.8 and 8.7 MB; 256 MB | 6.1 and 6.2 MB; 164 MB |
| a scan: its pictures, its labels and what it could show | 0.36, 2.2 to 2.3 and 0.2 MB | 0.36, 1.8 and 0.13 MB | 0.37, 1.9 and 0.30 MB | 1.1, 6.4 to 6.6 and 0.6 to 0.7 MB | 0.36, 3.9 and 0.5 MB |
| a scene with one scan | 18 and 20 MB | 12 MB | 19 MB | 51 and 55 MB | 44 MB |
| the network, with the growth of its eye | 22 s | 17 s | 20 s | 31 and 35 s | 30 and 36 s |
| the truth with its checks, its measures and its files | 9 and 10 s | 13 s | 30 s | 68 and 102 s | 44 and 47 s |
| the first scan, and its labels | 4 s, and 10 s | 3 s, and 9 s | 6 s, and 16 s | 11 and 14 s, and 35 and 36 s | 13 s, and 31 and 35 s |
| the process of the command for the scene with its scans: seconds; peak | 72 and 74 s; 696 and 733 MB | 73 s; 638 MB | 103 s; 869 MB | 216 and 302 s; 1,450 and 1,506 MB | 179 s; 1,171 and 1,206 MB |

The network is the largest part of every scene (41 to 50 % of a scene with one scan), and the
tables and documents of a data set take 0.26 to 0.27 MB. A later scan of a scene took 0.6 to 1.9
s and its labels 4 to 7 s at 3 mm, and 1.9 to 16 s and 10 to 44 s at 6 mm, the most for a scan
that moved, for which the beam is laid again where its A-scans read. The truth is 25 to 34 % of
the seconds of a scene of 6 mm with four scans, and the closing step of a data set took 2.3 to
4.0 s. The seconds of the truth in this table, and the peak of the scene on the nerve head, are
of measures whose drawings named the piece of every voxel; the eight scenes were not written
again since the measures draw the lumen alone, nor since a capillary of the nerve fibre layer
on one node is none: of the two scenes of `angiovue_6mm_hd`, that of eye 2006 held one, of 23
pieces (13.7). On eye 2006 with one scan, with the
measures that draw the lumen alone, everything of the truth of a scene took 5.5 to 7.2 s at 3 mm
at the fovea (five runs, one of them with the eye written as a right eye; 6.4 to 7.9 s with the
measures of before), 14 s at 3 mm on the nerve head (18 s before), 40 s at 6 mm at the fovea
with `plex_6mm` (56 s before) and 74 and 75 s at 6 mm on the nerve head with `plex_6mm` on its
500 A-scans (111 and 115 s before). Those runs were made before a capillary on one node was
none, each pair of before and after on one network. The field of 6 mm on the nerve head held
such a capillary then, by rows of its scenes that were kept of runs of that time (those of the
megabytes of the next paragraph among them): the network of its scene under `angiovue_6mm_hd` at
the largest pattern had 337,600 pieces and that of its scene under `plex_6mm`, on its 500
A-scans as on 512, 334,958, and they have 337,577 and 334,935 in the runs of the last part of
this section, each at the centre that it had. In each that is 23 pieces and 0.26 mm of the bed
of the nerve fibre layer fewer, with the length of the arteries, of the veins and of every other
bed and the two counts of `truth.through_each_other` the same: the pieces and the length of the
capillary on one node of this eye (12.9), whose place the field holds at both centres. A network
of then that was kept, that of the scene under `plex_6mm` on 512 A-scans, holds the capillary
itself: a strand of 23 pieces of that bed that begins and ends at one node. So the megabytes
that were measured of these scenes then, the 2,113 to 2,129 MB of the first among them, are of
networks with 23 pieces more than those of the last part of this section. Of the other networks
of those runs no row was kept of a run that was made since such a capillary is none, so the rows
do not say whether one of them held one.

By step, in runs of the command with its steps wrapped, where a peak is what the process held at
the most during a step: at 3 mm at the fovea the volume of the truth took 1.5 s and its measures
5.2 s, and the largest step was the labels of a scan (726 MB, where the measures held 651 MB).
On the nerve head, on 112 cells, the volume took 6.4 s and the measures 19.5 s, and the measures
were the largest step (861 MB). At 6 mm with `plex_6mm` the volume took 27 s and the measures 61
s, three fifths of everything of the truth of the scene, and the labels of a scan were the
largest step again (1,511 MB, the measures 1,392 MB). Those runs were made while a drawing of
the measures named the piece of every voxel, with four scans and at the load of the table. Since
the measures draw the lumen alone, the same was measured on eye 2006 with one scan, at a load of
1 to 2 where it was noted, each time with the measures of before beside it; a megabyte of those
runs is 2^20 bytes. At 3 mm at the fovea with `plex_3mm` the measures take 2.0 to 2.7 s and hold
526 to 558 MB (five runs; 3.0 to 3.5 s and 566 to 593 MB before), and the largest step is the
labels of the scan (644 to 680 MB). On the nerve head at 3 mm, on 112 cells, the measures take
5.2 s and hold 675 MB, and the largest steps are the packing of a file (785 MB) and the labels
of the scan (779 MB); before, the measures were the largest step, with 885 MB in 10.2 s (one run
each). At 6 mm at the fovea with `plex_6mm` the measures take 18 s and hold 1,084 MB (33 s and
1,286 MB before), under the labels of the scan (1,468 MB, and 1,457 MB before; one run each). A
field of 6 mm on the nerve head, which the command takes, was written for that eye, whose lumens
reach deepest of the eight (112 depth cells). With `plex_6mm`, a device of one volume, the
largest step is the labels of the scan, with 1,631 and 1,654 MB on the 500 A-scans a side of
that preset (two runs) and 1,669 to 1,700 MB on 512 A-scans with pictures of 512 pixels (four
runs), where the measures of the truth hold 1,424 and 1,462 MB and take 36 and 33 s on 500
A-scans, and 1,423 to 1,476 MB and 40 to 42 s on 512; while a drawing of theirs named the piece
of every voxel the measures were the largest step both times (1,827 and 1,860 MB and 72 and 77 s
on 500 A-scans, 1,898 to 1,927 MB and 136 to 146 s on 512; 1,823 and 1,892 MB, in 100 and 151 s,
in one run each before those). That lies under the 2,048 MB which a test holds on a stand-in.
With `angiovue_6mm_hd`, a device of two volumes, on 512 A-scans with pictures of 1,024 pixels,
which is the pattern that the test holds on its stand-in, the same field with one scan took
2,113 to 2,129 MB (four runs: one with the measures of before and three with those of now), in
the labels of its scan, which was in focus and in which no A-scan was displaced: above the 2,048
MB of the test, with the measures of before as with those of now (they hold 1,437 to 1,455 MB
and take 43 to 51 s there, where they held 1,904 MB and took 148 s). And with `angiovue_6mm_hd`
on the 400 A-scans of that preset, on the nerve head of eye 2003 (112 cells), the largest step
was what a scan could show (`truth.shown`: 1,533 and 1,598 MB in two runs, the measures 1,103 and
1,161 MB; 1,512 MB in one run before, when the measures held 1,427 MB). All of this is measured
on two eyes, on one machine: a nerve head that needs more of the 128 depth cells was not met
(13.8). What a scan and its labels hold in this paragraph, and with it which step is the
largest, is of before the labels of a scan stood on less memory: the last part of this section
has what the scenes at 6 mm on the two nerve heads, and two scenes of 3 mm, take since. The
measures draw every piece three times, each time as its lumen alone; the one drawing that would
give the same numbers is not built.

The lines of code of the section "The truth in depth" of a README, run alone in a process, took
2.6 to 6.0 s and 588 MB for the data set of 3 mm at the fovea, 876 MB for the nerve head, 956 MB
for `angiovue_6mm_hd` and 1,353 MB for `plex_6mm` (the lines as they stood in that run, before
those that read the crossings were added): the lines that make the label of a slab hold
`cover` unpacked and two more arrays of its size, and the README of a data set says how large
`cover` is, from its rows. A truth drawn again from the four files of its
network in a fresh process (`interchange.load`, `truth.volume`) took 2.1 to 4.0 s and 400 to 461
MB at 3 mm away from the nerve head, 6.3 to 8.0 s and 540 to 554 MB on it, and 11.8 to 28.4 s
and 696 to 914 MB at 6 mm, and had the digest of its row every time (13.12).

**The labels of a scan with less memory.** Every megabyte of a scan or of its labels above is of
before three changes, none of which moves a byte of a file. *The labels of a scan stand on less
memory.* A map is let go where it was read for the last time, so that nothing of one depth cell
stands beside the next one under the beam, and of the drawing of a slab only the nearest line of
every pixel stays. What is the same for the sixteen fine pixels of an A-scan is held at the
A-scans: the cells that a slab holds at a place, and the level that hides a vessel. The piece of
every fine pixel of a slab is drawn only where a policy reads it. The record of a shot is held
to its form before anything is drawn, and its maps are laid on the grid of the picture where
they are entered. The cover of every kind and bed is drawn for the call and is not kept with the
scene. And an acquisition, as the reading of what a scan could show, lets go of the cells of a
volume with displaced A-scans, which are a copy, before it reads the next volume. *A run reads
what a scan could show before the labels of the scan are made*, and *a scene whose cells take
more than 192 MB for a beam keeps nothing for beams from one step of a scan to the next* (13.8
has both rules). In this part a megabyte is 2^20 bytes and a number of megabytes is the most
that the one process of a run held, as the system counts it; the runs were made one at a time on
the machine of four cores, at a load of 1 to 3, under Python 3.11 with numpy 2.4, and a scene is
of 6 mm unless 3 mm is said.

*No byte moved.* That was held in three ways, on the eyes 2003 and 2006. Ten commands were run
with the code of before and with the code of now and compared file by file and, in every
archive, array by array. They are: the nerve head of eye 2006 at the largest pattern (512
A-scans, pictures of 1,024 pixels) under `angiovue_6mm_hd` with two scans and the labels on the
fine grid, with one scan out of focus, and under another seed of the data set, as a right eye,
with one scan that moved in both volumes; the nerve head of eye 2003 at that pattern with four
scans of a clinic and the labels on the fine grid, the scans drawn with rates of the randomiser
at which every scan has a blink, a tilt and less light at its rim, nearly every scan a shadow,
and seven of ten are out of focus (the "four scans" of the tables below); `plex_6mm` on 512
A-scans on the nerve head of eye 2006 with four such scans; 3 mm at the fovea of eye 2003 under
`plex_3mm` with four scans of a clinic, and 3 mm on its nerve head with four scans at the rates
above and policies of the measurement's own, which read the piece of every fine pixel in every
slab; and one small scene under each of the three presets that carry a notice (13.3). Every file
but the seconds of the steps (`times/`) has the same SHA-256 in both runs, and every array the
same name, type, shape and bytes in the order of its archive: 381 files and 2,367 arrays in 102
archives, 1,930 of the arrays labels. Seven scenes of the two eyes were written by the code of
now in both ways of keeping, on 400 and on 512 A-scans, on one volume and on two: the same
bytes, and every command that was run twice gave the same bytes twice. And because a label is a
comparison of a number with a level, so that labels which agree do not show that the numbers
behind them agree, those numbers were compared as well, in two processes, the modules of before
against those of now: on four scenes of the nerve head of eye 2003 (a device of two volumes and
one of one; with and without a removal of projections; the weight of a tail as one number and as
a map through the shifts) and 14 scans (at rest, with a blink, in focus and moved, out of focus
and moved), what five functions of `labels.py` return, in the order of their calls (what the
A-scans see, what the displaced ones read, what a slab is expected to show, the level that hides
a vessel and the weight of a tail: 492 results, 488 of them arrays and four the weight of a tail
as one number), with the shots, what each scan could show and 1,239 labels. Nothing differs, and
the same comparison finds a change that is planted for it (262 differences in the four scans of
one scene).

*The stand-in at the largest pattern.* The test of the bound follows the order of a run and has
three scans in the place of two: the nominal scan, a scan in focus with three times the motion
of the device, in which 3,584 and 5,632 A-scans are displaced in the two volumes, and the scan
with every setting off its nominal value, which is out of focus (8,632 and 14,336). An
acquisition has its scene keep 144 MB for a beam, so the scene keeps (13.8). The process of the
test reached 1,495 to 1,540 MB in thirteen runs: 1,495 to 1,501 MB in eleven, and 1,518 and
1,540 MB in two, which were runs of the whole test file and for which no cause was found (a
third run of the whole file gave 1,495 MB). With two scans it had reached 1,621 to 1,664 MB
(eight runs, above). The test takes 112 to 137 s in nine runs at a load of 1.7 or less, where it
took 113 to 142 s with two scans; which of its steps is the largest now was not measured.

*Eyes of the model.* The scenes of the eyes 2003 and 2006 that were measured. Every number is of
one run of the command, so that two numbers are two runs. The cells of an acquisition are what
the first acquisition of a scene has the scene keep for its beam, by which a run decides whether
the scene keeps (13.8), and the last column has the same scene keeping, under a higher bound,
where it keeps nothing now. "Four scans" are those of a clinic with the raised rates, with the
labels on the fine grid as well.

| Scene | Depth cells with lumen; cells of an acquisition | With the code of before | Now | Now, the scene keeping |
|---|---|---|---|---|
| nerve head of eye 2006, `angiovue_6mm_hd` at the largest pattern: one scan in focus, no A-scan displaced | 101; 606 MB | 2,113 to 2,129 MB (four runs, above) | 1,525.4 and 1,534.5 MB | 1,885.5 MB (one run) |
| the same, its one scan out of focus | 101; 606 MB | 2,085.6 MB (one run) | 1,595.4 MB (one run) | |
| the same with the labels on the fine grid and a second scan, in focus with 3,584 and 7,680 A-scans displaced | 101; 606 MB | 2,816.7 MB (one run) | 1,763.6 MB (one run) | |
| the same nerve head under another seed of the data set: one scan in focus with 10,189 and 2,560 A-scans displaced | 102; 612 MB | 2,608.1 MB (one run) | 1,741.9 to 1,816.5 MB (three runs) | |
| nerve head of eye 2003, `angiovue_6mm_hd` at the largest pattern, four scans | 95; 570 MB | 2,696.4 MB (one run) | 1,779.8 and 1,822.3 MB | 2,211.0 MB (one run) |
| fovea of eye 2003, the same pattern, four scans, all of them out of focus | 39; 234 MB | | 1,686.6 and 1,691.9 MB | 1,931.0 and 1,951.8 MB |
| eye 2003, a field far temporal of the fovea (its centre at -5.5, 0), the same pattern, four scans, all of them out of focus | 35; 210 MB | | 1,499.6 and 1,500.6 MB | 1,684.3 and 1,691.6 MB |
| the same field under another seed of the data set | 25; 150 MB | | 1,639.6 and 1,642.9 MB: the scene keeps | |
| nerve head of eye 2006, `plex_6mm` on 512 A-scans with pictures of 512 pixels, four scans | 102; 306 MB | 1,986.3 MB (one run) | 1,550.0 and 1,601.6 MB | 1,780.1 and 1,781.6 MB |
| nerve head of eye 2003, `angiovue_6mm_hd` on its 400 A-scans, four scans | 95; 348 MB | | 1,278.7 and 1,343.0 MB | 1,526.1 and 1,530.1 MB |
| nerve head of eye 2006, the same | 101; 370 MB | | 1,316.7 and 1,326.8 MB | 1,481.2 and 1,482.3 MB |
| 3 mm on the nerve head of eye 2003, `plex_3mm`, four scans with policies that read the piece of every fine pixel | 95; 98 MB | 849.7 MB (one run) | 837.1 to 837.7 MB (three runs): the scene keeps | |
| 3 mm at the fovea of eye 2003, `plex_3mm`, four scans of a clinic | 37; 38 MB | 821.9 MB (one run) | 780.2 to 787.0 MB (three runs): the scene keeps | |

No run in the column of now lies above 1,822.3 MB, and two runs of one command lie up to 75 MB
apart. Where a scene keeps nothing, the most of its process lies in what a scan with A-scans
displaced in both volumes could show (the rows of 1,763.6, of 1,741.9 to 1,816.5, of 1,779.8 and
1,822.3 and of 1,316.7 and 1,326.8 MB), in the labels of such a scan (the scene at the fovea,
and the far temporal field with 210 MB of cells) or, where no scan comes that high, in the files
of the scene, before its first scan (the four other rows). Where a scene keeps, it lies in the
labels of a scan or in the files that are written after them. The megabytes that an acquisition
has a scene keep do not say how near the scene comes to 2 GB: the scene at the fovea keeps 234
MB and took 1,931.0 and 1,951.8 MB keeping them, where the nerve heads on 400 A-scans keep 348
and 370 MB and took 1,481.2 to 1,530.1 MB. In these scenes the megabytes go with the pattern,
pictures of 1,024 pixels on a fine grid of 2,112 pixels a side, and with the pieces of the field
(392,894 at the fovea of eye 2003, and 251,225 and 245,908 in the far temporal field), and not
with the cells.

By step, for the nerve head of eye 2003 at the largest pattern with its four scans, in the order
in which a run takes them, megabytes with the code of before and with the code as it is (one run
each). The number of a step is the mark of the process at its end where the mark rose in the
step; else it is the largest size of the process that was read in the step, every 10 ms, which
holds what the heap has free from the steps before, so that it says how large the process stood
and not what the step asks for. With the code of before the labels of a scan were made before
what it could show was read. The scene with its truth, before the first scan, stood at 1,609.7
and 1,603.4 MB.

| Scan | Acquisition: before; now | What the scan could show: before; now | Its labels: before; now |
|---|---|---|---|
| in focus, no A-scan displaced | 1,411.9; 1,405.5 MB | 2,036.5; 1,405.5 MB | 2,278.9; 1,519.6 MB |
| in focus, 2,560 A-scans displaced in one volume | 1,989.5; 1,406.0 MB | 2,274.5; 1,686.5 MB | 2,271.5; 1,595.7 MB |
| out of focus, 13,147 and 12,288 A-scans displaced | 2,015.4; 1,685.2 MB | 2,696.4; 1,779.8 MB | 2,353.0; 1,647.8 MB |
| out of focus, no A-scan displaced | 1,444.7; 1,462.3 MB | 2,101.5; 1,462.3 MB | 2,274.1; 1,517.6 MB |

*What keeping nothing costs* is seconds, where a later scan of a scene would have found
something kept: a scan in focus after the first, whose acquisition then lays the cells again and
whose labels work out again what the A-scans see. Seconds of the scenes with four scans, the
scene keeping and with nothing kept; two numbers are two runs:

| Scene | The second scan in focus: kept; nothing kept | The run of four scans: kept; nothing kept |
|---|---|---|
| nerve head of eye 2003 at the largest pattern | 25.1 s (one run); 82.8 and 85.4 s | 367 s (one run); 452 and 452 s |
| nerve head of eye 2006, `plex_6mm` on 512 A-scans | 19.4 and 20.3 s; 45.7 and 40.2 s | 261 and 245 s; 289 and 266 s |
| nerve head of eye 2003, `angiovue_6mm_hd` on its 400 A-scans | 11.5 and 11.4 s; 39.8 and 37.6 s | 207 and 202 s; 228 and 235 s |
| nerve head of eye 2006, the same | 12.8 and 11.3 s; 36.3 and 40.3 s | 197 and 200 s; 222 and 220 s |
| fovea of eye 2003 at the largest pattern, no scan in focus | | 265 and 288 s; 273 and 284 s |
| far temporal field of eye 2003 at the largest pattern, no scan in focus | | 217 and 217 s; 201 and 222 s |

A scan that is the first of its beam, as every scan out of focus is, costs the same both ways
within what two runs differ by, and so does a scene with one scan, which is the default of the
command: the nerve head of eye 2006 with its one scan took 177 s keeping (one run) and 164 and
181 s with nothing kept. These are seconds of one machine at a load of 1 to 2, on which runs of
one scan differed by up to a quarter.

*The test of a grown scene* (13.8) writes the scene of the row of 1,779.8 and 1,822.3 MB with one
scan in the place of four, its scan out of focus with 13,147 and 12,288 A-scans displaced, with the
labels on both grids and the closing step of the command. Its process reached 1,761 to 1,784 MB in
eight runs of the test, and the test took 172 to 193 s. In four runs of the test since, each made
beside other work on the machine, it reached 1,776, 1,790, 1,776 and 1,795 MB, two of them more
than the most of the eight, and the command took 217, 234, 226 and 196 s; and in two runs of
`tests/test_octa_dataset.py` alone since, with the tests of the data sets with side trees, 1,767 MB
and 218 s beside another job, and 1,794 MB and 305 s behind a restart of the machine, with no other
job on it (a load of 0.9 to 1.2, the run itself): the megabytes of that run are those of the
others, and its seconds are not. On three hosted machines of the build on GitHub, under Python
3.11, 3.12 and 3.13, where the scene is of another network (ten pieces more can reach its fine
grid), it reached 1,739, 1,861 and 1,815 MB, one run on each (13.8): the only megabytes of this
part that are not of the machine that its head names. All of that is of the scene without side
trees. With them, as the test has it now, the command took 1,835.5 MB and 426 s, 1,657 MB of it
before the first scan, and the test 1,838 MB and 391 s (one run each, beside other jobs). Since the
rules of its vessels were mended it took 1,832 to 1,862 MB in three runs (13.8), two of them in 294
and 295 s beside other jobs. Laid in lines throughout (431,413 pieces that can reach its fine grid)
it took 1,728 MB and 404 s, and with the next state of the beds (423,905 pieces) 1,761 and 1,766 MB
and 452 and 436 s (one and two runs of the test, beside other jobs). On the eye that the seed has
since the template of the engine leans (4.2; 425,284 pieces) it took 1,827 MB and 449 s (one run,
beside other jobs), and since the lines of the deep bed are ways (12.15; 451,711 pieces) 1,787,
1,800 and 1,845 MB and 329, 327 and 320 s (three runs, beside other jobs). With the beds as they
are now (397,618 pieces, in the first three runs 397,620) it took 1,724, 1,760, 1,740 and 1,833 MB
and 339, 368, 386 and 355 s (four runs, beside other jobs).

**With a drift of the eye.** Under a preset with a drift nearly every B-scan of every scan is
displaced, and the picture of such a scan falls into as many parts as it has shifts of its own.
Measured with a script, one run each, a process for every line, on the dense network of the tests
at a load of 5 to 6: the nominal scan of a preset without a drift, and the same with one (a step
of 2 um, evened over 0.5 B-scans, of which 0.02 is taken back). Seconds by the clock, and the most
that the process held in the step:

| Scene | Drift | The scan | What it could show | Its labels |
|---|---|---|---|---|
| 3 mm, `plex_3mm`: 300 A-scans, 94,481 pieces | none | 3.5 s; 371 MB | 0.1 s | 9.6 s; 557 MB |
| the same | 2 um, 144 parts | 2.4 s; 370 MB | 2.0 s; 394 MB | 14.3 s; 589 MB |
| 6 mm, `angiovue_6mm_hd` at the largest pattern: 512 A-scans, pictures of 1,024 pixels, 359,572 pieces | none | 17.7 s; 790 MB | 0.3 s | 29.3 s; 1,221 MB |
| the same | 2 um, 169 parts | 15.2 s; 728 MB | 14.2 s; 784 MB | 50.7 s; 1,238 MB |
| the same out of focus by 12 um, with three times the motion | 6 um, 400 parts | 16.5 s; 728 MB | 14.8 s; 826 MB | 55.2 s; 1,177 MB |

The labels that follow the parts of a picture (lines, strokes, calibres) are drawn for all parts
at once, and their time hardly grows with the number of parts. While each part was drawn after
the other, the labels of the scan of 144 parts took 66.1 s and 957 MB, and those of the scan
without a drift 15.0 s and 550 MB. The two scenes at the largest pattern that tests hold under
2,048 MB were taken once with this drift in their preset, by the steps of their tests: the
process of the stand-in with its three scans reached 1,516 MB, and that of the nerve head of eye
2003 with its one scan 1,691 MB (13.8 has what they reach without one). A scene keeps nothing of
a volume that is mostly displaced (13.5), so a later scan of a scene costs what the first does
under such a preset.

**With the looks and the slabs of `plex_3mm_matched`.** An A-scan of that preset sees more looks
of blood than one of `plex_3mm`, 12 in the place of 8. Measured with a script, one run each at a
load of 3.2 to 3.6, a process for every line, on the field of 3 mm at the fovea of eye 12 with
side trees (99,590 pieces on the fine grid, lumen in 34 depth cells), two nominal scans with all
labels. The seconds are of the first scan and of the second, by the clock; the scene took 1.0 to
1.3 s:

| Preset | A scan | What it could show | Its labels | Peak of the process |
|---|---|---|---|---|
| `plex_3mm_matched` | 3.6, 3.4 s | 2.5, 2.4 s | 15.0, 12.3 s | 651 MB |
| the same with 8 looks | 3.6, 3.5 s | 2.5, 2.5 s | 14.1, 12.8 s | 656 MB |
| `plex_3mm` | 2.7, 0.6 s | 0.0, 0.1 s | 7.3, 3.8 s | 616 MB |

So the looks cost a second at the most, and the slabs nothing that such a run shows. What the
labels and the second scan take more than under `plex_3mm` comes with the drift and the gaps: under
a drift a scene keeps nothing of a scan.

**With a loss to the removal of projections and a grey that it leaves** (`removal_loss`,
`removal_grey`, 13.5) every volume projects the cells above a slab once more, once for the two. On
the field of 3 mm at the fovea of eye 12 with side trees, as it was when this was measured (89,015
pieces in the field), three nominal scans of `plex_3mm_matched` took 5.40, 5.32 and 5.58 s of the
processor, the same three with the loss alone 5.71, 5.30 and 5.13 s, and with neither 5.33, 4.97
and 5.10 s: one run, the scans in turns in one process, begun at a load of 4.1. The labels of such
a scan took no longer, 18.7 to 19.1 s with both, 18.1 to 19.8 s with the loss alone and 15.6 to
21.3 s with neither. The process, which held a scene for each of the three, had 736 MB at its
most. A background of its own was not on in that run: it costs a Gaussian over the picture.

**Not measured:** an eye other than these eight, and at the largest pattern an eye other than
2003 and 2006; a nerve head that holds lumen in more than 102 depth cells or whose truth needs
more than 112 (13.8 has a reckoning for it); at the largest pattern, a scene of a grown eye on
two volumes that keeps and has a scan with A-scans displaced in both volumes (the stand-in of
the test is such a scene, and no eye), and a scene of one volume that keeps by the bound as it
is; a second machine, and another Python or numpy, but for the megabytes of the two tests at the
largest pattern on the machines of the build on GitHub (13.8); the sizes and the seconds of the
table of the eight scenes for a data set of the population `clinic`, or with more than five
scans a scene; a network with a solved flow, networks that are given, and a data set of more
than one scene, for what this part measures; and a field `temporal` of 6 mm, which the command
does not offer.

### 13.12 The truth in depth (`tubes.py`, `truth.py`)

A picture of the instrument is an en face projection, and its labels are maps (13.7). The truth
in depth is a volume: for every A-scan of a field and every 5 um of depth, how much of that
voxel is lumen, and of which vessel. It is of a scene and not of a scan. It is an exact label as
13.7 means the word, geometry of the network that is never detected in a picture; but it is the
network at rest and as true tubes, where the exact labels of a shot have the lumen as the
instrument draws it and where the scan read it.
`truth.volume(nodes, segments, meta, layer_grid, centre_mm, field_mm, a_scans)` draws it from
the tables of a network as tubes in space, by one rule, and from nothing else: of a preset it
takes the field and the number of A-scans, and two presets of one pattern that differ in their
beam, their slabs and the lumen that they draw have the same truth file to the byte, which a
test holds. A data set holds one truth file for every scene (13.8). Beside it, and never called
truth, it holds what the depth cells of the instrument hold over the field and, for every scan,
what that scan could show.

**It is geometry, and nobody has held it against a real volume.** A truth volume is no picture
of a device and no volume that a device could deliver: it has no signal, no noise, no tail under
a vessel, no blur of a beam and no motion, and no scan is read to make it. It is flat at its
top, because depth is counted from the inner limiting membrane of the layer model at each
A-scan; a real retina is curved. It is lumen and nothing else: no vessel wall and no tissue. It
is no model of the nerve head: the vessels that a network has there are tubes as any others, and
the truth draws them where they lie, also where they lie through each other ([section
10](#10-known-differences-from-real-eyes)). And it is the truth of a simulated network, not a
grading. The command draws the truth of the eyes that it grows (13.8), and it was measured once
on such eyes: on eight scenes of the eyes 2001 to 2008 that one run wrote on one machine, and
for the reach in depth and the crossings on 24 more fields of the same eyes (13.7 says which
scenes, and that they are other networks since). A number of this section that is of
those eyes says so, and what holds for eight eyes is not shown for another. The other numbers
are of tubes that a test plants, of the stand-in networks of the tests, or of six prototype
networks of 3 mm fields about a fovea, which are not part of the package, whose flow is not
solved and which were drawn while the rule was designed, partly with earlier forms of it; each
number says which.

**The rule** (`tubes.py`). A piece of vessel is every point within its lumen radius of the
straight line between its two nodes: a cylinder with a ball of the same radius at either end.
The lumen of a network is the union of its pieces, every place counted once. The ends of a piece
are `x`, `y` and `depth` of the node table and its radius is the column `radius` of the segment
table, also where a preset draws a narrower lumen in its pictures: the truth is the graph's, not
a device's. So a bend has no gap and no double count, and a vessel in four pieces is the vessel
in one; where the radius changes, the wider piece reaches into the thinner one with a rounded
shoulder; a free end is round, one radius beyond its node; and no piece is cut at the border of
a field. A piece with a radius of 0 has no lumen and is a piece all the same: it has a centre
line. Each of these is held by a test on planted tubes
([validation.md](validation.md), section 7.5).

**Sample lines and whole units.** An A-scan is cut into `lines` x `lines` equal squares, and
through the centre of each runs a sample line along the beam. `lines` is the smallest multiple
of 4 for which the lines are at most 2.5 um apart (`tubes.lines_per_a_scan`): 4 up to a pitch of
10 um, where the lines are the centres of the fine pixels of the instrument, and 8 up to 20 um.
A wider pitch is refused. A piece is convex, so a line meets it in one stretch of depth, its
chord, which is a closed form: the span of the ball at either node and of the cylinder between
its two end planes, written out with its brackets in the text of the module, because the order
of the operations decides last digits. Both ends of a chord are rounded to whole steps of depth,
1/256 um with 4 lines and 1/64 um with 8, a half upward; a chord that has no length after that
is none. On every line the chords of all pieces are merged where they overlap or touch, and the
`lumen` of a voxel is the number of steps of merged chord inside its depths, summed over its
lines. A voxel of 5 um so has 20,480 units with either number of lines (16 lines of 1,280 steps,
or 64 of 320), and `lumen / 20480` is the share of the voxel that is lumen: exact along the beam
to one step, sampled across. After the rounding everything is a whole number, so no sum, no
largest value and no bitwise "or" depends on the order of the pieces or on the bands of rows in
which they are drawn (16 rows of A-scans at a time): a test holds bands of 1, of 7 and of all
rows and a shuffled order of the pieces to the byte.

**Who has a voxel.** `piece` is the widest piece that has a chord of at least one step inside
the voxel on one of its lines, and among pieces of one radius the one with the smaller row of
the segment table. `kinds` and `beds` have a bit for every kind and every bed with such a chord.
The centre line is found without sample lines: `centreline` is the widest piece whose axis
passes through the voxel. The places at which an axis crosses the faces of the fine pixels (a
quarter of an A-scan a side) and of the depth cells are computed as quotients and put in order,
and the fine pixel and the cell that hold the middle of each stretch between two of them are
marked. All axis length over a field so lies in marked voxels, whether or not a sample line
meets the lumen. `vessel`, the hard label, is 1 where a voxel is at least half lumen or a centre
line passes: "at least half lumen" alone keeps a fifth of the voxels that the axis of a
capillary passes on cells of 5 um (19.4 % in prototype fields; of all voxels on a centre line,
wide vessels among them, 8 to 33 % are at least half lumen in the eight scenes of the eyes 2001
to 2008), so it is no mask of the capillaries.

**The arithmetic.** Up to the rounding the rule adds, subtracts, multiplies, divides and takes
square roots of 64-bit numbers, one operation at a time and in a fixed order, and compares; a
square is a product, and no floating-point numbers are summed over an axis. A processor can
round each of these in one way only. A test reads the syntax tree of `tubes.py` and holds the
exact set of numpy names that it uses, with no power operator and no matrix product among its
operators; the module imports numpy alone. So the same tables are meant to give the same arrays
on every machine. That is argued and held by stored digests, not shown: three digests of the
arrays of one planted set of 47 tubes (`tests/test_octa_tubes.py`) and one of all arrays of the
truth of a stand-in network of the tests (`tests/test_octa_truth.py`), which hold on Python
3.11, 3.12 and 3.13 with two versions of numpy on one machine, those of the tubes also with
numpy held to its baseline instructions. On the one machine that wrote the eight scenes of the
eyes 2001 to 2008, every truth drawn again from the four files of its network in a fresh
process had the digest of the row of its scene, also with the groups of instructions that
this numpy can switch off switched off, down to its baseline. The four stored digests have since
held on other machines as well: the three test jobs of the build on GitHub at commit 5aefbd0,
each on a hosted machine of its own, passed every test of the two files, on Python 3.11 with
numpy 2.4.6 and on Python 3.12 and 3.13 with numpy 2.5.5. The truths of the eight scenes were
drawn again on no second machine. The promise is about drawing the arrays from the files of a
network: a network that a generator grows would differ in its last digits between processors, as
a node table does (section 8), and so would its truth.

**The grid.** A volume has the axes (depth, row, column), so `array[k]` is an en face plane.
Across it has the A-scans of the scene at rest: `a_scans` rows and as many columns at the pitch
1000 `field_mm` / `a_scans` um, row 0 at the superior edge and column 0 at the smallest x, as in
every picture. Voxel (k, i, j) so lies under pixel (i, j) of every picture and label of a scan
that did not move, where a picture has one pixel an A-scan, as the pictures of the presets
have; where the params of a run give a preset another number of pixels, the volumes stay on the
A-scans, and a pixel and a voxel meet in millimetres only. Along depth it has the depth cells of
the instrument (13.4): cell c holds the depths from 5 c to 5 c + 5 um below the inner limiting
membrane of the layer model, which is the zero of the column `depth` of a network and not the
surface `z_ilm` of its layer file, and index k of an array is cell `first_cell` + k. A voxel is
a half-open box: it has its top, its superior face and its face of smaller x. A volume begins at
cell `FIRST_CELL` = -4, 20 um above the membrane, and has `CELLS` = 64 cells, to 300 um. Where a
lumen of a piece that can reach the field lies above or below, the axis grows by blocks of 16
cells until it holds every lumen (`truth.depth_axis`); more than 128 cells are refused. So index
k means one depth in every file with the standard axis, such files stack into a batch, and no
lumen is ever cut or left out. In the eyes 2001 to 2008 the standard axis holds every field
away from the nerve head that was drawn (3 mm and 6 mm at the fovea and 3 mm temporal of it, 24
fields): the deepest lower wall of a lumen lies 110 to 213 um below the membrane there, 175 to
207 um at 6 mm, and the deepest cell with lumen is cell 42 of the 60 below the membrane. No
field on the nerve head has the standard axis: at 3 mm it grows below, to 96 cells in five of
the eight eyes and to 112 in three, for lumens that reach 433 to 510 um, which leaves 21 of the
128 cells below the deepest lumen that was met. The top never grows: the highest upper wall of
a lumen lies 2.2 to 6.0 um below the membrane, and no voxel with lumen has the layer 0. That
128 cells are enough is so measured on eight eyes and assumed of another.

A file says its grid in two arrays, in the order of its axes: `origin_mm`, the place of the
centre of voxel (0, 0, 0) (its depth, its y and its x, in the frame of the node table), and
`step_mm`, what one step along each axis adds: 0.005 to the depth, a negative number to y,
because rows run from superior down, and to x a number that is negative in an eye that is
written as a left eye. So

    depth_mm, y_mm, x_mm = origin_mm + (k, i, j) * step_mm
    (k, i, j) = floor(((depth_mm, y_mm, x_mm) - origin_mm) / step_mm + 0.5)

without a branch for a left eye. Every array of a volume file of such an eye is flipped along
its column axis as it is written, as its pictures are (`truth.flipped`), and the x of a shift
changes its sign; the files of a network are never flipped.

**The arrays of a truth file** (`truth.VOLUMES` is their dictionary, and that of the two other
volume files):

| Array | Type | Unit or codes | No vessel | What it is | Where several pieces have lumen |
|---|---|---|---|---|---|
| `lumen` | uint16 | units; the share is `lumen / 20480` | 0 | the part of the voxel that lies inside the lumen of any piece | the union, counted once |
| `vessel` | uint8 | 0, 1 | 0 | the hard label: 1 where `lumen >= 10240` or a centre line passes | either makes it 1 |
| `piece` | int32 | row of the segment table | -1 | the widest piece with lumen in the voxel | the larger lumen radius; among equals the earlier row |
| `kind` | uint8 | 1 artery, 2 vein, 3 capillary | 0 | the kind of `piece` | as `piece` |
| `bed` | int8 | 0 nerve fibre layer, 1 superficial, 2 intermediate, 3 deep, 4 between beds | -1 | the bed of `piece`. Every drawn artery and vein has bed 1, wherever it lies, by the role table of the exchange format: bed 1 is not the superficial capillaries alone | as `piece` |
| `calibre_um` | float32 | um | 0 | the lumen diameter of `piece` | as `piece` |
| `centreline` | int32 | row of the segment table | -1 | the widest piece whose axis passes through the voxel | the larger lumen radius; among equals the earlier row |
| `kinds` | uint8 | bits: 1 artery, 2 vein, 4 capillary | 0 | every kind that has lumen in the voxel | all are named |
| `beds` | uint8 | bit `1 << bed` | 0 | every bed that has lumen in the voxel | all are named |
| `layer` | uint8 | 0 to 11 | every voxel has one | how many of the eleven surfaces of the layer file lie at or above the centre of the voxel, at the centre of its A-scan: 0 above `z_ilm`, 1 the nerve fibre layer, 2 the ganglion cell layer, 3 the inner plexiform, 4 the inner nuclear, 5 the outer plexiform layer, and so on to 11 below `z_bm` | does not depend on pieces |
| `origin_mm`, `step_mm` | float64, three numbers each | mm | | the grid, as above | |
| `first_cell`, `lines` | int64, one number each | | | the number of the first depth cell, and the sample lines along one side of an A-scan | |

`lumen` is a whole number of units and not a floating-point share, so that the lumen of a field
is one whole number whatever the bands and the order of the pieces, and no voxel that the
rounded chords reach is stored as 0 (a chord of less than one step on every line is none, 13.7).
One kind a voxel is not the whole truth, which is why a file has `kinds` and `beds`: in the
three scenes of 3 mm away from the nerve head of the eyes 2001 to 2008, 7,700 to 18,700 of
360,000 to 367,000 lumen voxels hold two kinds and 103 to 248 an artery and a vein, on the
nerve head 16,900 and 10,300 of 732,000, and in the four scenes of 6 mm 31,900 to 43,700 and
537 to 857 of 0.9 to 1.4 million; a score of arteries against veins has to be able to leave
those out. `truth.check(arrays, segments)` holds that the arrays are of one mind: `lumen`, `piece`,
`kind`, `bed`, `calibre_um`, `kinds` and `beds` say "none" in the same voxels, `kinds` has the
bit of `kind` and `beds` that of `bed`, `vessel` is the rule above on the stored arrays, and
`kind`, `bed` and `calibre_um` are those of row `piece` of the segment table. Not in a file: a
speed (a network of the package's format need not carry a solved flow), a number for a whole
drawn vessel (the format has none; `strand` of the segment table names the vessel between two
junctions on every piece of a bed), and the avascular zone.

**Beside the truth, and never called truth.** The instrument draws every piece as a level tube
with the radius that its preset draws (13.4): its depth cells are another raster than the true
tubes, and another owner's. `truth.cells(scene, first_cell, cells)` gives what those cells hold
over the field, on the depth axis of the truth: `cover` (bytes, on the fine pixels of the field:
the share of a fine pixel that lies over lumen in the cell, times 255, byte for byte what
`Scene.cell` gives) and, for every slab of the preset, the cells of the slab at every A-scan
(`slab_first_<slab>`, `slab_end_<slab>`: index n belongs when first <= n < end). The cover stays
on fine pixels because the lumen label of a slab is the largest cover over its cells on fine
pixels: averaged over the sixteen fine pixels of an A-scan first, the largest value fell short
of the label by 0.047 on average and by up to 0.548 in a pixel of one prototype field.
`truth.against_cells` counts where the two rasters part.

`truth.shown(scene, shot, first_cell, cells)` says for one scan where it could have shown flow:
`shown` is 1 where, in at least one volume of the scan, the A-scan read a signal above 0 in the
depth cell before any noise and saw looks there (`acquire.cells_at_a_scans`,
`acquire.looks_seen`), and the volume left some of that flow: no blink took its B-scan, and the
reflectance of the scan did not take the flow to nothing, as it does a decade below the median
scan (`compose.flow_factor`). In a preset of one volume the band of a blink is 0; with two volumes
it keeps what the second volume read. A dark line or a shadow that only dims a vessel does not
change it. It depends on the beam of the scan, the looks and the inset of the preset, the flow
weights, the shifts, the blinks and the reflectance, and not on noise, speckle, tails, their
removal, what a slab loses to it and the grey that it leaves, the display or the slabs. Nor does
it depend on the gaps of a preset that has them: a gap is what the looks of one scan found, as the
speckle is, and another scan has its gaps elsewhere. So it is a mask to lay on the truth and no
label: the beam is wider than a capillary, so it is also 1 beside a vessel (in the two scenes of 3
mm at the fovea of the eyes 2001 to 2008 a scan that did not move showed 604,000 and 699,000
voxels that hold no lumen, where 360,000 and 366,000 hold lumen), it leaves out the lower part of
a wide vessel, of which an A-scan sees the first looks alone (a third of the voxels of the hard
label in a temporal field and half on a nerve head, 13.7), and it does not say that a vessel
stands out from the noise or from a tail, which `visible_<slab>` says for a slab (13.7) and
nothing says in depth. In the five of the 33 scans of those eight scenes that hold a blink, the
blink takes 3,100 to 40,400 voxels, 0.15 to 4.1 % of what a scan of the same scene without one
shows, the least on the device of two volumes. Among 2,400 scans that the randomiser drew for
three presets no A-scan lay a decade below the median scan (the lowest 0.81 to 0.87 decades), and
44 of 400 seeds had a blink: with the ranges of the randomiser it is the blink that the second
condition takes out. It lies on the depth axis of the truth: a depth cell that the scene holds and
that axis does not, which a vessel beside the field can fill above -20 um or below 300 um, is not
in the array, and `truth.shown_beyond` counts the voxels that the scan could have shown there
(`voxels_shown_outside_axis` of the row of the scan; 13.7). The file of a scan also holds
`shift_px`, the shift of every A-scan in whole fine pixels (13.5): the A-scan at (row, column)
read `cover` at the fine columns C + sx and the fine rows R - sy of its own fine pixels (R, C), in
the frame of the picture as written. For an eye that is written as it is, those are the shifts of
the record of the shot, in the frame of the eye; for an eye that is written as a left eye the
columns are turned round and the x of every shift has the other sign. A shift reaches six A-scans
and `cover` holds the field and nothing beside it, so an A-scan near the border may have read
beside the field, which no file holds; `truth.displaced(shift_px)` counts the A-scans that read
another place and those that read beside the field. **The truth of a scene is the scene at rest.**
For a scan in which no A-scan was displaced, voxel (k, i, j) of `shown` is voxel (k, i, j) of the
truth. Of the 33 scans of the eight scenes of the eyes 2001 to 2008, 15 moved, each with 0.7 to
5.0 % of its A-scans displaced and at most 80 of them beside the field; as the randomiser draws
them for `angiovue_6mm_hd`, `plex_3mm` and `plex_6mm` (the plans of 1,000 scans each), 46.5 to
52.0 % of the scans move and 1.1 to 2.0 % of all A-scans are displaced, so that the truth at rest
lies under the whole picture of about every second scan and under 98 to 99 % of all A-scans. Under
a preset with a drift every scan moves and nearly every A-scan is displaced: there voxel (k, i, j)
of `shown` lies over the truth where `shift_px` says that its A-scan read, and the README of such
a data set has lines that read it so (13.8). The truth as a displaced scan read it is in no file:
`truth.volume(..., shifts=...)` draws it from the shifts of one volume, with the `layer` of the
A-scan's own place. It takes the shifts in the frame of the eye and gives its arrays in that
frame. Of the file of an eye that is written as a left eye, `truth.flipped` of the arrays gives
those shifts, and `truth.flipped` of what is drawn lies under `shown` as it is written; given as
the file has them, the shifts draw another truth and no error. A test draws the truth of every
scan that moved in a data set with a left and a right eye from the files alone and holds it
against a plain reading, the truth at rest of a field whose centre is moved by the shift: turned
back, no voxel of the displaced A-scans parts from it by more than 32 of 20,480 units, and not
turned back more than half of them do.

**The crossings** (`truth.crossings`). The description of a network lists the places where a drawn
artery crosses a drawn vein in the plane, each with the order that the eye planned
(`artery_on_top`); no capillary is in that list, and it names no piece and no depth. A drawn
vessel of the truth is a piece whose role is in `interchange.TREE_ROLES` of the format: a kept
segment of the node table or a stem (12.4, 12.6). The crossings follow that, and so do the
measures and the counts on the graph wherever they say drawn. A test holds it in each of the three
places on a network whose drawn vessels are stems (the crossings, the voxels of the drawn vessels
by layer, the vessels inside a drawn lumen): the networks of the other tests draw every artery and
vein with the first of the two roles, and the network of a grown eye has both. The order in the
volume is measured, not copied: for every listed place in the field, the pair of a drawn artery
piece and a drawn vein piece whose axes cross in the plane nearest the place, within
`CROSSING_REACH_UM` = 2 um, gives the depth of each axis at the crossing point and the two radii.
`artery_above` is 1 where the axis of the artery is the shallower and 0 where that of the vein is;
the gap is the distance of the two axes along depth at the crossing point less both radii, and
below 0 the two lumens lie through each other there. Lumens that lie through each other beside the
crossing point, as a steep vessel can, are not told by the gap: the lumen that an artery and a
vein both hold is a number of the measures, wherever it lies. Where no two pieces are found, or
the two axes have one depth, `artery_above` is -1; the row of a scene counts both
(`crossings_without_pieces`, `crossings_at_one_depth`), so that the crossings with the vein above
are those that are left. An end of a piece is part of it, and a listed place can lie on a node:
the crossing point is then computed for each of the pieces that end there, at 1 of one and at 0 of
the next, to a last digit either way. An end therefore counts to a billionth of the length of its
piece, and pairs whose points lie as near to the place as the nearest, within a millionth of a um,
are at one distance, of which the pair with the smaller rows is taken. Without the first, a
crossing on a node of one of the two vessels was lost where both quotients rounded outward (178
and 233 of 40,000 planted nodes), and without the second the rows followed the last digits of the
place. The pieces are found by geometry because a description does not name the rows of the two
vessels, and the 2 um were set before a network of an eye of the model was read. On the eyes 2001
to 2008 they found every pair: all 566 crossings that the networks of 32 fields list (3 mm and 6
mm at the fovea, 3 mm on the nerve head and temporal) had two pieces that cross within 2 um of the
listed place, in the eight scenes within 3.4e-12 um of it, none on a node of one of its pieces and
none with its two axes at one depth. Those were fields without side trees. With them a listed
place moves as the vessels do where branches draw them into corners (12.15), and a piece stays
straight: in the built boxes of seven fields all 62 pairs were found, 0.46 um beside the listed
place at the most. The artery is above in 360 of them. The order is another than the listed one in
45, of which 37 on the nerve head, and in 4 the lumens lie through each other at the crossing
point. A field lists 5 to 21 crossings at 3 mm at the fovea (11 in the median of the eight eyes),
26 to 47 at 6 mm (33.5), 12 to 27 at 3 mm on the nerve head and 2 to 5 temporal, with the rule
that draws kept segments and stems; the thinner of the two vessels has 20 um in the median of the
eight scenes. The A-scan of a place is the one whose half-open box holds it in the frame of the
eye, counted from the other side for the arrays of a left eye.

**The numbers of a scene** (`truth.measures`) are the columns of its row (13.8): counts of
voxels and sums of units from the arrays, and the volume and the length of every kind and of
every bed drawn by itself, because a sum of `lumen` over the voxels of a label is not the volume
of a bed (13.7). One table needs no drawing: the voxels with lumen in every layer by the vessel
that has each, which is the `piece` of the voxel, with the drawn arteries and veins in a list of
their own and the vessels that are not drawn by their beds (`voxels_drawn_and_beds_by_layer`). A
thin vessel does not have the voxels that it shares with a wider one, so the list of a bed is no
count of that bed drawn alone. `truth.tubes_of` is the one place where the numbers of the tables
become those of the rule, so that a data set and a recipient who draws the truth again start
from the same numbers, and `truth.digest(arrays)` is the SHA-256 of the names, types, shapes and
bytes of the arrays of a file, which the row of a scene holds for its truth file
(`truth_sha256`): it is of the arrays and not of the packed file, so whoever reads the file gets
that digest whatever packed it.

**Vessels through each other** (`truth.through_each_other`). Where two lumens lie through each
other a drawing has one lumen, as at a junction, so they are counted on the graph of the
network, without a volume, by the two rules with which the capillary beds are measured
(`crossings_without_a_junction` and `inside_drawn_lumens` of `vnv/capillary_anatomy.py`). The
truth has the rules as code of its own, because the instrument loads nothing of the validation
package, and counts over the field that it is given, with every piece of the tables that can
reach it, where the measures count over the field of the network. On a network whose field is
that of the truth the two give the same numbers: tests hold that on the eye in depth of the
tests in three fields, and on the network of a grown eye in a data set.
`pairs_through_each_other` is the number of pairs of pieces without a node in common whose axes
cross in the plane over the field, its border included, with the two axes nearer to each other
along depth at that point than the two lumen radii together, whatever the kinds of the two. The
axes are asked in parts of at most 12 um; a crossing at the very end of a piece is counted with
the piece that begins there, so that a vessel of several pieces is crossed once, and a piece
that runs along the beam crosses nothing. `length_mm_in_drawn_lumen` is the length of axis, in
space, of the pieces that are not drawn that lies over the field and inside the lumen of a drawn
artery or vein. Both are asked in parts of at most `INSIDE_PART_UM` = 2 um in the plane, and a
part is inside where its middle lies nearer in space to the middle of the nearest part of a
drawn piece of a like lumen (under 15 um, and from 15, 25, 40, 70 and 120 um) than the lumen
radius of that piece. A vessel that leaves a drawn vessel begins on its axis, which is no fault:
a part counts only where it lies further along the vessels that are not drawn, from the nearest
node at which one of them meets a drawn piece, than `FIRST_STRETCH_RADII` = 1.2 radii of the
drawn piece and `FIRST_STRETCH_UM` = 5 um. Neither count holds two vessels that run inside each
other without their axes crossing in the plane where neither is drawn; the lumen that an artery
and a vein both hold is a number of the measures, which draw them. Both look at a bounded number
of parts: at most 20 million parts of 2 um, which is 40 m of vessel about a field, and at most
20 million pairs of parts of 12 um that lie near enough to cross; more is refused by name before
an array of them is made. The dense network of the tests has 0.4 million such parts and 0.6
million such pairs in its field of 3 mm, and 1.7 and 2.2 million at the largest pattern that a
data set takes.

**What agrees with what.** To the last bit, each held by a test:

- within a file, the arrays are of one mind (`truth.check`), and `kind`, `bed` and `calibre_um`
  of a voxel are those of row `piece` of the segment table as the data set holds it;
- `layer` is the count of the surfaces of the layer file of the network, read one A-scan and one
  surface at a time;
- units are conserved: the sum of `lumen` over a file is the number of steps of merged chord
  over the field between the top and the bottom of the axis, and no lumen lies outside the axis;
- the truth is drawn again from the files: `truth.volume` on the four files of `networks/` and
  the numbers of the row of the scene gives the arrays of `truth/`, byte for byte, flipped for a
  left eye; and a sample of voxels is the rule asked point by point (72 voxels of the files of a
  data set of the tests, each within 4 units of 20,480 and at least 68 of them exactly);
- `cover` is `Scene.cell(c).cover` over the field for every cell that the scene holds and 0 for
  the others, and its largest value over the cells of a slab is the lumen of that slab on the
  fine grid;
- for a scene whose pictures have one pixel an A-scan, that largest cover over 255, averaged
  over the sixteen fine pixels of each A-scan, is the label `lumen_<slab>` with a largest
  difference of 0, for a scan that did not move and, once each volume reads through its shifts
  and the volumes are averaged, for one that moved (every slab of `plex_3mm` and of
  `angiovue_6mm_hd` on a stand-in network, in one numerical environment);
- the six numbers of the grid are the same in a file and in the row of its scene, and the
  centre, the field and the pixels of a scene are those of the rows of its scans.

Within a stated tolerance: the units of all pieces, and of every kind and every bed drawn alone,
times the volume of a voxel over 20,480, are the volume of the union of the tubes within 1 %
(`VOLUME_TOLERANCE`, an assumed bound), where the union is counted by a second computation on
lattice points, each once. Measured so: 0.994 to 1.006 for the nine groups of a stand-in network
of the tests (65 mm of vessel; a group with less than 5 mm of vessel is held within 3 %), and
0.997 to 1.003 for 90 planted tubes at random on A-scans of 10 um, six draws. On samples of
four of the eight scenes of the eyes 2001 to 2008 (4,000 to 16,000 voxels each, against a
lattice of points 0.5 um apart across and 1/8 um apart along depth) the lumen of the file was
0.9996 to 1.0005 of that of the lattice for all pieces, 0.9968 to 1.0012 for the capillaries
alone and 0.9998 to 1.0005 for the arteries and veins alone, each with a standard error of
0.002 or less; a sample is not a field, and its classes are by the pieces that reach a voxel,
not a kind or a bed drawn alone. The reference is
not pi r^2 times the length: lumens lie inside one another at every branch and a free end is a
ball, so a planted vessel with two branches has 1.04 of its union by that formula and four short
vessels with free ends 0.72.

What cannot hold, and is said and counted: the truth and the cells are two rasters
(`voxels_truth_only`, `voxels_cells_only` of a row: in the eight scenes of the eyes 2001 to
2008, 1,700 to 7,700 and 11,200 to 22,500 voxels at 3 mm, which is 0.5 to 1.4 % and 2.5 to
6.2 % of the voxels with lumen, and 68,000 to 93,000 and 16,700 to 21,900 at 6 mm, 6.6 to
7.6 % and 1.6 to 1.9 %; why the first share is several times larger at 6 mm was not looked
for. In prototype fields of 3 mm the level rule kept 0.72 to 0.73 of the height of the steep
pieces between beds, and 5.1 to 6.9 % of the pieces of the eight networks are steeper than 45
degrees); a projection of `lumen` is therefore not the lumen
label of a slab; a sum over labels is not the volume of a bed; and the faults of depth of a
network are shown as they are (13.7 has the last two with their sizes).

**How close a share is to the true share of volume.** Along the beam `lumen / 20480` is exact to
one step; across it is sampled. A tube along the beam is counted by whole sample lines: the least
and the greatest number of lines inside its lumen over the places where its axis can stand between
them, and what that is of its true cross-section (`tubes.lines_inside`), for the patterns of the
presets that carry no notice (`plex_3mm_matched` and `plex_3mm_export` have that of `plex_3mm`).
The count is taken at 256 x 256 places of the axis in one square of lines, so the least and the
greatest number are those of these places and no bounds: with 16 times as many places a side the
lumen of 12 um on a pitch of 12 um has 46 lines at the least where the table has 47, and that of
40 um on a pitch of 15 um 364 at the most where it has 363; for a lumen of 6 um, which the README
of a data set prints, both counts agree on six pitches from 9.4 to 18.8 um. The function takes a
lumen of up to 400 um, the widest that the instrument reads, that is at most 320 of its sample
lines wide (`tubes.MOST_LINES_ACROSS`): its arrays grow with the square of the lines across a
lumen, and a wider lumen or a finer pitch is refused by name. A data set asks that number at its
door, so that no run is begun whose README would need the count of a lumen of 6 um on a finer
pitch than 0.075 um (13.8).

| Preset: pitch, lines, their distance | Lumen of 4 um | 6 um | 8 um | 12 um | 40 um |
|---|---|---|---|---|---|
| `plex_3mm`: 10 um, 4 x 4, 2.5 um | 1 to 4: 0.50 to 1.99 | 4 to 6: 0.88 to 1.33 | 7 to 12: 0.87 to 1.49 | 16 to 21: 0.88 to 1.16 | 195 to 208: 0.97 to 1.03 |
| `plex_6mm`: 12 um, 8 x 8, 1.5 um | 4 to 7: 0.72 to 1.25 | 10 to 14: 0.80 to 1.11 | 20 to 24: 0.90 to 1.07 | 47 to 52: 0.94 to 1.03 | 551 to 565: 0.99 to 1.01 |
| `angiovue_6mm_hd`: 15 um, 8 x 8, 1.875 um | 2 to 5: 0.56 to 1.40 | 7 to 12: 0.87 to 1.49 | 13 to 16: 0.91 to 1.12 | 30 to 37: 0.93 to 1.15 | 353 to 363: 0.99 to 1.02 |

A test plants a lumen of 6 um with its axis on a line, between two lines and between four and
holds 5, 6 and 4 lines exactly. Level tubes are nearer: single tubes of 6, 12 and 40 um, 60 um
long, at random places on A-scans of 10 um had 0.93 to 1.11, 0.94 to 1.04 and 0.992 to 1.002 of
their volume along the rows and 0.989 to 1.007 or nearer at 30 degrees to them (a sample of 4 to
24 places a case, taken with an earlier form of the rule before its rounding). So no bias shows;
one thin vessel along the rows, the columns or the beam can be off by a tenth to a third of its
volume, and a lumen of 4 um along the beam by half; a bed is not. A threshold on `lumen` other
than that of `vessel` moves with the lines and is the rule of whoever sets it.

**What is refused.** `ValueError` names it, at the doors `tubes.check_tubes` and `tubes.shares`
and `truth.depth_axis`, `volume`, `check`, `measures`, `crossings`, `through_each_other`,
`cells`, `against_cells`, `shown`, `shown_beyond`, `displaced` and `flipped`, and
`tubes.lines_inside`: tables without a column that is read, a description without its field, a
layer file without one of the eleven surfaces, a place or a radius that is no finite number (by
the first row of the segment table that has it), a pitch above 20 um, shifts of another shape
than the A-scans or beyond 127 fine pixels, a depth axis of more than 128 cells, a depth step of
16 um or more, arrays that are not on the grid of the centre and the field that `measures` is
given, what is no set of arrays of a volume file where `measures`, `crossings` and `flipped`
take one (what is no mapping, a missing array, an array of another type or of other axes than
`VOLUMES` gives it, a `shift_px` of another shape than the A-scans of `shown`), a centre or a
side of a field that is given as text (text is no number, nor a truth value) and a column of
places or of radii that holds text, a pitch, a diameter, a top or a depth step that the tubes
are given as text and ends or radii of tubes that hold text, truth values or objects (text is no
number for either module, also where it spells one), a listed crossing whose place is no finite
number, pieces about a field that the count on the graph would have to ask in more than 20
million parts of 2 um or in more than 20 million pairs of parts near enough to cross, for
`shown` and `shown_beyond` a shot that is no scan of the scene (`check_shot`, 13.5), and the
scene of a network of before the exchange format, which has six surfaces and gets no truth. A
network holds the pieces whose middle lies in its field and margin, so a piece just outside can
reach in by half its length and its radius, and the tables do not have it: the field of a truth
has to lie inside the field and margin of its network with the widest lumen radius and half the
longest piece of the tables to spare on every side, and with the largest shift for a truth that
is drawn through shifts.

**What waits.** For eyes of the model: what was measured on the eight scenes of the eyes 2001 to
2008 on other eyes, on eyes with side trees, on a second machine, with the population `clinic`
and for networks with a solved flow; a truth of an eye whose nerve head needs more than 112
depth cells, and its memory at the largest pattern; the rows of the two drawn vessels of a
crossing in the description of a network, with which they would not have to be found by
geometry; a count of vessels that run inside each other without their axes crossing in the plane
where neither is drawn, with the place of every fault, which no count gives; and measures of the
truth that take less time, as one drawing that unites the chords by group would (13.11). Not
built, and nothing of it is in a data set: a volume of signal, which would be of a scan and have
folders of its own (13.13 has a first one, by a command of its own; `tubes.shares` already takes another depth step and the shifts of a scan, so
that the truth on such a grid would be the same code; a test holds a step of 12.5 um); one truth
for a scan of two volumes that read different places (a share can be averaged, a kind cannot;
`truth.volume` draws one truth a volume); a speed in every voxel; a number for a whole drawn
vessel; and the avascular zone as a volume. What a truth costs is in 13.11.

### 13.13 A noisy scan in depth (`depth_scan.py`)

The pictures of the instrument are en face, and the truth in depth has no noise.
`depth_scan.scan(arrays, layer_grid, seed)` draws the volume between the two on the grid of a truth
volume, voxel by voxel, so that the truth is its label. A voxel holds the power of what moves in it
over the power of the noise. What is expected there is

    floor + s x (leak x 2 I x stripe + lumen) + copy

with I the reflectance of still tissue by its share of the way from the inner limiting membrane to
the ellipsoid zone (`TISSUE`), or by its um from that zone where this is brighter (`LINES`): a thin
line 16 um above the zone and one 10 um below it, which is more than a hundred times as bright as the
tissue above both. `stripe` is a number of the row, because still tissue seems to move where the
eye does. `lumen` is the share of the voxel that is lumen times a brightness that grows with the
calibre of the vessel. `s` is the shadow of what lies above, exp(-H / 33 um) with H the um of lumen
there: in the real eye still tissue at the ellipsoid zone gives .43 of its light under the widest
vessels, and one length gave that and the .56 and .71 under two classes of narrower ones, to 22 to
40 um in four eyes of the model. `copy` is the false copy that a vessel throws on what lies under it: it is as
bright as the tissue on which it falls, and it has a term that lasts to the end of the A-scan and
one that fades over 60 um. The sum is multiplied by a speckle and smoothed. The docstring of the
module has the rule with its numbers.

`octa_depth_scan NETWORKS OUT` writes one compressed file for every network of a directory and
every scan: `flow`, the share of it that is a false copy, the lumen, a hard label, kind, bed and
grid. A field of 3 mm with 512 A-scans a side takes 7 s and 1.4 GB (one field, once).

**An eye for work in depth.** `depth_scan.IN_DEPTH` holds numbers of the layers and of the beds
with which the vessels of a field lie nearer to the depths of the real eye and its fine vessels run
more like those of it. Of the layers: `with_bed` (40, 80), `svp_level` with 0.45 for a thin and for
a thick layer, `dcp_depth` (-1, 6). Of the beds: the deepest one is laid at an even distance and not
along ways on which it drains (`downhill_from_mm2` 0), its small venule trees are shorter, its lines
wander more and circle a foot less, and the middle one has more and wider lines. For that
`deep_eyes_differ` is 0, so the deepest bed of every eye has the same numbers. `octa_dataset
--params` takes them (`README.rst` has the file). They are not the default: pictures of the
superficial slab made with its layers were called real less often
([validation.md](validation.md), 7.13, which also has how the fine vessels run).

**A second device.** With `device="plex"`, in the command `--device plex`, the same rule has the numbers
of `PLEX_PARAMS`. A search fitted them, on three eyes of the model, to the flow cubes of a PLEX Elite
9000 of both eyes of one person ([validation.md](validation.md), 7.15). The false copies are stronger
against the vessels there. Five things are not as above. Still tissue does not seem to move (`leak` 0), and a cube
shows something where nothing flows that depends on the depth (`PLEX_BACKGROUND`). The tissue has a
profile of its own (`PLEX_TISSUE`) without the two bright lines, for the cubes were read to .96 of
the way to the ellipsoid zone. The speckle is rougher (`grain_power`). The scan is smoothed from row to row
too (`smooth_rows_um`). And every A-scan is stretched a little with its labels, so that the beds of an
eye with `IN_DEPTH` lie where they were read in those eyes (`PLEX_DEPTHS`): what lies at .39 of the
way comes to .44. `flow` has a scale of its own; a real cube holds grey values, and the two are to be
brought to one distribution by rank before a network that practised on one reads the other.

A network that practised on scans with these numbers marked deep vessels of a person it had not seen
better than one that practised on the first device. That test was made with code outside the package.
On scans that the package draws of four eyes of the model its two networks marked the truth as well as on
those of that code (overlap .305 and .303, mean of the four, one scan each), and the labels were the same.

**What is known not to be right.** The numbers follow one healthy fovea on one research system,
some read and some set by hand, and nothing was kept back to test them. A scan has no blink, no
displaced row and no motion along depth. The real volume shows no displaced row either: of 167 pairs
of neighbouring rows that could be compared none is shifted sideways by more than 20 um. The grain
is too strong: over 3 to 10 um it is .18 in the logarithm below the vessels, .14 in the real eye, and
without the wide vessels the pattern of 20 to 80 um of the upper slab is less alike from a row to the
next (.36 to .48, real .68 and .71; three eyes). In the real eye the surface moves by 1.7 um from row to row
(median) and smoothly; depth is counted from it here, and then this is not seen. The fine vessels lie nearer
to each other than in the real eye, and those of the deepest bed stand out more; lines half as far
apart again in the upper two beds closed about a quarter of that difference (three eyes, one scan
each), so it does not rest on their number alone. Where a
volume is cut off at the ellipsoid zone, its last sheet holds the edge of the bright line, which a
network can take for vessels ([validation.md](validation.md), 7.13): cut it 5 um higher, or
train on scans that hold that sheet. In the fields of
three eyes (532, 536 and 540) the numbers of `IN_DEPTH` leave less capillary length inside the
lumens of drawn vessels (0.01, 0.13 and 0.24 mm a field, against 0.68, 0.84 and 0.52 as shipped)
and fewer pairs of vessels through each other (99, 102 and 108, against 113, 122 and 124).

## 14. References

Only sources whose statements were checked against the publication or its abstract are cited.
The numbers of the presets, of the randomiser and of the label rules of section 13 have their
sources in `octa/presets.py`, `octa/presets_noncommercial.py`, `octa/randomise.py` (`EVIDENCE`)
and `octa/labels.py` (`POLICY_EVIDENCE`); of those sources the ones that this document quotes
are listed here, and the others were not checked again for it. Giarratano et al. and Li et al.
are cited for their label sets.

- Abu-Yaghi NE et al. 2022. Biomed Res Int 2022:7286252. doi:10.1155/2022/7286252
- Arthur E et al. 2019. Invest Ophthalmol Vis Sci 60:1833-44. doi:10.1167/iovs.18-25294
- Aweidah H et al. 2024. J Clin Med 13(22):6879. doi:10.3390/jcm13226879
- Carl Zeiss Meditec. CIRRUS HD-OCT User Manual, Models 500, 5000. 2660021159751 Rev. A,
  2015-08 (the manual of the sister device of the PLEX Elite 9000; pages 7-25 to 7-28 have
  the slab rule of 13.3)
- Chan G et al. 2012. Invest Ophthalmol Vis Sci 53:5502-14. doi:10.1167/iovs.12-10265
- Chan-Ling T et al. 2004. Invest Ophthalmol Vis Sci 45:2020-32. doi:10.1167/iovs.03-1169
- Chui TY et al. 2012. Optom Vis Sci 89:602-10. doi:10.1097/OPX.0b013e3182504227
- Chui TY et al. 2014. Invest Ophthalmol Vis Sci 55:6870-7. doi:10.1167/iovs.14-15446
- Coscas F et al. 2016. Invest Ophthalmol Vis Sci 57:OCT211-23. doi:10.1167/iovs.15-18793
- Ctori I, Huntjens B. 2017. PLoS One 12(1):e0169520. doi:10.1371/journal.pone.0169520 (with
  the thicknesses of its single subjects as its supporting file S1; what 12.2 and section
  10 give of that file is computed from it and says so)
- Dorner GT et al. 2002. Curr Eye Res 25:341-5. doi:10.1076/ceyr.25.6.341.14231
- Dubis AM et al. 2012. Invest Ophthalmol Vis Sci 53:1628-36. doi:10.1167/iovs.11-8488
- Duker JS, Brown GC. 1989. Arch Ophthalmol 107:998-1000. doi:10.1001/archopht.1989.01070020060029
- Feist RM et al. 1992. Am J Ophthalmol 113:664-8. doi:10.1016/s0002-9394(14)74791-9
- Gabriele ML et al. 2007. Invest Ophthalmol Vis Sci 48:3154-60. doi:10.1167/iovs.06-1416
- Gao SS et al. 2016. Invest Ophthalmol Vis Sci 57:4485-92. doi:10.1167/iovs.16-20080
- Garg I et al. 2022. Ophthalmol Sci 2(2):100144. doi:10.1016/j.xops.2022.100144
- Gariano RF, Iruela-Arispe ML, Hendrickson AE. 1994. Invest Ophthalmol Vis Sci 35:3442-55.
- Garrity ST et al. 2017. Invest Ophthalmol Vis Sci 58:5548-55. doi:10.1167/iovs.17-22036
- Giarratano Y et al. 2020. Transl Vis Sci Technol 9(13):5. doi:10.1167/tvst.9.13.5 (55
  regions of OCT angiograms of 11 participants in which one rater marked the vessels by
  hand, pixel by pixel: the hand tracings of capillaries of this document, with the data
  at doi:10.7488/ds/2729; the numbers of B4 were measured on regions 1 to 30, and
  [validation.md](validation.md), section 1, says what is known of the terms of the data)
- Hao J et al. 2022. IEEE Trans Med Imaging 41:3969-80. doi:10.1109/TMI.2022.3202183 (the
  ROSE-O dataset; [validation.md](validation.md), section 1, has the terms of its use)
- Hong J et al. 2020. Acta Ophthalmol 98(5):e570-e578. doi:10.1111/aos.14327
- Hood DC et al. 2008. J Glaucoma 17:519-28. doi:10.1097/IJG.0b013e3181629a02
- Huang G, Gast TJ, Burns SA. 2014. Invest Ophthalmol Vis Sci 55:5952-61. doi:10.1167/iovs.14-14893
- Hussain N, Hussain A. 2016. Int J Retina Vitreous 2:27. doi:10.1186/s40942-016-0053-8
- Hwang Y et al. 2023. Biomed Opt Express 14:2658-77. doi:10.1364/BOE.488103
- Jia Y et al. 2017. Invest Ophthalmol Vis Sci 58:5188-94. doi:10.1167/iovs.17-22593
- Jonas JB, Gusek GC, Naumann GO. 1988. Invest Ophthalmol Vis Sci 29:1151-8.
- Jonas JB, Nguyen XN, Naumann GO. 1989. Invest Ophthalmol Vis Sci 30:1599-603.
- Jonas RA et al. 2015a. PLoS One 10(9):e0138701. doi:10.1371/journal.pone.0138701
- Jonas RA et al. 2015b. PLoS One 10(11):e0141771. doi:10.1371/journal.pone.0141771
- Justice J, Lehmann RP. 1976. Arch Ophthalmol 94:1355-8. doi:10.1001/archopht.1976.03910040227015
- Kawai et al. 2021. Transl Vis Sci Technol 10(13):16. doi:10.1167/tvst.10.13.16
- Kleerekooper I et al. 2020. Front Neurol 11:604049. doi:10.3389/fneur.2020.604049
- Knudtson MD et al. 2003. Curr Eye Res 27:143-9. doi:10.1076/ceyr.27.3.143.16049
- Kolb H. Simple Anatomy of the Retina. Webvision (webvision.pitt.edu).
- Lavia C et al. 2019. Retina 39:247-58. doi:10.1097/IAE.0000000000002413
- Lavia C et al. 2020. Sci Rep 10:1474. doi:10.1038/s41598-020-58359-y
- Leung H et al. 2003. Invest Ophthalmol Vis Sci 44:2900-4. doi:10.1167/iovs.02-1114
- Li M et al. 2024. Med Image Anal 93:103092. doi:10.1016/j.media.2024.103092
- Linderman RE et al. 2018. Transl Vis Sci Technol 7(5):20. doi:10.1167/tvst.7.5.20
- Luo T et al. 2017. Invest Ophthalmol Vis Sci 58:2685-94. doi:10.1167/iovs.17-21653
- Ma Y et al. 2021. IEEE Trans Med Imaging 40:928-39. doi:10.1109/TMI.2020.3042802 (the ROSE
  dataset, doi:10.5281/zenodo.12775880)
- Najeeb S et al. 2022. Indian J Ophthalmol 70:2990-7. doi:10.4103/ijo.IJO_81_22
- Nieves-Moreno M et al. 2017. PLoS One 12(7):e0180450. doi:10.1371/journal.pone.0180450
- Nieves-Moreno M et al. 2018. PLoS One 13(3):e0194169. doi:10.1371/journal.pone.0194169
- Panda-Jonas S et al. 1994. Ophthalmology 101:519-23. doi:10.1016/s0161-6420(94)31305-4
- Pries AR et al. 1994. Circ Res 75:904-15. doi:10.1161/01.res.75.5.904
- Provis JM et al. 1997. Exp Eye Res 65:555-68. doi:10.1006/exer.1997.0365
- Provis JM. 2001. Prog Retin Eye Res 20:799-821. doi:10.1016/s1350-9462(01)00012-x
- Provis JM, Hendrickson AE. 2008. Arch Ophthalmol 126:507-11. doi:10.1001/archopht.126.4.507
- Riva CE et al. 1985. Invest Ophthalmol Vis Sci 26:1124-32.
- Sacconi et al. 2020. Sci Rep. doi:10.1038/s41598-019-57034-1
- Samara WA et al. 2015. Retina 35:2188-95. doi:10.1097/IAE.0000000000000847
- Shiihara H et al. 2018. Sci Rep 8:10143. doi:10.1038/s41598-018-28530-7
- Singer et al. 2020. PLoS One 15(9):e0233871. doi:10.1371/journal.pone.0233871
- Stanton AV et al. 1995. J Hypertens 13:1724-8.
- Su JP et al. 2016. J Biomed Opt 21(8):086015. doi:10.1117/1.JBO.21.8.086015
- Szwarcberg L et al. 2026. Ophthalmic Res 69(1):105-119. doi:10.1159/000551126 (the data
  paper of the AROMA data set, doi:10.5281/zenodo.18258095;
  [validation.md](validation.md), section 1, has the terms of the set)
- Tam J, Martin JA, Roorda A. 2010. Invest Ophthalmol Vis Sci 51:1691-8. doi:10.1167/iovs.09-4483
- Terheyden et al. 2020. PLoS One 15(3):e0230260. doi:10.1371/journal.pone.0230260
- Wang Q et al. 2020. BMC Ophthalmol 20:49. doi:10.1186/s12886-019-1296-6
- Weinberg D, Dodwell DG, Fern SA. 1990. Am J Ophthalmol 109:298-302.
  doi:10.1016/s0002-9394(14)74554-4
- Wong TY et al. 2003. Invest Ophthalmol Vis Sci 44:4644-50. doi:10.1167/iovs.03-0079
- Wong TY et al. 2006. Invest Ophthalmol Vis Sci 47:2341-50. doi:10.1167/iovs.05-1539
- Zhao J et al. 1993. Ophthalmology 100:423-8. doi:10.1016/s0161-6420(93)31633-7
- Zheng et al. 2026. Invest Ophthalmol Vis Sci 67(10):16. doi:10.1167/iovs.67.10.16
