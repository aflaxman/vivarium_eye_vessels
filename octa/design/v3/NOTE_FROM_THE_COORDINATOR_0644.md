# Note from the coordinator, 4 December 2026, 06:44 UTC

To the work packages of wave 2 that start after this time (G, L, C2) and to the integrator of the wave.

The specification has an entry 5 at the end of section 9.0 ('What the first wave passed on'). In short:
- G: the noise of the carried bed, stream `nfl_wave`, is `tissue.waves` WITH component 0 (the table of 6.1 holds).
- E and the integrator: `a1` of step 9g is a parameter of the beds, passed as an argument; `GROW_NAMES` keeps 52 names.
- L: the ten rows of `TARGETS` whose wording and function differ are yours: make them one, row by row, and report which
  side you changed and why; no target value changes without a line in your report.
- H2 (wave 3): the package writes `moved_by_vessels` None and a test holds it; the format does not ask for it.
- B's substitution is two runs (seven functions on three eyes; `chains` with `faces` on eye 6001), as merged.
- The notes of 05:15 (memory: changed code and large fields under `ulimit -v 6000000; timeout 300`, every process under
  2 GB) and of 05:50 (the node table is not in tree order; Q1 is skipped outside the reference environment; what G and H2
  keep open for the later nerve-fibre bed) stand.
