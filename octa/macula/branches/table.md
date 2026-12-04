# The harness's tables for the design "branches"

Macula study, 3 December 2026. Made by `octa/macula/harness` (`measure.py`, `table.py`; rows, definitions, the
file behind every real value and what a row cannot say: its `README.md`, section 4) and, for part 3, by
`work/code/collect.py` from the same result files and from the checks of the plan. No number of a network was typed; the real values of part 3 are the harness's, copied into `collect.py`.
There is no score: each quantity stands by itself, the real value beside the network's.

- **The networks.** "branches": the prototype of this folder (`proto/`), built by the harness's `build_field.py`;
  eyes 6001 to 6004 are in `networks/`. "As specified": the bed generator of the study with every row of the
  node table drawn (for eye 6001 the harness's own result of the start table, `harness/out/bed_generator_6001.json`;
  for the other eyes built here from `harness/work/bed_proto/proto` and measured, then deleted).
- **A probe is no design**: pieces are left out of the drawing only. "No bed of the nerve fibre layer" leaves
  out the generator's nerve fibre bed, which is not this design's; every vessel of the network that is left
  still carries its blood. "No such bed and no drawn vessel under 15 um" is the probe of the study (the
  harness's result).
- **How firm a cell is.** Part 1: the mean of two acquisitions (seeds 1 and 2); the last column is the SD of one
  acquisition pooled over the columns; less than twice that between two columns is nothing. Parts 2 and 3: one
  acquisition on the AngioVue in form VL for the eyes other than 6001; less than three times the SD is
  nothing there.
- **The flow rows** are the judge's solve (case A). In a network of the design the branches are solved with
  the beds (they are no rows of the node table), and the roots are where branches leave kept vessels; in the
  network as specified the thin rows of the node table stand outside the solve. The two columns are not the
  same question: `design.md`, section 3.5.
- **Results**: `work/out/final_6001.json` (full, `--final`, with the rule test), `work/out/quick_<eye>.json`,
  `work/out/specquick_<eye>.json`, the probes `work/out/final_6001__probe_no_nfl.json` and
  `work/out/spec_6001__probe_no_nfl_final.json`, `work/out/rules_<eye>.json`, `work/out/rules_6001_6mm.json`,
  `work/out/check_plan_<eye>.json`.

## Part 1. Eye 6001, 3 mm at the fovea: the full table (two acquisitions, both devices, forms VL and VLB; network; flow; rules)

### Pictures: superficial slab, AngioVue 3 mm, form VL (real: ROSE-1 training, 30 scans)

| quantity | real, or what is published | bed generator as specified | branches | as specified, probe: no bed of the nerve fibre layer | branches, probe: no bed of the nerve fibre layer | as specified, probe: no such bed and no drawn vessel under 15 um | SD of one acquisition |
|---|---|---|---|---|---|---|---|
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.211 | 0.080 | 0.120 | 0.032 | 0.011 | 0.004 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.288 | 0.228 | 0.223 | 0.160 | 0.159 | 0.023 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.384 | 0.374 | 0.362 | 0.346 | 0.327 | 0.003 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.384 | 0.384 | 0.422 | 0.408 | 0.288 | 0.011 |
| largest piece, share of the line, at 15 mm/mm2 | 0.110 (0.042) | 0.116 | 0.197 | 0.173 | 0.151 | 0.065 | 0.027 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 8.5 | 7.8 | 7.7 | 6.9 | 5.6 | 0.2 |
| alignment between strands (300 um blocks, 0.3 W) | 0.187 (0.105) | -0.201 | -0.176 | -0.165 | -0.203 | -0.177 | 0.019 |
| beading: SD over the mean brightness along a line | 0.197 (0.011) | 0.168 | 0.174 | 0.175 | 0.184 | 0.195 | 0.005 |
| floor level (W) | 0.141 (0.016) | 0.206 | 0.197 | 0.183 | 0.168 | 0.161 | 0.001 |
| grain of the floor (W) | 0.042 (0.006) | 0.051 | 0.048 | 0.048 | 0.048 | 0.048 | 0.002 |
| tracer (0.25 W): free ends per mm | 10.09 (4.35) | 6.29 | 6.29 | 7.55 | 8.43 | 9.75 | 0.29 |
| vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 5.3 +- 2.3 / 10.1 +- 2.8 / 12.4 +- 3.1 / 13.7 +- 2.9 | 4.0 / 7.0 / 11.0 / 19.0 | 4.5 / 13.0 / 13.5 / 24.0 | 4.5 / 7.5 / 11.5 / 22.0 | 8.0 / 13.5 / 15.0 / 25.0 | 5.5 / 10.5 / 17.0 / 25.0 | 1.8 / 2.3 / 3.1 / 2.8 |
| spokes among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py: straight over 200 um, within 20 degrees of the radius) | 0.8 +- 0.8 / 1.7 +- 1.3 / 2.7 +- 1.9 / 4.0 +- 2.0 | 2.5 / 2.5 / 7.0 / 14.0 | 1.0 / 2.0 / 4.5 / 7.5 | 2.5 / 2.0 / 6.5 / 15.0 | 1.0 / 2.0 / 4.0 / 8.0 | 1.5 / 3.0 / 7.0 / 9.0 | 0.5 / 0.3 / 0.8 / 0.9 |
| on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more | 0.8 / 3.2 / 5.0 / 3.6 / 1.1 | 0.5 / 10.5 / 6.0 / 1.5 / 0.5 | 4.5 / 8.5 / 7.0 / 2.5 / 1.5 | 1.5 / 10.0 / 7.5 / 2.5 / 0.5 | 8.0 / 8.5 / 4.5 / 3.0 / 1.0 | 3.0 / 13.0 / 6.0 / 2.5 / 0.5 | 2.3 / 2.2 / 1.2 / 1.3 / 0.6 |
| of them 26 um and wider | 9.6 | 8.0 | 11.0 | 10.5 | 8.5 | 9.0 | 1.0 |
| bright lines at or above 0.50 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 9.5 +- 2.7 / 15.2 +- 3.5 / 18.2 +- 3.8 / 20.0 +- 4.1 | 9.0 / 22.5 / 29.5 / 44.5 | 7.0 / 18.5 / 24.0 / 35.5 | 8.5 / 24.0 / 27.5 / 38.0 | 6.5 / 18.0 / 22.0 / 30.0 | 4.0 / 13.0 / 17.5 / 27.5 | 0.8 / 1.2 / 1.8 / 2.2 |
| bright lines at or above 0.60 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 5.6 +- 1.9 / 10.4 +- 2.7 / 12.7 +- 2.5 / 14.9 +- 2.8 | 5.5 / 12.5 / 16.0 / 26.5 | 4.0 / 10.0 / 13.5 / 21.5 | 5.5 / 12.0 / 16.0 / 25.5 | 4.5 / 10.0 / 13.0 / 22.0 | 4.0 / 8.5 / 15.0 / 23.5 | 0.5 / 1.2 / 0.9 / 1.3 |
| straight radial lines among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py: 3 um rms from a line over 150 um) | 0.5 +- 0.9 / 0.7 +- 1.0 / 1.6 +- 1.2 / 2.1 +- 1.6 | 2.0 / 2.5 / 4.5 / 7.5 | 0.5 / 1.0 / 4.0 / 5.0 | 1.5 / 4.0 / 4.5 / 7.5 | 0.5 / 0.0 / 4.0 / 7.0 | 1.0 / 1.5 / 6.0 / 6.5 | 0.5 / 0.8 / 1.0 / 1.8 |

### Pictures: superficial slab, AngioVue 3 mm, form VLB (real: ROSE-1 training, 30 scans)

