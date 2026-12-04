# Note from the coordinator, 13:57 UTC, 4 December: for the builders of wave 3 (H1, H2), who are the second at their work

The worker of the session was restarted at about 13:54 UTC, while wave 3 was being built. The machine stayed up,
and nothing on disk was lost. Entry 10 at the end of 9.0 of the specification says what holds; in short:

- Your worktree already holds the first builder's work, not committed. At 13:55: H1 (`wt/port_h1`, branch
  wip/port-h1 at 3b16165) had `src/vivarium_eye_vessels/retina/places.py` and `tests/test_retina_places.py`
  (new); H2 (`wt/port_h2`, branch wip/port-h2 at 3b16165) had `src/vivarium_eye_vessels/retina/capillaries.py`
  and `tests/test_retina_capillaries.py` (new) and a changed `tests/conftest.py`.
- Read `git status`, `git diff` and the new files before you write. Take what is there as your own work in
  progress: it may be half written (a file can end in the middle of a function, a test can be red). Check it
  against your entry and go on from there.
- Do not reset, stash, check out, clean or delete what you find, and do not write a file again from nothing
  because you did not write its first version.
- The first builders' scratch folders are `port_h1_work/` and `port_h2_work/` in the scratchpad (last written
  13:50 and 13:51). Use what helps. A number from them is no evidence until you have measured it again.
- Entries 7, 8 and 9 of 9.0 and the notes of 09:04, 12:10 and 13:14 in this folder hold as they did.
