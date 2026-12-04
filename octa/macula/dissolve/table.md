# The design "dissolve": the harness's tables

Everything here is measured by the harness of the study (`octa/macula/harness`, unchanged) on the networks
under `networks/`, which the delivered code builds again bit for bit (eye 6001 checked: `final/reproduced_6001.json`).
The results themselves: `final/*.json`, one `.md` beside each. No row adds rows up; there is no score.

How to read it (the harness's README, sections 3, 4 and 8): a picture cell of eye 6001 is the mean of two
acquisitions, the last column the SD of one acquisition; the other eyes have one acquisition (less than three
SDs between two columns is nothing: 0.06 in the closed share at equal length on the AngioVue). The
instrument's two forms are start values of a fit that has not been made: hold a design first to the rows at
equal length of line, the alignment and the spokes, on the AngioVue; a Triton row other than the alignment is
weak evidence. The flow rows are the judge's solve, case A; the stems of this design have a role index of
their own and are therefore solved with the beds (in the start line the thin vessels of the node table are
taken as given). The label rows are the labels a network implies by a cut of 15 um, beside what graders
marked on real pictures: not one code for both sides.

Contents: 1. eye 6001, the full table beside the harness's start line; 2. eyes 6002 to 6004, each beside the
bed generator as specified on the same eye; 2b. eyes 6101 and 6102, on which nothing was chosen, the same;
3. the rule tests; 4. cost.

## 1. Eye 6001, 3 mm at the fovea: bed generator as specified (the harness's own result, `harness/out/bed_generator_6001.json`) and "dissolve" (`final/dissolve_6001.json`; harness `--final` with the rule test)

### Pictures: superficial slab, AngioVue 3 mm, form VL (real: ROSE-1 training, 30 scans)

| quantity | real, or what is published | bed generator as specified (the harness's start line, two acquisitions) | dissolve (two acquisitions) | SD of one acquisition |
|---|---|---|---|---|
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.211 | 0.031 | 0.003 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.288 | 0.194 | 0.029 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.384 | 0.344 | 0.004 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.384 | 0.335 | 0.010 |
| largest piece, share of the line, at 15 mm/mm2 | 0.110 (0.042) | 0.116 | 0.097 | 0.025 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 8.5 | 5.7 | 0.3 |
| alignment between strands (300 um blocks, 0.3 W) | 0.187 (0.105) | -0.201 | -0.031 | 0.070 |
| beading: SD over the mean brightness along a line | 0.197 (0.011) | 0.168 | 0.188 | 0.004 |
| floor level (W) | 0.141 (0.016) | 0.206 | 0.175 | 0.001 |
| grain of the floor (W) | 0.042 (0.006) | 0.051 | 0.048 | 0.004 |
| tracer (0.25 W): free ends per mm | 10.09 (4.35) | 6.29 | 8.11 | 0.28 |
| vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 5.3 +- 2.3 / 10.1 +- 2.8 / 12.4 +- 3.1 / 13.7 +- 2.9 | 4.0 / 7.0 / 11.0 / 19.0 | 5.5 / 12.5 / 14.0 / 23.5 | 1.1 / 2.1 / 2.8 / 2.5 |
| spokes among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py: straight over 200 um, within 20 degrees of the radius) | 0.8 +- 0.8 / 1.7 +- 1.3 / 2.7 +- 1.9 / 4.0 +- 2.0 | 2.5 / 2.5 / 7.0 / 14.0 | 1.5 / 4.0 / 4.5 / 10.0 | 0.7 / 1.1 / 1.1 / 2.0 |
| on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more | 0.8 / 3.2 / 5.0 / 3.6 / 1.1 | 0.5 / 10.5 / 6.0 / 1.5 / 0.5 | 2.5 / 11.0 / 6.0 / 3.0 / 1.0 | 1.6 / 1.5 / 1.4 / 1.8 / 0.5 |
| of them 26 um and wider | 9.6 | 8.0 | 10.0 | 0.0 |
| bright lines at or above 0.50 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 9.5 +- 2.7 / 15.2 +- 3.5 / 18.2 +- 3.8 / 20.0 +- 4.1 | 9.0 / 22.5 / 29.5 / 44.5 | 8.0 / 12.0 / 12.5 / 23.5 | 1.0 / 1.1 / 0.7 / 1.6 |
| bright lines at or above 0.60 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 5.6 +- 1.9 / 10.4 +- 2.7 / 12.7 +- 2.5 / 14.9 +- 2.8 | 5.5 / 12.5 / 16.0 / 26.5 | 5.0 / 9.5 / 11.5 / 19.0 | 0.5 / 0.7 / 1.1 / 0.5 |
| straight radial lines among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py: 3 um rms from a line over 150 um) | 0.5 +- 0.9 / 0.7 +- 1.0 / 1.6 +- 1.2 / 2.1 +- 1.6 | 2.0 / 2.5 / 4.5 / 7.5 | 2.0 / 2.0 / 4.0 / 5.5 | 0.0 / 0.5 / 1.1 / 1.6 |

### Pictures: superficial slab, AngioVue 3 mm, form VLB (real: ROSE-1 training, 30 scans)

| quantity | real, or what is published | bed generator as specified (the harness's start line, two acquisitions) | dissolve (two acquisitions) | SD of one acquisition |
|---|---|---|---|---|
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.189 | 0.023 | 0.014 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.279 | 0.174 | 0.023 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.383 | 0.339 | 0.004 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.415 | 0.322 | 0.013 |
| largest piece, share of the line, at 15 mm/mm2 | 0.110 (0.042) | 0.145 | 0.109 | 0.043 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 8.7 | 5.8 | 0.3 |
| alignment between strands (300 um blocks, 0.3 W) | 0.187 (0.105) | -0.187 | 0.015 | 0.067 |
| beading: SD over the mean brightness along a line | 0.197 (0.011) | 0.171 | 0.192 | 0.002 |
| floor level (W) | 0.141 (0.016) | 0.200 | 0.170 | 0.001 |
| grain of the floor (W) | 0.042 (0.006) | 0.047 | 0.048 | 0.000 |
| tracer (0.25 W): free ends per mm | 10.09 (4.35) | 7.36 | 9.46 | 0.21 |
| vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 5.3 +- 2.3 / 10.1 +- 2.8 / 12.4 +- 3.1 / 13.7 +- 2.9 | 5.0 / 7.5 / 11.0 / 15.5 | 6.5 / 12.5 / 14.0 / 25.5 | 2.7 / 0.7 / 1.4 / 2.5 |
| spokes among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py: straight over 200 um, within 20 degrees of the radius) | 0.8 +- 0.8 / 1.7 +- 1.3 / 2.7 +- 1.9 / 4.0 +- 2.0 | 3.5 / 2.0 / 8.0 / 13.5 | 1.0 / 4.5 / 4.5 / 7.5 | 0.5 / 0.5 / 1.1 / 1.6 |
| on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more | 0.8 / 3.2 / 5.0 / 3.6 / 1.1 | 0.0 / 7.0 / 5.5 / 2.0 / 1.0 | 4.0 / 8.5 / 8.0 / 3.0 / 2.0 | 3.0 / 1.8 / 1.1 / 0.0 / 0.0 |
| of them 26 um and wider | 9.6 | 8.5 | 13.0 | 1.1 |
| bright lines at or above 0.50 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 9.5 +- 2.7 / 15.2 +- 3.5 / 18.2 +- 3.8 / 20.0 +- 4.1 | 8.0 / 21.5 / 29.5 / 44.5 | 8.0 / 12.5 / 16.0 / 23.0 | 0.0 / 0.7 / 1.1 / 1.1 |
| bright lines at or above 0.60 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 5.6 +- 1.9 / 10.4 +- 2.7 / 12.7 +- 2.5 / 14.9 +- 2.8 | 5.5 / 11.5 / 16.0 / 25.0 | 5.0 / 10.0 / 12.0 / 19.0 | 0.5 / 1.1 / 1.0 / 0.0 |
| straight radial lines among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py: 3 um rms from a line over 150 um) | 0.5 +- 0.9 / 0.7 +- 1.0 / 1.6 +- 1.2 / 2.1 +- 1.6 | 2.0 / 3.5 / 3.5 / 6.5 | 1.5 / 3.0 / 3.5 / 5.0 | 0.5 / 1.8 / 0.7 / 0.5 |

