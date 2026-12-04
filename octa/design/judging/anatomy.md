# The three capillary designs, measured by one judge with one code

Written 2026-12-03 by the anatomy judge. Every number below was measured by the judge's own code
(`anatomy_code/`) on the networks that the three designers delivered, the same code for all three.
No measuring script of a designer was used and no number of a designer is repeated here as a
measurement; where a designer's own number is quoted it is marked as a claim. A running log of
what was tried, in order, is in `anatomy_log.md`; all numbers per network and per eye are in
`anatomy_work/*.json` and the rows of the table in `anatomy.json`.

## How to read the table

- **The networks.** Each design delivered five networks: 3 x 3 mm at the fovea of eye 2001 and of
  eye 57, 6 x 6 mm at the fovea of eye 2001, 4.5 x 4.5 mm on the disc of eye 57, and 3 x 3 mm at
  6 mm temporal-superior in eye 2001. The judge copied them once (`anatomy_work/snapshot`, with
  md5 sums; no file of a designer changed afterwards).
- **Eight eyes.** Two eyes cannot carry a table, and eye 2001 is by its own designer's account
  an unusual eye (sparse capillaries, wide calibres, in 'growth' a capillary-free zone 2 SD
  below the mean). So the macular measurements were repeated on eight eyes: 2001, 57 and
  seeds 1 to 6. For seeds 1 to 6 and 57, 4 x 4 mm fields at (0.5, 0) were used: 'growth' delivered
  them (`growth/networks/more`); for 'mesh' and 'units' the judge built them with unchanged copies
  of the prototypes (`anatomy_work/build`, md5 of every file recorded), after checking that the
  copies rebuild the delivered 3 mm network of eye 2001 number for number. "Mean ± SD of 8 eyes"
  means these eyes; the SD is the spread between eyes, not an error of the mean.
- **Drawn vessels.** The rows of the node table (role 0 in all three designs; checked against
  eyes grown by the judge: in 'mesh' and 'growth' identical to the last digit, in 'units' cut into
  12 um pieces within 0.5 um of the table). Everything else is "of the design".
- **Capillary.** A vessel of the design with a lumen under 10 um (the definition of Chan 2012).
  The label `kind` is not used for this, because the three designs label differently (for
  example 'growth' labels a widened capillary as arteriole or venule from 8 um).
- **Bed.** The label `bed` of the network. Where a source defines a network as a slab in depth
  (Chan 2012), the same quantity is also given by depth, using the layer model of the design.
- **Nearest.** The design whose numbers lie nearest to the target (mean relative distance over
  the numbers of the row, zero inside a target range). Two designs within 2 points are both
  named; "none stands out" means all three lie that close together. "Nearest" is not "right": in many
  rows all three miss. It is a reading aid, not a score, and the rows are not of equal weight.
- **Targets** are those of the verified research tables (`research/plexuses_verified.md`,
  `research/depth_flow_verified.md`), with the source named in the row.

## In brief, item by item

1. **Beds at 2 mm nasal.** By length per area 'growth' is nearest in every bed (22.9 / 25.8 /
   24.3 / 21.0 against 21.0 / 26.9 / 23.6 / 21.7 mm/mm2), 'units' as near once its beds are
   taken by depth instead of by label (19.3 / 25.3 / 23.4 / 21.7; by label its superficial bed
   has 21.6 because 14 % of the capillaries of that slab carry the label of the nerve fibre
   layer). 'mesh' lacks most of the bed of the nerve fibre layer there (9.0) and is short in the
   intermediate and deep beds (21.0, 19.9). No design reaches Chan's area fraction, because all
   draw lumens of 5.7 to 7.0 um where Chan measured 8.3 um in fixed tissue; with 8.3 um lumens
   'growth' comes to within 3 points in every bed and 'mesh' in the three beds it has there. Loop areas: 'units' and 'growth' are within
   a fifth of Chan's means in the three beds of the inner retina; 'mesh' has superficial
   loops 40 % too small and intermediate and deep loops 30 to 50 % too large. In no design is
   the bed of the nerve fibre layer a mesh of loops (a seventh of the window lies in enclosed
   loops, against two thirds to three quarters in the other beds).
2. **Length against distance from the centre.** The band at the edge of the zone holds 35 mm/mm2
   of superficial capillary in all three (target 30 to 34, one layer); with all beds 'units'
   holds 47. From 400 to 800 um all three hold 60 to 71 mm/mm2 with all beds against 46 measured
   at one superficial focus; without the deep bed they hold 43 to 49. 'mesh' rises most slowly
   from the edge (first 200 um at 0.69 of the plateau; measured 0.78), 'units' faster (0.85),
   'growth' not at all (0.99): its beds are full right at the ring.
3. **Depth.** At 1 mm temporal the three designs put the superficial bed at 57 to 58 um (target
   67), 'mesh' and 'units' the other two at 110 and 147 to 148 (115, 157), 'growth' at 102 and
   138. Separations there: mesh 52 / 38, units 51 / 37, growth 44 / 35 um (48 / 42). All three
   thin the separations outward about as measured. The intermediate bed falls to a quarter of
   its plateau at 6.0 (mesh), 6.7 (units) and 6.6 mm (growth) on the temporal-superior diagonal
   (about 6.0 expected) and to a tenth at 6.5 (mesh: it is cut there), 7.7 (units) and beyond
   7.75 mm (growth) (about 8.2 expected). The bed of the nerve fibre layer covers the thick layer
   about the disc most evenly in 'growth' and 'units'; 'mesh' leaves a fifth to a third of that
   tissue farther than 50 um from a capillary of the bed. Only 'units' has capillaries on the
   nerve head.
4. **Avascular zone.** In every network it is one vessel-free face; no capillary crosses it. The
   eight eyes have areas of 0.35 ± 0.12 (mesh), 0.32 ± 0.07 (units), 0.37 ± 0.07 mm2 (growth).
   The generators give 0.280 ± 0.097 (mesh, designed outline, 300 eyes), 0.271 ± 0.108 (units,
   ring, 300 eyes) and 0.282 ± 0.100 (growth, plexus, 60 eyes), as their designers report,
   against 0.278 ± 0.101 measured. Outlines of 'units' and 'growth' are as round as device
   outlines (1.13), those of 'mesh' more ragged on the graph (1.22 at 10 um, 1.29 at 2 um) and
   7 % larger than the outline the network declares. The long axes of 'mesh' cluster more about
   the horizontal than measured (IQR 32 deg against 48). The zones of the intermediate and deep
   labels are wider than the superficial one in all three (by 100 to 210 and 180 to 350 um),
   where the one study of ten eyes found +7 and +225 um.
5. **Wiring.** 'units' attaches something to every thin part and nearly every end twig of the
   drawn trees; in 'mesh' 15 to 38 % and in 'growth' 29 to 40 % of the venous end twigs collect
   nothing. Feeding connections meet the superficial bed first in 73 % (units) and 76 % (growth)
   against 79 % in histology; in 'mesh' in 37 %. Nothing feeds the deep bed straight from a drawn
   vessel in the macula in any design; but in 'mesh' a quarter of the blood of the deep bed
   appears in it at nodes that no vessel feeds. Collecting venules of the deep bed: 3.4 (mesh),
   4.1 (units), 3.6 per mm2 (growth) against 3.5 to 4.3; at each one 3 (mesh), 2 (units) or 8
   (growth) vessels of the deep bed meet. No design has a blind end or an island in its five
   delivered networks; of the seven further eyes of 'growth' one has a blind end and one an island.
6. **Capillary-free zone.** By the mean distance from the wall to the nearest capillary all
   three lie in or near what is measured (50 to 67 um): 'growth' 48 to 51, 'mesh' 64 to 100,
   'units' 73 to 77 um beside arteries of 20 um and more. But the zone of 'growth' is not
   empty: within 20 um of the wall it holds a third to two thirds of the plateau density
   ('mesh' 4 to 15 %, 'units' 2 to 4 %), and by the area that is missing it is 5 to 14 um wide
   ('mesh' 19 to 34, 'units' 25 to 30; measured 36 to 39). In 'mesh' the zone grows with calibre
   up to 70 um and more, where the sources find no dependence; 'units' is flat from 20 um
   upward. None has a zone beside veins under 45 um, as in histology.
7. **Flow.** All three are about twice as uneven as measured (SD over mean 0.9 to 1.2 against
   0.5). 'units' is nearest in flow per capillary (19.0 against 19.9 pL/s), in the spread and in
   the share of capillaries nearly without flow; 'growth' is slowest (11.3 pL/s). Inside the
   beds flow is conserved to rounding in 'units' and 'growth'; in 'mesh' a third of the blood
   enters at nodes without a vessel. Where beds meet the trees none is in balance (6 to 8 % of
   those nodes in 'mesh' and 'units', half in 'growth'). Blood runs down the pressures
   everywhere it could be checked; a few per cent of the connections run the wrong way in
   'units', and 11 to 16 % of the drawn vein length in 'mesh'.
8. **Trees.** Inherited by all three: 80 ± 8 crossings of an artery and a vein in a 3 x 3 mm
   field (24 ± 5 between two vessels of 15 um or more; 17 ± 8 are marked on real images),
   25 arterioles and 23 venules across the 1.2 mm circle, of which 10 and 9 are of 20 um or more
   (about 9 pairs are counted in histology): the surplus is all in twigs under 20 um. Every
   design adds vessels of 10 um or more of its own to these counts, 'mesh' fewest, 'units'
   most among crossings, 'growth' most among bifurcations. No design used the freedom to treat
   the thinnest drawn twigs differently from larger vessels.
9. **Overlap.** 'growth' gives the same network in two fields: every piece, lumens but for 4
   pieces of 42,589, flows to a millionth in the median. 'mesh' gives the same geometry and
   lumens exactly, but flows that differ by more than 10 % on a fifth of the vessel length.
   'units' misses 15 to 18 pieces in 77,000 to 81,000, changes the lumen of a third of them
   (9 to 11 % by more than 1 %) and the flow by more than 10 % on a tenth of the length.
10. **Lumens in space** (not asked for). In all three, capillaries run inside the lumens of wide
   drawn vessels (0.2 to 1.9 mm of capillary per mm of drawn vessel of 40 um or more). In
   'mesh' drawn arteries and veins run through each other at 29 to 48 % of their crossings, in
   'growth' at 14 to 36 % in three fields of four, in 'units' at one crossing in the disc field.

## The table

### 1. The beds 2 mm nasal of the fovea (window 1.0 x 1.0 mm at (2, 0); mean ± SD of 8 eyes, then eye 2001 alone in brackets)

