# Running log: part `model` of the continuity work

Kept by the agent that looks, by experiment in the core chain, for what makes a rendered capillary bed as
broken and open as a real one. Times are UTC on 2026-12-03, read from the clock. Newest entries at the
bottom. Each entry: hypothesis, what was run, what came out, what follows.
Everything of this part is under `octa/continuity/model/` (code in `code/`, numbers in `out/`, caches in
`work/`, sheets in `sheets/`). Nothing outside it is written. No ROSE picture is drawn anywhere by this part.

## 11:45 Start: what is on disk, and the plan

Read: the task; `spec_work/LOG.md` (E1 to E6); `instrument_spec.md` chapter 3 in its final form (looks by
height, the first 8 looks, zone noise, tails, composition, display; start values 0.45 / 0.30 / 0.30 for the
speckle and 0.32 / 0.50 / 0.55 for B on AngioVue / Triton / PLEX Elite at 3 mm); the scripts of the final
chain (`answer_work/scripts/chain_attack.py`, `chain2.py`, `a4_compose.py`); the colleague's report on real
pictures (`continuity/real/report.md`) with its code (`cont_measures.py`, `spread.py`, `tracer.py`,
`pairs.py`, `pairs_local.py`, `chain.py`, `tables.py`); the verified reading (rows 12, 31 of the imaging
table; rows 33, 37 to 39, N1 to N4 and section b points 6 and 7 of the depth and flow table); `hemo.py`;
section 5.4 of the capillary specification; the assembly code of lobules, sprouts and units (each has a
`make(..., flow=True)` with the boundary conditions of 5.4 in prototype form: the flow of every feeding
unit enters at the base of its twig, the bases of draining twigs and the spare drains are at venous
pressure).

Hypotheses at the start (to be tested, not assumed):
- H-a. Display, speckle and the specified floor alone do not close the gap: the colleague found that the
  chain's lines are 0.08 to 0.13 W too bright for three of five real sets, its beading 0 to 32 % too small
  and its two acquisitions too alike.
- H-b. Red cells in single file add a fluctuation that only capillaries have, that is new in every repeat
  and that the maximum over depth cells cannot fill (a cell fills the lumen in depth): it should raise the
  beading of capillaries and not the grain of wide vessels, make acquisitions differ, and dim the mean.
- H-c. Division of red cells at branches leaves some segments with few cells; with the human law few, with
  the rat law more; if these are the cross-links, rows appear without free ends.
- H-d. Capillaries that leave the slab are a minor source of free ends (the colleague: against).
- H-e. Sampling drops detail and does not open the bed (the colleague: against).
- H-f. Less network in the superficial slab changes the amount of line, not how it breaks.

Plan: (1) networks with solved flow (rebuild lobules and sprouts 6001 to 6004 with `flow=True`, units 2001
and 57 as they are); (2) a red-cell division solver on the exchange tables with tests; (3) the final chain
as a library with the mechanisms as switches, checked against A4's stored pictures; (4) every model through
the colleague's measures; (5) averaging of five frames and pairs of acquisitions; (6) sheets and the account.

## 11:57 A file written outside this part, and removed

The first rebuild of a network (`code/build_nets.py lobules 6001`) called the prototype's `grow.py`, which
caches a grown eye beside the prototype: it wrote `round2/lobules/cache/eye6001.pkl` (the folder was empty
before). I removed that file again and point `grow.CACHE` at `work/eyes/` of this part from now on (the
four eyes copied from the cache of sprouts, which holds the same eyes). Nothing else outside this part was
touched. The network itself came out right: 198,447 segments, geometry identical to the stored tables
(a, b, bed, role, kind equal; radius and node positions to 1e-12), flow in every segment, 25 s.

## 12:05 Networks with solved flow (twelve: lobules, sprouts and units of the eyes 6001 to 6004)

`code/build_nets.py` (round 2 prototypes, `flow=True`) and `code/build_units.py` (round 1 units, for the same
four eyes; the stored set has only the eyes 2001 and 57). Checks: the eight round 2 networks have the stored
geometry exactly (a, b, bed, role, kind equal; radius, positions to 1e-12); units of eye 2001 built by my
script equals the stored network including every flow (relative 1e-9). 128,000 to 208,000 segments each,
3 to 25 s. Flow is the designs' own: one haematocrit (0.40), Poiseuille with the in vivo viscosity, the
flow of each feeding unit given at the base of its twig, venous pressure at the bases of the draining twigs.
In lobules 6003, 59 of 174,138 segments have no flow (a part without a way to a drain).

## 12:15 Red cells at the branches: the solver, its tests, and what the twelve networks carry (H-c)

`code/rbc.py`: the system is every piece that is not a drawn vessel; its boundary is every node where the
flows of the table do not balance (a twig feeds or drains there, or the table is cut): inflows keep the
table's value and come with haematocrit 0.40, outflows keep the table's pressure (or, at a cut, their flow).
Pieces between two junctions are one vessel (10,000 to 13,000 vessels of 128,000 to 208,000 pieces). The
red cells are divided at every diverging junction by a law, the viscosity follows the haematocrit
(`hemo.py` of the package branch), pressures are solved again; 16 to 28 rounds with a relaxation of 0.5
(60 rounds and a few oscillating vessels in two sprouts and in units under the rat law).
`code/test_rbc.py`, 36 of 36 checks: the laws at worked values; a symmetric fork keeps the haematocrit; in
an uneven fork the realised share of cells is the law at the converged share of blood, blood and cells are
conserved to 1e-9; a daughter below the rat threshold carries plasma only and keeps cells under the human
law; in a ladder the rungs have fewer cells than the rails under both laws.
Check on the real tables: with one haematocrit the solve gives the flows of the table again to 2.5e-11
(lobules) and 2.5e-9 (sprouts) of a piece's flow. Not in units: there the design set its lumens from the
flow after its solve, so the table's flows are not the Poiseuille flows of the table's lumens; my solve is
"the same lumens solved again" (the capillary specification, 5.3, names that fault).

`code/run_flow.py`, capillary vessels in the 3 mm field, mean of four eyes (range), `out/flow_summary.json`:

| | lobules | sprouts | units |
|---|---|---|---|
| speed of the red cells as solved, median (published 1.18 to 1.49 mm/s) | 0.46 (0.41 to 0.53) | 0.42 (0.35 to 0.50) | 0.26 (0.23 to 0.32) |
| SD over mean of the speed (published 0.50) | 1.25 | 1.23 | 1.23 |
| SD over mean of the red-cell flux, one haematocrit (published 0.65) | 1.42 | 1.38 | 1.58 |
| human law: length without cells | 0.000 | 0.000 | 0.000 |
| human law: cells per length under a tenth / a fifth / a third of the mean | 0.005 / 0.025 / 0.075 | 0.005 / 0.022 / 0.067 | 0.034 / 0.116 / 0.228 |
| refitted rat law (X0 0.09): length without cells; under a third | 0.001; 0.078 | 0.001; 0.067 | 0.006; 0.192 |
| rat law (X0 0.964): length without cells; under a tenth / a third | 0.015; 0.047 / 0.152 | 0.015; 0.044 / 0.145 | 0.062; 0.164 / 0.315 |
| slower than 0.2 mm/s once the median is put at 1.3 mm/s (human law) | 0.067 | 0.081 | 0.053 |

Are the vessels with few cells the cross-links? In lobules the design's own cross-links can be told from
its strands (`code/lobules_cross.py` wraps the prototype's `Net.add_links`; 22 % of the capillary length).
Human law: cells per length under a third of the mean in 9.9 % of the cross-link length and in 6.8 % of the
strand length; 30 % of the length with few cells is cross-link. Median cells per length over the mean 0.81
(cross-links) against 0.94 (strands); median red-cell flux over the mean 0.36 against 0.57. Vessels under
60 um are not poorer than longer ones in any design (5.8 against 8.0 % in lobules).
Verdict on H-c so far: with the law measured in people no vessel loses all its cells and 7 % of the
capillary length (23 % in units) has under a third of the mean cells per length; the constant of the rat
law is what makes empty vessels (1.5 %, 6 % in units). The vessels with few cells are not the cross-links:
those carry 0.63 of the strands' red-cell flux and nearly as many cells per length. And the networks' flow
is twice as uneven as measured, so these shares are upper bounds for a bed with the published spread.

## 12:20 The final chain as a library, checked against the specification's own arrays and pictures

`code/chainm.py`: the occupancy as a list of painted entries (voxel, lumen share, looks, segment, place
along the segment), sorted by voxel, so that the moving share of every lumen can be painted again per
repeat with one `maximum.reduceat`; everything from the looks an A-scan sees to the display is called from
the specification's scripts unchanged. `code/test_chainm.py`, 32 of 32 checks: on units 2001 the cover and
looks arrays equal those of `chain2.occupancy_looks` in every voxel, and the pictures equal the pictures
that A4 stored, pixel for pixel (AngioVue: superficial, deep, both; Triton: superficial, deep). So with
nothing switched on this is the final chain at its start values. The trains: the mean share of the length
that cells occupy is 0.4455 by formula and 0.4454 in a simulated train (published 0.41 to 0.48); painted
cells are 21.5 um apart with an SD of 7.6 um (20.4 and 8 expected: cells that touch count as one); between
two repeats 5 ms apart they have moved 6.5 um; a wide vessel is untouched; a vessel without cells is dark.
On a lone synthetic capillary of 6.5 um (AngioVue, no noise): CV along its length 0.190 as specified,
0.265 with trains; mean 0.479 V as specified, 0.443 V with trains.
A Monte Carlo of the amplitude decorrelation of one voxel (`code/mc_pair.py`, `out/mc_pair.json`): with
static tissue of power 1 and moving cells of power p at both times the expected decorrelation over its
saturated value is p / (p + 0.16) (0.39, 0.60, 0.75, 0.87, 0.95 at p = 0.1, 0.25, 0.5, 1, 2): the form of
Su's law. With cells at one time only it is higher than for the same mean power at both times (p = 1 and 0:
0.85 against 0.75), so "the mean of the two times" is a small underestimate of a pair in which the cells
came or went. The fluctuation of the estimate of one pair is CV 0.32 with 11 independent bands and 0.52 with
4: the specification's 0.45 per cell on a device with one pair per volume, and 0.30 with three pairs, are
what speckle alone gives. So the specification's speckle holds no red-cell term; the trains are a second,
separate source that only single-file vessels have.

## 12:25 First pictures: the specified floor and the red-cell trains change little (H-a holds, H-b refuted as a main cause)