### Pictures: superficial slab, Triton 3 mm, form VL (real: OCTAGON, 36 eyes)

| quantity | real, or what is published | bed generator as specified (the harness's start line, two acquisitions) | dissolve (two acquisitions) | SD of one acquisition |
|---|---|---|---|---|
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.018 (0.018) | 0.278 | 0.054 | 0.030 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.158 (0.045) | 0.301 | 0.228 | 0.011 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.341 (0.025) | 0.396 | 0.365 | 0.001 |
| share of the line in links at 14 mm/mm2 | 0.311 (0.029) | 0.390 | 0.305 | 0.035 |
| largest piece, share of the line, at 15 mm/mm2 | 0.096 (0.045) | 0.147 | 0.090 | 0.003 |
| length of line at 0.5 W (mm/mm2) | 6.5 (1.3) | 8.7 | 6.2 | 0.1 |
| alignment between strands (300 um blocks, 0.3 W) | 0.094 (0.128) | -0.175 | -0.070 | 0.029 |
| beading: SD over the mean brightness along a line | 0.181 (0.008) | 0.150 | 0.164 | 0.001 |
| floor level (W) | 0.178 (0.014) | 0.229 | 0.204 | 0.000 |
| grain of the floor (W) | 0.055 (0.003) | 0.062 | 0.056 | 0.000 |
| tracer (0.25 W): free ends per mm | 10.39 (2.15) | 5.83 | 7.13 | 0.26 |
| vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 4.5 +- 1.5 / 8.9 +- 2.3 / 11.9 +- 2.5 / 15.5 +- 2.6 | 7.5 / 11.0 / 15.0 / 24.5 | 4.0 / 12.0 / 12.5 / 24.0 | 1.1 / 1.0 / 3.0 / 2.5 |
| spokes among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py: straight over 200 um, within 20 degrees of the radius) | 0.8 +- 1.0 / 2.2 +- 1.2 / 3.2 +- 1.7 / 3.6 +- 1.6 | 4.5 / 4.5 / 9.0 / 12.0 | 2.0 / 4.0 / 4.0 / 6.0 | 0.5 / 1.1 / 0.0 / 1.0 |
| on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more | 1.5 / 4.4 / 4.6 / 3.3 / 1.7 | 5.0 / 11.5 / 5.0 / 2.0 / 1.0 | 3.0 / 10.0 / 8.0 / 2.5 / 0.5 | 0.0 / 2.5 / 2.2 / 0.5 / 0.5 |
| of them 26 um and wider | 9.6 | 8.0 | 11.0 | 2.2 |
| bright lines at or above 0.50 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 5.0 +- 1.9 / 10.3 +- 2.5 / 15.1 +- 3.3 / 19.8 +- 4.0 | 11.5 / 24.0 / 28.5 / 48.5 | 9.5 / 12.5 / 16.5 / 27.5 | 1.6 / 2.1 / 2.1 / 0.7 |
| bright lines at or above 0.60 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 2.3 +- 1.8 / 6.2 +- 1.5 / 10.3 +- 1.9 / 13.9 +- 2.6 | 7.0 / 13.0 / 19.5 / 30.0 | 4.0 / 10.0 / 12.5 / 21.0 | 0.0 / 0.0 / 0.7 / 0.0 |
| straight radial lines among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py: 3 um rms from a line over 150 um) | 0.6 +- 0.8 / 1.1 +- 1.0 / 2.0 +- 1.3 / 2.1 +- 1.4 | 1.5 / 3.0 / 6.0 / 8.5 | 1.5 / 3.0 / 3.0 / 5.5 | 0.7 / 1.0 / 0.0 / 0.7 |

### Pictures: superficial slab, Triton 3 mm, form VLB (real: OCTAGON, 36 eyes)

| quantity | real, or what is published | bed generator as specified (the harness's start line, two acquisitions) | dissolve (two acquisitions) | SD of one acquisition |
|---|---|---|---|---|
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.018 (0.018) | 0.239 | 0.035 | 0.030 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.158 (0.045) | 0.275 | 0.161 | 0.023 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.341 (0.025) | 0.393 | 0.357 | 0.004 |
| share of the line in links at 14 mm/mm2 | 0.311 (0.029) | 0.384 | 0.295 | 0.010 |
| largest piece, share of the line, at 15 mm/mm2 | 0.096 (0.045) | 0.110 | 0.071 | 0.038 |
| length of line at 0.5 W (mm/mm2) | 6.5 (1.3) | 9.0 | 6.3 | 0.1 |
| alignment between strands (300 um blocks, 0.3 W) | 0.094 (0.128) | -0.184 | -0.127 | 0.016 |
| beading: SD over the mean brightness along a line | 0.181 (0.008) | 0.158 | 0.175 | 0.004 |
| floor level (W) | 0.178 (0.014) | 0.219 | 0.195 | 0.002 |
| grain of the floor (W) | 0.055 (0.003) | 0.062 | 0.056 | 0.000 |
| tracer (0.25 W): free ends per mm | 10.39 (2.15) | 7.36 | 9.50 | 0.30 |
| vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 4.5 +- 1.5 / 8.9 +- 2.3 / 11.9 +- 2.5 / 15.5 +- 2.6 | 5.0 / 9.5 / 11.5 / 19.0 | 4.5 / 11.5 / 13.5 / 22.0 | 2.1 / 1.6 / 3.5 / 3.0 |
| spokes among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py: straight over 200 um, within 20 degrees of the radius) | 0.8 +- 1.0 / 2.2 +- 1.2 / 3.2 +- 1.7 / 3.6 +- 1.6 | 4.0 / 2.5 / 7.5 / 12.0 | 1.5 / 4.0 / 4.0 / 6.5 | 1.1 / 1.1 / 0.5 / 0.5 |
| on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more | 1.5 / 4.4 / 4.6 / 3.3 / 1.7 | 2.0 / 8.0 / 5.5 / 3.0 / 0.5 | 2.0 / 11.0 / 4.0 / 3.5 / 1.5 | 2.0 / 1.4 / 0.5 / 1.8 / 0.7 |
| of them 26 um and wider | 9.6 | 9.0 | 9.0 | 1.0 |
| bright lines at or above 0.50 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 5.0 +- 1.9 / 10.3 +- 2.5 / 15.1 +- 3.3 / 19.8 +- 4.0 | 11.5 / 20.0 / 29.5 / 47.0 | 8.5 / 13.5 / 15.0 / 29.0 | 1.6 / 1.1 / 2.1 / 0.0 |
| bright lines at or above 0.60 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 2.3 +- 1.8 / 6.2 +- 1.5 / 10.3 +- 1.9 / 13.9 +- 2.6 | 6.5 / 11.5 / 20.0 / 30.5 | 4.0 / 10.0 / 12.5 / 21.0 | 0.5 / 1.1 / 1.1 / 1.5 |
| straight radial lines among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py: 3 um rms from a line over 150 um) | 0.6 +- 0.8 / 1.1 +- 1.0 / 2.0 +- 1.3 / 2.1 +- 1.4 | 2.5 / 2.5 / 7.0 / 9.5 | 2.0 / 3.0 / 3.0 / 4.0 | 0.5 / 0.5 / 2.0 / 1.5 |

### Network: what the superficial slab holds in the ring of 0.5 to 1.4 mm (projected length, mm/mm2)