| quantity | real, or what is published | bed generator as specified | branches | as specified, probe: no such bed and no drawn vessel under 15 um | SD of one acquisition |
|---|---|---|---|---|---|
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.189 | 0.080 | 0.011 | 0.007 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.279 | 0.199 | 0.123 | 0.023 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.383 | 0.370 | 0.322 | 0.004 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.415 | 0.381 | 0.282 | 0.012 |
| largest piece, share of the line, at 15 mm/mm2 | 0.110 (0.042) | 0.145 | 0.164 | 0.071 | 0.042 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 8.7 | 7.9 | 5.7 | 0.2 |
| alignment between strands (300 um blocks, 0.3 W) | 0.187 (0.105) | -0.187 | -0.209 | -0.167 | 0.022 |
| beading: SD over the mean brightness along a line | 0.197 (0.011) | 0.171 | 0.177 | 0.200 | 0.003 |
| floor level (W) | 0.141 (0.016) | 0.200 | 0.191 | 0.157 | 0.001 |
| grain of the floor (W) | 0.042 (0.006) | 0.047 | 0.048 | 0.048 | 0.000 |
| tracer (0.25 W): free ends per mm | 10.09 (4.35) | 7.36 | 7.24 | 11.13 | 0.31 |
| vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 5.3 +- 2.3 / 10.1 +- 2.8 / 12.4 +- 3.1 / 13.7 +- 2.9 | 5.0 / 7.5 / 11.0 / 15.5 | 5.0 / 12.0 / 11.5 / 20.5 | 5.0 / 11.0 / 19.0 / 25.5 | 1.4 / 1.7 / 2.6 / 1.4 |
| spokes among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py: straight over 200 um, within 20 degrees of the radius) | 0.8 +- 0.8 / 1.7 +- 1.3 / 2.7 +- 1.9 / 4.0 +- 2.0 | 3.5 / 2.0 / 8.0 / 13.5 | 0.5 / 1.5 / 4.0 / 7.5 | 2.0 / 2.5 / 6.5 / 9.0 | 0.6 / 0.6 / 0.9 / 0.6 |
| on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more | 0.8 / 3.2 / 5.0 / 3.6 / 1.1 | 0.0 / 7.0 / 5.5 / 2.0 / 1.0 | 2.5 / 9.5 / 5.0 / 2.5 / 1.0 | 2.5 / 13.5 / 6.0 / 2.5 / 1.0 | 0.6 / 1.0 / 1.7 / 0.6 / 0.0 |
| of them 26 um and wider | 9.6 | 8.5 | 8.5 | 9.5 | 1.4 |
| bright lines at or above 0.50 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 9.5 +- 2.7 / 15.2 +- 3.5 / 18.2 +- 3.8 / 20.0 +- 4.1 | 8.0 / 21.5 / 29.5 / 44.5 | 8.5 / 19.0 / 23.0 / 37.0 | 4.5 / 12.0 / 17.0 / 27.5 | 0.6 / 0.4 / 0.9 / 1.5 |
| bright lines at or above 0.60 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 5.6 +- 1.9 / 10.4 +- 2.7 / 12.7 +- 2.5 / 14.9 +- 2.8 | 5.5 / 11.5 / 16.0 / 25.0 | 4.0 / 10.0 / 14.5 / 23.0 | 4.0 / 8.5 / 15.0 / 23.5 | 0.4 / 1.0 / 0.9 / 0.9 |
| straight radial lines among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py: 3 um rms from a line over 150 um) | 0.5 +- 0.9 / 0.7 +- 1.0 / 1.6 +- 1.2 / 2.1 +- 1.6 | 2.0 / 3.5 / 3.5 / 6.5 | 0.5 / 1.0 / 4.0 / 5.0 | 0.5 / 1.5 / 5.0 / 6.0 | 0.6 / 1.3 / 0.4 / 0.9 |

### Pictures: superficial slab, Triton 3 mm, form VL (real: OCTAGON, 36 eyes)

| quantity | real, or what is published | bed generator as specified | branches | as specified, probe: no bed of the nerve fibre layer | branches, probe: no bed of the nerve fibre layer | as specified, probe: no such bed and no drawn vessel under 15 um | SD of one acquisition |
|---|---|---|---|---|---|---|---|
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.018 (0.018) | 0.278 | 0.149 | 0.152 | 0.057 | 0.012 | 0.023 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.158 (0.045) | 0.301 | 0.276 | 0.279 | 0.236 | 0.176 | 0.018 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.341 (0.025) | 0.396 | 0.385 | 0.374 | 0.360 | 0.339 | 0.001 |
| share of the line in links at 14 mm/mm2 | 0.311 (0.029) | 0.390 | 0.368 | 0.426 | 0.396 | 0.295 | 0.029 |
| largest piece, share of the line, at 15 mm/mm2 | 0.096 (0.045) | 0.147 | 0.144 | 0.163 | 0.151 | 0.061 | 0.016 |
| length of line at 0.5 W (mm/mm2) | 6.5 (1.3) | 8.7 | 8.1 | 8.0 | 7.1 | 5.7 | 0.1 |
| alignment between strands (300 um blocks, 0.3 W) | 0.094 (0.128) | -0.175 | -0.187 | -0.176 | -0.188 | -0.115 | 0.029 |
| beading: SD over the mean brightness along a line | 0.181 (0.008) | 0.150 | 0.156 | 0.155 | 0.164 | 0.172 | 0.002 |
| floor level (W) | 0.178 (0.014) | 0.229 | 0.222 | 0.209 | 0.198 | 0.190 | 0.001 |
| grain of the floor (W) | 0.055 (0.003) | 0.062 | 0.059 | 0.059 | 0.056 | 0.056 | 0.003 |
| tracer (0.25 W): free ends per mm | 10.39 (2.15) | 5.83 | 6.23 | 6.87 | 7.58 | 9.14 | 0.30 |
| vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 4.5 +- 1.5 / 8.9 +- 2.3 / 11.9 +- 2.5 / 15.5 +- 2.6 | 7.5 / 11.0 / 15.0 / 24.5 | 3.5 / 13.5 / 13.5 / 22.0 | 7.0 / 10.0 / 16.5 / 25.0 | 8.0 / 14.5 / 15.0 / 22.5 | 5.5 / 10.5 / 18.5 / 26.0 | 0.8 / 1.8 / 2.7 / 1.7 |
| spokes among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py: straight over 200 um, within 20 degrees of the radius) | 0.8 +- 1.0 / 2.2 +- 1.2 / 3.2 +- 1.7 / 3.6 +- 1.6 | 4.5 / 4.5 / 9.0 / 12.0 | 0.5 / 0.5 / 3.0 / 7.0 | 4.5 / 4.0 / 8.0 / 11.5 | 0.5 / 0.5 / 2.5 / 8.0 | 2.0 / 3.5 / 7.0 / 9.5 | 0.6 / 0.6 / 0.7 / 1.6 |
| on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more | 1.5 / 4.4 / 4.6 / 3.3 / 1.7 | 5.0 / 11.5 / 5.0 / 2.0 / 1.0 | 4.0 / 10.0 / 5.0 / 2.0 / 1.0 | 5.0 / 10.0 / 5.0 / 4.0 / 1.0 | 6.0 / 10.0 / 3.0 / 2.5 / 1.0 | 7.0 / 9.0 / 5.0 / 3.5 / 1.5 | 1.5 / 3.8 / 2.0 / 1.0 / 0.3 |
| of them 26 um and wider | 9.6 | 8.0 | 8.0 | 10.0 | 6.5 | 10.0 | 1.1 |
| bright lines at or above 0.50 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 5.0 +- 1.9 / 10.3 +- 2.5 / 15.1 +- 3.3 / 19.8 +- 4.0 | 11.5 / 24.0 / 28.5 / 48.5 | 8.5 / 19.0 / 26.0 / 40.0 | 12.5 / 24.5 / 29.0 / 41.5 | 7.5 / 17.5 / 21.0 / 33.5 | 5.5 / 14.0 / 18.0 / 28.5 | 1.1 / 2.4 / 2.1 / 0.9 |
| bright lines at or above 0.60 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 2.3 +- 1.8 / 6.2 +- 1.5 / 10.3 +- 1.9 / 13.9 +- 2.6 | 7.0 / 13.0 / 19.5 / 30.0 | 5.0 / 11.0 / 15.5 / 21.5 | 7.0 / 12.5 / 19.5 / 29.0 | 5.0 / 10.5 / 14.5 / 22.5 | 4.0 / 10.0 / 16.5 / 25.0 | 0.0 / 0.8 / 1.1 / 0.8 |
| straight radial lines among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py: 3 um rms from a line over 150 um) | 0.6 +- 0.8 / 1.1 +- 1.0 / 2.0 +- 1.3 / 2.1 +- 1.4 | 1.5 / 3.0 / 6.0 / 8.5 | 0.5 / 0.0 / 3.0 / 6.0 | 3.0 / 3.0 / 5.5 / 8.5 | 0.5 / 0.0 / 3.5 / 7.0 | 1.0 / 2.0 / 6.0 / 8.0 | 0.5 / 1.1 / 1.3 / 0.8 |

### Pictures: superficial slab, Triton 3 mm, form VLB (real: OCTAGON, 36 eyes)