| Quantity | Target (source) | mesh | units | growth | Nearest |
|---|---|---|---|---|---|
| Capillary length per area by bed label, nerve fibre / superficial / intermediate / deep (mm/mm2; vessels under 10 um that are not drawn) | 21.0 / 26.9 / 23.6 / 21.7 (Chan 2012 Table 2: area fraction over the mean diameter 8.3 um; a derived anchor) | 9.04 ± 3.4 / 26 ± 5.1 / 21 ± 3 / 19.9 ± 1.7 (11 / 22.9 / 18.1 / 19.6) | 22.9 ± 4.2 / 21.6 ± 1.7 / 22.6 ± 1.7 / 20.9 ± 0.78 (19.3 / 21.1 / 22.2 / 20.8) | 22.9 ± 3 / 25.8 ± 1.9 / 24.3 ± 2.2 / 21 ± 2.1 (21.2 / 22.5 / 20.5 / 18.3) | growth |
| Same by depth, in the layers of the design's own layer model (Chan's networks are slabs in depth) | 21.0 / 26.9 / 23.6 / 21.7 | 8.74 ± 3.4 / 27.4 ± 5.1 / 21.8 ± 3 / 20.1 ± 1.7 | 19.3 ± 3.7 / 25.3 ± 1.7 / 23.4 ± 1.8 / 21.7 ± 0.87 | 22.3 ± 3 / 26.5 ± 1.9 / 24.2 ± 2.2 / 21 ± 2.1 | units and growth |
| All four beds together (mm/mm2) | 93.2 (sum of the four) | 75.9 ± 8.3 (71.6) | 88.1 ± 5.8 (83.3) | 94.1 ± 8 (82.5) | growth |
| CV between 8 eyes of that length: superficial, intermediate, deep; sum of the beds | 0.19 to 0.24 per network; 0.16 for the sum (Chan 2012: upper bounds, one field per eye); 0.10 in vivo (Pinhas 2014) | 0.2, 0.14, 0.083; 0.11 | 0.079, 0.076, 0.037; 0.065 | 0.074, 0.092, 0.098; 0.085 | mesh |
| Lumen area fraction at the model's lumens (%; union of the projected lumens) | 17.4 / 22.3 / 19.6 / 18.0 (Chan 2012; SE 0.99, SD between specimens 3.5 to 5.4) | 6.06 ± 2.3 / 17.3 ± 2.7 / 14.4 ± 2.2 / 13.4 ± 1 | 12.7 ± 2.4 / 12.5 ± 0.41 / 13.4 ± 0.67 / 12.1 ± 0.58 | 13.4 ± 2 / 15.1 ± 0.99 / 14.8 ± 1 / 13 ± 0.93 | growth |
| Lumen area fraction with every capillary drawn 8.3 um wide (%) | 17.4 / 22.3 / 19.6 / 18.0 | 7.23 ± 2.7 / 20.3 ± 3.7 / 16.9 ± 2.4 / 16 ± 1.3 | 17.8 ± 3 / 16.4 ± 1.2 / 17.4 ± 1.1 / 16 ± 0.49 | 17.8 ± 2.3 / 19.7 ± 1.4 / 18.9 ± 1.7 / 16.4 ± 1.6 | growth |
| Loop area between centrelines, mean (um2; every enclosed loop of the vessels of one label; superficial with the drawn vessels) | 4940 / 3954 / 5424 / 6867 (Chan 2012; SE 505 to 603; 63 to 102 loops, 6 to 9 per specimen chosen by eye) | 11,086 ± 6,404 / 2,924 ± 584 / 9,723 ± 2,710 / 10,388 ± 1,794 | 4,062 ± 1,058 / 4,252 ± 402 / 7,409 ± 601 / 7,648 ± 1,162 | 4,186 ± 1,222 / 3,716 ± 544 / 7,251 ± 1,324 / 8,070 ± 1,555 | units and growth |
| Loop area from wall to wall, mean (um2; the area inside the loop, which is what Chan traced) | 4940 / 3954 / 5424 / 6867 | 9,730 ± 5,861 / 2,380 ± 554 / 8,247 ± 2,494 / 8,906 ± 1,653 | 4,529 ± 823 / 3,407 ± 378 / 6,480 ± 495 / 7,224 ± 1,179 | 3,463 ± 688 / 3,149 ± 437 / 6,219 ± 1,157 / 7,203 ± 1,494 | units |
| Same, median (um2) | not given by the source | 7,858 ± 6,507 / 1,510 ± 391 / 7,061 ± 2,640 / 7,322 ± 1,316 | 1,816 ± 571 / 1,835 ± 256 / 3,744 ± 620 / 3,206 ± 895 | 2,768 ± 739 / 2,532 ± 356 / 4,602 ± 691 / 5,290 ± 852 | - |
| Loop area from wall to wall of all vessels of a depth layer, mean (um2) | 4940 / 3954 / 5424 / 6867 | 11,967 ± 5,359 / 2,332 ± 538 / 8,164 ± 2,456 / 8,918 ± 1,666 | 6,010 ± 1,753 / 3,132 ± 519 / 6,343 ± 543 / 7,168 ± 1,107 | 4,176 ± 1,096 / 3,133 ± 458 / 6,234 ± 1,182 / 7,208 ± 1,516 | units and growth |
| Enclosed loops counted in 1 mm2, by label | none (84 / 102 / 63 / 66 loops in 11 specimens) | 13.4 ± 7.5 / 244 ± 104 / 79.5 ± 27 / 67.6 ± 15 | 32.8 ± 17 / 150 ± 20 / 88.1 ± 13 / 80.2 ± 8.5 | 31.1 ± 12 / 208 ± 36 / 105 ± 22 / 91.4 ± 20 | - |
| How closed the mesh of one label is: share of the window that lies inside enclosed loops; in brackets that share over what a fully closed mesh of the same loop size gives in this window *(nearest judged on the superficial, intermediate and deep beds)* | 1 in brackets (the source shows and measures closed loops; no number) | 0.16 ± 0.085 (0.21) / 0.66 ± 0.072 (0.75) / 0.71 ± 0.049 (0.92) / 0.68 ± 0.038 (0.88) | 0.14 ± 0.073 (0.16) / 0.63 ± 0.053 (0.74) / 0.65 ± 0.06 (0.8) / 0.61 ± 0.066 (0.76) | 0.13 ± 0.056 (0.15) / 0.76 ± 0.024 (0.88) / 0.74 ± 0.039 (0.91) / 0.71 ± 0.036 (0.89) | growth |
| Lumen of the capillaries, length-weighted mean (SD within the window), um | 8.3 in every network (Chan 2012, fixed tissue, vessels under 10 um); 6.9 ± 0.9 (An 2020); 4.3 to 7.3 in vivo by instrument | 6.91 (1.2) / 6.99 (1.2) / 7 (1.2) / 6.88 (1.2) | 5.74 (1.2) / 6.21 (1.3) / 6.27 (1.4) / 6.19 (1.4) | 6.17 (0.81) / 6.29 (0.96) / 6.46 (1.1) / 6.57 (1.2) | none stands out |

### 2. Capillary length per area against distance from the foveal centre (mm/mm2; mean ± SD of 8 eyes)

| Quantity | Target (source) | mesh | units | growth | Nearest |
|---|---|---|---|---|---|
| Band of 45 um outside the outline of the zone (the terminal ring counts) | 30.3 to 34.0 (Tam 2010, n 7, a band chosen because it holds one layer; a ring alone gives about 22) | all beds 39.5 ± 2.8; superficial 35.1 ± 2; superficial and intermediate 38.6 ± 2.5 | all beds 47 ± 6; superficial 34.6 ± 2.1; superficial and intermediate 44.1 ± 4.9 | all beds 38.7 ± 3.5; superficial 34.9 ± 2.8; superficial and intermediate 38.5 ± 3.5 | by all beds: growth; by superficial and intermediate: mesh and growth |
| Ring 300 to 400 um from the centre | 35 (Pinhas 2014, n 16, one superficial focus) | all beds 20.7 ± 8.5; superficial 15.5 ± 4.6; superficial and intermediate 19.8 ± 7.5 | all beds 37.2 ± 12; superficial 16.8 ± 3.6; superficial and intermediate 28.6 ± 7.3 | all beds 30.4 ± 10; superficial 19.3 ± 4.5; superficial and intermediate 27.6 ± 8.3 | by all beds: units; by superficial and intermediate: units |
| Ring 400 to 800 um from the centre | 46 (Pinhas 2014) | all beds 59.7 ± 6.1; superficial 22.1 ± 2.1; superficial and intermediate 42.8 ± 4.2 | all beds 70.6 ± 3.7; superficial 22.8 ± 2.2; superficial and intermediate 45.5 ± 3 | all beds 69.7 ± 7.6; superficial 25.4 ± 2.7; superficial and intermediate 49.1 ± 5.4 | by all beds: mesh; by superficial and intermediate: units |
| Ring 300 to 800 um from the centre | 42.0 ± 4.2 (Pinhas 2014; CV between eyes 0.10) | all beds 54.7 ± 6.3; superficial 21.3 ± 2.1; superficial and intermediate 39.8 ± 4.5 | all beds 66.3 ± 4.3; superficial 22.1 ± 2.2; superficial and intermediate 43.4 ± 3.2 | all beds 64.7 ± 7.5; superficial 24.6 ± 2.7; superficial and intermediate 46.3 ± 5.3 | by all beds: mesh; by superficial and intermediate: mesh and units |
| From the outline to 500 um from the centre | 38.0 (Popovic 2011, n 5) | all beds 37.5 ± 5.6; superficial 22.5 ± 2.9; superficial and intermediate 33.1 ± 3.3 | all beds 55.4 ± 5.3; superficial 21.5 ± 2.4; superficial and intermediate 38.4 ± 3.1 | all beds 60.6 ± 6.4; superficial 28 ± 2.5; superficial and intermediate 47.5 ± 4.2 | by all beds: mesh; by superficial and intermediate: units |
| From the outline to 750 um from the centre | 36.4 (Popovic 2011) | all beds 55.3 ± 4.4; superficial 22.2 ± 1.5; superficial and intermediate 40.8 ± 3 | all beds 67.6 ± 3.8; superficial 23.2 ± 2.3; superficial and intermediate 44.6 ± 3 | all beds 67.9 ± 6.4; superficial 26.4 ± 2.4; superficial and intermediate 49.1 ± 4.6 | by all beds: mesh; by superficial and intermediate: mesh |
| First 200 um outside the outline over the plateau at 400 to 1000 um (superficial and intermediate beds) | 0.78 (Rosen 2019, device density of a slab from the ILM to 70 um below the IPL) | 0.69 ± 0.071 | 0.85 ± 0.068 | 0.99 ± 0.035 | units |
| CV between 8 eyes of the length at 300 to 800 um (all beds) | 0.10 (Pinhas 2014, 16 healthy eyes) | 0.12 | 0.064 | 0.12 | mesh and growth |

### 3. Depth of the beds (um below the inner limiting membrane)