| quantity | real, or what is published | bed generator as specified (the harness's start line, two acquisitions) | dissolve (two acquisitions) |
|---|---|---|---|
| drawn vessels by lumen: under 12 / 12 to 15 / 15 to 20 / 20 to 25 / 25 um and more | no measurement by lumen; the experiment's reading of pictures: fewer vessels that stand out than the node tables hold, and those wider and longer | 2.95 / 1.45 / 1.47 / 0.95 / 1.02 | 0.60 / 0.42 / 0.81 / 0.81 / 1.02 |
| drawn vessels: all; of them under 15 um; under 20 um | - | 7.85 / 4.40 / 5.87 | 3.65 / 1.01 / 1.83 |
| capillaries of the three beds in the slab | - | 39.6 | 37.8 |
| bed of the nerve fibre layer | the rule of the specification gives about 2 mm/mm2 in this ring (none temporally) | 8.8 | 8.2 |
| other arterioles and venules that the network adds: all; of 10 um and more | - | 1.58 / 0.48 | 1.87 / 0.41 |
| drawn length of the ring that lies below the slab | 0 by section 3.4 of the specification | 0.00 | 0.00 |

### Network: drawn pieces of the superficial slab across circles of 0.6 / 0.8 / 1.0 / 1.2 mm about the fovea, by the lumen the eye has

| quantity | real, or what is published | bed generator as specified (the harness's start line, two acquisitions) | dissolve (two acquisitions) |
|---|---|---|---|
| all | vessels that stand out in real pictures: 4.5 to 5.3 / 8.9 to 10.1 / 11.9 to 12.6 / 13.7 to 15.5 (Triton, PLEX Elite, AngioVue) | 17 / 31 / 37 / 52 | 9 / 14 / 14 / 24 |
| of 15 um and more | - | 5 / 10 / 19 / 26 | 5 / 9 / 12 / 20 |
| of 20 um and more | - | 2 / 4 / 10 / 17 | 2 / 4 / 9 / 16 |
| of 25 um and more | 9.6 of the vessels that stand out on the 1.2 mm circle look 26 um or wider (Triton) | 1 / 3 / 4 / 8 | 1 / 3 / 4 / 8 |

### Network: the vessels that supply the macula and how they branch (drawn vessels of 20 um and more where they cross the 1.5 mm circle towards their tips; 1.2 mm of the main course)

| quantity | real, or what is published | bed generator as specified (the harness's start line, two acquisitions) | dissolve (two acquisitions) |
|---|---|---|---|
| supplying vessels: all; arterial | about 9 pairs of arterioles and venules supply the parafovea (Yu 2010, abstract); 7 pairs obvious on a 3 x 3 mm scan (Bonnin 2015, abstract): 14 to 18 vessels, 7 to 9 arterial | 25; 12 | 22; 12 |
| side branches per mm of a supplying arteriole: drawn ones; everything that leaves it (drawn, added arterioles, capillaries) | no count published; 10 generations in 1.2 mm are about 8 forks per mm if each is a side branch of the main course | 3.2 / 10.0 | 4.0 / 10.3 |
| generations per 1.2 mm of an arteriole: forks with a drawn branch; forks of any kind | about 10 generations within 1.2 mm of an arteriole's length (Yu 2010, abstract) | 3.9 / 9.0 | 4.8 / 9.0 |
| Strahler orders of an arteriole: dropped along the course among drawn vessels; order at entry among drawn vessels; order at entry with the network's own arterioles | 3.5 orders within 1.2 mm of an arteriole's length (Yu 2010, abstract); orders by lumen: 8.4 / 10.9 / 17.9 / 31.5 um arterial (An 2020) | 1.3 / 2.3 / 3.4 | 1.2 / 2.2 / 4.3 |
| the same four numbers for venules: drawn side branches per mm; forks of any kind per 1.2 mm; orders dropped; order at entry with the network's own venules | - | 3.1 / 10.8 / 1.0 / 2.7 | 3.9 / 8.2 / 1.1 / 2.7 |

### Network: the labels of large vessels (3 x 3 mm; kept: drawn pieces of 15 um of average lumen and more in the superficial slab)

| quantity | real, or what is published | bed generator as specified (the harness's start line, two acquisitions) | dissolve (two acquisitions) |
|---|---|---|---|
| kept length (mm/mm2) | 4.4 mm/mm2 of labelled vessel drawn 3 pixels or wider (ROSE-O); 2.8 mm/mm2 labelled 'large vessel' (OCTA-500, 3 mm; published label statistics, the set itself is not opened) | 4.18 | 2.94 |
| artery-vein crossings among kept vessels | 17.2 +- 8.4 artery-vein crossings marked on 39 images (ROSE-O); tolerance of the specification 10 to 28 (G1) | 11 | 1 |
| bifurcations: every branch kept; the parent kept | 80.5 +- 18.5 bifurcations marked (ROSE-O) | 45 / 108 | 33 / 94 |
| the same at a cut of 20 um: kept length; crossings | as above | 2.45; 1 | 2.23; 0 |
| kept arteries and veins across the 1.2 mm circle | - | 15 and 13 | 12 and 10 |
| pathway twigs where they leave a kept vessel, per mm2 of the ring: arterial; venous | 9 to 11.6 feeding and 10 to 11 draining per mm2 (An 2020, Cabral 2022): vessels of the third order (17.9 and 18.8 um) where they leave the large vessels | 9.1 / 9.5 | 7.3 / 6.9 |
| crossings of drawn arteries and veins whose lumens overlap in depth | 0 (G4) | 0 | 0 |

### Network: where the beds hang on the trees, and how far the blood has to run outside them (geometry, no solve; field proper)

| quantity | real, or what is published | bed generator as specified (the harness's start line, two acquisitions) | dissolve (two acquisitions) |
|---|---|---|---|
| places on drawn arteries per mm2; share of them on arteries under 15 um; under 20 um (average lumen) | no measurement | 41.1; 0.892; 1.000 | 12.3; 0.757; 1.000 |
| places on drawn veins per mm2; share on veins under 15 um; under 20 um | no measurement | 41.2; 0.757; 0.954 | 18.8; 0.580; 0.888 |
| shortest way from a drawn artery to a drawn vein through a piece of the superficial bed, in vessels that are not drawn (mm): median / 95th percentile / longest | no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b) | 0.44 / 0.89 / 1.53 | 0.74 / 1.27 / 1.64 |
| the same from a kept artery to a kept vein, the drawn pieces under 15 um being part of the way | no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b) | 0.64 / 1.09 / 1.89 | 0.79 / 1.35 / 1.79 |
| the first of the two for all three beds: median / 95th percentile / longest | - | 0.62 / 1.00 / 1.53 | 0.76 / 1.19 / 1.64 |

### Flow by the specification's solver and boundary conditions (the judge's flow_solve.py, case A; ring of 0.5 to 1.4 mm unless said)

| quantity | real, or what is published | bed generator as specified (the harness's start line, two acquisitions) | dissolve (two acquisitions) |
|---|---|---|---|
| F3 flow per capillary within 0.75 mm of the fovea (pL/s, mean per vessel between junctions) | 19.9 pL/s; tolerance +- 25 % | 15.3 | 23.8 |
| F3 speed of red cells there (mm/s): mean; median | 1.18 to 1.49 mm/s (cycle means of five studies); tolerance 1.0 to 1.6 | 0.88; 0.53 | 1.20; 0.65 |
| F4 SD over mean of capillary speed per vessel: superficial / intermediate / deep | 0.50 +- 0.056 measured (Bedggood and Metha 2012); at most 0.90 / 0.90 / 0.95 | 1.35 / 1.14 / 0.97 | 1.59 / 1.26 / 1.13 |
| F5 share of the capillary length below a tenth of the mean speed of its bed: superficial / intermediate / deep | about 2 % of capillaries without red cells; at most 0.06 in each bed | 0.107 / 0.113 / 0.077 | 0.116 / 0.110 / 0.105 |
| F6 speed in the deep bed over that in the two beds above | 0.7 +- 0.15 (Hwang 2023) | 0.68 | 1.12 |
| F7 pressure the solve needs at the arterial roots (mmHg, weighted by inflow): mean; highest | order of 5 to 15 mmHg from arteriole to venule, no measurement in man; reported, with the highest | 64.0; 235 | 69.6; 189 |
| pressure the arterial tree has there (mmHg, weighted by inflow); share of the roots whose tree pressure lies below the solved one | the tree should have what the beds need | 46.1; 0.64 | 49.4; 0.90 |
| F7 pressure from an arterial root to the nearest venous root (mmHg, weighted by inflow): as solved; what the trees leave there | order of 5 to 15 mmHg from arteriole to venule, no measurement in man; reported, with the highest | 35.8; 17.9 | 44.2; 24.0 |
| F8 share of venous roots that give blood to the beds | 0; at most 0.01 | 0.032 | 0.000 |
| could it be solved: share of the length that is not drawn without a pressure; arterial / venous roots per mm2 of what is saved | 0 | 0.0000; 40.2 / 38.7 | 0.0000; 5.5 / 9.3 |
| way of the blood through vessels that are not drawn, from the drawn artery it leaves to the drawn vein it enters (mm, by share of the blood): median / 95th percentile / longest way that carries a millionth of the inflow | no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b) | 0.49 / 1.16 / 4.31 | 0.87 / 1.56 / 6.21 |

### Rules: the same tissue in 3 fields of one eye, each built in a process of its own and compared piece for piece where they overlap (the judge's same_tissue.py)

| quantity | real, or what is published | bed generator as specified (the harness's start line, two acquisitions) | dissolve (two acquisitions) |
|---|---|---|---|
| pieces of the 3 mm field proper (3 mm at the fovea in 4 mm about (0.5, 0)) | - | 95883 | 93733 |
| of them without the same piece in the other field | 0 | 0 | 0 |
| pieces of the other field in that region without the same piece in the 3 mm field | 0 | 0 | 0 |
| with another lumen | 0 | 0 | 0 |
| with another kind, bed or role | 0 | 0 | 0 |
| the same over field and margin: without the same piece / another lumen / another label | 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| of the pieces without a partner over field and margin, by bed | 0 | none | none |
| largest count of differing pieces in a field proper, over all comparisons | 0 | 0 | 0 |
| largest count of differing pieces over field and margin, over all comparisons | 0 | 0 | 0 |
| the fields that were built | - | 3 mm about (0, 0), 4 mm about (0.5, 0), 3 mm about (0.137, -0.291); 3 comparisons | 3 mm about (0, 0), 4 mm about (0.5, 0), 3 mm about (0.137, -0.291); 3 comparisons |

## 2. Eyes 6002 to 6004, 3 mm at the fovea: AngioVue, form VL, one acquisition; network; flow

"As specified" is this prototype with the design switched off (`build.py --set cut_um=1 --set cut_inner_um=1
--plain-beds`: the bed generator beside the whole node table; on eye 6001 this gives the harness's start line
again). Results: `work/out/r3_id_600x.json` (pictures, network), `work/out/r3_id_600x_flow.json` (flow),
`final/dissolve_600x.json`.

### Pictures: superficial slab, AngioVue 3 mm, form VL (real: ROSE-1 training, 30 scans)

| quantity | real, or what is published | 6002 as specified | 6002 dissolve | 6003 as specified | 6003 dissolve | 6004 as specified | 6004 dissolve |
|---|---|---|---|---|---|---|---|
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.174 | 0.045 | 0.105 | 0.018 | 0.133 | 0.024 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.311 | 0.152 | 0.235 | 0.173 | 0.301 | 0.208 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.366 | 0.340 | 0.347 | 0.315 | 0.350 | 0.311 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.435 | 0.320 | 0.467 | 0.371 | 0.399 | 0.334 |
| largest piece, share of the line, at 15 mm/mm2 | 0.110 (0.042) | 0.172 | 0.144 | 0.284 | 0.113 | 0.137 | 0.089 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 7.8 | 5.7 | 7.6 | 5.6 | 7.2 | 5.0 |
| alignment between strands (300 um blocks, 0.3 W) | 0.187 (0.105) | -0.178 | 0.151 | -0.183 | 0.117 | -0.162 | 0.061 |
| beading: SD over the mean brightness along a line | 0.197 (0.011) | 0.179 | 0.195 | 0.177 | 0.185 | 0.177 | 0.190 |
| floor level (W) | 0.141 (0.016) | 0.173 | 0.149 | 0.153 | 0.130 | 0.155 | 0.130 |
| grain of the floor (W) | 0.042 (0.006) | 0.050 | 0.034 | 0.033 | 0.025 | 0.049 | 0.025 |
| tracer (0.25 W): free ends per mm | 10.09 (4.35) | 7.05 | 8.24 | 8.63 | 10.21 | 7.75 | 10.09 |
| vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 5.3 +- 2.3 / 10.1 +- 2.8 / 12.4 +- 3.1 / 13.7 +- 2.9 | 2.0 / 14.0 / 17.0 / 26.0 | 3.0 / 12.0 / 12.0 / 20.0 | 2.0 / 3.0 / 14.0 / 18.0 | 4.0 / 12.0 / 18.0 / 19.0 | 4.0 / 10.0 / 17.0 / 25.0 | 7.0 / 9.0 / 19.0 / 22.0 |
| spokes among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py: straight over 200 um, within 20 degrees of the radius) | 0.8 +- 0.8 / 1.7 +- 1.3 / 2.7 +- 1.9 / 4.0 +- 2.0 | 0.0 / 4.0 / 10.0 / 11.0 | 0.0 / 1.0 / 7.0 / 7.0 | 4.0 / 11.0 / 8.0 / 10.0 | 1.0 / 5.0 / 8.0 / 6.0 | 4.0 / 7.0 / 9.0 / 12.0 | 2.0 / 3.0 / 4.0 / 8.0 |
| on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more | 0.8 / 3.2 / 5.0 / 3.6 / 1.1 | 4.0 / 12.0 / 5.0 / 5.0 / 0.0 | 4.0 / 9.0 / 4.0 / 3.0 / 0.0 | 0.0 / 6.0 / 9.0 / 3.0 / 0.0 | 1.0 / 7.0 / 8.0 / 3.0 / 0.0 | 2.0 / 10.0 / 11.0 / 2.0 / 0.0 | 3.0 / 9.0 / 10.0 / 0.0 / 0.0 |
| of them 26 um and wider | 9.6 | 10.0 | 7.0 | 12.0 | 11.0 | 13.0 | 10.0 |
| bright lines at or above 0.50 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 9.5 +- 2.7 / 15.2 +- 3.5 / 18.2 +- 3.8 / 20.0 +- 4.1 | 7.0 / 24.0 / 21.0 / 44.0 | 5.0 / 14.0 / 13.0 / 21.0 | 11.0 / 22.0 / 31.0 / 31.0 | 5.0 / 11.0 / 17.0 / 23.0 | 7.0 / 21.0 / 24.0 / 34.0 | 5.0 / 9.0 / 17.0 / 22.0 |
| bright lines at or above 0.60 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 5.6 +- 1.9 / 10.4 +- 2.7 / 12.7 +- 2.5 / 14.9 +- 2.8 | 2.0 / 12.0 / 17.0 / 29.0 | 3.0 / 9.0 / 11.0 / 16.0 | 3.0 / 12.0 / 23.0 / 27.0 | 4.0 / 8.0 / 15.0 / 20.0 | 6.0 / 10.0 / 19.0 / 23.0 | 4.0 / 7.0 / 15.0 / 16.0 |
| straight radial lines among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py: 3 um rms from a line over 150 um) | 0.5 +- 0.9 / 0.7 +- 1.0 / 1.6 +- 1.2 / 2.1 +- 1.6 | 0.0 / 3.0 / 6.0 / 8.0 | 0.0 / 1.0 / 4.0 / 6.0 | 1.0 / 6.0 / 6.0 / 8.0 | 1.0 / 1.0 / 6.0 / 5.0 | 3.0 / 6.0 / 7.0 / 10.0 | 2.0 / 6.0 / 3.0 / 7.0 |

### Network: what the superficial slab holds in the ring of 0.5 to 1.4 mm (projected length, mm/mm2)

| quantity | real, or what is published | 6002 as specified | 6002 dissolve | 6003 as specified | 6003 dissolve | 6004 as specified | 6004 dissolve |
|---|---|---|---|---|---|---|---|
| drawn vessels by lumen: under 12 / 12 to 15 / 15 to 20 / 20 to 25 / 25 um and more | no measurement by lumen; the experiment's reading of pictures: fewer vessels that stand out than the node tables hold, and those wider and longer | 3.01 / 1.04 / 1.41 / 1.01 / 0.57 | 0.54 / 0.29 / 0.67 / 0.96 / 0.57 | 2.95 / 1.51 / 1.37 / 1.26 / 0.67 | 0.55 / 0.58 / 0.74 / 1.17 / 0.67 | 2.82 / 1.53 / 1.04 / 1.20 / 0.84 | 0.49 / 0.32 / 0.54 / 1.04 / 0.84 |
| drawn vessels: all; of them under 15 um; under 20 um | - | 7.05 / 4.06 / 5.47 | 3.03 / 0.83 / 1.50 | 7.76 / 4.46 / 5.83 | 3.70 / 1.13 / 1.87 | 7.43 / 4.35 / 5.39 | 3.23 / 0.81 / 1.35 |
| capillaries of the three beds in the slab | - | 34.1 | 33.6 | 31.1 | 29.9 | 32.0 | 31.1 |
| bed of the nerve fibre layer | the rule of the specification gives about 2 mm/mm2 in this ring (none temporally) | 6.2 | 5.7 | 3.4 | 3.2 | 2.7 | 2.5 |
| other arterioles and venules that the network adds: all; of 10 um and more | - | 1.43 / 0.52 | 1.50 / 0.32 | 1.17 / 0.38 | 1.25 / 0.24 | 1.29 / 0.41 | 1.23 / 0.28 |
| drawn length of the ring that lies below the slab | 0 by section 3.4 of the specification | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

### Network: drawn pieces of the superficial slab across circles of 0.6 / 0.8 / 1.0 / 1.2 mm about the fovea, by the lumen the eye has

| quantity | real, or what is published | 6002 as specified | 6002 dissolve | 6003 as specified | 6003 dissolve | 6004 as specified | 6004 dissolve |
|---|---|---|---|---|---|---|---|
| all | vessels that stand out in real pictures: 4.5 to 5.3 / 8.9 to 10.1 / 11.9 to 12.6 / 13.7 to 15.5 (Triton, PLEX Elite, AngioVue) | 9 / 34 / 33 / 50 | 4 / 16 / 13 / 23 | 18 / 29 / 35 / 47 | 10 / 15 / 21 / 22 | 14 / 30 / 39 / 45 | 5 / 14 / 20 / 19 |
| of 15 um and more | - | 2 / 9 / 17 / 25 | 2 / 8 / 10 / 15 | 2 / 10 / 22 / 25 | 2 / 10 / 16 / 19 | 4 / 8 / 18 / 22 | 4 / 8 / 13 / 15 |
| of 20 um and more | - | 0 / 3 / 8 / 13 | 0 / 3 / 8 / 12 | 1 / 3 / 11 / 16 | 1 / 3 / 11 / 15 | 1 / 3 / 12 / 16 | 1 / 3 / 12 / 14 |
| of 25 um and more | 9.6 of the vessels that stand out on the 1.2 mm circle look 26 um or wider (Triton) | 0 / 1 / 2 / 2 | 0 / 1 / 2 / 2 | 0 / 1 / 1 / 9 | 0 / 1 / 1 / 9 | 0 / 1 / 4 / 10 | 0 / 1 / 4 / 10 |

### Network: the vessels that supply the macula and how they branch (drawn vessels of 20 um and more where they cross the 1.5 mm circle towards their tips; 1.2 mm of the main course)

| quantity | real, or what is published | 6002 as specified | 6002 dissolve | 6003 as specified | 6003 dissolve | 6004 as specified | 6004 dissolve |
|---|---|---|---|---|---|---|---|
| supplying vessels: all; arterial | about 9 pairs of arterioles and venules supply the parafovea (Yu 2010, abstract); 7 pairs obvious on a 3 x 3 mm scan (Bonnin 2015, abstract): 14 to 18 vessels, 7 to 9 arterial | 22; 12 | 21; 11 | 18; 10 | 17; 9 | 22; 12 | 18; 10 |
| side branches per mm of a supplying arteriole: drawn ones; everything that leaves it (drawn, added arterioles, capillaries) | no count published; 10 generations in 1.2 mm are about 8 forks per mm if each is a side branch of the main course | 2.7 / 8.7 | 3.6 / 9.6 | 3.2 / 8.2 | 3.9 / 8.2 | 2.7 / 8.7 | 3.2 / 7.6 |
| generations per 1.2 mm of an arteriole: forks with a drawn branch; forks of any kind | about 10 generations within 1.2 mm of an arteriole's length (Yu 2010, abstract) | 3.2 / 8.3 | 4.3 / 7.5 | 3.9 / 8.2 | 4.7 / 7.4 | 3.2 / 7.7 | 3.8 / 6.6 |
| Strahler orders of an arteriole: dropped along the course among drawn vessels; order at entry among drawn vessels; order at entry with the network's own arterioles | 3.5 orders within 1.2 mm of an arteriole's length (Yu 2010, abstract); orders by lumen: 8.4 / 10.9 / 17.9 / 31.5 um arterial (An 2020) | 1.1 / 2.2 / 3.2 | 1.1 / 2.3 / 4.3 | 1.4 / 2.4 / 3.6 | 1.3 / 2.3 / 4.2 | 1.2 / 2.2 / 3.2 | 1.2 / 2.2 / 4.2 |
| the same four numbers for venules: drawn side branches per mm; forks of any kind per 1.2 mm; orders dropped; order at entry with the network's own venules | - | 3.1 / 10.1 / 1.1 / 3.1 | 4.5 / 10.9 / 1.1 / 3.1 | 3.2 / 9.5 / 1.2 / 3.0 | 4.0 / 9.8 / 1.2 / 3.1 | 2.8 / 8.7 / 1.0 / 3.0 | 3.7 / 9.1 / 1.0 / 3.4 |

### Network: the labels of large vessels (3 x 3 mm; kept: drawn pieces of 15 um of average lumen and more in the superficial slab)

| quantity | real, or what is published | 6002 as specified | 6002 dissolve | 6003 as specified | 6003 dissolve | 6004 as specified | 6004 dissolve |
|---|---|---|---|---|---|---|---|
| kept length (mm/mm2) | 4.4 mm/mm2 of labelled vessel drawn 3 pixels or wider (ROSE-O); 2.8 mm/mm2 labelled 'large vessel' (OCTA-500, 3 mm; published label statistics, the set itself is not opened) | 3.95 | 2.63 | 4.09 | 2.85 | 4.19 | 2.76 |
| artery-vein crossings among kept vessels | 17.2 +- 8.4 artery-vein crossings marked on 39 images (ROSE-O); tolerance of the specification 10 to 28 (G1) | 21 | 9 | 19 | 6 | 28 | 9 |
| bifurcations: every branch kept; the parent kept | 80.5 +- 18.5 bifurcations marked (ROSE-O) | 40 / 97 | 28 / 86 | 34 / 93 | 34 / 76 | 40 / 95 | 31 / 83 |
| the same at a cut of 20 um: kept length; crossings | as above | 2.28; 8 | 2.00; 2 | 2.48; 3 | 2.12; 2 | 2.39; 6 | 2.10; 4 |
| kept arteries and veins across the 1.2 mm circle | - | 14 and 16 | 6 and 12 | 15 and 14 | 9 and 10 | 15 and 11 | 10 and 7 |
| pathway twigs where they leave a kept vessel, per mm2 of the ring: arterial; venous | 9 to 11.6 feeding and 10 to 11 draining per mm2 (An 2020, Cabral 2022): vessels of the third order (17.9 and 18.8 um) where they leave the large vessels | 7.8 / 7.8 | 4.8 / 5.8 | 7.8 / 8.7 | 6.0 / 5.2 | 8.4 / 7.8 | 6.0 / 5.0 |
| crossings of drawn arteries and veins whose lumens overlap in depth | 0 (G4) | 0 | 0 | 0 | 0 | 0 | 0 |

### Network: where the beds hang on the trees, and how far the blood has to run outside them (geometry, no solve; field proper)

| quantity | real, or what is published | 6002 as specified | 6002 dissolve | 6003 as specified | 6003 dissolve | 6004 as specified | 6004 dissolve |
|---|---|---|---|---|---|---|---|
| places on drawn arteries per mm2; share of them on arteries under 15 um; under 20 um (average lumen) | no measurement | 32.4; 0.887; 1.000 | 11.2; 0.713; 1.000 | 39.6; 0.882; 1.000 | 11.1; 0.630; 1.000 | 33.6; 0.838; 1.000 | 10.6; 0.800; 1.000 |
| places on drawn veins per mm2; share on veins under 15 um; under 20 um | no measurement | 31.4; 0.830; 0.993 | 12.4; 0.759; 0.938 | 30.7; 0.859; 0.993 | 13.7; 0.545; 0.894 | 34.2; 0.828; 0.964 | 15.3; 0.551; 0.862 |
| shortest way from a drawn artery to a drawn vein through a piece of the superficial bed, in vessels that are not drawn (mm): median / 95th percentile / longest | no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b) | 0.52 / 1.01 / 1.72 | 0.79 / 1.36 / 1.95 | 0.49 / 0.92 / 1.48 | 0.76 / 1.18 / 1.92 | 0.51 / 0.97 / 1.93 | 0.75 / 1.26 / 1.86 |
| the same from a kept artery to a kept vein, the drawn pieces under 15 um being part of the way | no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b) | 0.72 / 1.26 / 1.98 | 0.85 / 1.44 / 2.03 | 0.70 / 1.15 / 1.76 | 0.81 / 1.25 / 2.00 | 0.69 / 1.19 / 2.70 | 0.81 / 1.34 / 1.93 |
| the first of the two for all three beds: median / 95th percentile / longest | - | 0.67 / 1.11 / 1.72 | 0.78 / 1.26 / 1.95 | 0.66 / 1.08 / 1.75 | 0.76 / 1.17 / 1.92 | 0.66 / 1.07 / 1.93 | 0.76 / 1.21 / 1.86 |