| quantity | real, or what is published | bed generator as specified | branches | as specified, probe: no such bed and no drawn vessel under 15 um | SD of one acquisition |
|---|---|---|---|---|---|
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.018 (0.018) | 0.239 | 0.083 | 0.014 | 0.023 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.158 (0.045) | 0.275 | 0.214 | 0.128 | 0.027 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.341 (0.025) | 0.393 | 0.384 | 0.336 | 0.003 |
| share of the line in links at 14 mm/mm2 | 0.311 (0.029) | 0.384 | 0.362 | 0.288 | 0.017 |
| largest piece, share of the line, at 15 mm/mm2 | 0.096 (0.045) | 0.110 | 0.128 | 0.060 | 0.029 |
| length of line at 0.5 W (mm/mm2) | 6.5 (1.3) | 9.0 | 8.3 | 6.1 | 0.1 |
| alignment between strands (300 um blocks, 0.3 W) | 0.094 (0.128) | -0.184 | -0.196 | -0.145 | 0.013 |
| beading: SD over the mean brightness along a line | 0.181 (0.008) | 0.158 | 0.160 | 0.187 | 0.003 |
| floor level (W) | 0.178 (0.014) | 0.219 | 0.212 | 0.182 | 0.001 |
| grain of the floor (W) | 0.055 (0.003) | 0.062 | 0.059 | 0.056 | 0.003 |
| tracer (0.25 W): free ends per mm | 10.39 (2.15) | 7.36 | 7.65 | 10.88 | 0.27 |
| vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 4.5 +- 1.5 / 8.9 +- 2.3 / 11.9 +- 2.5 / 15.5 +- 2.6 | 5.0 / 9.5 / 11.5 / 19.0 | 4.0 / 11.5 / 12.5 / 23.5 | 5.5 / 13.0 / 20.5 / 26.0 | 2.0 / 2.5 / 3.1 / 3.2 |
| spokes among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py: straight over 200 um, within 20 degrees of the radius) | 0.8 +- 1.0 / 2.2 +- 1.2 / 3.2 +- 1.7 / 3.6 +- 1.6 | 4.0 / 2.5 / 7.5 / 12.0 | 0.5 / 1.0 / 3.5 / 7.0 | 2.0 / 3.5 / 6.0 / 9.5 | 0.9 / 0.6 / 0.6 / 0.9 |
| on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more | 1.5 / 4.4 / 4.6 / 3.3 / 1.7 | 2.0 / 8.0 / 5.5 / 3.0 / 0.5 | 4.0 / 11.0 / 4.5 / 3.0 / 1.0 | 7.5 / 9.0 / 6.0 / 2.5 / 1.0 | 2.3 / 1.2 / 1.0 / 0.9 / 0.4 |
| of them 26 um and wider | 9.6 | 9.0 | 8.5 | 9.5 | 0.6 |
| bright lines at or above 0.50 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 5.0 +- 1.9 / 10.3 +- 2.5 / 15.1 +- 3.3 / 19.8 +- 4.0 | 11.5 / 20.0 / 29.5 / 47.0 | 7.0 / 19.0 / 24.5 / 42.0 | 5.0 / 13.0 / 18.5 / 29.0 | 1.5 / 1.8 / 1.4 / 0.0 |
| bright lines at or above 0.60 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 2.3 +- 1.8 / 6.2 +- 1.5 / 10.3 +- 1.9 / 13.9 +- 2.6 | 6.5 / 11.5 / 20.0 / 30.5 | 5.0 / 11.5 / 15.0 / 23.0 | 4.0 / 8.5 / 16.0 / 26.0 | 0.4 / 0.7 / 0.8 / 1.7 |
| straight radial lines among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py: 3 um rms from a line over 150 um) | 0.6 +- 0.8 / 1.1 +- 1.0 / 2.0 +- 1.3 / 2.1 +- 1.4 | 2.5 / 2.5 / 7.0 / 9.5 | 0.0 / 0.5 / 3.5 / 5.0 | 1.0 / 2.5 / 7.0 / 8.0 | 0.4 / 0.7 / 1.9 / 1.5 |

### Network: what the superficial slab holds in the ring of 0.5 to 1.4 mm (projected length, mm/mm2)

| quantity | real, or what is published | bed generator as specified | branches |
|---|---|---|---|
| drawn vessels by lumen: under 12 / 12 to 15 / 15 to 20 / 20 to 25 / 25 um and more | no measurement by lumen; the experiment's reading of pictures: fewer vessels that stand out than the node tables hold, and those wider and longer | 2.95 / 1.45 / 1.47 / 0.95 / 1.02 | 1.55 / 1.43 / 1.76 / 0.59 / 1.02 |
| drawn vessels: all; of them under 15 um; under 20 um | - | 7.85 / 4.40 / 5.87 | 6.36 / 2.99 / 4.75 |
| capillaries of the three beds in the slab | - | 39.6 | 39.3 |
| bed of the nerve fibre layer | the rule of the specification gives about 2 mm/mm2 in this ring (none temporally) | 8.8 | 9.0 |
| other arterioles and venules that the network adds: all; of 10 um and more | - | 1.58 / 0.48 | 1.20 / 0.34 |
| drawn length of the ring that lies below the slab | 0 by section 3.4 of the specification | 0.00 | 0.00 |

### Network: drawn pieces of the superficial slab across circles of 0.6 / 0.8 / 1.0 / 1.2 mm about the fovea, by the lumen the eye has

| quantity | real, or what is published | bed generator as specified | branches |
|---|---|---|---|
| all | vessels that stand out in real pictures: 4.5 to 5.3 / 8.9 to 10.1 / 11.9 to 12.6 / 13.7 to 15.5 (Triton, PLEX Elite, AngioVue) | 17 / 31 / 37 / 52 | 13 / 19 / 26 / 38 |
| of 15 um and more | - | 5 / 10 / 19 / 26 | 5 / 9 / 16 / 24 |
| of 20 um and more | - | 2 / 4 / 10 / 17 | 2 / 4 / 7 / 15 |
| of 25 um and more | 9.6 of the vessels that stand out on the 1.2 mm circle look 26 um or wider (Triton) | 1 / 3 / 4 / 8 | 1 / 3 / 4 / 8 |

### Network: the vessels that supply the macula and how they branch (drawn vessels of 20 um and more where they cross the 1.5 mm circle towards their tips; 1.2 mm of the main course)

| quantity | real, or what is published | bed generator as specified | branches |
|---|---|---|---|
| supplying vessels: all; arterial | about 9 pairs of arterioles and venules supply the parafovea (Yu 2010, abstract); 7 pairs obvious on a 3 x 3 mm scan (Bonnin 2015, abstract): 14 to 18 vessels, 7 to 9 arterial | 25; 12 | 21; 11 |
| side branches per mm of a supplying arteriole: drawn ones; everything that leaves it (drawn, added arterioles, capillaries) | no count published; 10 generations in 1.2 mm are about 8 forks per mm if each is a side branch of the main course | 3.2 / 10.0 | 5.7 / 13.7 |
| generations per 1.2 mm of an arteriole: forks with a drawn branch; forks of any kind | about 10 generations within 1.2 mm of an arteriole's length (Yu 2010, abstract) | 3.9 / 9.0 | 5.8 / 12.0 |
| Strahler orders of an arteriole: dropped along the course among drawn vessels; order at entry among drawn vessels; order at entry with the network's own arterioles | 3.5 orders within 1.2 mm of an arteriole's length (Yu 2010, abstract); orders by lumen: 8.4 / 10.9 / 17.9 / 31.5 um arterial (An 2020) | 1.3 / 2.3 / 3.4 | 1.3 / 2.3 / 3.5 |
| the same four numbers for venules: drawn side branches per mm; forks of any kind per 1.2 mm; orders dropped; order at entry with the network's own venules | - | 3.1 / 10.8 / 1.0 / 2.7 | 6.4 / 13.9 / 1.2 / 3.3 |

### Network: the labels of large vessels (3 x 3 mm; kept: drawn pieces of 15 um of average lumen and more in the superficial slab)

| quantity | real, or what is published | bed generator as specified | branches |
|---|---|---|---|
| kept length (mm/mm2) | 4.4 mm/mm2 of labelled vessel drawn 3 pixels or wider (ROSE-O); 2.8 mm/mm2 labelled 'large vessel' (OCTA-500, 3 mm; published label statistics, the set itself is not opened) | 4.18 | 3.64 |
| artery-vein crossings among kept vessels | 17.2 +- 8.4 artery-vein crossings marked on 39 images (ROSE-O); tolerance of the specification 10 to 28 (G1) | 11 | 14 |
| bifurcations: every branch kept; the parent kept | 80.5 +- 18.5 bifurcations marked (ROSE-O) | 45 / 108 | 101 / 131 |
| the same at a cut of 20 um: kept length; crossings | as above | 2.45; 1 | 1.94; 0 |
| kept arteries and veins across the 1.2 mm circle | - | 15 and 13 | 15 and 11 |
| pathway twigs where they leave a kept vessel, per mm2 of the ring: arterial; venous | 9 to 11.6 feeding and 10 to 11 draining per mm2 (An 2020, Cabral 2022): vessels of the third order (17.9 and 18.8 um) where they leave the large vessels | 9.1 / 9.5 | 9.5 / 10.6 |
| crossings of drawn arteries and veins whose lumens overlap in depth | 0 (G4) | 0 | 0 |

### Network: where the beds hang on the trees, and how far the blood has to run outside them (geometry, no solve; field proper)

| quantity | real, or what is published | bed generator as specified | branches |
|---|---|---|---|
| places on drawn arteries per mm2; share of them on arteries under 15 um; under 20 um (average lumen) | no measurement | 41.1; 0.892; 1.000 | 36.9; 0.867; 1.000 |
| places on drawn veins per mm2; share on veins under 15 um; under 20 um | no measurement | 41.2; 0.757; 0.954 | 45.1; 0.766; 0.968 |
| shortest way from a drawn artery to a drawn vein through a piece of the superficial bed, in vessels that are not drawn (mm): median / 95th percentile / longest | no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b) | 0.44 / 0.89 / 1.53 | 0.45 / 0.88 / 1.50 |
| the same from a kept artery to a kept vein, the drawn pieces under 15 um being part of the way | no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b) | 0.64 / 1.09 / 1.89 | 0.61 / 1.04 / 1.53 |
| the first of the two for all three beds: median / 95th percentile / longest | - | 0.62 / 1.00 / 1.53 | 0.61 / 1.01 / 1.50 |

### Flow by the specification's solver and boundary conditions (the judge's flow_solve.py, case A; ring of 0.5 to 1.4 mm unless said)