| Quantity | Target (source) | mesh | units | growth | Nearest |
|---|---|---|---|---|---|
| Depth at 1 mm temporal by label, superficial / intermediate / deep (length-weighted mean of the capillaries in 0.3 x 0.3 mm; 8 eyes) | 67 / 115 / 157 (Lavia 2020, flow peaks of 10 eyes in planes of 6 um; absolute depths carry 10 to 20 um of error) | 57.3 ± 3.8 / 110 ± 4.4 / 148 ± 5.6 | 58.1 ± 4.7 / 110 ± 7.3 / 147 ± 7.8 | 58.3 ± 10 / 102 ± 15 / 138 ± 17 | mesh and units |
| Same without labels: the three highest maxima of the depth profile of all vessels that are not drawn, blurred to 6.3 um; maxima nearer than 9 um are one (the rule of the source) | 67 / 115 / 157 | 64.2 ± 15 / 111 ± 4.1 / 149 ± 5.6 (maxima found per eye: 3 to 5) | 67.6 ± 17 / 113 ± 12 / 149 ± 7.1 (maxima found per eye: 3 to 8) | 57.4 ± 12 / 102 ± 16 / 138 ± 17 (maxima found per eye: 3 to 5) | mesh and units |
| Separations at 1 mm temporal: superficial to intermediate / intermediate to deep / superficial to deep (8 eyes) | 48 / 42 / 90 to 100 (Lavia 2020) | 52.2 ± 3.8 / 38.2 ± 2.1 / 90.5 ± 3.7 | 51.4 ± 3.7 / 37.2 ± 1.9 / 88.6 ± 4.4 | 43.9 ± 7.2 / 35.4 ± 2.3 / 79.3 ± 8.9 | mesh and units |
| Separations at 2 mm temporal, eye 2001 (same three) | no number at this place (the intermediate bed runs from 109 to 91 and the deep from 157 to 121 um between 2 and 4 mm) | 44 / 35.8 / 79.8 | 42.7 / 26.8 / 69.5 | 34.2 / 41.8 / 76 | - |
| Separations at 3 mm temporal, eye 2001 (same three) | no number at this place (the intermediate bed runs from 109 to 91 and the deep from 157 to 121 um between 2 and 4 mm) | 34 / 33.9 / 67.9 | 32.7 / 27.5 / 60.2 | 27.3 / 35.8 / 63.1 | - |
| Separations at 5 mm on the temporal-superior diagonal, eye 2001, away from wide vessels (same three) | superficial to deep 70 at 5 mm temporal (Lavia 2020) | 37.9 / 25.6 / 63.5 | 29.3 / 30.8 / 60.1 | 33.8 / 29.6 / 63.4 | mesh and growth |
| Separations at 6 mm on the temporal-superior diagonal, eye 2001, away from wide vessels (same three) | intermediate to deep 30 at 6 mm temporal (Lavia 2020) | 38.1 / 23.2 / 61.2 | 28.7 / 28.7 / 57.4 | 37.1 / 27.7 / 64.8 | units |
| Separations at 7 mm on the temporal-superior diagonal, eye 2001, away from wide vessels (same three) | superficial to intermediate 36, intermediate to deep 24 at 7 mm temporal (Lavia 2020) | n/a / n/a / 57.2 | 27.4 / 20 / 47.4 | 30.9 / 28.4 / 59.2 | growth |
| Where the intermediate bed ends on the temporal-superior diagonal: eccentricity at which its length per area falls below 26 % and below 10 % of its plateau (plateau: 1.0 to 2.5 mm, same quadrant) | 26 % (device density 5 %) at 5.6 mm temporal and 6.5 mm superior, so about 6.0 on the diagonal; 10 % (2 %) from 7.9 and 8.5 mm, about 8.2 (Lavia 2020; ratios are my arithmetic) | 5.99 mm; 6.49 mm | 6.71 mm; 7.67 mm | 6.6 mm; not within the field: still 0.15 of the plateau at 7.75 mm | growth |
| Superficial bed at 4 to 4.5 mm and at 7.5 to 8 mm over its plateau (temporal-superior field) | 0.78 and 0.49 at 4 and 8 mm temporal (Lavia 2020 Table 1, ratios to 2 mm); second sample 0.64 and 0.54 | 0.58 / 0.18 | 0.61 / 0.46 | 0.79 / 0.3 | units |
| Deep bed at 4 to 4.5 mm and at 7.5 to 8 mm over its plateau | 0.96 and 0.83 (Lavia 2020); second sample 0.73 and 0.74 | 0.86 / 0.76 | 0.82 / 0.69 | 1.1 / 0.81 | mesh |

### 3b. The bed of the nerve fibre layer against the thickness of the layer (4.5 mm field at the disc, eye 57; layer thickness from the design's own model)

| Quantity | Target (source) | mesh | units | growth | Nearest |
|---|---|---|---|---|---|
| Tissue of the field by layer thickness (mm2 in the classes under 17.9 / 17.9 to 27 / 27 to 40 / 40 to 60 / 60 to 90 / 90 to 130 / over 130 um) *(no design has tissue under 27 um in this field: the threshold cannot be tested here)* | the bed begins at 17.9 um (Jia 2017) | 0 / 0 / 0.0021 / 4.1 / 7 / 3.7 / 2.5 | 0 / 0 / 0.23 / 3 / 5.6 / 3.9 / 4.5 | 0 / 0 / 0 / 1.1 / 7.6 / 5.5 / 3.1 | - |
| Bed length per area in those classes (mm/mm2) | device density rises to half of its ceiling at 48 um (Jia 2017); 13.6 to 10.4 mm-1 skeleton density on a device (Mase 2016) | n/a / n/a / n/a / 23.8 / 23.2 / 29 / 24.9 | n/a / n/a / 24.1 / 24.2 / 23.8 / 25.1 / 26.6 | n/a / n/a / n/a / 28.7 / 34 / 36.3 / 34.8 | - |
| Share of the tissue of each class with a capillary of the bed within 50 um | all of it where the layer is thicker than 17.9 um | n/a / n/a / 0.57 / 0.87 / 0.77 / 0.8 / 0.67 | n/a / n/a / 0.98 / 0.95 / 0.93 / 0.91 / 0.88 | n/a / n/a / n/a / 0.96 / 0.99 / 0.99 / 0.99 | - |
| Spacing across the fibres on circles 0.25 / 0.5 / 0.75 / 1.0 mm beyond the disc edge (circumference over the capillaries of the bed that cross, um) | 30 to 42 um in six sectors within 1 mm of the disc edge (Yu 2015) | 46.7 / 40.3 / 43.1 / 34.9 | 39.1 / 42.4 / 45.2 / 47.8 | 32.8 / 30.5 / 31 / 31.4 | growth |
| Slope of that spacing against layer thickness over six sectors (um per um), same four circles | -0.065 (Yu 2015, P 0.006) | -0.061 / -0.11 / -0.32 / -0.11 | 0.053 / 0.00073 / -0.091 / 0.026 | 0.024 / -0.16 / -0.13 / -0.11 | growth |
| Share of the bed's length that lies below the layer it is named after | 0 | 0.0042 | 0.047 | 0.096 | mesh |
| Capillaries of any bed on the nerve head (mm/mm2) | present in real slabs (no number in the tables) | 0.685 | 20.9 | 1.4 | units |

### 4. The avascular zone of the capillaries

