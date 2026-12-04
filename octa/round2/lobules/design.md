# Lobules: capillary beds laid as strands (round 2, stance "lobules")

Prototype in `proto/` (README there): "units" of round 1 with the pattern of the superficial, intermediate and
deep bed and of the terminal ring replaced. Kept: layer model, plan of an eye (which drawn terminal feeds or drains
which beds, where collecting venules stand), zone outline, drawn vessels in depth, the bed of the nerve fibre
layer, the exchange format. `log.md` has every hypothesis; `measured.json` every number.

## 1. What the units are

From two OCTAGON eyes, the histology of An 2020 (Fig 5), four traced regions of Giarratano and the panel's reasons:

- **Deep bed**: stems 150 to 400 um long that branch once or twice and end in a bright dot; combs of capillaries
  40 to 50 um apart that join a stem at 50 to 90 degrees, fans round its end. Unit: the **lobule**, the stems of
  one collecting venule with the ribs that drain into them; ribs run from stem to stem, so lobules are joined.
- **Superficial bed**: near-parallel capillaries 30 to 50 um apart with short cross-links, leaving a twig at 30 to
  50 degrees like the barbs of a feather. Unit: the **strand** between an arteriolar and a venular twig, with a
  capillary-free margin at arteries.
- **Intermediate bed**: meandering capillaries without order and many vertical vessels (histology). Unit: a
  **weave** of short strands about the ends of the vertical vessels.
- **Ring**: an irregular polygon of a few segments; the deeper beds have none.
- Round 1 laid cells first: every vessel was one cell edge long. Here long vessels come first, junctions second.

## 2. The generator (`proto/strands.py`)

1. **Lattice**: square, 12 um, at absolute coordinates; a node has a whole-number name.
2. **Structures**: lines that feed a bed and lines that drain it (section 3).
3. **Distance**: chamfer distance (5, 7, 11) from both kinds by Dijkstra, round walls, not beyond 0.6 mm. A point
   of a structure counts further away by a share of its distance along its vessel (twig 0.6, arm 0.4, stem 0.5):
   strands then meet the vessel at the angle with that cosine (barbs and combs, not rungs).
4. **Direction**. Deep bed ("ridge"): steepest descent of the distance to the stems. The other two ("weave"): a
   direction without a sense, kept as the vector of twice its angle: the way of the blood where both kinds lie
   within about 0.25 mm, the way to the nearest structure elsewhere, a direction of the bed's own, and near a rim
   the rim; all turned by a smooth angle.
5. **Seeds**: ridge: nodes on a crest of the distance field between two stems; weave: a hashed share of all nodes,
   rim nodes first; thinned by hash in bounded rounds.
6. **Strands**, in steps of 8 um: a rib down both sides of its crest to a stem; a strand of a weave 2 to 5
   spacings each way (at most 0.3 mm) or to a structure. At a wall it slides (rim) or ends (inner edge).
7. **Merging**, without an order: a strand is not laid if its seed lies within 0.52 spacings of the whole line of
   a strand with a lower hash; a laid strand is cut where it comes that near to a laid strand with a lower hash
   and tied to the point of it that is nearest and furthest on (an acute join).
8. **Gaps**: a node further than 1.05 spacings from every strand seeds a strand, three rounds: no holes.
9. **Cross-links** to the nearest point of a neighbour, a candidate per 1.2 spacings, thinned by hash: none within
   0.55 spacings of another, none within 1.9 (superficial), 1.15 (intermediate), 2.0 (deep) spacings of another
   between the same two strands. Superficial and deep meshes are about twice as long as wide.
10. **Course and lumen**: strands sway (11 to 14 um at 90 to 300 um), all vessels wave (3.6 um at 100 to 250 um),
    cross-links bow by up to 26 % of their length. One lumen per strand: the eye's trait times exp(0.13 z) (units).
11. **Junctions and ends**: where two vessels are attached to one point of a strand the later one moves 16 um
    along it; what ends blind or has no way to both drawn trees is taken out.

## 3. The beds