| quantity | real, or what is published | bed generator as specified | branches |
|---|---|---|---|
| F3 flow per capillary within 0.75 mm of the fovea (pL/s, mean per vessel between junctions) | 19.9 pL/s; tolerance +- 25 % | 15.3 | 16.8 |
| F3 speed of red cells there (mm/s): mean; median | 1.18 to 1.49 mm/s (cycle means of five studies); tolerance 1.0 to 1.6 | 0.88; 0.53 | 0.97; 0.55 |
| F4 SD over mean of capillary speed per vessel: superficial / intermediate / deep | 0.50 +- 0.056 measured (Bedggood and Metha 2012); at most 0.90 / 0.90 / 0.95 | 1.35 / 1.14 / 0.97 | 1.19 / 1.12 / 1.14 |
| F5 share of the capillary length below a tenth of the mean speed of its bed: superficial / intermediate / deep | about 2 % of capillaries without red cells; at most 0.06 in each bed | 0.107 / 0.113 / 0.077 | 0.107 / 0.105 / 0.098 |
| F6 speed in the deep bed over that in the two beds above | 0.7 +- 0.15 (Hwang 2023) | 0.68 | 0.92 |
| F7 pressure the solve needs at the arterial roots (mmHg, weighted by inflow): mean; highest | order of 5 to 15 mmHg from arteriole to venule, no measurement in man; reported, with the highest | 64.0; 235 | 58.0; 117 |
| pressure the arterial tree has there (mmHg, weighted by inflow); share of the roots whose tree pressure lies below the solved one | the tree should have what the beds need | 46.1; 0.64 | 49.4; 0.54 |
| F7 pressure from an arterial root to the nearest venous root (mmHg, weighted by inflow): as solved; what the trees leave there | order of 5 to 15 mmHg from arteriole to venule, no measurement in man; reported, with the highest | 35.8; 17.9 | 32.8; 24.2 |
| F8 share of venous roots that give blood to the beds | 0; at most 0.01 | 0.032 | 0.000 |
| could it be solved: share of the length that is not drawn without a pressure; arterial / venous roots per mm2 of what is saved | 0 | 0.0000; 40.2 / 38.7 | 0.0000; 7.1 / 8.0 |
| way of the blood through vessels that are not drawn, from the drawn artery it leaves to the drawn vein it enters (mm, by share of the blood): median / 95th percentile / longest way that carries a millionth of the inflow | no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b) | 0.49 / 1.16 / 4.31 | 0.93 / 1.66 / 5.50 |

### Rules: the same tissue in 3 fields of one eye, each built in a process of its own and compared piece for piece where they overlap (the judge's same_tissue.py)

| quantity | real, or what is published | bed generator as specified | branches |
|---|---|---|---|
| pieces of the 3 mm field proper (3 mm at the fovea in 4 mm about (0.5, 0)) | - | 95883 | 96050 |
| of them without the same piece in the other field | 0 | 0 | 0 |
| pieces of the other field in that region without the same piece in the 3 mm field | 0 | 0 | 0 |
| with another lumen | 0 | 0 | 0 |
| with another kind, bed or role | 0 | 0 | 0 |
| the same over field and margin: without the same piece / another lumen / another label | 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| of the pieces without a partner over field and margin, by bed | 0 | none | none |
| largest count of differing pieces in a field proper, over all comparisons | 0 | 0 | 0 |
| largest count of differing pieces over field and margin, over all comparisons | 0 | 0 | 0 |
| the fields that were built | - | 3 mm about (0, 0), 4 mm about (0.5, 0), 3 mm about (0.137, -0.291); 3 comparisons | 3 mm about (0, 0), 4 mm about (0.5, 0), 3 mm about (0.137, -0.291); 3 comparisons |

## Part 2. The five other eyes, quick tables (AngioVue 3 mm, form VL, one acquisition; network)

Eyes 6002 to 6004 were measured after the design was fixed; eyes 6101 and 6102 were not tuned on.

### Pictures: superficial slab, AngioVue 3 mm, form VL (real: ROSE-1 training, 30 scans)

| quantity | real, or what is published | 6002 as specified | 6002 branches | 6003 as specified | 6003 branches | 6004 as specified | 6004 branches | 6101 as specified | 6101 branches | 6102 as specified | 6102 branches |
|---|---|---|---|---|---|---|---|---|---|---|---|
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.174 | 0.098 | 0.105 | 0.070 | 0.133 | 0.101 | 0.142 | 0.115 | 0.079 | 0.054 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.311 | 0.224 | 0.235 | 0.186 | 0.301 | 0.254 | 0.326 | 0.254 | 0.285 | 0.279 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.366 | 0.369 | 0.347 | 0.358 | 0.350 | 0.354 | 0.344 | 0.352 | 0.317 | 0.331 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.435 | 0.400 | 0.467 | 0.424 | 0.399 | 0.431 | 0.470 | 0.438 | 0.473 | 0.442 |
| largest piece, share of the line, at 15 mm/mm2 | 0.110 (0.042) | 0.172 | 0.221 | 0.284 | 0.191 | 0.137 | 0.276 | 0.254 | 0.178 | 0.245 | 0.360 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 7.8 | 7.8 | 7.6 | 7.7 | 7.2 | 7.2 | 7.5 | 7.3 | 6.7 | 6.8 |
| alignment between strands (300 um blocks, 0.3 W) | 0.187 (0.105) | -0.178 | -0.187 | -0.183 | -0.212 | -0.162 | -0.252 | -0.180 | -0.232 | -0.241 | -0.262 |
| beading: SD over the mean brightness along a line | 0.197 (0.011) | 0.179 | 0.181 | 0.177 | 0.183 | 0.177 | 0.182 | 0.170 | 0.178 | 0.174 | 0.180 |
| floor level (W) | 0.141 (0.016) | 0.173 | 0.175 | 0.153 | 0.161 | 0.155 | 0.160 | 0.145 | 0.150 | 0.145 | 0.153 |
| grain of the floor (W) | 0.042 (0.006) | 0.050 | 0.050 | 0.033 | 0.051 | 0.049 | 0.049 | 0.031 | 0.047 | 0.032 | 0.048 |
| tracer (0.25 W): free ends per mm | 10.09 (4.35) | 7.05 | 6.77 | 8.63 | 8.02 | 7.75 | 7.93 | 7.79 | 7.38 | 11.33 | 9.82 |
| vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 5.3 +- 2.3 / 10.1 +- 2.8 / 12.4 +- 3.1 / 13.7 +- 2.9 | 2.0 / 14.0 / 17.0 / 26.0 | 3.0 / 14.0 / 13.0 / 19.0 | 2.0 / 3.0 / 14.0 / 18.0 | 2.0 / 5.0 / 8.0 / 16.0 | 4.0 / 10.0 / 17.0 / 25.0 | 1.0 / 9.0 / 14.0 / 21.0 | 4.0 / 9.0 / 17.0 / 26.0 | 6.0 / 11.0 / 16.0 / 26.0 | 9.0 / 13.0 / 23.0 / 26.0 | 12.0 / 13.0 / 17.0 / 25.0 |
| spokes among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py: straight over 200 um, within 20 degrees of the radius) | 0.8 +- 0.8 / 1.7 +- 1.3 / 2.7 +- 1.9 / 4.0 +- 2.0 | 0.0 / 4.0 / 10.0 / 11.0 | 0.0 / 1.0 / 4.0 / 9.0 | 4.0 / 11.0 / 8.0 / 10.0 | 3.0 / 2.0 / 5.0 / 6.0 | 4.0 / 7.0 / 9.0 / 12.0 | 1.0 / 2.0 / 3.0 / 8.0 | 1.0 / 4.0 / 15.0 / 15.0 | 0.0 / 1.0 / 11.0 / 10.0 | 3.0 / 6.0 / 10.0 / 15.0 | 1.0 / 3.0 / 5.0 / 9.0 |
| on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more | 0.8 / 3.2 / 5.0 / 3.6 / 1.1 | 4.0 / 12.0 / 5.0 / 5.0 / 0.0 | 4.0 / 8.0 / 5.0 / 2.0 / 0.0 | 0.0 / 6.0 / 9.0 / 3.0 / 0.0 | 0.0 / 7.0 / 9.0 / 0.0 / 0.0 | 2.0 / 10.0 / 11.0 / 2.0 / 0.0 | 5.0 / 9.0 / 3.0 / 4.0 / 0.0 | 3.0 / 9.0 / 10.0 / 4.0 / 0.0 | 6.0 / 2.0 / 11.0 / 7.0 / 0.0 | 8.0 / 10.0 / 4.0 / 4.0 / 0.0 | 10.0 / 5.0 / 4.0 / 6.0 / 0.0 |
| of them 26 um and wider | 9.6 | 10.0 | 7.0 | 12.0 | 9.0 | 13.0 | 7.0 | 14.0 | 18.0 | 8.0 | 10.0 |
| bright lines at or above 0.50 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 9.5 +- 2.7 / 15.2 +- 3.5 / 18.2 +- 3.8 / 20.0 +- 4.1 | 7.0 / 24.0 / 21.0 / 44.0 | 4.0 / 21.0 / 25.0 / 39.0 | 11.0 / 22.0 / 31.0 / 31.0 | 12.0 / 21.0 / 25.0 / 28.0 | 7.0 / 21.0 / 24.0 / 34.0 | 9.0 / 18.0 / 21.0 / 31.0 | 6.0 / 22.0 / 33.0 / 39.0 | 4.0 / 14.0 / 31.0 / 35.0 | 9.0 / 20.0 / 28.0 / 24.0 | 10.0 / 14.0 / 20.0 / 27.0 |
| bright lines at or above 0.60 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 5.6 +- 1.9 / 10.4 +- 2.7 / 12.7 +- 2.5 / 14.9 +- 2.8 | 2.0 / 12.0 / 17.0 / 29.0 | 2.0 / 13.0 / 14.0 / 26.0 | 3.0 / 12.0 / 23.0 / 27.0 | 5.0 / 8.0 / 15.0 / 23.0 | 6.0 / 10.0 / 19.0 / 23.0 | 3.0 / 9.0 / 15.0 / 20.0 | 2.0 / 11.0 / 20.0 / 31.0 | 0.0 / 9.0 / 21.0 / 23.0 | 2.0 / 13.0 / 20.0 / 20.0 | 4.0 / 7.0 / 13.0 / 17.0 |
| straight radial lines among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py: 3 um rms from a line over 150 um) | 0.5 +- 0.9 / 0.7 +- 1.0 / 1.6 +- 1.2 / 2.1 +- 1.6 | 0.0 / 3.0 / 6.0 / 8.0 | 0.0 / 1.0 / 6.0 / 9.0 | 1.0 / 6.0 / 6.0 / 8.0 | 1.0 / 1.0 / 2.0 / 5.0 | 3.0 / 6.0 / 7.0 / 10.0 | 1.0 / 1.0 / 1.0 / 5.0 | 1.0 / 2.0 / 8.0 / 11.0 | 1.0 / 1.0 / 7.0 / 3.0 | 3.0 / 5.0 / 6.0 / 10.0 | 1.0 / 4.0 / 5.0 / 8.0 |