### Flow by the specification's solver and boundary conditions (the judge's flow_solve.py, case A; ring of 0.5 to 1.4 mm unless said)

| quantity | real, or what is published | 6002 as specified | 6002 dissolve | 6003 as specified | 6003 dissolve | 6004 as specified | 6004 dissolve |
|---|---|---|---|---|---|---|---|
| F3 flow per capillary within 0.75 mm of the fovea (pL/s, mean per vessel between junctions) | 19.9 pL/s; tolerance +- 25 % | 11.0 | 15.9 | 21.1 | 28.6 | 11.3 | 18.1 |
| F3 speed of red cells there (mm/s): mean; median | 1.18 to 1.49 mm/s (cycle means of five studies); tolerance 1.0 to 1.6 | 0.64; 0.36 | 0.94; 0.58 | 1.28; 0.76 | 1.52; 0.87 | 0.66; 0.35 | 0.96; 0.56 |
| F4 SD over mean of capillary speed per vessel: superficial / intermediate / deep | 0.50 +- 0.056 measured (Bedggood and Metha 2012); at most 0.90 / 0.90 / 0.95 | 1.60 / 1.14 / 1.07 | 1.48 / 1.17 / 1.15 | 1.29 / 1.14 / 1.16 | 1.74 / 1.16 / 1.24 | 1.31 / 1.21 / 1.17 | 1.57 / 1.12 / 1.22 |
| F5 share of the capillary length below a tenth of the mean speed of its bed: superficial / intermediate / deep | about 2 % of capillaries without red cells; at most 0.06 in each bed | 0.146 / 0.108 / 0.101 | 0.123 / 0.104 / 0.112 | 0.131 / 0.091 / 0.088 | 0.131 / 0.108 / 0.098 | 0.131 / 0.113 / 0.112 | 0.098 / 0.103 / 0.090 |
| F6 speed in the deep bed over that in the two beds above | 0.7 +- 0.15 (Hwang 2023) | 0.66 | 0.97 | 0.50 | 1.07 | 0.63 | 1.19 |
| F7 pressure the solve needs at the arterial roots (mmHg, weighted by inflow): mean; highest | order of 5 to 15 mmHg from arteriole to venule, no measurement in man; reported, with the highest | 76.4; 719 | 67.2; 135 | 93.6; 840 | 84.3; 242 | 77.2; 663 | 61.9; 107 |
| pressure the arterial tree has there (mmHg, weighted by inflow); share of the roots whose tree pressure lies below the solved one | the tree should have what the beds need | 47.5; 0.61 | 50.5; 0.93 | 41.9; 0.95 | 46.5; 1.00 | 47.7; 0.52 | 50.5; 0.74 |
| F7 pressure from an arterial root to the nearest venous root (mmHg, weighted by inflow): as solved; what the trees leave there | order of 5 to 15 mmHg from arteriole to venule, no measurement in man; reported, with the highest | 45.6; 16.7 | 40.2; 23.4 | 58.8; 7.1 | 54.1; 16.2 | 48.0; 18.5 | 35.8; 24.4 |
| F8 share of venous roots that give blood to the beds | 0; at most 0.01 | 0.046 | 0.000 | 0.031 | 0.009 | 0.059 | 0.000 |
| could it be solved: share of the length that is not drawn without a pressure; arterial / venous roots per mm2 of what is saved | 0 | 0.0000; 32.1 / 31.9 | 0.0000; 4.8 / 5.6 | 0.0000; 37.0 / 31.2 | 0.0000; 5.0 / 8.1 | 0.0000; 32.1 / 31.9 | 0.0000; 4.5 / 7.7 |
| way of the blood through vessels that are not drawn, from the drawn artery it leaves to the drawn vein it enters (mm, by share of the blood): median / 95th percentile / longest way that carries a millionth of the inflow | no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b) | 0.54 / 1.35 / 5.69 | 0.93 / 1.63 / 5.47 | 0.53 / 1.33 / 5.26 | 0.89 / 1.65 / 7.14 | 0.58 / 1.35 / 4.93 | 0.89 / 1.61 / 6.99 |