**Superficial** (weave, 48 um). Feeding: the last 0.3 mm of the twigs (drawn vessels below 15 um) of units that
feed this bed; draining: the same of draining units, and veins of 15 um and more in the sheet (counted 0.12 mm
further). The free zone of an artery of 15 um and more is a **wall**: no capillary in it or across the artery; a
strand that meets it runs along its border, which is uneven (the zone is 1 to 1.8 times the eye's trait wide).
Twigs of units that feed only deeper beds are passed under, as in round 1.

**Intermediate** (weave, 62.5 um, own direction dominant). Structures: three curved arms of 85 um at the foot of
every descending arteriole and two at the head of every ascending venule (units' numbers).

**Deep** (ridge, 67 um). At the foot of every collecting venule of the plan: a trunk to the centre of its vortex,
one or two further stems of 110 to 240 um (three or four where the trunk is short), side branches every 70 to
100 um at 45 to 70 degrees, curling, ending where another venule is nearer. The collecting venule (lumen 2.7 times
a capillary) is the rising vessel and the first 24 um of the trunk; in the plane the stems thin from 11.5 to
7.5 um. Blood enters at the crests: a fifth of the ribs get a capillary from the arteriolar side of the
intermediate bed, and a descending arteriole of the plan enters one or two ribs.

**Ring and inner edges**. The wall of the superficial bed is units' outline plus bays (22 um times a smooth field
where positive). Rim strands begin at the wall, run at most 0.3 mm each way and are drawn up to it; along a rim a
strand ends only where another really runs, and a stretch of rim without a strand gets one whatever the spacing.
The ring is a closed chain of several strands of different lumen, with corners at the bays and radial strands
joining at an angle. The two deeper beds have no ring: a strand that reaches their inner edge goes on into the
nearest strand of the bed above within 0.1 mm (label 4), as the beds become one towards the fovea. A guard keeps
the model 2 um outside the declared outline.

**Between beds**: as units, with whole-number hashes.

## 4. The rules, and what was run

- **Function of the eye** (`same_place.py`, eye 6001, 3 mm field against the 6 mm field, piece by piece, ends
  within 1 nm): 0 of 102,011 pieces of the three beds, of the vessels between them and of the drawn vessels differ;
  none has another lumen or label; ends agree to 2e-14 mm. Of the nerve fibre bed (round 1's code, not replaced)
  39 of 16,742 pieces differ. A first run found 79 differing cross-links; the cause is in the log.
- **Tissue-fixed randomness**: every choice of the new pattern is a splitmix64 hash of whole numbers (eye, stream,
  lattice node, strand, place along it, tissue site of a unit; for the bow of a cross-link its middle in tenths of
  a micrometre); smooth fields are sums of 24 waves with hashed parameters; no generator. Round 1's sine hash
  remains in the crossing order and the nerve fibre bed, its generators in plan and layer model.
- **Reach**: stated 1.3 mm (margin 0.4 + halo 0.9). Tested by building the 3 mm field with less tissue round it:
  with 1.3 mm nothing differs; with 0.9 or 0.7 mm 29 pieces (one deep vessel and what hangs on it); with 0.5 mm
  201. A test, not a proof: strands are up to 0.9 mm long and depend on structures up to 0.6 mm away.
- **No blind ends, no islands**: the judge's count of blind ends is 0 in all eight eyes. Taken out within the
  field proper: 0.11 % of the capillary length; besides, the ends of arms and stems beyond their last junction are
  cut back (1.9 %).
- **Cost** (one process, one thread): 3 mm field 8.7 to 10.1 s and 0.47 to 0.51 GB (9 s more the first time an eye
  is grown); 6 mm field 22 s and 0.84 GB.

## 5. Parameters

C = calibrated on the judge's measures over eight eyes (eye 6001 alone has the density trait 1.16); L = set by
looking at the named pictures; U = value of units; X = choice without data (also: lattice, step, merge and tie
distances, gap rule, inlets of the deep bed, all given in sections 2 and 3).

| parameter | value | source |
|---|---|---|
| spacing of strands, beds 1 / 2 / 3 | 48 / 62.5 / 67 um | C: length (Chan 2012); L: 30 to 50 um in pictures |
| distance along twig / arm / stem that counts | 0.6 / 0.4 / 0.5 | L: barbs (Giarratano), combs (OCTAGON) |
| weave: strand length; weights way / nearest / own / rim | 2 to 5 spacings, at most 0.3 mm; 1 / 0.6 (0.4) / 0.25 (0.8) / 3 | L: tracings ordered, histology of bed 2 not |
| cross-links: candidates; same pair; any; reach | 1.2; 1.9 / 1.15 / 2.0; 0.55; 2.4 spacings | C: loop area, closedness; L: elongated meshes |
| sway; waviness; bow | 11 / 14 / 11 um; 3.6 um; 0.26 | C: length over chord, against jagged lines |
| free zone | wall; trait (30 um x exp(0.2 z)) x 1 to 1.8, taper below 22 um | U width; wall new |
| density at the inner edge (share; um of thickness to full) | 0.2; 50 / 0.3; 45 / 0.5; 35 | C: Tam 2010, Rosen 2019 |
| beds 2 and 3 begin beyond the ring by | 8 / 20 um of inner retina | C: Bonnin 2024; units 20 / 32 |
| bays; rim merge; rim gap | 22 um per unit, waves 0.1 to 0.3 mm; 30 um; 70 um | L: OCTAGON rings; X |
| stems | trunk + 1 to 2 (3 to 4); 110 to 240 um; side every 70 to 100 um | L: OCTAGON; lobule of 100 to 200 um |
| lumens of stems | foot 2.7 x, plane 1.75 to 1.15 x capillary | An 2020 (18.8, 12.1, 9.8 um) |

## 6. Changed against the specification, and why

1. Pattern (decision D3, honeycomb) replaced by strands: the panel named the honeycomb first.
2. Free zone (D7): a wall of the bed's lattice instead of empty cells.
3. Ring: a chain of rim strands on a wall with bays; the graph's zone is 14 % larger than the declared outline.
4. Beds 2 and 3 have no border arcade (role 10 unused); their strands go on into the bed above (role 8). Role 4
   marks the superficial pieces at the wall of the zone; role 5 only the foot of a collecting venule.
5. Beds 2 and 3 begin 8 and 20 um beyond the ring (20, 32) and all beds are denser at their inner edge.
6. Many capillaries leave one twig along its length (units: one or two landings), so target E2 (first bed met
   by a vessel leaving the arteries) counts strands, not pathways. Not measured: it needs the flow, not solved here.
7. Waviness of 4.5 um at 45 to 140 um replaced: it turned a line by up to 24 degrees per step.

## 7. Numbers

Mine: mean (+- SD) of the eyes 6001 to 6008 by the anatomy judge's code (`measure_graph.py`). Units: its unchanged
prototype, eye 6001. Verdict on my mean: meets, near (outside the tolerance by less than half its width), misses.

| quantity (2 mm nasal unless said) | target | mine | units | verdict |
|---|---|---|---|---|
| length per area, beds 1 / 2 / 3 (mm/mm2) | 26.9 / 23.6 / 21.7 +- 12 % | 26.8 +- 3.6 / 23.1 +- 2.2 / 21.9 +- 1.7 | 23.3 / 23.8 / 22.2 | meets |
| loop area wall to wall, bed 1 / 3 (um2) | 3,954 / 6,867 +- 25 % | 4,073 / 7,303 | 3,546 / 6,731 | meets |
| loop area, bed 2 | 5,424 +- 25 % | 7,017 +- 1,400 | 6,167 | near |
| closedness, bed 1 with drawn vessels / 2 / 3 | at least 0.85 | 0.77 / 0.85 / 0.81 | 0.76 / 0.83 / 0.84 | near |
| capillary lumen; SD (um) | 6.5 +- 0.4; 0.9 +- 0.3 | 6.8; 0.90 | 6.1; 1.29 | meets |
| junctions of four or more vessels | at most 0.10 | 0.017 | 0.53 | meets |
| length over chord between junctions | at least 1.10 | 1.097 | 1.119 | near |
| bed 1 in the 45 um band outside the outline | 28 to 37 | 36.8 +- 2.3 | 33.0 | meets |
| beds 1 + 2, first 200 um over plateau | 0.78 +- 0.08 | 0.83 +- 0.12 | 0.82 | meets |
| zone of the graph over declared outline | about 1 | 1.14 | 1.00 | near |
| deepest vessel inside the outline (um) | at most 3 | 0.1 | 9.4 | meets |
| largest circle, slab 1 / bed 2 / bed 3 (um) | 515 / 522 / 740 +- 120 | 527 / 625 / 647 | 526 / 607 / 652 | meets |
| bed 1 within 20 um of arteries of 20 um and more, over plateau | about 0 | 0.002 | 0.065 | meets |
| collecting venules per mm2; lumen (um) | 3 to 5; 15 to 21 | 4.1; 18.2 | 4.3; 11.9 | meets |
| capillary length taken out; blind ends | at most 0.5 %; 0 | 0.11 %; 0 | not given; 0 | meets |

Matched to real data by one code. A tracing or a picture holds what a device showed, so my network is given with
every capillary and, in brackets, after the crude loss of `see.py` (half of the capillary length, in runs of 30 to
80 um). Real: median and quartiles. Deep slabs are cut as fits OCTAGON (coordinator, 07:30): beds 2 and 3 together.

| quantity | real | mine | units | verdict |
|---|---|---|---|---|
| tracings (24 Giarratano regions of the development part; `measure_trace.py`): skeleton (mm/mm2) | 28.3 (27.5 to 29.4) | 27.7 (20.4) | 27.3 (17.7) | meets |
| loop elongation, median; share over 2 | 1.99; 0.46 | 2.00; 0.50 | 1.87; 0.41 | meets |
| loops parallel (0 to 1) | 0.31 (0.24 to 0.37) | 0.23 (0.48) | 0.20 (0.59) | near |
| piece length over chord | 1.14 (1.14 to 1.17) | 1.10 (1.12) | 1.13 (1.15) | near |
| junctions with two pieces straight on | 0.86 (0.78 to 0.92) | 0.77 | 0.87 | near |
| density over tiles, SD over mean | 0.07 (0.06 to 0.10) | 0.12 | 0.12 | misses |
| deep slabs (36 OCTAGON; `measure_deep.py`): bright runs per mm | 8.7 (8.4 to 8.8) | 8.1 (7.9) | 7.9 (7.6) | near |
| skeleton junctions per mm2 | 47 (45 to 49) | 66 (64) | 63 (58) | misses |
| direction coherence over 50 um | 0.27 (0.26 to 0.28) | 0.20 (0.24) | 0.20 (0.25) | misses |
| density over tiles, SD over mean | 0.11 (0.10 to 0.12) | 0.10 (0.11) | 0.12 (0.13) | meets |

## 8. Data that shaped the pattern

Calibrated numbers (C) come from literature targets through the judge's code. Numbers set by looking (L) come from
OCTAGON and An 2020 (in no test) and from Giarratano regions 1, 12 and 23; at 05:31 region 37, of the test part,
was on the same sheet. After the note of 07:40 the look was repeated on regions 1, 12, 23 and 28 with the same
reading; nothing was fitted to a tracing. The comparison above first read all 55 regions (07:12); no parameter and
no choice between variants was set from it; it now reads regions 1 to 30 only. ROSE and OCTA-500 were never read.

## 9. What a rater would still name

1. Deep slab of a Triton (beds 2 and 3): a dense net of short strokes in every direction. The fans of the deep bed
   are hidden under the intermediate weave, which is built round its own vessels (direction over 50 um 0.20
   against 0.27; units the same). An intermediate bed that runs towards its vessels did not help (log, 08:05);
   the two beds would have to share their lobules.
2. Deep bed alone: fans and combs only where ribs converge on a stem, elsewhere a net of elongated closed cells.
   Looks 3a and 3b (sheet of rounds) had fewer cross-links and read as lobules more strongly, at closedness 0.76
   and loops over target; `link_gap` of the deep bed is that trade.
3. Every line is smooth, continuous and bright and the mesh closed and full (instrument).
4. Superficial slab: too many drawn vessels of middle calibre (engine); the nerve fibre bed of round 1 lies over
   the strands as long parallel hairs that cross without joining; rows of parallel capillaries weaker than real.
5. With every capillary drawn the ring is one unbroken thin line, scalloped by the bays.
6. Superficial capillaries pass under the thin twigs of units that feed only deeper beds (40 % of the thin drawn
   length in the sheet); a capillary follows the border of each free zone for long stretches.
7. Nothing between twig and capillary in calibre; one lumen along a strand; enlarged, one fine wave everywhere.