### Network: what the superficial slab holds in the ring of 0.5 to 1.4 mm (projected length, mm/mm2)

| quantity | real, or what is published | 6002 as specified | 6002 branches | 6003 as specified | 6003 branches | 6004 as specified | 6004 branches | 6101 as specified | 6101 branches | 6102 as specified | 6102 branches |
|---|---|---|---|---|---|---|---|---|---|---|---|
| drawn vessels by lumen: under 12 / 12 to 15 / 15 to 20 / 20 to 25 / 25 um and more | no measurement by lumen; the experiment's reading of pictures: fewer vessels that stand out than the node tables hold, and those wider and longer | 3.01 / 1.04 / 1.41 / 1.01 / 0.57 | 2.80 / 1.07 / 1.51 / 0.88 / 0.57 | 2.95 / 1.51 / 1.37 / 1.26 / 0.67 | 2.63 / 1.21 / 1.46 / 0.94 / 0.67 | 2.82 / 1.53 / 1.04 / 1.20 / 0.84 | 2.26 / 1.38 / 1.48 / 0.81 / 0.84 | 1.57 / 1.94 / 1.67 / 1.21 / 1.31 | 1.37 / 1.49 / 2.41 / 0.09 / 1.27 | 2.07 / 1.54 / 1.57 / 1.01 / 1.11 | 2.31 / 1.64 / 1.79 / 0.36 / 1.11 |
| drawn vessels: all; of them under 15 um; under 20 um | - | 7.05 / 4.06 / 5.47 | 6.84 / 3.88 / 5.39 | 7.76 / 4.46 / 5.83 | 6.90 / 3.83 / 5.29 | 7.43 / 4.35 / 5.39 | 6.76 / 3.64 / 5.11 | 7.69 / 3.51 / 5.17 | 6.63 / 2.86 / 5.27 | 7.31 / 3.61 / 5.19 | 7.21 / 3.95 / 5.74 |
| capillaries of the three beds in the slab | - | 34.1 | 35.0 | 31.1 | 32.8 | 32.0 | 34.1 | 28.4 | 30.3 | 32.4 | 33.7 |
| bed of the nerve fibre layer | the rule of the specification gives about 2 mm/mm2 in this ring (none temporally) | 6.2 | 6.1 | 3.4 | 3.6 | 2.7 | 2.7 | 4.8 | 5.0 | 3.6 | 3.7 |
| other arterioles and venules that the network adds: all; of 10 um and more | - | 1.43 / 0.52 | 0.95 / 0.28 | 1.17 / 0.38 | 1.35 / 0.37 | 1.29 / 0.41 | 1.30 / 0.32 | 1.35 / 0.66 | 1.18 / 0.57 | 1.31 / 0.38 | 1.42 / 0.31 |
| drawn length of the ring that lies below the slab | 0 by section 3.4 of the specification | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

### Network: drawn pieces of the superficial slab across circles of 0.6 / 0.8 / 1.0 / 1.2 mm about the fovea, by the lumen the eye has

| quantity | real, or what is published | 6002 as specified | 6002 branches | 6003 as specified | 6003 branches | 6004 as specified | 6004 branches | 6101 as specified | 6101 branches | 6102 as specified | 6102 branches |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all | vessels that stand out in real pictures: 4.5 to 5.3 / 8.9 to 10.1 / 11.9 to 12.6 / 13.7 to 15.5 (Triton, PLEX Elite, AngioVue) | 9 / 34 / 33 / 50 | 5 / 29 / 28 / 38 | 18 / 29 / 35 / 47 | 15 / 24 / 31 / 32 | 14 / 30 / 39 / 45 | 12 / 24 / 22 / 35 | 11 / 34 / 36 / 55 | 10 / 20 / 26 / 35 | 19 / 28 / 37 / 45 | 18 / 18 / 24 / 42 |
| of 15 um and more | - | 2 / 9 / 17 / 25 | 0 / 13 / 14 / 19 | 2 / 10 / 22 / 25 | 5 / 8 / 14 / 22 | 4 / 8 / 18 / 22 | 2 / 11 / 18 / 19 | 2 / 11 / 26 / 32 | 3 / 13 / 18 / 24 | 6 / 13 / 20 / 23 | 6 / 11 / 12 / 24 |
| of 20 um and more | - | 0 / 3 / 8 / 13 | 0 / 3 / 8 / 12 | 1 / 3 / 11 / 16 | 1 / 3 / 5 / 15 | 1 / 3 / 12 / 16 | 1 / 3 / 11 / 14 | 2 / 4 / 14 / 22 | 0 / 1 / 7 / 16 | 1 / 6 / 12 / 17 | 1 / 3 / 9 / 9 |
| of 25 um and more | 9.6 of the vessels that stand out on the 1.2 mm circle look 26 um or wider (Triton) | 0 / 1 / 2 / 2 | 0 / 1 / 2 / 2 | 0 / 1 / 1 / 9 | 0 / 1 / 1 / 9 | 0 / 1 / 4 / 10 | 0 / 1 / 4 / 10 | 0 / 1 / 7 / 16 | 0 / 1 / 7 / 16 | 1 / 1 / 6 / 9 | 1 / 1 / 6 / 9 |

### Network: the vessels that supply the macula and how they branch (drawn vessels of 20 um and more where they cross the 1.5 mm circle towards their tips; 1.2 mm of the main course)

| quantity | real, or what is published | 6002 as specified | 6002 branches | 6003 as specified | 6003 branches | 6004 as specified | 6004 branches | 6101 as specified | 6101 branches | 6102 as specified | 6102 branches |
|---|---|---|---|---|---|---|---|---|---|---|---|
| supplying vessels: all; arterial | about 9 pairs of arterioles and venules supply the parafovea (Yu 2010, abstract); 7 pairs obvious on a 3 x 3 mm scan (Bonnin 2015, abstract): 14 to 18 vessels, 7 to 9 arterial | 22; 12 | 21; 11 | 18; 10 | 17; 9 | 22; 12 | 18; 10 | 33; 17 | 23; 12 | 22; 9 | 17; 8 |
| side branches per mm of a supplying arteriole: drawn ones; everything that leaves it (drawn, added arterioles, capillaries) | no count published; 10 generations in 1.2 mm are about 8 forks per mm if each is a side branch of the main course | 2.7 / 8.7 | 4.6 / 11.5 | 3.2 / 8.2 | 5.9 / 12.4 | 2.7 / 8.7 | 5.9 / 15.2 | 2.2 / 9.2 | 6.4 / 13.7 | 2.9 / 10.4 | 6.6 / 13.6 |
| generations per 1.2 mm of an arteriole: forks with a drawn branch; forks of any kind | about 10 generations within 1.2 mm of an arteriole's length (Yu 2010, abstract) | 3.2 / 8.3 | 4.9 / 10.0 | 3.9 / 8.2 | 6.4 / 12.6 | 3.2 / 7.7 | 6.5 / 13.1 | 2.6 / 8.1 | 6.5 / 11.9 | 3.5 / 9.6 | 6.8 / 11.7 |
| Strahler orders of an arteriole: dropped along the course among drawn vessels; order at entry among drawn vessels; order at entry with the network's own arterioles | 3.5 orders within 1.2 mm of an arteriole's length (Yu 2010, abstract); orders by lumen: 8.4 / 10.9 / 17.9 / 31.5 um arterial (An 2020) | 1.1 / 2.2 / 3.2 | 1.4 / 2.5 / 3.5 | 1.4 / 2.4 / 3.6 | 1.3 / 2.6 / 3.7 | 1.2 / 2.2 / 3.2 | 1.4 / 2.4 / 3.4 | 0.8 / 1.9 / 3.1 | 0.8 / 1.8 / 2.9 | 1.1 / 2.1 / 3.2 | 1.6 / 2.6 / 3.6 |
| the same four numbers for venules: drawn side branches per mm; forks of any kind per 1.2 mm; orders dropped; order at entry with the network's own venules | - | 3.1 / 10.1 / 1.1 / 3.1 | 5.8 / 11.0 / 1.4 / 3.4 | 3.2 / 9.5 / 1.2 / 3.0 | 5.9 / 10.0 / 1.1 / 2.9 | 2.8 / 8.7 / 1.0 / 3.0 | 4.8 / 12.4 / 1.4 / 3.0 | 2.5 / 9.3 / 1.1 / 2.8 | 5.6 / 11.7 / 1.1 / 3.2 | 2.9 / 9.4 / 1.1 / 2.9 | 6.4 / 12.7 / 1.4 / 3.2 |

