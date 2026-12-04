## 10. What this judging does not cover

- No tracing and no picture was opened. Everything in the builder's design that holds a network against
  tracings or pictures (B7 by `measure/ringdir.py`, the bright centres of B9, the evenness of the bed, the
  probe of the note of 14:21, the looks on the sheets) is his, by codes that are not the judge's, and is
  passed on here as not checked. No rater saw anything for this report.
- The variant with longer strands (`combined/variant_longer_strands/`) is not delivered and was not measured.
- Eight eyes for anatomy, four more for the wiring of unseen eyes, eight for flow, fourteen for "the same
  tissue", up to thirteen for reach. A difference between two designs smaller than the SD of a row is not a
  difference. Fields away from the fovea were tested for the rules only (two eyes, two places), not measured.
- The 6 mm field of eye 6001 was measured for the parts the round 2 table reads from it (basic, nasal, free).
- Reach and the removal are measured, not proved: a default build was right in what it saves in every
  comparison made, and the tail of the changes ends 0.2 mm (grown beds) and 0.07 mm (nerve fibre bed) short
  of the halo in the 30 builds with less tissue. A rarer case can lie beyond.
- "On no way from an artery to a vein" is a lower bound (ends cut by the edge of a field count as open).
  "At one depth" is by the radii as saved, at the crossing point; the count in space is beside it in row 87.
- The flow rests on the specification's boundary conditions as the round 2 judge read them; case B is in
  the table.
- The coordinator's notes of 13:11, 13:45, 14:21 and 15:04 were read; what they rest on (the twig and the
  continuity experiments) is other colleagues' work and is not verified here. The switch `drawn_rule` of the
  prototype is the identity and was not exercised.
- Timings are from a machine that three to four other jobs shared.

## 11. Files

All under `octa/round3/judging/anatomy_a/`.

- `report.md`, `report.json` (the rules, every row of the table with all five designs, flow eye by eye, the
  third dimension, the numbers eye by eye, the faults, the claims, the verdict).
- `log.md`: the running log with times, hypotheses, what was run and what came out, my mistakes included.
- `code/`: the round 2 judge's code (copied; what was changed is in section 1) and this judge's additions
  (`r3*.py`, `selftest_r3.py`, `q3_*.sh`).
- `work/m/combined/`: every measurement of every network (`work/m/units`, `lobules`, `sprouts`, `fitted` are
  links to the round 2 judge's files, read only); `work/flow/`: the solves; `work/rules/`, `work/reach/`: the
  comparisons piece by piece; `work/third/`, `work/planes/`: the third dimension; `work/table3.json`,
  `work/table3.md`, `work/rules3.json`, `work/flow3.json`, `work/third3.json`, `work/extra3.json`,
  `work/prune_reach.json`, `work/removal_share.json`, `work/cost3.json`: what the report is made from.
- `nets/combined/`: for each of the 124 fields I built its record of cost and checksums (`*.build.json`) and
  its description (`*.json`, with what the removal did). The tables themselves are deleted to save disk (265
  MB), as is my cache of grown eyes (153 MB): `code/build.sh` builds a field again when its files are gone, the
  eye is grown again in 6 s, and the prototype gives the same bytes. `build/combined/proto`: the unchanged
  copy of the prototype. The folder holds 26 MB.
- `work/md5_delivered_combined_before.txt` and `_after.txt`: checksums of the builder's networks, prototype,
  design.md and measured.json before and after my work (the same); `work/md5_round2_code.txt`: checksums of
  the round 2 judge's code (five files differ in my copy, the ones named in section 1).