## 2b. Eyes 6101 and 6102, on which nothing was chosen: AngioVue, form VL, one acquisition; network; flow

Measured after the design was fixed (`work/q6.sh`; `work/out/r6_dissolve_610x*.json`, `work/out/r6_id_610x*.json`;
the networks were deleted after measuring and are built again by `build.py 6101 0 0 3 PREFIX`). One thing in
them goes against a rule the design was given: in eye 6101 the slab holds more capillary with the design than
the generator laid beside the whole node table (30.1 against 28.4 mm/mm2; in eye 6102 31.9 against 32.4, in
eyes 6001 to 6004 0.5 to 1.8 less): the drive of the superficial bed was set on four eyes and does not hold in
every eye.

### Pictures: superficial slab, AngioVue 3 mm, form VL (real: ROSE-1 training, 30 scans)

| quantity | real, or what is published | 6101 as specified | 6101 dissolve | 6102 as specified | 6102 dissolve |
|---|---|---|---|---|---|
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.142 | 0.017 | 0.079 | 0.007 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.326 | 0.234 | 0.285 | 0.232 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.344 | 0.315 | 0.317 | 0.288 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.470 | 0.317 | 0.473 | 0.280 |
| largest piece, share of the line, at 15 mm/mm2 | 0.110 (0.042) | 0.254 | 0.136 | 0.245 | 0.072 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 7.5 | 4.7 | 6.7 | 4.0 |
| alignment between strands (300 um blocks, 0.3 W) | 0.187 (0.105) | -0.180 | 0.038 | -0.241 | -0.040 |
| beading: SD over the mean brightness along a line | 0.197 (0.011) | 0.170 | 0.189 | 0.174 | 0.188 |
| floor level (W) | 0.141 (0.016) | 0.145 | 0.128 | 0.145 | 0.125 |
| grain of the floor (W) | 0.042 (0.006) | 0.031 | 0.023 | 0.032 | 0.024 |
| tracer (0.25 W): free ends per mm | 10.09 (4.35) | 7.79 | 10.19 | 11.33 | 13.61 |
| vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 5.3 +- 2.3 / 10.1 +- 2.8 / 12.4 +- 3.1 / 13.7 +- 2.9 | 4.0 / 9.0 / 17.0 / 26.0 | 7.0 / 11.0 / 14.0 / 24.0 | 9.0 / 13.0 / 23.0 / 26.0 | 6.0 / 11.0 / 16.0 / 20.0 |
| spokes among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py: straight over 200 um, within 20 degrees of the radius) | 0.8 +- 0.8 / 1.7 +- 1.3 / 2.7 +- 1.9 / 4.0 +- 2.0 | 1.0 / 4.0 / 15.0 / 15.0 | 0.0 / 2.0 / 9.0 / 9.0 | 3.0 / 6.0 / 10.0 / 15.0 | 2.0 / 2.0 / 4.0 / 10.0 |
| on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more | 0.8 / 3.2 / 5.0 / 3.6 / 1.1 | 3.0 / 9.0 / 10.0 / 4.0 / 0.0 | 3.0 / 5.0 / 10.0 / 6.0 / 0.0 | 8.0 / 10.0 / 4.0 / 4.0 / 0.0 | 4.0 / 6.0 / 4.0 / 6.0 / 0.0 |
| of them 26 um and wider | 9.6 | 14.0 | 16.0 | 8.0 | 10.0 |
| bright lines at or above 0.50 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 9.5 +- 2.7 / 15.2 +- 3.5 / 18.2 +- 3.8 / 20.0 +- 4.1 | 6.0 / 22.0 / 33.0 / 39.0 | 3.0 / 7.0 / 14.0 / 20.0 | 9.0 / 20.0 / 28.0 / 24.0 | 6.0 / 9.0 / 10.0 / 17.0 |
| bright lines at or above 0.60 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 5.6 +- 1.9 / 10.4 +- 2.7 / 12.7 +- 2.5 / 14.9 +- 2.8 | 2.0 / 11.0 / 20.0 / 31.0 | 2.0 / 5.0 / 13.0 / 18.0 | 2.0 / 13.0 / 20.0 / 20.0 | 3.0 / 8.0 / 10.0 / 15.0 |
| straight radial lines among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py: 3 um rms from a line over 150 um) | 0.5 +- 0.9 / 0.7 +- 1.0 / 1.6 +- 1.2 / 2.1 +- 1.6 | 1.0 / 2.0 / 8.0 / 11.0 | 0.0 / 0.0 / 6.0 / 3.0 | 3.0 / 5.0 / 6.0 / 10.0 | 1.0 / 2.0 / 2.0 / 6.0 |