### Network: the labels of large vessels (3 x 3 mm; kept: drawn pieces of 15 um of average lumen and more in the superficial slab)

| quantity | real, or what is published | 6002 as specified | 6002 branches | 6003 as specified | 6003 branches | 6004 as specified | 6004 branches | 6101 as specified | 6101 branches | 6102 as specified | 6102 branches |
|---|---|---|---|---|---|---|---|---|---|---|---|
| kept length (mm/mm2) | 4.4 mm/mm2 of labelled vessel drawn 3 pixels or wider (ROSE-O); 2.8 mm/mm2 labelled 'large vessel' (OCTA-500, 3 mm; published label statistics, the set itself is not opened) | 3.95 | 3.37 | 4.09 | 3.36 | 4.19 | 3.34 | 3.69 | 3.18 | 3.74 | 3.18 |
| artery-vein crossings among kept vessels | 17.2 +- 8.4 artery-vein crossings marked on 39 images (ROSE-O); tolerance of the specification 10 to 28 (G1) | 21 | 13 | 19 | 6 | 28 | 12 | 16 | 14 | 13 | 8 |
| bifurcations: every branch kept; the parent kept | 80.5 +- 18.5 bifurcations marked (ROSE-O) | 40 / 97 | 72 / 124 | 34 / 93 | 81 / 138 | 40 / 95 | 84 / 127 | 31 / 92 | 73 / 127 | 35 / 92 | 78 / 142 |
| the same at a cut of 20 um: kept length; crossings | as above | 2.28; 8 | 1.75; 0 | 2.48; 3 | 1.66; 1 | 2.39; 6 | 1.81; 1 | 2.27; 2 | 1.67; 2 | 2.20; 0 | 1.65; 0 |
| kept arteries and veins across the 1.2 mm circle | - | 14 and 16 | 9 and 13 | 15 and 14 | 10 and 13 | 15 and 11 | 12 and 7 | 16 and 15 | 11 and 13 | 11 and 13 | 11 and 13 |
| pathway twigs where they leave a kept vessel, per mm2 of the ring: arterial; venous | 9 to 11.6 feeding and 10 to 11 draining per mm2 (An 2020, Cabral 2022): vessels of the third order (17.9 and 18.8 um) where they leave the large vessels | 7.8 / 7.8 | 8.4 / 11.0 | 7.8 / 8.7 | 10.4 / 10.8 | 8.4 / 7.8 | 11.0 / 9.3 | 7.8 / 8.9 | 10.1 / 10.1 | 7.4 / 8.6 | 10.8 / 11.4 |
| crossings of drawn arteries and veins whose lumens overlap in depth | 0 (G4) | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |

### Network: where the beds hang on the trees, and how far the blood has to run outside them (geometry, no solve; field proper)

| quantity | real, or what is published | 6002 as specified | 6002 branches | 6003 as specified | 6003 branches | 6004 as specified | 6004 branches | 6101 as specified | 6101 branches | 6102 as specified | 6102 branches |
|---|---|---|---|---|---|---|---|---|---|---|---|
| places on drawn arteries per mm2; share of them on arteries under 15 um; under 20 um (average lumen) | no measurement | 32.4; 0.887; 1.000 | 40.7; 0.888; 0.997 | 39.6; 0.882; 1.000 | 41.8; 0.872; 0.997 | 33.6; 0.838; 1.000 | 42.8; 0.883; 1.000 | 28.3; 0.980; 1.000 | 33.9; 0.938; 0.970 | 36.6; 0.897; 1.000 | 41.0; 0.902; 0.997 |
| places on drawn veins per mm2; share on veins under 15 um; under 20 um | no measurement | 31.4; 0.830; 0.993 | 37.9; 0.850; 0.991 | 30.7; 0.859; 0.993 | 40.9; 0.851; 0.978 | 34.2; 0.828; 0.964 | 39.4; 0.763; 0.963 | 25.9; 0.863; 0.948 | 38.2; 0.895; 0.977 | 31.2; 0.890; 0.964 | 42.6; 0.872; 0.979 |
| shortest way from a drawn artery to a drawn vein through a piece of the superficial bed, in vessels that are not drawn (mm): median / 95th percentile / longest | no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b) | 0.52 / 1.01 / 1.72 | 0.43 / 0.90 / 1.49 | 0.49 / 0.92 / 1.48 | 0.42 / 0.78 / 1.10 | 0.51 / 0.97 / 1.93 | 0.42 / 0.86 / 1.48 | 0.54 / 1.00 / 1.58 | 0.41 / 0.92 / 1.37 | 0.49 / 0.94 / 1.51 | 0.44 / 0.91 / 1.55 |
| the same from a kept artery to a kept vein, the drawn pieces under 15 um being part of the way | no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b) | 0.72 / 1.26 / 1.98 | 0.65 / 1.10 / 1.64 | 0.70 / 1.15 / 1.76 | 0.61 / 0.96 / 1.39 | 0.69 / 1.19 / 2.70 | 0.62 / 1.08 / 1.70 | 0.76 / 1.31 / 1.85 | 0.64 / 1.20 / 1.72 | 0.71 / 1.21 / 1.62 | 0.66 / 1.15 / 1.80 |
| the first of the two for all three beds: median / 95th percentile / longest | - | 0.67 / 1.11 / 1.72 | 0.62 / 1.01 / 1.49 | 0.66 / 1.08 / 1.75 | 0.58 / 0.96 / 1.35 | 0.66 / 1.07 / 1.93 | 0.58 / 0.98 / 1.48 | 0.66 / 1.06 / 1.75 | 0.60 / 1.00 / 1.49 | 0.66 / 1.03 / 1.59 | 0.63 / 1.04 / 1.67 |

## Part 3. The six eyes side by side, the plan of each eye, and the rule tests

### Pictures, AngioVue 3 mm, form VL: the bed generator as specified and the design, eye by eye

| eye | network | closed share at 15 mm/mm2 | links at 14 mm/mm2 | largest piece | length of line at 0.5 W | alignment | stand out, 0.6 / 0.8 / 1.0 / 1.2 mm | spokes | straight radial lines | bright lines at 0.5 of the plateau | at 0.6 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| real (ROSE-1 training, 30 scans) | - | 0.089 (0.035) | 0.312 (0.026) | 0.110 (0.042) | 7.6 (1.3) | 0.187 (0.105) | 5.3 / 10.1 / 12.4 / 13.7 | 0.8 / 1.7 / 2.7 / 4.0 | 0.5 / 0.7 / 1.6 / 2.1 | 9.5 / 15.2 / 18.2 / 20.0 | 5.6 / 10.4 / 12.7 / 14.9 |
| 6001 | as specified (2 acq.) | 0.288 | 0.384 | 0.116 | 8.5 | -0.201 | 4 / 7 / 11 / 19 | 2.5 / 2.5 / 7 / 14 | 2 / 2.5 / 4.5 / 7.5 | 9 / 22.5 / 29.5 / 44.5 | 5.5 / 12.5 / 16 / 26.5 |
| 6001 | branches (2 acq.) | 0.228 | 0.384 | 0.197 | 7.8 | -0.176 | 4.5 / 13 / 13.5 / 24 | 1 / 2 / 4.5 / 7.5 | 0.5 / 1 / 4 / 5 | 7 / 18.5 / 24 / 35.5 | 4 / 10 / 13.5 / 21.5 |
| 6002 | as specified (1 acq.) | 0.311 | 0.435 | 0.172 | 7.8 | -0.178 | 2 / 14 / 17 / 26 | 0 / 4 / 10 / 11 | 0 / 3 / 6 / 8 | 7 / 24 / 21 / 44 | 2 / 12 / 17 / 29 |
| 6002 | branches (1 acq.) | 0.224 | 0.400 | 0.221 | 7.8 | -0.187 | 3 / 14 / 13 / 19 | 0 / 1 / 4 / 9 | 0 / 1 / 6 / 9 | 4 / 21 / 25 / 39 | 2 / 13 / 14 / 26 |
| 6003 | as specified (1 acq.) | 0.235 | 0.467 | 0.284 | 7.6 | -0.183 | 2 / 3 / 14 / 18 | 4 / 11 / 8 / 10 | 1 / 6 / 6 / 8 | 11 / 22 / 31 / 31 | 3 / 12 / 23 / 27 |
| 6003 | branches (1 acq.) | 0.186 | 0.424 | 0.191 | 7.7 | -0.212 | 2 / 5 / 8 / 16 | 3 / 2 / 5 / 6 | 1 / 1 / 2 / 5 | 12 / 21 / 25 / 28 | 5 / 8 / 15 / 23 |
| 6004 | as specified (1 acq.) | 0.301 | 0.399 | 0.137 | 7.2 | -0.162 | 4 / 10 / 17 / 25 | 4 / 7 / 9 / 12 | 3 / 6 / 7 / 10 | 7 / 21 / 24 / 34 | 6 / 10 / 19 / 23 |
| 6004 | branches (1 acq.) | 0.254 | 0.431 | 0.276 | 7.2 | -0.252 | 1 / 9 / 14 / 21 | 1 / 2 / 3 / 8 | 1 / 1 / 1 / 5 | 9 / 18 / 21 / 31 | 3 / 9 / 15 / 20 |
| 6101 (not tuned on) | as specified (1 acq.) | 0.326 | 0.470 | 0.254 | 7.5 | -0.180 | 4 / 9 / 17 / 26 | 1 / 4 / 15 / 15 | 1 / 2 / 8 / 11 | 6 / 22 / 33 / 39 | 2 / 11 / 20 / 31 |
| 6101 (not tuned on) | branches (1 acq.) | 0.254 | 0.438 | 0.178 | 7.3 | -0.232 | 6 / 11 / 16 / 26 | 0 / 1 / 11 / 10 | 1 / 1 / 7 / 3 | 4 / 14 / 31 / 35 | 0 / 9 / 21 / 23 |
| 6102 (not tuned on) | as specified (1 acq.) | 0.285 | 0.473 | 0.245 | 6.7 | -0.241 | 9 / 13 / 23 / 26 | 3 / 6 / 10 / 15 | 3 / 5 / 6 / 10 | 9 / 20 / 28 / 24 | 2 / 13 / 20 / 20 |
| 6102 (not tuned on) | branches (1 acq.) | 0.279 | 0.442 | 0.360 | 6.8 | -0.262 | 12 / 13 / 17 / 25 | 1 / 3 / 5 / 9 | 1 / 4 / 5 / 8 | 10 / 14 / 20 / 27 | 4 / 7 / 13 / 17 |

