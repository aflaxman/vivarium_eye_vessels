**Tests, all on the final module** (`update/octa_render.py`, md5 07f75f0f16641738ce0800e6f97aa77b, sha256
475243b0...d2e4; the same file is `octa_render.py` of this folder):
- Version 1's forms against the snapshot of version 1 (`update/test_update.py`, `update/out/test_update.json`):
  @FINALCOMPARE@. Compared per case: the three pictures, the linear arrays, the noise-free and the expected
  signal, the thresholds and every label array, for `all` and `loss` (mode experiment: `all` and `flow`) on two
  seeds, with `vl` rendered between the old forms; once with floor, tails, removal and speckle switched off
  and once with other floor numbers through `dev=`.
- `vl` at the experiment's start values against the continuity colleague's patched copy: @PATCHCOMPARE@.
- Version 1's own tests (`test_render.py`, run unchanged by `update/run_v1_tests.py`): 98 of 98 pass on the new
  module (`update/out/test_render_v1_on_v2.json`).
- Tests of what is new (`update/test_v2.py`, `update/out/test_v2.json`): 65 of 65: the looks by height, the law
  and its gains, the forms on three devices, the forms' own overlap constant (`all` and `loss` do not see it),
  the plateau gain of a device, trains (with no lumen in single file an acquisition is the scene's own;
  the wide vessel stays; a second seed has other trains), exports, the switches (what is left out, the
  record, refusals), file names, the networks of lobules, sprouts and fitted with and without switches
  (labels within 0.2 px).
- The switch `course_rule` (`update/test_course_rule.py`, on the module where it is delivered): @COURSE@ A fault
  of mine found at 21:26: `test_v2.py` loads the module from `update/`, where the path to the interpreter of
  the thin-twigs experiment does not resolve, and it then skipped its two checks of the course rule without
  a word; the 65 checks above do not hold them.
- **The experiments' tables on round 1 networks in the mode `experiment`** (`update/run_v1_experiments.py` runs
  version 1's `reproduce_experiments.py` on the new module): units, mesh and growth 2001 on the three devices:
  0 of 554,496, 614,400 and 540,000 pixels differ from the stored pictures of E3 and E6 in all nine cases,
  and no number of the nine entries differs from version 1's file
  (`update/out/reproduce_experiments_against_v1.json`).

**Registration of labels.** Under `vl`, `vlb` and `vl` on the probe the labels sit within 0.10 px of their
pictures (largest offset of seven labels on seven networks a device: AngioVue 0.094 to 0.099, Triton 0.098 to
0.100, PLEX Elite 0.083 to 0.086; under `all` 0.087, 0.094, 0.083). `update/out/cost__DEVICE.jsonl`.

**Cost.** @COSTFULL@

**Files.** This folder holds 123 MB: `units_ref/` 38 MB (version 1's fit networks), `sheets/` 16 MB (version 1's
six sheets and the update's nine), `update/` 68 MB (the 8-bit pictures behind tables and sheets 48 MB, fits,
measures and tables 17 MB, the module and numbers as they stood under the start values 3.5 MB), the rest
scripts, version 1's results and notes. Three sheets with ROSE-1 pictures lie under
`octa/restricted/_sheets/round2_judging/` (2.1 MB) and nowhere else. No network was copied; nothing was written
outside `octa/round2/judging/render/` and that restricted folder. The disk has 12 GB free.