### Network: what the superficial slab holds in the ring of 0.5 to 1.4 mm (projected length, mm/mm2)

| quantity | real, or what is published | 6101 as specified | 6101 dissolve | 6102 as specified | 6102 dissolve |
|---|---|---|---|---|---|
| drawn vessels by lumen: under 12 / 12 to 15 / 15 to 20 / 20 to 25 / 25 um and more | no measurement by lumen; the experiment's reading of pictures: fewer vessels that stand out than the node tables hold, and those wider and longer | 1.57 / 1.94 / 1.67 / 1.21 / 1.31 | 0.37 / 0.26 / 0.52 / 0.69 / 1.30 | 2.07 / 1.54 / 1.57 / 1.01 / 1.11 | 0.43 / 0.25 / 0.83 / 0.62 / 1.11 |
| drawn vessels: all; of them under 15 um; under 20 um | - | 7.69 / 3.51 / 5.17 | 3.13 / 0.63 / 1.15 | 7.31 / 3.61 / 5.19 | 3.24 / 0.68 / 1.50 |
| capillaries of the three beds in the slab | - | 28.4 | 30.1 | 32.4 | 31.9 |
| bed of the nerve fibre layer | the rule of the specification gives about 2 mm/mm2 in this ring (none temporally) | 4.8 | 4.8 | 3.6 | 3.4 |
| other arterioles and venules that the network adds: all; of 10 um and more | - | 1.35 / 0.66 | 1.36 / 0.57 | 1.31 / 0.38 | 0.96 / 0.16 |
| drawn length of the ring that lies below the slab | 0 by section 3.4 of the specification | 0.00 | 0.00 | 0.00 | 0.00 |