### The same, mean over the 6 eyes [6001, 6002, 6003, 6004, 6101, 6102] (the difference eye by eye)

| quantity | as specified | branches | mean difference | SD of the difference between eyes | eyes in which the design is lower |
|---|---|---|---|---|---|
| closed share at 15 mm/mm2 | 0.291 | 0.238 | -0.0536 | 0.0272 | 6 of 6 |
| links at 14 mm/mm2 | 0.438 | 0.42 | -0.0181 | 0.0286 | 4 of 6 |
| largest piece | 0.201 | 0.237 | +0.0362 | 0.0981 | 2 of 6 |
| alignment | -0.191 | -0.22 | -0.0294 | 0.039 | 5 of 6 |
| stand out on the 1.2 mm circle | 23.3 | 21.8 | -1.5 | 4.04 | 4 of 6 |
| stand out on the 0.8 mm circle | 9.33 | 10.8 | +1.5 | 2.51 | 1 of 6 |
| spokes on the 1.2 mm circle | 12.8 | 8.25 | -4.58 | 1.63 | 6 of 6 |
| spokes on the 1.0 mm circle | 9.83 | 5.42 | -4.42 | 1.5 | 6 of 6 |
| straight radial lines on the 1.2 mm circle | 9.08 | 5.83 | -3.25 | 3.03 | 5 of 6 |
| bright lines at 0.5 on the 1.2 mm circle | 36.1 | 32.6 | -3.5 | 3.89 | 5 of 6 |
| bright lines at 0.6 on the 1.2 mm circle | 26.1 | 21.8 | -4.33 | 1.97 | 6 of 6 |

### Network and labels, eye by eye (3 mm at the fovea; superficial slab)

| eye | network | drawn in the ring by lumen: under 12 / 12 to 15 / 15 to 20 / 20 to 25 / 25 um and more (mm/mm2) | drawn: all | capillaries of the three beds in the slab | kept length at 15 um (mm/mm2) | artery-vein crossings among kept | bifurcations: every branch kept / the parent kept | kept length and crossings at 20 um | kept across the 1.2 mm circle: arteries, veins | twigs that leave a kept vessel per mm2: arterial / venous | places on drawn arteries per mm2 (share under 15 um) / on veins |
|---|---|---|---|---|---|---|---|---|---|---|---|
| published | - | - | - | - | 4.4 (ROSE-O); 2.8 (OCTA-500) | 17.2 +- 8.4; tolerance 10 to 28 | 80.5 +- 18.5 | - | - | 9 to 11.6 / 10 to 11 | - |
| 6001 | as specified | 2.95 / 1.45 / 1.47 / 0.95 / 1.02 | 7.85 | 39.6 | 4.18 | 11 | 45 / 108 | 2.45; 1 | 15, 13 | 9.1 / 9.5 | 41.1 (0.89) / 41.2 (0.76) |
| 6001 | branches | 1.55 / 1.43 / 1.76 / 0.59 / 1.02 | 6.36 | 39.3 | 3.64 | 14 | 101 / 131 | 1.94; 0 | 15, 11 | 9.5 / 10.6 | 36.9 (0.87) / 45.1 (0.77) |
| 6002 | as specified | 3.01 / 1.04 / 1.41 / 1.01 / 0.57 | 7.05 | 34.1 | 3.95 | 21 | 40 / 97 | 2.28; 8 | 14, 16 | 7.8 / 7.8 | 32.4 (0.89) / 31.4 (0.83) |
| 6002 | branches | 2.80 / 1.07 / 1.51 / 0.88 / 0.57 | 6.84 | 35.0 | 3.37 | 13 | 72 / 124 | 1.75; 0 | 9, 13 | 8.4 / 11.0 | 40.7 (0.89) / 37.9 (0.85) |
| 6003 | as specified | 2.95 / 1.51 / 1.37 / 1.26 / 0.67 | 7.76 | 31.1 | 4.09 | 19 | 34 / 93 | 2.48; 3 | 15, 14 | 7.8 / 8.7 | 39.6 (0.88) / 30.7 (0.86) |
| 6003 | branches | 2.63 / 1.21 / 1.46 / 0.94 / 0.67 | 6.90 | 32.8 | 3.36 | 6 | 81 / 138 | 1.66; 1 | 10, 13 | 10.4 / 10.8 | 41.8 (0.87) / 40.9 (0.85) |
| 6004 | as specified | 2.82 / 1.53 / 1.04 / 1.20 / 0.84 | 7.43 | 32.0 | 4.19 | 28 | 40 / 95 | 2.39; 6 | 15, 11 | 8.4 / 7.8 | 33.6 (0.84) / 34.2 (0.83) |
| 6004 | branches | 2.26 / 1.38 / 1.48 / 0.81 / 0.84 | 6.76 | 34.1 | 3.34 | 12 | 84 / 127 | 1.81; 1 | 12, 7 | 11.0 / 9.3 | 42.8 (0.88) / 39.4 (0.76) |
| 6101 | as specified | 1.57 / 1.94 / 1.67 / 1.21 / 1.31 | 7.69 | 28.4 | 3.69 | 16 | 31 / 92 | 2.27; 2 | 16, 15 | 7.8 / 8.9 | 28.3 (0.98) / 25.9 (0.86) |
| 6101 | branches | 1.37 / 1.49 / 2.41 / 0.09 / 1.27 | 6.63 | 30.3 | 3.18 | 14 | 73 / 127 | 1.67; 2 | 11, 13 | 10.1 / 10.1 | 33.9 (0.94) / 38.2 (0.90) |
| 6102 | as specified | 2.07 / 1.54 / 1.57 / 1.01 / 1.11 | 7.31 | 32.4 | 3.74 | 13 | 35 / 92 | 2.20; 0 | 11, 13 | 7.4 / 8.6 | 36.6 (0.90) / 31.2 (0.89) |
| 6102 | branches | 2.31 / 1.64 / 1.79 / 0.36 / 1.11 | 7.21 | 33.7 | 3.18 | 8 | 78 / 142 | 1.65; 0 | 11, 13 | 10.8 / 11.4 | 41.0 (0.90) / 42.6 (0.87) |


### The plan of the eye (work/code/check_plan.py)

| eye | seconds for the plan | rows of 23.5 um and more / of them not in the plan | kept rows as the node table to the last bit | rows cut by a branch | ends asked: arterial, venous | refused (beside a vessel) | joined by the second choice | places where the waves were taken back | crossings within a kind (exact count): arterial, venous | tips per mm2 in the 3 mm field: arterial, venous | last unbranched stretch (mm): median / 9 in 10 / longest, arterial | blood of a tip (units): 1 in 10 / median / 9 in 10, arterial |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6001 | 4.09 | 26018 / 0 | True | 1469 | 1720, 1732 | 73, 72 | 143, 108 | 8, 0 | 0, 0 | 8.8, 10.0 | 0.22 / 0.38 / 0.49 | 0.17 / 0.28 / 0.42 |
| 6002 | 3.73 | 25630 / 0 | True | 1440 | 1717, 1722 | 84, 67 | 157, 129 | 0, 2 | 0, 0 | 9.0, 9.6 | 0.22 / 0.39 / 0.72 | 0.17 / 0.24 / 0.38 |
| 6003 | 2.95 | 25737 / 0 | True | 1420 | 1712, 1710 | 72, 72 | 140, 133 | 0, 4 | 0, 0 | 9.7, 10.1 | 0.17 / 0.36 / 0.66 | 0.17 / 0.24 / 0.36 |
| 6004 | 3.71 | 26151 / 0 | True | 1463 | 1739, 1716 | 87, 72 | 134, 135 | 2, 4 | 0, 0 | 9.3, 9.1 | 0.21 / 0.39 / 0.59 | 0.17 / 0.24 / 0.35 |
| 6101 | 4.73 | 26261 / 0 | True | 1477 | 1726, 1713 | 66, 69 | 129, 150 | 2, 0 | 0, 0 | 9.3, 9.6 | 0.21 / 0.36 / 0.54 | 0.17 / 0.24 / 0.38 |
| 6102 | 5.99 | 25389 / 0 | True | 1441 | 1742, 1763 | 76, 90 | 126, 123 | 6, 0 | 0, 0 | 10.3, 10.4 | 0.22 / 0.38 / 0.58 | 0.14 / 0.24 / 0.31 |

