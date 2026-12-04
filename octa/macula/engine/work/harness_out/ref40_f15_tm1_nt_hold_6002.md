# ref40_f15_tm1_nt_hold_6002

Network: `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/engine/work/nets/ref40_f15_tm1_nt_hold_eye6002_3mm` (eye 6002, 3 mm about (0.0, 0.0), 138323 pieces).
Measured 2026-12-03 21:50:09 UTC by `measure.py` (quick); seconds per part: {'pictures angiovue_3mm': 69.2, 'network': 2.1, 'this run': 71.8}. A picture cell is the mean over the acquisitions (seeds [1]). Coefficient of variation of a look: {'angiovue_3mm': 0.6}; overlap constant: {'angiovue_3mm': 0.32}.

### Pictures: superficial slab, AngioVue 3 mm, form VL (real: ROSE-1 training, 30 scans)

| quantity | real, or what is published | ref40_f15_tm1_nt_hold_6002 |
|---|---|---|
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.090 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.295 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.358 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.410 |
| largest piece, share of the line, at 15 mm/mm2 | 0.110 (0.042) | 0.154 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 6.9 |
| alignment between strands (300 um blocks, 0.3 W) | 0.187 (0.105) | -0.173 |
| beading: SD over the mean brightness along a line | 0.197 (0.011) | 0.181 |
| floor level (W) | 0.141 (0.016) | 0.168 |
| grain of the floor (W) | 0.042 (0.006) | 0.048 |
| tracer (0.25 W): free ends per mm | 10.09 (4.35) | 7.71 |
| vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 5.3 +- 2.3 / 10.1 +- 2.8 / 12.4 +- 3.1 / 13.7 +- 2.9 | 3.0 / 10.0 / 11.0 / 16.0 |
| spokes among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py: straight over 200 um, within 20 degrees of the radius) | 0.8 +- 0.8 / 1.7 +- 1.3 / 2.7 +- 1.9 / 4.0 +- 2.0 | 0.0 / 1.0 / 11.0 / 6.0 |
| on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more | 0.8 / 3.2 / 5.0 / 3.6 / 1.1 | 1.0 / 5.0 / 6.0 / 3.0 / 1.0 |
| of them 26 um and wider | 9.6 | 10.0 |
| bright lines at or above 0.50 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 9.5 +- 2.7 / 15.2 +- 3.5 / 18.2 +- 3.8 / 20.0 +- 4.1 | 10.0 / 17.0 / 18.0 / 30.0 |
| bright lines at or above 0.60 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 5.6 +- 1.9 / 10.4 +- 2.7 / 12.7 +- 2.5 / 14.9 +- 2.8 | 2.0 / 11.0 / 13.0 / 19.0 |
| straight radial lines among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py: 3 um rms from a line over 150 um) | 0.5 +- 0.9 / 0.7 +- 1.0 / 1.6 +- 1.2 / 2.1 +- 1.6 | 0.0 / 1.0 / 9.0 / 6.0 |

### Network: what the superficial slab holds in the ring of 0.5 to 1.4 mm (projected length, mm/mm2)

| quantity | real, or what is published | ref40_f15_tm1_nt_hold_6002 |
|---|---|---|
| drawn vessels by lumen: under 12 / 12 to 15 / 15 to 20 / 20 to 25 / 25 um and more | no measurement by lumen; the experiment's reading of pictures: fewer vessels that stand out than the node tables hold, and those wider and longer | 3.20 / 1.07 / 1.04 / 0.77 / 1.00 |
| drawn vessels: all; of them under 15 um; under 20 um | - | 7.08 / 4.27 / 5.30 |
| capillaries of the three beds in the slab | - | 34.6 |
| bed of the nerve fibre layer | the rule of the specification gives about 2 mm/mm2 in this ring (none temporally) | 5.8 |
| other arterioles and venules that the network adds: all; of 10 um and more | - | 1.37 / 0.40 |
| drawn length of the ring that lies below the slab | 0 by section 3.4 of the specification | 0.00 |

### Network: drawn pieces of the superficial slab across circles of 0.6 / 0.8 / 1.0 / 1.2 mm about the fovea, by the lumen the eye has