### Network: drawn pieces of the superficial slab across circles of 0.6 / 0.8 / 1.0 / 1.2 mm about the fovea, by the lumen the eye has

| quantity | real, or what is published | 6101 as specified | 6101 dissolve | 6102 as specified | 6102 dissolve |
|---|---|---|---|---|---|
| all | vessels that stand out in real pictures: 4.5 to 5.3 / 8.9 to 10.1 / 11.9 to 12.6 / 13.7 to 15.5 (Triton, PLEX Elite, AngioVue) | 11 / 34 / 36 / 55 | 3 / 11 / 17 / 23 | 19 / 28 / 37 / 45 | 8 / 12 / 14 / 18 |
| of 15 um and more | - | 2 / 11 / 26 / 32 | 2 / 8 / 14 / 19 | 6 / 13 / 20 / 23 | 6 / 10 / 11 / 15 |
| of 20 um and more | - | 2 / 4 / 14 / 22 | 2 / 4 / 12 / 16 | 1 / 6 / 12 / 17 | 1 / 6 / 11 / 10 |
| of 25 um and more | 9.6 of the vessels that stand out on the 1.2 mm circle look 26 um or wider (Triton) | 0 / 1 / 7 / 16 | 0 / 1 / 7 / 16 | 1 / 1 / 6 / 9 | 1 / 1 / 6 / 9 |

### Network: the vessels that supply the macula and how they branch (drawn vessels of 20 um and more where they cross the 1.5 mm circle towards their tips; 1.2 mm of the main course)

| quantity | real, or what is published | 6101 as specified | 6101 dissolve | 6102 as specified | 6102 dissolve |
|---|---|---|---|---|---|
| supplying vessels: all; arterial | about 9 pairs of arterioles and venules supply the parafovea (Yu 2010, abstract); 7 pairs obvious on a 3 x 3 mm scan (Bonnin 2015, abstract): 14 to 18 vessels, 7 to 9 arterial | 33; 17 | 26; 13 | 22; 9 | 18; 8 |
| side branches per mm of a supplying arteriole: drawn ones; everything that leaves it (drawn, added arterioles, capillaries) | no count published; 10 generations in 1.2 mm are about 8 forks per mm if each is a side branch of the main course | 2.2 / 9.2 | 3.4 / 8.0 | 2.9 / 10.4 | 3.9 / 9.0 |
| generations per 1.2 mm of an arteriole: forks with a drawn branch; forks of any kind | about 10 generations within 1.2 mm of an arteriole's length (Yu 2010, abstract) | 2.6 / 8.1 | 4.1 / 7.0 | 3.5 / 9.6 | 4.6 / 7.8 |
| Strahler orders of an arteriole: dropped along the course among drawn vessels; order at entry among drawn vessels; order at entry with the network's own arterioles | 3.5 orders within 1.2 mm of an arteriole's length (Yu 2010, abstract); orders by lumen: 8.4 / 10.9 / 17.9 / 31.5 um arterial (An 2020) | 0.8 / 1.9 / 3.1 | 0.8 / 1.9 / 3.9 | 1.1 / 2.1 / 3.2 | 1.2 / 2.2 / 4.4 |
| the same four numbers for venules: drawn side branches per mm; forks of any kind per 1.2 mm; orders dropped; order at entry with the network's own venules | - | 2.5 / 9.3 / 1.1 / 2.8 | 3.7 / 8.5 / 1.1 / 2.8 | 2.9 / 9.4 / 1.1 / 2.9 | 4.4 / 10.5 / 1.0 / 3.2 |

### Network: the labels of large vessels (3 x 3 mm; kept: drawn pieces of 15 um of average lumen and more in the superficial slab)

| quantity | real, or what is published | 6101 as specified | 6101 dissolve | 6102 as specified | 6102 dissolve |
|---|---|---|---|---|---|
| kept length (mm/mm2) | 4.4 mm/mm2 of labelled vessel drawn 3 pixels or wider (ROSE-O); 2.8 mm/mm2 labelled 'large vessel' (OCTA-500, 3 mm; published label statistics, the set itself is not opened) | 3.69 | 2.59 | 3.74 | 2.52 |
| artery-vein crossings among kept vessels | 17.2 +- 8.4 artery-vein crossings marked on 39 images (ROSE-O); tolerance of the specification 10 to 28 (G1) | 16 | 3 | 13 | 4 |
| bifurcations: every branch kept; the parent kept | 80.5 +- 18.5 bifurcations marked (ROSE-O) | 31 / 92 | 25 / 78 | 35 / 92 | 29 / 74 |
| the same at a cut of 20 um: kept length; crossings | as above | 2.27; 2 | 2.00; 2 | 2.20; 0 | 1.87; 0 |
| kept arteries and veins across the 1.2 mm circle | - | 16 and 15 | 9 and 9 | 11 and 13 | 8 and 8 |
| pathway twigs where they leave a kept vessel, per mm2 of the ring: arterial; venous | 9 to 11.6 feeding and 10 to 11 draining per mm2 (An 2020, Cabral 2022): vessels of the third order (17.9 and 18.8 um) where they leave the large vessels | 7.8 / 8.9 | 5.6 / 6.5 | 7.4 / 8.6 | 5.8 / 5.4 |
| crossings of drawn arteries and veins whose lumens overlap in depth | 0 (G4) | 0 | 0 | 0 | 0 |

### Network: where the beds hang on the trees, and how far the blood has to run outside them (geometry, no solve; field proper)

