## 6. What is kept for the recount

The 6 mm field at the fovea of three eyes in the three states, as networks of the exchange format in `octa/round3/both/count22/keep/` (prefix `STATE_eEYE_f6`; four files each: `_nodes.parquet`, `_segments.parquet`, `_layers.npz`, `.json`; 204 MB in all): eyes 6930, 6934 and 6935.

- **eye 6930** (asked for): the eye of the outside checker's finding; the most within 1.0 mm against G (0.54 mm) and the nearest piece of all 22 eyes (0.73 mm, against D).
- **eye 6934**: nothing is taken within 1.5 mm, against G or against D (the nearest pieces lie 1.60 and 1.90 mm from the fovea). The first such eye among those built here; eye 6804 is the other one of the 22.
- **eye 6935** (my choice): the most within 1.0 mm of all 22 eyes, and against D only (0.76 mm in one part, 0.82 mm from the fovea), while against G nothing lies within 1.5 mm. It is the eye in which the two comparisons differ most, and the delivered pattern itself leaves 48 pieces standing on no way in it (section 4).

The kept data files have the md5 that their build records hold (27 files checked), and `cn_take.py` run on them again gives the records of `rec/take/` byte for byte (three eyes; `work/recount/`). To count one of them again with the code used here (one process, about ten seconds):

    M=<scratchpad>/octa/round3/both/count22
    ( ulimit -v 4000000; PROTO=$M/code $M/py.sh $M/code/cn_take.py OUT.json D=$M/keep/D_e6930_f6 A=$M/keep/A_e6930_f6 G=$M/keep/G_e6930_f6 )

The networks of the other fourteen eyes that were built here were deleted when their rows were written (`rec/build/*.dropped`). Each can be made again with `code/c22_queue.sh EYE` after its records in `rec/take`, `rec/parts` and `rec/build` are moved away; the bytes come out the same (section 5: eye 6930 here and two hours earlier in the checker's folder).

## 7. The code: what is the outside checker's, every line that was changed, and what is mine

- **As the outside checker wrote them, byte for byte** (md5 in `work/code_md5_of_the_checker.txt`): `code/cn_take.py`, `code/cn_lib.py`, `code/build_one.py`.
- **Changed, paths and the two limits of this task, nothing else:**
  - `py.sh`, line 2 (a comment) and line 4 (`PYTHONPATH`): `check_numbers` became `count22`, so that the probe copy that runs is `count22/proto`.
  - `code/qlib.sh`, line 1 (a comment) and line 2 (`export M=`): `check_numbers` became `count22`; line 6 (`jrun`, the line that every build runs under): `ulimit -v 4000000` became `ulimit -v 6000000` and `timeout 900` became `timeout 300`, the limits that this task sets for a build.
- **Not used:** the checker's `q_eye.sh` and `q_main.sh`: they also build the 3 mm fields and run the holes and the blood. In their place `code/c22_queue.sh`, mine: the same steps in the same order for the 6 mm field only (the three builds through `build` of `qlib.sh`; `cn_take.py` through `q_eye.sh`'s own line `mrun`, copied unchanged; `drop`), and the keeping of three eyes.
- **Mine:** `code/c22_parts.py` (every part with its place, and its length within 1.0 and 1.5 mm; `cn_take.py` keeps the six largest parts and the nearest; the pieces are chosen through `cn_lib` exactly as `cn_take.py` chooses them, and `c22_table.py` holds its four totals against `cn_take.py`'s: the same in all 17 eyes), `code/c22_table.py` with this text (the table and `records.json`).
- **The probe:** `count22/proto` is a copy of `check_numbers/proto` made with `cp`: 25 files, every `.py` with the md5 of `check_numbers/work/probe_md5.txt` and of `judge/proto` (`work/probe_md5.txt`). It was run, not read: I opened neither `nfl.py` nor `assemble.py` nor the mended bed's `design.md`, not even by a search. Of the copy I read `grow.py` and `eyes.py` only (where the cache of grown eyes is).
- **The grown eyes:** `count22/cache/eyeEYE.pkl` are links to the files of the removal judge's cache (`octa/round3/dead/judge/cache`, for six eyes the cache that it links to); nothing was written through them. Their md5 are in `work/eyes_md5.txt`; the six that the outside checker copied have the same md5 in its folder.
- **The builds:** {BUILDS} builds of mine are in the table (17 eyes in three states), one at a time under one lock, nice 15, one thread, hash seed 0, each under `( ulimit -v 6000000; timeout 300 )`: {SECONDS} per build, peak memory {MEMORY}. None failed; none was repeated. Free disk was 9.3 GB before the first build and 8.9 GB at the end with the three kept eyes, and stayed above 8.8 GB in between (as `df -BM` counts).

## 8. Limits, and what was not done

- **Five eyes are the outside checker's records, not built again** (6929, 6802, 6804, 6931, 6932): they hold every number asked. For them the list of all parts and the lengths "cut at the circle" do not exist; none is needed within 1.0 mm, because in each of them the nearest piece lies beyond 1.0 mm (1.06 to 1.94 mm against G, 1.11 to 1.60 mm against D), so no point of any piece is inside the circle. Eye 6930 was built again because its networks had to be kept; it gave the checker's bytes and numbers.
- **"Within" is by the middle of a piece** (the checker's rule). With every piece cut at the circle instead, the lengths within 1.0 mm move by 0.01 mm at the most, and the same seven eyes have something there; no eye changes sides.
- **1.0 mm is not a line that the pattern knows.** The nearest piece that A lacks lies between 0.73 and 1.94 mm from the fovea over the 22 eyes; six eyes have theirs between 1.00 and 1.10 mm against G. A piece reaches within 1.1 mm in 11 of 22 eyes against G, where it is 5 at 1.0 mm (against D: 5 and 5; section 2).
- **What is "taken" depends on what A is held against.** Against G it is what the choice of the order costs. Against D it also holds what both orders lack (eye 6935: all of its 0.76 mm; eye 6930: all of its 0.74 mm; eye 6924) and, in eyes 6701, 6931 and 6935, vessels that the delivered pattern left standing on no way. I did not look for where those lie.
- **The 6 mm field at the fovea only**, in what is saved. No 3 mm field, no other bed than the superficial one, no holes, no blood: not asked.
- **Why the stage's sentence was wrong was not looked into.** Its log has one line on it (`judge/log.md`, under "THE HOLES WITH EIGHT EYES"): within 1 mm of the fovea the superficial bed is the same under D, A and F "on the graph (the same number of spaces, the same mean area, the same largest)". By my reading the sentence rests on those closed spaces and not on a comparison of pieces; I did not check that. Two of the eyes that it measured, 6701 and 6702, are among the seven here (0.07 and 0.24 mm against G; the stage held A against F, the bed staying, which I did not build).
- **Slips of mine, said here:** once a file of checksums stood in `/dev/shm` for a second (outside my folder; removed in the same command), and twice a Python of under a second ran beside a build (once to read a record of the checker, once an empty script). Nothing else was written outside `count22/` (checked at the end: no file changed in the folders that my runs read), and no process that is not mine was touched.
- **Time:** {MINUTES}.