`code/run_models.py` (variants of `chainm.Scene.acquire`; every picture through the colleague's
`run_measure.measure_scan`, `run_beads.spread_of`, `run_pairs.one_pair`, `pairs_local.local` and the
judge's `measure_run.measure_scan`); `code/tables_m.py` puts the colleague's rows real beside rendered.
First scene: lobules 6001, AngioVue, superficial; real: ROSE-1 training folders (numbers only).

| quantity | real | A0: final chain as specified | B: A0 + red-cell trains |
|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.326 | 0.433 | 0.434 |
| rater's closed share | 0.008 | 0.579 | 0.550 |
| closed share at 15 mm/mm2 | 0.089 | 0.352 | 0.340 |
| beading, SD over mean | 0.197 | 0.158 | 0.160 |
| grain of the floor (W) | 0.042 | 0.044 | 0.044 |
| tracer: free ends per mm | 10.1 | 2.1 | 3.1 |

- The floor of 3.9 gives the real grain of the floor (0.044 against 0.042; the E6 chain, without it, had 0.007
  to 0.021) and nothing else: the picture is the closed net the raters saw.
- The trains do almost nothing to the picture. Looked into (not a fault of the code): in the noise-free
  superficial projection the trains change a capillary pixel by an SD of 0.23 of its value in one volume and
  0.17 after the two volumes are merged; 4.9 % of the capillary pixels fall under half. The reasons are in
  the numbers of the mechanism itself: the published spacing (20 um, cells 9 um long) is of the size of
  the beam along the capillary (8.6 um and the travel of 8.4 um during an A-scan), a pair of repeats sees the
  mean of two times 6.5 um apart, the law is concave (a cell that fills the beam gives 1.21 of the mean
  signal, an empty beam 0), and where two vessels share a voxel (a third of the painted voxels: the vessels
  of these beds are 60 to 100 um long between junctions) either one's cell counts. The speckle of the chain
  (CV 0.36 for the largest of 2.3 looks) is larger and hides it.
  Verdict on H-b: red cells in single file, with the published spacing and speed and the devices' repeats,
  are a small term of the beading and no cause of breaks. A voxel is empty at both times of a pair in a few
  per cent of the places, as the reading's own estimate said (2 to 8 %).

## 12:33 How much the networks hold in each slab (f), and a second look at the looks of a capillary

`code/net_length.py`, ring of 0.5 to 1.4 mm, projected length of the axes per area (`out/net_length.json`):
the superficial slab (ILM to 9 um above IPL/INL) holds 35 to 50 mm/mm2 (bed 1: 31 to 41; the bed of the
nerve fibre layer 2.7 to 9.3), the deep slab 46 to 57 (beds 2 and 3 about half each), in all three designs.
25 to 47 % of the superficial capillary length has a vessel of another depth within 15 um in the plane, 53 to
78 % within 30 um. The capillary specification calibrates the beds on Chan 2012 at 2 mm nasal (26.9, 23.6,
21.7 mm/mm2 from area fractions over a lumen of 8.3 um) with a plateau from 1 to 2.5 mm; the reading holds
13 mm/mm2 for the superficial bed of the parafovea (An 2021, under an assumed number of grid lines) and 42
for all capillaries next to the fovea (adaptive optics). A device draws at most about 25 mm/mm2 of line of
20 um width, so the crest length at 0.2 W (23 to 25 in the chain, 20 to 25 in real pictures) is saturated
in both and cannot say which of 20, 27 or 45 mm/mm2 the tissue holds. To be probed by thinning (below).

Hypothesis H-g (new): a capillary has too many looks. The specification gives a lumen "one look and one
more for every 5 um of its height": 2.3 looks for 6.5 um. The "one more" came from A1, where it cured a
stepping of brightness with depth; no evidence asks for it. A lumen smaller than the axial resolution of
the angiogram (about 5 um for a full spectrum, about 18 um for the split spectrum of the AngioVue) is one
resolution element: one look. Rule tried: one look per 5 um of height and at least one in all (1.3 for
6.5 um; phi_k = h_k x max(1/5, 1/(2h)), which sums to max(1, 2h/5) wherever the lumen lies in the raster).
At a speckle of 0.45 the largest of 1.3 looks has mean 1.089 and CV 0.42, of 2.3 looks 1.288 and 0.36: the
capillary is 15 % dimmer against wide vessels and varies 15 % more; wide vessels keep their 8 looks.
Published number to hold it against: the intensity of capillary centre-line pixels varies by 33 % between
frames and that of large vessels by 16 % (Yu 2023, AngioVue, merged volumes); the merged largest of 8 looks
gives 0.28 / sqrt 2 = 0.20 before smoothing, of 2.3 looks 0.26, of 1.3 looks 0.30.

First run (lobules 6001, AngioVue, superficial; L: looks by height; LB: with trains; LBChuman: with cells per
length and speed of every vessel from the human law):

| quantity | real | A0 | L | LB | LBChuman |
|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.326 | 0.433 | 0.395 | 0.398 | 0.385 |
| rater's closed share | 0.008 | 0.579 | 0.308 | 0.295 | 0.315 |
| free ends per mm at 0.4 W | 29.7 | 16.5 | 22.7 | 21.6 | 20.0 |
| closed share at 15 mm/mm2 | 0.089 | 0.352 | 0.348 | 0.323 | 0.352 |
| beading | 0.197 | 0.158 | 0.165 | 0.169 | 0.169 |
| specks per mm2 at 0.4 W | 103 | 42 | 88 | 89 | 82 |
| tracer: free ends per mm | 10.1 | 2.1 | 3.4 | 4.3 | 6.3 |
| judge: ridges over V (real 0.556) | | 0.610 | 0.542 | 0.550 | 0.570 |
| judge: skeleton, mm/mm2 (real 13.8) | | 26.8 | 22.7 | 21.9 | 19.4 |
| judge: grain of wide vessels (real 0.098) | | 0.110 | 0.114 | 0.118 | 0.121 |

Each step moves towards the real numbers; none closes the gap, and the closed share at equal length does not
move at all. That quantity is about which lines are the bright ones: where the brightest 15 mm/mm2 are set by
the structure (double lines, junctions) they form closed nets, where they are set by chance they do not.
The batch (`code/batch.sh`: A0, L, LB, LBChuman on twelve networks and two devices; B and Chuman alone on
eye 6001) runs in the background; probes of the network (no cross-links, thinned bed, no bed of the nerve
fibre layer) follow.

(Correction of this log: the five headings before this line first carried times that I had guessed, up to
an hour ahead of the clock. They are now set to about the times of the files they describe. Times from
here on are read from the clock.)

## 12:50 The law of one look (H-h), tested: the estimate's own distribution needs its own CV

Hypothesis H-h: the specification's log-normal look has too few low values. `code/mc_family.py`
(`out/mc_family.json`): the amplitude-decorrelation estimate of one voxel (static tissue of power 1, moving
cells of power 0.5 or 4 at both times, M bands of independent speckle, 1 or 3 pairs) against a log-normal
and a gamma law of its own CV. With 5 or 6 bands and one pair (CV 0.47 to 0.54) the estimate is under half
its mean in 15 to 19 % of the draws (log-normal 9 to 13 %) and under a third in 5.8 to 8.5 % (log-normal
1.2 to 2.6 %); above twice its mean in 2.8 to 4.9 % (log-normal 3.8 to 5.2 %); skewness 0.5 to 0.7
(log-normal 1.5 to 1.8). The mean of `pairs` Weibull variates at the same CV has these numbers
(`chainm.LookLaw`: under half 0.160 and 0.187 against 0.157 and 0.188; under a third 0.069 and 0.089 against
0.062 and 0.085; three pairs at CV 0.31 and 0.35: 0.040 and 0.058 against 0.038 and 0.059).
First run with that law at the specification's CV (W: 0.45; lobules 6001, AngioVue, superficial):

| quantity | real | A0 | W (law alone) | WL (and looks by height) | WLB (and trains) |
|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.326 | 0.433 | 0.468 | 0.423 | 0.423 |
| rater's closed share | 0.008 | 0.579 | 0.725 | 0.487 | 0.396 |
| beading | 0.197 | 0.158 | 0.139 | 0.151 | 0.154 |
| judge: grain of wide vessels (real 0.098) | | 0.110 | 0.077 | 0.079 | 0.086 |

Refuted in this form: at equal CV the estimate's law beads less, not more. The largest of several looks is
what a picture shows, and the Weibull mean has a short upper end: the largest of 8 looks has CV 0.19
(log-normal 0.28), of 2.3 looks 0.30 (0.36), of 1.3 looks 0.40 (0.42); the low values of single looks are
filled by the second volume and the smoothing. But grain and beading now fall short together, by the same
factor (0.077 of 0.098 and 0.15 of 0.197: both 0.78), where the log-normal law could not have both (risk R6
of the specification). So the law asks for its own CV: 0.45 / 0.78 = 0.58. The Monte Carlo gives 0.60 for
one pair and four independent bands (and 0.35 for three pairs), which is what eleven overlapping bands
can be worth. Variants V..: the estimate's law at 0.60 (AngioVue) and 0.35 (Triton). Running.

## 12:52 Mechanism d on a rendered picture: free ends are not where vessels leave the slab

`code/geometry_d.py` (lobules 6001, AngioVue, superficial): the network has 54 places per mm2 of the ring
where a vessel that is not drawn goes through the lower bound of the slab (published: about 20 arteriolar
and venular connections per mm2, capillary connectors not counted). The picture has 83 free ends per mm2 at
0.3 W, 220 at 0.4 W and 46 in the tracer's drawing (86 with looks by height and trains). Of the free ends,
10 % (0.3 W), 10 % (0.4 W) and 15 % (tracer) lie within 30 um of such a place; of all pixels of the line
set, 15 to 16 %. No excess: a vessel that dives does so at a junction of its bed, where the line goes on.
Verdict on H-d: refuted as a source of free ends, in the model as in the colleague's real pictures.

## 13:15 AngioVue, eye 6001, three designs: what each mechanism carries (`code/shares.py`, `out/shares.md`)

Variants, each the one before plus one thing: A0 (final chain as specified) -> L (looks by height) -> VL (the
estimate's law of a look at CV 0.60) -> VLB (red-cell trains) -> VLBChuman (cells per length and speed of
every vessel from the solve with the human law, speeds scaled to a median of 1.3 mm/s). Superficial slab,
medians of lobules, sprouts and units; real: ROSE-1 training folders (numbers only).

| quantity | real | A0 | L | VL | VLB | VLBChuman | share of the gap: L / V / B / C | left |
|---|---|---|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.326 | 0.433 | 0.395 | 0.378 | 0.377 | 0.361 | 0.35 / 0.16 / 0.02 / 0.15 | 0.33 |
| length of line at 0.4 W (mm/mm2) | 11.6 | 17.1 | 14.7 | 13.5 | 13.5 | 12.9 | 0.44 / 0.20 / 0.01 / 0.11 | 0.24 |
| rater's closed share | 0.008 | 0.568 | 0.301 | 0.153 | 0.144 | 0.157 | 0.48 / 0.26 / 0.02 / -0.02 | 0.27 |
| free ends per mm at 0.4 W | 29.7 | 16.5 | 22.7 | 25.8 | 26.2 | 23.8 | 0.47 / 0.24 / 0.03 / -0.18 | 0.44 |
| closed share at 15 mm/mm2 | 0.089 | 0.380 | 0.348 | 0.276 | 0.261 | 0.295 | 0.11 / 0.24 / 0.05 / -0.11 | 0.71 |
| length in links at 14 mm/mm2 | 0.312 | 0.410 | 0.429 | 0.402 | 0.394 | 0.455 | -0.19 / 0.27 / 0.08 / -0.62 | 1.46 |
| largest piece at 15 mm/mm2 | 0.110 | 0.183 | 0.127 | 0.126 | 0.176 | 0.267 | 0.76 / 0.02 / -0.69 / -1.24 | 2.14 |
| brightness in a gap over the runs beside it | 0.612 | 0.717 | 0.705 | 0.682 | 0.667 | 0.654 | 0.12 / 0.22 / 0.14 / 0.13 | 0.39 |
| beading | 0.197 | 0.158 | 0.165 | 0.175 | 0.177 | 0.177 | 0.18 / 0.26 / 0.05 / 0.00 | 0.51 |
| SD between lines (W) | 0.151 | 0.119 | 0.133 | 0.139 | 0.132 | 0.136 | 0.45 / 0.18 / -0.22 / 0.13 | 0.47 |
| specks per mm2 at 0.4 W | 103 | 52 | 88 | 123 | 118 | 114 | | over |
| tracer: free ends per mm | 10.1 | 2.8 | 3.9 | 6.8 | 7.8 | 8.1 | 0.15 / 0.40 / 0.14 / 0.03 | 0.28 |
| tracer: length in links | 0.534 | 0.851 | 0.810 | 0.710 | 0.680 | 0.697 | 0.13 / 0.32 / 0.09 / -0.05 | 0.52 |
| alignment between strands | 0.187 | -0.119 | -0.140 | -0.121 | -0.149 | -0.115 | | all |
| judge: ridges over V (real 0.556) | | 0.61 | 0.55 | 0.54 | 0.55 | 0.56 | | |
| judge: grain of wide vessels (real 0.098) | | 0.114 | 0.114 | 0.107 | 0.105 | 0.117 | | |
| judge: skeleton, mm/mm2 (real 13.8) | | 28.5 | 23.6 | 20.4 | 19.6 | 17.3 | | |

Reading. (1) The looks of a capillary and the law of a look carry most: together half to three quarters of
the gap in the brightness of the lines, the rater's number, the free ends at a fixed cut, the tracer's free
ends, with the grain of wide vessels and the ridges over V at their real values (which the log-normal law
with 2.3 looks could not have together). (2) The trains carry a few per cent. (3) The flux by the human
law dims the bed further (amount of line, floor level) but, at equal length of line, joins the bright lines
into one piece (largest piece 0.27 against the real 0.11, links 0.46 against 0.31): the networks' flow is
twice as uneven as measured (SD over mean of the red-cell flux 1.4 to 1.6 against 0.65), and the bright
vessels are their through-ways. So C is right in kind and wrong in size on these networks; the best
instrument model without it is VLB. (4) Nothing moves the closed share at equal length by more than a third,
the links at equal length or the alignment: those are about the layout of the bed.
Deep slab (real ROSE-1 0.423 / 0.049 / 0.042 / 0.251 / 0.101 for the cut, the rater's share, the closed share
at 15 mm/mm2, the beading and the SD between lines): A0 0.551 / 0.793 / 0.246 / 0.163 / 0.066; VLB 0.486 /
0.587 / 0.064 / 0.200 / 0.081; VLBChuman 0.469 / 0.435 / 0.083 / 0.197 / 0.095 (lobules and sprouts).
Looked at (an AI vision model's eye): a Giarratano region beside the same size of A0, VLB and VLBChuman.
The rendered beds are still thin even wires in a clean net; the real bed is lumpy, with lines of uneven
width and a grainy haze between them. The numbers moved; the look did less.

## 13:26 Taken over after the restart of the session (a second agent continues this part)

The session was restarted at about 13:17; the agent that wrote everything above was cut. I am the agent
that continues, from the state on disk. Read: this log, the coordinator's note of 12:28, the task with the
final evidence of the two colleagues, chapter 3 of the specification, `code/chainm.py`, `code/run_models.py`,
the batch scripts and their logs. Files with times of 13:15 to 13:18: only `log.md` (the entry of 13:15 is
complete: its table equals `out/shares.md`) and lines of `out/models__triton_3mm.jsonl` (every line parses,
checked below before use).
The queue as found (`ps`): `batch2.sh` alive, its `run_models.py triton_3mm sprouts_6001_3` running since
13:18; `batch3b.sh` waiting behind it. I stopped the two shells (13:25) so that nothing starts without me;
the render of sprouts finished by itself and the last item of that queue (triton, units 6001) had already
started (13:24) and is left to finish. Nothing else runs. From here on one process at a time, started by me.
What is owed (the coordinator): every model through the colleague's measures on both devices, five frames
against one, pairs of acquisitions, the decision, the changes for instrument and network, the sheets; and
one thing to look at before deciding: real capillaries are chains of dots, rendered ones smooth lines two
pixels wide (`octa/twigs/sheets/lobules_6001_triton_3mm_marked.png`, looked at: it is so).

## 13:31 The queue of the earlier agent ended; what it left on Triton (eye 6001, three designs)

`run_models.py triton_3mm units_6001_3` finished at 13:30; both result files parse (96 rows AngioVue, 60 rows
Triton; `out/models__*.jsonl`). `code/quick_table.py` prints the colleague's rows for chosen variants.
Triton, superficial, medians of lobules, sprouts, units (real: OCTAGON; Cardiff in brackets):

| quantity | real | A0 | L | VL | VLB | VLB32 (Su's B 0.32) |
|---|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.341 (0.478) | 0.423 | 0.397 | 0.390 | 0.393 | 0.439 |
| rater's closed share | 0.018 (0.320) | 0.441 | 0.292 | 0.219 | 0.215 | 0.454 |
| closed share at 15 mm/mm2 | 0.158 (0.129) | 0.352 | 0.342 | 0.314 | 0.297 | 0.283 |
| the same after a 3 x 3 closing | 0.550 (0.565) | 0.622 | 0.587 | 0.607 | 0.617 | 0.614 |
| links at 14 mm/mm2 | 0.311 (0.257) | 0.407 | 0.405 | 0.422 | 0.401 | 0.416 |
| beading | 0.181 (0.177) | 0.143 | 0.151 | 0.154 | 0.157 | 0.152 |
| judge: grain of wide vessels (real 0.062) | | 0.068 | 0.054 | 0.057 | 0.054 | 0.068 |
| tracer: free ends per mm | 10.4 (5.5) | 4.0 | 5.1 | 6.1 | 7.5 | 4.9 |

Same picture as on the AngioVue: the looks and the law of a look move what is read at a fixed share of white
and leave what is read at equal length of line (closed share, links) nearly where it was. On Triton the fitted
start value of the overlap constant (0.50) is needed with these looks too: with Su's 0.32 the lines are
brighter again (0.439).

## 13:35 Does the breaking depend on the direction of the line in the scan? (new measure, real pictures) H-b in time: refuted

Hypothesis H-b2 (mine): what the trains of the earlier agent left out is the time of the scan. A B-scan passes a
place once; successive B-scans are 10 to 15 ms apart, in which the cells move 13 to 20 um, and the slow scan
moves over the tissue at 0.6 to 1.0 mm/s, the speed of the cells themselves, so a capillary along the slow axis
whose cells run with the scan would be drawn with its train stretched (long dashes), one against it compressed.
If that mattered, on a device with one volume (Triton, PLEX Elite) lines along the columns (the slow axis)
would bead differently from lines along the rows, and their dips would reach across the whole line (one
B-scan sees the cross-section at one moment).
Run: `code/orient.py` (pieces of 21 px of the colleague's strands by direction; beading of the picture as it is;
correlation of the fluctuation of the crest pixel with that of the pixels beside it across the line; dips
below 0.6 of the running mean and whether they reach across), `code/test_orient.py` 23 of 23 checks (white
noise per pixel, a factor across the line, a factor per line and row, dips across and per pixel).
Result, superficial, medians (rows / columns):

| | beading of the picture as it is | its autocorrelation at 1 px | reaches across (correlation) | dips: share; of them across |
|---|---|---|---|---|
| OCTAGON (36) | 0.229 / 0.203 | 0.20 / 0.12 | 0.46 / 0.51 | 0.052; 0.17 / 0.047; 0.21 |
| Cardiff (34) | 0.209 / 0.200 | 0.18 / 0.11 | 0.42 / 0.48 | 0.053; 0.19 / 0.055; 0.22 |
| AROMA 3 mm (30) | 0.228 / 0.195 | 0.36 / 0.27 | 0.57 / 0.74 | 0.073; 0.44 / 0.063; 0.57 |
| chain A0, Triton (3 designs) | 0.18 / 0.16 | 0.18 / 0.15 to 0.19 | 0.33 / 0.38 to 0.45 | 0.02; 0.0 to 0.06 / 0.014; 0.07 to 0.28 |
| chain VLB, Triton | 0.18 / 0.17 | 0.16 to 0.20 / 0.15 to 0.18 | 0.37 to 0.40 / 0.42 to 0.52 | 0.03; 0.09 to 0.17 / 0.03; 0.09 to 0.28 |

Verdict: refuted. Real lines along the two axes bead alike (rows a tenth more, the opposite of the
prediction), four fifths of the dips of a real Triton line do not reach across it, and the small difference
between the axes (neighbours along a row are a little more alike) is the one the chain already has
(`speckle_corr`). What breaks a real line is new from A-scan to A-scan, not from B-scan to B-scan: speckle
of the estimate, not the cells that happened to be there. I do not build the trains in scan time.
What the same numbers show besides: a real Triton line has twice the dips of the chain's (5 % of its pixels
under 0.6 of the line's running mean against 2 % in A0, 3 % in VLB), and on the PLEX Elite half of the dips
reach across (its export is filtered more: neighbours correlate 0.55 to 0.62 after a high-pass, Triton 0.48 to
0.51).

## 13:40 Is the noise of a line a share of its level or an amount? (`code/nlf.py`, 11 of 11 checks)

SD of the picture along pieces of line (running mean of 9 px removed), by the level of the piece. Superficial:

| level of the line (W) | 0.27 | 0.36 | 0.45 | 0.56 | 0.72 | 0.89 |
|---|---|---|---|---|---|---|
| OCTAGON, SD (W) | 0.103 | 0.118 | 0.130 | 0.134 | 0.120 | 0.092 |
| chain A0 Triton | (0.131) | 0.100 | 0.113 | 0.119 | 0.110 | 0.092 |
| chain VLB Triton | 0.098 | 0.112 | 0.123 | 0.126 | 0.115 | 0.093 |
| ROSE-1 training, SD (W) | 0.106 | 0.130 | 0.148 | 0.154 | 0.151 | 0.120 |
| chain A0 AngioVue | - | 0.112 | 0.119 | 0.132 | 0.130 | 0.125 |
| chain VLB AngioVue | 0.100 | 0.125 | 0.135 | 0.144 | 0.136 | 0.130 |
| share of the line pixels, OCTAGON | 0.03 | 0.23 | 0.39 | 0.20 | 0.06 | 0.06 |
| share, chain A0 / VLB Triton | 0.01 / 0.02 | 0.04 / 0.13 | 0.32 / 0.34 | 0.37 / 0.29 | 0.15 / 0.14 | 0.10 / 0.10 |

The SD is nearly the same amount at every level in real and rendered pictures alike (junctions and crossings
are in it), so this measure does not tell a noise that multiplies from one that is added; but level by level
VLB is within 5 to 10 % of the real SD (A0 15 to 25 % under it). What differs is where the lines lie: real
Triton lines sit a tenth of white lower than the chain's (display, target 1).
Looked at with my own eyes at the size of pixels (`work/look_pixels_triton_superficial.png`,
`work/look_cut_A0_VLB.png`: the bright phase at the cut that leaves 15 mm/mm2, closed cells marked): in the
real regions the bright phase is thin broken threads, one pixel wide, and a wide vessel or two; in the
rendered regions it holds, besides threads of the same kind, several thick unbroken bands (wide vessels and
their twigs) that cross one another, and nearly every closed cell lies between such bands. Next: which cells
are the closed ones (`code/closed_parts.py`).

## 13:46 Which cells are the closed ones (`code/closed_parts.py`, 6 of 6 checks): not those beside the widest vessels

Closed share of the ground at the cut that leaves 15 mm/mm2, whole picture, and the part that needs no wide
vessel (the judge's wide-vessel mask taken out of the bright phase), superficial:

| | all | closed by the bed alone | closed with the help of a wide vessel | wide vessels, share of the picture |
|---|---|---|---|---|
| OCTAGON (14 scans) | 0.129 | 0.080 | 0.037 | 0.042 |
| Cardiff (14) | 0.109 | 0.054 | 0.060 | 0.076 |
| ROSE-1 training (14) | 0.070 | 0.049 | 0.016 | 0.030 |
| chain A0 / VLB, Triton (3 designs) | 0.372 / 0.282 | 0.269 / 0.225 | 0.076 / 0.058 | 0.023 / 0.025 |
| chain A0 / VLB, AngioVue | 0.335 / 0.328 | 0.254 / 0.258 | 0.082 / 0.076 | 0.023 / 0.023 |

The vessels that the judge's rule calls wide enclose a fifth to a quarter of the rendered closed ground;
rendered pictures hold fewer of them than real ones. The thick bands of the look are not in that mask.
`code/net_calibre.py`: in the ring of 0.5 to 1.4 mm the superficial slab of every design holds 7.1 to 7.9
mm/mm2 of drawn vessels (the trees of the eye) with a median lumen of 13 to 14.5 um: 3.0 mm/mm2 of 10 to 12 um,
1.8 of 12 to 15, 1.5 of 15 to 20, 2.0 above 20 um (eye 6001); beside 24 to 33 mm/mm2 of capillaries and 6.3 to
9.3 mm/mm2 of the bed of the nerve fibre layer. (The thin-twigs experiment, `octa/twigs/log.md` A and F,
counted the same thing on circles: 27.6 drawn vessels of 15 um and more cross the circle of 1.2 mm where a
real picture shows 14 to 16 that stand out.)

## 13:52 Probes of what the superficial slab holds (H-f, and a new one, H-i: the drawn vessels of 10 to 20 um close the picture)

Hypothesis H-i: the bright unbroken lines of the drawn vessels below 20 um, which cross the bed in every
direction, are what joins the bright lines of a rendered picture into closed figures. Probes, not designs
(what is left out carries no flow of its own here), all with the instrument model VLB; lobules 6001,
AngioVue, superficial; real: ROSE-1 training folders (numbers only):

| quantity | real | VLB | F: no bed of the nerve fibre layer | D20: no drawn vessel under 20 um | F and D20 | X: no cross-links | T60F / T40F: 60 / 40 % of the bed's vessels, no nerve fibre bed |
|---|---|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.326 | 0.378 | 0.346 | 0.326 | 0.299 | 0.350 | under 15 mm/mm2 at every cut |
| length of line at 0.2 / 0.4 W | 21.3 / 11.6 | 23.5 / 13.7 | 22.3 / 12.0 | 22.3 / 10.1 | 20.9 / 8.4 | | 13.1 / 8.3 and 9.6 / 7.4 |
| rater's closed share | 0.008 | 0.131 | 0.089 | 0.008 | 0.001 | 0.116 | 0.065 / 0.056 |
| closed share with the brightness matched | 0.010 | 0.063 | 0.067 | 0.015 | 0.009 | | |
| closed share at 15 mm/mm2 | 0.089 | 0.240 | 0.224 | 0.170 | 0.056 | | |
| links at 14 mm/mm2 | 0.312 | 0.394 | 0.433 | 0.220 | 0.162 | | |
| largest piece at 15 mm/mm2 | 0.110 | 0.185 | 0.232 | 0.084 | 0.043 | | |
| alignment between strands | 0.187 | -0.135 | -0.141 | 0.138 | 0.116 | | 0.085 / 0.286 |
| beading | 0.197 | 0.177 | 0.181 | 0.207 | 0.219 | 0.177 | 0.171 / 0.162 |
| tracer: free ends per mm; links | 10.1; 0.534 | 6.2; 0.721 | 8.1; 0.651 | 9.1; 0.565 | 11.7; 0.451 | | 11.5; 0.505 / 7.9; 0.604 |
| floor level (W); grain | 0.141; 0.042 | 0.166; 0.048 | 0.136; 0.032 | 0.133; 0.024 | 0.113; 0.024 | | 0.073; 0.024 |
| judge: ridges over V (0.556); median grey over V (0.235); skeleton (13.8) | | 0.550; 0.278; 19.1 | 0.513; 0.234; 15.4 | 0.484; 0.234; 16.0 | 0.453; 0.185; 11.1 | | |

Verdict (one network so far; the other design and Triton are running): confirmed, and it is the largest
single thing found. The four numbers that no instrument model moved (closed share at equal length, links,
largest piece, alignment) all pass through the real values between "every drawn vessel" and "none under
20 um": the links fall from 0.39 to 0.22 (real 0.31), the largest piece from 0.19 to 0.08 (0.11), the
alignment turns from -0.14 to +0.14 (0.19), and the rater's number falls from 0.13 to the real 0.008. The
bed of the nerve fibre layer (F) carries the amounts: without it the floor level, the median grey and the
judge's skeleton are the real ones. Cross-links of the design (X) and a thinner capillary bed (T) do
little to the closed share and take the line away (T: under 15 mm/mm2 of line at every cut; real pictures
hold 21 at 0.2 W). So the bed's own capillaries are not too many for the picture; the slab holds two things
too many that are not the bed. Both probes together overshoot (links 0.16, closed 0.056): a real slab holds
some vessels of 10 to 20 um. Next: the dose (leave out those under 12 and under 15 um), the other design,
Triton, and the hand tracings of real regions rendered through the same chain (a real layout under the
model's instrument).

## 13:58 Correction of the entry of 13:52: what the thinning probes keep

`code/thin_kept.py`: the probe "T60" (the earlier agent's `thinned`: 60 % of the bed's vessels drawn at random,
then every vessel with a blind end taken out, again and again) keeps 32 % of the capillary length of the
superficial bed in the ring (9.9 of 30.9 mm/mm2 in lobules, 10.6 of 32.9 in sprouts), "T40" 7 to 9 % (2.1 and
2.8 mm/mm2): the cascade of blind ends takes most of what the draw leaves. So the row "T60F / T40F" of that
table is a bed of 10 and of 2 mm/mm2, not of 60 and 40 %. What it shows stands, with the right numbers: a
superficial bed of 10 mm/mm2 (with every drawn vessel) gives 13.1 mm/mm2 of line at 0.2 W and 11.9 mm/mm2 in
the tracer's drawing where real pictures hold 21.3 and 18.9, and a floor of 0.073 W where the real one is
0.141. A bed as thin as the reading's lowest number for the parafovea (13 mm/mm2 from histology under an
assumed grid) is too thin for the pictures under this instrument; the designs' 31 mm/mm2 are not too many
for them. Also in that entry: second design (sprouts 6001, AngioVue), D20: cut 0.329, rater's closed share
0.009, beading 0.214, ridges 0.474 V; F and D20: 0.299, 0.001, 0.228. The same as lobules.

## 14:01 The same probes on Triton and on the second design: H-i holds on both devices

`code/batch4.sh` done (lobules and sprouts 6001; AngioVue and Triton). Triton, superficial, medians of the two
designs, instrument model VLB; real: OCTAGON (SD between eyes):

| quantity | real | A0 | VLB | F (no nerve fibre bed) | D20 (no drawn vessel under 20 um) |
|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.341 (0.025) | 0.426 | 0.393 | 0.367 | 0.340 |
| length of line at 0.2 / 0.3 / 0.4 / 0.5 W | 23.1 / 17.5 / 11.4 / 6.5 | 25.8 / 23.2 / 16.8 / 10.3 | 24.8 / 20.6 / 14.6 / 9.0 | 23.8 / 19.0 / 13.1 / 8.2 | 23.8 / 17.9 / 10.8 / 5.4 |
| rater's closed share | 0.018 (0.018) | 0.461 | 0.231 | 0.138 | 0.028 |
| closed share with the brightness matched | 0.030 (0.021) | 0.083 | 0.093 | 0.108 | 0.032 |
| closed share at 15 mm/mm2 | 0.158 (0.045) | 0.349 | 0.285 | 0.242 | 0.172 |
| links / islands at 14 mm/mm2 | 0.311 / 0.355 | 0.406 / 0.268 | 0.396 / 0.287 | 0.429 / 0.295 | 0.215 / 0.427 |
| largest piece at 15 mm/mm2 | 0.096 (0.045) | 0.170 | 0.133 | 0.159 | 0.052 |
| brightness in a gap over the runs beside it | 0.657 | 0.725 | 0.693 | 0.672 | 0.655 |
| beading | 0.181 (0.008) | 0.143 | 0.156 | 0.162 | 0.190 |
| floor level; grain (W) | 0.178; 0.055 | 0.226; 0.059 | 0.204; 0.059 | 0.184; 0.055 | 0.175; 0.055 |
| specks per mm2 at 0.4 W | 138 (22) | 72 | 118 | 139 | 155 |
| tracer: free ends per mm; links; length | 10.4; 0.589; 20.5 | 3.8; 0.828; 25.1 | 7.3; 0.721; 23.1 | 8.9; 0.668; 21.8 | 10.7; 0.585; 21.1 |
| alignment between strands | 0.094 (0.128) | -0.088 | -0.097 | -0.124 | 0.026 |
| free ends per mm at the cut that leaves 10 mm/mm2 | 40.0 (2.6) | 34.3 | 35.4 | 34.2 | 46.1 |

With the drawn vessels under 20 um left out and the instrument model VLB the rendered Triton slab has the
real brightness of its lines (the whole curve of length against the cut), the real closed share by the
rater's rule and at equal length, the real gaps, floor, specks and the real drawing of the tracer. It
overshoots where the bright end counts (links 0.22 against 0.31, free ends at the cut that leaves 10 mm/mm2
46 against 40): a real slab keeps some bright unbroken vessels that the probe took. The thin-twigs
experiment counted them (`octa/twigs/log.md`, A): real pictures show 4.5 to 5.3 / 8.9 to 10.1 / 11.9 to 12.6 /
13.7 to 15.5 vessels that stand out on circles of 0.6 / 0.8 / 1.0 / 1.2 mm; the node tables hold 15.4 / 31.5 /
37.5 / 48.0 drawn rows there, and 1.8 / 5.2 / 12.9 / 17.9 of 20 um and more. So the probe at 20 um leaves
about the real number outside 1 mm and too few inside 0.8 mm, which is what its overshoot looks like.
Deep slab (not touched by these probes), Triton, VLB against OCTAGON: closed share at 15 mm/mm2 0.046 (0.065,
A0 0.224), cut 0.501 (0.458), rater's share 0.598 (0.192), beading 0.190 (0.210), SD between lines 0.083
(0.104), alignment -0.17 (+0.12). In the deep slab the trains carry more than above: closed share at equal
length 0.142 without them (VL), 0.046 with (AngioVue: 0.106 and 0.075).
Queue now: the probe under every instrument model (what the network alone carries), the hand tracings, the
colleague's lumen rule for twigs (T1both@20) as a design-level probe, the dose (15, 12 um), then five frames
and the other eyes (`code/batch5.sh`, `code/batch6.sh`).

## 14:03 Instrument, network or both: the two-by-two (`code/shares2.py`, `out/shares2_VLB_D20.md`)

The probe D20 (drawn vessels under 20 um left out) under every instrument model. Lobules 6001, AngioVue,
superficial; real: ROSE-1 training folders:

| quantity | real | A0 | VLB | D20 under A0 | D20 under L | D20 under VL | D20 under VLB | share of the gap: instrument alone / network alone / both |
|---|---|---|---|---|---|---|---|---|
| rater's closed share | 0.008 | 0.579 | 0.131 | 0.254 | 0.055 | 0.011 | 0.008 | 0.78 / 0.57 / 1.00 |
| cut that leaves 15 mm/mm2 (W) | 0.326 | 0.433 | 0.378 | 0.390 | 0.357 | 0.328 | 0.326 | 0.51 / 0.40 / 1.00 |
| closed share with the brightness matched | 0.010 | 0.062 | 0.063 | 0.028 | 0.018 | 0.020 | 0.015 | -0.03 / 0.65 / 0.90 |
| closed share at 15 mm/mm2 | 0.089 | 0.352 | 0.240 | 0.306 | 0.234 | 0.190 | 0.170 | 0.43 / 0.17 / 0.69 |
| links at 14 mm/mm2 | 0.312 | 0.410 | 0.394 | 0.207 | 0.261 | 0.242 | 0.220 | 0.16 / 2.07 / 1.93 |
| largest piece at 15 mm/mm2 | 0.110 | 0.183 | 0.185 | 0.119 | 0.082 | 0.057 | 0.084 | -0.03 / 0.87 / 1.35 |
| alignment between strands | 0.187 | -0.157 | -0.135 | -0.093 | 0.096 | 0.148 | 0.138 | 0.06 / 0.19 / 0.86 |
| beading | 0.197 | 0.158 | 0.177 | 0.170 | 0.184 | 0.197 | 0.207 | 0.49 / 0.32 / 1.26 |
| brightness in a gap over the runs beside it | 0.612 | 0.717 | 0.667 | 0.713 | 0.687 | 0.657 | 0.645 | 0.48 / 0.03 / 0.69 |
| tracer: free ends per mm | 10.1 | 2.1 | 6.2 | 2.8 | 4.3 | 7.9 | 9.1 | 0.51 / 0.09 / 0.87 |
| tracer: links | 0.534 | 0.876 | 0.721 | 0.835 | 0.761 | 0.598 | 0.565 | 0.45 / 0.12 / 0.91 |
| floor level (W) | 0.141 | 0.186 | 0.166 | 0.147 | 0.140 | 0.133 | 0.133 | 0.44 / 0.87 / 1.18 |
| grain of the floor (W) | 0.042 | 0.044 | 0.048 | 0.030 | 0.024 | 0.024 | 0.024 | goes away from the real value |

Verdict: both, and they are different things. The instrument alone leaves the rater's number at 0.13 and
the network alone at 0.25; together they give 0.008. What the instrument carries and the network does not:
the gaps along a line, the tracer's free ends, the brightness of capillaries. What the network carries and
the instrument does not: links, largest piece, the closed share once the brightness is matched. The
alignment needs both (the bed's strands show as rows only when the drawn vessels are gone AND the lines
break as real ones do). One thing gets worse with less in the slab: the grain of the floor (0.024 W
against the real 0.042): with every vessel in, the dim lines of the double bed had stood in for a floor
that is too clean. The static noise has to be fitted on the ring, on a network that holds the right amount.
Dose with VL (`out/models__*.jsonl`): drawn vessels left out under 12 / 15 / 20 um give a rater's share of
0.063 / 0.029 / 0.011 on the AngioVue (all: 0.143; real 0.008) and 0.079 / 0.055 / 0.022 on Triton (all 0.213;
real 0.018), a cut of 0.356 / 0.341 / 0.328 (real 0.326) and 0.370 / 0.356 / 0.348 (real 0.341). Monotone.

## 14:09 The hand tracings of real regions through the chain (`code/build_tracing_net.py`, `code/run_tracing.py`, `out/tracing_table.md`)

Hypothesis: if the instrument is right, a real layout rendered through it has the measures of the real
picture under it; if the chain as specified renders a real layout closed, the instrument is at fault
whatever the designs hold. Run: the tracings of the 30 development regions of Giarratano et al. as networks of
one depth (24 to 25 mm/mm2 of centre line; capillaries 6.5 um), four scenes, two seeds, AngioVue; every tile
measured as the colleague measured the real regions. The 24 regions beside the fovea, medians (SD between
regions):

| quantity | real regions | A0 | L | VL |
|---|---|---|---|---|
| rater's closed share | 0.039 (0.035) | 0.556 / 0.571 | 0.326 / 0.358 | 0.041 / 0.043 |
| closed share at 0.4 W; after a 3 x 3 closing | 0.064; 0.505 | 0.54; 0.61 | 0.26; 0.52 | 0.030; 0.33 |
| closed share with the brightness matched | 0.072 (0.038) | 0.30 / 0.28 | 0.22 / 0.19 | 0.088 / 0.087 |
| closed share at 15 mm/mm2 | 0.051 (0.033) | 0.236 / 0.201 | 0.153 / 0.134 | 0.063 / 0.061 |
| cut that leaves 15 mm/mm2 (W) | 0.411 (0.025) | 0.441 | 0.424 | 0.388 |
| length of line at 0.2 / 0.3 / 0.4 / 0.5 W | 24.2 / 20.8 / 15.6 / 10.6 | 24.4 / 23.7 / 18.3 / 10.7 | 24.5 / 22.8 / 16.7 / 9.6 | 24.2 / 20.9 / 14.1 / 8.6 |
| free ends per mm at 0.4 W | 20.7 (2.6) | 13.9 / 12.8 | 18.0 / 17.9 | 28.0 / 25.7 |
| brightness in a gap over the runs beside it | 0.646 | 0.674 | 0.657 | 0.625 |
| tracer: free ends per mm; links | 5.95; 0.733 | 2.2; 0.885 | 2.4; 0.872 | 3.7 to 4.1; 0.80 |
| links at 14 mm/mm2; largest piece at 15 | 0.282; 0.325 | 0.25; 0.21 | 0.24; 0.22 | 0.20; 0.18 |
| floor level; grain (W) | 0.188; 0.048 | 0.121; 0.027 | 0.125; 0.029 | 0.121; 0.030 |
| beading; autocorrelation at 1 px | 0.188; 0.33 | 0.213; 0.38 | 0.226; 0.38 | 0.246; 0.37 |

Verdict: confirmed, from the other side. On a real layout the chain as specified draws a closed net (0.56
by the rater's rule, four times the real closed share at equal length), and the two changes of the
instrument (looks by height, the estimate's law at its own CV) give the real numbers: 0.04 against 0.039,
0.06 against 0.05 at equal length, the real length of line at 0.3 W. So the instrument has to change, and on
a real layout that change is enough for the closed share. Not to be read from this run: the beading (my
centre lines come from a pixel skeleton and wave by a fraction of a pixel, which beads a line by itself: 0.21
already under A0, with another autocorrelation than real lines), the floor (the tracing holds only what a hand
drew at one depth; the real floor under it is at 0.19 W with a grain of 0.048, the rendered at 0.12 and
0.03), and the bright end (every traced capillary has one lumen: the largest piece is 0.18 to 0.21 against
0.33, the tracer's free ends 4 against 6). Region by region the rendered tracing follows the real region in
the amount of line (r 0.8 at 0.2 and 0.3 W) and in the free ends at equal length (0.65 to 0.7), not in the
closed share (0.0 to 0.3).

## 14:10 Are the pieces across the rows of a real bed dimmer? (`code/cross_dim.py`, 4 of 4 checks) H-c on a real layout: refuted for what a hand traced

On the same tracings: capillary pixels of the skeleton by their direction against the main direction of
their block of 300 um (blocks with an alignment of 0.3 and more: 41 of 148, in 17 regions), brightness read
from the real picture: along the rows 0.502 W, across them 0.481 W; ratio per region 0.99 (SD 0.13); under
0.3 W: 5.7 % of the row pixels and 8.5 % of the cross pixels. In the renderings of the tracing 1.02 to 1.03.
The cross pieces that a hand saw are as bright as the rows. (A cross-link that no picture shows was not
traced; this cannot see it.)

## 14:11 The colleague's lumen rule for twigs as a design-level probe (`code/build_twig_nets.py`)

`twigs.apply(net, "T1both@20")` on lobules 6001 (taper to the first order at the tip, cap at the second: the
lumens of 6,196 drawn pieces change, median 13.1 to 10.4 um; nothing written into the twigs folder).
AngioVue, VL: rater's closed share 0.103 (all drawn vessels: 0.143; none under 15 um: 0.029; none under 20 um:
0.011; real 0.008), cut 0.374 (0.378; 0.341; 0.328; real 0.326). A twig of 10 um still has two looks and
fills the beam: it stays a bright unbroken line. Narrowing the twigs to the first and second order does a
quarter of what taking them out does.

## 14:17 Round 1 units under the same probe; the queue

Units 6001, D20 under VLB: AngioVue cut 0.285, rater's closed share 0.005, beading 0.225; Triton 0.300, 0.007,
0.199 (under A0: 0.361 and 0.109 on the AngioVue). The same direction as the two round 2 designs, a little
past the real values. `code/batch5.sh` done; `code/batch6.sh` replaced by `code/batch7.sh` at 14:21 (same
jobs, another order; a finished variant is skipped).

## 14:20 A probe of the deep slab: its two beds thinned (H-f for the deep slab)

Hypothesis: the deep slab holds more line than a real one. Run: TD90 and TD80 (`thinned` on the beds 2 and 3;
`code/thin_kept.py`: they keep 89 % and 74 % of the length, 41 and 35 of 47 mm/mm2 in the ring), instrument
model VLB, lobules 6001. Deep slab:

| quantity | real ROSE-1 / OCTAGON | VLB (47 mm/mm2) | 41 mm/mm2 | 35 mm/mm2 |
|---|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.423 / 0.458 | 0.488 / 0.510 | 0.473 / 0.492 | 0.447 / 0.467 |
| length of line at 0.2 / 0.4 W (AngioVue) | 24.4 / 16.1 | 26.5 / 19.9 | 26.0 / 19.0 | 25.1 / 17.2 |
| the same, Triton | 26.1 / 17.7 | 26.2 / 20.9 | 25.4 / 19.8 | 24.1 / 18.2 |
| rater's closed share | 0.049 / 0.192 | 0.630 / 0.695 | 0.521 / 0.573 | 0.335 / 0.328 |
| closed share at 15 mm/mm2 | 0.042 / 0.065 | 0.075 / 0.046 | 0.061 / 0.062 | 0.066 / 0.069 |
| beading | 0.251 / 0.210 | 0.203 / 0.190 | 0.206 / 0.196 | 0.217 / 0.203 |
| tracer: free ends per mm; links; length | 8.5; 0.64; 22.4 / 6.1; 0.77; 24.7 | 3.4; 0.87; 25.8 / 3.3; 0.85; 25.6 | 4.0; 0.85; 24.9 / 3.7; 0.82; 24.6 | 5.0; 0.84; 23.7 / 4.6; 0.78; 23.0 |
| floor level (W) | 0.190 / 0.241 | 0.248 / 0.227 | 0.235 / 0.210 | 0.219 / 0.191 |
| alignment between strands | 0.060 / 0.115 | -0.187 / -0.173 | -0.178 / -0.210 | -0.209 / -0.208 |

Verdict: partly confirmed. With three quarters of its length the deep slab has the real brightness of its
lines and the real curve of length against the cut on both devices, and on Triton the tracer's drawing and
the rater's number come within one to two SDs of OCTAGON (0.33 against 0.19, SD 0.09); on the AngioVue the
rater's number goes half of the way (0.34 against 0.05). The alignment does not move, and the Triton floor
goes the wrong way (0.19 against 0.24 W). One network, one probe: a direction, not a number for a design.
(The reading holds 27 mm/mm2 for the two deep beds of the parafovea from histology under an assumed grid,
An 2021, against the 47 of the designs, which are calibrated at 2 mm nasal.)

## 14:21 Does the removal of projections cut the deep lines? (`code/deep_under.py`; OCTAGON, 12 eyes) No: its left-over adds

Hypothesis (from the sheet `sheets/triton_lobules_6001.png`, deep row: the real deep slab is dotted, the
rendered a crisp net): a removal that blanks or subtracts under superficial flow would cut every deep line
where a superficial capillary crosses it. Run: deep crest pixels by the superficial brightness at the same
pixel. Result: real deep crests are brighter under a bright superficial pixel (0.604 W) than under a dark
one (0.536 W), rank correlation +0.14; under 0.3 W are 10 % of the crest pixels below a dark superficial
pixel and 3 % below a bright one. The chain (A0, VLB): 0.61 / 0.62 / 0.61 and 0.58 / 0.59 / 0.58, correlation
0.00. Verdict: refuted; the opposite holds. What removal leaves of a projection adds to the deep flow in
situ, where the specification's rule takes the larger of the two (3.9: the known miss "correlation of the
two slabs after removal 0.03 to 0.06 against 0.24 to 0.27" is the same thing). A real deep line under
nothing is a tenth dimmer than one under superficial flow, which widens the spread between deep lines and
lifts the white of the deep picture against its ordinary lines. Probe queued: VLR (the left-over added to
the flow in situ).

## 14:22 Sheets (`code/sheets2.py`; `sheets/`): looked at by an AI vision model

`triton_<design>_6001.png`, `angiovue_<design>_6001.png` (real | A0 | VLB | VLB without drawn vessels under
20 um; superficial and deep) and `tracings_*` (the common tracer's drawing of the same pictures). What I see
on Triton, lobules: superficial: A0 is a mesh of smooth wires of every calibre; VLB the same mesh, grainier;
the probe shows a few wide vessels over a dotted bed, as the real picture does, with two things off: its
wide vessels end where their thin continuation was taken (the probe), and the real wide vessels are
thicker, fewer and taper into visible side branches. Deep: every rendered column is a crisp bright net of
closed polygons; the real deep slab is dimmer, dotted and lumpy on a brighter floor. The deep slab is where
the pictures still differ at a glance.

## 14:25 Five frames against one, and a pixel from frame to frame (AngioVue, lobules 6001; `code/run_average.py`, `code/average_table.py`)

Five acquisitions (seeds 1 to 5) of one scene, exactly registered; the mean of two and of five against one.
Published: five frames have 32 % fewer skeleton end points and a 14 % longer mean branch than one (Schmidt
2019, AngioVue superficial; its binarisation is not described); a capillary centre-line pixel varies by 33 %
between frames and a large vessel by 16 % (Yu 2023, AngioVue, slab of the whole retina, after registration).

| superficial slab unless said | A0 | VLB | VLB without drawn vessels under 20 um |
|---|---|---|---|
| free ends per mm2 of the line set, five against one, at 0.3 / 0.4 W | -42 % / -30 % | -31 % / -23 % | -35 % / -21 % |
| free ends per mm2 of the tracer's drawing | -24 % | -39 % | -46 % |
| mean stretch between forks or ends: line set at 0.4 W; tracer | +6 %; -1 % | +16 %; +3 % | +24 %; +1 % |
| length of the line set at 0.4 W | +14 % | +7 % | +8 % |
| free ends per mm, mean of two over one, at 0.3 / 0.4 W (Cardiff, Triton: 0.68 / 0.77) | 0.77 / 0.78 | 0.76 / 0.83 | 0.69 / 0.83 |
| CV between frames: capillary centre lines; wide vessels | 0.157; 0.123 | 0.219; 0.122 | 0.239; 0.128 |
| the same in the slab of both complexes (published 0.33; 0.16) | 0.145; 0.124 | 0.185; 0.120 | 0.197; 0.123 |
| ratio capillaries over wide vessels there (published 2.1) | 1.2 | 1.5 | 1.6 |

Reading. (1) Averaging: every model loses a fifth to nearly a half of its free ends in five frames, as the
published slab does (by a rule that is not known), so this target does not tell the models apart; the
longer stretches (+14 % published) are there only with the changed instrument (+16 to +24 % by the line set).
(2) Between frames the model's capillary pixel still varies less than published: 0.19 to 0.24 against 0.33,
wide vessels 0.12 against 0.16; the chain as specified 0.15 and 0.12. The changed instrument brings the ratio
from 1.2 to 1.5 to 1.6 of the published 2.1. Real frames were registered: an error of half a pixel across a
line of 20 um lowers its centre pixel by a fifth and does not bead it, which is the size of what is
missing (0.24 and 0.2 in quadrature are 0.31); not tested here, so: near, not decided.

## 14:28 Triton: five frames; the probe of the deep composition (VLR)

Triton, lobules 6001, superficial (`code/average_table.py`): free ends per mm of the mean of two frames over one
at 0.3 / 0.4 W: A0 0.68 / 0.83, VLB 0.75 / 0.84, VLB without drawn vessels under 20 um 0.71 / 0.85 (Cardiff:
0.68 / 0.77, SD 0.10 and 0.12): every model has the real effect of a second frame. Five frames: the tracer's
free ends per mm2 fall by 45 % (A0), 53 % (VLB), 62 % (probe); CV between frames of a capillary centre-line
pixel 0.147, 0.198, 0.224, of a wide vessel 0.077, 0.071, 0.073.
VLR (what removal leaves of the projection added to the deep flow in situ, 14:21): the deep slab gets worse
on both devices (AngioVue: cut 0.498 to 0.516, closed share at 15 mm/mm2 0.106 to 0.149, beading 0.191 to
0.180; Triton: 0.526 to 0.545, 0.211 to 0.276). Verdict: refuted as a remedy. That a real deep line is a tenth
brighter under superficial flow stands as a measurement; adding the whole left-over makes every deep line
under a capillary brighter, which is not what opens a deep slab.

## 14:31 Two acquisitions with the registration error that real pairs have (`code/pairs_warp.py`); sampling alone (`code/sampling_e.py`)

A rigid shift of the second acquisition changes nothing (`code/pairs_shift.py`: the colleague's registration
takes it out). A smooth random warp (white noise smoothed with 12 px, RMS 1 and 1.5 px per axis) is left in
part, as in real pairs. Triton, lobules 6001, superficial; real: Cardiff (weeks apart) / AROMA (a minute apart):

| warp (RMS, px) | wide vessels apart after registration (um) | length at 0.4 W with no line of the other at 0.25 W | correlation of the beading | of the pictures | whole stretches absent | unmatched along stretches after the best move |
|---|---|---|---|---|---|---|
| real | 8 to 10 | 0.31 / 0.23 | 0.24 / 0.19 | 0.50 / 0.53 | 0.052 / 0.024 | 0.148 / 0.072 |
| A0: 0 / 1 / 1.5 | 3.7 / 7.6 / 11.3 | 0.097 / 0.236 / 0.380 | 0.46 / 0.27 / 0.15 | 0.89 / 0.61 / 0.45 | 0 / 0 / 0.035 | 0.038 / 0.047 / 0.080 |
| VL without drawn vessels under 20 um: 0 / 1 / 1.5 | 2.1 / 7.2 / 12.4 | 0.149 / 0.270 / 0.409 | 0.46 / 0.29 / 0.15 | 0.84 / 0.60 / 0.46 | 0 / 0 / 0.013 | 0.054 / 0.058 / 0.089 |

Verdict: what real pairs do not share is, in these measures, the error of their registration: at the real
distance between the wide vessels (7 to 12 um) a rendered pair has the real unmatched length (0.24 to 0.41
against 0.23 to 0.42), the real correlation of the beading (0.15 to 0.29 against 0.18 to 0.24) and of the
pictures (0.45 to 0.61 against 0.50 to 0.53), with the chain as specified as with the changed one. The
pairs do not tell the models apart. Left: whole stretches absent from the other acquisition, 2 % a minute
apart and 5 % weeks apart in real pairs, 0 to 1 % in the model (up to 3.5 % at the largest warp).
Sampling alone (every second pixel; Triton; real OCTAGON 3 mm: free ends per mm at 0.4 W 36.0 to 27.8, length
at 0.4 W 11.3 to 10.5, closed share at 0.3 W 0.320 to 0.217, grain of the floor 0.055 to 0.026): the probe
D20 under VLB, three designs: 39.2 to 29.7, 46.2 to 31.8, 37.3 to 30.2; 11.1 to 10.6, 10.6 to 10.3, 9.6 to 9.2;
0.364 to 0.236, 0.306 to 0.223, 0.231 to 0.115; 0.055 to 0.028. A0: 18.1 to 13.8; 16.5 to 16.0; 0.771 to 0.663;
0.055 to 0.031. Verdict on e: coarser sampling takes a quarter of the free ends per mm and a third of the
closed ground, in the model as in real scans; it does not open a bed. On the mended slab the numbers before
and after are the real ones.

## 14:36 Where the lines lie in brightness, on the probe (`code/nlf.py` again, D20 under VLB, five networks per device)

Share of the line pixels by the level of the piece they lie on, and the SD along a piece at that level:

| level of the line (W) | 0.26 | 0.37 | 0.46 | 0.57 | 0.71 | 0.89 |
|---|---|---|---|---|---|---|
| share, OCTAGON | 0.03 | 0.23 | 0.39 | 0.20 | 0.06 | 0.06 |
| share, Triton VLB / the probe | 0.02 / 0.03 | 0.13 / 0.25 | 0.34 / 0.46 | 0.29 / 0.19 | 0.14 / 0.02 | 0.10 / 0.06 |
| share, ROSE-1 training | 0.03 | 0.20 | 0.31 | 0.27 | 0.08 | 0.10 |
| share, AngioVue VLB / the probe | 0.02 / 0.03 | 0.15 / 0.27 | 0.35 / 0.51 | 0.28 / 0.12 | 0.15 / 0.02 | 0.08 / 0.07 |
| SD along the piece (W), OCTAGON | 0.103 | 0.118 | 0.130 | 0.134 | 0.120 | 0.092 |
| SD, Triton probe | 0.106 | 0.120 | 0.128 | 0.134 | 0.153 | 0.092 |
| SD, ROSE-1 | 0.106 | 0.130 | 0.148 | 0.154 | 0.151 | 0.120 |
| SD, AngioVue probe | 0.110 | 0.132 | 0.142 | 0.155 | 0.167 | 0.132 |

Off the lines: Triton probe level 0.066 W, grain 0.046 W (OCTAGON 0.067, 0.047); AngioVue probe 0.048, 0.029
(ROSE-1 0.047, 0.035).
Reading: on Triton the probe has the real distribution of the brightness of its lines (within 0.02 to 0.07
in every class) and the real SD along them (the class at 0.71 W holds 2 % of the pixels). On the AngioVue the
probe takes too much from the classes of 0.57 and 0.71 W (0.14 where ROSE-1 has 0.35; VLB with every drawn
vessel 0.43): the same statement as the dose (entry of 14:03) from another side: a real AngioVue slab keeps lines
between 0.5 and 0.8 W that a cut by calibre at 20 um removes. It is one more number for "which vessels of 15
to 20 um a real slab keeps", not a new finding. The SD along the lines is within a tenth of the real one in
every class on both devices.

## 14:43 The changes I1 and I2 as a patch of the common renderer (`code/render_vl/`); the report reordered

`code/render_vl/make_patch.py` makes a patched copy of the snapshot `octa/round3/render_v1/octa_render.py`
(identical to `octa/round2/judging/render/octa_render.py` at 14:38 by `diff -q`) and the patch
`code/render_vl/octa_render_vl.patch` (75 lines added, 13 removed): the looks of a lumen by its height
(line 530), a field `speckle_pairs` of the device (1, 3, 3; 0 keeps the log-normal look), `speckle_cv` 0.60,
0.35, 0.35, the estimate's law (`LookLaw`, `look_law`) in `looks_gain`, `plateau_gain`, `_looks_speckle`,
`_expected` and the check of `render(dev=...)`. The patched copy parses, loads `work/nets/lobules_6001_3`
and gives the gains of the chain of this part: largest of 8 looks 1.960 (AngioVue; 1.741 as specified) and
1.536 (Triton; 1.479); a capillary of 1.3 looks 1.125 and 1.076.
`code/render_vl/port_check.py` renders the form "all" without the stand-in loss with the renderer as it is
and with the patch and measures both as `run_models.py` measures the chain of this part; queued behind the
other eyes (`code/batch9.sh`, which replaces batch8: FD15 under VLB, the port check, PLEX Elite).
The report ends with the section for the renderer now (the coordinator's note of 12:28, point 3); the
sections after the instrument are renumbered.

## 14:57 The other eyes: twelve networks per device (`code/batch7.sh`; `out/final_tables.md`, `out/structured_table.md`)

A0, VLB and D20 under VLB on the eyes 6002 to 6004 of lobules, sprouts and units, both devices, one
acquisition each; with eye 6001 twelve networks per device. Medians (SD between networks in the file):

| superficial | real ROSE-1 (SD) | A0 | VLB | probe | real OCTAGON (SD) | A0 | VLB | probe |
|---|---|---|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.326 (0.042) | 0.408 | 0.341 | 0.289 | 0.341 (0.025) | 0.397 | 0.362 | 0.308 |
| rater's closed share | 0.008 (0.006) | 0.440 | 0.130 | 0.004 | 0.018 (0.018) | 0.301 | 0.163 | 0.007 |
| closed share, brightness matched | 0.010 (0.007) | 0.085 | 0.082 | 0.020 | 0.030 (0.021) | 0.136 | 0.114 | 0.038 |
| closed share at 15 mm/mm2 | 0.089 (0.035) | 0.403 | 0.284 | 0.168 | 0.158 (0.045) | 0.364 | 0.290 | 0.159 |
| links at 14 mm/mm2 | 0.312 (0.026) | 0.426 | 0.430 | 0.220 | 0.311 (0.029) | 0.436 | 0.420 | 0.215 |
| largest piece at 15 mm/mm2 | 0.110 (0.042) | 0.173 | 0.178 | 0.066 | 0.096 (0.045) | 0.202 | 0.183 | 0.061 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.4) | 9.7 | 7.6 | 4.8 | 6.5 (1.3) | 9.2 | 8.2 | 5.1 |
| free ends per mm at 0.4 W | 29.7 (4.2) | 18.6 | 28.7 | 45.7 | 35.8 (4.8) | 21.1 | 25.7 | 42.0 |
| beading | 0.197 (0.011) | 0.161 | 0.184 | 0.214 | 0.181 (0.008) | 0.148 | 0.164 | 0.199 |
| tracer: free ends per mm | 10.1 (4.4) | 3.2 | 9.4 | 12.3 | 10.4 (2.2) | 4.7 | 9.9 | 14.3 |
| tracer: links | 0.534 (0.100) | 0.842 | 0.628 | 0.435 | 0.589 (0.060) | 0.793 | 0.654 | 0.461 |
| floor level (W) | 0.141 (0.016) | 0.154 | 0.138 | 0.114 | 0.178 (0.014) | 0.181 | 0.171 | 0.150 |
| grain of the floor (W) | 0.042 (0.006) | 0.031 | 0.028 | 0.025 | 0.055 (0.003) | 0.056 | 0.056 | 0.056 |
| alignment between strands | 0.187 (0.105) | -0.098 | -0.037 | 0.077 | 0.094 (0.128) | -0.072 | -0.077 | -0.063 |

| deep | real ROSE-1 (SD) | A0 | VLB | real OCTAGON (SD) | A0 | VLB |
|---|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.423 (0.038) | 0.536 | 0.461 | 0.458 (0.041) | 0.533 | 0.479 |
| rater's closed share | 0.049 (0.038) | 0.774 | 0.454 | 0.192 (0.090) | 0.754 | 0.514 |
| closed share at 15 mm/mm2 | 0.042 (0.012) | 0.276 | 0.075 | 0.065 (0.037) | 0.260 | 0.083 |
| beading | 0.251 (0.017) | 0.170 | 0.208 | 0.210 (0.015) | 0.168 | 0.197 |
| SD of the mean brightness between lines (W) | 0.101 (0.011) | 0.069 | 0.083 | 0.104 (0.010) | 0.076 | 0.086 |
| tracer: free ends per mm | 8.5 (1.7) | 1.8 | 3.8 | 6.1 (2.4) | 1.8 | 3.7 |
| alignment between strands | 0.060 (0.104) | -0.179 | -0.187 | 0.115 (0.105) | -0.187 | -0.174 |

Reading. The pattern of eye 6001 holds on four eyes, and two things are clearer than on one:
(1) The changed instrument alone, on the networks as delivered, already has the real brightness of the lines
(0.341 against 0.326, 0.362 against 0.341 W: within one SD between real eyes), the real length of line at
every cut on the AngioVue (21.8 / 17.1 / 11.8 / 7.6 mm/mm2 at 0.2 to 0.5 W against 21.3 / 16.4 / 11.6 / 7.6), the
real free ends at 0.4 W there (28.7 against 29.7) and the tracer's free ends on both devices (9.4, 9.9 against
10.1, 10.4). Eye 6001 is the most closed of the four (its VLB cut 0.377).
(2) The probe at 20 um overshoots on four eyes: lines a tenth too dim, 40 to 50 % too many free ends at 0.4 W
on the AngioVue, links 0.22 against 0.31, beading 0.214 / 0.199 against 0.197 / 0.181. What the instrument leaves
(rater's closed share 0.13 / 0.16, closed share at equal length 0.28 / 0.29, links 0.43 / 0.42, largest piece
0.18) the probe takes to or past the real value. The real slab lies between.
(3) The grain of the AngioVue floor is low in every column on four eyes (0.031, 0.028, 0.025 against 0.042):
that eye 6001 had the real grain as specified (0.044) was that eye.
(4) Deep, the instrument alone: closed share at equal length 0.276 to 0.075 (real 0.042) and 0.260 to 0.083
(0.065); the cut 0.536 to 0.461 (0.423) and 0.533 to 0.479 (0.458); rater's share stays at 0.45 to 0.51.

## 15:01 Both network probes at once, at 15 um (FD15 under VLB; lobules and sprouts 6001; `out/combinations.md`)

Hypothesis: the real slab is the network without the bed of the nerve fibre layer and without the drawn
vessels under 15 um (between "as delivered" and the probe at 20 um).
Result (median of the two designs; real / VLB / D20 / F and D15 / F and D20):

| superficial | AngioVue | Triton |
|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.326 / 0.377 / 0.326 / 0.309 / 0.299 | 0.341 / 0.393 / 0.339 / 0.324 / - |
| rater's closed share | 0.008 / 0.144 / 0.008 / 0.010 / 0.001 | 0.018 / 0.215 / 0.019 / 0.011 / - |
| closed share at 15 mm/mm2 | 0.089 / 0.261 / 0.170 / 0.092 / 0.057 | 0.158 / 0.297 / 0.190 / 0.125 / - |
| links at 14 mm/mm2 | 0.312 / 0.394 / 0.239 / 0.213 / 0.157 | 0.311 / 0.401 / 0.217 / 0.232 / - |
| largest piece at 15 mm/mm2 | 0.110 / 0.176 / 0.061 / 0.063 / 0.036 | 0.096 / 0.144 / 0.063 / 0.049 / - |
| beading | 0.197 / 0.177 / 0.214 / 0.203 / 0.224 | 0.181 / 0.157 / 0.196 / 0.184 / - |
| tracer: free ends per mm; links | 10.1; 0.53 / 7.8; 0.68 / 10.8; 0.54 / 12.6; 0.46 / 12.8; 0.43 | 10.4; 0.59 / 7.5; 0.71 / 10.8; 0.58 / 12.4; 0.52 / - |
| length of line at 0.5 W (mm/mm2) | 7.6 / 8.3 / 5.0 / 5.3 / 4.2 | 6.5 / 9.0 / 5.5 / 5.8 / - |
| floor level; grain (W) | 0.141; 0.042 / 0.166; 0.048 / 0.133; 0.024 / 0.136; 0.036 / 0.126; 0.028 | 0.178; 0.055 / 0.191; 0.056 / 0.165; 0.055 / 0.165; 0.052 / - |

(VLB and D20 here are the medians of three designs; the two with F of two.)
Verdict: the closest single combination found. Without the bed of the nerve fibre layer and the drawn
vessels under 15 um, both closed shares, the brightness of the lines, the beading and the floor (level and,
on the AngioVue, most of the grain) are the real ones on both devices. Left: the bright lines hang together
less than real ones (links 0.21 to 0.23 against 0.31; largest piece 0.05 to 0.06 against 0.10) and the bright
end is short on the AngioVue (5.3 mm/mm2 of line at 0.5 W against 7.6). That is the same finding as the
thin-twigs count from the other side: a real slab has fewer vessels that stand out, and those it has are
wider and longer than the 15 to 20 um twigs of the node tables. Queued on the eyes 6002 to 6004
(`code/batch10.sh`, which takes over from batch9: port check, these, PLEX Elite).

## 15:07 The port into the common renderer, checked (`code/render_vl/port_check.py`, `out/port_table.md`)

Hypothesis: the patched renderer gives what the chain of this part gives with L and V.
Run: form "all", `loss_number=0`, seed 1, renderer as it is and with the patch; lobules and sprouts 6001, both
devices; the same measures as `run_models.py`. Medians of the two networks (renderer / chain of this part):

| superficial | real A / T | as it is / A0, AngioVue | patched / VL, AngioVue | as it is / A0, Triton | patched / VL, Triton |
|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.326 / 0.341 | 0.441 / 0.437 | 0.374 / 0.379 | 0.424 / 0.426 | 0.391 / 0.391 |
| rater's closed share | 0.008 / 0.018 | 0.582 / 0.573 | 0.159 / 0.148 | 0.463 / 0.461 | 0.218 / 0.232 |
| closed share at 15 mm/mm2 | 0.089 / 0.158 | 0.320 / 0.366 | 0.290 / 0.273 | 0.347 / 0.349 | 0.301 / 0.298 |
| beading | 0.197 / 0.181 | 0.155 / 0.156 | 0.176 / 0.172 | 0.145 / 0.143 | 0.153 / 0.154 |
| tracer: free ends per mm | 10.1 / 10.4 | 2.5 / 2.5 | 6.4 / 6.1 | 3.7 / 3.8 | 5.7 / 5.8 |
| judge: ridges over V | 0.556 / 0.513 | 0.607 / 0.611 | 0.538 / 0.537 | 0.559 / 0.562 | 0.533 / 0.533 |

Deep (patched / VL): closed share at 15 mm/mm2 0.070 / 0.076 (AngioVue), 0.154 / 0.165 (Triton); cut 0.498 / 0.497,
0.528 / 0.524; beading 0.194 / 0.189, 0.176 / 0.176. Labels: `visible` holds 0.914 / 0.870 of the centre lines before
and 0.914 / 0.874 after (AngioVue), 0.916 / 0.874 and 0.915 / 0.880 (Triton). Plateau gain 1.741 to 1.960, 1.479 to
1.536. Cost: scene 24 to 37 s; acquisition 5 to 6 s (AngioVue), 2 to 3 s (Triton) against 2 and 1 to 2 s; labels 1 s.
After the first two runs the patch was changed to compute the law only where an A-scan sees blood (the same
numbers; 77 lines added now).
Verdict: confirmed, row by row, in both slabs and on both devices. The renderer as it is equals A0, the
patched renderer equals VL. Floors differ as the programs' floors do (the renderer's is calibrated).

## 15:22 PLEX Elite, a first look (`plex_3mm`; lobules and sprouts 6001 with the chain; lobules 6001 with the renderer)

The chain of this part has not the display of this export (floor 0.16 to 0.22 W against the real 0.072 of
AROMA), so only measures at equal length compare (real / A0 / VLB / D20 under VLB): closed share at 15 mm/mm2
0.089 / 0.269 / 0.209 / 0.082; links 0.301 / 0.405 / 0.397 / 0.285; largest piece 0.116 / 0.144 / 0.195 / 0.068; beading
0.204 / 0.168 / 0.180 / 0.199. The renderer has the display (real / as it is / patched): superficial cut 0.302 /
0.324 / 0.290, rater's closed share 0.002 / 0.052 / 0.004, closed share at 15 mm/mm2 0.089 / 0.303 / 0.252, beading
0.204 / 0.211 / 0.219, tracer's free ends 13.8 / 10.9 / 15.9, floor 0.072 / 0.081 / 0.071; deep cut 0.260 / 0.341 /
0.300, rater's share 0.001 / 0.055 / 0.009, closed share at 15 mm/mm2 0.056 / 0.298 / 0.171, beading 0.327 / 0.279 /
0.307, tracer's free ends 16.1 / 5.0 / 8.4.
Verdict: the same pattern on the third device, one network and one seed: a direction. The CV of a look of
0.35 gives a beading a little above the real one in the renderer's superficial slab (0.219 against 0.204):
to be fitted between 0.30 and 0.35.

## 15:23 The stand-in form through the patched renderer (first network)

`port_check.py ... vlprobe`: the patched renderer with `weights={"probe": ...}` (0 for the bed of the nerve
fibre layer and for drawn vessels under 15 um). AngioVue, lobules 6001: cut 0.311, rater's closed share 0.010,
beading 0.198 (real 0.326, 0.008, 0.197; the chain of this part with the same probe and trains 0.308, 0.012,
0.200). The form works as the last section of the report gives it. The other three networks are in the queue.

## 15:27 Sheets made again with the closest probe as a fifth column (`code/sheets2.py 6001 VLB D20_VLB FD15_VLB`)

Columns now: real; A0; VLB; VLB without drawn vessels under 20 um; VLB without the bed of the nerve fibre
layer and without drawn vessels under 15 um. The four-column sheets of 14:19 are under
`work/sheets_before_1527/`. Looked at by an AI vision model (the writer): the Triton sheet of lobules and
the AngioVue sheet of lobules. Triton, superficial: the two probes show a dotted bed under a few wide
vessels, as the real scan does; the real wide vessels are fewer, thicker and can be followed into their
branches; deep: all rendered columns are a crisp net of polygons, the real slab is dim, dotted and lumpy.
AngioVue regions beside the fovea: the real Giarratano regions have broad, lumpy lines two to three pixels
wide; the rendered ones thin sharp lines, and the arcs of the design round the fovea show. That difference
of texture is the export's (interpolation, brightness) and was not measured in this part.

## 15:31 The closest probe on all twelve networks (`code/batch10.sh` to `code/batch13.sh`; `out/final_tables.md`)

FD15 under VLB on lobules, sprouts and units of the eyes 6001 to 6004, both devices. Medians, superficial
(real / VLB / D20 / F and D15):
AngioVue: cut 0.326 / 0.341 / 0.289 / 0.287; rater's closed share 0.008 / 0.130 / 0.004 / 0.008; closed share at
15 mm/mm2 0.089 / 0.284 / 0.168 / 0.109; links 0.312 / 0.430 / 0.220 / 0.222; largest piece 0.110 / 0.178 / 0.066 /
0.074; beading 0.197 / 0.184 / 0.214 / 0.205; tracer's free ends 10.1 / 9.4 / 12.3 / 13.6; floor level 0.141 / 0.138 /
0.114 / 0.108; alignment 0.187 / -0.037 / 0.077 / 0.065.
Triton: cut 0.341 / 0.362 / 0.308 / 0.306; rater's closed share 0.018 / 0.163 / 0.007 / 0.011; closed share at
15 mm/mm2 0.158 / 0.290 / 0.159 / 0.115; links 0.311 / 0.420 / 0.215 / 0.230; largest piece 0.096 / 0.183 / 0.061 /
0.057; beading 0.181 / 0.164 / 0.199 / 0.189; tracer's free ends 10.4 / 9.9 / 14.3 / 14.8; floor level 0.178 / 0.171 /
0.150 / 0.145; alignment 0.094 / -0.077 / -0.063 / 0.058.
Verdict: partly. On four eyes the closest probe keeps both closed shares at the real values and the beading
near, but it takes too much: lines a tenth too dim, a low floor, 14 to 15 free ends per mm in the tracer's
drawing against 10, links 0.22 to 0.23 against 0.31. What eye 6001 showed (everything but the links met) was
again the most closed eye. A real slab holds more bright line than the probes leave and fewer closed figures
than the networks as delivered make: the remedy is not a cut by calibre but fewer, longer, wider vessels,
which only the network can bring. The stand-in form through the patched renderer (four networks of eye
6001, no trains): AngioVue cut 0.313, rater 0.010, closed share at 15 mm/mm2 0.111, beading 0.197, tracer's
free ends 10.8, links 0.225; Triton 0.327, 0.013, 0.175, 0.171, 9.9, 0.248.

## 15:36 Closing: tests, tables, the report

Every test of this part run again: `test_rbc.py` 36 of 36, `test_chainm.py` 32 of 32 (the chain as specified
is still the specified chain pixel for pixel, with the second agent's change to `compose` in the file),
`test_looks.py` 10 of 10, `test_orient.py` 23 of 23, `test_nlf.py` 11 of 11, `test_closed_parts.py` 6 of 6,
`test_cross_dim.py` 4 of 4. No queue is running; nothing was written outside this part by the second agent.
`out/final_tables.md` (twelve networks per device; A0, VLB, D20 under VLB, F and D15 under VLB),
`out/structured_table.md` (the rows that are returned), `out/each_alone.md`, `out/combinations.md`,
`out/plex_tables.md`, `out/port_table.md`. The report is `model_answer.md` (`code/assemble.py`; the harness
refuses the name report.md), 27 experiments, the section for the renderer last.
What stands at the end: display per export (the colleague's), an instrument that draws a capillary with
one look by the estimate's law (tested on real layouts and ported into the common renderer as a patch of 77
lines), and a superficial slab that holds too many bright unbroken vessels and a bed of the nerve fibre
layer where there is none. Not explained: the deep slab at a fixed share of white and its layout; which
vessels a real superficial slab keeps; the floor of the AngioVue in the ring; the variation between frames;
whole stretches that one of two acquisitions lacks.
## 15:39 The answer is returned

The structured answer is returned with the path of `model_answer.md`, the 27 experiments, the 40 rows of `out/structured_table.md`, the changes to the instrument (I1 to I5, labels, the patch of the renderer) and to the network (N1 to N6), the twelve sheets and the limits. No process of this part is running.