| quantity | real, or what is published | ref40_f15_tm1_nt_hold_6002 |
|---|---|---|
| all | vessels that stand out in real pictures: 4.5 to 5.3 / 8.9 to 10.1 / 11.9 to 12.6 / 13.7 to 15.5 (Triton, PLEX Elite, AngioVue) | 9 / 22 / 19 / 25 |
| of 15 um and more | - | 1 / 10 / 13 / 19 |
| of 20 um and more | - | 0 / 7 / 8 / 14 |
| of 25 um and more | 9.6 of the vessels that stand out on the 1.2 mm circle look 26 um or wider (Triton) | 0 / 2 / 5 / 7 |

### Network: the vessels that supply the macula and how they branch (drawn vessels of 20 um and more where they cross the 1.5 mm circle towards their tips; 1.2 mm of the main course)

| quantity | real, or what is published | ref40_f15_tm1_nt_hold_6002 |
|---|---|---|
| supplying vessels: all; arterial | about 9 pairs of arterioles and venules supply the parafovea (Yu 2010, abstract); 7 pairs obvious on a 3 x 3 mm scan (Bonnin 2015, abstract): 14 to 18 vessels, 7 to 9 arterial | 18; 9 |
| side branches per mm of a supplying arteriole: drawn ones; everything that leaves it (drawn, added arterioles, capillaries) | no count published; 10 generations in 1.2 mm are about 8 forks per mm if each is a side branch of the main course | 4.0 / 12.2 |
| generations per 1.2 mm of an arteriole: forks with a drawn branch; forks of any kind | about 10 generations within 1.2 mm of an arteriole's length (Yu 2010, abstract) | 4.8 / 10.6 |
| Strahler orders of an arteriole: dropped along the course among drawn vessels; order at entry among drawn vessels; order at entry with the network's own arterioles | 3.5 orders within 1.2 mm of an arteriole's length (Yu 2010, abstract); orders by lumen: 8.4 / 10.9 / 17.9 / 31.5 um arterial (An 2020) | 1.4 / 2.6 / 3.6 |
| the same four numbers for venules: drawn side branches per mm; forks of any kind per 1.2 mm; orders dropped; order at entry with the network's own venules | - | 5.1 / 12.5 / 1.2 / 3.0 |

### Network: the labels of large vessels (3 x 3 mm; kept: drawn pieces of 15 um of average lumen and more in the superficial slab)

| quantity | real, or what is published | ref40_f15_tm1_nt_hold_6002 |
|---|---|---|
| kept length (mm/mm2) | 4.4 mm/mm2 of labelled vessel drawn 3 pixels or wider (ROSE-O); 2.8 mm/mm2 labelled 'large vessel' (OCTA-500, 3 mm; published label statistics, the set itself is not opened) | 3.30 |
| artery-vein crossings among kept vessels | 17.2 +- 8.4 artery-vein crossings marked on 39 images (ROSE-O); tolerance of the specification 10 to 28 (G1) | 16 |
| bifurcations: every branch kept; the parent kept | 80.5 +- 18.5 bifurcations marked (ROSE-O) | 41 / 118 |
| the same at a cut of 20 um: kept length; crossings | as above | 2.23; 5 |
| kept arteries and veins across the 1.2 mm circle | - | 10 and 10 |
| pathway twigs where they leave a kept vessel, per mm2 of the ring: arterial; venous | 9 to 11.6 feeding and 10 to 11 draining per mm2 (An 2020, Cabral 2022): vessels of the third order (17.9 and 18.8 um) where they leave the large vessels | 8.6 / 9.7 |
| crossings of drawn arteries and veins whose lumens overlap in depth | 0 (G4) | 0 |

### Network: where the beds hang on the trees, and how far the blood has to run outside them (geometry, no solve; field proper)

| quantity | real, or what is published | ref40_f15_tm1_nt_hold_6002 |
|---|---|---|
| places on drawn arteries per mm2; share of them on arteries under 15 um; under 20 um (average lumen) | no measurement | 29.7; 0.854; 1.000 |
| places on drawn veins per mm2; share on veins under 15 um; under 20 um | no measurement | 30.2; 0.864; 0.982 |
| shortest way from a drawn artery to a drawn vein through a piece of the superficial bed, in vessels that are not drawn (mm): median / 95th percentile / longest | no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b) | 0.53 / 0.98 / 1.60 |
| the same from a kept artery to a kept vein, the drawn pieces under 15 um being part of the way | no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b) | 0.71 / 1.19 / 1.95 |
| the first of the two for all three beds: median / 95th percentile / longest | - | 0.67 / 1.05 / 1.60 |
