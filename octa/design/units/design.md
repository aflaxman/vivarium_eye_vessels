# Design "units": capillary beds and depth, built from the units that anatomy describes

Every drawn terminal arteriole of the growth engine becomes a feeding pathway and every terminal venule a draining pathway, of the kinds that An 2020 and Cabral 2022 counted. Four beds are meshes of tissue-fixed points tied to those pathways; depth comes from a closed-form layer model of the eye; one linear solve gives the flow. The prototype is `proto/` (2,200 lines of model, numpy/scipy/pandas), its networks `networks/`, its pictures `sheets/`, its numbers `measured.json`. Lengths in mm, um where written.

## 1. The layer model (`proto/layers.py`)

Position (x, y): fovea at the origin, r and theta about it (theta = 0 nasal). All functions are closed forms of position and eye.

**Macular layers** k = GCL, IPL, INL, OPL: `t_k = s * [a u e^(1-u) + b A(theta) D(r) (1 - e^-u)] + q_k * residue`, with `u = (r / (rho * sigma))^gamma`, `A = 1 + h1 cos(theta) + h2 cos(2 theta)`, `D = far + (1 - far) / (1 + exp((r - mid) / width))`.

| | a | b | rho | gamma | far | mid | width | h1 | h2 | q |
|---|---|---|---|---|---|---|---|---|---|---|
| GCL | 25.8 | 44.4 | 0.840 | 1.79 | 0.30 | 3.6 | 1.3 | 0.055 | 0.007 | 0.30 |
| IPL | 28.5 | 24.4 | 0.999 | 1.55 | 0.62 | 5.0 | 1.6 | -0.005 | 0.073 | 0.25 |
| INL | 17.6 | 33.2 | 0.659 | 1.68 | 0.45 | 7.3 | 0.7 | 0.036 | 0.006 | 0.25 |
| OPL | 14.9 | 27.7 | 0.604 | 1.67 | 0.65 | 6.0 | 1.5 | -0.022 | -0.019 | 0.20 |