| quantity | real, or what is published | 6101 as specified | 6101 dissolve | 6102 as specified | 6102 dissolve |
|---|---|---|---|---|---|
| places on drawn arteries per mm2; share of them on arteries under 15 um; under 20 um (average lumen) | no measurement | 28.3; 0.980; 1.000 | 7.9; 0.859; 0.986 | 36.6; 0.897; 1.000 | 10.2; 0.761; 1.000 |
| places on drawn veins per mm2; share on veins under 15 um; under 20 um | no measurement | 25.9; 0.863; 0.948 | 12.0; 0.639; 0.880 | 31.2; 0.890; 0.964 | 14.4; 0.562; 0.885 |
| shortest way from a drawn artery to a drawn vein through a piece of the superficial bed, in vessels that are not drawn (mm): median / 95th percentile / longest | no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b) | 0.54 / 1.00 / 1.58 | 0.80 / 1.41 / 1.72 | 0.49 / 0.94 / 1.51 | 0.73 / 1.33 / 1.85 |
| the same from a kept artery to a kept vein, the drawn pieces under 15 um being part of the way | no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b) | 0.76 / 1.31 / 1.85 | 0.88 / 1.48 / 1.83 | 0.71 / 1.21 / 1.62 | 0.79 / 1.40 / 1.96 |
| the first of the two for all three beds: median / 95th percentile / longest | - | 0.66 / 1.06 / 1.75 | 0.77 / 1.27 / 1.75 | 0.66 / 1.03 / 1.59 | 0.80 / 1.27 / 1.85 |

### Flow by the specification's solver and boundary conditions (the judge's flow_solve.py, case A; ring of 0.5 to 1.4 mm unless said)

| quantity | real, or what is published | 6101 as specified | 6101 dissolve | 6102 as specified | 6102 dissolve |
|---|---|---|---|---|---|
| F3 flow per capillary within 0.75 mm of the fovea (pL/s, mean per vessel between junctions) | 19.9 pL/s; tolerance +- 25 % | 12.7 | 15.0 | 11.6 | 19.0 |
| F3 speed of red cells there (mm/s): mean; median | 1.18 to 1.49 mm/s (cycle means of five studies); tolerance 1.0 to 1.6 | 0.61; 0.34 | 0.67; 0.35 | 0.78; 0.47 | 1.18; 0.63 |
| F4 SD over mean of capillary speed per vessel: superficial / intermediate / deep | 0.50 +- 0.056 measured (Bedggood and Metha 2012); at most 0.90 / 0.90 / 0.95 | 1.47 / 1.16 / 1.24 | 1.44 / 1.22 / 1.20 | 1.38 / 1.18 / 1.04 | 1.31 / 1.12 / 1.17 |
| F5 share of the capillary length below a tenth of the mean speed of its bed: superficial / intermediate / deep | about 2 % of capillaries without red cells; at most 0.06 in each bed | 0.122 / 0.121 / 0.121 | 0.109 / 0.116 / 0.114 | 0.118 / 0.096 / 0.089 | 0.116 / 0.107 / 0.097 |
| F6 speed in the deep bed over that in the two beds above | 0.7 +- 0.15 (Hwang 2023) | 0.72 | 1.16 | 0.54 | 1.05 |
| F7 pressure the solve needs at the arterial roots (mmHg, weighted by inflow): mean; highest | order of 5 to 15 mmHg from arteriole to venule, no measurement in man; reported, with the highest | 50.8; 191 | 46.2; 99 | 66.6; 356 | 68.3; 156 |
| pressure the arterial tree has there (mmHg, weighted by inflow); share of the roots whose tree pressure lies below the solved one | the tree should have what the beds need | 50.8; 0.21 | 53.0; 0.23 | 46.7; 0.60 | 50.0; 0.80 |
| F7 pressure from an arterial root to the nearest venous root (mmHg, weighted by inflow): as solved; what the trees leave there | order of 5 to 15 mmHg from arteriole to venule, no measurement in man; reported, with the highest | 28.0; 28.0 | 24.6; 31.3 | 42.2; 22.4 | 45.7; 27.4 |
| F8 share of venous roots that give blood to the beds | 0; at most 0.01 | 0.051 | 0.008 | 0.017 | 0.009 |
| could it be solved: share of the length that is not drawn without a pressure; arterial / venous roots per mm2 of what is saved | 0 | 0.0000; 26.3 / 27.4 | 0.0000; 3.8 / 8.2 | 0.0000; 35.5 / 31.9 | 0.0000; 5.3 / 7.6 |
| way of the blood through vessels that are not drawn, from the drawn artery it leaves to the drawn vein it enters (mm, by share of the blood): median / 95th percentile / longest way that carries a millionth of the inflow | no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b) | 0.54 / 1.26 / 5.02 | 0.84 / 1.64 / 7.85 | 0.54 / 1.23 / 4.51 | 0.89 / 1.63 / 5.93 |

## 3. The rule tests

**Eye 6001** is in the table of section 1 (no piece differs). **Eyes 6101 and 6102**, on which no parameter was
chosen (`final/rules_6101.json`, `final/rules_6102.json`; harness `rules.py` with this prototype's `build.py` as
the builder: 3 mm at the fovea, 4 mm about (0.5, 0), 3 mm about (0.137, -0.291), three processes, three hash
seeds, three comparisons):

| quantity | eye 6101 |
|---|---|
| pieces of the 3 mm field proper (3 mm at the fovea in 4 mm about (0.5, 0)) | 75728 |
| of them without the same piece in the other field | 0 |
| pieces of the other field in that region without the same piece in the 3 mm field | 0 |
| with another lumen | 0 |
| with another kind, bed or role | 0 |
| the same over field and margin: without the same piece / another lumen / another label | [0, 0, 0] |
| of the pieces without a partner over field and margin, by bed | {'nerve fibre layer': 0, 'superficial': 0, 'intermediate': 0, 'deep': 0, 'connecting': 0} |
| largest count of differing pieces in a field proper, over all comparisons | 0 |

| quantity | eye 6102 |
|---|---|
| pieces of the 3 mm field proper (3 mm at the fovea in 4 mm about (0.5, 0)) | 83345 |
| of them without the same piece in the other field | 0 |
| pieces of the other field in that region without the same piece in the 3 mm field | 0 |
| with another lumen | 0 |
| with another kind, bed or role | 0 |
| the same over field and margin: without the same piece / another lumen / another label | [0, 0, 0] |
| of the pieces without a partner over field and margin, by bed | {'nerve fibre layer': 0, 'superficial': 0, 'intermediate': 0, 'deep': 0, 'connecting': 0} |
| largest count of differing pieces in a field proper, over all comparisons | 0 |

**Eye 6001 as a 6 mm field against its 3 mm field** (`final/six_mm_6001.json`; the judge's `same_tissue.compare`
called as the harness's rule test calls it, `work/compare_fields.py`):

| region | pieces of the 3 mm field | without the same piece in the 6 mm field | pieces of the 6 mm field there without the same piece | with another lumen | with another kind, bed or role |
|---|---|---|---|---|---|
| field proper | 93733 | 0 | 0 | 0 | 0 |
| field and margin | 153065 | 0 | 0 | 0 | 0 |

The network rows of the 6 mm field (no picture, no flow): `final/dissolve_6001_6mm_network.md`.

What these tests cannot say (the harness's README, 4.5): that a rule has a bounded reach; that no generator
with state is used (only that none shows in these fields and hash seeds). The design's own part is a function
of the node table of the whole eye, made before any field is laid (`design.md`, section 6).

## 4. Cost (one process, one thread, nice 15, the shared machine at a load of about 5)

| what | seconds | peak memory |
|---|---|---|
| the drawn table of an eye (`dissolve.apply`, 61,000 rows) | 1 | - |
| a 3 mm field, eyes 6001 / 6002 / 6003 / 6004 (`build.py`) | 25.7 / 20.1 / 19.5 / 22.5 | 448 / 395 / 398 / 370 MB |
| the 6 mm field of eye 6001 (441199 pieces) | 55.7 | 640 MB |
| the harness's full table of eye 6001 with the rule test | 446 (pictures 193 and 140, network 2, flow 12, rules 98) | - |

Three later rebuilds of the 3 mm field of eye 6001 as delivered took 16.0, 19.0 and 22.5 s; the first field of
the study (a cut of 20 um with the generator's own entries) 12.0 s; the generator as specified 12 to 18 s by
its own README.
