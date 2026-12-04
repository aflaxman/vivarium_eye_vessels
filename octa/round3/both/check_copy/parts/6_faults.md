## 6. Faults, the most serious first (none of class A against order A)

| class | fault | evidence | remedy |
|---|---|---|---|
| B | Under order A nothing bounds, and nothing refuses, a part that a box edge (or the tissue) leaves standing: a piece on no way on a branch wider than 1.0 mm stays, is flagged, and with `revive` off the bed does not land on it; a larger field in which it lies on a way lands on it. Then the two fields differ, and the smaller holds vessels on no way, without any message. | The code (`wire._decide`, the two lines of `nfl.py` that read `revive`); the test with a lowered bound shows the mechanism at work (1,839 flagged pieces; 27 links of the bed and 314 pieces on ears differ between `revive` on and off). NOT MET at the bound 1.0 mm: 0 flagged pieces in 20 built boxes, 0 pieces left by a cut in 84 lines of three eyes. | In the port: the removal returns "left standing" per piece (the stage says so too) AND a field whose record holds a flagged piece within the bed's reach of what is saved is refused or marked; a test on a graph drawn by hand in which a cut leaves a wide branch. |
| B | The reach under order A is measured, not bounded, and the measure is of three eyes. | Section 3, A3: no sum; farthest change 0.68 mm from the edge (halo 0.3 mm, eye 6802, a lumen of the deep bed); 0.41 mm for the superficial bed, the nerve fibre bed and its links (no halo, eye 6931). | State it as measured, with the halo of 1.0 mm holding by about 0.3 mm on these eyes; keep the test "the same field with a halo of 1.5 mm" in the port's checks. |
| B | A builder who works from the text of the steps alone cannot reproduce the probe: the list of what the bed is handed and hands back says less than the call does, and the second case of "dead only because the box ends" (left standing and flagged) is not in it. | Section 5, sentences 2 and 3. | Amend the text by section 5 before it is handed to a builder. |
| C | The column `link` (the name of a vessel) of every unnamed piece depends on how many vessels the bed made in the whole built box, so it changes with the halo while the tissue does not. | Eye 6931, halo 1.5 mm against 1.0 mm: node table the same bytes, every piece, lumen and label the same, segment table another md5. | Reference networks are compared by bytes only when built with the same halo; a comparison of tissue leaves `link` out; say so in the note for the port. |
| C | Two per-piece arrays are not kept in step under order A (`bed0_made`; the removal's `mended`); the tables rely on "appended comes last". | Eye 6929: 253,428 flags for 325,747 pieces; `assemble.py`, one line found by `grep` (`mended[: len(given)] = given`). | In the port: extend both where pieces are appended, or drop `bed0_made` under order A. |
| C | The record of the removal says `reach_mm` 0.5 while 1.0 mm decides. | Every record of my builds. (The removal's judge names it too.) | Record the bound that decides. |
| C | "On a way" in the rule's sense lets a way pass through a place on a drawn vessel: a part between two places of one kind counts as on a way when one of them also carries a live vessel. | 873 pieces of the built box of one 3 mm field (eye 6929, of 303,000) carry no current when every arterial place is at one pressure and every venous place at another, and all lie on a way by the rule. | None for the mend. For the plan of the blood solve and for whoever reads rule A4 as "carries blood". |
| C | With a halo of 0.6 mm (not the default) two pieces of the deep bed at the very rim of what is saved differ on eye 6931, where the stage found "none" on its eyes. | Section 3, A3. Growth's reach; the removal's judge saw the same with the delivered bound. | None at the default halo. The sentence "no difference with a halo of 0.6 mm" should name its eyes. |

## 7. Not checked

- No field at the nerve head under order A (one under G, eye 6930: nothing on no way, 21 bare tips of 187, the known fault
  of the head), none at the rim of the tissue, no 12 mm field.
- The case "a part dead only because the box ends, at the saved edge": searched with straight cuts through three eyes (384
  lines), not found; no proof that it does not exist. The search cuts at the line itself; a real field is grown 0.08 mm
  beyond its box (the pad that the removal's judge names), so the two fields built at the worst lines are the test, not
  the search.
- Order G beyond five fields (eyes 6929 and 6803 at 3 mm, 6928 at 4 mm, 6701 at 6 mm, eye 6930 at the nerve head); eye 6702
  under F; rule A1 under F or G.
- The numbers of the stage about what the orders cost (lengths taken, holes, blood): the other checker's task. By-product
  only: on eye 6929 at 3 mm the removal takes 6.67 mm out of what is saved under A and 3.00 mm under F (its own record).
- Rule A5 (cost): my builds ran with hooks that copy the list of pieces, at a load of 4.5 to 7; a 3 mm field took 15 to
  37 s and 440 to 560 MB with hooks (400 MB without), a 6 mm field 33 to 68 s and 785 to 824 MB with hooks. No statement.
- The inside of `nfl.lay` beyond what its call is handed, what it appends, and the lines named above; `assemble.tables`
  beyond the lines of the peel. The ties of bare terminals by reading only, no count of my own.
- The findings of the removal's judge: read (sections 0 and 3) when they appeared at about 15:32; they are about the
  removal without the bed and change nothing above. Its halo runs and its sum for the removal agree with mine.
- The other checker's folder (`check_numbers/`): not read, as told.

## 8. Files

- `check_copy/findings.md` (this), `check_copy/log.md` (every hypothesis, what was run, what came out, by the clock).
- `check_copy/code/`: `cc_build.py`, `cc_probe.py` (builds; the second with hooks), `cc_lib.py` (my counters: blocks and
  currents), `cc_a4.py`, `cc_same_tissue.py`, `cc_same_files.py`, `cc_recount.py`, `cc_cause.py`, `cc_revive.py`,
  `cc_peelcut.py`, `cc_tips.py`, `cc_search.py`, `cc_search2.py`, `cc_sum.py`; the queues `q_*.sh` with `qlib.sh`; `run1.sh`
  and `py.sh` (one process at a time, my copy of the probe).
- `check_copy/rec/`: every row (`a4_*.json`, `same_*.json`, `recount_*.json`, `cause_*.json`, `revive_6929_3.json`,
  `search*_A_*_6.jsonl`), `check_copy/nets/*.cc.json` (the record of every build with the tests of section 1),
  `check_copy/merge/` (the three-way merge), `check_copy/parts/` (the sections of this file).
- No network is kept. The folder holds 13 MB (11 MB of it the grown eye 7122).