`sigma(theta, r) = 1 + (pit_width * R_engine(theta) / 0.42 - 1) * exp(-r^2)`: the pit of an eye is as wide and as oval as the zone its growth kept free (R_engine is the engine's outline, from `anat["faz"]`). `residue = pit_floor * exp(-(r / (0.33 sigma))^2)`. s is the trait `layer_scale`.

**Nerve fibre layer**, with d and phi about the disc (phi = 0 towards the fovea): at d = 1.7 mm the profile is `70.5 + 9.2 (1 - cos phi) / 2` plus two von Mises humps (kappa 8) of 91.9 (superior) and 109.0 um (inferior) at +-88.3 degrees plus the eye's `hump_shift`; beyond 1.7 mm the humps lean to the temporal side by 15 degrees per mm, down to 43.8 degrees (the arcades). Thickness = profile * (1.7 / d)^p, p = 1.106 on the humps and temporally, 1.539 nasally; times `exp(-((d - 5.5) / 4)^2)` beyond 5.5 mm; at least 9 um; times `1 - exp(-(r / (0.932 sigma))^1.6)` (it builds up from the fovea); times `nfl_scale`.

**Outer retina** (OPL to Bruch): `150 + (128 - 150)(1 - exp(-(r/3)^2)) + (outer_centre - 150) exp(-(r / (0.62 sigma))^1.6)`.

Boundaries below the inner limiting membrane are the running sums: `z_nfl_gcl, z_gcl_ipl, z_ipl_inl, z_inl_opl, z_opl_onl` (= `inner`), `z_rpe`. Fitted to Najeeb 2022 (ring means within 3 um), Gabriele 2007, Jia 2017, Lavia 2020, Chui 2014. Mean eye: 70 / 116 / 158 um at 1 mm temporal; fibre layer 49 um on the arcade ridge at 5 mm, 17.9 um at 8.3 mm from the disc centre.

**Avascular zone of the capillaries.** Its outline is the contour `inner = t_crit * (1 + 0.09 n(x, y))` (n: tissue noise, waves of 0.1 to 0.4 mm), never beyond 0.93 of the engine's outline. Points every 32 um on it are the terminal ring.

**Where beds exist and how deep they lie**

| bed | exists | depth |
|---|---|---|
| nerve fibre layer | fibre layer over 17.9 um (full from 38 um), outside 0.55 disc radii | 0.25 to 0.90 of the layer (a number per capillary), at least 10 um |
| superficial | outside the ring; not on the disc | `z_nfl_gcl + level * GCL`; level = 0.15 + 0.75 smoothstep((GCL - 15 um) / 25) + 0.18 noise, kept in 0.1 to 1.05 |
| intermediate | where inner >= t_crit + 20 um; length factor `exp(-(e / 0.685)^2.2)`, e the elliptical radius with axes 7.9 (temporal), 10, 8.5, 7.0 mm; none beyond e = 0.93 | `z_ipl_inl + 1.5 um`, noise of 5 um |
| deep | where inner >= t_crit + 32 um; not on the disc | `z_inl_opl - 1 um`, noise of 2 um |

On the foveal slope (r < 0.9 mm, fading to 1.5 mm) the superficial and the intermediate bed converge on the middle of the inner nuclear layer as inner falls to t_crit: one ring at the edge, three beds in the macula, four where the fibre layer is thick, two beyond the oval.

## 2. Each bed (`plan.py`, `beds.py`, `field.py`)

**Taken from growth**: the node table (position, parent, radius, type, flow, site), `state["anat"]`, the number of sites. Channels below drawn level enter as the flow that leaves the drawn tree at each node (`leak = flow - sum of the children's flow`). The state's pressures and its template of directions are not used: fibre directions come from the layer model, pressures from this model's solve.

**Units** (once per eye). A node hands its leak to the nearest terminal downstream; a unit's flow is that sum times `blood_flow / root flow`. Its twig is the unbranched run to the tip. Kinds come from one uniform number per tissue site: feeding "I" (straight to the intermediate bed) 21 %, else "SI"; draining S 33, SI 25, SID 15.5, ID 18, I 5, D 2.5, SD 1 %. A venule with no deep-draining venule within 0.45 mm takes the deep bed too; beyond the oval "I" reads "D"; on the disc everything is "S". The collecting venule of a deep unit begins up to 0.26 mm off its tip, 0.40 mm from the others (12 rounds of pushing apart).

**The mesh maker**, common to three beds. Points: Poisson candidates per 0.25 mm tile, thinned so that no two are closer than `sqrt(0.62 / density)` (six rounds: the lowest mark within reach stays). Candidate vessels: Delaunay edges shorter than 2.6 spacings; an edge costs its length times a log-normal factor from the marks of its ends. Every point keeps the first edge of its cheapest way from a source and to a drain (Dijkstra): two families of trees laid over each other. Unused edges shorter than 1.9 spacings along which blood would move on (`cost_a - cost_v` changes by at least half of a way's step) are cross-connections; a share is kept. Points then move towards the line between their neighbours (at most 18 um); vessels are Catmull-Rom curves through them, swung by 5 % of their length, warped by 4.5 um (waves of 45 to 140 um), cut into 10 um pieces.

| | points/mm^2 | cost noise (from, to) | cross share | sources | drains |
|---|---|---|---|---|---|
| superficial | 240 | 0.25, 0.20 | 0.7 | twig nodes within 0.30 mm of the tip of S units, 0.10 mm from drains, two capillaries each | same on venous twigs; 12 % of the points of veins over 15 um, counted 0.25 mm further |
| intermediate | 200 | 0.35, 0.30 | 0.4 | hub beside the tip (away from the nearest venule) with 3 arms of 85 um | start 14 um off the tip with 2 arms |
| deep | 140 | 0.30, 0.10 | 0.3 | none: only ways to venules are laid (vortices) | collecting venule from its start to the foot under the tip, 3 arms; tributary units count 0.07 mm further |

Superficial bed: no point within radius + free zone of an artery (zone = trait times 0.25 below 6 um lumen, 1 from 22 um), 7 um beside veins over 15 um; both fade where the sheet lies 30 to 70 um under the vessel. An edge through the inner third of a zone costs 8 times its length and its ends dip under the vessel (not allowed when the vessel reaches the outer edge of the INL). The terminal ring is a closed chain whose edges cost 0.35; no cross-connection starts on it. Points fill in from the ring outward: 8 % at the ring, all where inner is 60 um thicker (intermediate 30 % over 50 um, deep 40 % over 40 um), with a chain along each inner edge. Outward, lengths follow `svp_fall`, `dcp_fall` and the oval; points go with the square of the factor.

Deep bed supply: each feeding unit sends one arteriole (two above 600 pL/s) from its hub to a landing 60 or 110 um away, at least 0.10 mm from a collecting venule, with 2 arms; 60 % of the outermost points of a vortex get a capillary from the arteriolar side of the intermediate bed above.

Between beds: tip to hub (a3), hub to landing (a2), intermediate venule to tip (v2), deep foot to intermediate venule or tip (v3), all bed 4; capillaries from 4.5 % of intermediate points to the superficial bed and 1.2 % of deep points upward.

Nerve fibre layer: seeds thinned along the fibres (0.25 mm) to `1000 / max(30, 46 - 0.065 NFL)` capillaries per mm across, marched 12 um at a time along the fibre direction (radial about the disc, leaning as the ridges), length log-normal about 0.45 mm; stopped by thin fibre layer, vessels over 30 um, the cup. One end joins the arteriolar side of the superficial bed within 90 um, the other the venular side; on the nerve head the nearest twigs.

**Lumens** follow the flow (section 4); connecting vessels and arms start from a1 1.22, a2 1.58, a3 2.2, v1 1.42, v2 1.75, v3 2.7 capillary lumens (An 2020).

## 3. Depth of arterioles and venules

Drawn vessels are cut into 12 um pieces. Under 20 um of lumen the centre lies 3 um above the NFL-GCL boundary (arteries) or 8 um below it (veins); from 60 um, and on the disc, the vessel rides `radius + 6 um + 0.3 * (NFL - 2 radius - 6 um)` below the membrane; between, a smooth blend. Where an artery lies over a vein, or beside it closer than 30 um plus their radii, the vein goes down to `artery depth + both radii + 2 um`. At a crossing the artery is on top with probability 0.77 temporal and 0.62 nasal of the disc, decided by a hash of the crossing's position; around a vein-on-top crossing (within 20 um + 1.5 radii sums) the roles swap. Two passes. Nothing stops a vessel from being pushed below the inner retina.

## 4. Flow (`assemble.py`)

Solved: Poiseuille flow in every vessel that is not drawn and in the twigs, with the in-vivo viscosity law of Pries and Secomb (plasma 1.2 cP, haematocrit 0.40). Boundary conditions from the trees: each feeding unit's flow enters at the base of its twig; the bases of draining twigs and the spare places on veins are at venous pressure. Blind ends are removed first; one sparse solve. For the solve a tree vessel that serves m points has a lumen of `max(1, m/2)^0.12` capillary lumens. Then the lumen is set from the flow q: capillary lumen of the eye (times its own deviation, SD 15 %) for 6 to 40 pL/s; `(q/40)^(1/2.15)` wider above; `(q/6)^0.25` narrower below; between 0.65 and 2.7 lumens. The flow is not solved again (in a mesh that concentrates the blood in a few routes). A wide vessel that hangs through wide vessels on an arteriole is a precapillary arteriole (kind 1), on a venule a postcapillary venule (kind 2); otherwise it stays a capillary. Drawn vessels beyond the twigs carry the engine's flow.

Each segment carries `flow` (signed a to b), `speed` (mean over the lumen), `kind`; nodes carry pressure, so the arterial side is the higher one. Red cells move at `flow / (pi (radius - 0.9 um)^2)`. Nothing is removed as unperfused by default: `regress_below` (mm/s) removes slow capillaries and solves again, but then geometry depends on the field.

## 5. Variation between eyes

New traits come from `default_rng([seed, 41001])`: 24 normal variates cut at 2 SD, in a fixed order; new traits are appended. The engine's generator is not touched, so no eye changes. They need `plexus.anatomy` of the seed, not its growth.

| trait | distribution | source |
|---|---|---|
| pit_width | exp(0.085 z) | pit diameter SD (Dubis 2012), zone area SD |
| t_crit | 67 + 9 z um | Chui 2014 |
| pit_floor | 8 - 8 size + 4 z um, 0 to 40 | central thickness against zone (Shiihara 2018) |
| outer_centre | 222 - 9 size + 8 z um | same |
| layer_scale, nfl_scale | exp(0.05 z), exp(0.10 z) | Najeeb 2022, Gabriele 2007 |
| hump_shift | 9 z degrees each | assumed |
| density; per bed | exp(0.08 z); exp(0.05 z) | CV 0.10 in vivo (Pinhas 2014) |
| lumen_um | 6.6 exp(0.06 z) | between adaptive optics and An 2020 |
| free_zone_um | 30 exp(0.20 z) | Balaratnasingam 2018, Arthur 2019 |
| blood_flow | 46 exp(0.18 z) caliber^2.8 uL/min | 12 flow studies; Riva 1985 |

`size` is the eye's pit size in SD: `(ln(R_engine / 0.42) + 0.085 z0) / hypot(0.12, 0.085)`.

## 6. Randomness fixed in the tissue (`tissue.py`)

Five sources, none the engine's generator: the trait stream; one number per tissue site (`[seed, 41011..41013]`); Poisson candidates per tile (`[seed, stream, ix + 2^20, iy + 2^20]`); smooth fields, sums of 24 plane waves at absolute coordinates (`[seed, stream]`); and a hash of position for single decisions (which crossing, which bridge, which way a vessel bows). Every rule reads only its neighbourhood: thinning within 12 radii, ways within the reach of the units around. A field is built in its box plus a margin (0.6 mm) and nothing is cut to the field. Measured: two fields share 99.9 to 100 % of their pieces where they overlap; flow, and with it lumen, depends on the solved box (within 2 % for 99 % of pieces 1 mm inside the box edge, 92 % up to it).

## 7. Interface

```
eye_traits(seed, anat) -> dict                      layers(x, y, eye) -> thicknesses and boundaries (mm)
zone_radius(theta, eye) -> mm                       eye_plan(seed) -> units of the eye (once, cached)
build(seed, centre, side, margin=0.6, params) -> graph      make(...) -> nodes, segments, meta; saves the interchange files
```
Deterministic: same seed, field and parameters give byte-identical files. Not invariant to the field: flow and lumen near the box edge; in the periphery a box must hold a deep venule (margin 1 mm beyond 5 mm).

Parameters (defaults; these and the rest in `beds.PARAMS`; um unless said):

| name | default | source |
|---|---|---|
| points svp / icp / dcp | 240 / 200 / 140 per mm^2 | calibrated on Chan 2012 lengths and loops |
| extra_links | 0.7 / 0.4 / 0.3 | same |
| icp_from, dcp_from | 20, 32 | Wang 2011, Bonnin 2024 |
| foveal_rise | (0.08, 60), (0.3, 50), (0.4, 40) | Tam 2010, Rosen 2019 |
| icp_axes; icp_fade | 7.9, 10, 8.5, 7 mm; 0.685, 2.2 | Lavia 2020 |
| svp_fall, dcp_fall | 0.77, 0.50, 0.36 and 0.88, 0.79, 0.66 at 4, 8, 10 mm | Lavia 2020, Torres-Villaros 2026 |
| ring_spacing, ring_wobble, ring_ease | 32, 0.09, 0.35 | acircularity (Linderman 2018), Tam 2010 |
| svp_level; thin | 0.90 +- 0.18; 0.15 below 15 um GCL | Lavia 2020 |
| artery_on_top | 0.77, 0.62 | Feist 1992 |
| free_zone_taper; vein_clearance | 6, 22, 0.25; 7 | Balaratnasingam 2018 |
| twig_reach, apart, arms | 0.30, 0.10 mm, 85 um | assumed |
| deep_inlets; landings | 0.6 beyond 90 um; 1 or 2 | An 2020 (deep bed fed from the intermediate) |
| capillary_flow; junction_exponent | 6 to 40 pL/s; 2.15 | Ding 2026; Neriyanuri 2023 |
| trunk_exponent; narrowest, widest | 0.12; 0.65, 2.7 | assumed; An 2020 |
| rpc_from, spacing, length | 17.9; max(30, 46 - 0.065 NFL); 0.45 mm | Jia 2017, Yu 2015; length assumed |
| regress_below | 0 | off |

Cost (shared machine, one core): eye plan 0.4 to 0.8 s (growth 7 to 10 s once); 3 x 3 mm 2.1 to 3.1 s, 300 MB, 180,000 segments; 6 x 6 mm 4.4 to 8.0 s, 400 MB, 460,000; disc 4.5 mm 4.1 to 4.5 s, 610 MB; 9 MB of files per 3 mm field.

Invariants for tests: no blind end; flow balanced at every node; no vessel inside the ring; ring inside 0.93 of the engine's outline; every bed between its two boundaries; lumens of crossing drawn vessels apart; same pieces in overlapping fields; traits of a seed independent of growth.

Disease enters through: `regress_below` and per-bed density (dropout), `t_crit` and `foveal_rise` (zone enlargement), units switched off (occlusion of a pathway), lumen factors, `blood_flow`.

## 8. What rests on measurement, what is assumed

Measured: layer thicknesses, bed depths, where beds end, pathway counts and kinds, lumens by class, zone statistics, free zone, crossing shares, spacing of fibre-layer capillaries. Assumed, with its judge: (a) a bed is two tree families plus onward cross-connections: loop areas, junction counts, way from arteriole to capillary; (b) one unit per drawn terminal: pathway counts by eccentricity; (c) kinds are independent draws: veins must be recognisable from deep vortices in rendered slabs (Xu 2019); (d) level of the superficial sheet and the foveal fill-in: depth-resolved real volumes; (e) flow per unit from the engine's demand: capillary speeds; (f) lumens set from flow without a second solve: junction exponents on the graph; (g) fibre-layer capillaries do not join each other; (h) beds fall alike on all meridians; (i) noise and wave constants: looking beside real slabs.

**Prototype against targets** (seeds 2001 / 57; all 74 rows and definitions in `measured.json`: 33 meet, 27 near, 10 miss, 4 without target)

| quantity | target | prototype | verdict |
|---|---|---|---|
| capillary length per area at 2 mm nasal, four layers by depth | 21 / 26.9 / 23.6 / 21.7 mm/mm^2 | 21.2 / 27.0 / 23.6 / 21.8 (calibrated) | meets |
| area fraction there, capillaries drawn 8.3 um | 17.4 / 22.3 / 19.6 / 18.0 % | 16.5 / 18.1 / 17.5 / 15.9 (own lumens: 10 to 16) | near |
| loop area | 4940 / 3954 / 5424 / 6867 um^2 | no loops / 3600 / 7000 / 6300 | misses, meets, near, near |
| feeding, draining pathways (0.5 to 1.4 mm) | 9 +- 3, 10 +- 3 per mm^2 | 8.4 / 9.3, 8.9 / 8.9 (5 at 1.5 to 3 mm) | meets |
| deep collecting venules | 3 to 9 per mm^2 | 5.0 / 3.9 | meets |
| capillary lumen; a1; v1 | 6.9 +- 0.9; 8.4; 9.8 um | 6.1 / 6.3 +- 1.2; 9.0 / 9.6; 9.6 / 10.0 | meets, near, meets |
| bed depths at 1 mm temporal (300 eyes) | 67 / 115 / 157 um | 64 / 115 / 153 | meets |
| separations | 36 um at 7 mm; 30, 24, 18 at 6, 7, 8 mm; 70 at 5 mm, 50 at 8 mm | 33; 27, 23, 17; 67, 48 | meets, meets, near |
| intermediate bed gone at | 7.9 / 10 / 8.5 / 7 mm | none there; 0.2 of its length 1 mm before | meets |
| fibre-layer capillaries | spacing 30 to 42 um; to 7.6 mm from the disc edge; none within 0.9 mm of the fovea | 30.5 to 38.1; 7.3 mm; 0.80 / 0.93 mm | meets |
| length per area at the zone edge (44 um) | 30 to 34 per mm | 37 / 34 superficial; 52 / 42 all beds | near |
| length per area 300 to 800 um | 42 +- 4 per mm | 29 / 26 superficial; 77 / 69 all beds | misses |
| zone area (1000 eyes) | 0.278 +- 0.101 mm^2 | 0.267 +- 0.103 | meets |
| zone acircularity; axis ratio; axis SD | 1.19 (manual), 1.13 (device); 1.19; 36.5 degrees | 1.125 ring polygon, 1.21 full course; 1.16; 38.6 | meets |
| zone area against central thickness; pit volume | r -0.76; rho^2 0.46 | -0.72; 0.56 | near |
| free zone beside arteries | 30 to 50 (histology), 50 to 67 um (in vivo) | median 54 to 57 um | meets |
| artery on top | 74 % temporal, 60 % nasal | 72.9, 59.9 (1301 crossings) | meets |
| red-cell speed; spread | 1.18 to 1.49 mm/s; 0.50 | 0.84 / 0.75; 0.95 | misses |
| flow of a capillary | 19.9 pL/s | 14.2 / 13.6 | misses |
| capillaries slower than 0.05 mm/s | about 2 % without flow | 1.8 / 3.8 % | near |
| deep over superficial + intermediate speed | 0.7 | 0.85 / 0.71 | near |
| way from arteriole over 8 um to capillary | 447 um, 6 junctions | 187 / 144 um, 3 / 2 | misses |
| flow division at a junction | 2.1 | median 2.7 / 3.2, mean 7 | misses |

**Weaknesses, plainly.** Flow is too uneven: vessels wider than capillaries take a fifth of the length and most of the flow-path, so capillaries carry 0.7 of the measured flow at 0.6 of the speed, with twice the spread, and arterioles reach too far into the beds. Drawn veins carry the engine's flow, not what the capillaries deliver: per draining unit the two differ by a factor of two either way (median ratio 0.94 and 1.04), and 12 to 25 % of the blood leaves through spare places on larger veins. Capillaries branch 2.5 times more often than tracked ones. By depth layer only a third to a half of the field lies in closed loops; fibre-layer capillaries form none. Vortices of the deep bed are fainter than in real deep slabs. Near the fovea the model holds 1.7 times the length adaptive optics reports if that sees all beds, 0.65 if only the superficial one. The periphery needs a wide margin. Lumens differ near field edges. At 8 % of crossings the lower vessel leaves the inner retina; veins are not narrowed at crossings. Through the crude instrument the superficial slab is fuller than real slabs. The engine draws about 25 arteries and 20 veins across the 1.2 mm circle where histology counts 9 pairs.

**Proposed changes to the interchange format.** (1) Slabs by depth: add `PREFIX_layers.npz` (the six boundaries on a 20 um grid; the prototype writes it) and let the instrument cut slabs between boundaries instead of by `bed`; today bed 4 is drawn in every slab and the single layer at the fovea belongs to one label. (2) Optional segment columns `role` (names in the JSON), `unit`, `link` (the vessel between two junctions) and node column `pressure`. (3) Fix the JSON keys `avascular_zone_outline_mm`, `units`, `crossings`, `traits`. (4) Say that `speed` is the mean over the lumen and name the red-cell speed rule beside it.
