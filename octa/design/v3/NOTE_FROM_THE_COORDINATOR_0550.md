# Note from the coordinator, 4 December 2026, 05:50 UTC (file written 05:50)

To every work package of the port that starts after this time.

1. The specification has two more numbered entries at the end of section 9.0 (entries 3 and 4 of
   'Decisions of the coordinator after the port was launched'). They hold where another sentence of the
   text says otherwise. In short:
   - the rows of a node table are NOT in the order of its trees (about one row in five stands before its
     parent): nothing may assume a parent before its child, and no table is asked for that order;
   - the bounds of a drawn table hold to rounding, with the slacks of `retina/wiring.py` (flow 1e-9 of it,
     places 1e-9 mm, lumen 1e-12 of it);
   - the cut of test 34 is 15 um; `warp` rounds nothing; a terminal has a parent and no child;
   - the order of the pairs of near beginnings stays scipy's, as the prototype has it;
   - `EyePlan` as work package D built it is the interface (constructor, `params`, `_kind_draw`,
     `_begin_draws`);
   - Q1 of the reference test is SKIPPED outside the reference environment (a probe finds out), and never
     fails there. Whoever next touches the reference test writes the probe and the skip if they are missing.
2. The machine rule of the note of 05:15 stands: changed code (mutants) and large fields run under
   `( ulimit -v 6000000; timeout 300 ... )`, and every process stays under 2 GB. Two mutants of one package
   were killed by the kernel at 12 GB tonight.
3. Every package runs the tests of its own files a second time with
   `NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR"` and reports what it saw (decision 2).

## Added 05:55 UTC: what the reference test does today, for whoever touches it next (work package C2)

Read at 05:55 in the merged tree (`tests/test_reference_prototype.py`, the test
`test_the_package_grows_the_eyes_of_the_reference`): where the node table of a reference eye differs from the
cached one in its last digits, the test ends with `pytest.xfail`, which is no failure. But before that it ASSERTS
that the two tables have the same number of rows, and on another processor a path can have a node more or less
(one node in one of twelve eyes, as CLAUDE.md says): there the test FAILS. By entry 4 of the decisions it must
not. Wanted: the probe of decision 2 first (the wave vectors of one stream of eye 6001 against their stored bits);
outside the reference environment every test that asks for the prototype's bytes or for the cached node table to
the bit is skipped with that reason, and what does not hang on the environment (development: the tissue sites,
the trees and their flows) is still asserted there. Then run the file with
`NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR"` and report what was skipped and that nothing failed.

## Added 06:16 UTC: for work packages G and H2 (the nerve fibre bed behind its interface)

The bed that will replace the rule that is carried has been built as a prototype tonight (its judge has not
returned; nothing of section 3.6 is changed by this note, and the port carries the older rule to the checkpoint
exactly as 3.6 and 9.2 G say). Its builder lists what the interface of 3.6 will have to grow for it. Build so
that these can be added later without touching another module, and add none of them now:

1. `NerveFibreRequest` will get more fields (per piece of the superficial bed whether it lies on a way after
   the removal of dead branches; the lumen of every piece of the superficial bed and of the vessels between
   beds; per drawn node whether the vessel ends there; drawn pieces farther beyond the built box where a field
   holds the nerve head). So: make the request in ONE function of the field (H2), from named arguments, and let
   no other code build one; a generator reads the fields it needs by name.
2. The later bed has to be called AFTER the removal of dead branches, where 3.0 calls a generator at step 8,
   before it. So: keep the call of the generator in one place of `network` (H2), so that a second place of
   call can be added beside it.
3. `NerveFibreBed.before` and `after` may be -1 everywhere (a bed whose pieces are straight and that takes
   none of the waviness): the code that writes a bed must not assume a smooth course.