| Quantity | Target (source) | mesh | units | growth | Nearest |
|---|---|---|---|---|---|
| Area, all vessels projected (mm2): eye 2001 ; eye 57 ; mean ± SD of 8 eyes *(8 eyes cannot test a distribution; see the many-eye row)* | 0.278 ± 0.101, median 0.270, 0.073 to 0.659 (Linderman 2018, 350 eyes) | 0.25 ; 0.366 ; 0.353 ± 0.12 | 0.27 ; 0.484 ; 0.324 ± 0.069 | 0.31 ; 0.318 ; 0.369 ± 0.069 | - |
| Acircularity of the outline followed at 2 um (and at 10 um), 8 eyes *(nearest judged at 10 um, the scale of an image)* | 1.19 ± 0.095 by hand (1.02 to 1.54); 1.13 ± 0.04 and 1.14 ± 0.05 by device | 1.29 ± 0.069 (1.22 ± 0.058) | 1.18 ± 0.041 (1.13 ± 0.033) | 1.14 ± 0.061 (1.13 ± 0.056) | units and growth |
| Axis ratio, 8 eyes | 1.19 ± 0.12, median 1.17 (Linderman 2018); 1.147 ± 0.103 (Shiihara 2018) | 1.26 ± 0.086 | 1.24 ± 0.066 | 1.25 ± 0.063 | none stands out |
| Effective diameter (um), 8 eyes | 614 to 633 (adaptive optics, SD 103 to 203) | 662 ± 115 | 640 ± 64 | 683 ± 62 | units |
| Zone of the graph over the outline that the network declares (area ratio), 8 eyes | 1 | 1.07 ± 0.063 | 0.995 ± 0.0029 | 0.996 ± 0.014 | units and growth |
| Does a capillary lie inside the declared outline: deepest point of a vessel inside it (um) and vessel length more than 3 um inside (mm), 8 eyes *(in every network the zone measured on the graph is one vessel-free face: no capillary crosses it; the ring wanders about the declared outline)* | none inside the zone | 37.4 ± 13 um; 0.975 ± 0.35 mm | 20 ± 9.9 um; 0.687 ± 0.17 mm | 20.2 ± 5.6 um; 0.957 ± 0.25 mm | - |
| Largest circle that fits the zone of each bed, superficial / intermediate / deep (um), 8 eyes | 515 / 522 / 740 (Bonnin 2024, 10 eyes, SD 184 to 240); histology and the projection-resolved group describe one ring | 533 ± 91 / 745 ± 118 / 886 ± 120 | 519 ± 51 / 623 ± 58 / 695 ± 56 | 540 ± 42 / 661 ± 46 / 764 ± 55 | units |
| The ring itself: share of its length labelled superficial; lumen (um); depth (um), 8 eyes | one layer of capillaries at the edge; inner retina 68 ± 9 um thick there, the ring assumed in its middle (Chui 2014) | 0.96 ± 0.04; 6.77 ± 0.5; 14.7 ± 2.8 | 0.95 ± 0.041; 6.3 ± 0.44; 40.8 ± 6.1 | 0.99 ± 0.013; 6.35 ± 0.63; 18.8 ± 3.7 | - |
| Many eyes, made with the design's own generator without growing the eye, measured by the judge (mesh: designed outline; units: points of the terminal ring; growth: superficial plexus about the fovea) *(nearest judged on area mean and SD, axis ratio and the IQR of the direction)* | area 0.278 ± 0.101, median 0.270, 0.073 to 0.659; acircularity 1.13 to 1.19; axis ratio 1.19 ± 0.12; long axis SD 36.5 deg, IQR 47.6 deg (Linderman 2018) | 300 eyes: area 0.28 ± 0.097, median 0.265, 0.11 to 0.58; acircularity 1.02 ± 0.0069; axis ratio 1.17 ± 0.1; long axis SD 33.9 deg, IQR 32.4 deg | 300 eyes: area 0.271 ± 0.11, median 0.253, 0.065 to 0.62; acircularity 1.13 ± 0.04; axis ratio 1.17 ± 0.098; long axis SD 37.3 deg, IQR 44 deg | 60 eyes: area 0.282 ± 0.1, median 0.272, 0.11 to 0.49; acircularity 1.13 ± 0.091; axis ratio 1.17 ± 0.11; long axis SD 39.8 deg, IQR 48.6 deg | growth |
| What each designer reports for many eyes (claims, copied from the designs; not measured here) *(the judge's row above reproduces the designed outline of 'mesh', the ring of 'units' and the plexus of 'growth'; the 208 grown eyes of 'mesh' were not repeated)* | as above | 208 grown eyes: area 0.288 ± 0.103, median 0.276, 0.10 to 0.62; acircularity 1.18 ± 0.09 on an outline at 15 um (1.27 at 3 um); axis ratio 1.20 ± 0.12; long axis SD 38.2 deg, IQR 42.9 deg. Designed outline of 4,000 eyes: area 0.282 ± 0.100 | 1,000 eyes, terminal ring: area 0.267 ± 0.103, median 0.256, 0.046 to 0.648; acircularity 1.125 ± 0.039; axis ratio 1.161 ± 0.096; long axis SD 38.6 deg, IQR 46.0 deg | 220 eyes, not grown: area 0.277 ± 0.094, median 0.266, 0.100 to 0.637; acircularity 1.13 ± 0.10; axis ratio 1.17 ± 0.10; long axis SD 36.0 deg, IQR 39.5 deg | - |

### 5. Wiring (parafoveal ring 0.5 to 1.4 mm unless said; mean ± SD of 8 eyes)

| Quantity | Target (source) | mesh | units | growth | Nearest |
|---|---|---|---|---|---|
| Vessels that leave the drawn arteries (feeding connections), per mm2 (and distinct places on the drawn vessels) | no direct count; 11 pathways per mm2 (An 2020), 9 ± 3 in and 10 ± 3 out (Cabral 2022) are thin arterioles and venules with what hangs on them | 28.5 ± 2.4 (17.3 ± 1.8) | 35.6 ± 3.6 (19.5 ± 1.9) | 22.1 ± 2.3 (22.1 ± 2.3) | - |
| Vessels that join the drawn veins (draining connections), per mm2 (and distinct places on the drawn vessels) | no direct count; 11 pathways per mm2 (An 2020), 9 ± 3 in and 10 ± 3 out (Cabral 2022) are thin arterioles and venules with what hangs on them | 20.3 ± 3.1 (12.5 ± 1.6) | 43.4 ± 3.8 (23.9 ± 1.8) | 24.2 ± 2.8 (11.1 ± 0.93) | - |
| Feeding pathways per mm2: parts of the drawn trees thinner than 20 um where they leave a vessel of 20 um or more; of these, with at least one vessel of the design attached *(nearest judged on those with something attached)* | 11.6 (An 2020: 150 arterioles of the third order in 12.9 mm2); 9 ± 3 (Cabral 2022) | 6.58 ± 0.86 (the node table, the same for all); attached 5.79 ± 0.69 | 6.58 ± 0.86 (the node table, the same for all); attached 6.58 ± 0.86 | 6.58 ± 0.86 (the node table, the same for all); attached 6.49 ± 0.8 | units and growth |
| Draining pathways per mm2: parts of the drawn trees thinner than 20 um where they leave a vessel of 20 um or more; of these, with at least one vessel of the design attached *(nearest judged on those with something attached)* | 11 (An 2020); 10 ± 3 (Cabral 2022) | 7.24 ± 0.98 (the node table, the same for all); attached 5.44 ± 1 | 7.24 ± 0.98 (the node table, the same for all); attached 7.21 ± 0.96 | 7.24 ± 0.98 (the node table, the same for all); attached 4.49 ± 0.76 | units |
| First bed that a feeding connection meets: superficial : intermediate : deep (shares of the connections; then the same as connections per mm2) | 79 : 21 : 0 (An 2020, 150 arterioles; 78 : 22 in Cabral 2022) | 0.37 : 0.63 : 0; 10.7 / 17.9 / 0 per mm2 | 0.73 : 0.27 : 0.01; 26 / 9.54 / 0.371 per mm2 | 0.76 : 0.24 : 0; 16.9 / 5.22 / 0 per mm2 | growth |
| The same per feeding pathway: reaches the superficial bed : only the intermediate bed | 79 : 21 | 0.56 : 0.44 | 0.84 : 0.16 | 0.85 : 0.15 | units |
| Does anything feed the deep bed directly: share of its blood that appears in it at nodes no vessel feeds; of the blood that vessels bring, share straight from a drawn vessel; share from the superficial bed without touching the intermediate (3 mm and 4 mm macular fields) | 0; 0; 0: the deep bed is fed only from the intermediate bed (An 2020, Cabral 2022, Bonnin 2024; disputed by Nesper 2018) | 0.25; 1.8e-17; 0.0011 | 2.7e-13; 0.00068; 0 | 4.9e-14; 1.2e-14; 0 | units and growth |
| How the blood that vessels bring reaches the deep bed: through vessels of the intermediate bed; through an arteriole that only branches at the level of that bed | from the intermediate bed (the sources do not split the two) | 0.99; 0.013 | 0.18; 0.82 | 0.24; 0.76 | - |
| The same where the intermediate bed ends (temporal-superior field, eye 2001): straight from a drawn vessel; from the superficial bed | not known (beyond the intermediate bed the deep bed must be fed from above) | 4.2e-15; 0.36 | 0.4; 0 | 0.0033; 0.013 | - |
| Collecting venules of the deep bed per mm2: places where blood of the deep bed leaves it through a vessel labelled vein of 10 um or more | 3 to 9 (3.5 in vivo: Cabral 2022; 9.1 by one reading of An 2020; 4.3 by another) | 3.37 ± 0.62 | 4.07 ± 0.62 | 3.56 ± 0.55 | units and growth |
| Their lumen (um) | 18.8 ± 4.0 (An 2020, venules of the third order); 20.5 ± 2.5 on OCT (Cabral 2022) | 16.4 ± 0.74 | 14.3 ± 1 | 16.1 ± 0.53 | mesh and growth |
| How many capillaries converge on one: vessels of the deep bed that meet at its foot; that cross a circle of 50 um about it; capillaries gathered by the venules that run to it | not measured in humans (vortices are described, not counted) | 2.94 ± 0.047; 4.7 ± 0.28; 8.44 ± 0.85 | 2.27 ± 0.093; 5.06 ± 0.23; 11.7 ± 0.93 | 7.99 ± 0.16; 9.01 ± 0.23; 15.2 ± 0.6 | - |
| Share of the blood of the deep bed that leaves it through vessels under 10 um (capillaries upward) | no number | 0.035 ± 0.025 | 0.17 ± 0.018 | 0.055 ± 0.013 | - |
| Draining pathways that carry blood of the deep bed (share of those with something attached) | 39 % (An 2020), 35 % (Cabral 2022) | 0.36 ± 0.052 | 0.47 ± 0.067 | 0.44 ± 0.074 | mesh |
| Patterns of drainage, superficial alone / with intermediate / all three / intermediate and deep / intermediate alone / deep alone / superficial and deep (% of the pathways of 8 eyes pooled, by the bed the arriving blood ran through last) *(a pathway counts for a bed if at least 5 % of the blood that arrives ran through that bed last; the sources count which beds' vessels join the venule, so the two are not the same thing)* | 34 / 19 / 18 / 16 / 8 / 4 / 2 (An 2020); 32 / 30 / 13 / 21 / 3 / 1 / 0 (Cabral 2022) | 38 / 18 / 5.1 / 9 / 7.7 / 15 / 7.3 | 30 / 20 / 23 / 15 / 2.9 / 1.9 / 6.8 | 28 / 25 / 31 / 9.4 / 3.1 / 2.1 / 1 | growth |
| Dead ends, 8 eyes: blind ends of vessels of the design (sum over the eyes); vessel length in parts of the network not joined to both an artery and a vein (mm, sum); share of the end nodes of drawn vessels at which nothing is attached (mean ± SD); nodes of the table that no vessel uses (mean) *(the blind end of 'growth' is in eye 3, its island in eye 5; a vessel can hang on a twig before its end node, see the next row)* | 0; 0; 0; 0 | 0; 0; 0.36 ± 0.041; 0 | 0; 0; 0.011 ± 0.011; 675 | 1; 0.69; 0.31 ± 0.025; 0 | units |
| End twigs of the drawn trees (from the last branch point to the tip) on which nothing hangs anywhere: share of the arterial twigs, of the venous twigs (3 mm of eye 2001 ; 3 mm of eye 57 ; 6 mm of eye 2001) *(every bare twig but two carries the flow that the network gives it)* | 0: a venule that collects nothing and an arteriole that feeds nothing do not exist | arteries 0.092 ; 0.075 ; 0.067; veins 0.2 ; 0.38 ; 0.15 | arteries 0 ; 0 ; 0; veins 0.013 ; 0 ; 0.005 | arteries 0 ; 0.015 ; 0; veins 0.29 ; 0.4 ; 0.29 | units |
| Junctions of the design's vessels per mm2 of field; share of them at which four or more vessels meet | not measured (capillary junctions are drawn as three-way in the sources) | 839 ± 71; 0.068 ± 0.0066 | 458 ± 37; 0.52 ± 0.011 | 875 ± 160; 0.19 ± 0.027 | mesh (fewest four-way junctions) |
| Capillary between two junctions: length (um); length over chord | 230 ± 128 um, 1.31 ± 0.40 (Neriyanuri 2023, 46 segments chosen for tracking: an upper guide); 35 to 50 um if every projected loop is closed by junctions | 61.2 ± 3.5; 1.09 ± 0.0033 | 99.7 ± 3.8; 1.12 ± 0.0038 | 64.3 ± 7.5; 1.06 ± 0.018 | units |
| Way of the blood from the last vessel wider than 8 um to a capillary within 0.75 mm of the fovea (um, mean by mixing along the flow); junctions passed | 447 um (178 to 817); 6 (1 to 9) (Neriyanuri 2023, 31 and 35 vessels of 3 subjects) | 143 ± 34; 1.72 ± 0.4 | 212 ± 64; 2.63 ± 0.72 | 244 ± 54; 3.6 ± 0.78 | growth |

### 6. The capillary-free zone (superficial bed; fields outside 0.7 mm of the fovea; um from the wall)

| Quantity | Target (source) | mesh | units | growth | Nearest |
|---|---|---|---|---|---|
| Beside arteries of 15-20 / 20-30 / 30-45 / 45-70 / 70 um and more: distance from the wall at which the superficial capillary length per area reaches half of its plateau (eye 2001, 6 mm field) | about 30 to 50 a side (histology, Balaratnasingam 2018); 36 to 39 (Tang 2021, by area); the same beside arteries of 60 to 130 um; 'not as pronounced' beside arterioles | 15 / 35 / 45 / 55 / 70 | 25 / 40 / 40 / 40 / 40 | 0 / 5 / 5 / 5 / 0 | units |
| Same vessels: median distance from the wall to the nearest superficial capillary, sampled every piece along the vessel on both sides (eye 2001, 6 mm field) | 50 to 59 lumen to nearest loop (AOSLO, 3 subjects); 67 ± 25 from flow edge to capillary centre (Arthur 2019) | 40.1 / 56.9 / 71 / 80 / 88 | 47.6 / 58.5 / 62.7 / 61.2 / 64.4 | 22.1 / 33.5 / 30.9 / 29.4 / 26.1 | units |
| Beside arteries of 15-20 / 20-30 / 30-45 / 45-70 / 70 um and more: distance from the wall at which the superficial capillary length per area reaches half of its plateau (eye 57, 3 mm field) | about 30 to 50 a side (histology, Balaratnasingam 2018); 36 to 39 (Tang 2021, by area); the same beside arteries of 60 to 130 um; 'not as pronounced' beside arterioles | 10 / 25 / n/a / n/a / n/a | 30 / 35 / n/a / n/a / n/a | 5 / 20 / n/a / n/a / n/a | - |
| Same vessels: median distance from the wall to the nearest superficial capillary, sampled every piece along the vessel on both sides (eye 57, 3 mm field) | 50 to 59 lumen to nearest loop (AOSLO, 3 subjects); 67 ± 25 from flow edge to capillary centre (Arthur 2019) | 25.1 / 40.8 / 57.8 / n/a / n/a | 51.8 / 58 / 60.1 / n/a / n/a | 26.1 / 36.1 / 41.8 / n/a / n/a | - |
| Beside arteries of 15-20 / 20-30 / 30-45 / 45-70 / 70 um and more: distance from the wall at which the superficial capillary length per area reaches half of its plateau (eye 57, disc field) | about 30 to 50 a side (histology, Balaratnasingam 2018); 36 to 39 (Tang 2021, by area); the same beside arteries of 60 to 130 um; 'not as pronounced' beside arterioles | 10 / 30 / 35 / 65 / 50 | 40 / 50 / 55 / 35 / 25 | 0 / 10 / 10 / 10 / 0 | units |
| Same vessels: median distance from the wall to the nearest superficial capillary, sampled every piece along the vessel on both sides (eye 57, disc field) | 50 to 59 lumen to nearest loop (AOSLO, 3 subjects); 67 ± 25 from flow edge to capillary centre (Arthur 2019) | 70.3 / 89.4 / 69.4 / 98.2 / 115 | 69.9 / 71.4 / 75.7 / 62.2 / 55.4 | 32.7 / 44.7 / 39.1 / 41 / 32.5 | units |
| Five eyes together (2001, 57, 1, 2, 3): distance from the wall to half of the plateau beside arteries of 15-20 / 20-30 / 30-45 / 45-70 um, mean ± SD of the eyes that have such arteries *(nearest judged on arteries of 20 um and more)* | about 30 to 50; 36 to 39 | 12 ± 2.7 (n 5) / 26 ± 7.4 (n 5) / 35 ± 9.1 (n 4) / 55 ± 0 (n 1) | 25 ± 6.1 (n 5) / 37 ± 4.5 (n 5) / 43.8 ± 4.8 (n 4) / 40 ± 0 (n 1) | 2 ± 2.7 (n 5) / 17 ± 9.7 (n 5) / 21.2 ± 15 (n 4) / 5 ± 0 (n 1) | units |
| Five eyes together: mean distance from the wall to the nearest superficial capillary, sampled along the vessel on both sides, same classes; in brackets the SD over the sample points *(nearest judged on arteries of 20 um and more)* | 67.2, SD 25.3 over sample points, from the flow edge to the capillary centre on OCTA (Arthur 2019); 50 to 59 from lumen to nearest loop (AOSLO, 3 subjects) | 46.2 ± 11 (48.5) / 63.7 ± 13 (52.4) / 71.1 ± 12 (47.4) / 99.7 ± 2 (54.6) | 60.9 ± 2.5 (48.6) / 72.6 ± 5.6 (48.2) / 77.2 ± 7.4 (47.1) / 76.2 ± 1.2 (50.2) | 34.6 ± 5.2 (41.6) / 48 ± 7.5 (45.4) / 50.2 ± 13 (44.8) / 51.1 ± 16 (48.3) | growth |
| Five eyes together: width of the zone by what is missing, the capillary length that lacks below the plateau out to 90 um, as a width a side, same classes *(nearest judged on arteries of 20 um and more)* | 36 to 39 a side from zone area over artery area (Tang 2021, 35 eyes), the same beside wider and narrower arteries | 9.89 ± 2.9 / 19.2 ± 3.9 / 25.2 ± 4.6 / 33.9 ± 0 | 15.3 ± 5.6 / 25.3 ± 3.3 / 30.1 ± 2.3 / 27.9 ± 0 | 4 ± 2.4 / 10.6 ± 7.2 / 13.7 ± 9 / 5.49 ± 0 | units |
| Five eyes together: how empty the zone is, superficial capillary length per area within 20 um of the wall over the plateau, same classes *(nearest judged on arteries of 20 um and more)* | a zone free of capillaries: near 0 beside arteries; 'not as pronounced' beside arterioles | 0.47 ± 0.093 / 0.15 ± 0.081 / 0.06 ± 0.024 / 0.038 ± 0 | 0.2 ± 0.065 / 0.039 ± 0.02 / 0.024 ± 0.014 / 0.037 ± 0 | 0.69 ± 0.13 / 0.38 ± 0.19 / 0.32 ± 0.2 / 0.63 ± 0 | units |
| Five eyes together: distance to half of the plateau beside veins of 15-20 / 20-30 / 30-45 / 45-70 um | none prominent (histology) | 0 ± 0 / 0 ± 0 / 0 ± 0 / 12.5 ± 3.5 | 0 ± 0 / 0 ± 0 / 0 ± 0 / 10 ± 14 | 0 ± 0 / 0 ± 0 / 0 ± 0 / 0 ± 0 | growth |
| Beside veins of 12-15 / 20-30 / 30-45 / 45-70 / 70 um and more (eye 2001): distance to half of the plateau; in brackets the median distance to the nearest capillary | none prominent (histology); 42.7 ± 14.4 by the measure of Arthur 2019 | 0 (11.7) / 0 (2.78) / 0 (6.45) / 10 (29) / 15 (29.4) | 0 (26) / 0 (23.5) / 0 (26.6) / 20 (40.4) / 10 (40.2) | 0 (19) / 0 (10.5) / 0 (0.3) / 0 (-7.78) / 0 (-40.8) | growth |
| Intermediate and deep beds under arteries of 30-45 um and of 45-70 um: their length per area under the vessel and within 15 um of it over their plateau (eye 2001) | present under arteries in all cases (Balaratnasingam 2018): about 1 | intermediate 1.1, deep 1; intermediate 0.89, deep 1 | intermediate 1.1, deep 1; intermediate 1.1, deep 1.3 | intermediate 1.2, deep 1; intermediate 1.2, deep 0.97 | mesh |

### 7. Flow (all three designs solve it; capillaries by calibre, one value per vessel between junctions; mean ± SD of 8 eyes)

| Quantity | Target (source) | mesh | units | growth | Nearest |
|---|---|---|---|---|---|
| Conservation inside the beds: share of the nodes off the drawn vessels out of balance by more than 1 %; share of the blood of the beds that appears at such nodes; such places per mm2 | 0; 0; 0 | 0.0019; 0.35 ± 0.032; 18.2 ± 3.1 | 0; 7.9e-14 ± 1.5e-13; 0 ± 0 | 0; 1.2e-13 ± 1.4e-14; 0 ± 0 | units and growth |
| Conservation where the beds meet the trees: share of the nodes at which a vessel leaves a drawn vessel that are out of balance by more than 1 %; the same for nodes of drawn vessels with nothing attached | 0; 0 (the node table itself loses flow to the tissue along its vessels) | 0.062 ± 0.014; 0.089 ± 0.012 | 0.078 ± 0.029; 0.0081 ± 0.00086 | 0.5 ± 0.085; 0.14 ± 0.027 | units |
| Flow per capillary within 0.75 mm of the fovea, mean (median), pL/s; in the whole field, mean | 19.9 (Ding 2026, 238 segments within 2.5 deg; red-cell speed times the area of the cell column) | 22.2 ± 3.1 (12.1 ± 2.1); 18.5 ± 0.8 | 19 ± 2 (11.5 ± 1.8); 17.1 ± 1.1 | 11.3 ± 3.1 (5.68 ± 2); 11.1 ± 0.82 | units |
| Speed within 0.75 mm of the fovea: mean over the lumen; of the red cells if they fill the lumen less a cell-free layer of 0.9 um (mm/s) | red cells 1.18 to 1.49 (four adaptive-optics studies); over a lumen of 6.5 um that is about 0.6 to 0.75 | 0.536 ± 0.095; 0.986 ± 0.2 | 0.488 ± 0.057; 0.926 ± 0.13 | 0.287 ± 0.051; 0.542 ± 0.086 | mesh |
| Spread of speed over a network, SD over mean: within 0.75 mm; whole field | 0.50 ± 0.056 (Bedggood and Metha 2012) | 1.14 ± 0.089; 1.18 ± 0.041 | 0.87 ± 0.038; 0.916 ± 0.027 | 1.16 ± 0.15; 1.06 ± 0.024 | units |
| Capillaries nearly without flow: share of capillary length with a red-cell speed under 0.05 mm/s; with a mean speed under 0.1 mm/s | about 2 % of capillary-like tubes pass no red cell (Ding 2026, a lower bound) | 0.081 ± 0.011; 0.26 ± 0.022 | 0.027 ± 0.0066; 0.18 ± 0.028 | 0.089 ± 0.0097; 0.33 ± 0.016 | units |
| Speed in the deep bed over that in the superficial and intermediate beds: mean over vessels between junctions (capillaries by calibre); in brackets by length with capillaries by label, by calibre under 10 um, under 8 um | about 0.7 in each of 4 subjects (Hwang 2023) | 0.94 ± 0.1 (0.95, 0.92, 0.89) | 0.79 ± 0.044 (0.87, 0.89, 0.88) | 0.96 ± 0.056 (1.00, 1.03, 1.01) | units |
| Pressure drop over the beds, from where blood leaves the drawn arteries to where it joins the drawn veins, flow-weighted (mmHg); the two pressures; share of capillary nodes that carry a pressure | no measurement in man; of the order of 5 to 15 (the research note) | 26.5 ± 5.9; 51 and 24.5; 1 | 20.5 ± 4.9; 24.9 and 4.46; 0.17 | 27 ± 3.5; 51.5 and 24.5; 1 | units |
| Direction, arteries to veins: share of vessels that run against the pressures of their own nodes; share of the connections on arteries that take blood out of the beds; share of the connections on veins that give blood to the beds; share of the blood of the beds that comes from a drawn vein | 0; 0; 0; 0 | 0; 0.02 ± 0.0078; 0.0089 ± 0.0058; 5.6e-18 | 0; 0.044 ± 0.015; 0.038 ± 0.013; 0.00045 | 6.5e-07; 0 ± 0; 0.016 ± 0.017; 0.0056 | none stands out |
| Flows given to the drawn vessels: share of the length of drawn veins on which blood runs toward the disc (eye 2001 ; eye 57); arteries away from it | 1; 1 | veins 0.886 ; 0.843; arteries 1 ; 1 | veins 0.996 ; 1; arteries 0.995 ; 0.997 | veins 1 ; 1; arteries 1 ; 1 | units and growth |
| Closed circuits of flow when the flows of the drawn vessels are taken with those of the beds (eye 2001, 3 mm): number; vessel length on them (mm) | 0 | 2; 1.06 | 0; 0 | 0; 0 | units and growth |
| Division of flow where one capillary feeds two, larger over smaller: median; mean of those under 20 *(nearest judged on the median)* | mean 2.13 ± 1.13, range 1.06 to 5.55 (Ding 2025, 32 junctions) | 2.96 ± 0.054; 4.16 ± 0.043 | 2.8 ± 0.085; 3.99 ± 0.062 | 2.63 ± 0.037; 3.87 ± 0.042 | growth |
| Speed in the drawn arterioles of 20 to 40 um, median (mm/s; eye 2001 ; eye 57) *(calibres and tree flows come from the node table; the scale of flow is the design's)* | 8.9 in one arteriole of 28 um (Zhong 2008) | 1.3 ; 1.85 | 2.05 ; 2.88 | 1.64 ; 1.72 | units |
| Blood that leaves the drawn arteries into the beds; that joins the drawn veins (uL/min per mm2 of field) | no measurement (33 to 49 uL/min for the whole retina) | 0.105 ± 0.0066; 0.162 ± 0.014 | 0.212 ± 0.035; 0.21 ± 0.032 | 0.155 ± 0.013; 0.156 ± 0.013 | - |

### 8. The trees in the 3 x 3 mm field at the fovea

| Quantity | Target (source) | mesh | units | growth | Nearest |
|---|---|---|---|---|---|
| Node table, 8 eyes (the same in all three designs): crossings of an artery and a vein in projection, all; thinner vessel of 12 um or more; 15 um or more; 20 um or more | 17.2 ± 8.4 marked per image, median 16, 4 to 37 (ROSE-O, 39 images) | 79.9 ± 7.6 (68 to 91); 47.2 ± 8.7 (30 to 56); 23.6 ± 5.4 (15 to 30); 6.62 ± 3.7 (4 to 15) | 79.9 ± 7.6 (68 to 91); 47.2 ± 8.7 (30 to 56); 23.6 ± 5.4 (15 to 30); 6.62 ± 3.7 (4 to 15) | 79.9 ± 7.6 (68 to 91); 47.2 ± 8.7 (30 to 56); 23.6 ± 5.4 (15 to 30); 6.62 ± 3.7 (4 to 15) | equal (inherited) |
| With the design's own arterioles and venules (every vessel labelled artery or vein): crossings in all / thinner vessel of 10 / 12 / 15 um or more; eye 2001 then eye 57 *(nearest judged at 12 um, about the thinnest vessel a 3 mm scan shows as a vessel; node table of these two eyes: 72 / 72 / 56 / 30 and 68 / 59 / 30 / 15)* | 17.2 ± 8.4 | 201 / 87 / 58 / 30; 241 / 72 / 32 / 15 | 331 / 141 / 85 / 39; 399 / 145 / 76 / 27 | 320 / 135 / 61 / 30; 168 / 83 / 30 / 15 | mesh |
| Node table, 8 eyes: bifurcations, all; widest branch of 15 um or more; 20 um or more; every branch of 15 um or more | 80.5 ± 18.5 marked per image (ROSE-O; nine in ten marks on a vessel drawn 3 pixels wide or more, six in ten with a branch drawn 1 or 2 pixels wide) | 98.9 ± 7.4 (84 to 109); 98.9 ± 7.4 (84 to 109); 87.8 ± 8.8 (71 to 98); 40.4 ± 10 (22 to 54) | 98.9 ± 7.4 (84 to 109); 98.9 ± 7.4 (84 to 109); 87.8 ± 8.8 (71 to 98); 40.4 ± 10 (22 to 54) | 98.9 ± 7.4 (84 to 109); 98.9 ± 7.4 (84 to 109); 87.8 ± 8.8 (71 to 98); 40.4 ± 10 (22 to 54) | equal (inherited) |
| With the design's own arterioles and venules: nodes where three or more vessels labelled artery or vein meet, widest of 20 um or more / and every branch of 10 um or more / widest of 15 um or more and every branch of 10 um or more; eye 2001 then eye 57 *(nearest judged on the middle number; node table of these eyes: 98 / 98 / 102 and 71 / 63 / 69)* | 80.5 ± 18.5 | 154 / 114 / 154; 102 / 69 / 94 | 114 / 109 / 196; 74 / 66 / 182 | 195 / 186 / 275; 151 / 138 / 202 | mesh and units |
| Node table, 8 eyes: arterioles and venules that cross a circle of 1.2 mm about the fovea, all; of 15 um or more; of 20 um or more | about 9 pairs (Yu 2010, histology); about 7 pairs per 3 x 3 mm scan (Bonnin 2015) | arteries 25.4 ± 3.3 (21 to 30), veins 22.9 ± 3.4 (18 to 29); 15.6 ± 2.3 (12 to 20), 13.5 ± 2.5 (9 to 16); 9.75 ± 1.2 (8 to 11), 8.88 ± 1.4 (6 to 11) | arteries 25.4 ± 3.3 (21 to 30), veins 22.9 ± 3.4 (18 to 29); 15.6 ± 2.3 (12 to 20), 13.5 ± 2.5 (9 to 16); 9.75 ± 1.2 (8 to 11), 8.88 ± 1.4 (6 to 11) | arteries 25.4 ± 3.3 (21 to 30), veins 22.9 ± 3.4 (18 to 29); 15.6 ± 2.3 (12 to 20), 13.5 ± 2.5 (9 to 16); 9.75 ± 1.2 (8 to 11), 8.88 ± 1.4 (6 to 11) | equal (inherited) |
| Node table, 8 eyes: the same for a circle of 0.6 mm, all; of 15 um or more | no count at this radius (about 2.9 arterioles feed the terminal ring: Yu 2010) | arteries 5.88 ± 2.8 (1 to 10), veins 6.75 ± 2.9 (2 to 10); 2.38 ± 2.7 (0 to 8), 2.38 ± 1.4 (0 to 4) | arteries 5.88 ± 2.8 (1 to 10), veins 6.75 ± 2.9 (2 to 10); 2.38 ± 2.7 (0 to 8), 2.38 ± 1.4 (0 to 4) | arteries 5.88 ± 2.8 (1 to 10), veins 6.75 ± 2.9 (2 to 10); 2.38 ± 2.7 (0 to 8), 2.38 ± 1.4 (0 to 4) | equal (inherited) |
| With the design's own vessels: vessels of 10 um or more of any label that cross the circle of 1.2 mm (and of 0.6 mm), connecting vessels left out; eye 2001 then eye 57 *(node table of these eyes: 41 (16) and 43 (11))* | about 18 (9 pairs) at 1.2 mm | 52 (23); 46 (13) | 59 (28); 52 (26) | 61 (26); 52 (23) | mesh |
| Where a drawn artery and a drawn vein cross: pairs whose lumens run through each other in space, of all pairs (3 mm field of eye 2001; 6 mm field) | 0 (the lumen stays round at a crossing: Tomita 2023) | 26 of 76; 104 of 228 | 0 of 76; 0 of 228 | 16 of 76; 33 of 228 | units |
| Artery on top at a crossing (share of pairs; 6 mm field of eye 2001, temporal of the disc; disc field of eye 57) | 74 % temporal, 60 % nasal, about 70 % of all (Feist 1992) | 0.78 / 0.72 | 0.73 / 0.64 | 0.76 / 0.69 | growth |

### 9. Two networks of one eye where their fields overlap (3 mm against 6 mm at the fovea, eye 2001; in brackets 3 mm against 4 mm, eye 57)

| Quantity | Target (source) | mesh | units | growth | Nearest |
|---|---|---|---|---|---|
| Share of the vessel length of the 3 mm network that has the same piece in the larger one (both ends within 1 nm, depth included); pieces of the 3 mm network without one | 1 (the same capillaries) | 1 (1); 0 of 77772 | 0.9997 (0.9998); 18 of 76645 | 1 (1); 0 of 42589 | mesh and growth (every piece); units misses 15 to 18 pieces |
| Of these, share with the same lumen to 1e-9; within 1 %; more than 10 % off | 1; 1; 0 | 1 (1); 1 (1); 0 (0) | 0.6572 (0.6402); 0.912 (0.8929); 0.007247 (0.01418) | 0.9993 (0.9999); 0.9996 (0.9999); 0.0003534 (8.781e-05) | mesh and growth |
| Flow of the same vessel in the two networks: median relative difference; share of length more than 10 % off; share running the other way | 0; 0; 0 (not required of a design, but labels of flow should not depend on the field) | 0.02043 (0.0229); 0.2119 (0.2243); 0.01631 (0.01665) | 0.006061 (0.008215); 0.1027 (0.1215); 0.007026 (0.009984) | 3.027e-06 (1.141e-06); 0.0008267 (0.0004283); 0.0001993 (0) | growth |
| Share with the same label of kind (artery, vein, capillary) | 1 | 1 (1) | 0.9991 (0.9993) | 1 (1) | none stands out |

### 10. Lumens in space (not asked for, measured because depth is the new thing)

| Quantity | Target (source) | mesh | units | growth | Nearest |
|---|---|---|---|---|---|
| Vessels of the design that run inside the lumen of a drawn vessel, the stretch where one leaves a drawn vessel not counted (6 mm field at the fovea, eye 2001): length (mm); per mm of drawn vessel of 40 um or more; deepest inside (um) | 0 | 34.4; 0.67; 53.2 | 29; 0.54; 62.3 | 56.5; 1.1; 79.1 | units |
| Drawn vessels whose wall reaches below the inner retina of the design's layer model: share of drawn length; deepest (um below the outer plexiform layer); least cover of a lumen under the inner limiting membrane (um) (6 mm field at the fovea, eye 2001) | 0 (large vessels lie in the superficial layers: An 2020) | 0.00038; 50; 6 | 0.0015; 68.7; 3.31 | 0.011; 74.6; 3.12 | none stands out |
| Vessels of the design that run inside the lumen of a drawn vessel, the stretch where one leaves a drawn vessel not counted (temporal-superior field, eye 2001): length (mm); per mm of drawn vessel of 40 um or more; deepest inside (um) | 0 | 15.2; 0.83; 49.1 | 25.5; 1.9; 53.5 | 10.2; 0.6; 52.8 | growth |
| Drawn vessels whose wall reaches below the inner retina of the design's layer model: share of drawn length; deepest (um below the outer plexiform layer); least cover of a lumen under the inner limiting membrane (um) (temporal-superior field, eye 2001) | 0 (large vessels lie in the superficial layers: An 2020) | 0.06; 97.7; 6 | 0.18; 121; 1.08 | 0.091; 124; 3.01 | mesh |
| Vessels of the design that run inside the lumen of a drawn vessel, the stretch where one leaves a drawn vessel not counted (disc field, eye 57): length (mm); per mm of drawn vessel of 40 um or more; deepest inside (um) | 0 | 34.7; 0.71; 68.6 | 11.2; 0.16; 60.4 | 46.1; 0.95; 66.5 | units |
| Drawn vessels whose wall reaches below the inner retina of the design's layer model: share of drawn length; deepest (um below the outer plexiform layer); least cover of a lumen under the inner limiting membrane (um) (disc field, eye 57) | 0 (large vessels lie in the superficial layers: An 2020) | 0.0086; 69.4; 10.7 | 0.0022; 7.53; 6 | 0.0024; 36.8; 3.02 | none stands out |

## What each design gets wrong that its designer did not say

Faults that the designers name themselves (uneven flow, short capillaries between junctions,
lumen share below Chan's, the counts inherited from the node table, and others) are in the table
and are not repeated here. "8 eyes" are eyes 2001, 57 and 1 to 6.

### mesh

1. **A third of the blood of its beds appears at nodes that no vessel feeds.** 35 ± 3 % of the
   blood that enters the beds (8 eyes) comes out of 18 ± 3 nodes per mm2 that lie off the drawn
   vessels, on vessels of role 'a1' inside the superficial, intermediate and deep meshes; a
   quarter of the blood of the deep bed appears in the deep bed itself. In the 3 mm field of eye
   2001: 144 such nodes, 8,016 pL/s, none with a net inflow (found by the judge's code and again
   by a second reading of the designer's files with pandas). Cause, read in `build.py`: every
   node along a feeding vessel is taken as a "port", and the demand of a tissue site whose own
   arteriole has no port is injected at the nearest of them in projection, in whatever bed it
   lies. Consequences: the drawn arteries give the beds 0.105 uL/min per mm2 and the veins take
   0.162; every feeding vessel carries too little; "the deep bed is fed from the intermediate
   bed" holds for three quarters of its blood. The network's description reports a "largest
   residual over inflow" of 1.9e-13 and the design lists "inflow equals outflow" as an
   invariant: both are true of the sum, not of the nodes.
2. **Blood runs away from the disc on 11 to 16 % of the length of the drawn veins** (3 mm
   fields), and with the flows of the drawn vessels each 3 mm field has two closed circuits of
   flow (1.06 mm of vessel, up to 640 pL/s).
3. **Drawn arteries and veins run through each other** at 26 of 76 crossing pairs in the 3 mm
   field of eye 2001, 104 of 228 in the 6 mm field, 13 of 27 in the temporal-superior field and
   36 of 125 in the disc field (lumens overlapping by up to 26 to 110 um). The designer names
   "crossing order per 0.2 mm cell" as a weakness, not that a third to a half of the crossings
   are not resolved in depth.
4. **Capillaries inside wide vessels.** 34 mm of capillary of all four beds lie inside the
   lumens of drawn vessels in the 6 mm field (0.67 mm per mm of drawn vessel of 40 um or more,
   up to 53 um inside), 15 mm in the temporal-superior field, 35 mm in the disc field. The
   designer says the bulge of the inner limiting membrane is not modelled, not that the beds
   pass through the large vessels.
5. **Venous end twigs that collect nothing**: 20 % and 38 % of them in the two 3 mm fields, 15 %
   in the 6 mm field (arterial: 7 to 9 %); a quarter of the thin venous parts of the trees
   have nothing attached (5.4 of 7.2 per mm2 are attached; feeding 5.8 of 6.6). The designer
   gives pathways "with at least one port", which says the same of pathways only.
6. **The superficial bed is too sparse far out**: 0.31 to 0.47 of its plateau from 5.5 to 7.5 mm
   and 0.18 at 7.5 to 8 mm on the temporal-superior diagonal, where the device ratio is 0.49 to
   0.54 at 8 mm. The designer mentions a slip in this decline that was corrected.
7. **The outline it declares is not the zone of its graph**: the vessel-free face is 7 ± 6 %
   larger, and vessels lie up to 37 ± 13 um inside the declared outline.

### units

1. **Half of the junctions of its beds join four or more vessels** (52 %; 'mesh' 7 %, 'growth'
   19 %): two families of trees are laid over the same points. The design says how a bed is
   made, not that most of its junctions are crossings with a node in them. Real capillary
   junctions are three-way.
2. **Labels and depth disagree for the bed of the nerve fibre layer.** 14 ± 2 % of the capillary
   length in the slab of the ganglion cell layer at 2 mm nasal is labelled nerve fibre layer,
   and 5 % of that bed lies below its layer in the disc field. By label the superficial bed
   therefore has 21.6 mm/mm2 (target 26.9), by depth 25.3. A slab cut by label and a slab cut by
   depth are different pictures.
3. **Pressure is given at a sixth of the capillary nodes only** (15 to 19 %; the others are empty),
   and is relative to its drains (blood joins the veins at 2 to 7 mmHg), so "arterial side" cannot be
   read from the network as its design says.
4. **Blood runs the wrong way at a few per cent of its connections**: 4.4 ± 1.5 % of the
   connections on drawn arteries take blood out of the beds, 3.8 ± 1.3 % of those on drawn
   veins give blood to them.
5. **It adds the most vessels to counts that are already too high**: with its own arterioles
   and venules a 3 mm field has 85 and 76 crossings of an artery and a vein between vessels of
   12 um or more (node table 56 and 30) and 59 and 52 vessels of 10 um or more across the
   1.2 mm circle (node table 41 and 43). The designer names the engine's 25 and 20 as the first
   thing that gives the slabs away, not that the design adds a third to them.
6. **Far out, drawn vessels leave the inner retina of its layer model**: 18 % of the drawn length
   in the temporal-superior field has its wall below the outer plexiform layer (up to 121 um
   below), and 25 mm of capillary lie inside drawn lumens there (1.9 mm per mm of wide vessel,
   the most of the three). The designer reports "8 % of crossings".
7. **Capillaries of the nerve fibre layer are spaced 39 to 48 um** across the fibres within 1 mm
   of the disc edge by the judge's count (measured 30 to 42), not 30.5 to 38.1.
8. The node table of a network holds 390 to 960 nodes that no vessel uses.

### growth

1. **Drawn arteries and veins run through each other** at 16 of 76 crossing pairs in the 3 mm
   field of eye 2001, 33 of 228 in the 6 mm field and 45 of 125 in the disc field (by up to 26
   to 128 um); none of 27 in the temporal-superior field. The design says the lower vessel dips
   under the upper one over three vessel widths; the delivered vessels are straight between
   the nodes of the node table and the dip is not in them.
2. **Capillaries do not pass under wide vessels, they pass through them.** 56 mm of capillary
   lie inside drawn lumens in the 6 mm field (1.07 mm per mm of drawn vessel of 40 um or more,
   up to 79 um inside), 46 mm in the disc field: mostly the bed of the nerve fibre layer
   (27 and 29 mm) and the superficial bed (24 and 15 mm), which the lowering under wide vessels
   does not move.
3. **Its capillary-free zone is not free.** Beside arteries of 20 um and more the superficial
   capillary length within 20 um of the wall is 32 to 63 % of the plateau (5 eyes), the zone is 5
   to 14 um wide by what is missing (measured 36 to 39), and the density reaches half of the
   plateau 5 to 21 um from the wall. The mean distance to the nearest capillary, the number the
   designer gives, is 48 to 51 um and does agree.
4. **A third of the venous end twigs collect nothing** (29, 40 and 29 % in the three macular
   fields of the two delivered eyes); 38 % of the thin venous parts of the trees have nothing
   attached (4.5 of 7.2 per mm2). All of these twigs carry the flow of the node table.
5. **No rise of density at the foveal edge.** The first 200 um outside the ring hold 0.99 of the
   plateau of the superficial and intermediate beds (measured 0.78); from the edge to 500 um
   the three beds hold 61 mm/mm2 (38 measured at one focus; 'mesh' 38, 'units' 55).
6. **Its own further eyes break its invariants**: eye 3 has a blind end in the superficial bed,
   eye 5 an island of 0.69 mm of vessel joined to neither an artery nor a vein; the 3 mm field
   of eye 2001 has 11 pieces with a flow of exactly zero.
7. **It doubles the bifurcations a grader could see**: nodes where three vessels labelled artery
   or vein of 10 um or more meet, the widest of 20 um or more: 186 and 138 in the two 3 mm
   fields (node table 98 and 63; 80.5 ± 18.5 are marked on real images).
8. **Blood enters beds from veins**: 1.6 ± 1.7 % of the connections on drawn veins give blood
   to the beds, and 1.8 % of the inflow of the deep bed arrives through vessels labelled venule.
9. **Part of the bed of the nerve fibre layer lies below that layer**: 10 % of its length in the
   disc field (relative depth up to 1.24 of the layer).
10. Speed in the deep bed is the same as in the two beds above (0.96 to 1.03 by four ways of
   counting), not 0.81.

### All three

- **The bed of the nerve fibre layer is not a mesh.** A seventh of a 1 mm window at 2 mm nasal
  lies inside enclosed loops of that bed (13 to 16 %), against 61 to 76 % for the other beds.
  'units' says so; 'growth' reports a loop area that meets the target, which is true of the
  few loops it has (31 per mm2).
- **Speed in drawn arterioles** of 20 to 40 um is 1.3 to 2.9 mm/s against 8.9 mm/s measured in
  one arteriole of 28 um. Only 'mesh' says so.
- **Capillaries inside drawn lumens**, as above; and far out (temporal-superior field) 6 %
  ('mesh'), 18 % ('units') and 9 % ('growth') of the drawn vessel length reaches below the inner
  retina of the design's own layer model.
- **The labels of kind follow the role of a vessel, not its calibre**: vessels labelled artery or
  vein under 8 um and vessels labelled capillary of 10 to 14 um occur in all three.

## Claims of the designers that the judge could not reproduce

Most claims were reproduced: of the designers' rows that can be measured on a network, the
judge's numbers agree with about four in five within the spread between eyes (examples at the
end). Those that did not come out:

### mesh

1. *"Arterial supply of the deep bed from the intermediate bed: 97 to 100 % in macular fields."*
   True of the blood that vessels bring (99 %). A quarter of the blood of the deep bed (8 eyes)
   is injected into the deep bed itself.
2. *"Inflow equals outflow"* (invariant) and *"largest residual over inflow 1.9e-13"*. At 0.2 %
   of the nodes off the drawn vessels (18 per mm2) more blood leaves than arrives; these nodes
   bring in 35 % of the flow of the beds.
3. *"Feeding pathways 8.3 to 15.3 per mm2, draining 8.3 to 12.7 (5.4 to 11.0 and 6.4 to 8.9
   with a port)."* On the networks, the parts of the drawn trees thinner than 20 um that leave
   a vessel of 20 um or more number 6.6 ± 0.9 (feeding) and 7.2 ± 1.0 per mm2 (draining) in the
   parafoveal ring of 8 eyes, 5.8 and 5.4 with something attached. The designer's count includes
   channels of the growth state that are not drawn; it cannot be checked on a network.
4. *"Speed in the deep bed over superficial and intermediate: 0.69 to 0.87."* 0.94 ± 0.10 over 8
   eyes (0.89 to 0.95 by three other ways of counting); 0.90 and 0.84 in the designer's two fields.
5. *"Radial bed ... everywhere above 40 um"* of nerve fibre layer. In the disc field 67 to 87 %
   of the tissue with a layer above 40 um has a capillary of that bed within 50 um.
6. *Zone statistics of 208 grown eyes* were not repeated (growing 208 eyes was beyond this
   run). The designed outline was: 300 eyes give 0.280 ± 0.097 mm2 as claimed (0.282 ± 0.100),
   but an IQR of the long axis of 32 deg where the designer reports 43 deg for the grown eyes.

### units

1. *"Capillaries of the nerve fibre layer: spacing 30.5 to 38.1 um in six sectors."* The judge
   counts the capillaries of that bed that cross circles 0.25 to 1.0 mm beyond the disc edge:
   39, 42, 45 and 48 um in the mean, sectors 34 to 60 um.
2. *"Blood flow of one capillary 14.2 / 13.6 pL/s"* within 0.75 mm. Per vessel between two
   junctions the judge finds 18.7 and 17.3 (8 eyes: 19.0 ± 2.0), per piece of vessel labelled
   capillary 11.9 and 12.6 in the whole field. The claim lies between the two ways of counting;
   by the judge's way 'units' meets the target it reports missing.
3. *"Tortuosity of a capillary segment 1.20."* 1.12 ± 0.004 (length over chord, 8 eyes).

### growth

1. *"No blind end, a flow in every segment"* (five networks; an invariant of the design). True of
   the five delivered networks but for 11 pieces with a flow of zero in the 3 mm field of eye
   2001. In the designer's further eyes: one blind end (eye 3), one island of 0.69 mm (eye 5).
2. *"42,589 of 42,589 segments ... none with another lumen."* 4 pieces have another lumen (2 by
   more than 10 %); 72 pieces differ in flow by more than 1 %, 9 run the other way. The rest of
   the claim stands: the same pieces to a nanometre, median flow difference 3e-6.
3. *"Only terminal arterioles feed the deep bed."* 98 % of its inflow; 1.8 % arrives through
   vessels labelled venule and 0.6 % through capillaries of the intermediate bed (8 eyes).
4. *"Capillaries pass under wide vessels."* 56 mm of capillary lie inside drawn lumens in the
   6 mm field.
5. *"At a crossing ... the lower vessel dips under it. No lumen leaves the retina."* The lumens
   of a drawn artery and a drawn vein run through each other at 14 to 36 % of the crossing
   pairs of three fields; in the temporal-superior field 9 % of the drawn length has its wall
   below the inner retina of the layer model, after the lowering is taken off.
6. *"Speed in the deep bed over the two beds above: 0.81 ± 0.06."* 0.96 ± 0.06 per vessel between
   junctions; 1.00, 1.03 and 1.01 by length with capillaries by label, under 10 um and under 8 um.
7. *"Which beds a draining pathway takes up: 36 / 23 / 17 / 15 / 5 / 3 %; 35 % take up the deep
   bed"* (as assigned). By the bed that the arriving blood ran through last, pooled over 8 eyes:
   28 / 25 / 31 / 9 / 3 / 2 %, and 44 ± 7 % of the pathways carry blood of the deep bed. Blood
   moves between beds through the links, so what a venule is given is not what it carries.

### Reproduced, for the record

mesh: lengths per area at 2 mm nasal (26.0 / 21.0 / 19.9 against the claimed 27.1 / 21.9 / 18.7);
loop areas (2,924 / 9,723 / 10,388 against 2,700 / 9,300 / 11,500 um2); depths and separations at
1 mm; the zone by bed; SD over mean of speed (1.14 to 1.18 against 1.10 to 1.15); the pressure
drop (26.5 against 22 to 38 mmHg); capillary between junctions (61 against 43 to 79 um); the same
77,772 pieces in two fields with flows 2 % apart in the median; speed in drawn arterioles.
units: lengths by depth at 2 mm nasal; depths at 1 mm (56.5 / 107.5 / 141.9 against 56.3 / 107.9 /
141.8 in eye 2001); feeding shares; collecting venules (4.8 and 3.5 against 5.0 and 3.9 per mm2);
SD over mean of speed; 1.8 and 3.8 % of length under 0.05 mm/s, to the digit; flow division; way
from the arteriole; the zone of 300 eyes (0.271 ± 0.108 against 0.267 ± 0.103 mm2); no blind end.
growth: lengths per area of 8 eyes (22.9 / 25.8 / 24.3 / 21.0 against 22.9 / 25.5 / 23.0 / 20.5);
loop areas within 16 %; depths of 8 eyes (58 / 102 / 138 against 57 / 102 / 138); the zone by bed;
feeding places (22.1 against 22 per mm2); draining places (11.1 against 11.1); collecting
venules (3.6 against 3.8); the mean width of the free zone (50 against 47 um); the zone of 60 eyes
(0.282 ± 0.100 against 0.277 ± 0.094 mm2); the same pieces in two fields.

## Where a network does not hold what a measurement needs, and how the judge read it

- **Layer borders.** 'mesh' and 'units' write them beside each network on a grid
  (`PREFIX_layers.npz`). 'growth' does not deliver them with a network: the judge used an unchanged
  copy of its layer model (`layers.py`) with the landmarks of the eye, grown by the judge. The
  layer model of 'growth' does not return the thickening under wide vessels that its beds have
  (node column `lowered`); where that matters the lowering is taken off and the row says so.
- **Which vessel connects beds.** 'mesh' and 'units' label connecting vessels 4. 'growth' cuts a
  vessel between two beds in its middle and labels each half with its bed (only collecting
  venules are 4). The judge therefore reads a vessel between two junctions whose pieces carry
  two bed labels as a connecting vessel, the middle 70 % of its step in depth as the
  connecting part (`wiring.py`), in all three designs alike.
- **Pressure.** 'mesh' and 'growth' give a pressure at every node of the design. 'units' gives
  one at 12 to 15 % of the capillary nodes, so "does blood run down the pressure" could be
  checked on 38 to 111 vessels of 'units' only, against 40,000 to 340,000 in the others.
  The venous pressures of 'units' are 0 to 6 mmHg: its pressures are relative to its drains.
- **Flow of the drawn vessels.** 'growth': the flows of the node table, scaled. 'mesh': arteries
  as the node table, veins solved with the beds. 'units': the terminal twigs solved, the rest
  the node table's flow moved to the terminals. None is in balance with its beds (section 7).
- **Pathways.** No network marks what An 2020 counts (an arteriole or venule of the third
  order with what hangs on it). The judge counts the parts of the drawn trees thinner than
  20 um where they leave a vessel of 20 um or more: 6.6 ± 0.9 feeding and 7.2 ± 1.0 draining
  per mm2 in the parafoveal ring of the eight node tables. With a threshold of 15 um they are
  8.0 ± 0.5 and 8.4 ± 0.9, with 24 um 5.0 ± 1.1 and 5.3 ± 1.5 (11 and 9 to 10 are measured),
  so by no threshold does the node table hold too many pathways: it holds too many thin twigs
  per pathway. The lists of pathways in the descriptions of the networks were not used.
- **Collecting venule.** A place where blood of the deep bed leaves it through a vessel labelled
  vein of 10 um or more. The designers' own lists were not used; the counts agree with what
  they report to about a tenth.
- **Chan's field.** Its size is not in the source (0.64 mm in sister papers, 0.5 mm by another
  reading). A window of 1.0 mm is used for the table because loops that touch the border are
  lost and a small window loses the large ones; the 0.64 mm window is in `m1.json` and
  `many.json`. Chan measured 6 to 9 loops per specimen chosen by eye; the judge measures all.
- **Depth of a bed.** By label, and without labels as the source found it (maxima of the depth
  profile). Lavia's depths are of a device, in steps of 6 um, and carry 10 to 20 um of error.
- **Nerve fibre layer under 27 um** does not occur in the disc field of any design, so the
  threshold of 17.9 um cannot be tested there; the temporal-superior field of 'mesh' has a layer
  of 26 to 29 um and holds some of the bed, that of 'units' 9 to 11 um and none, that of
  'growth' 12 to 23 um and some at 4.5 to 5 mm.
- **What a grader sees.** No network holds it. The rows of section 8 give counts by lumen:
  on the ROSE-O labels nine in ten marks lie on a vessel drawn 3 pixels (30 um) wide or more,
  and the labelled vessels of that width have 4.4 mm of length per mm2, which is what the node
  tables have in vessels of about 15 um and more (3.4 to 4.5 mm/mm2 in eyes 57 and 2001).
- **Many eyes.** The zone statistics of 300 eyes ('mesh', 'units') and 60 eyes ('growth') were
  made with each design's generator without growing the eyes (as the designers did) and
  measured by the judge; the landmarks taken without growth were checked against the grown
  eyes 2001 and 57 and are the same. 'mesh' measured 208 grown eyes; that was not repeated.
- **The judge's copies of the prototypes** rebuild the delivered 3 mm network of eye 2001
  number for number in all three designs (`m9b.json`), so the fields of the further eyes of
  'mesh' and 'units' are what the designers would have delivered.
- **Limits of this judging.** Two delivered eyes and six more; one field per place. Nothing here
  was looked at through an instrument, so nothing is said about how a slab looks. The flow
  columns were taken as given and checked for balance and direction, not solved again.
- **Flow per capillary** is given per vessel between two junctions (mean over its pieces),
  for capillaries by calibre outside connecting vessels. The source's "flow" is red-cell speed
  times the cross-section of the cell column, so flow and red-cell speed are one measurement;
  both are given.
