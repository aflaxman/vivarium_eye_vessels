**The test** (`update/test_v_form.py`, 21:25 to 21:49; `update/out/measured_v__DEVICE.jsonl`, `update/out/v_form_two_eyes.md`).
"v" is `vl` with one thing changed: the looks an A-scan sees are those of the specification (version 1's:
one look and one more per 5 um of a lumen's height), not those of I1. Law of a look as I2 (one variate on the
AngioVue, three on the Triton), the CVs and limits the coordinator named, the published overlap constant
(0.32, 0.50); floor and display those fitted for `vl` (not fitted for "v"). It was made without touching the
module, by replacing for that process the function that gives the looks seen. **"v" is not a form of the
delivered module**: as a form it needs its own floor fit, its labels and the whole of the tests again. Round
1 "units" as delivered and as the probe, superficial slab, one acquisition; `all` and `vl`: median of the eyes
6001 to 6004; "v": the eyes 6001 and 6002 (the other two were still in the queue when this was written;
`update/out/v_form.md` holds all four once it has ended).

@VFORMTABLE@

**Which meets grain, beading, ridge brightness and ridge width best** (miss in real SDs between pictures; on
the probe, where the looks act on a slab that holds about what a real one holds):

| on the probe | grain of wide vessels | beading of ridges | ridges over V | width of ridges | within one SD |
|---|---|---|---|---|---|
| AngioVue, `vl` (CV 0.60, constant 0.14) | +1.6 | 0.0 | -0.3 | -0.1 | 3 of 4 |
| AngioVue, "v" (CV 0.55, 8 looks, constant 0.32) | +0.6 | -1.5 | -0.7 | -1.6 | 2 of 4 |
| AngioVue, "v" (CV 0.60, 8 looks) | +1.7 | -0.7 | -0.9 | -1.8 | 2 of 4 |
| Triton, `vl` (CV 0.41, constant 0.40) | +0.9 | -0.2 | +0.1 | -1.2 | 3 of 4 |
| Triton, "v" (CV 0.30, 8 looks, constant 0.50) | -0.2 | -2.8 | +0.2 | -1.6 | 2 of 4 |
| Triton, "v" (CV 0.35, 8 looks) | +0.75 | -1.8 | +0.3 | -1.6 | 2 of 4 |

- **The coordinator's reading is confirmed in its first half.** With version 1's looks the published overlap
  constant gives capillary ridges their real brightness on the probe, on both devices and in every
  configuration (AngioVue 0.52 to 0.56 against 0.563; Triton 0.52 to 0.53 against 0.513), where `vl` at the
  published constant had 0.48 and 0.50. The fall of the constant under `vl` is the looks of I1 being paid
  back; 0.14 is not a constant of the AngioVue.
- **It does not hold in its second half**: "v" at the published constant does not meet grain, beading and
  ridge brightness together. Its capillaries bead too little at the CVs asked for (a capillary with 2.3
  looks beads less than one with 1.3), and the CV that would mend the beading is one its grain of wide
  vessels does not allow: the disagreement of section 2.3, one step stronger. Its ridges are 1.2 um
  (AngioVue) and 0.8 um (Triton) narrower than real ones; `vl`'s are right on the AngioVue.
- A limit of 6 looks makes the grain of wide vessels worse on both devices (0.124 to 0.130 against 0.099;
  0.071 to 0.090 against 0.062), raises the ridges over V by 0.01 to 0.03 and changes little else.
- At equal length of line, on the probe: closed share at the cut that leaves 15 mm/mm2: AngioVue `vl` 0.197,
  "v" 0.24 to 0.28 (real 0.076); Triton `vl` 0.117, "v" 0.15 to 0.17 (real 0.157: "v" is on it, `vl` within one
  SD). Free ends at that cut: both within about one SD of the real number on both devices. On the networks
  as delivered "v" is more closed than `vl` at equal length of line on both devices (closed share at the cut
  0.36 to 0.41 against 0.305; 0.31 to 0.35 against 0.265).
- **So**: neither form meets the four statistics on either device. `vl` at its fitted numbers meets three
  (not the grain on the AngioVue, not the width on the Triton); "v" at start values and the published
  constant meets two. That comparison is not even: `vl` was fitted on these statistics (on other eyes of the
  same probe), "v" was not fitted at all. A fit of "v" (its CV with its limit of looks and, by the raw
  experiment's check, the correlation of a look along depth) is the missing half; both are candidates, and
  neither is "what the raw data say".