### What the kept rows carry, and at what pressure (Poiseuille along the kept rows, the judge's law; 62 mmHg at the arterial roots of the eye, 18 mmHg at the venous)

| eye | region | kind | kept rows | flow now over flow of the node table: 1 in 20 / quarter / median / three quarters / 19 in 20 | rows within 25 % | sum of flow x length, now over table | tree pressure where the branches leave (mmHg, weighted by their blood): flows of the node table / flows now | change of that pressure: 1 in 20 / median / 19 in 20 / largest |
|---|---|---|---|---|---|---|---|---|
| 6001 | 3 mm field at the fovea | arterial | 258 | 0.82 / 1.24 / 1.45 / 1.82 / 2.30 | 0.24 | 1.46 | 49.3 / 47.8 | -2.9 / -1.5 / -0.3 / -3.0 |
| 6001 | 3 mm field at the fovea | venous | 284 | 0.50 / 0.96 / 1.19 / 1.79 / 2.57 | 0.46 | 1.25 | 25.4 / 26.5 | -0.3 / +0.8 / +3.6 / +3.7 |
| 6001 | 6 mm field at the fovea | arterial | 1455 | 0.72 / 0.99 / 1.09 / 1.33 / 1.83 | 0.62 | 1.02 | 50.1 / 49.4 | -2.1 / -0.3 / +0.2 / -3.0 |
| 6001 | 6 mm field at the fovea | venous | 1266 | 0.69 / 0.95 / 1.08 / 1.30 / 2.24 | 0.64 | 1.03 | 25.1 / 25.8 | -0.2 / +0.3 / +2.2 / +3.7 |
| 6002 | 3 mm field at the fovea | arterial | 256 | 0.50 / 1.08 / 1.24 / 1.65 / 2.05 | 0.38 | 1.25 | 50.5 / 49.5 | -2.7 / -0.8 / +0.1 / -3.1 |
| 6002 | 3 mm field at the fovea | venous | 224 | 0.55 / 1.20 / 1.45 / 1.65 / 2.06 | 0.27 | 1.38 | 27.0 / 28.2 | +0.1 / +1.2 / +2.2 / +2.4 |
| 6002 | 6 mm field at the fovea | arterial | 1320 | 0.58 / 1.00 / 1.09 / 1.36 / 1.90 | 0.57 | 1.03 | 51.4 / 50.7 | -2.5 / -0.2 / +0.1 / -3.1 |
| 6002 | 6 mm field at the fovea | venous | 1300 | 0.54 / 1.01 / 1.12 / 1.33 / 1.75 | 0.61 | 1.07 | 25.9 / 26.5 | -0.3 / +0.3 / +1.9 / +2.4 |
| 6003 | 3 mm field at the fovea | arterial | 227 | 0.43 / 0.97 / 1.32 / 1.53 / 2.16 | 0.37 | 1.29 | 47.2 / 45.9 | -3.1 / -1.4 / +0.5 / -3.2 |
| 6003 | 3 mm field at the fovea | venous | 233 | 0.30 / 1.29 / 1.48 / 1.87 / 2.39 | 0.12 | 1.49 | 30.6 / 32.6 | +0.5 / +1.7 / +4.7 / +5.0 |
| 6003 | 6 mm field at the fovea | arterial | 1324 | 0.61 / 1.00 / 1.11 / 1.34 / 1.88 | 0.58 | 1.03 | 47.3 / 46.3 | -2.7 / -0.6 / +0.4 / -3.8 |
| 6003 | 6 mm field at the fovea | venous | 1175 | 0.46 / 0.97 / 1.12 / 1.39 / 2.00 | 0.54 | 1.07 | 28.8 / 29.8 | -0.4 / +0.5 / +3.0 / +5.0 |
| 6004 | 3 mm field at the fovea | arterial | 244 | 0.46 / 1.06 / 1.44 / 1.69 / 2.98 | 0.25 | 1.41 | 50.5 / 49.1 | -4.3 / -1.3 / -0.1 / -4.5 |
| 6004 | 3 mm field at the fovea | venous | 266 | 0.58 / 0.96 / 1.21 / 1.51 / 2.53 | 0.42 | 1.29 | 25.5 / 26.3 | -0.4 / +0.5 / +2.2 / +2.9 |
| 6004 | 6 mm field at the fovea | arterial | 1340 | 0.53 / 1.00 / 1.12 / 1.40 / 1.88 | 0.54 | 1.09 | 51.2 / 50.5 | -1.8 / -0.4 / +0.2 / -4.5 |
| 6004 | 6 mm field at the fovea | venous | 1207 | 0.57 / 0.93 / 1.11 / 1.30 / 1.73 | 0.57 | 1.08 | 25.4 / 25.9 | -0.5 / +0.3 / +2.0 / +2.9 |
| 6101 | 3 mm field at the fovea | arterial | 234 | 0.00 / 1.17 / 1.66 / 1.94 / 2.22 | 0.15 | 1.47 | 53.1 / 52.0 | -1.6 / -1.1 / -0.2 / -1.9 |
| 6101 | 3 mm field at the fovea | venous | 232 | 0.61 / 1.12 / 1.27 / 1.77 / 2.31 | 0.38 | 1.32 | 21.6 / 22.0 | -0.1 / +0.4 / +1.0 / +1.2 |
| 6101 | 6 mm field at the fovea | arterial | 1227 | 0.60 / 0.97 / 1.12 / 1.39 / 2.00 | 0.56 | 1.12 | 53.0 / 52.5 | -1.3 / -0.3 / +0.2 / -1.9 |
| 6101 | 6 mm field at the fovea | venous | 1241 | 0.63 / 1.00 / 1.09 / 1.32 / 1.86 | 0.61 | 1.03 | 21.1 / 21.4 | -0.1 / +0.1 / +0.7 / +1.2 |
| 6102 | 3 mm field at the fovea | arterial | 238 | 0.87 / 1.17 / 1.38 / 1.78 / 2.18 | 0.33 | 1.40 | 49.5 / 48.2 | -2.7 / -1.3 / -0.2 / -3.1 |
| 6102 | 3 mm field at the fovea | venous | 225 | 0.61 / 1.10 / 1.55 / 1.76 / 2.34 | 0.20 | 1.48 | 22.5 / 23.3 | +0.0 / +0.6 / +2.3 / +2.6 |
| 6102 | 6 mm field at the fovea | arterial | 1318 | 0.70 / 0.96 / 1.10 / 1.30 / 1.80 | 0.66 | 1.01 | 50.7 / 50.2 | -2.0 / -0.4 / +0.4 / -3.1 |
| 6102 | 6 mm field at the fovea | venous | 1334 | 0.63 / 0.94 / 1.05 / 1.35 / 1.91 | 0.58 | 1.01 | 22.0 / 22.4 | -0.2 / +0.1 / +1.3 / +2.6 |

### The same tissue in two fields (the judge's same_tissue.compare through the harness)

| eye | fields | pieces of the smaller field proper | largest count of differing pieces in a field proper | over field and margin |
|---|---|---|---|---|
| 6001 | 3 mm at the fovea, 4 mm about (0.5, 0), 3 mm about (0.137, -0.291); hash seeds 0, 4242, 11 | 96050 | 0 | 0 |
| 6101 | the same three fields | 77655 | 0 | 4 |
| 6102 | the same three fields | 88873 | 0 | 0 |
| 6001 | 3 mm at the fovea in 6 mm at the fovea (hash seed 77) | 96050 | 0 | 0 |
| 6101, the bed generator AS SPECIFIED | the same three fields | 72814 | 0 | 0 |
| 6102, the bed generator AS SPECIFIED | the same three fields | 85236 | 0 | 0 |

Reach test, eye 6001 (plan with ends within 7.5 mm against plan with ends within 5.0 mm): within 2.0 mm: 5797 rows (4952 of branches), 0 + 0 differ; within 3.0 mm: 13189 rows (11119 of branches), 0 + 0 differ; within 4.0 mm: 25082 rows (21376 of branches), 170 + 215 differ; within 4.5 mm: 31979 rows (27195 of branches), 1292 + 926 differ

Reach test, eye 6101 (plan with ends within 7.5 mm against plan with ends within 5.0 mm): within 2.0 mm: 6150 rows (5382 of branches), 0 + 0 differ; within 3.0 mm: 14169 rows (12251 of branches), 0 + 0 differ; within 4.0 mm: 25573 rows (22053 of branches), 112 + 98 differ; within 4.5 mm: 33298 rows (28800 of branches), 1466 + 899 differ
